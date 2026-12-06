# يدوي (مش بالبوابة): بدو سيرفر محلي (wrangler pages dev) على 8788. سجل العمليات المرتّب على السيرفر الحقيقي بقاعدة محلية: مقفول بدون المفتاح، ترقيم تسلسلي، ما في تكرار، جهازين بنفس المحل، سحب من رقم معين
import json,urllib.request,urllib.error,hashlib,sqlite3,glob,time,os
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
        with urllib.request.urlopen(rq,timeout=30) as r: return r.status,json.loads(r.read() or '{}')
    except urllib.error.HTTPError as e:
        try: return e.code,json.loads(e.read() or '{}')
        except: return e.code,{}
suf=str(int(time.time()))[-6:]; ph='059'+suf+'7'
st,r=call('/register',{'phone':ph,'password':'1234','device':'DA','name':'محل','owner':'م'}); tokA=r.get('token'); sid=(r.get('shop') or {}).get('id')
st,r=call('/login',{'phone':ph,'password':'1234','device':'DB'},dev='DB'); tokB=r.get('token') or tokA
ok('تسجيل محل بجهازين (محلياً)',tokA and sid,(bool(tokA),bool(tokB),st))
db=sqlite3.connect(DBF); db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT)"); db.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT, user_id INTEGER, expires_at INTEGER)"); db.execute("INSERT OR REPLACE INTO users (id,email) VALUES (1,'power.ai.m10@gmail.com')")
sess='tlog'+suf; db.execute("INSERT INTO sessions (token,user_id,expires_at) VALUES (?,?,?)",(hashlib.sha256(sess.encode()).hexdigest(),1,int(time.time())+3600)); db.commit(); CK='mme_s='+sess
def cnt(): return db.execute("SELECT COUNT(*) FROM ksr_log WHERE shop=?",(sid,)).fetchone()[0]
def other(): return (db.execute("SELECT COUNT(*) FROM ksr_ops WHERE shop=?",(sid,)).fetchone()[0],db.execute("SELECT COUNT(*) FROM ksr_chunks WHERE shop=?",(sid,)).fetchone()[0],tuple(db.execute("SELECT version,size FROM ksr_shops WHERE id=?",(sid,)).fetchone()))
st,r=call('/log',{'ops':[{'id':'a1','k':'sale','ts':1}]},tok=tokA); ok('بدون المفتاح: السجل مقفول',st==403 and r.get('code')=='log_off',(st,r))
st,r=call('/admin/flags',{'shop':sid,'name':'logmode','v':1},cookie=CK); ok('تفعيل المفتاح لهالمحل بس',st==200,(st,r))
o0=other()
st,r=call('/log',{'ops':[{'id':'a1','k':'sale','ts':1},{'id':'a2','k':'pay','ts':2},{'id':'a3','k':'exp','ts':3}]},tok=tokA,dev='DA'); ok('3 عمليات: أرقام 1،2،3',st==200 and r['seqs']=={'a1':1,'a2':2,'a3':3} and r['head']==3,(st,r))
st,r=call('/log',{'ops':[{'id':'a2','k':'pay','ts':2},{'id':'b1','k':'sale','ts':4}]},tok=tokB,dev='DB'); ok('إعادة عملية قديمة + عملية جديدة من جهاز ثاني: القديمة بنفس رقمها، والجديدة 4',st==200 and r['seqs']=={'a2':2,'b1':4} and r['head']==4,(st,r))
ok('ما في تكرار بالجدول (4 صفوف)',cnt()==4,cnt())
st,r=call('/log?since=2',tok=tokB,dev='DB'); ok('السحب من رقم 2: بيرجع 3 و4 بالترتيب',st==200 and [x['seq'] for x in r['ops']]==[3,4] and r['head']==4,(st,r))
st,r=call('/log?since=4',tok=tokA,dev='DA'); ok('ما في جديد: فاضي',st==200 and r['ops']==[],(st,r))
st,r=call('/log',{'ops':[{'id':'big','k':'sale','pad':'x'*310000}]},tok=tokA,dev='DA'); ok('عملية ضخمة: بتنرفض (skipped)',st==200 and 'big' in r['skipped'] and cnt()==4,(st,list(r)))
st,_=call('/log?since=0',dev='DX'); ok('بدون تسجيل دخول: ممنوع',st in (401,403),st)
st,r=call('/log',{'ops':[{'id':'z1','k':'sale','ts':9}]},tok=tokA,dev='DZ'); ok('جهاز غير مسجّل بالمحل: ممنوع',st in (401,403),st)
st,r=call('/admin/flags',{'shop':sid,'name':'logmode','v':0},cookie=CK); st2,r2=call('/log?since=0',tok=tokA); ok('إطفاء المفتاح: بيرجع مقفول، والبيانات محفوظة',st2==403 and cnt()==4,(st2,cnt()))
ok('ما انلمس أي شي ثاني: العمليات القديمة (ksr_ops) واللقطة والنسخة نفسها',other()==o0,(o0,other()))
print('PASS' if all(c for _,c,_ in R) else 'FAIL')
