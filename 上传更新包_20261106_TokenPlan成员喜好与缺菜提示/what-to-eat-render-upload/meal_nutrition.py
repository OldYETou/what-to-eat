# -*- coding: utf-8 -*-
"""营养数据与热量计算（纯程序模块，模型不参与计算）
====================================================

定位：接在 meal_generation 的校验通过之后、返回前端之前。
接口只有一个纯函数：

    fill_nutrition(result: dict, input_data: dict) -> dict

- 不修改传入对象，返回深拷贝；
- 任何内部异常都不抛出，只会把热量整体降级为 unknown 并写明原因；
- 计算优先级：用户提供的 nutrition_reference > 内置 foods_seed.csv > unknown。

计算口径（与 Notion v1.2「下一步」一致）：
- 只对做饭模式（personal_cook / group_cook）按食材计算；
- 外卖模式仅在候选自带可信 kcal_per_serving 时使用，否则维持 unknown；
- 每道菜的热量按 served_to 人数均摊到个人；
- 估算区间取 [0.8x, 1.2x]，basis 注明"估算、未核实配方"；
- 任一食材或单位无法识别 → 该方案整体 unknown，不跳过漏算。

数据来源：foods_seed.csv，数值取自《中国食物成分表（标准版第6版）》的
常见近似值。提交报告前请逐行对照纸质版核对并补页码（README 有说明）。
"""

from __future__ import annotations

import copy
import csv
import os
import re
from typing import Any

FOODS_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "foods_seed.csv")

# calorie_basis 只能是 v12/v13/v14 约定的两个诚实标签之一。
# 不能新造标签值：revise 时模型会照抄上一轮结果，非约定值会被 v12 判为
# "热量依据不是约定的诚实估算标签"。来源信息因此写进 notes，不占标签位。
BASIS_ESTIMATED = "常见份量的粗略估算，未核实配方"
BASIS_UNKNOWN = "无法估算"
SOURCE_TABLE = "热量按《中国食物成分表（标准版第6版）》估算，未核实配方"
SOURCE_REFERENCE = "热量按用户提供的营养参考估算，未核实配方"
SOURCE_CANDIDATE = "热量取自候选自带数据，未核实实际菜单"
RANGE_LOW, RANGE_HIGH = 0.8, 1.2   # 估算区间系数

# 单人单餐热量的合理区间。越界几乎都是份量或单位出错（"1 碗米饭"写成"1 千克"），
# 与其展示一个离谱数字，不如退回"未知"并说明原因。
PLAUSIBLE_MIN, PLAUSIBLE_MAX = 50, 3000

# 由本模块写入 notes 的固定提示前缀，strip 时据此回收，避免污染下一轮输入
_OWN_NOTE_PREFIXES = ("热量未知：", "未计入额外烹饪用油", "热量按", "热量取自")

COOK_MODES = {"personal_cook", "group_cook"}
TAKEOUT_MODES = {"personal_takeout", "group_takeout"}

# ---------------------------------------------------------------- 数据加载

_foods_cache: dict[str, Any] | None = None


def load_foods(path: str | None = None) -> dict[str, Any]:
    """加载食材表。返回 {"rows": [row...], "index": {norm_name: row}}，带缓存。"""
    global _foods_cache
    if _foods_cache is not None and path is None:
        return _foods_cache
    rows: list[dict] = []
    with open(path or FOODS_CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append({
                "food_id": r["food_id"].strip(),
                "name": r["name"].strip(),
                "aliases": [a.strip() for a in r.get("aliases", "").split("|") if a.strip()],
                "kcal": float(r["kcal_per_100g"]),
                "weight_state": _norm_state(r.get("weight_state", "")),
                "source": r.get("source", "").strip(),
            })
    index: dict[str, dict] = {}
    for row in rows:
        for key in [row["name"], *row["aliases"]]:
            index.setdefault(_norm(key), row)   # 先到先得，避免别名互相覆盖
    data = {"rows": rows, "index": index}
    if path is None:
        _foods_cache = data
    return data


# ---------------------------------------------------------------- 名称与状态归一

_PAREN = re.compile(r"[（(].*?[)）]")
_SPACES = re.compile(r"[\s\u3000]+")


def _norm(s: str) -> str:
    """名称归一：去括号注释、去空格、转小写。'五花肉(切薄片)' → '五花肉'。"""
    s = _PAREN.sub("", s or "")
    s = _SPACES.sub("", s)
    return s.strip().lower()


def _norm_state(s: str) -> str:
    """生熟归一（中英文都认）。含烹饪字样按 cooked，否则按 raw。"""
    s = (s or "").lower()
    if any(k in s for k in ("熟", "煮", "蒸", "炒", "烤", "炖", "煎", "cooked")):
        return "cooked"
    return "raw"


def match_food(name: str, weight_state: str) -> dict | None:
    """按 名称/别名 匹配食材行；生熟状态一致者优先，精确名称优于别名。"""
    index = load_foods()["index"]
    key = _norm(name)
    if not key:
        return None
    if key not in index:
        return None
    row = index[key]
    want = _norm_state(weight_state)
    if row["weight_state"] == want:
        return row
    # 名称命中但生熟不一致：优先找同一食材另一状态的行（rice_raw ↔ rice_cooked）
    base = re.sub(r"_(raw|cooked)$", "", row["food_id"])
    for r in load_foods()["rows"]:
        if r["food_id"] != row["food_id"] and r["food_id"].startswith(base) and r["weight_state"] == want:
            return r
    return row  # 没有状态一致的行，退回命中的行（宁可近似也不中断）


# ---------------------------------------------------------------- 单位换算

# "个/只" 按食材给默认克重。只给形状稳定、市售规格统一的食材，
# 没有把握的一律不写（换算不了就降级 unknown，绝不猜）。
PER_PIECE = {"egg_raw": 50, "egg_cooked": 50, "tomato": 150, "potato": 120,
             "corn": 200, "onion": 150, "bell_pepper": 120,
             "mantou_cooked": 100, "dumpling_pork_cooked": 20,
             "chicken_wing_raw": 50, "century_egg_raw": 60, "duck_egg_raw": 70,
             "green_chili_raw": 80}
# "勺" 只对液体/粉状调料给默认克重，其余一律 unknown（不许瞎猜）
PER_SPOON = {"cooking_oil": 15, "soy_sauce": 15, "vinegar": 15,
             "sugar": 10, "salt": 8, "starch": 10,
             "oyster_sauce": 15, "cooking_wine": 15, "ketchup": 15,
             "chili_bean_paste_raw": 15, "sweet_bean_paste_raw": 15,
             "sesame_paste_raw": 15, "peanut_butter_raw": 15, "honey_raw": 21}
# "碗" 只对粥饭给默认克重
PER_BOWL = {"rice_cooked": 200, "congee_cooked": 250, "millet_congee_cooked": 250}
# "根" 只对细长、单根重量稳定的食材
PER_STICK = {"cucumber": 150, "carrot": 100, "scallion": 30, "youtiao_cooked": 60,
             "loofah_raw": 200, "bitter_melon_raw": 200, "yam_raw": 200}
# "条" 只对整条出售的鱼
PER_FISH = {"sea_bass_raw": 400, "hairtail_raw": 250}
# "瓣" 只对大蒜
PER_CLOVE = {"garlic": 5}
# ml→g 的密度近似
DENSITY = {"cooking_oil": 0.92, "milk": 1.03}

_GRAMS = {"g": 1.0, "克": 1.0, "kg": 1000.0, "千克": 1000.0, "公斤": 1000.0}


def to_grams(amount: Any, unit: str, food: dict | None) -> float | None:
    """把 (数量, 单位, 食材行) 换算成克；换算不了返回 None（不许猜）。"""
    try:
        amt = float(amount)
    except (TypeError, ValueError):
        return None
    if not (amt > 0) or amt != amt or amt in (float("inf"), float("-inf")):
        return None
    u = _norm(unit)
    fid = food["food_id"] if food else ""

    if u in ("g", "克"):
        return amt
    if u in ("kg", "千克", "公斤"):
        return amt * 1000
    if u in ("ml", "毫升"):
        return amt * (DENSITY.get(fid, 1.0) if food else 1.0)
    if u in ("l", "升"):
        return amt * 1000 * (DENSITY.get(fid, 1.0) if food else 1.0)
    if u in ("个", "只", "枚"):
        g = PER_PIECE.get(fid)
        return amt * g if g else None
    if u == "勺":
        g = PER_SPOON.get(fid)
        return amt * g if g else None
    if u == "小勺":
        return amt * 5 if PER_SPOON.get(fid) else None
    if u == "碗":
        g = PER_BOWL.get(fid)
        return amt * g if g else None
    if u == "根":
        g = PER_STICK.get(fid)
        return amt * g if g else None
    if u == "条":
        g = PER_FISH.get(fid)
        return amt * g if g else None
    if u == "瓣":
        g = PER_CLOVE.get(fid)
        return amt * g if g else None
    return None


# ---------------------------------------------------------------- 输入解析（防御式，结构未完全约定）

def _find_key(data: Any, key: str, depth: int = 0) -> Any:
    """在输入 dict/list 里递归找第一个出现的 key。"""
    if depth > 6:
        return None
    if isinstance(data, dict):
        if key in data:
            return data[key]
        for v in data.values():
            hit = _find_key(v, key, depth + 1)
            if hit is not None:
                return hit
    elif isinstance(data, list):
        for v in data:
            hit = _find_key(v, key, depth + 1)
            if hit is not None:
                return hit
    return None


def _profiles_by_member(input_data: dict) -> dict[str, dict]:
    """把 profiles 整理成 member_id -> profile，兼容 list / dict 两种形态。"""
    profiles = _find_key(input_data, "profiles") or {}
    out: dict[str, dict] = {}
    if isinstance(profiles, dict):
        for mid, p in profiles.items():
            if isinstance(p, dict):
                out[str(mid)] = p
    elif isinstance(profiles, list):
        for p in profiles:
            if isinstance(p, dict):
                mid = p.get("member_id") or p.get("user_id") or p.get("uid") or p.get("id")
                if mid:
                    out[str(mid)] = p
    return out


def _target_range_of(profile: dict) -> dict | None:
    """解析热量目标，返回 {"min","max"}。支持两种形态：
    - meal_calorie_target: {min, max, unit}（当前 schema）
    - 旧的单一数值 calorie_target / target_kcal / kcal_target（按 ±10% 视为区间）
    """
    t = profile.get("meal_calorie_target")
    if isinstance(t, dict):
        try:
            lo, hi = float(t.get("min")), float(t.get("max"))
        except (TypeError, ValueError):
            return None
        if 0 < lo <= hi:
            return {"min": lo, "max": hi}
        return None
    for k in ("calorie_target", "target_kcal", "kcal_target"):
        v = profile.get(k)
        if isinstance(v, (int, float)) and v > 0:
            v = float(v)
            return {"min": v * 0.9, "max": v * 1.1}
    return None


def _classify_range(lo: float, hi: float, target: dict | None) -> str:
    """与 meal_validation.classify_range 完全一致的目标匹配词表。

    项目在 v13 起用 estimated_within / estimated_outside / estimated_overlap
    代替早期的 within / above / below，前端与检查器都按这套词表读，
    所以这里必须逐字对齐，不能自造取值。
    """
    if not (isinstance(lo, (int, float)) and isinstance(hi, (int, float))
            and 0 <= lo <= hi and isinstance(target, dict)):
        return "unknown"
    a, b = target.get("min"), target.get("max")
    if not (isinstance(a, (int, float)) and isinstance(b, (int, float)) and 0 <= a <= b):
        return "unknown"
    if a <= lo and hi <= b:
        return "estimated_within"
    if hi < a or lo > b:
        return "estimated_outside"
    return "estimated_overlap"


def _reference_table(input_data: dict) -> dict[str, float] | None:
    """nutrition_reference：用户提供的 {食材名: kcal/100g}。命中则优先于内置表。
    注意：schema 允许该字段是文本（v1.2 有"即使输入参考文本"的规则），文本无法
    结构化解析时直接忽略、不假装可用。"""
    ref = _find_key(input_data, "nutrition_reference")
    if not isinstance(ref, dict) or not ref:
        return None
    table: dict[str, float] = {}
    for k, v in ref.items():
        try:
            table[_norm(str(k))] = float(v)
        except (TypeError, ValueError):
            continue
    return table or None


# ---------------------------------------------------------------- 计算核心

def _dish_kcal(dish: dict, reference: dict[str, float] | None) -> tuple[float | None, str | None]:
    """算一道菜的总热量。返回 (kcal, 失败原因)；成功时原因为 None。"""
    ingredients = dish.get("ingredients")
    if not isinstance(ingredients, list) or not ingredients:
        return None, "食材列表为空"
    total = 0.0
    for ing in ingredients:
        if not isinstance(ing, dict):
            return None, "食材项不是对象"
        name = str(ing.get("name", ""))
        state = _norm_state(str(ing.get("weight_state", "")))
        food = match_food(name, state)
        if reference is not None and _norm(name) in reference:
            # 参考表只覆盖「每100克热量」；克重换算仍用内置表（个/勺等需要食物专属换算）
            kcal100 = reference[_norm(name)]
        elif food is not None:
            kcal100 = food["kcal"]
        else:
            return None, f"食材「{name}」不在营养数据表中"
        grams = to_grams(ing.get("amount"), ing.get("unit", ""), food)
        if grams is None:
            return None, f"「{name}」的单位「{ing.get('unit')}」无法换算成克"
        total += grams * kcal100 / 100
    return total, None


def _write_serving(s: dict, kcal: float | None, reason: str | None,
                   profiles: dict, source_note: str, extra_notes: list[str]) -> None:
    if kcal is not None and not (PLAUSIBLE_MIN <= kcal <= PLAUSIBLE_MAX):
        reason = (f"估算 {int(round(kcal))} kcal 超出单人单餐合理范围"
                  f"（{PLAUSIBLE_MIN}–{PLAUSIBLE_MAX}），疑为份量或单位异常")
        kcal = None
    notes = [n for n in (s.get("notes") if isinstance(s.get("notes"), list) else [])]
    for n in [*extra_notes, source_note]:
        if n and n not in notes:
            notes.append(n)
    if kcal is None:
        s["kcal_min"] = None
        s["kcal_max"] = None
        s["calorie_basis"] = BASIS_UNKNOWN
        s["target_match"] = "unknown"
        if reason:
            note = f"热量未知：{reason}"
            if note not in notes:
                notes.append(note)
    else:
        lo = int(round(kcal * RANGE_LOW))
        hi = int(round(kcal * RANGE_HIGH))
        s["kcal_min"], s["kcal_max"] = lo, hi
        s["calorie_basis"] = BASIS_ESTIMATED
        target = _target_range_of(profiles.get(str(s.get("member_id", "")), {}))
        s["target_match"] = _classify_range(lo, hi, target)
    s["notes"] = notes


def _fill_cook(option: dict, profiles: dict, reference: dict[str, float] | None,
               source_note: str) -> None:
    """做饭模式：逐菜算，按 served_to 人数均摊到个人。"""
    servings = option.get("member_servings")
    if not isinstance(servings, list) or not servings:
        return

    dish_kcals: list[tuple[list, float | None, str | None]] = []
    for dish in option.get("dishes", []) or []:
        served = [str(m) for m in (dish.get("served_to") or [])]
        kcal, err = _dish_kcal(dish, reference)
        dish_kcals.append((served, kcal, err))

    # 已知口径提示：食材未明确列油时不计入烹饪用油
    has_oil = any(
        isinstance(d.get("ingredients"), list)
        and any("油" in str(i.get("name", "")) for i in d["ingredients"])
        for d in option.get("dishes", []) or []
    )
    extra_notes = [] if has_oil else ["未计入额外烹饪用油（食材未列出的情况下）"]

    for s in servings:
        mid = str(s.get("member_id", ""))
        total = 0.0
        reason: str | None = None
        for served, kcal, err in dish_kcals:
            if mid not in served:
                continue
            if kcal is None:
                reason, total = err, None
                break
            total += kcal / max(len(served), 1)
        _write_serving(s, total, reason, profiles, source_note, extra_notes)


def _fill_takeout(option: dict, profiles: dict, candidates: dict) -> None:
    """外卖：只有候选自带 kcal_per_serving 才算，否则一律 unknown。"""
    servings = option.get("member_servings")
    if not isinstance(servings, list) or not servings:
        return
    for s in servings:
        mid = str(s.get("member_id", ""))
        total = 0.0
        reason: str | None = None
        for dish in option.get("dishes", []) or []:
            if mid not in [str(m) for m in (dish.get("served_to") or [])]:
                continue
            cand = candidates.get(str(dish.get("candidate_id")))
            kc = cand.get("kcal_per_serving") if cand else None
            if not isinstance(kc, (int, float)) or kc <= 0:
                reason, total = "候选无可靠热量数据", None
                break
            total += float(kc)
        _write_serving(s, total, reason, profiles, SOURCE_CANDIDATE, [])


# ---------------------------------------------------------------- 对外接口

def fill_nutrition(result: dict, input_data: dict) -> dict:
    """主入口：校验通过后调用。返回深拷贝，绝不修改入参。"""
    out = copy.deepcopy(result)
    try:
        if out.get("status") != "ok" or not out.get("options"):
            return out
        # 结果顶层一定有 mode；缺失时退回输入，避免把炒菜当外卖处理。
        mode = str(out.get("mode") or (input_data or {}).get("mode") or "")
        profiles = _profiles_by_member(input_data or {})
        ref = _reference_table(input_data or {})
        source_note = SOURCE_REFERENCE if ref is not None else SOURCE_TABLE
        cands_list = _find_key(input_data, "takeout_candidates") or []
        cands = {str(c.get("candidate_id")): c
                 for c in cands_list if isinstance(c, dict) and c.get("candidate_id")}
        for option in out["options"]:
            if mode in TAKEOUT_MODES:
                _fill_takeout(option, profiles, cands)
            else:
                _fill_cook(option, profiles, ref, source_note)
    except Exception as exc:  # 模块内部错误不传播，整体降级为 unknown
        for option in out.get("options", []) or []:
            for s in option.get("member_servings", []) or []:
                _write_serving(s, None, f"营养模块内部错误（{type(exc).__name__}）", {}, "", [])
    from takeout_nutrition import add_takeout_references
    return add_takeout_references(out)


def strip_nutrition(result: dict) -> dict:
    """把热量字段还原成"模型可以安全照抄"的空值，供 revise 把上一轮结果回灌给模型。

    为什么必须做：v14 明确禁止模型输出热量数字，而 fill_nutrition 会把数字写进
    结果。下一轮 revise 时这份结果会作为 previous_result 进入提示词，模型很可能
    直接复制这些数字，于是新输出被 v12/v14 判为"缺少独立营养依据"或"禁止模型
    输出热量数字"，整轮生成作废。所以在回灌前先擦干净。
    """
    out = copy.deepcopy(result)
    if not isinstance(out, dict):
        return out
    out.pop("display_en",None)
    for option in out.get("options") or []:
        for dish in option.get("dishes") or []:
            dish.pop("calorie_reference",None)
        for s in option.get("member_servings") or []:
            s["kcal_min"] = None
            s["kcal_max"] = None
            s["calorie_basis"] = BASIS_UNKNOWN
            s["target_match"] = "unknown"
            notes = s.get("notes")
            if isinstance(notes, list):
                s["notes"] = [n for n in notes
                              if not str(n).startswith(_OWN_NOTE_PREFIXES)]
    return out


if __name__ == "__main__":
    import unittest
    from test_meal_nutrition import SUITE
    result = unittest.TextTestRunner(verbosity=2).run(SUITE)
    raise SystemExit(0 if result.wasSuccessful() else 1)
