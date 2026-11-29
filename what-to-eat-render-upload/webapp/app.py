"""吃什么：只绑定本机的网页应用。"""
import asyncio,copy,hashlib,hmac,json,os,secrets,sqlite3,threading,time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager,asynccontextmanager
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from fastapi import FastAPI,HTTPException,Request,Response,Depends
from fastapi.responses import FileResponse,JSONResponse,StreamingResponse
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,ConfigDict,model_validator
from meal_generation import generate_meal
from webapp.localization import english_display
from takeout_candidates import candidates_for,prefer_personal_candidates
from qwen_client import invoke,key_available

ROOT=Path(__file__).resolve().parents[1]
STATIC=Path(__file__).resolve().parent/'static'
def dump(x):return json.dumps(x,ensure_ascii=False)
def default_profile():return dict(region='',preferences=dict(likes=[],dislikes=[],spice='不限'),hard_constraints=dict(allergies_status='unknown',allergies=None,excluded_ingredients=[]),meal_calorie_target=None)

class Model(BaseModel):model_config=ConfigDict(extra='forbid')
class Credentials(Model):
    username:str=Field(min_length=3,max_length=32,pattern=r'^[\w\-\u4e00-\u9fff]+$')
    password:str=Field(min_length=8,max_length=128)
class Profile(Model):
    region:str=Field(default='',max_length=80)
    likes:list[str]=Field(default_factory=list,max_length=20)
    dislikes:list[str]=Field(default_factory=list,max_length=20)
    spice:Literal['不限','不吃辣','微辣','喜欢辣']='不限'
    allergies_status:Literal['unknown','confirmed_none','confirmed']='unknown'
    allergies:list[str]=Field(default_factory=list,max_length=20)
    excluded:list[str]=Field(default_factory=list,max_length=20)
    kcal_min:int|None=Field(default=None,ge=0,le=5000)
    kcal_max:int|None=Field(default=None,ge=0,le=5000)
    @model_validator(mode='after')
    def consistent(self):
        if (self.kcal_min is None)!=(self.kcal_max is None) or (self.kcal_min is not None and self.kcal_min>self.kcal_max):raise ValueError('热量目标需填写完整且下限不大于上限')
        if self.allergies_status=='confirmed' and not self.allergies:raise ValueError('请填写已知过敏食材')
        if self.allergies_status!='confirmed' and self.allergies:raise ValueError('过敏状态与食材清单不一致')
        if any(not x.strip() or len(x)>40 for xs in [self.likes,self.dislikes,self.allergies,self.excluded] for x in xs):raise ValueError('食材名称不能为空或超过40字')
        return self
    def stored(self):
        return dict(region=self.region,preferences=dict(likes=list(dict.fromkeys(self.likes)),dislikes=self.dislikes,spice=self.spice),hard_constraints=dict(allergies_status=self.allergies_status,allergies=self.allergies if self.allergies_status!='unknown' else None,excluded_ingredients=self.excluded),meal_calorie_target=dict(min=self.kcal_min,max=self.kcal_max,unit='kcal') if self.kcal_min is not None else None)
class MealRequest(Model):
    meal:Literal['早餐','午餐','晚餐','加餐']='晚餐'
    notes:str=Field(default='',max_length=1000)
    dining_region:str=Field(default='',max_length=80)
    available_ingredients:list[str]=Field(default_factory=list,max_length=40)
    pantry_items:list[str]=Field(default_factory=lambda:['水','盐','食用油'],max_length=30)
    equipment:list[str]=Field(default_factory=lambda:['炒锅','电饭煲'],max_length=10)
    allow_purchase:bool=True
    max_minutes:int=Field(default=40,ge=5,le=180)
    exclude_fried:bool=False
    budget:int|None=Field(default=None,ge=1)
    budget_currency:Literal['CNY','HKD']='CNY'
    budget_scope:Literal['per_person','whole_meal']='per_person'
    @model_validator(mode='after')
    def strings(self):
        if any(not x.strip() or len(x)>40 for xs in [self.available_ingredients,self.pantry_items,self.equipment] for x in xs):raise ValueError('食材/设备条目无效')
        return self
    def stored(self):
        r=self.model_dump();r['additional_notes']=r.pop('notes');return r
class Generate(Model):
    language:Literal['zh-CN','en']='zh-CN'
    mode:Literal['personal_cook','personal_takeout']='personal_takeout'
    request:MealRequest=Field(default_factory=MealRequest)
    parent_id:int|None=None
    feedback:str=Field(default='',max_length=1000)
class TranslationBatch(Model):
    job_ids:list[int]=Field(max_length=20)
class RoomCreate(Model):
    name:str=Field(default='一起吃饭',min_length=1,max_length=40)
    mode:Literal['group_cook','group_takeout']='group_takeout'
    request:MealRequest=Field(default_factory=MealRequest)
class Join(Model):code:str=Field(min_length=6,max_length=6,pattern='^[A-Za-z0-9]+$')
class Submit(Model):notes:str=Field(default='',max_length=500)
class RoomGenerate(Model):
    language:Literal['zh-CN','en']='zh-CN'
    parent_id:int|None=None
    feedback:str=Field(default='',max_length=1000)

def create_app(db_path=None,model_invoke=None,cooldown=8):
    database=Path(db_path or os.environ.get('EAT_DB_PATH',ROOT/'data/local.sqlite3'))
    database.parent.mkdir(parents=True,exist_ok=True)
    @contextmanager
    def db():
        c=sqlite3.connect(database,timeout=15);c.row_factory=sqlite3.Row;c.execute('PRAGMA foreign_keys=ON')
        try:yield c;c.commit()
        except Exception:c.rollback();raise
        finally:c.close()
    with db() as c:
        c.executescript('''
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE NOT NULL,password TEXT NOT NULL,salt TEXT NOT NULL,profile TEXT NOT NULL,created REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,csrf TEXT NOT NULL,expires REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS rooms(id INTEGER PRIMARY KEY,code TEXT UNIQUE NOT NULL,name TEXT NOT NULL,host_id INTEGER NOT NULL REFERENCES users(id),mode TEXT NOT NULL,request TEXT NOT NULL,revision INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS members(room_id INTEGER REFERENCES rooms(id) ON DELETE CASCADE,user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,submission TEXT,PRIMARY KEY(room_id,user_id));
        CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY,user_id INTEGER REFERENCES users(id),room_id INTEGER REFERENCES rooms(id),revision INTEGER,status TEXT NOT NULL,input TEXT NOT NULL,result TEXT,errors TEXT,created REAL NOT NULL,parent_id INTEGER,feedback TEXT NOT NULL DEFAULT '');
        CREATE TABLE IF NOT EXISTS job_translations(job_id INTEGER PRIMARY KEY REFERENCES jobs(id) ON DELETE CASCADE,title TEXT,result TEXT);
        CREATE INDEX IF NOT EXISTS job_user_time ON jobs(user_id,created);
        ''')
    with db() as c:
        if 'progress' not in {r['name'] for r in c.execute('PRAGMA table_info(jobs)')}:
            c.execute("ALTER TABLE jobs ADD COLUMN progress TEXT NOT NULL DEFAULT '{}'")
    executor=ThreadPoolExecutor(max_workers=2,thread_name_prefix='meal')
    @asynccontextmanager
    async def lifespan(app):
        with db() as c:
            c.execute("UPDATE jobs SET status='interrupted',errors=? WHERE status='running'",(dump(['上一次运行已中断，可以重新生成']),))
        yield
        executor.shutdown(wait=False,cancel_futures=True)
    app=FastAPI(title='吃什么 · 本地版',lifespan=lifespan,docs_url=None,redoc_url=None)
    @app.exception_handler(RequestValidationError)
    async def validation_error(request,exc):
        if any(e.get('loc',()) and e['loc'][-1]=='budget' for e in exc.errors()):
            return JSONResponse(status_code=422,content={'detail':'预算请填写大于0的整数，或留空不填。'})
        return await request_validation_exception_handler(request,exc)
    app.state.db=db;app.state.invoke=model_invoke or invoke;app.state.pool=executor
    app.state.db_path=database
    login_attempts={};attempt_lock=threading.Lock()
    translation_lock=threading.Lock()
    @app.middleware('http')
    async def guard(request,call_next):
        host=request.headers.get('host','').split(':')[0]
        allowed_hosts={'127.0.0.1','localhost','testserver'}
        render_host=os.environ.get('RENDER_EXTERNAL_HOSTNAME','').strip().lower()
        if render_host:allowed_hosts.add(render_host)
        if host.lower() not in allowed_hosts:
            return JSONResponse({'detail':'本地版仅允许本机访问'},status_code=403)
        if request.method not in ['GET','HEAD','OPTIONS']:
            origin=request.headers.get('origin')
            if origin and urlsplit(origin).netloc!=request.headers.get('host'):
                return JSONResponse({'detail':'请从本地网页提交请求'},status_code=403)
            try:length=int(request.headers.get('content-length','0'))
            except ValueError:return JSONResponse({'detail':'请求长度错误'},status_code=400)
            if length>32768:return JSONResponse({'detail':'提交内容过长'},status_code=413)
        response=await call_next(request)
        response.headers['X-Content-Type-Options']='nosniff'
        response.headers['X-Frame-Options']='DENY'
        response.headers['Referrer-Policy']='same-origin'
        if request.url.path.startswith('/api/'):response.headers['Cache-Control']='no-store'
        return response
    def current(request:Request):
        token=request.cookies.get('eat_session','');digest=hashlib.sha256(token.encode()).hexdigest()
        with db() as c:r=c.execute('SELECT u.*,s.csrf FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token=? AND s.expires>?',(digest,time.time())).fetchone()
        if not r:raise HTTPException(401,'请先登录')
        if request.method not in ['GET','HEAD'] and not hmac.compare_digest(request.headers.get('x-csrf-token',''),r['csrf']):raise HTTPException(403,'页面已过期，请刷新后重试')
        return dict(r)
    def session(response,user_id):
        token=secrets.token_urlsafe(32);csrf=secrets.token_urlsafe(24)
        with db() as c:
            c.execute('DELETE FROM sessions WHERE expires<?',(time.time(),))
            c.execute('INSERT INTO sessions VALUES(?,?,?,?)',(hashlib.sha256(token.encode()).hexdigest(),user_id,csrf,time.time()+7*86400))
        response.set_cookie('eat_session',token,httponly=True,secure=os.environ.get('RENDER','').lower()=='true',samesite='strict',max_age=7*86400)
        return csrf
    @app.get('/api/me')
    def me(u=Depends(current)):
        return dict(id=u['id'],username=u['username'],profile=json.loads(u['profile']),csrf=u['csrf'],model_ready=key_available() or model_invoke is not None)
    @app.post('/api/register')
    def register(body:Credentials,response:Response):
        salt=secrets.token_hex(16);pw=hashlib.pbkdf2_hmac('sha256',body.password.encode(),bytes.fromhex(salt),600000).hex()
        try:
            with db() as c:uid=c.execute('INSERT INTO users(username,password,salt,profile,created) VALUES(?,?,?,?,?)',(body.username,pw,salt,dump(default_profile()),time.time())).lastrowid
        except sqlite3.IntegrityError:raise HTTPException(409,'这个用户名已被使用')
        return dict(id=uid,csrf=session(response,uid))
    @app.post('/api/login')
    def login(body:Credentials,response:Response):
        with attempt_lock:
            now=time.time();recent=[t for t in login_attempts.get(body.username,[]) if t>now-60]
            if len(recent)>=6:raise HTTPException(429,'尝试次数较多，请一分钟后再试')
            login_attempts[body.username]=recent+[now]
        with db() as c:u=c.execute('SELECT * FROM users WHERE username=?',(body.username,)).fetchone()
        if not u:raise HTTPException(401,'用户名或密码不正确')
        pw=hashlib.pbkdf2_hmac('sha256',body.password.encode(),bytes.fromhex(u['salt']),600000).hex()
        if not hmac.compare_digest(pw,u['password']):raise HTTPException(401,'用户名或密码不正确')
        with attempt_lock:login_attempts.pop(body.username,None)
        return dict(csrf=session(response,u['id']))
    @app.post('/api/logout')
    def logout(request:Request,response:Response,u=Depends(current)):
        with db() as c:c.execute('DELETE FROM sessions WHERE token=?',(hashlib.sha256(request.cookies['eat_session'].encode()).hexdigest(),))
        response.delete_cookie('eat_session');return {'ok':True}
    @app.put('/api/profile')
    def save_profile(body:Profile,u=Depends(current)):
        with db() as c:
            c.execute('UPDATE users SET profile=? WHERE id=?',(dump(body.stored()),u['id']))
            rooms=[r[0] for r in c.execute('SELECT room_id FROM members WHERE user_id=?',(u['id'],))]
            c.execute('UPDATE members SET submission=NULL WHERE user_id=?',(u['id'],))
            for rid in rooms:c.execute('UPDATE rooms SET revision=revision+1 WHERE id=?',(rid,))
        return {'profile':body.stored()}
    def membership(c,rid,uid):
        room=c.execute('SELECT r.* FROM rooms r JOIN members m ON m.room_id=r.id WHERE r.id=? AND m.user_id=?',(rid,uid)).fetchone()
        if not room:raise HTTPException(404,'找不到房间，或你尚未加入')
        return dict(room)
    def room_data(c,rid,uid):
        room=membership(c,rid,uid)
        people=c.execute('SELECT u.id,u.username,m.submission FROM members m JOIN users u ON u.id=m.user_id WHERE room_id=? ORDER BY u.id',(rid,)).fetchall()
        room['request']=json.loads(room['request'])
        room['members']=[]
        for person in people:
            submission=json.loads(person['submission']) if person['submission'] else None
            # 仅向同房间成员显示已提交的口味快照，不公开完整私人档案。
            preferences=(submission.get('profile',{}).get('preferences',{}) if submission else {})
            room['members'].append(dict(id=person['id'],username=person['username'],submitted=submission is not None,is_host=person['id']==room['host_id'],
                shared_preferences=dict(likes=preferences.get('likes',[]),dislikes=preferences.get('dislikes',[]),spice=preferences.get('spice','不限')) if submission else None,
                meal_notes=submission.get('notes','') if submission else None))
        return room
    @app.get('/api/rooms')
    def rooms(u=Depends(current)):
        with db() as c:rs=[dict(r) for r in c.execute('SELECT r.* FROM rooms r JOIN members m ON r.id=m.room_id WHERE m.user_id=? ORDER BY r.id DESC',(u['id'],))]
        return {'rooms':[dict(id=r['id'],name=r['name'],code=r['code'],mode=r['mode']) for r in rs]}
    @app.post('/api/rooms')
    def create_room(body:RoomCreate,u=Depends(current)):
        with db() as c:
            code=secrets.token_hex(3).upper()
            rid=c.execute('INSERT INTO rooms(code,name,host_id,mode,request) VALUES(?,?,?,?,?)',(code,body.name,u['id'],body.mode,dump(body.request.stored()))).lastrowid
            c.execute('INSERT INTO members VALUES(?,?,NULL)',(rid,u['id']))
            return room_data(c,rid,u['id'])
    @app.post('/api/rooms/join')
    def join(body:Join,u=Depends(current)):
        with db() as c:
            r=c.execute('SELECT * FROM rooms WHERE code=?',(body.code.upper(),)).fetchone()
            if not r:raise HTTPException(404,'邀请码不存在，请检查后重试')
            if c.execute('SELECT 1 FROM members WHERE room_id=? AND user_id=?',(r['id'],u['id'])).fetchone():return room_data(c,r['id'],u['id'])
            if c.execute('SELECT count(*) FROM members WHERE room_id=?',(r['id'],)).fetchone()[0]>=8:raise HTTPException(409,'房间最多8人')
            c.execute('INSERT INTO members VALUES(?,?,NULL)',(r['id'],u['id']))
            c.execute('UPDATE rooms SET revision=revision+1 WHERE id=?',(r['id'],))
            return room_data(c,r['id'],u['id'])
    @app.get('/api/rooms/{rid}')
    def get_room(rid:int,u=Depends(current)):
        with db() as c:return room_data(c,rid,u['id'])
    @app.post('/api/rooms/{rid}/submit')
    def submit(rid:int,body:Submit,u=Depends(current)):
        with db() as c:
            membership(c,rid,u['id'])
            c.execute('UPDATE members SET submission=? WHERE room_id=? AND user_id=?',(dump(dict(profile=json.loads(u['profile']),notes=body.notes)),rid,u['id']))
            c.execute('UPDATE rooms SET revision=revision+1 WHERE id=?',(rid,))
            return room_data(c,rid,u['id'])
    @app.post('/api/rooms/{rid}/leave')
    def leave(rid:int,u=Depends(current)):
        with db() as c:
            r=membership(c,rid,u['id'])
            if r['host_id']==u['id']:raise HTTPException(409,'房主暂不能退出，可保留房间或改用另一个房间')
            c.execute('DELETE FROM members WHERE room_id=? AND user_id=?',(rid,u['id']))
            c.execute('UPDATE rooms SET revision=revision+1 WHERE id=?',(rid,))
        return {'ok':True}
    def build_input(ps,mode,req,room=None):
        return dict(mode=mode,operation='generate',language='zh-CN',profiles=ps,current_request=req,room=room,generation_context=dict(request_id=secrets.token_hex(8),room_revision=room['revision'] if room else None,stale=False),previous_result=None,conversation_summary='',latest_feedback=None,rejected_items=[],nutrition_reference=None)
    def parent_input(c,inp,parent_id,feedback,uid,rid):
        if not parent_id:
            if feedback:raise HTTPException(422,'请先生成一次方案再对话修改')
            return
        parent=c.execute('SELECT * FROM jobs WHERE id=?',(parent_id,)).fetchone()
        if not parent or parent['status']!='done' or parent['room_id']!=rid or (rid is None and parent['user_id']!=uid):raise HTTPException(404,'原推荐不存在或无法修改')
        previous=json.loads(parent['result'])
        previous.pop('display_en',None)
        previous.pop('translation_unavailable',None)
        if previous.get('mode')!=inp['mode']:raise HTTPException(409,'用餐模式已变化，请重新生成')
        if rid and parent['revision']!=inp['room']['revision']:raise HTTPException(409,'成员需求已更新，请先重新生成共同方案')
        inp.update(operation='revise',previous_result=previous,latest_feedback=feedback)
        # 组队也继承已生效的本次条件；上方已验证房间需求版本一致。
        old_input=json.loads(parent['input'])
        inp['current_request']=copy.deepcopy(old_input['current_request'])
        inp['rejected_family_ids']=old_input.get('rejected_family_ids',[])
        # 明确、有限的结构化反馈；不让普通文本解除档案中的过敏/忌口。
        if any(x in feedback for x in ['不要炸','不吃炸','不要油炸']):inp['current_request']['exclude_fried']=True
        if any(x in feedback for x in ['换一批','换几个','换三个','换3个']):
            cat={x['candidate_id']:x for x in candidates_for(inp)}
            inp['rejected_family_ids']=list(set(inp.get('rejected_family_ids',[]))|{cat[d['candidate_id']]['family'] for o in previous.get('options',[]) for d in o['dishes'] if d.get('candidate_id') in cat})
    def set_progress(jid,stage):
        with db() as c:
            c.execute("UPDATE jobs SET progress=? WHERE id=? AND status='running'",(dump(dict(stage=stage,updated=time.time())),jid))
    def perform(jid,inp,uid,rid,revision,profile_at_start):
        try:
            result=generate_meal(inp,app.state.invoke,on_progress=lambda stage:set_progress(jid,stage))
            if result['status']=='checked' and inp.get('display_language')=='en':
                set_progress(jid,'translating')
                try:
                    result['result']['display_en']=english_display(result['result'],app.state.invoke)
                except Exception:
                    result['result']['translation_unavailable']=True
            set_progress(jid,'finalizing')
            with db() as c:
                c.execute('BEGIN IMMEDIATE')
                if rid:
                    r=c.execute('SELECT revision FROM rooms WHERE id=?',(rid,)).fetchone();stale=not r or r[0]!=revision
                else:stale=c.execute('SELECT profile FROM users WHERE id=?',(uid,)).fetchone()[0]!=profile_at_start
                if stale:status='stale';shown=None;errors=['需求已经变化，请使用最新资料重新生成']
                elif result['status']=='checked':status='done';shown=result['result'];errors=[]
                else:
                    status='failed';shown=None
                    errors=['模型服务暂时未能响应，请稍后再试'] if result['status']=='service_error' else ['这次方案未通过检查，请重新生成或调整需求。']
                c.execute('UPDATE jobs SET status=?,result=?,errors=? WHERE id=?',(status,dump(shown) if shown else None,dump(errors),jid))
            audit=database.parent/'audits';audit.mkdir(parents=True,exist_ok=True)
            (audit/(str(jid)+'.json')).write_text(dump(dict(input=inp,generation=result,final_status=status)),encoding='utf-8')
        except Exception:
            with db() as c:c.execute("UPDATE jobs SET status='failed',errors=? WHERE id=? AND status='running'",(dump(['处理推荐时出现错误，请稍后重试']),jid))
    def enqueue(c,inp,uid,rid,parent_id,feedback,profile_at_start):
        # 事务中的唯一检查；不在模型调用期间持有数据库锁。
        active=c.execute("SELECT 1 FROM jobs WHERE status='running' AND (user_id=? OR (? IS NOT NULL AND room_id=?))",(uid,rid,rid)).fetchone()
        if active:raise HTTPException(409,'正在生成方案，请等待当前任务完成')
        recent=c.execute('SELECT max(created),count(*) FROM jobs WHERE user_id=? AND created>?',(uid,time.time()-86400)).fetchone()
        if recent[1]>=30:raise HTTPException(429,'今天已生成30次，请明天再试')
        if recent[0] and time.time()-recent[0]<cooldown:raise HTTPException(429,'请稍等几秒再生成')
        if inp['mode'].endswith('takeout'):
            inp['takeout_candidates']=candidates_for(inp)
            inp.update(prefer_personal_candidates(inp))
        revision=inp['room']['revision'] if rid else None
        jid=c.execute('INSERT INTO jobs(user_id,room_id,revision,status,input,created,parent_id,feedback) VALUES(?,?,?,?,?,?,?,?)',(uid,rid,revision,'running',dump(inp),time.time(),parent_id,feedback)).lastrowid
        c.execute('UPDATE jobs SET progress=? WHERE id=?',(dump(dict(stage='queued',updated=time.time())),jid))
        return jid,revision
    @app.post('/api/recommendations')
    def personal(body:Generate,u=Depends(current)):
        profile=json.loads(u['profile']);profile['member_id']='u'+str(u['id'])
        inp=build_input([profile],body.mode,body.request.stored())
        inp['display_language']=body.language
        with db() as c:
            c.execute('BEGIN IMMEDIATE');parent_input(c,inp,body.parent_id,body.feedback,u['id'],None)
            jid,revision=enqueue(c,inp,u['id'],None,body.parent_id,body.feedback,u['profile'])
        executor.submit(perform,jid,inp,u['id'],None,revision,u['profile'])
        return {'job_id':jid}
    @app.post('/api/rooms/{rid}/generate')
    def group_generate(rid:int,body:RoomGenerate,u=Depends(current)):
        with db() as c:
            c.execute('BEGIN IMMEDIATE');room=membership(c,rid,u['id'])
            rows=c.execute('SELECT user_id,submission FROM members WHERE room_id=? ORDER BY user_id',(rid,)).fetchall()
            if len(rows)<2:raise HTTPException(409,'至少两名成员加入后才能生成共同方案')
            if any(r['submission'] is None for r in rows):raise HTTPException(409,'请等待所有成员提交本次需求')
            ps=[];notes=[]
            for row in rows:
                s=json.loads(row['submission']);p=s['profile'];p['member_id']='u'+str(row['user_id']);ps.append(p)
                if s['notes']:notes.append(p['member_id']+'：'+s['notes'])
            req=json.loads(room['request']);req['additional_notes']+='\n'+'\n'.join(notes)
            inp=build_input(ps,room['mode'],req,dict(room_id=str(rid),members=[p['member_id'] for p in ps],revision=room['revision']))
            inp['display_language']=body.language
            parent_input(c,inp,body.parent_id,body.feedback,u['id'],rid)
            jid,revision=enqueue(c,inp,u['id'],rid,body.parent_id,body.feedback,u['profile'])
        executor.submit(perform,jid,inp,u['id'],rid,revision,u['profile'])
        return {'job_id':jid}
    def visible_job(c,row,uid):
        if row['room_id']:membership(c,row['room_id'],uid)
        elif row['user_id']!=uid:raise HTTPException(404,'找不到这条推荐')
        return row
    def serialize_job(c,row):
        r=dict(row);stale=False
        if r['room_id']:
            room=c.execute('SELECT revision FROM rooms WHERE id=?',(r['room_id'],)).fetchone();stale=not room or room[0]!=r['revision']
        else:
            current_profile=json.loads(c.execute('SELECT profile FROM users WHERE id=?',(r['user_id'],)).fetchone()[0])
            old_profile=json.loads(r['input'])['profiles'][0];old_profile.pop('member_id',None)
            stale=current_profile!=old_profile
        result=json.loads(r['result']) if r['result'] and r['status']=='done' else None
        cached=c.execute('SELECT title,result FROM job_translations WHERE job_id=?',(r['id'],)).fetchone()
        if result and cached and cached['result']:result['display_en']=json.loads(cached['result'])
        from takeout_nutrition import add_takeout_references
        result=add_takeout_references(result)
        title_en=(result or {}).get('display_en',{}).get('options',[{}])[0].get('title') if (result or {}).get('display_en',{}).get('options') else None
        title_en=title_en or (cached['title'] if cached else None)
        return dict(elapsed_seconds=max(0,int(time.time()-r['created'])),progress=json.loads(r['progress'] or '{}'),mode=json.loads(r['input']).get('mode'),id=r['id'],room_id=r['room_id'],status=r['status'],stale=stale,result=result,title_en=title_en,errors=json.loads(r['errors'] or '[]'),created=r['created'],feedback=r['feedback'])
    @app.get('/api/jobs/{jid}')
    def get_job(jid:int,u=Depends(current)):
        with db() as c:
            row=c.execute('SELECT * FROM jobs WHERE id=?',(jid,)).fetchone()
            if not row:raise HTTPException(404,'找不到这条推荐')
            visible_job(c,row,u['id']);return serialize_job(c,row)
    @app.get('/api/jobs/{jid}/events')
    def job_events(jid:int,request:Request,u=Depends(current)):
        # Check access before starting HTTP 200, then recheck during the stream.
        with db() as c:
            row=c.execute('SELECT * FROM jobs WHERE id=?',(jid,)).fetchone()
            if not row:raise HTTPException(404,'找不到这条推荐')
            visible_job(c,row,u['id'])
        async def events():
            previous=None;heartbeat=time.monotonic()
            while not await request.is_disconnected():
                try:
                    user=current(request)
                    with db() as c:
                        row=c.execute('SELECT * FROM jobs WHERE id=?',(jid,)).fetchone()
                        if not row:raise HTTPException(404)
                        visible_job(c,row,user['id'])
                        terminal=row['status']!='running'
                        data=serialize_job(c,row) if terminal else dict(id=jid,status='running',elapsed_seconds=max(0,int(time.time()-row['created'])),created=row['created'],progress=json.loads(row['progress'] or '{}'))
                except HTTPException:
                    yield 'event: access_lost\ndata: {}\n\n'
                    return
                payload=dump(data)
                if terminal or payload!=previous:
                    yield 'event: '+('complete' if terminal else 'progress')+'\ndata: '+payload+'\n\n'
                    previous=payload;heartbeat=time.monotonic()
                elif time.monotonic()-heartbeat>=10:
                    yield ': keep-alive\n\n';heartbeat=time.monotonic()
                if terminal:return
                await asyncio.sleep(.3)
        return StreamingResponse(events(),media_type='text/event-stream',headers={'Cache-Control':'no-cache, no-transform','X-Accel-Buffering':'no'})
    @app.get('/api/history')
    def history(room_id:int|None=None,u=Depends(current)):
        with db() as c:
            if room_id:
                membership(c,room_id,u['id']);rows=c.execute('SELECT * FROM jobs WHERE room_id=? ORDER BY id DESC LIMIT 20',(room_id,)).fetchall()
            else:rows=c.execute('SELECT * FROM jobs WHERE user_id=? AND room_id IS NULL ORDER BY id DESC LIMIT 20',(u['id'],)).fetchall()
            return {'jobs':[serialize_job(c,r) for r in rows]}
    def translation_row(c,jid,uid):
        row=c.execute('SELECT * FROM jobs WHERE id=?',(jid,)).fetchone()
        if not row:raise HTTPException(404,'找不到这条推荐')
        visible_job(c,row,uid)
        if row['status']!='done' or not row['result']:raise HTTPException(409,'这条记录没有可翻译的推荐')
        return row
    @app.post('/api/history/translate')
    def translate_history(body:TranslationBatch,u=Depends(current)):
        # Translate only missing list titles in one request. Check every row before calling the model.
        with translation_lock:
            with db() as c:
                rows=[translation_row(c,jid,u['id']) for jid in dict.fromkeys(body.job_ids)]
                jobs=[serialize_job(c,row) for row in rows]
            missing=[j for j in jobs if not j['title_en'] and j['result'].get('options')]
            if missing:
                payload={'options':[{'title':j['result']['options'][0]['title']} for j in missing]}
                try:translated=english_display(payload,app.state.invoke)
                except Exception:raise HTTPException(503,'英文翻译暂不可用，请稍后重试')
                with db() as c:
                    for j,o in zip(missing,translated['options']):
                        c.execute('INSERT INTO job_translations(job_id,title) VALUES(?,?) ON CONFLICT(job_id) DO UPDATE SET title=excluded.title',(j['id'],o['title']))
            with db() as c:return {'titles':{str(jid):serialize_job(c,translation_row(c,jid,u['id']))['title_en'] for jid in dict.fromkeys(body.job_ids)}}
    @app.post('/api/jobs/{jid}/translate')
    def translate_job(jid:int,u=Depends(current)):
        with translation_lock:
            with db() as c:job=serialize_job(c,translation_row(c,jid,u['id']))
            if not job['result'].get('display_en'):
                original=copy.deepcopy(job['result']);original.pop('translation_unavailable',None)
                for option in original.get('options',[]):
                    for dish in option.get('dishes',[]):dish.pop('calorie_reference',None)
                try:translated=english_display(original,app.state.invoke)
                except Exception:raise HTTPException(503,'英文翻译暂不可用，请稍后重试')
                title=translated.get('options',[{}])[0].get('title') if translated.get('options') else None
                with db() as c:
                    c.execute('INSERT INTO job_translations(job_id,title,result) VALUES(?,?,?) ON CONFLICT(job_id) DO UPDATE SET title=excluded.title,result=excluded.result',(jid,title,dump(translated)))
            with db() as c:return serialize_job(c,translation_row(c,jid,u['id']))
    @app.get('/api/health')
    def health():return dict(ok=True,version='local-0.1',prompt_version='1.4')
    app.mount('/static',StaticFiles(directory=STATIC),name='static')
    @app.get('/')
    def index():return FileResponse(STATIC/'index.html')
    return app

app=create_app()
