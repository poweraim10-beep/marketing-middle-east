# يدوي (مش بالبوابة): بدو سيرفر محلي على 8788 (wrangler pages dev) وصفحة التطبيق على 8765. تجربة جافة /admin/shadow على السيرفر الحقيقي (محلي): بتطبّق عمليات معلّقة على لقطة المحل وبترجّع أعداد، وبدون أي كتابة
import json,urllib.request,urllib.error,hashlib,sqlite3,glob,sys,time,os
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8788/kashirak-api'
DBF=[f for f in glob.glob(os.environ.get('SRV_STATE','.')+'/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if 'metadata' not in f][0]
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
def call(path,body=None,tok=None,dev='DA',cookie=None,method=None):
    h={'content-type':'application/json','x-device':dev}
    if tok: h['authorization']='Bearer '+tok
    if cookie: h['cookie']=cookie
    rq=urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers=h,method=method or ('POST' if body is not None else 'GET'))
    try:
        with urllib.request.urlopen(rq,timeout=60) as r: return r.status,json.loads(r.read() or '{}')
    except urllib.error.HTTPError as e:
        try: return e.code,json.loads(e.read() or '{}')
        except: return e.code,{}
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
CNT="(o)=>({items:o.items.length,sales:o.sales.length,returns:o.returns.length,customers:o.customers.length,suppliers:(o.suppliers||[]).length,ledger:[...o.customers,...(o.suppliers||[])].reduce((a,c)=>a+(c.ledger||[]).length,0),qty:Math.round(o.items.reduce((a,i)=>a+(+i.qty||0),0)*1000)/1000})"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(); pg.clock.set_fixed_time('2026-12-05T10:00:00'); pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.customers.push({id:777,name:'زبون تجريبي',phone:'0599',ledger:[]}); save() }")
    base=pg.evaluate("()=>JSON.stringify(S)")
    ops=pg.evaluate("""()=>{ const T=Date.parse('2026-12-05T10:00:00')+1000, a=S.items[0], b=S.items[1];
      const sale=(id,ts,it,n,debt)=>({id,k:'sale',ts,lines:[lineOf(it,'piece',n)],disc:0,fee:0,total:it.price*n,cost:it.cost*n,pays:debt?{cash:0,app:0,debt:it.price*n}:{cash:it.price*n,app:0,debt:0},dName:debt?'زبون تجريبي':''});
      return [ sale('X1',T,a,3,false), sale('X2',T+10,b,2,true), {id:'X3',k:'pay',ts:T+20,cid:777,cname:'زبون تجريبي',amt:5}, {id:'X4',k:'exp',ts:T+30,name:'كهرباء',amt:12,per:'day'},
        {id:'X5',k:'rec',t:'ret',ts:T+40,sid:0,sts:T,tot:a.price*3,items:[[0,1]],who:'x'}, {id:'X6',k:'rec',t:'buy',ts:T+50,iid:a.id,iname:a.name,qty:4,cost:a.cost,paid:'cash',who:'x'} ] }""")
    pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",json.dumps(ops)); exp=pg.evaluate(CNT+"(S)") if False else pg.evaluate("()=>("+CNT+")(S)")
    b.close()
suf=str(int(time.time()))[-6:]
st,r=call('/register',{'phone':'059'+suf+'9','password':'1234','device':'DA','name':'محل','owner':'م'}); tok=r.get('token'); sid=(r.get('shop') or {}).get('id')
ok('تسجيل محل تجريبي (محلياً)',tok and sid)
st,r=call('/state',{'device':'DA','base':0,'data':'p:'+base,'meta':{}},tok=tok,method='PUT'); ok('رفع لقطة المحل (كأنه الجهاز الأساسي)',st==200,(st,r))
db=sqlite3.connect(DBF)
for o in ops: db.execute("INSERT OR REPLACE INTO ksr_ops (shop,id,dev,t,data) VALUES (?,?,?,?,?)",(sid,o['id'],'DB',int(time.time()*1000)+int(o['ts']%1000),json.dumps(o)))
db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT)"); db.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT, user_id INTEGER, expires_at INTEGER)"); db.execute("INSERT OR REPLACE INTO users (id,email) VALUES (1,'power.ai.m10@gmail.com')")
sess='tshadow'+suf; db.execute("INSERT INTO sessions (token,user_id,expires_at) VALUES (?,?,?)",(hashlib.sha256(sess.encode()).hexdigest(),1,int(time.time())+3600)); db.commit()
CK='mme_s='+sess
def tbl(n): return db.execute("SELECT COUNT(*) FROM "+n+" WHERE shop=?",(sid,)).fetchone()[0]
snap=(tbl('ksr_ops'),tbl('ksr_chunks'),db.execute("SELECT version,size FROM ksr_shops WHERE id=?",(sid,)).fetchone())
st,_=call('/admin/shadow?shop='+sid); ok('بدون جلسة المالك: ممنوع',st in (302,401,403),st)
st,r=call('/admin/shadow?shop='+sid,cookie=CK); print(st,r)
ok('التجربة الجافة اشتغلت',st==200 and r.get('ok'),(st,r))
ok('عدد العمليات المطبّقة = 6',r.get('ops')==6,r.get('ops'))
ok('نتيجة السيرفر (أعداد الأصناف والمبيعات والمرتجعات والدفاتر والكميات) = نتيجة المتصفح بالضبط',r.get('after')==exp,(r.get('after'),exp))
ok('الأعداد تغيّرت فعلاً عن اللقطة الأصلية',r.get('before')!=r.get('after'))
snap2=(tbl('ksr_ops'),tbl('ksr_chunks'),db.execute("SELECT version,size FROM ksr_shops WHERE id=?",(sid,)).fetchone())
ok('بدون أي كتابة: العمليات واللقطة والنسخة كلها نفسها بعد التجربة',snap==snap2,(snap,snap2))
ok('الرد ما فيه أسماء ولا هواتف',not any(x in json.dumps(r,ensure_ascii=False) for x in ('زبون تجريبي','0599')))
print('ms',r.get('ms')); print('PASS' if all(c for _,c,_ in R) else 'FAIL')
