"""Prototype estimates for catalogue dishes, NOT measured restaurant nutrition.

Ranges are editorial product assumptions for the stated portions, not statistics
from the reference links. Update this version when assumptions change.
Background on recipe/portion variability:
https://www.cfs.gov.hk/english/programme/programme_rafs/programme_rafs_n_01_01_nvic.html
https://www.cfs.gov.hk/english/nutrient/index.php
"""
import copy,re
VERSION='takeout-reference-20261104'
# kcal per assumed one-person meal/set, not per 100 g or per entire group.
MEALS={
 'cn_lamb_noodles':(500,900),'cn_lamb_rice':(650,1050),
 'dinner_lamb_scallion_set':(700,1100),'dinner_lamb_radish_set':(600,1000),
 'dinner_lamb_cumin_set':(700,1100),'cn_lamb_hotpot_combo':(800,1500),
 'jp_lamb_grill_combo':(750,1300),'western_lamb_chops_combo':(800,1400),
 'cn_lamb_feast':(900,1700),'jp_lamb_courses':(900,1700),
 'western_lamb_courses':(1000,1800),'breakfast_lamb_soup_bread':(450,800),
 'breakfast_lamb_buns':(400,750),'snack_lamb_bun':(200,400),
 'cn_white_chicken':(550,850),'cn_soy_chicken':(550,900),
 'cn_steam_chicken':(550,850),'cn_tomato_egg':(500,800),
 'cn_mapo_tofu':(600,950),'cn_fish_rice':(450,750),
 'jp_teriyaki':(600,950),'jp_oyakodon':(600,900),
 'jp_fish':(600,950),'jp_pork':(800,1200),
 'western_chicken':(550,900),'western_fish':(550,900),
 'western_pork':(650,1000),'cn_fried_chicken':(750,1150),
 'cn_beef_fengan_soup':(450,800),'cn_beef_fengan_stir':(700,1100),
 'cn_beef_fengan_mix':(600,1000),'cn_beef_noodles':(500,850),
 'cn_beef_rice':(600,950),'cn_beef_plate_rice':(650,1000),
 'cn_beef_brisket_rice':(600,950),'cn_beef_hotpot':(700,1300),
 'western_beef_steak':(650,1100),'western_thick_steak':(800,1400),
 'cn_beef_hotpot_platter':(800,1500),'jp_grilled_meat_platter':(850,1500),
 'western_steak_courses':(900,1700),'jp_yakiniku_courses':(900,1700),
 'cn_beef_feast':(900,1700),'western_roast_chicken_combo':(700,1200),
 'cn_chicken_hotpot_combo':(700,1300),'jp_chicken_grill_combo':(700,1200),
 'western_chicken_courses':(800,1500),'cn_chicken_feast':(800,1500),
 'jp_chicken_courses':(800,1500),
 'breakfast_beef_buns':(400,700),'breakfast_beef_porridge':(350,600),
 'breakfast_egg_wrap':(400,700),'breakfast_chicken_sandwich':(400,700),
 'breakfast_chicken_porridge':(300,550),'breakfast_fish_porridge':(350,650),
 'snack_beef_bun':(180,350),'snack_egg':(150,300),
 'snack_chicken_sandwich':(250,450),
 'dinner_beef_stir_set':(700,1100),'dinner_beef_brisket_set':(650,1050),
 'dinner_chicken_set':(600,950),
 'gd_char_siu':(650,1000),'gd_roast_duck':(700,1100),
 'gd_roast_goose':(750,1150),'gd_soy_chicken':(550,900),
 'gd_white_chicken':(550,850),'gd_beef_chow_fun':(750,1200),
 'gd_beef_brisket_noodles':(500,900),'gd_fish_congee':(200,450),
 'gd_pork_congee':(200,450),'gd_beef_stir':(650,1000),
 'gd_steamed_fish':(550,900),'gd_pork_tofu':(550,900),
 'gd_steam_chicken':(600,950),'gd_breakfast_beef_cheungfun':(350,650),
 'gd_breakfast_egg_cheungfun':(300,550),
}
# kcal per small ordered component; mains exclude an extra serving of rice.
EXTRAS={
 '时蔬小份':(80,220,'small_side'), '冬瓜清汤小份':(20,80,'small_soup'),
 '味噌汤小份':(30,100,'small_soup'), '蔬菜汤小份':(30,120,'small_soup'),
 '白米饭':(180,300,'bowl_rice'), '水果小份':(50,120,'small_fruit'),
 '叉烧小份':(200,400,'small_main'), '烧鸭小份':(250,450,'small_main'),
 '白切鸡小份':(180,350,'small_main'), '烤鸡肉小份':(180,350,'small_main'),
 '烤鱼小份':(180,350,'small_main'), '煎牛肉小份':(220,420,'small_main'),
 '番茄炖牛肉小份':(180,380,'small_main'), '香菇蒸鸡小份':(180,350,'small_main'),
 '清蒸鱼小份':(120,280,'small_main'),
}

def reference_for(dish):
 cid=str(dish.get('candidate_id') or '')
 if cid in MEALS:
  low,high=MEALS[cid]
  portion='standard_snack' if cid.startswith('snack_') else 'standard_meal'
 elif re.fullmatch(r'(menu|gd)_[0-9a-f]{8}_(vegetable|soup|staple|dessert|main)_\d+',cid):
  entry=EXTRAS.get(dish.get('name'))
  if not entry:return None
  low,high,portion=entry
 else:return None
 return dict(min=low,max=high,unit='kcal',portion=portion,
             basis='prototype_portion_estimate',verified=False,version=VERSION)

def add_takeout_references(result):
 """Enrich a display copy, including old history; preserve canonical recipe data."""
 out=copy.deepcopy(result)
 if not isinstance(out,dict) or out.get('mode') not in {'personal_takeout','group_takeout'}:return out
 english_options={o.get('id'):o for o in (out.get('display_en') or {}).get('options',[])}
 for option in out.get('options',[]):
  english={d.get('id'):d for d in english_options.get(option.get('id'),{}).get('dishes',[])}
  for dish in option.get('dishes',[]):
   ref=reference_for(dish)
   dish.pop('calorie_reference',None)
   if ref:dish['calorie_reference']=ref
   if dish.get('id') in english:
    english[dish['id']].pop('calorie_reference',None)
    if ref:english[dish['id']]['calorie_reference']=copy.deepcopy(ref)
 return out
