"""用餐地区是软排序，本次明确菜系要求优先；不推断实时店铺供货。"""
import re
GD_LOCATIONS=['广东','广州','深圳','佛山','东莞','珠海','中山','香港','九龙','新界']
CUISINES={'粤菜':['广东菜','粤菜','广式','港式'],'川菜':['四川菜','川菜'],'湘菜':['湖南菜','湘菜']}

def region_context(inp):
    req=inp.get('current_request',{})
    explicit=req.get('preferred_cuisine')
    style=req.get('preferred_regional_style')
    excluded=set(req.get('excluded_cuisines',[]))
    for text in [req.get('additional_notes') or '',inp.get('latest_feedback') or '']:
        for cuisine,terms in CUISINES.items():
            for word in terms:
                if re.search(r'(?:不要|不吃|不想吃)'+word,text):
                    excluded.add(cuisine)
                    if explicit==cuisine:explicit=None
                elif word in text:
                    explicit=cuisine;excluded.discard(cuisine)
        if any(w in text for w in ['烧味','烧腊']):
            if not re.search(r'(?:不要|不吃|不想吃)(?:烧味|烧腊)',text):explicit='粤菜';style='烧味'
    def text_value(v):return v.strip() if isinstance(v,str) else ''
    location=text_value(req.get('dining_region'))
    profile_regions=[text_value(p.get('region')) for p in inp.get('profiles',[]) if text_value(p.get('region'))]
    # 多人档案地区不同，不把某位成员的居住地擅自当共同用餐地。
    if not location and len(set(profile_regions))==1:location=profile_regions[0]
    local='粤菜' if any(w in location for w in GD_LOCATIONS) else None
    return dict(dining_region=location,requested_cuisine=explicit,preferred_style=style,
                local_cuisine=local,excluded_cuisines=sorted(excluded),supported=explicit in [None,'粤菜'],
                availability_verified=False,meaning='明确菜系优先于所在地；所在地只作常见餐食排序，不保证附近实际有售')

def prepare_region(inp):
    import copy
    out=copy.deepcopy(inp);ctx=region_context(out)
    out['current_request']['region_context']=ctx
    out['current_request']['preferred_cuisine']=ctx['requested_cuisine']
    out['current_request']['preferred_regional_style']=ctx['preferred_style']
    out['current_request']['excluded_cuisines']=ctx['excluded_cuisines']
    return out
