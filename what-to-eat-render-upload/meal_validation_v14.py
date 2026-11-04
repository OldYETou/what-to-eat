"""严格边界检查与已知食材别名；不验证真实配料和烹饪安全。"""
import copy,json,re
from meal_validation_v13 import check_v13,KNOWN_LIKES
from meal_validation import number

MODES={'personal_cook','personal_takeout','group_cook','group_takeout'}
ALIASES={'羊肉':['羊排','羊腿肉','羊肉片','羔羊肉'], '鱼肉':['鱼','鲭鱼','鲈鱼','三文鱼'],'鸡肉':['鸡胸肉','鸡腿肉'],
         '米饭':['大米','生米','白米饭'],'鸡蛋':['鸡蛋液','蛋液'],
         '大豆':['黄豆','豆腐','豆干','豆浆','豆皮'], '花生':['花生油','花生酱']}

def contains_food(food,ingredient):
    terms=[food]+ALIASES.get(food,[])
    # 双向别名只用于同一食材类别；不把米饭和所有米制品混同。
    for canonical,aliases in ALIASES.items():
        if food in aliases:terms+=[canonical]+aliases
    return any(t==ingredient or (len(t)>=2 and t in ingredient) for t in terms)

def string_list(value):
    return isinstance(value,list) and all(isinstance(v,str) and bool(v.strip()) for v in value)

def input_errors(inp):
    e=[]
    if not isinstance(inp,dict):return ['输入必须为对象']
    if not isinstance(inp.get('mode'),str) or inp['mode'] not in MODES:return ['模式无效']
    ps=inp.get('profiles')
    if not isinstance(ps,list) or not ps or any(not isinstance(p,dict) for p in ps):return e+['档案数组无效']
    ids=[p.get('member_id') for p in ps]
    if not string_list(ids) or len(set(x for x in ids if isinstance(x,str)))!=len(ids):return e+['成员ID无效或重复']
    for p in ps:
        hc=p.get('hard_constraints');prefs=p.get('preferences')
        if not isinstance(hc,dict) or not isinstance(prefs,dict):e.append('限制或偏好必须为对象');continue
        for field in ['allergies','excluded_ingredients']:
            if hc.get(field) is not None and not string_list(hc[field]):e.append(field+'必须为文字数组或null')
        if hc.get('allergies_status')=='confirmed_none' and hc.get('allergies'):e.append('过敏状态与清单矛盾')
        for field in ['likes','dislikes']:
            if not string_list(prefs.get(field,[])):e.append(field+'必须为文字数组')
        if not isinstance(prefs.get('spice',''),str):e.append('spice必须为文字')
        target=p.get('meal_calorie_target')
        if target is not None and (not isinstance(target,dict) or not number(target.get('min')) or not number(target.get('max')) or not 0<=target['min']<=target['max']):e.append('热量目标范围无效')
    req=inp.get('current_request');ctx=inp.get('generation_context')
    if not isinstance(req,dict) or not isinstance(ctx,dict):return e+['当前需求或版本上下文无效']
    for field in ['available_ingredients','pantry_items','equipment']:
        if req.get(field) is not None and not string_list(req[field]):e.append(field+'必须为文字数组或null')
    if req.get('allow_purchase') is not None and type(req['allow_purchase']) is not bool:e.append('allow_purchase必须为布尔值')
    if req.get('max_minutes') is not None and (type(req['max_minutes']) is not int or req['max_minutes']<=0):e.append('max_minutes必须为正整数')
    room=inp.get('room')
    if inp.get('mode','').startswith('personal'):
        if len(ps)!=1 or room is not None:e.append('个人模式仅允许一个档案且不带房间')
    elif inp.get('mode','').startswith('group'):
        if not isinstance(room,dict) or not string_list(room.get('members')):e.append('组队房间成员无效')
        elif len(room['members'])!=len(set(room['members'])) or set(room['members'])!=set(ids):e.append('房间成员与档案不一致')
        elif type(room.get('revision')) is not int or room['revision']<1 or ctx.get('room_revision')!=room['revision']:e.append('stale_input')
    if ctx.get('stale'):e.append('stale_input')
    if inp['mode'].endswith('takeout'):
        cs=inp.get('takeout_candidates')
        if not isinstance(cs,list):e.append('缺少后端候选数组')
        else:
            candidate_ids=[]
            for c in cs:
                if not isinstance(c,dict):e.append('候选结构无效');continue
                if not all(isinstance(c.get(k),str) and c[k] for k in ['candidate_id','name','family','cuisine_group']) or not string_list(c.get('main_ingredients')) or type(c.get('fried')) is not bool or type(c.get('spicy_default')) is not bool:
                    e.append('候选字段无效');continue
                candidate_ids.append(c['candidate_id'])
            if len(set(candidate_ids))!=len(candidate_ids):e.append('候选ID重复')
    return list(dict.fromkeys(e))

def shape_errors(obj):
    """在旧规则之前拒绝错误容器/键类型，避免崩溃或静默接受多余字段。"""
    e=[]
    def record(x,keys,path):
        if not isinstance(x,dict):e.append(path+'必须为对象');return False
        if set(x)!=set(keys):e.append(path+'字段缺失或多余:'+','.join(sorted(set(x)^set(keys))))
        return True
    top=['schema_version','mode','status','message','question','change_summary','unmet_preferences','warnings','options']
    if not record(obj,top,'顶层'):return e
    for key in ['change_summary','unmet_preferences','warnings']:
        if not string_list(obj.get(key)):e.append(key+'必须是文字数组')
    if not isinstance(obj.get('options'),list):return e+['options必须为数组']
    for oi,o in enumerate(obj['options']):
        path=f'options[{oi}]'
        if not record(o,['id','title','reason','cuisine_type','servings','dishes','shopping_list','estimated_total_minutes','member_servings'],path):continue
        if o.get('cuisine_type') is not None and not isinstance(o['cuisine_type'],str):e.append(path+'.cuisine_type类型错误')
        for key in ['dishes','shopping_list','member_servings']:
            if not isinstance(o.get(key),list):e.append(path+'.'+key+'必须为数组')
        for d in o.get('dishes',[]) if isinstance(o.get('dishes'),list) else []:
            if not record(d,['id','candidate_id','name','served_to','ingredients','steps','order_notes'],path+'.dishes'):continue
            if d.get('candidate_id') is not None and not isinstance(d['candidate_id'],str):e.append('candidate_id类型错误')
            if not isinstance(d.get('ingredients'),list):e.append('ingredients必须为数组');continue
            for i in d['ingredients']:
                if record(i,['name','amount','unit','weight_state','needs_purchase'],'ingredient'):
                    if not number(i.get('amount')) or i['amount']<=0:e.append('食材数量必须为正有限数')
        for i in o.get('shopping_list',[]) if isinstance(o.get('shopping_list'),list) else []:
            if record(i,['name','amount','unit'],'shopping'):
                if not isinstance(i.get('name'),str) or not isinstance(i.get('unit'),str):e.append('购物清单名称和单位必须为文字')
        for m in o.get('member_servings',[]) if isinstance(o.get('member_servings'),list) else []:
            record(m,['member_id','portion_note','kcal_min','kcal_max','calorie_basis','target_match','notes'],'member_servings')
    return e

def check_v14(obj,inp):
    errors=input_errors(inp)+shape_errors(obj)
    if errors:return dict(errors=errors,review_flags=[],normalizations=[],result=None)
    adapted=copy.deepcopy(obj)
    # 少于三个时不强迫模型凑数，仍保留原始数据。
    clean_input=copy.deepcopy(inp)
    for field in ['available_ingredients','pantry_items']:
        clean_input['current_request'][field]=clean_input['current_request'].get(field) or []
    checked=check_v13(adapted,clean_input)
    checked['errors']=[e for e in checked['errors'] if e!='ok必须有三个方案' and '不准补购却使用未提供食材:' not in e]
    menus=bool(inp['current_request'].get('menu_plan',{}).get('enabled'))
    if menus:checked['errors']=[e for e in checked['errors'] if '个人外卖只能选一个整餐候选' not in e]
    from meal_region import region_context
    regional=region_context(inp)
    if inp['mode']=='group_takeout' and (regional['requested_cuisine'] or menus):
        # 指定菜系内允许多个同类型方案，但不能只改标题重复同一份菜单。
        checked['errors']=[e for e in checked['errors'] if '本轮类别重复' not in e]
        combinations=[]
        for option in obj['options']:
            key=tuple(sorted((d.get('candidate_id'),tuple(sorted(d['served_to']))) for d in option['dishes']))
            if key in combinations:checked['errors'].append('指定菜系下的方案主菜组合完全重复')
            combinations.append(key)
    if obj.get('status')=='ok' and not 1<=len(obj['options'])<=3:checked['errors'].append('有效方案数必须为1至3')
    if checked['errors']:return checked
    profiles={p['member_id']:p for p in inp['profiles']}
    catalogue={c['candidate_id']:c for c in inp.get('takeout_candidates',[])}
    computed=[]
    for option in obj['options']:
        for m in option['member_servings']:
            if m['kcal_min'] is not None or m['kcal_max'] is not None:
                checked['errors'].append('尚未实现独立营养计算，禁止模型输出热量数字，即使传入参考对象')
        for d in option['dishes']:
            ingredients=(catalogue[d['candidate_id']]['main_ingredients'] if inp['mode'].endswith('takeout') else [i['name'] for i in d['ingredients']])
            for mid in d['served_to']:
                hc=profiles[mid]['hard_constraints'];blocked=(hc.get('allergies') or [])+(hc.get('excluded_ingredients') or [])
                if any(contains_food(b,i) for b in blocked for i in ingredients):checked['errors'].append(option['id']+'｜'+mid+'：已知禁用食材或常见衍生成分命中')
            if inp['mode'].endswith('cook') and inp['current_request'].get('allow_purchase') is False:
                avail=(inp['current_request'].get('available_ingredients') or [])+(inp['current_request'].get('pantry_items') or [])
                for i in d['ingredients']:
                    if not any(contains_food(a,i['name']) for a in avail):checked['errors'].append('未提供且禁止补购的食材:'+i['name'])
            if inp['mode'].endswith('cook'):
                text=' '.join(d['steps'])
                if re.search(r'加.{0,3}水|焯水',text) and not any(i in ['水','清水','饮用水'] for i in ingredients):
                    checked['errors'].append(option['id']+'｜'+d['id']+'：步骤使用水但该菜食材表未列水')
                for seasoning in ['盐','生抽','酱油','蚝油','糖','葱','姜','蒜','胡椒']:
                    if seasoning in text and not any(seasoning in i for i in ingredients):
                        checked['errors'].append(option['id']+'｜'+d['id']+'：步骤使用未列调料'+seasoning)
        for mid,p in profiles.items():
            foods=[i for d in option['dishes'] if mid in d['served_to'] for i in (catalogue[d['candidate_id']]['main_ingredients'] if inp['mode'].endswith('takeout') else [i['name'] for i in d['ingredients']])]
            for like in p['preferences'].get('likes',[]):
                if like in KNOWN_LIKES and not any(contains_food(like,i) for i in foods):
                    computed.append(f"{option['id']}｜{mid}：已知食材未包含偏好的{like}。")
            if '喜欢辣' in p['preferences'].get('spice','') and not any(re.search(r'辣椒|辣酱|辣油',i) for i in foods):
                computed.append(f"{option['id']}｜{mid}：已知食材未包含辣味配料，辣味偏好未被确认满足。")
    if obj.get('status')=='ok':
        if checked['result']['unmet_preferences']!=computed:
            checked['normalizations'].append('未满足偏好说明按已知食材逐方案计算，模型原文保留')
        checked['result']['unmet_preferences']=computed
    if obj.get('status')=='ok' and len(obj['options'])<3:
        checked['result']['warnings'].append('本次仅提供'+str(len(obj['options']))+'个通过当前检查的方案；不为凑数放宽限制。')
    checked['errors']=list(dict.fromkeys(checked['errors']))
    return checked

def parse_and_check(text,inp):
    try:
        def reject_constant(x):raise ValueError('非标准JSON常量')
        def unique_pairs(pairs):
            d={}
            for k,v in pairs:
                if k in d:raise ValueError('重复JSON键')
                d[k]=v
            return d
        obj=json.loads(text,parse_constant=reject_constant,object_pairs_hook=unique_pairs)
    except (ValueError,TypeError):return None,dict(errors=['不是严格JSON，或含重复键/非有限常量'],review_flags=[],normalizations=[],result=None)
    return obj,check_v14(obj,inp)
