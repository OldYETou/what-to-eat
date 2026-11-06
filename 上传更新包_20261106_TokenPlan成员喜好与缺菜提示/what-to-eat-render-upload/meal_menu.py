"""三套菜单规划：费用为可配置分配额度，不是店铺报价。"""
import copy,hashlib
from meal_budget import budget_context

ROLE_LABELS={'meal_set':'主餐','main':'主菜','vegetable':'配菜','soup':'汤','staple':'主食','dessert':'甜点','drink':'饮品'}

PROTEINS={'羊肉','牛肉','鸡肉','猪肉','鱼','鱼肉','鸭肉','鹅肉','鸡蛋','豆腐','大豆'}
def protein_signature(candidate):
    return tuple(sorted(set(candidate.get('main_ingredients',[])) & PROTEINS))

def self_contained(candidate):
    return any(x in candidate.get('name','') for x in ['火锅','烤肉拼盘','多道式','多部位','主题多菜'])

def prepare_menu(inp):
    out=copy.deepcopy(inp)
    if not out['mode'].endswith('takeout'):return out
    candidates=out.get('takeout_candidates',[])
    # 历史回放继续按当时契约验证，不静默重写原始样本。
    if not any(c.get('catalogue_version')=='menu-components-1' for c in candidates):return out
    candidates[:]=[c for c in candidates if c.get('course','meal_set')=='meal_set']
    people=len(out['profiles']);ctx=budget_context(out);meal=out['current_request'].get('meal','晚餐')
    max_per_person=2 if meal=='加餐' else 3 if meal=='早餐' else 4 if ctx['planning_band'] in ['unspecified','everyday','standard'] else 5
    plan=dict(enabled=True,option_meaning='三个完整用餐方向，不是三道菜，也不是让用户把三个方案全吃',people=people,
              max_items_per_person=max_per_person,max_total_dishes=min(people*2+3,12),
              max_full_meal_sets_per_person=1,
              budget_currency=ctx['currency'],whole_meal_budget=(ctx['amount']*people if ctx['scope']=='per_person' else ctx['amount']) if ctx['amount'] is not None else None,
              budget_reference_only=True)
    out['current_request']['menu_plan']=plan
    # 不改变已有主餐含义；配菜与汤另外列出，不能把多份盖饭当作一人菜单。
    for c in candidates:
        c.setdefault('course','meal_set')
        c.setdefault('includes_staple',any(x in c['main_ingredients'] for x in ['米饭','大米','粉干','面条','河粉','土豆','面粉']))
    cuisines=list(dict.fromkeys(c['cuisine_group'] for c in candidates))
    from meal_validation_v14 import contains_food
    for cuisine in cuisines:
        prefix='gd_' if cuisine.startswith('粤') else 'menu_'
        token=hashlib.sha256(cuisine.encode()).hexdigest()[:8]
        soup=('soup','蔬菜汤小份',['蔬菜','水']) if '西式' in cuisine else ('soup','味噌汤小份',['大豆','水']) if '日式' in cuisine else ('soup','冬瓜清汤小份',['冬瓜','水'])
        extras=[('vegetable','时蔬小份',['蔬菜']),soup,('staple','白米饭',['米饭']),('dessert','水果小份',['水果'])]
        if meal not in ['早餐','加餐'] and ctx['planning_band'] in ['flexible','experience']:
            if cuisine=='粤式烧味':extras += [('main','叉烧小份',['猪肉']),('main','烧鸭小份',['鸭肉']),('main','白切鸡小份',['鸡肉'])]
            elif '日式' in cuisine:extras += [('main','烤鸡肉小份',['鸡肉']),('main','烤鱼小份',['鱼'])]
            elif '西式' in cuisine:extras += [('main','煎牛肉小份',['牛肉']),('main','烤鸡肉小份',['鸡肉'])]
            else:extras += [('main','番茄炖牛肉小份',['牛肉','番茄']),('main','香菇蒸鸡小份',['鸡肉','香菇']),('main','清蒸鱼小份',['鱼'])]
        for index,(role,name,foods) in enumerate(extras):
            if meal=='加餐' and role in ['soup','staple']:continue
            # 不重复要求另外点一份白饭：只有不含主食的方向才给主食候选。
            mains=[c for c in candidates if c['cuisine_group']==cuisine and c.get('course')=='meal_set']
            if role=='staple' and mains and all(c['includes_staple'] for c in mains):continue
            if any(contains_food(b,i) for p in out['profiles'] for b in (p['hard_constraints'].get('allergies') or [])+(p['hard_constraints'].get('excluded_ingredients') or [])+out['current_request'].get('session_excluded_ingredients',[]) for i in foods):continue
            cid=prefix+token+'_'+role+'_'+str(index)
            candidates.append(dict(candidate_id=cid,name=name,family=cid,cuisine_group=cuisine,main_ingredients=foods,
                fried=False,spicy_default=False,recipe_verified=False,availability_verified=False,meat_role='配菜',
                catalogue_version='menu-components-1',course=role,includes_staple=role=='staple',suggested_structure=[]))
    from meal_prices import price_context,reference_price
    pricing=price_context(out)
    out['current_request']['menu_plan']['price_context']=pricing
    for c in candidates:c['reference_price']=reference_price(c,pricing)
    return out

def check_menu(obj,inp,checked):
    plan=inp['current_request'].get('menu_plan',{})
    if not plan.get('enabled') or checked['errors'] or obj.get('status')!='ok':return checked
    catalogue={c['candidate_id']:c for c in inp['takeout_candidates']}
    totals=[];directions=[];primary_proteins=[]
    requested_dishes=set(inp['current_request'].get('requested_dish_ids',[]))
    for option in obj['options']:
        tag=option['id']
        if len(option['dishes'])>plan['max_total_dishes']:checked['errors'].append(tag+'：整套菜品过多，请按人数合并小份或共享菜')
        selected=[]
        for dish in option['dishes']:
            c=catalogue[dish['candidate_id']]
            selected.append((dish,c))
        primary_proteins.append([c for d,c in selected if c.get('course','meal_set')=='meal_set'])
        if requested_dishes and not any(c['candidate_id'] in requested_dishes for d,c in selected if c.get('course','meal_set')=='meal_set'):
            checked['errors'].append(tag+'：未提供本次明确指定的菜，不得用其他主餐或点单备注冒充满足')
        ids=[d['candidate_id'] for d in option['dishes']]
        if len(ids)!=len(set(ids)):checked['errors'].append(tag+'：同一菜品请合并份量，不重复列单')
        key=tuple(sorted((c['family'],tuple(sorted(d['served_to']))) for d,c in selected if c.get('course','meal_set') in ['meal_set','main']))
        if key in directions:checked['errors'].append(tag+'：只换配菜不能把相同主餐当成新方向')
        directions.append(key)
        for profile in inp['profiles']:
            mid=profile['member_id'];mine=[(d,c) for d,c in selected if mid in d['served_to']]
            full=[c for d,c in mine if c.get('course','meal_set')=='meal_set']
            if any(self_contained(c) for c in full) and any(c.get('course')=='main' for d,c in mine):
                checked['errors'].append(tag+'｜'+mid+'：火锅、拼盘或多道式主餐已自成一餐，不再外配另一道肉类主菜；丰富程度在原餐型内体现')
            if any('火锅' in c['name'] for c in full) and any(c.get('course')=='soup' for d,c in mine):
                checked['errors'].append(tag+'｜'+mid+'：火锅已有汤底，不默认另配一碗汤')
            for d,c in mine:
                if c.get('course')=='main' and any(set(protein_signature(c)) & set(protein_signature(f)) for f in full):
                    checked['errors'].append(tag+'｜'+mid+'：额外肉菜重复主餐主要肉类，不为凑预算再点同种肉')
            if len(full)>1:checked['errors'].append(tag+'｜'+mid+'：不能把多份完整主餐作为一人一顿')
            if sum(c.get('course')=='main' for d,c in mine)>1:checked['errors'].append(tag+'｜'+mid+'：额外肉菜过多，优先小份或共享')
            if not full:checked['errors'].append(tag+'｜'+mid+'：菜单不能只有配菜或汤，需有主餐')
            if len(mine)>plan['max_items_per_person']:checked['errors'].append(tag+'｜'+mid+'：该成员分到的菜品过多')
            if any(c.get('includes_staple') for c in full) and any(c.get('course')=='staple' for d,c in mine):
                checked['errors'].append(tag+'｜'+mid+'：主餐已经含主食，不能默认再加一份米饭')
        # 按菜品普通参考区间合计，不把预算按百分比抬成菜价。
        total=plan['whole_meal_budget']
        if total is not None:
            amounts=[]
            from meal_prices import price_context,reference_price
            context=price_context(inp)
            for dish,c in selected:
                ref=reference_price(c,context)
                if ref is None:continue
                count=len(dish['served_to'])
                amounts.append(dict(dish_id=dish['id'],name=dish['name'],
                    reference_min=ref['min']*count,reference_max=ref['max']*count,
                    
                    people=count,basis=ref['basis']))
            low=sum(x['reference_min'] for x in amounts);high=sum(x['reference_max'] for x in amounts)
            totals.append(dict(option_id=tag,currency=plan['budget_currency'],budget=total,
                items=amounts,reference_min=low,reference_max=high,
                price_available=context['supported'],budget_may_exceed=high>total,
                reference_only=True))
    # 只在没有本次指定食材、且可行池确有替代蛋白时检查三方向轮换。
    from takeout_candidates import current_food_intent
    if inp['mode']=='personal_takeout' and len(primary_proteins)>=3 and not current_food_intent(inp)[0] and not requested_dishes:
        shared=set.intersection(*(set().union(*(set(protein_signature(c)) for c in menu)) for menu in primary_proteins))
        for food in shared:
            if any(c.get('course')=='meal_set' and food not in protein_signature(c) for c in catalogue.values()):
                checked['errors'].append('长期喜好不是必吃要求：三个方向不能全部围绕'+food+'，请至少保留一个不同主要食材的可行方向')
    checked['menu_budget_plans']=totals
    # 使用现有字段展示，不向结构契约塞入未定义的价格字段。
    if not checked['errors']:
        for option in checked['result']['options']:
            entry=next((x for x in totals if x['option_id']==option['id']),None)
            if entry:
                if entry['price_available']:
                    parts='；'.join(x['name']+' '+str(x['reference_min'])+'–'+str(x['reference_max']) for x in entry['items'])
                    option['reason']+=' 普通餐饮粗略参考（'+entry['currency']+'，非店铺报价）：'+parts+'；整套约'+str(entry['reference_min'])+'–'+str(entry['reference_max'])+'。'
                    if entry['budget_may_exceed']:option['reason']+=' 参考区间可能超过本次预算，请核价后调整；不能保证预算内可买到。'
                else:
                    option['reason']+=' 当前地区与币种不匹配，暂不显示价格参考；请选择当地币种或确认用餐地区。'
        checked['result']['warnings'].append('价格为普通餐饮粗略参考，部分为产品估算，非店铺报价；不随总预算抬高单菜价格。按各食用者一人份保守合计，共享实际份量、配送费及服务费须核实；不要求花满预算。')
    return checked
