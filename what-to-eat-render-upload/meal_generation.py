"""后端可复用的调用边界；身份权限应由未来Web后端在进入此函数前验证。"""
import copy,json,re
from pathlib import Path
from meal_prompt import build_system_prompt as prompt
from meal_validation_v14 import input_errors,parse_and_check
from takeout_candidates import prefer_personal_candidates
from meal_menu import prepare_menu,check_menu
from meal_nutrition import fill_nutrition,strip_nutrition
ROOT=Path(__file__).resolve().parent

def generate_meal(inp,invoke,on_progress=None):
    """invoke(messages)返回(raw, answer, seconds)，最多两次调用；失败不返回推荐。"""
    progress=on_progress or (lambda stage: None)
    progress('preparing')
    errors=input_errors(inp)
    if errors:
        return dict(status='stale_input' if 'stale_input' in errors else 'invalid_input',result=None,errors=errors,attempts=[])
    snapshot=prepare_menu(prefer_personal_candidates(inp))
    if isinstance(snapshot.get('previous_result'),dict):
        # 上一轮结果里的热量数字是本模块算的，不是模型给的。v14 禁止模型输出热量，
        # 若把带数字的旧结果原样回灌，模型照抄后本轮会被判为"禁止模型输出热量数字"。
        snapshot['previous_result']=strip_nutrition(snapshot['previous_result'])
    p=json.loads((ROOT/'qwen_prompt_v14_snapshot.json').read_text(encoding='utf-8'))
    system=prompt(snapshot,p)+('\n'+p['revise'] if snapshot.get('operation')=='revise' else '')
    system+='\n地区与菜系读取current_request.region_context。requested_cuisine是本次明确要求，优先于默认中式/日式/西式组合及长期偏好；明确要粤菜时，所有方案应为粤菜不同用餐方向，可用烧味、粥粉面饭、家常粤菜，不为凑不同菜系改成日餐或西餐。明确要烧味时可以都是烧味，但菜单组合必须不同。local_cuisine只表示所在地常见方向，优先考虑且在可行时包含一项本地特色，不要求每道菜都当地化。地区不放宽成员忌口，也不能推断附近实际店名、菜单、价格与营业状态。未覆盖的菜系或无可行方案要如实说明，不宣称已满足。'
    from meal_context import meal_context
    snapshot['current_request']['meal_context']=meal_context(snapshot)
    system+='\n餐次规则优先读取current_request.meal_context。早餐优先早餐餐型；午餐优先便捷且份量正常的完整正餐；晚餐关注本次完整配搭，不默认少饭或减脂；加餐不是再吃一顿正餐。满足本次明确要求后，再结合餐次与预算调整形式，长期喜好只作软排序。三餐可以合理重叠，但不能只把三道相同菜的理由换成适合某餐。简单点意味着易点、少步骤或少配搭，不强行削减正常份量。'
    system+='\n优先级：过敏及明确忌口 > 最新本次明确想吃/不想吃的要求 > 本餐丰富程度与时间场景 > 长期口味偏好 > 默认推荐。current_request.preferred_ingredients来自本次明确输入，不被档案中的牛肉等旧偏好覆盖；同一组选择满足其中任一当前食材即可，不强行组合。预算用于安排该食材的用餐形式，不能换掉本次想吃的肉。候选不足时如实说明，不虚构已经满足；本次变化不写入长期档案。'
    system+='\n当前喜好是软偏好，用于排序而非每道菜必须同时满足的交集。例如喜欢牛肉和粉干，可以给牛排、牛腩饭、炒粉等自然且不同的方向；不要给每道肉菜强配粉干。优先现实常见餐名，不换标题伪装多样性；同一轮尽量在烹饪方式和用餐形式上有区别。候选按偏好排序，但不要求选择排名最前的三个；可以为了自然性和多样性取舍。候选不是已核验商家菜单。微辣可询问少量辣椒或辣酱另附，不保证店家接受。'
    system+='\ncurrent_request.meat_focus=true表示这餐希望肉作为主菜，优先于长期主食偏好；粉干偏好可以暂不满足，不用素菜或少量肉末冒充爽吃肉。不默认少饭、减脂、禁油炸；份量只说明肉类主菜及可询问加肉，不编克数、肉量比例或供应保证。session_excluded_ingredients是本次明确不能吃的，不改变长期档案；候选已过滤，不能从历史恢复鸡肉。'
    system+='\n预算语义以current_request.budget_context为准：金额表达这顿饭希望达到的丰富程度和用餐体验，而不是单纯上限。flexible的所有方案都应为更完整的拼盘/组合；experience的所有方案都应是有结构的多道菜或不同部位体验，说明主菜及配菜/前菜/汤等实际建议，不用普通粉面、盖饭凑数，也不固定夹带省钱方案。可以暂不满足粉干等主食软偏好。丰富不等于无限加肉，不强迫一人吃多人份，不虚构食材等级、品牌、店铺和精确价格；候选只是点单方向，配搭是否提供须核实。候选的suggested_structure仅为建议点单结构，在portion_note中简短写明所建议的菜品层次，附注需店家确认，不当作已核实菜单。币种与人数口径必须一致；没有预算则正常推荐，不先追问。'
    if snapshot['current_request'].get('menu_plan',{}).get('enabled'):
        system+='\n菜单规划契约覆盖旧版单菜限制：options是最多三套完整点单方向，每套dishes可以有多道菜，不是每个方向只能一个菜。按menu_plan人数与单人菜品上限选择一份主餐，再补充小份配菜、汤或甜点；预算较低/早餐/加餐不硬凑多道。flexible/experience正常正餐优先选3至4个清楚列出的项目，而非只写豪华套餐名字。每个人最多一份完整主餐，已含饭/粉/面就不再另加米饭。共享配菜用served_to列实际食用者。所有项目严格使用候选ID及名称，同一方案餐饮类型一致；可在同一菜系里给三种不同主餐方向，不能同一主餐换个配菜就算新方向。价格范围由程序按地区、币种和菜品类型读取产品参考配置，不按预算比例抬价，不让模型虚构菜价；不必花满预算，更不能用无限加菜提高花费。'
    system+='\n最新搭配规则覆盖旧的凑满3至4项要求：火锅、烤肉拼盘、多道式主餐已经自成一餐，不外配炖牛腩等另一道肉主菜，火锅不再加汤；可以不加任何额外项目。普通主餐补菜也不重复主要肉类，不能靠加肉凑预算。长期喜欢牛肉不等于本次指定牛肉，没有本次指定食材且有可行替代时，三个方向至少一个换成其他主要食材，优先三种不同蛋白/餐型；只在用户这次明确要求时集中推荐该食材。爽吃、丰富只表示体验与份量偏好，不表示牛肉。不要宣称知道用户今天吃过什么，系统尚无实际用餐确认记录。'
    system+='\n价格规则更新覆盖按比例分配预算的旧说明：候选reference_price是普通餐饮粗略范围，不是已核验菜单，不随预算涨价。不要在推荐理由中编价格、单项规划上限或品牌档次；最终价格范围由程序展示。预算提高应改变合理餐型与搭配，不把普通牛河抬价；不为花满预算加菜，不能承诺真实价格低于预算。地区币种不匹配时不作汇率换算报价。'
    system+='\n面向用户将 takeout 模式称为“在外面吃”，适用于堂食、外带或外卖的点餐方向，不代表连接实际店铺。本次明确想吃羊肉或羊排时应从提供的羊肉候选中选择，不能用长期牛肉喜好替代；若与过敏、忌口或明确菜系冲突导致无可行候选，要说明原因，不宣称已满足。'
    system+='\ncurrent_request.requested_dish_ids是本次明确指定的具体菜品，优先于餐次默认餐型、预算丰富度、长期喜好和默认多样性。非空时每套方案必须从中选择主餐；仅有一道可行菜就给一个方案，不换配菜凑三套，不以其他主餐加备注冒充指定菜。硬限制或明确菜系冲突导致候选为空时说明冲突，不能假称候选表没有该菜或推荐其他肉类冒充满足。'
    system+='\n仅在takeout外食模式：当用户明确指定具体菜名（不是泛指牛肉、清淡等偏好），且当前候选确实不覆盖该菜、也没有等价别名候选时，返回cannot_recommend、options=[]、question=null。message用面向用户的简短口吻说明：“目前还没有收录你想吃的【菜名】，暂时无法推荐这道菜。后续会继续补充菜品、改进推荐，你也可以换一道试试。”替换为用户实际菜名，不显示方括号占位符；不输出其他菜冒充，不用点单备注改配方来替代，不编造已记录反馈、已经排期或具体上线日期。若真实原因是过敏/忌口、明确菜系冲突或换一批排除，说明实际原因，不把它误说成未收录。下厨模式不受外食候选表覆盖限制。'
    attempts=[]
    for n in range(2):
        payload=snapshot if not n else dict(original_input=snapshot,previous_result=attempts[-1]['raw_parsed'],validation_errors=attempts[-1]['validation']['errors'])
        progress('repairing' if n else 'generating')
        try:
            raw,answer,seconds=invoke([dict(role='system',content=system+('\n'+p['repair'] if n else '')),dict(role='user',content=json.dumps(payload,ensure_ascii=False))])
        except Exception as exc:
            # 不向日志或页面复制包含请求/凭证的原始异常信息。
            attempts.append(dict(error_type=type(exc).__name__))
            return dict(status='service_error',result=None,errors=['模型服务调用失败，请稍后重试'],attempts=attempts)
        progress('checking')
        obj,checked=parse_and_check(answer,snapshot)
        checked=check_menu(obj,snapshot,checked)
        if not checked['errors'] and snapshot['current_request'].get('budget') is not None:
            # 无真实菜单价格时，去掉模型擅自作出的预算已满足声明；原文仍保留。
            for option in checked['result'].get('options',[]):
                reason=option['reason']
                reason=re.sub(r'预算范围内可选|保证不超预算|确保不超预算|价格低于预算|符合预算要求','实际价格需核对店铺菜单',reason)
                if reason!=option['reason']:
                    option['reason']=reason
                    checked['normalizations'].append('删除未核实的预算满足声明，替换为核价提示')
            checked['result']['warnings'].append('金额用于表达本餐的丰富程度和用餐期待；套餐配搭与实际价格请向店家确认。')
        attempts.append(dict(raw_parsed=obj,raw_answer=answer,validation=checked,seconds=seconds,usage=raw.get('usage',{})))
        if not checked['errors']:
            # 校验全部通过后再算热量：模型只负责食材与份量，数字由程序按食材表折算。
            progress('finalizing')
            return dict(status='checked',result=fill_nutrition(checked['result'],snapshot),errors=[],review_flags=checked['review_flags'],attempts=attempts)
    return dict(status='rejected',result=None,errors=attempts[-1]['validation']['errors'],attempts=attempts)
