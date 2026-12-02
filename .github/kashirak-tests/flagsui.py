# يدوي (مش بالبوابة): بدو سيرفر محلي (wrangler pages dev --d1 DB=localtest --persist-to \$SRV_STATE) على المنفذ 8788
# مفاتيح المحل: التطبيق (متصفح حقيقي) بيستقبل المفتاح مع المزامنة من السيرفر الحقيقي (محلي)، وبيبيّن/بيخفي الميزة، وبيضل بآخر قيمة بدون نت، وردّ تالف ما بيكسره
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import json,urllib.request,urllib.error,hashlib,sqlite3,glob,time
BASE='http://127.0.0.1:8788/kashirak-api'
DBF=[f for f in glob.glob(__import__('os').environ.get('SRV_STATE','.')+'/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if 'metadata' not in f][0]
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
def call(path,body=None,tok=None,dev='DX',cookie=None):
    h={'content-type':'application/json','x-device':dev}
    if tok: h['authorization']='Bearer '+tok
    if cookie: h['cookie']=cookie
    rq=urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers=h)
    try:
        with urllib.request.urlopen(rq,timeout=20) as r: return r.status,json.loads(r.read() or '{}')
    except urllib.error.HTTPError as e: return e.code,json.loads(e.read() or '{}')
suf=str(int(time.time()))[-6:]; st,r=call('/register',{'phone':'058'+suf,'password':'1234','device':'DX','name':'محل','owner':'م'}); tok=r['token']; sid=r['shop']['id']
db=sqlite3.connect(DBF); db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT)"); db.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT, user_id INTEGER, expires_at INTEGER)"); db.execute("INSERT OR REPLACE INTO users (id,email) VALUES (1,'power.ai.m10@gmail.com')")
sess='uisess'+suf; th=hashlib.sha256(sess.encode()).hexdigest(); db.execute("INSERT INTO sessions (token,user_id,expires_at) VALUES (?,?,?)",(th,1,int(time.time())+3600)); db.execute("DELETE FROM ksr_sig WHERE shop='*' AND k='flags'"); db.commit(); CK='mme_s='+sess
state={'offline':False,'bad':False}
def fwd(route,req):
    if state['offline']: return route.abort()
    path=req.url.split('/kashirak-api',1)[1]; h={k:v for k,v in req.headers.items() if k.lower() in ('content-type','authorization','x-device')}
    rq=urllib.request.Request(BASE+path,data=req.post_data.encode() if req.post_data else None,headers=h,method=req.method)
    try:
        with urllib.request.urlopen(rq,timeout=20) as rr: code,body=rr.status,rr.read()
    except urllib.error.HTTPError as e: code,body=e.code,e.read()
    if state['bad'] and '/state' in path and code==200:
        d=json.loads(body); d['flags']=['x']; body=json.dumps(d).encode()
    route.fulfill(status=code,content_type='application/json',body=body,headers={'access-control-allow-origin':'*'})
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept()); pg.route('**/kashirak-api/**',fwd)
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED)
    pg.evaluate("([t,s])=>{ localStorage.setItem('kashirak-api','https://academy.marketingmiddleeast.com/kashirak-api'); localStorage.setItem(DEVKEY,JSON.stringify({id:'DX',ts:1,seen:1})); localStorage.setItem(CKEY,JSON.stringify({token:t,main:'DX',phone:'058',multi:true,sellers:[],ver:0,shopId:s})) }",[tok,sid])
    pg.reload(); pg.wait_for_timeout(1500); pg.evaluate("()=>{ closeSheet(); LICREADY=false; licCheckStored=async()=>{} }")
    PULL="async()=>{ await cloudPull(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); return [flag('test_badge'), cloudCard().includes('flagBadge')] }"
    r=pg.evaluate(PULL); ok('الافتراضي: المفتاح مطفي والميزة مخفية',r==[False,False],r)
    call('/admin/flags',{'shop':sid,'name':'test_badge','v':1},cookie=CK); r=pg.evaluate(PULL); ok('المالك شغّل المفتاح: وصل للتطبيق مع المزامنة والميزة ظهرت',r==[True,True],r)
    pg.reload(); pg.wait_for_timeout(1200); r=pg.evaluate("()=>[flag('test_badge')]"); ok('بعد إعادة فتح التطبيق: المفتاح محفوظ على الجهاز',r==[True],r)
    state['offline']=True; pg.evaluate("async()=>{ try{ await cloudPull() }catch(e){} }"); r=pg.evaluate("()=>[flag('test_badge')]"); ok('بدون نت: بيضل بآخر قيمة',r==[True],r)
    state['offline']=False; state['bad']=True; pg.evaluate("async()=>{ try{ await cloudPull() }catch(e){} }"); r=pg.evaluate("()=>[flag('test_badge')]"); ok('رد تالف من السيرفر (مصفوفة): التطبيق ما بينكسر وبيتجاهل الرد التالف وبيضل بآخر قيمة سليمة',r==[True],r); state['bad']=False
    call('/admin/flags',{'shop':sid,'name':'test_badge','v':1},cookie=CK); pg.evaluate(PULL); call('/admin/flags',{'shop':sid,'name':'test_badge','v':0},cookie=CK); r=pg.evaluate(PULL); ok('المالك طفّى المفتاح: اختفت الميزة بدون تحديث كود',r==[False,False],r)
    # المفاتيح ما بتتحكم بالبيانات: التطبيق ما بيغيّر أي بيانات بسبب المفتاح
    n1=pg.evaluate("()=>[S.sales.length,S.items.length,S.customers.length,JSON.stringify(S.items.map(i=>i.qty))]"); call('/admin/flags',{'shop':sid,'name':'test_badge','v':1},cookie=CK); pg.evaluate(PULL); n2=pg.evaluate("()=>[S.sales.length,S.items.length,S.customers.length,JSON.stringify(S.items.map(i=>i.qty))]")
    ok('تشغيل المفتاح ما غيّر ولا بيان (فواتير، أصناف، زبائن، كميات)',n1==n2,(n1[:3],n2[:3]))
    for t in ('ksr_sig','ksr_dev'):
        try: db.execute(f"DELETE FROM {t} WHERE shop=?",(sid,))
        except Exception: pass
    db.execute("DELETE FROM ksr_sig WHERE shop='*' AND k='flags'"); db.execute("DELETE FROM ksr_kv WHERE k='flags_log'"); db.execute("DELETE FROM ksr_shops WHERE id=?",(sid,)); db.execute("DELETE FROM sessions WHERE token=?",(th,)); db.commit()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
