"""原型的预算规划分档，不是餐食报价、市场价格或汇率换算。"""
def budget_context(inp):
    request=inp.get('current_request',{})
    amount=request.get('budget')
    currency=request.get('budget_currency','CNY')
    scope=request.get('budget_scope','per_person')
    people=max(len(inp.get('profiles',[])),1)
    per_person=amount/people if type(amount) in (int,float) and scope=='whole_meal' else amount
    # 两个币种分别配置产品规划阈值；不是实时消费水平或可购买性证明。
    basic,standard,experience=(100,300,1200) if currency=='HKD' else (60,200,800)
    band='unspecified' if per_person is None else ('everyday' if per_person<=basic else 'standard' if per_person<=standard else 'flexible' if per_person<experience else 'experience')
    return dict(amount=amount,currency=currency,scope=scope,people=people,per_person_limit=per_person,
                planning_band=band,price_verified=False,meaning='金额表达这餐期待的丰富程度和用餐体验，不只是上限；同一档内不必凑金额，实际价格须核实')
