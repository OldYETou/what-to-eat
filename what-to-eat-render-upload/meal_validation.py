"""确定性结构与数值规则；语义启发式只能提示复核，不能证明安全。"""
import copy
import json
import math
import re
from collections import Counter, defaultdict


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def classify_range(lo, hi, target):
    if not (number(lo) and number(hi) and 0 <= lo <= hi and isinstance(target, dict)):
        return 'unknown'
    a, b = target.get('min'), target.get('max')
    if not (number(a) and number(b) and 0 <= a <= b):
        return 'unknown'
    if a <= lo and hi <= b:
        return 'estimated_within'
    if hi < a or lo > b:
        return 'estimated_outside'
    return 'estimated_overlap'


def dish_family(name):
    # 有限的已知同义词表；不代表通用语义判定。
    for terms, family in [(('白切鸡', '白斩鸡', '海南鸡'), '白切鸡饭类'),
                          (('照烧鸡', '照烧鸡肉'), '照烧鸡类'),
                          (('番茄鸡蛋', '番茄炒蛋', '西红柿鸡蛋'), '番茄蛋类'),
                          (('滑鸡', '蒸鸡', '香菇鸡'), '滑鸡蒸鸡类')]:
        if any(x in name for x in terms):
            return family
    return re.sub(r'[（(].*?[）)]|套餐|标准份|饭|便当|配菜|少油|不辣|\s', '', name)


def validate_and_prepare(obj, inp):
    errors, review, changes = [], [], []
    out = copy.deepcopy(obj)
    profiles = {p['member_id']: p for p in inp['profiles']}
    ids = set(profiles)
    mode = inp['mode']
    if not isinstance(out, dict):
        return {'errors': ['顶层必须为对象'], 'review_flags': [], 'normalizations': [], 'result': None}
    for k in ['schema_version', 'mode', 'status', 'message', 'question', 'change_summary', 'unmet_preferences', 'warnings', 'options']:
        if k not in out:
            errors.append('缺字段:' + k)
    if out.get('schema_version') != '1.1' or out.get('mode') != mode:
        errors.append('版本或模式错误')
    status = out.get('status')
    if status not in ['ok', 'need_clarification', 'conflict', 'cannot_recommend', 'stale_input']:
        errors.append('状态无效')
    if inp.get('generation_context', {}).get('stale') and status != 'stale_input':
        errors.append('过期输入不能生成可用推荐')
    for k in ['change_summary', 'unmet_preferences', 'warnings']:
        if not isinstance(out.get(k), list) or any(not isinstance(x, str) for x in out[k]):
            errors.append(k + '必须为字符串数组')
    if not isinstance(out.get('message'), str):
        errors.append('message必须为字符串')
    q = out.get('question')
    if status == 'need_clarification':
        if not isinstance(q, str) or not q.strip():
            errors.append('澄清状态必须有问题')
    elif q is not None:
        errors.append('非澄清状态question必须为null')
    options = out.get('options')
    if not isinstance(options, list):
        return {'errors': errors + ['options必须为数组'], 'review_flags': review, 'normalizations': changes, 'result': out}
    if status != 'ok':
        if options:
            errors.append('非ok不能含推荐')
        return {'errors': errors, 'review_flags': review, 'normalizations': changes, 'result': out}
    if len(options) != 3:
        errors.append('ok必须有三个方案')
    option_ids, families = [], []
    for n, opt in enumerate(options, 1):
        tag = f'方案{n}:'
        if not isinstance(opt, dict):
            errors.append(tag + '不是对象'); continue
        option_ids.append(opt.get('id'))
        if not isinstance(opt.get('id'), str) or not opt.get('id'):
            errors.append(tag + 'id无效')
        if not isinstance(opt.get('title'), str) or not opt.get('title'):
            errors.append(tag + 'title无效')
        if type(opt.get('servings')) is not int or opt.get('servings') != len(ids):
            errors.append(tag + '人数错误')
        members = opt.get('member_servings')
        if not isinstance(members, list) or any(not isinstance(m, dict) for m in members):
            errors.append(tag + '成员数组错误'); members = []
        if any(not isinstance(m.get('member_id'), str) for m in members):
            errors.append(tag + 'member_id必须为字符串'); members = []
        if Counter(m.get('member_id') for m in members) != Counter(ids):
            errors.append(tag + '成员缺失/重复/新增')
        for m in members:
            lo, hi = m.get('kcal_min'), m.get('kcal_max')
            if not (lo is None and hi is None) and not (number(lo) and number(hi) and 0 <= lo <= hi):
                errors.append(tag + '热量范围无效')
            expected = classify_range(lo, hi, profiles.get(m.get('member_id'), {}).get('meal_calorie_target'))
            if m.get('target_match') != expected:
                changes.append(tag + str(m.get('member_id')) + ':热量标签由程序重算为' + expected)
            m['target_match'] = expected
        dishes = opt.get('dishes')
        if not isinstance(dishes, list) or not dishes:
            errors.append(tag + '无菜品'); continue
        recipients, dishids, purchases = set(), [], defaultdict(float)
        names = []
        for dish in dishes:
            if not isinstance(dish, dict):
                errors.append(tag + '菜品不是对象'); continue
            dishids.append(dish.get('id'))
            names.append(str(dish.get('name', '')))
            served = dish.get('served_to')
            if not isinstance(served, list) or not served or any(not isinstance(x, str) for x in served):
                errors.append(tag + 'served_to无效'); served = []
            elif len(set(served)) != len(served) or not set(served) <= ids:
                errors.append(tag + 'served_to新增/重复成员')
            recipients.update(served)
            if mode == 'group_cook' and set(served) != ids:
                errors.append(tag + '共同做饭必须明确全员食用')
            ingredients, steps, notes = dish.get('ingredients'), dish.get('steps'), dish.get('order_notes')
            if not isinstance(ingredients, list) or not isinstance(steps, list) or not isinstance(notes, list):
                errors.append(tag + '食材/步骤/点单字段不是数组'); continue
            if any(not isinstance(s, str) for s in steps + notes):
                errors.append(tag + '步骤/点单必须是字符串')
            if mode.endswith('takeout'):
                if ingredients or steps:
                    errors.append(tag + '外卖不能含食谱')
            else:
                if not ingredients or not steps:
                    errors.append(tag + '做饭缺少食材/步骤')
                if any(re.search(r'同上|同选项|同方案|参照.*方案', s) for s in steps if isinstance(s, str)):
                    errors.append(tag + '步骤跨方案引用')
            for ing in ingredients:
                if not isinstance(ing, dict):
                    errors.append(tag + '食材结构错误'); continue
                if not isinstance(ing.get('needs_purchase'), bool):
                    errors.append(tag + '补购标记无效')
                amount = ing.get('amount')
                if amount is None:
                    review.append(tag + '未知食材份量，不能验证热量或合计')
                elif not number(amount) or amount <= 0:
                    errors.append(tag + '食材数量无效')
                elif ing.get('needs_purchase'):
                    purchases[(ing.get('name'), ing.get('unit'))] += amount
                    if inp['current_request'].get('allow_purchase') is False:
                        errors.append(tag + '不允许补购却加入需购买食材')
                name = str(ing.get('name', ''))
                for member_id in served:
                    constraints = profiles.get(member_id, {}).get('hard_constraints', {})
                    blocked = (constraints.get('allergies') or []) + (constraints.get('excluded_ingredients') or [])
                    if any(term in name for term in blocked):
                        errors.append(tag + member_id + ':明确禁用食材出现在其食用菜品中')
        if recipients != ids:
            errors.append(tag + '菜品未覆盖全员')
        if any(not isinstance(x, str) or not x for x in dishids) or len(set(x for x in dishids if isinstance(x, str))) != len(dishids):
            errors.append(tag + '菜品id无效或重复')
        shopping = opt.get('shopping_list')
        if mode.endswith('takeout'):
            if shopping != [] or opt.get('estimated_total_minutes') is not None:
                errors.append(tag + '外卖含补购或烹饪时间')
            if re.search(r'\d+(?:\.\d+)?\s*(?:g\b|克)', json.dumps(opt, ensure_ascii=False), re.I):
                errors.append(tag + '外卖出现精确食材克数')
        else:
            minutes = opt.get('estimated_total_minutes')
            if not number(minutes) or minutes <= 0:
                errors.append(tag + '烹饪时间无效')
            elif inp['current_request'].get('max_minutes') is not None and minutes > inp['current_request']['max_minutes']:
                errors.append(tag + '超出烹饪时间限制')
            listed = defaultdict(float)
            if not isinstance(shopping, list):
                errors.append(tag + '补购表无效')
            else:
                for ing in shopping:
                    if not isinstance(ing, dict) or not number(ing.get('amount')) or ing['amount'] <= 0:
                        errors.append(tag + '补购项数量/结构无效'); continue
                    listed[(ing.get('name'), ing.get('unit'))] += ing['amount']
                if set(listed) != set(purchases) or any(abs(listed[k] - purchases[k]) > 0.01 for k in purchases):
                    errors.append(tag + '补购表与食材合计不一致')
        whole = json.dumps(opt, ensure_ascii=False)
        # 可识别的偏好不匹配只提示，不把软偏好升级为硬限制。
        for m in members:
            likes = profiles.get(m.get('member_id'), {}).get('preferences', {}).get('likes', [])
            if '米饭' in likes and re.search(r'河粉|乌冬|拉面|意面', m.get('portion_note', '')) and '米饭' not in m.get('portion_note', ''):
                review.append(tag + str(m.get('member_id')) + ':主食可能偏离米饭偏好，需说明取舍')
        if re.search(r'最安全|绝对安全|完全安全|保证.*安全|严格控制在|确保达标|正常食用即可', whole):
            review.append(tag + '疑似过度保证措辞，需复核上下文')
        if re.search(r'去肥选瘦|挑瘦|减少腌制|盐酥鸡.*烤|若.*韩式区', whole):
            review.append(tag + '疑似不可行定制或店铺假设')
        if mode.endswith('takeout'):
            family = tuple(sorted(dish_family(x) for x in names))
            old = inp.get('rejected_items', [])
            if any(dish_family(x) in family for x in old if isinstance(x, str)):
                review.append(tag + '与已拒绝餐食同类，需人工检查是否真正换新')
        else:
            # 仅忽略普通白米饭，比较主菜名称，避免把共同主食误判为重复。
            family = tuple(sorted(dish_family(x) for x in names if x not in ['白米饭', '米饭']))
        if family in families:
            review.append(tag + '与本轮其他方案主菜同类，需检查多样性')
        families.append(family)
    if len(set(x for x in option_ids if isinstance(x, str))) != len(option_ids):
        errors.append('方案id重复')
    return {'errors': list(dict.fromkeys(errors)), 'review_flags': list(dict.fromkeys(review)),
            'normalizations': changes, 'result': out}
