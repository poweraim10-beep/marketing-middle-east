# يدوي (مش بالبوابة): بدو سيرفر محلي (wrangler pages dev --d1 DB=localtest) على المنفذ 8788. مفاتيح المحل طرف لطرف على السيرفر الحقيقي بقاعدة محلية
# اختبار طرف لطرف على السيرفر الحقيقي (محلي، بقاعدة بيانات محلية): تسجيل محلّين، كتابة مفتاح من لوحة المالك، وصول المفتاح لجهازين بنفس المحل، العزل بين المحلات، القيم التالفة
import json,urllib.request,urllib.error,hashlib,sqlite3,glob,sys,time
BASE='http://127.0.0.1:8788/kashirak-api'
DBF=glob.glob(''+__import__('os').environ.get('SRV_STATE','.')+'/v3/d1/miniflare-D1DatabaseObject/*.sqlite')
DBF=[f for f in DBF if 'metadata' not in f][0]
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
def call(path,body=None,tok=None,dev='D1',cookie=None,method=None):
    h={'content-type':'application/json','x-device':dev}
    if tok: h['authorization']='Bearer '+tok
    if cookie: h['cookie']=cookie
    rq=urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers=h,method=method or ('POST' if body is not None else 'GET'))
    try:
        with urllib.request.urlopen(rq,timeout=20) as r: return r.status,json.loads(r.read() or '{}')
    except urllib.error.HTTPError as e:
        try: return e.code,json.loads(e.read() or '{}')
        except: return e.code,{}
# محلّين + جلسة المالك
suf=str(int(time.time()))[-6:]
def reg(phone,dev):
    st,r=call('/register',{'phone':phone,'password':'1234','device':dev,'name':'محل '+phone,'owner':'م'},dev=dev); return r
A=reg('059'+suf+'1','DA'); B=reg('059'+suf+'2','DB')
tokA,tokB=A.get('token'),B.get('token'); shA=(A.get('shop') or {}).get('id'); shB=(B.get('shop') or {}).get('id')
ok('تسجيل محلّين تجريبيين (محلياً)',tokA and tokB and shA and shB,(bool(tokA),bool(tokB),shA,shB))
db=sqlite3.connect(DBF); db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT)"); db.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT, user_id INTEGER, expires_at INTEGER)")
db.execute("INSERT OR REPLACE INTO users (id,email) VALUES (1,'power.ai.m10@gmail.com')")
sess='testsess'+suf; th=hashlib.sha256(sess.encode()).hexdigest(); db.execute("INSERT INTO sessions (token,user_id,expires_at) VALUES (?,?,?)",(th,1,int(time.time())+3600)); db.commit()
CK='mme_s='+sess
db.execute("DELETE FROM ksr_sig WHERE shop='*' AND k='flags'"); db.execute("DELETE FROM ksr_kv WHERE k='flags_log'"); db.commit()
# 1) بدون جلسة المالك: ممنوع
st,r=call('/admin/flags',{'shop':shA,'name':'test_badge','v':1}); ok('بدون جلسة المالك: ما بتنكتب',st in (302,401,403) and not r.get('ok'),st)
# 2) الافتراضي: مطفي (ما في مفاتيح)
st,r=call('/state?have=-1&device=DA',tok=tokA,dev='DA'); ok('الافتراضي: ما في مفاتيح مفعّلة للمحل',st==200 and (r.get('flags') or {})=={},r.get('flags'))
# 3) المالك بيشغّل المفتاح لمحل A بس
st,r=call('/admin/flags',{'shop':shA,'name':'test_badge','v':1},cookie=CK); ok('المالك: شغّل المفتاح لمحل A',st==200 and r.get('ok'),(st,r))
fa=call('/state?have=-1&device=DA',tok=tokA,dev='DA')[1].get('flags'); fb=call('/state?have=-1&device=DB',tok=tokB,dev='DB')[1].get('flags')
ok('محل A شاف المفتاح شغّال، ومحل B ما شاف',fa=={'test_badge':1} and fb=={},(fa,fb))
# 4) جهاز تاني بنفس محل A بيشوف نفس القيمة
st,r=call('/login',{'phone':'059'+suf+'1','password':'1234','device':'DA2'},dev='DA2'); tokA2=r.get('token')
fa2=call('/state?have=-1&device=DA2',tok=tokA2,dev='DA2')[1].get('flags') if tokA2 else None
ok('جهاز ثاني بنفس المحل: بيشوف نفس المفتاح',fa2=={'test_badge':1},(fa2,bool(tokA2)))
# 5) إعداد المحل بيغلب العام
call('/admin/flags',{'shop':'*','name':'test_badge','v':1},cookie=CK); fb=call('/state?have=-1&device=DB',tok=tokB,dev='DB')[1].get('flags')
ok('المفتاح العام شغّال: محل B بياخده',fb=={'test_badge':1},fb)
call('/admin/flags',{'shop':shA,'name':'test_badge','v':0},cookie=CK); fa=call('/state?have=-1&device=DA',tok=tokA,dev='DA')[1].get('flags')
ok('إعداد المحل (مطفي) بيغلب العام (شغّال)',fa=={'test_badge':0},fa)
# 6) ورا العام + إرجاع
call('/admin/flags',{'shop':shA,'name':'test_badge','v':None},cookie=CK); fa=call('/state?have=-1&device=DA',tok=tokA,dev='DA')[1].get('flags')
ok('«ورا العام»: محل A رجع ياخد العام',fa=={'test_badge':1},fa)
call('/admin/flags',{'shop':'*','name':'test_badge','v':0},cookie=CK); fa=call('/state?have=-1&device=DA',tok=tokA,dev='DA')[1].get('flags')
ok('طفّي العام (مفتاح الطوارئ): الكل رجع مطفي',fa=={'test_badge':0},fa)
# 7) حماية: اسم غير معروف، قيمة غلط، محل غير موجود
st,r=call('/admin/flags',{'shop':shA,'name':'drop_everything','v':1},cookie=CK); ok('اسم مفتاح غير معروف: مرفوض',st==400,(st,r))
st,r=call('/admin/flags',{'shop':shA,'name':'test_badge','v':'yes'},cookie=CK); ok('قيمة غلط: مرفوضة',st==400,(st,r))
st,r=call('/admin/flags',{'shop':'nope','name':'test_badge','v':1},cookie=CK); ok('محل غير موجود: مرفوض',st==400,(st,r))
# 8) قيمة تالفة بالقاعدة: بتتجاهل وما بتكسر المزامنة
db.execute("UPDATE ksr_sig SET v='{{not json' WHERE shop=? AND k='flags'",(shA,)); db.execute("INSERT OR REPLACE INTO ksr_sig (shop,k,v,t) VALUES (?, 'flags', '{\"test_badge\":\"on\",\"hack\":1}', 1)",(shB,)); db.commit()
sa=call('/state?have=-1&device=DA',tok=tokA,dev='DA'); sb=call('/state?have=-1&device=DB',tok=tokB,dev='DB')
ok('قيمة تالفة/اسم غريب بالقاعدة: بتتجاهل والمزامنة بتكمل',sa[0]==200 and sb[0]==200 and 'hack' not in (sb[1].get('flags') or {}) and (sb[1].get('flags') or {}).get('test_badge') in (0,None),(sa[1].get('flags'),sb[1].get('flags')))
# 9) السجل
st,r=call('/admin/flags?shop='+shA,cookie=CK); ok('قراءة المالك للمفاتيح: القائمة المسموحة موجودة',st==200 and 'test_badge' in r.get('reg',{}),r)
lg=db.execute("SELECT v FROM ksr_kv WHERE k='flags_log'").fetchone(); L=json.loads(lg[0]) if lg else []
ok('كل تغيير انسجّل (مين/شو/إمتى)',len(L)>=5 and all({'t','by','shop','name','to'}<=set(x) for x in L),len(L))
# 10) تنظيف: نشيل المحلّين التجريبيين والجلسة من القاعدة المحلية
for t in ('ksr_sig','ksr_dev'):
    try: db.execute(f"DELETE FROM {t} WHERE shop IN (?,?)",(shA,shB))
    except Exception as e: pass
db.execute("DELETE FROM ksr_sig WHERE shop='*' AND k='flags'"); db.execute("DELETE FROM ksr_kv WHERE k='flags_log'"); db.execute("DELETE FROM ksr_shops WHERE id IN (?,?)",(shA,shB)); db.execute("DELETE FROM sessions WHERE token=?",(th,)); db.commit()
print('PASS' if all(c for _,c,_ in R) else 'FAIL')
