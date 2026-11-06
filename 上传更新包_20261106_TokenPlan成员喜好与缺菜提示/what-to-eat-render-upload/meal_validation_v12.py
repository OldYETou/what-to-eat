"""v1.2：结构先检查、候选白名单、逐成员明确限制；不验证真实商家配方。"""
import copy
import json
import re
from meal_validation import validate_and_prepare, number


def preflight(inp):
    profiles=inp.get('profiles',[])
    ids=[x.get('member_id') for x in profiles]
    if not ids or any(not isinstance(x,str) or not x for x in ids) or len(set(ids))!=len(ids):
        return 'invalid_input'
    if inp.get('room') and set(inp['room'].get('members',[]))!=set(ids):
        return 'invalid_input'
    ctx=inp.get('generation_context',{})
    if ctx.get('stale') or (inp.get('room') and ctx.get('room_revision')!=inp['room'].get('revision')):
        return 'stale_input'
    return None


def check_v12(obj,inp):
    errors=[];review=[]
    if not isinstance(obj,dict):
        return dict(errors=['顶层不是对象'],review_flags=[],normalizations=[],result=None)
    if obj.get('schema_version')!='1.2': errors.append('版本不为1.2')
    if preflight(inp): errors.append('输入已过期或不完整，后端应在调用前拦截')
    # 先检查可能导致旧验证器异常的结构，拒绝而不是吞掉格式错误。
    opts=obj.get('options')
    if not isinstance(opts,list): errors.append('options必须为数组')
    for o in opts if isinstance(opts,list) else []:
        if not isinstance(o,dict): errors.append('方案不是对象');continue
        for k in ['id','title','reason']:
            if not isinstance(o.get(k),str) or not o[k]: errors.append('方案缺少字符串:'+k)
        if not isinstance(o.get('member_servings'),list) or not isinstance(o.get('dishes'),list):
            errors.append('成员或菜品数组缺失');continue
        for m in o['member_servings']:
            if not isinstance(m,dict): errors.append('成员不是对象');continue
            for k in ['member_id','portion_note','calorie_basis','target_match']:
                if not isinstance(m.get(k),str): errors.append('成员缺少字符串:'+k)
            for k in ['kcal_min','kcal_max','notes']:
                if k not in m: errors.append('成员缺少字段:'+k)
            if not isinstance(m.get('notes'),list) or any(not isinstance(x,str) for x in m.get('notes',[])):
                errors.append('成员notes必须是字符串数组')
        for d in o['dishes']:
            if not isinstance(d,dict): errors.append('菜品不是对象');continue
            if not isinstance(d.get('name'),str) or not d['name']: errors.append('菜名缺失')
            for k in ['served_to','ingredients','steps','order_notes']:
                if not isinstance(d.get(k),list): errors.append('菜品字段缺失:'+k)
            for k in ['served_to','steps','order_notes']:
                if isinstance(d.get(k),list) and any(not isinstance(v,str) or not v.strip() for v in d[k]):
                    errors.append('菜品'+k+'只能含非空字符串，不能含步骤对象或数字')
            for i in d.get('ingredients',[]) if isinstance(d.get('ingredients'),list) else []:
                if not isinstance(i,dict):errors.append('食材不是对象');continue
                for k in ['name','unit','weight_state']:
                    if not isinstance(i.get(k),str) or not i[k]:errors.append('食材字段缺失:'+k)
    if errors:
        return dict(errors=list(dict.fromkeys(errors)),review_flags=[],normalizations=[],result=copy.deepcopy(obj))
    adapted=copy.deepcopy(obj);adapted['schema_version']='1.1'
    result=validate_and_prepare(adapted,inp)
    result['result']['schema_version']='1.2'
    result['errors']=[x for x in result['errors'] if '版本或模式错误' not in x]
    if obj.get('mode')!=inp['mode']: result['errors'].append('模式错误')
    if obj.get('status') in ['conflict','cannot_recommend'] and re.search(r'偏好|喜欢',obj.get('message','')):
        result['review_flags'].append('拒绝理由涉及软偏好，需复核是否误判无解')
    catalogue={c['candidate_id']:c for c in inp.get('takeout_candidates',[])}
    profiles={p['member_id']:p for p in inp['profiles']}
    group=inp['mode']=='group_takeout'
    seen=[]
    for n,o in enumerate(opts,1):
        tag=f'方案{n}:'
        if inp['mode'].endswith('takeout'):
            groups=set();families=set()
            for d in o['dishes']:
                candidate=catalogue.get(d.get('candidate_id'))
                if not candidate:
                    result['errors'].append(tag+'候选ID不存在或已被拒绝');continue
                groups.add(candidate['cuisine_group']);families.add(candidate['family'])
                if d['name']!=candidate['name']:result['errors'].append(tag+'候选被改名或拼接')
                if len(d['order_notes'])>2:result['errors'].append(tag+'点单建议超过两条')
                if inp['current_request'].get('exclude_fried') and candidate['fried']:
                    result['errors'].append(tag+'禁止油炸却选油炸候选')
                if candidate['family'] in inp.get('rejected_family_ids',[]):
                    result['errors'].append(tag+'重复已拒绝餐食类别')
                for mid in d['served_to']:
                    if mid not in profiles:continue
                    profile=profiles[mid]
                    hc=profile.get('hard_constraints',{})
                    blocked=(hc.get('allergies') or [])+(hc.get('excluded_ingredients') or [])
                    if any(b in ing for b in blocked for ing in candidate['main_ingredients']):
                        result['errors'].append(tag+mid+'的标准候选含明确禁用主食材')
                    if re.search(r'不(?:吃)?辣',profile.get('preferences',{}).get('spice','')) and candidate['spicy_default']:
                        result['errors'].append(tag+mid+'不辣但候选标准款含辣')
            if len(groups)!=1 or o.get('cuisine_type') not in groups:
                result['errors'].append(tag+'餐饮类型不一致')
            if not group and (len(o['dishes'])!=1 or len(families)!=1):
                result['errors'].append(tag+'个人外卖只能选一个整餐候选')
            key=o.get('cuisine_type') if group else tuple(sorted(families))
            if key in seen:result['errors'].append(tag+'本轮类别重复')
            seen.append(key)
            text=json.dumps(o,ensure_ascii=False)
            if re.search(r'去部分肥肉|去肥|挑瘦|改.*腌制|选择纯鸡胸.*规避牛肉',text):
                result['review_flags'].append(tag+'仍有不自然的配方或定制推断')
        else:
            for d in o['dishes']:
                if d.get('candidate_id') is not None:result['errors'].append(tag+'做饭candidate_id应为null')
                if d['order_notes']:result['errors'].append(tag+'做饭不能混点单建议')
                for mid in d['served_to']:
                    profile=profiles.get(mid,{})
                    if re.search(r'不(?:吃)?辣',profile.get('preferences',{}).get('spice','')):
                        if any(re.search(r'辣椒|辣油|辣酱|小米辣|干辣椒',i['name']) for i in d['ingredients']):
                            result['errors'].append(tag+mid+'的共享食物含辣味食材')
                if inp['current_request'].get('allow_purchase') is False:
                    pantry=inp['current_request'].get('pantry_items',[])
                    available=inp['current_request'].get('available_ingredients',[])+pantry
                    for i in d['ingredients']:
                        name=i['name']
                        if not any(name==a or (len(a)>=2 and a in name) or (len(name)>=2 and name in a) for a in available):
                            result['errors'].append(tag+'不准补购却使用未提供食材:'+name)
        for m in o['member_servings']:
            if inp.get('nutrition_reference') is None and (m.get('kcal_min') is not None or m.get('kcal_max') is not None):
                result['errors'].append(tag+'缺少独立营养依据，不能展示模型编写的热量数值')
            if m['calorie_basis'] not in ['常见份量的粗略估算，未核实配方','无法估算']:
                result['errors'].append(tag+'热量依据不是约定的诚实估算标签')
            target=profiles.get(m['member_id'],{}).get('meal_calorie_target') or {}
            if target and inp.get('nutrition_reference') is None and m.get('kcal_min')==target.get('min') and m.get('kcal_max')==target.get('max'):
                result['review_flags'].append(tag+m['member_id']+':估算区间恰好复制目标，需独立依据复核')
            if m.get('kcal_min') is None and m.get('kcal_max') is None:
                prepared=next(x for x in result['result']['options'][n-1]['member_servings'] if x['member_id']==m['member_id'])
                if prepared['calorie_basis']!='无法估算':
                    prepared['calorie_basis']='无法估算'
                    result['normalizations'].append(tag+m['member_id']+':无数值时依据标签改为无法估算')
                if profiles.get(m['member_id'],{}).get('meal_calorie_target'):
                    result['review_flags'].append(tag+m['member_id']+':热量未知，尚不能判断是否接近目标')
    result['errors']=list(dict.fromkeys(result['errors']))
    if inp['mode'].endswith('takeout'):
        for mid in profiles:
            all_chicken=bool(opts) and all(any(
                mid in d.get('served_to',[]) and '鸡肉' in catalogue.get(d.get('candidate_id'),{}).get('main_ingredients',[])
                for d in o.get('dishes',[])) for o in opts)
            if all_chicken and any(mid in s and re.search(r'未(?:获得|满足).*鸡肉',s)
                                   for s in obj.get('unmet_preferences',[])):
                result['review_flags'].append(mid+':未满足鸡肉偏好说明与全轮实际点单不一致')
    result['review_flags']=list(dict.fromkeys(result['review_flags']))
    return result
