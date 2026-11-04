"""普通餐饮参考价配置；不由用户预算反推菜价，不代表商家报价。"""
from meal_region import region_context

# 产品估算，非市场统计。广州牛河上限 40 CNY 由用户校准。
RANGES={
    'mainland':{'noodles':(15,40),'rice':(18,40),'breakfast':(8,25),
                'meal_set':(25,55),'steak':(60,180),'hotpot':(60,160),
                'grill':(60,180),'courses':(120,350),'main':(20,55),
                'vegetable':(8,18),'soup':(5,15),'staple':(2,6),
                'dessert':(5,15),'drink':(4,15)},
    'hong_kong':{'noodles':(45,75),'rice':(40,75),'breakfast':(25,50),
                 'meal_set':(50,90),'steak':(100,260),'hotpot':(120,280),
                 'grill':(120,300),'courses':(200,500),'main':(45,100),
                 'vegetable':(15,35),'soup':(10,25),'staple':(10,18),
                 'dessert':(12,35),'drink':(12,30)}}

def price_context(inp):
    location=region_context(inp)['dining_region']
    currency=inp.get('current_request',{}).get('budget_currency','CNY')
    hk=any(x in location for x in ['香港','九龙','新界','Hong Kong'])
    expected='HKD' if hk else 'CNY'
    # 不以币种猜所在地，也不把金额当成汇率转换后的当地报价。
    supported=currency==expected
    return dict(region='hong_kong' if hk else 'mainland',currency=currency,
                location=location,supported=supported,expected_currency=expected,
                basis='普通餐饮产品参考范围，非实时菜单或统计价格；广州干炒牛河上限按用户反馈校准为40 CNY',
                verified=False)

def reference_price(candidate,context):
    if not context['supported']:return None
    role=candidate.get('course','meal_set');name=candidate['name']
    if role!='meal_set':kind=role
    elif any(x in name for x in ['多道式','多部位','主题多菜']):kind='courses'
    elif '火锅' in name:kind='hotpot'
    elif any(x in name for x in ['烤肉','烧烤','烧肉']):kind='grill'
    elif '牛排' in name:kind='steak'
    elif candidate['candidate_id'].startswith(('breakfast_','snack_','gd_breakfast_')):kind='breakfast'
    elif any(x in name for x in ['河粉','牛河','粉干','面条','牛肉面','粥']):kind='noodles'
    elif name.endswith('饭'):kind='rice'
    else:kind='meal_set'
    low,high=RANGES[context['region']].get(kind,RANGES[context['region']]['meal_set'])
    return dict(min=low,max=high,currency=context['currency'],unit='每人份参考',
                category=kind,verified=False,basis='user_calibration' if candidate['candidate_id']=='gd_beef_chow_fun' and context['region']=='mainland' else 'product_estimate')
