"""餐次提供用餐场景，不默认减脂，也不声称某种食物只能某时吃。"""
def meal_context(inp):
    req=inp.get('current_request',{})
    meal=req.get('meal','晚餐')
    goals={
      '早餐':'优先早餐常见、容易点到且便于食用的组合，如粥、包点、蛋饼、汤粉；不照搬午晚餐菜单。',
      '午餐':'优先正常份量、便捷饱腹的完整正餐，兼顾主食与主菜；不默认少饭。',
      '晚餐':'优先与本次期待相称的完整一餐，可考虑主菜配搭、汤菜或共同用餐；不自动减脂或少饭。',
      '加餐':'优先一份小食或简单搭配，不强迫用户再吃一份完整正餐。'}
    return dict(meal=meal,goal=goals.get(meal,goals['晚餐']),simple_requested=any(w in str(req.get('additional_notes','')) for w in ['简单','方便','快一点']),
                meaning='餐次可以合理重叠；区别须体现在餐型、配搭或份量，不只把理由改成适合早餐/午餐/晚餐')
