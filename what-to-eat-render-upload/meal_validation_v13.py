"""外卖偏好说明用已知主食材计算；不判断完整配料、口味或营养。"""
from meal_validation_v12 import check_v12

KNOWN_LIKES={'羊肉','羊排','鸡肉','米饭','豆腐','鸡蛋','鱼肉','猪肉','牛肉','粉干','面条'}

def check_v13(obj,inp):
    checked=check_v12(obj,inp)
    if checked['errors'] or not inp['mode'].endswith('takeout') or obj.get('status')!='ok':
        return checked
    catalogue={c['candidate_id']:c for c in inp['takeout_candidates']}
    computed=[]
    for option in obj['options']:
        for profile in inp['profiles']:
            mid=profile['member_id']
            ingredients={i for d in option['dishes'] if mid in d['served_to'] for i in catalogue[d['candidate_id']]['main_ingredients']}
            likes=profile.get('preferences',{}).get('likes',[])
            for like in likes:
                if like in KNOWN_LIKES and like not in ingredients:
                    computed.append(f"{option['id']}｜{mid}：候选已知主食材未包含偏好的{like}。")
                elif like not in KNOWN_LIKES:
                    checked['review_flags'].append(f'{mid}：偏好“{like}”不在程序可核对范围内')
    if checked['result']['unmet_preferences']!=computed:
        checked['normalizations'].append('外卖未满足偏好说明由候选主食材逐方案计算，保留模型原文供审计')
    checked['result']['unmet_preferences']=computed
    # 旧关键词标记仍保留，展示用说明来自程序，不代表模型原文已正确。
    return checked
