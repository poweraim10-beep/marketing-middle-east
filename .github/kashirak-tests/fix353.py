# دفعة تحسينات الكشف الشامل: بحث الغاز بالجاهزة، عنوان الصندوق والتقرير، تغيير العداد، الأرقام العربية، التحقق من أرقام الجوال، رصيد دائن، 3 منازل، وقائمة المزيد
from playwright.sync_api import sync_playwright
import http.server, functools, os, threading
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
try:
    SRV=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)); threading.Thread(target=SRV.serve_forever,daemon=True).start()
except OSError: pass
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
BASE="""()=>{ sessionStorage.setItem('ksr-m','1'); closeSheet(); LICREADY=false; S.mode='owner'; S.pw={on:0}; S.gas={on:0}; S.rest={on:0}; S.pwSubs=[]; S.gasLists=[]; S.alerts=[]; S.held=[]; DOSIG={}; window.__u=[]; window.open=u=>{ window.__u.push(u) };
 window.o=(t,x)=>{ const op=Object.assign({t,k:'rec',id:'o'+Math.random(),ts:Date.now(),who:'x'},x); applyOp(op); return op }; tab='home'; sub=''; save() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(BASE)
    # ===== غاز: بحث جاهزة + صفحات =====
    pg.evaluate("()=>{ S.gas={on:1,name:'غ',grace:3}; o('gslist',{list:{uid:'L',name:'ك'}}); o('gsadd',{lu:'L',people:Array.from({length:400},(_,i)=>({puid:'p'+i,name:'شخص '+i+(i===123?' الفريد':''),phone:'059'+(2000000+i),idNo:String(500000000+i),size:12}))}); for(let i=0;i<400;i++) o('gsrecv',{lu:'L',pu:'p'+i,price:35,paid:35,m:'cash'}); o('gsfill',{lu:'L',pus:Array.from({length:400},(_,i)=>'p'+i),grace:3}); GSV='ready'; GSRQ=''; GSMAX=300; tab='home'; render() }")
    r=pg.evaluate("()=>({rows:document.querySelectorAll('#view .list .li').length,search:!!document.querySelector('#gsRq'),more:!!document.querySelector('[data-act=gsMore]')})"); ok('جاهزة للتسليم: فيها بحث وعرض 300 مع «عرض المزيد»',r['search'] and r['rows']==300 and r['more'],r)
    pg.fill('#gsRq','الفريد'); pg.wait_for_timeout(200); ok('بحث بالاسم: بيوصل للشخص مباشرة',pg.evaluate("()=>document.querySelectorAll('#view .list .li').length")==1)
    pg.fill('#gsRq','٠٥٩٢٠٠٠٠٥٠'); pg.wait_for_timeout(200); ok('بحث برقم الجوال بأرقام عربية',pg.evaluate("()=>document.querySelectorAll('#view .list .li').length")>=1)
    pg.evaluate("()=>{ GSRQ=''; A.gsMore(); }"); ok('عرض المزيد: بيزيد الأسطر',pg.evaluate("()=>document.querySelectorAll('#view .list .li').length")==400)
    # ===== الصندوق والتقرير =====
    pg.evaluate("()=>{ tab='more'; sub='cash'; render() }"); t=pg.evaluate("()=>document.querySelector('#view').innerText"); ok('الصندوق بالغاز: «تحصيل موزع الغاز» مش «تأجير الفساتين»',('تحصيل موزع الغاز' in t) and ('تأجير الفساتين' not in t))
    pg.evaluate("()=>{ tab='more'; sub='rep'; render() }"); t=pg.evaluate("()=>document.querySelector('#view').innerText"); ok('التقرير: سطر «دخل موزع الغاز» ظاهر',('دخل موزع الغاز' in t))
    pg.evaluate(BASE); pg.evaluate("()=>{ S.pw={on:1,name:'م',rate:4}; o('pwsub',{sub:{uid:'A',name:'علي',startRead:0}}); o('pwread',{uid:'A',cur:10,rate:4}); o('pwpay',{uid:'A',amt:40,m:'cash'}); tab='more'; sub='cash'; render() }")
    t=pg.evaluate("()=>document.querySelector('#view').innerText"); ok('الصندوق بالمولد: «تحصيل المولد»',('تحصيل المولد' in t) and ('تأجير الفساتين' not in t))
    pg.evaluate("()=>{ tab='more'; sub='rep'; render() }"); t=pg.evaluate("()=>document.querySelector('#view').innerText"); ok('التقرير: سطر «دخل المولد»',('دخل المولد' in t))
    # ===== قائمة المزيد =====
    pg.evaluate("()=>{ tab='more'; sub='menu'; render() }"); t=pg.evaluate("()=>document.querySelector('#view').innerText")
    ok('«المزيد» بالمولد: بدون المشتريات والملصقات وتأجير الفساتين، ومعه الصندوق والتقارير والمصروفات',all(x not in t for x in ['ملصقات الباركود','تأجير فساتين أو بدل','المشتريات','الموردين']) and all(x in t for x in ['الصندوق','التقارير','المصروفات']))
    pg.evaluate("()=>{ S.pw={on:0}; S.rest={on:1,tables:6}; tab='more'; sub='menu'; render() }"); t=pg.evaluate("()=>document.querySelector('#view').innerText")
    ok('«المزيد» بالمطعم: بيضل فيه المشتريات والموردين، وبدون تأجير الفساتين والملصقات',('المشتريات' in t) and ('تأجير فساتين أو بدل' not in t) and ('ملصقات الباركود' not in t))
    # ===== المولد: تغيير العداد =====
    pg.evaluate(BASE); pg.evaluate("()=>{ S.pw={on:1,name:'م',rate:4,lateDays:3,dueDays:2}; o('pwsub',{sub:{uid:'A',name:'علي',startRead:0}}); o('pwread',{uid:'A',cur:100,rate:4}); tab='home'; PWV='home'; render() }")
    pg.evaluate("()=>{ A.pwMeterNew({u:'A'}); $('#pwMO').value='120'; $('#pwMS').value='5'; A.pwMeterGo() }"); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>{ const s=S.pwSubs[0]; return {n:s.rd.length,last:pwLastRead(s),bal:pwBal(s),reset:!!s.rd[s.rd.length-1].reset,amts:s.rd.map(x=>x.amt)} }"); ok('تغيير العداد: فاتورة للقديم (20×4=80) وبداية جديدة 5',r['n']==3 and r['last']==5 and r['bal']==480 and r['reset'] and r['amts']==[400,80,0],r)
    pg.evaluate("()=>{ o('pwread',{uid:'A',cur:15,rate:4}) }"); r=pg.evaluate("()=>{ const s=S.pwSubs[0], l=s.rd[s.rd.length-1]; return {use:l.use,amt:l.amt,prev:l.prev,findings:dataCheck().length} }"); ok('القراءة بعده: 15−5=10 × 4 = 40، وفحص البيانات ما بيعتبرها خطأ',r['use']==10 and r['amt']==40 and r['prev']==5 and r['findings']==0,r)
    ok('قراءة أقل من بداية العداد الجديد: بتنرفض بتنبيه',pg.evaluate("()=>{ const n=S.alerts.length; o('pwread',{uid:'A',cur:3,rate:4}); return S.alerts.length>n }"))
    ok('قراءة تغيير العداد: مش قابلة للتعديل',pg.evaluate("()=>{ o('pwundo',{uid:'A',rid:S.pwSubs[0].rd[S.pwSubs[0].rd.length-1].rid}); const rs=S.pwSubs[0].rd.find(x=>x.reset); const n=S.alerts.length; o('pwreadedit',{uid:'A',rid:rs.rid,cur:9}); return S.pwSubs[0].rd.find(x=>x.reset).cur===5&&S.alerts.length>n }"))
    r=pg.evaluate("""async()=>{ CL=Object.assign(CL||{},{token:'t',main:devInfo().id,ver:9}); const base=JSON.stringify(S); await idb('readwrite',st=>st.put(JSON.stringify({txt:base,ver:9}),SBK));
      o('pwmeter',{uid:'A',start:50}); o('pwread',{uid:'A',cur:60,rate:4}); const want=JSON.stringify(S.pwSubs[0].rd.map(x=>[x.prev,x.cur,x.amt,!!x.reset])); const rec=await recoverOps(); const keep=S; S=norm(JSON.parse(base)); rec.ops.filter(x=>/^pw/.test(x.t)).sort((a,b)=>a.ts-b.ts).forEach(x=>applyOp(JSON.parse(JSON.stringify(x)))); const got=JSON.stringify(S.pwSubs[0].rd.map(x=>[x.prev,x.cur,x.amt,!!x.reset])); S=keep; return got===want }""")
    ok('استرجاع العمليات: تغيير العداد بيرجع صح',r is True)
    # ===== أرقام عربية وجوالات =====
    pg.evaluate(BASE); pg.evaluate("()=>{ S.pw={on:1,name:'م',rate:4,lateDays:3,dueDays:2}; A.pwSubForm({}); $('#pwSN').value='خالد'; $('#pwSP').value='٠٥٩٩١٢٣٤٥٦'; $('#pwSI').value='٤٠١٢٣٤٥٦٧'; $('#pwSR').value='١٠٠٫٥'; $('#pwSRt').value='0.5'; A.pwSubGo() }"); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>{ const s=S.pwSubs[0]; return [s.phone,s.idNo,s.startRead] }"); ok('أرقام عربية بالاستمارة: بتنحفظ لاتينية (جوال، هوية، قراءة 100.5)',r==['0599123456','401234567',100.5],r)
    r=pg.evaluate("()=>[waNum('٠٥٩٩١٢٣٤٥٦'),waNum('599123456'),pf('٠٫٥'),waNum('0569123456')]"); ok('واتساب: ٠٥٩… و599… بينفتحوا على 970، والرقم 056 كمان',r==['970599123456','970599123456',0.5,'970569123456'],r)
    r=pg.evaluate("()=>{ window.__u=[]; pwOpen('wa','022345678','x'); const a=window.__u.length; const al=document.querySelector('#toast').className; pwOpen('wa','0599123456','x'); return [a,window.__u.length,al] }"); ok('رقم خط أرضي: ما بيفتح واتساب بتنبيه أحمر، والجوال العادي بيفتح',r[0]==0 and r[1]==1 and 'err' in r[2],r)
    # ===== رسالة برصيد دائن + 3 منازل =====
    r=pg.evaluate("()=>{ const s=S.pwSubs[0]; o('pwread',{uid:'A',cur:0,rate:4}); const x=pwBillMsg(s,{prev:0,cur:5,use:5,amt:20,bal0:-20,total:0}); return x }")
    ok('رسالة الفاتورة برصيد دائن: «لصالحك» بدل علامة سالب',('لصالحك' in r) and ('-20' not in r),r)
    r=pg.evaluate("()=>{ o('pwsub',{sub:{uid:'Z',name:'زيد',startRead:100}}); o('pwread',{uid:'Z',cur:122.555,rate:4}); const s=S.pwSubs.find(x=>x.uid==='Z'); return [s.rd[0].cur,s.rd[0].use,s.rd[0].amt,pwN2(s.rd[0].cur)] }"); ok('قراءة بـ3 منازل: بتنحفظ 122.555 (مش 122.56)، والفاتورة 22.555×4 = 90.22',r[0]==122.555 and r[1]==22.555 and r[2]==90.22 and r[3]=='122.555',r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
