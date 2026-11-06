'use strict';
// Display-only localization. Form values and server enum values are never translated.
const UI_EN = Object.fromEntries(`
不喜欢|Dislikes
辣度|Spice level
本次想法|This meal
未填写|Not specified
提交本次需求后可查看口味|Tastes appear after this member submits their meal request.
提交后，同桌成员可查看你本次提交的喜好、辣度和用餐想法。修改档案后需重新提交。|After submitting, room members can see your submitted tastes, spice level and meal notes. Submit again after changing your profile.

喜欢|Likes:
避开|Avoid:
你|You
食材名称不能为空或超过40字|Ingredient names must contain 1–40 characters
食材/设备条目无效|Invalid ingredient or equipment entry
请求长度错误|Invalid request length
请先登录|Please sign in first
页面已过期，请刷新后重试|Your session has expired. Refresh the page and try again.
尝试次数较多，请一分钟后再试|Too many attempts. Please try again in one minute.
用户名或密码不正确|Incorrect username or password
找不到房间，或你尚未加入|Room not found, or you have not joined it
邀请码不存在，请检查后重试|Invitation code not found. Check it and try again.
房间最多8人|A room can have up to 8 members
资料保存在当前服务中|Your data is stored by this service
正在翻译记录标题…|Translating saved title…
英文翻译暂不可用，请稍后重试|English translation is temporarily unavailable. Please try again later.
重试翻译|Retry translation
推荐理由与价格参考|Why this option & price guide
外食热量按常见份量粗略估算，仅供参考；实际以商家配方、用油和份量为准。共享菜请按实际食用量理解，不代表每人实际摄入。|Eating out calories are rough estimates for typical portions, for reference only. Actual values depend on the restaurant recipe, oil and portion size. Shared dishes do not represent each person’s actual intake.
热量参考暂缺|Calorie reference unavailable
下厨热量按食材表估算，外食提供常见份量的粗略热量参考。|Cooking calories use ingredient data. Eating out dishes show rough references for typical portions.
下厨方案会比较热量目标；外食按常见份量显示粗略范围，仅供参考。|Cooking estimates are compared with your target. Eating out ranges are for typical portions and for reference only.
下厨按食材表估算并比较目标区间；外食仅显示常见份量的粗略热量，不作个人达标判断。|Cooking estimates use ingredient data and are compared with your target. Eating out estimates use typical portions and do not assess your personal target.
这顿想吃什么？|What would you like to eat?
比如：想吃羊肉，清淡一点。没想法也可以直接生成。|e.g. Lamb, something light. No ideas? Just generate suggestions.
这顿预算|Meal budget
不限|No preference
地区、币种与更多设置|Area, currency & more options
说说想法就好|Just share an idea
每人 · CNY|Each person · CNY
每人 · HKD|Each person · HKD
整餐 · CNY|Whole meal · CNY
整餐 · HKD|Whole meal · HKD
不设限|No limit
吃什么|What to Eat
正在准备餐桌…|Setting the table…
今天的好心情，|A good day starts
从吃什么开始。|with a good meal.
自己下厨，或是在外面吃。|Cook at home or eat out.
一个人的胃口，一群人的选择，都照顾到。|Find something for yourself or the whole group.
把纠结留在这里，把时间留给好好吃饭。|Spend less time deciding and more time enjoying your meal.
先认识一下你的胃口|Let's get to know your tastes
欢迎回来|Welcome back
创建本地账号，保存你的喜好和用餐记录。|Create a local account to save your preferences and meal history.
登录后，接着找你今天想吃的那一餐。|Sign in to find your next meal.
用户名|Username
密码|Password
3–32位，可用中文、字母、数字|3–32 characters: letters, numbers or Chinese characters
至少8位|At least 8 characters
创建账号，开始选餐|Create account
登录|Sign in
已经有账号了？|Already have an account?
第一次来？|New here?
去登录|Sign in
注册一个账号|Create an account
本地体验版 · 资料保存在这台电脑|Local edition · Your data stays on this computer
热量由程序按食材表估算，外食因缺少菜单数据不填数字。|Cooking calories are estimated from ingredient data. Eating out calories are unavailable without menu data.
主导航|Main navigation
一个人吃|Just for me
一起吃饭|Eat together
我的口味|My preferences
用餐记录|Meal history
退出|Sign out
本地体验版|Local edition
吃什么 · 个人与团队共同用餐|What to Eat · Meals for yourself and your group
还没填写喜好|No preferences yet
不限|No preference
不吃辣|No spice
微辣|Mild
喜欢辣|Spicy
这顿吃什么餐|Meal
早餐|Breakfast
午餐|Lunch
晚餐|Dinner
加餐|Snack
这顿饭的预算（选填）|Meal budget (optional)
金额|Amount
币种|Currency
人民币 CNY|Chinese yuan (CNY)
港币 HKD|Hong Kong dollar (HKD)
预算范围|Budget applies to
每人预算|Each person
整餐合计|Whole meal
金额表达这餐想吃得多丰富、讲究；实际价格以店铺菜单为准。|The budget describes the meal you have in mind. Check actual prices with the restaurant.
本次用餐地区（选填）|Dining area (optional)
例如：广州、深圳、香港|e.g. Guangzhou, Shenzhen, Hong Kong
地区用于优先考虑当地常见餐食；想吃特定菜系可在下面写明。|We prioritize common local meals. Tell us below if you want a specific cuisine.
这次还想说点什么|Anything else for this meal?
选填|Optional
比如：今天想吃热乎一点的，不想太油腻。|e.g. Something warm and not too oily.
手边有什么食材|Available ingredients
鸡蛋、番茄、大米|e.g. eggs, tomatoes, rice
可用时间（分钟）|Time available (minutes)
厨房里已有的调料|Seasonings you already have
例如：水、盐、生抽|e.g. water, salt, light soy sauce
可用厨具|Kitchen equipment
用顿号或逗号分隔|Separate items with commas
可以补买少量食材|I can buy a few extra ingredients
这次不要油炸的|No deep-fried food this time
今天，想怎么吃？|What's on the menu today?
按你的喜好挑几种，再慢慢选出最想吃的。|Explore a few ideas that suit your tastes.
安排这一餐|Plan this meal
01 / 用餐偏好|01 / Meal preferences
在外面吃|Eat out
常见餐食 · 点单组合|Meal ideas and combinations
自己下厨|Cook at home
手边食材 · 简单食谱|Your ingredients, simple recipes
帮我想想吃什么|Suggest a meal
你的口味小档案|Your taste profile
去修改 ↗|Edit ↗
推荐会读取你的档案。本次对话中的调整，不会自动修改长期喜好。|Suggestions use your profile. Changes for this meal do not update your saved preferences.
先有想法，再做决定|Explore before you decide
提供常见餐食和点单组合建议，不连接真实店铺。|Eating out suggestions are meal ideas, not live restaurant listings.
如果有过敏，请确认具体配料与制作过程。|If you have allergies, confirm ingredients and preparation methods.
热量目标可保存；下厨方案会给出估算区间，并标出是否落在你的目标区间内。|Save a calorie target to compare it with estimated ranges for home-cooked meals.
你的口味，值得被记住。|Your tastes, remembered.
先填常用喜好，下次就少说几句。|Save your usual preferences for next time.
喜欢与不喜欢|Likes and dislikes
多个食材用逗号或顿号分隔。|Separate ingredients with commas.
喜欢吃什么|Foods you like
不太喜欢（尽量避开）|Foods you dislike (avoid if possible)
鸡肉、米饭、豆腐|e.g. chicken, rice, tofu
香菜、茄子|e.g. coriander, aubergine
辣度喜好|Spice preference
常用地区（选填）|Usual area (optional)
香港 / 广州|Hong Kong / Guangzhou
明确不能吃的|Foods you must avoid
忌口和过敏会作为需要遵守的限制。|Dietary exclusions and allergies are treated as constraints.
明确忌口|Dietary exclusions
例如：牛肉、猪肉|e.g. beef, pork
过敏情况|Allergy status
暂不确定|Not sure
目前没有已知食物过敏|No known food allergies
有已知食物过敏|Known food allergies
过敏食材|Allergens
有已知过敏时填写，如花生、大豆|e.g. peanuts, soybeans
单餐热量目标|Calorie target per meal
下厨方案按食材表估算热量并给出区间；填了目标还会判定是否落在区间内，外食不填数字。|Home-cooked meals include an estimated calorie range and a comparison with your target. Eating out calories remain unavailable.
目标下限（kcal）|Minimum target (kcal)
目标上限（kcal）|Maximum target (kcal)
保存我的口味|Save preferences
修改档案后，已加入房间的本次需求需要重新提交，共同推荐也会标记为过期。|After updating your profile, resubmit your needs in joined rooms. Existing group suggestions will be marked out of date.
下一餐的灵感，在这里等你|Your next meal starts here
填好这次的想法，就能得到几个适合你的方案。|Tell us what you have in mind to get a few meal ideas.
正在想这一餐怎么吃…|Planning your meal…
正在整理喜好、生成并检查方案，通常需要半分钟到两分钟。你可以切换页面，稍后回来查看。|Generating and checking suggestions, usually within 30 seconds to 2 minutes. You can come back later. English results also include a translation step.
本次未生成可用方案，请重试。|No usable suggestions were generated. Please try again.
这份方案对应旧需求，请按最新需求重新生成。旧方案仅供回看。|This suggestion is out of date. Generate a new one using your latest preferences.
这一餐的用餐方向|Ideas for this meal
每套是独立的一餐选择，可包含主餐、配菜和汤，不是让你把三套全部吃完；共享菜按实际食用者分配。|Choose one complete meal option. Each may include a main, sides and soup; shared dishes are allocated to the people eating them.
热量暂未核实：缺少可靠的食材份量或营养数据|Calories unavailable: reliable ingredient quantities or nutrition data are missing
按食材表粗略估算，未核实实际配方|Rough estimate from ingredient data; the actual recipe has not been verified
偏好的取舍说明|Preference trade-offs
离想吃的，还差一点？|Want to change something?
说说想调整什么，不会自动改你的长期档案。|Tell us what to adjust. Your saved preferences will stay the same.
调整想法|Your changes
例如：不要炸的，再换一批；或做法简单一点。|e.g. No fried food, try other options, or make it simpler.
按这个想法调整 ↗|Update suggestions ↗
房主|Host
已提交|Submitted
待提交|Not submitted
一起做饭，共享一份菜单|Cook together with a shared menu
一起在外面吃，找到共同的餐饮方向|Find eating-out ideas for everyone
返回房间列表|Back to rooms
本次用餐需求|Your needs for this meal
点击提交，将你的当前饮食档案带到这张餐桌。|Submit your current taste profile to this table.
这次还有什么想法|Any other preferences this time?
比如今天想吃清淡一点。明确忌口请先在我的口味中保存。|e.g. A lighter meal today. Save dietary exclusions in My preferences first.
提交 / 更新我的需求|Submit / update my needs
大家准备好了，生成共同方案 ↗|Generate group suggestions ↗
至少两人加入且所有人提交后，任意成员都能生成或调整共同方案。结果全员共享；同一时间只生成一份。成员更新需求后，旧方案会过期。|At least two members must join and everyone must submit their needs. Any member can then generate or revise shared suggestions. Updating needs makes previous suggestions out of date.
邀请朋友入座|Invite friends
复制邀请码|Copy invitation code
本机体验可在普通窗口与无痕窗口登录不同账号，测试组队。|For local testing, use a normal and a private window to sign in to different accounts.
这桌的成员|Members at this table
退出这个房间|Leave room
一群人，也能好好选。|A meal everyone can enjoy.
把不同胃口放到一张桌上，一起找到想吃的。|Bring different tastes together at one table.
开一张新餐桌|Create a table
你来当房主，邀请朋友一起选。|Host a table and invite friends to choose together.
房间名称|Room name
给这顿饭起个名字|Give this meal a name
用餐方式|Dining mode
一起在外面吃|Eat out together
一起做饭|Cook together
创建房间 ↗|Create room ↗
朋友已经开好桌了？|Joining a friend's table?
输入朋友分享的六位邀请码。|Enter the six-character invitation code.
邀请码|Invitation code
例如：A12BC3|e.g. A12BC3
加入房间|Join room
那些吃饭的灵感。|Your past meal ideas.
最近的个人推荐记录。共同方案在各自房间里查看。|Your recent personal suggestions. View group suggestions in their rooms.
正在读取记录…|Loading history…
共同做饭|Group cooking
共同外出用餐|Group dining out
进入餐桌 ↗|Open table ↗
正在生成|Generating
未生成可用方案|No usable suggestions
在外面吃的推荐|Eating out suggestions
查看 ↗|View ↗
还没有用餐记录|No meal history yet
去安排你的第一餐吧。|Plan your first meal.
正在提交，请稍等|Submitting, please wait
口味档案已保存|Preferences saved
餐桌已准备好，分享邀请码邀请朋友|Table created. Share the invitation code with friends.
本次需求已提交|Your needs have been submitted
邀请码已复制|Invitation code copied
请检查填写内容后重试|Please check the form and try again
模型服务暂时未能响应，请稍后再试|The model service is unavailable. Please try again later.
至少两名成员加入后才能生成共同方案|At least two members must join before generating group suggestions
请等待所有成员提交本次需求|Please wait for everyone to submit their needs
热量目标需填写完整且下限不大于上限|Enter both calorie limits, with the minimum no higher than the maximum
请填写已知过敏食材|Please enter your known allergens
过敏状态与食材清单不一致|Allergy status does not match the allergen list
这个用户名已被使用|This username is already taken
正在生成方案，请等待当前任务完成|Please wait for the current suggestions to finish
请稍等几秒再生成|Please wait a few seconds before trying again
这次方案未通过检查，请重新生成或调整需求。|These suggestions did not pass validation. Please try again or adjust your request.
处理推荐时出现错误，请稍后重试|An error occurred while processing suggestions. Please try again.
需求已经变化，请使用最新资料重新生成|Your needs have changed. Please generate new suggestions.
今天已生成30次，请明天再试|You have reached today's limit of 30 requests. Please try tomorrow.
请先生成一次方案再对话修改|Generate suggestions before requesting changes
原推荐不存在或无法修改|The original suggestion is unavailable or cannot be revised
用餐模式已变化，请重新生成|The dining mode has changed. Please generate new suggestions.
成员需求已更新，请先重新生成共同方案|Members' needs have changed. Generate new group suggestions first.
找不到这条推荐|Suggestion not found
房主暂不能退出，可保留房间或改用另一个房间|The host cannot leave this room. You can use another room instead.
`.trim().split('\n').map(line=>line.split('|')));
let uiLanguage='zh-CN';
try{uiLanguage=localStorage.getItem('meal-language')==='en'?'en':'zh-CN'}catch{}
const sourceText=new WeakMap(), sourceAttrs=new WeakMap();
function uiText(text){
 if(uiLanguage!=='en')return text;
 const trimmed=text.trim();
 let out=UI_EN[trimmed];
 if(out===undefined){out=trimmed
 .replace(/^(\d+) 套方案$/,'$1 options').replace(/^本方向 (\d+) 项餐食$/,'$1 dishes in this option')
 .replace(/^1 dishes in this option$/,'1 dish in this option').replace(/^预计 (\d+) 分钟$/,'Estimated time: $1 minutes').replace(/^(\d+) 人$/,'$1 members')
 .replace(/ · 好好吃饭$/,' · Enjoy your meal').replace(/ · 自己下厨$/,' · Cook at home').replace(/ · 在外面吃的推荐$/,' · Eating out suggestions')
 .replace(/^喜欢 /,'Likes: ').replace(/^避开 /,'Avoid: ').replace(/ · 需补购/g,' · to buy').replace(/^需补购：/,'To buy: ')
 .replace(/ · 约 /g,' · approx. ').replace(/（在你的目标区间内）/g,' (within your target range)')
 .replace(/（与目标区间部分重叠）/g,' (partly overlaps your target range)').replace(/（偏离目标区间）/g,' (outside your target range)')
 .replace(/^共同做饭 · 邀请码 /,'Group cooking · Invitation code ').replace(/^共同外出用餐 · 邀请码 /,'Group dining out · Invitation code ');
 }
 return text.replace(trimmed,out);
}
function localizeUI(){
 document.documentElement.lang=uiLanguage;
 document.title=uiLanguage==='en'?'What to Eat · Find your next meal':'吃什么 · 把选择留给胃口';
 const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
 for(const node of nodes){if(node.parentElement?.closest('script,style,textarea,[translate="no"],#languageSwitch'))continue;
  let entry=sourceText.get(node);
  if(!entry||node.nodeValue!==entry.shown)entry={original:node.nodeValue};
  const shown=uiText(entry.original);if(node.nodeValue!==shown)node.nodeValue=shown;
  entry.shown=shown;sourceText.set(node,entry);
 }
 for(const el of document.querySelectorAll('[placeholder],[aria-label]')){
  if(el.closest('[translate="no"],#languageSwitch'))continue;
  let entry=sourceAttrs.get(el)||{};
  for(const attr of ['placeholder','aria-label']){if(!el.hasAttribute(attr))continue;entry[attr]??=el.getAttribute(attr);const val=uiText(entry[attr]);if(el.getAttribute(attr)!==val)el.setAttribute(attr,val)}
  sourceAttrs.set(el,entry);
 }
 for(const b of document.querySelectorAll('#languageSwitch button'))b.setAttribute('aria-pressed',String(b.dataset.language===uiLanguage));
}
function setLanguage(language){
 uiLanguage=language==='en'?'en':'zh-CN';try{localStorage.setItem('meal-language',uiLanguage)}catch{}
 const feedback=document.querySelector('#feedback')?.value;
 if(typeof refreshResults==='function')refreshResults();
 if(feedback!==undefined&&document.querySelector('#feedback'))document.querySelector('#feedback').value=feedback;
 localizeUI();document.dispatchEvent(new Event('meal-language-change'));
}
document.addEventListener('DOMContentLoaded',()=>{
 const toggle=document.createElement('div');toggle.id='languageSwitch';toggle.setAttribute('role','group');toggle.setAttribute('aria-label','Language / 语言');
 toggle.innerHTML='<button type="button" data-language="zh-CN">中文</button><button type="button" data-language="en">English</button>';
 document.body.prepend(toggle);
 toggle.addEventListener('click',e=>{const b=e.target.closest('[data-language]');if(b)setLanguage(b.dataset.language)});
 new MutationObserver(()=>localizeUI()).observe(document.body,{subtree:true,childList:true,characterData:true});
 localizeUI();
});
