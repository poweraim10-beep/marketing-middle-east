# يدوي (مش بالبوابة): سيرفر محلي على 8788. سجل الطلبات المرفوضة: جهاز غير مسجّل بيحاول يبعت عمليات => 403 وسطر بالسجل (عدّاد)، والعمليات الضخمة بتتسجّل، ولوحة الإدارة بتقرأها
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
suf=str(int(time.time()))[-6:]
st,r=call('/register',{'phone':'059'+suf+'5','password':'1234','device':'DA','name':'محل','owner':'م'}); tok=r.get('token'); sid=(r.get('shop') or {}).get('id'); ok('تسجيل محل تجريبي',tok and sid)
db=sqlite3.connect(DBF); db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT)"); db.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT, user_id INTEGER, expires_at INTEGER)"); db.execute("INSERT OR REPLACE INTO users (id,email) VALUES (1,'power.ai.m10@gmail.com')")
sess='trej'+suf; db.execute("INSERT INTO sessions (token,user_id,expires_at) VALUES (?,?,?)",(hashlib.sha256(sess.encode()).hexdigest(),1,int(time.time())+3600)); db.commit(); CK='mme_s='+sess
st,r=call('/ops',{'ops':[{'id':'a','k':'sale','ts':1}]},tok=tok,dev='DX'); ok('جهاز غير مسجّل: مرفوض 403',st==403 and r.get('code')=='not_seller',(st,r.get('code')))
st,r=call('/ops',{'ops':[{'id':'b','k':'sale','ts':2}]},tok=tok,dev='DX')
rows=db.execute("SELECT dev,why,n FROM ksr_rej WHERE shop=?",(sid,)).fetchall(); ok('بالسجل سطر وحيد لهالجهاز والسبب، وعدّاده 2 (مش سطر لكل طلب)',rows==[('DX','ops_not_seller',2)],rows)
st,r=call('/ops',{'ops':[{'id':'big','k':'sale','pad':'x'*1600000}]},tok=tok,dev='DA'); rows=dict(((x[0],x[1]),x[2]) for x in db.execute("SELECT dev,why,n FROM ksr_rej WHERE shop=?",(sid,)).fetchall())
ok('عملية ضخمة من جهاز مسجّل: بتنتخطى وبتنسجّل «ops_skipped»',st==200 and 'big' in r.get('skipped',[]) and rows.get(('DA','ops_skipped'))==1,(st,rows))
st,r=call('/ops',{'ops':[{'id':'ok1','k':'sale','ts':3}]},tok=tok,dev='DA'); ok('جهاز مسجّل وعملية عادية: بتنقبل وما بتنزاد أسطر',st==200 and db.execute("SELECT COUNT(*) FROM ksr_rej WHERE shop=?",(sid,)).fetchone()[0]==2,(st,))
st,r=call('/admin/rejects?shop='+sid); ok('بدون جلسة المالك: ممنوع',st in (302,401,403),st)
st,r=call('/admin/rejects?shop='+sid,cookie=CK); ok('لوحة الإدارة بتقرأ السجل (قراءة فقط، بدون بيانات المحل)',st==200 and len(r['rows'])==2 and set(r['rows'][0])=={'shop','dev','why','n','first','last'},(st,r))
print('PASS' if all(c for _,c,_ in R) else 'FAIL')
