"""按当前模式组织系统提示词；示例仅表达类型，不提供营养事实。"""
import copy,json

def build_system_prompt(inp,p):
    schema=copy.deepcopy(p['schema']);schema['mode']=inp['mode']
    schema['options'][0]['member_servings'][0]['calorie_basis']='无法估算'
    if inp['mode'].endswith('cook'):
        d=schema['options'][0]['dishes'][0]
        d.update(steps=['将米饭煮熟。','把处理好的食材炒熟后装盘。'],order_notes=[],ingredients=[dict(name='大米',amount=80,unit='g',weight_state='生重',needs_purchase=False)])
        schema['options'][0]['estimated_total_minutes']=30
    return p['common']+'\n'+p['modes'][inp['mode']]+'\n仅示意字段类型，不复制内容：'+json.dumps(schema,ensure_ascii=False)+'\n'+p['rules']+'\n'+p['v13_changes']
