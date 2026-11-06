"""原型测试用的人工餐食类型表；不是商家库存或已核验营养库。"""
DATA=[
 ('cn_white_chicken','白切鸡饭','白切鸡饭类','中式快餐',['鸡肉','米饭'],False),
 ('cn_soy_chicken','豉油鸡饭','酱油鸡饭类','中式快餐',['鸡肉','米饭'],False),
 ('cn_steam_chicken','香菇蒸鸡饭','滑鸡蒸鸡类','中式快餐',['鸡肉','米饭','香菇'],False),
 ('cn_tomato_egg','番茄鸡蛋盖饭','番茄蛋饭类','中式快餐',['鸡蛋','番茄','米饭'],False),
 ('cn_mapo_tofu','麻婆豆腐饭','麻婆豆腐饭类','中式快餐',['豆腐','肉末','米饭','辣椒'],False),
 ('cn_fish_rice','清蒸鱼配米饭','清蒸鱼饭类','中式快餐',['鱼','米饭'],False),
 ('jp_teriyaki','照烧鸡肉饭','照烧鸡类','日式简餐',['鸡肉','米饭'],False),
 ('jp_oyakodon','亲子丼','鸡肉滑蛋饭类','日式简餐',['鸡肉','鸡蛋','米饭'],False),
 ('jp_fish','烤鲭鱼定食','烤鱼饭类','日式简餐',['鱼','米饭'],False),
 ('jp_pork','炸猪排饭','炸猪排饭类','日式简餐',['猪肉','米饭'],True),
 ('western_chicken','烤鸡配米饭','烤鸡饭类','西式简餐',['鸡肉','米饭'],False),
 ('western_fish','煎鱼配米饭','煎鱼饭类','西式简餐',['鱼','米饭'],False),
 ('western_pork','煎猪扒配米饭','煎猪扒饭类','西式简餐',['猪肉','米饭'],False),
 ('cn_fried_chicken','炸鸡腿饭','炸鸡饭类','中式快餐',['鸡肉','米饭'],True),
 ('cn_beef_fengan_soup','牛肉汤粉干','牛肉汤粉干类','中式快餐',['牛肉','粉干'],False),
 ('cn_beef_fengan_stir','牛肉炒粉干','牛肉炒粉干类','中式快餐',['牛肉','粉干'],False),
 ('cn_beef_fengan_mix','牛肉拌粉干','牛肉拌粉干类','中式快餐',['牛肉','粉干'],False),
 ('cn_beef_noodles','牛肉面','牛肉面类','中式快餐',['牛肉','面条'],False),
 ('cn_beef_rice','牛肉盖饭','牛肉饭类','中式快餐',['牛肉','米饭'],False),
 ('cn_beef_plate_rice','小炒牛肉盖饭','小炒牛肉饭类','中式快餐',['牛肉','米饭','辣椒'],False),
 ('cn_beef_brisket_rice','番茄牛腩饭','炖牛腩饭类','中式快餐',['牛肉','番茄','米饭'],False),
 ('cn_beef_hotpot','牛肉火锅套餐','牛肉火锅类','中式快餐',['牛肉','蔬菜'],False),
 ('western_beef_steak','牛排套餐','牛排类','西式简餐',['牛肉','土豆'],False),
 ('western_thick_steak','厚切牛排套餐','厚切牛排类','西式简餐',['牛肉','土豆','蔬菜'],False),
 ('cn_beef_hotpot_platter','牛肉火锅拼盘套餐','牛肉火锅拼盘类','中式快餐',['牛肉','蔬菜','米饭'],False),
 ('jp_grilled_meat_platter','烤肉拼盘套餐','烤肉拼盘类','日式简餐',['牛肉','猪肉','蔬菜','米饭'],False),
 ('western_steak_courses','牛排多道式套餐','牛排多道式类','西式简餐',['牛肉','蔬菜','土豆'],False),
 ('jp_yakiniku_courses','日式烧肉多部位套餐','烧肉多部位类','日式简餐',['牛肉','猪肉','蔬菜','米饭'],False),
 ('cn_beef_feast','牛肉主题多菜套餐','牛肉多菜类','中式快餐',['牛肉','蔬菜','米饭'],False),
 ('western_roast_chicken_combo','烤鸡组合套餐','烤鸡组合类','西式简餐',['鸡肉','土豆','蔬菜'],False),
 ('cn_chicken_hotpot_combo','鸡肉火锅套餐','鸡肉火锅类','中式快餐',['鸡肉','蔬菜','米饭'],False),
 ('jp_chicken_grill_combo','日式鸡肉烧烤套餐','鸡肉烧烤类','日式简餐',['鸡肉','蔬菜','米饭'],False),
 ('western_chicken_courses','烤鸡多道式套餐','烤鸡多道式类','西式简餐',['鸡肉','蔬菜','土豆'],False),
 ('cn_chicken_feast','鸡肉主题多菜套餐','鸡肉多菜类','中式快餐',['鸡肉','蔬菜','米饭'],False),
 ('jp_chicken_courses','日式鸡肉多部位套餐','鸡肉多部位类','日式简餐',['鸡肉','蔬菜','米饭'],False),
 ('breakfast_beef_buns','牛肉包子配豆浆','牛肉包子早餐类','中式快餐',['牛肉','面粉','大豆'],False),
 ('breakfast_beef_porridge','牛肉粥配鸡蛋','牛肉粥早餐类','中式快餐',['牛肉','大米','鸡蛋'],False),
 ('breakfast_egg_wrap','鸡蛋饼配豆浆','蛋饼早餐类','中式快餐',['鸡蛋','面粉','大豆'],False),
 ('breakfast_chicken_sandwich','鸡肉三明治配牛奶','鸡肉三明治早餐类','西式简餐',['鸡肉','面粉','牛奶'],False),
 ('breakfast_chicken_porridge','鸡丝粥配鸡蛋','鸡丝粥早餐类','中式快餐',['鸡肉','大米','鸡蛋'],False),
 ('breakfast_fish_porridge','鱼片粥配包点','鱼片粥早餐类','中式快餐',['鱼','大米','面粉'],False),
 ('snack_beef_bun','牛肉包子','牛肉包点加餐类','中式快餐',['牛肉','面粉'],False),
 ('snack_egg','鸡蛋配豆浆','鸡蛋豆浆加餐类','中式快餐',['鸡蛋','大豆'],False),
 ('snack_chicken_sandwich','鸡肉三明治','鸡肉三明治加餐类','西式简餐',['鸡肉','面粉'],False),
 ('dinner_beef_stir_set','小炒牛肉套餐','小炒牛肉晚餐类','中式快餐',['牛肉','米饭','蔬菜'],False),
 ('dinner_beef_brisket_set','番茄牛腩套餐','番茄牛腩晚餐类','中式快餐',['牛肉','番茄','米饭','蔬菜'],False),
 ('dinner_chicken_set','香菇蒸鸡套餐','蒸鸡晚餐类','中式快餐',['鸡肉','香菇','米饭','蔬菜'],False),
 ('gd_char_siu','叉烧饭','叉烧饭类','粤式烧味',['猪肉','米饭'],False),
 ('gd_roast_duck','烧鸭饭','烧鸭饭类','粤式烧味',['鸭肉','米饭'],False),
 ('gd_roast_goose','烧鹅饭','烧鹅饭类','粤式烧味',['鹅肉','米饭'],False),
 ('gd_soy_chicken','豉油鸡饭','酱油鸡饭类','粤式烧味',['鸡肉','米饭'],False),
 ('gd_white_chicken','白切鸡饭','白切鸡饭类','粤式烧味',['鸡肉','米饭'],False),
 ('gd_beef_chow_fun','干炒牛河','干炒牛河类','粤式粥粉面饭',['牛肉','河粉'],False),
 ('gd_beef_brisket_noodles','牛腩河粉','牛腩河粉类','粤式粥粉面饭',['牛肉','河粉'],False),
 ('gd_fish_congee','鱼片粥','鱼片粥类','粤式粥粉面饭',['鱼','大米'],False),
 ('gd_pork_congee','瘦肉粥','瘦肉粥类','粤式粥粉面饭',['猪肉','大米'],False),
 ('gd_beef_stir','豉椒牛肉饭','豉椒牛肉饭类','粤式家常',['牛肉','米饭','辣椒'],False),
 ('gd_steamed_fish','清蒸鱼套餐','清蒸鱼套餐类','粤式家常',['鱼','米饭','蔬菜'],False),
 ('gd_pork_tofu','肉末蒸豆腐套餐','肉末蒸豆腐类','粤式家常',['猪肉','豆腐','米饭'],False),
 ('gd_steam_chicken','香菇蒸鸡套餐','蒸鸡粤式类','粤式家常',['鸡肉','香菇','米饭','蔬菜'],False),
 ('gd_breakfast_beef_cheungfun','牛肉肠粉','牛肉肠粉类','粤式粥粉面饭',['牛肉','大米'],False),
 ('gd_breakfast_egg_cheungfun','鸡蛋肠粉','鸡蛋肠粉类','粤式粥粉面饭',['鸡蛋','大米'],False)]

# 羊肉餐型：普通正餐、早餐加餐和不同预算体验，均为点餐方向而非实际菜单。
DATA += [
 ('cn_lamb_noodles','羊肉汤面','羊肉汤面类','中式快餐',['羊肉','面条'],False),
 ('cn_lamb_rice','孜然羊肉盖饭','孜然羊肉饭类','中式快餐',['羊肉','米饭'],False),
 ('dinner_lamb_scallion_set','葱爆羊肉套餐','葱爆羊肉类','中式快餐',['羊肉','大葱','米饭','蔬菜'],False),
 ('dinner_lamb_radish_set','羊肉炖萝卜套餐','羊肉炖萝卜类','中式快餐',['羊肉','白萝卜','米饭'],False),
 ('dinner_lamb_cumin_set','孜然羊肉套餐','孜然羊肉套餐类','中式快餐',['羊肉','米饭','蔬菜'],False),
 ('cn_lamb_hotpot_combo','羊肉火锅套餐','羊肉火锅类','中式快餐',['羊肉','蔬菜','米饭'],False),
 ('jp_lamb_grill_combo','日式烤羊肉套餐','日式烤羊肉类','日式简餐',['羊肉','蔬菜','米饭'],False),
 ('western_lamb_chops_combo','烤羊排套餐','烤羊排类','西式简餐',['羊肉','土豆','蔬菜'],False),
 ('cn_lamb_feast','羊肉主题多菜套餐','羊肉多菜类','中式快餐',['羊肉','蔬菜','米饭'],False),
 ('jp_lamb_courses','日式羊肉烧烤多道式套餐','羊肉烧烤多道式类','日式简餐',['羊肉','蔬菜','米饭'],False),
 ('western_lamb_courses','羊排多道式套餐','羊排多道式类','西式简餐',['羊肉','土豆','蔬菜'],False),
 ('breakfast_lamb_soup_bread','羊肉汤配烧饼','羊肉汤烧饼早餐类','中式快餐',['羊肉','面粉'],False),
 ('breakfast_lamb_buns','羊肉包子配豆浆','羊肉包子早餐类','中式快餐',['羊肉','面粉','大豆'],False),
 ('snack_lamb_bun','羊肉包子','羊肉包点加餐类','中式快餐',['羊肉','面粉'],False),
]

BREAKFAST_IDS={i for i,n,f,c,ingredients,fried in DATA if i.startswith(('breakfast_','gd_breakfast_'))}|{'cn_beef_fengan_soup','cn_beef_noodles','gd_fish_congee','gd_pork_congee'}
SNACK_IDS={i for i,n,f,c,ingredients,fried in DATA if i.startswith('snack_')}
DINNER_IDS={i for i,n,f,c,ingredients,fried in DATA if i.startswith('dinner_')}

MEAT_MAIN={'cn_beef_plate_rice','cn_beef_brisket_rice','cn_beef_hotpot','western_beef_steak','jp_pork','western_pork','western_chicken','cn_fried_chicken','western_thick_steak','cn_beef_hotpot_platter','jp_grilled_meat_platter'}
EXPANDED_MEAL={'western_thick_steak','cn_beef_hotpot_platter','jp_grilled_meat_platter'}
EXPERIENCE_MEAL={'western_steak_courses','jp_yakiniku_courses','cn_beef_feast'}
EXPANDED_MEAL.update({'western_roast_chicken_combo','cn_chicken_hotpot_combo','jp_chicken_grill_combo'})
EXPERIENCE_MEAL.update({'western_chicken_courses','cn_chicken_feast','jp_chicken_courses'})
MEAT_MAIN.update(EXPANDED_MEAL)
MEAT_MAIN.update(EXPERIENCE_MEAL)
EXPANDED_MEAL.update({'cn_lamb_hotpot_combo','jp_lamb_grill_combo','western_lamb_chops_combo'})
EXPERIENCE_MEAL.update({'cn_lamb_feast','jp_lamb_courses','western_lamb_courses'})
MEAT_MAIN.update(EXPANDED_MEAL|EXPERIENCE_MEAL)
MEAT_MAIN.update({'cn_lamb_noodles','cn_lamb_rice'})
MEAT_MAIN.update(DINNER_IDS)
MEAT_MAIN.update({'gd_char_siu','gd_roast_duck','gd_roast_goose','gd_soy_chicken','gd_white_chicken','gd_beef_stir','gd_steamed_fish','gd_pork_tofu','gd_steam_chicken'})
MEAL_STRUCTURE={
 'cn_lamb_feast':['羊肉主菜','不同做法羊肉配菜','时蔬','汤与主食'],
 'jp_lamb_courses':['羊肉烧烤','蔬菜配菜','主食','汤或小菜'],
 'western_lamb_courses':['前菜或汤','羊排主菜','时蔬配菜','甜点可询问'],
 'western_steak_courses':['前菜或汤','牛排主菜','时蔬配菜','甜点可询问'],
 'jp_yakiniku_courses':['不同部位的烧肉组合','蔬菜配菜','主食','汤或小菜'],
 'cn_beef_feast':['牛肉主菜','另一种做法的牛肉菜','时蔬','汤与主食'],
 'western_chicken_courses':['前菜或汤','烤鸡主菜','配菜','甜点可询问'],
 'cn_chicken_feast':['鸡肉主菜','不同做法鸡肉配菜','时蔬','汤与主食'],
 'jp_chicken_courses':['不同部位鸡肉烧烤','蔬菜','小菜','主食']}


def current_dish_intent(inp):
    """识别候选表中的具体菜名；最新反馈覆盖初始选择，否定不当成想吃。"""
    import re
    wanted=[]
    aliases={'gd_beef_chow_fun':['干炒牛河','乾炒牛河','牛肉炒河粉','干炒牛肉河粉']}
    for text in [inp.get('current_request',{}).get('additional_notes') or '',inp.get('latest_feedback') or '']:
        found=[]
        for cid,name,*_ in DATA:
            for term in aliases.get(cid,[name]):
                for match in re.finditer(re.escape(term),text):
                    before=text[max(0,match.start()-12):match.start()]
                    if re.search(r'(?:不要|不吃|不想吃|别放|不来|换掉|不选|别推荐)(?:再|这道|这个|一份|个|的|\s)*$',before):
                        wanted=[x for x in wanted if x!=cid]
                        continue
                    # 明确要求、直接填写菜名，或上一明确要求并列的菜名。
                    if re.search(r'(?:想吃|要吃|就吃|只吃|改吃|换成|改成|来点|来份|来一份|要|点|今天吃|这次吃)(?:一份|个|的|\s)*$',before) or text.strip()==term or (found and re.search(r'(?:或|或者|和|、)\s*$',before)):
                        found.append(cid)
        if found:wanted=list(dict.fromkeys(found))
        elif current_food_intent({'current_request':{'additional_notes':text}})[0]:
            # 最新明确改吃另一食材时解除旧的具体菜名，不锁死旧选择。
            wanted=[]
    return wanted


def current_food_intent(inp):
    """有限食材表达解析；按本次初始要求→最新反馈更新，仅更改本次状态。"""
    import re
    request=inp.get('current_request',{})
    wanted=list(request.get('preferred_ingredients',[]))
    excluded=set(request.get('session_excluded_ingredients',[]))
    foods=['羊肉','鸡肉','牛肉','猪肉','鱼肉','豆腐','鸡蛋','粉干','面条']
    for text in [request.get('additional_notes') or '',inp.get('latest_feedback') or '']:
        new=[]
        for food in foods:
            terms=r'(?:羊肉|羊排|羔羊肉|羊腿肉)' if food=='羊肉' else re.escape(food)
            negative=re.search(r'(?:不要|不吃|不想吃|别放)'+terms,text)
            positive=re.search(r'(?:想吃|要吃|改吃|换成|来点|来份|今天吃|这次吃)'+terms,text)
            if negative:
                excluded.add(food);wanted=[w for w in wanted if w!=food]
            elif positive:
                new.append(food);excluded.discard(food)
        if new:wanted=new
    return wanted,sorted(excluded)


def prefer_personal_candidates(inp):
    """个人模式优先可匹配的明确食材；硬限制先行，缺偏好不改变原候选。"""
    import copy
    from meal_validation_v14 import contains_food
    from meal_region import prepare_region
    out=prepare_region(inp)
    from meal_budget import budget_context
    out['current_request']['budget_context']=budget_context(out)
    from meal_context import meal_context
    out['current_request']['meal_context']=meal_context(out)
    if out.get('mode')!='personal_takeout' or len(out.get('profiles',[]))!=1:return out
    import re
    request=out['current_request']
    text=' '.join(str(x or '') for x in [request.get('additional_notes'),out.get('latest_feedback')])
    wanted,session_excluded=current_food_intent(out)
    request['preferred_ingredients']=wanted
    request['session_excluded_ingredients']=session_excluded
    if re.search(r'爽吃肉|大口吃肉|肉多(?:点|一些|一点)?|多(?:点|一点|一些)肉|以肉为主',text):request['meat_focus']=True
    profile=out['profiles'][0];hc=profile['hard_constraints']
    blocked=(hc.get('allergies') or [])+(hc.get('excluded_ingredients') or [])+list(session_excluded)
    choices=[c for c in out.get('takeout_candidates',[]) if not any(contains_food(b,i) for b in blocked for i in c['main_ingredients'])]
    requested_dishes=current_dish_intent(out)
    request['requested_dish_ids']=requested_dishes
    if requested_dishes:
        # 具体菜名优先于餐次/预算餐型、长期喜好及肉类主菜软排序。
        out['takeout_candidates']=[c for c in choices if c['candidate_id'] in requested_dishes and not ('不吃辣' in profile['preferences'].get('spice','') and c['spicy_default'])]
        return out
    if request.get('meat_focus'):
        choices=[c for c in choices if c['candidate_id'] in MEAT_MAIN]
    if '不吃辣' in profile['preferences'].get('spice',''):
        choices=[c for c in choices if not c['spicy_default']]
    if wanted:
        # 本次明确想吃的食材优先；匹配任一项即可，不强制拼成组合。
        choices=[c for c in choices if any(contains_food(w,i) for w in wanted for i in c['main_ingredients'])]
    likes=profile['preferences'].get('likes',[])
    meal=request.get('meal','晚餐')
    def meal_fit(c):
        cid=c['candidate_id']
        fit=3 if (meal=='早餐' and cid.startswith(('breakfast_','gd_breakfast_'))) or (meal=='晚餐' and cid in DINNER_IDS) else 1
        ctx=request['region_context']
        if ctx['local_cuisine']=='粤菜' and cid.startswith('gd_') and meal in ['午餐','晚餐']:fit=3
        if meal=='午餐' and cid not in BREAKFAST_IDS|SNACK_IDS|DINNER_IDS:fit=3
        return fit
    best_fit=max((meal_fit(c) for c in choices),default=0)
    choices=[c for c in choices if meal_fit(c)==best_fit]
    scores=[sum(any(contains_food(like,i) for i in c['main_ingredients']) for like in likes)+(20 if request['region_context']['local_cuisine']=='粤菜' and c['candidate_id'].startswith('gd_') else 0) for c in choices]
    # 喜好只排序，不取交集，也不剔除较少匹配的自然餐食。
    ranked=[c for _,c in sorted(zip(scores,choices),key=lambda pair:pair[0],reverse=True)]
    # 档案喜好保留加分，但第一轮按主要蛋白交错，避免前三个全是同一种肉。
    if not wanted:
        from meal_menu import protein_signature
        buckets={}
        for c in ranked:buckets.setdefault(protein_signature(c),[]).append(c)
        ranked=[]
        while any(buckets.values()):
            for bucket in buckets.values():
                if bucket:ranked.append(bucket.pop(0))
    out['takeout_candidates']=ranked
    return out


def candidates_for(inp):
    from meal_region import region_context
    region=region_context(inp)
    from meal_budget import budget_context
    band=budget_context(inp)['planning_band']
    allowed=EXPERIENCE_MEAL if band=='experience' else EXPANDED_MEAL if band=='flexible' else None
    meal=inp.get('current_request',{}).get('meal','晚餐')
    if meal=='早餐':allowed=BREAKFAST_IDS
    elif meal=='加餐':allowed=SNACK_IDS
    if region['requested_cuisine']=='粤菜':
        allowed={i for i,n,f,c,ingredients,fried in DATA if i.startswith('gd_') and (meal!='早餐' or i in BREAKFAST_IDS)}
        if region['preferred_style']=='烧味':allowed={i for i,n,f,c,ingredients,fried in DATA if i in allowed and c=='粤式烧味'}
    elif region['requested_cuisine'] and not region['supported']:allowed=set()
    wanted,_=current_food_intent(inp)
    if wanted and inp.get('mode')=='personal_takeout' and allowed is not None and not region['requested_cuisine']:
        from meal_validation_v14 import contains_food
        if not any(i in allowed and any(contains_food(w,food) for w in wanted for food in ingredients) for i,n,f,c,ingredients,fried in DATA):
            # 该档没有本次食材时保留实际存在的选择，不能拿另一种肉冒充。
            allowed={i for i,n,f,c,ingredients,fried in DATA if any(contains_food(w,food) for w in wanted for food in ingredients)}
    requested_dishes=current_dish_intent(inp) if inp.get('mode')=='personal_takeout' else []
    if requested_dishes and not region['requested_cuisine']:
        # 不用预算档或默认餐次排除用户已指定且表中存在的菜。
        allowed=set(requested_dishes)
    rejected=set(inp.get('rejected_family_ids',[]))
    no_fried=inp.get('current_request',{}).get('exclude_fried',False)
    choices=[dict(candidate_id=i,name=n,family=f,cuisine_group=c,main_ingredients=ingredients,
                 fried=fried,spicy_default=('辣椒' in ingredients),
                 recipe_verified=False,availability_verified=False,
                 meat_role='主菜' if i in MEAT_MAIN else ('配料' if '肉末' in ingredients else '普通份量未核实'),
                 suggested_structure=MEAL_STRUCTURE.get(i,[]),catalogue_version='menu-components-1',course='meal_set')
            for i,n,f,c,ingredients,fried in DATA if f not in rejected and not (no_fried and fried) and not (i.startswith('gd_') and '粤菜' in region['excluded_cuisines']) and (i in allowed if allowed is not None else i not in EXPANDED_MEAL|EXPERIENCE_MEAL|BREAKFAST_IDS|SNACK_IDS or i in {'cn_beef_fengan_soup','cn_beef_noodles'})]
    if region['local_cuisine']=='粤菜':choices.sort(key=lambda c:not c['candidate_id'].startswith('gd_'))
    return choices
