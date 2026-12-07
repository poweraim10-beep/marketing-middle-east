# محل جوالات: إضافة جهاز بالمواصفات وIMEI، منع IMEI المكرر، بيع بدفعات وكفالة، ربح، إلغاء دفعة وإرجاع وحذف آمن، فحص بيانات، وجهاز تابع
from playwright.sync_api import sync_playwright
import http.server, functools, os, threading
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
try:
    threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)).serve_forever,daemon=True).start()
except OSError: pass
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP="""(m)=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.phShop={on:1,name:'جوالات النور',warranty:30}; S.phones=[]; S.alerts=[]; S.trash=[]; DOSIG={}; window.__u=[]; window.open=u=>{ window.__u.push(u) };
  CL={token:'t',main:m==='main'?devInfo().id:'OTHER',multi:true,sellers:m==='main'?[]:[devInfo().id],ver:5,acct:1,phone:'0599',owner:'م'}; BASE=JSON.stringify(S); OPQ=[]; SRVOPS=[];
  api=async(u,o)=>{ if(u==='/ops') return {ok:true,skipped:[]}; if(u.startsWith('/state')) return {data:await gz(BASE),shop:{version:6,updated:Date.now(),main:devInfo().id}}; return {ok:true} };
  window.o=(t,x)=>{ const op=Object.assign({t,k:'rec',id:'o'+Math.random(),ts:Date.now(),who:'x'},x); applyOp(op); return op }; tab='home'; sub=''; PHV='home'; save(); render() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(m='main'):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,m); pg.wait_for_timeout(200); return pg
    pg=page()
    ok('نوع البرنامج = جوالات، وواجهته: بيع، إضافة جهاز، مخزون',pg.evaluate("()=>progOf()")=='phone' and pg.evaluate("()=>!!document.querySelector('[data-act=phSellPick]')&&!!document.querySelector('[data-act=phForm]')"))
    pg.evaluate("()=>{ A.phForm({}); $('#phB').value='Samsung'; $('#phMo').value='Galaxy A54'; $('#phC').value='أسود'; $('#phG').value='128'; $('#phR').value='8'; $('#phSc').value='6.4'; PHCOND='new'; $('#phI').value='٣٥٢٩٩٩٩٩٩٩٩٩٩٩٩'; $('#phCo').value='900'; $('#phPr').value='1100'; $('#phS').value='مورد الجملة'; A.phFormGo() }"); pg.wait_for_timeout(300)
    d=pg.evaluate("()=>S.phones[0]"); ok('إضافة جهاز بكل مواصفاته (الماركة، الموديل، اللون، 128GB، 8 رام، شاشة، IMEI بأرقام عربية، تكلفة وسعر)',d and d['brand']=='Samsung' and d['storage']==128 and d['ram']==8 and d['imei']=='352999999999999' and d['cost']==900 and d['price']==1100 and d['st']=='stock',d)
    ok('IMEI مكرر: الجهاز الثاني ما بينضاف وبينبّه',pg.evaluate("()=>{ const n=S.alerts.length; o('phadd',{phd:{uid:'X2',model:'ثاني',imei:'352999999999999',cost:1,price:2}}); return S.phones.length===1&&S.alerts.length>n }"))
    ok('IMEI مكرر من الواجهة: توست أحمر وما بينضاف',pg.evaluate("()=>{ A.phForm({}); $('#phMo').value='نسخة'; $('#phI').value='352999999999999'; $('#phPr').value='5'; A.phFormGo(); return S.phones.length===1&&document.querySelector('#toast').className.includes('err') }"))
    pg.evaluate("()=>{ closeSheet(); o('phadd',{phd:{uid:'B',brand:'iPhone',model:'13',color:'أزرق',storage:128,cond:'used',battery:88,imei:'358888888888888',cost:1500,price:1800,src:'زبون',srcId:'400111222',buyPay:'cash'}}) }")
    ok('جهاز مستعمل ببطارية ومصدر وهوية البائع',pg.evaluate("()=>{ const x=S.phones[1]; return x.cond==='used'&&x.battery===88&&x.srcId==='400111222'&&x.buyPay==='cash' }"))
    # بيع بدفعة
    pg.evaluate("()=>{ A.phSellForm({u:S.phones[0].uid}); $('#phSn').value='أحمد'; $('#phSph').value='٠٥٩٩١٢٣٤٥٦'; $('#phSpr').value='1100'; $('#phSpd').value='600'; PHM='cash'; $('#phSw').value='60'; A.phSellGo() }"); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>{ const x=S.phones[0]; return {st:x.st,paid:phPaid(x),due:phDue(x),profit:phProfit(x),w:x.sale.warranty,ph:x.sale.cphone} }"); ok('بيع بـ1100 مدفوع 600: باقي 500 وربح 200 وكفالة 60 يوم والجوال بأرقام لاتينية',r['st']=='sold' and r['paid']==600 and r['due']==500 and r['profit']==200 and r['w']==60 and r['ph']=='0599123456',r)
    ok('بيع جهاز مباع: ما بينطبق وبينبّه',pg.evaluate("()=>{ const n=S.alerts.length; o('phsell',{uid:S.phones[0].uid,price:1000,paid:1000}); return S.phones[0].sale.price===1100&&S.alerts.length>n }"))
    pg.evaluate("()=>{ A.phPayForm({u:S.phones[0].uid}); $('#phPA').value='500'; PHM='app'; A.phPayGo() }"); pg.wait_for_timeout(250)
    ok('دفعة الباقي (تحويل): المتبقي صفر',pg.evaluate("()=>phDue(S.phones[0])")==0)
    ok('دفعة أكبر من المتبقي: بتنرفض',pg.evaluate("()=>{ const n=S.alerts.length; o('phpay',{uid:S.phones[0].uid,amt:50,m:'cash'}); return phPaid(S.phones[0])===1100&&S.alerts.length>n }"))
    ok('الصندوق: كاش 600 مقبوض ناقص 1500 كاش شراء المستعمل = −1800',pg.evaluate("()=>r2(phCash(0)-phBuyCash(0))")==-1800)
    ok('ربح اليوم 200 (للتقارير)',pg.evaluate("()=>phProfitIn(sod())")==200)
    msg=pg.evaluate("()=>phSaleMsg(S.phones[0])"); ok('رسالة البيع: الاسم والجهاز وIMEI والسعر والكفالة',all(x in msg for x in ['أحمد','Galaxy A54','352999999999999','1100.00','60']),msg)
    pg.evaluate("()=>{ A.phMsg({u:S.phones[0].uid,via:'wa'}) }"); ok('واتساب للزبون: رابط 970 صح',pg.evaluate("()=>window.__u[0]&&window.__u[0].includes('wa.me/970599123456')"))
    # إلغاء دفعة وإرجاع
    rid=pg.evaluate("()=>S.phones[0].sale.pays[1].rid")
    r=pg.evaluate("(r)=>{ const x=S.phones[0]; o('phvoid',{uid:x.uid,rid:r}); const a=[phDue(x),x.sale.pays.length,x.sale.pays.filter(e=>e.void).length]; o('phreturn',{uid:x.uid}); return {a,st:x.st} }",rid); ok('إلغاء دفعة: بتضل مشطوبة والمتبقي بيرجع 500. وإرجاع مع وجود دفعات: بينرفض',r['a']==[500,2,1] and r['st']=='sold',r)
    pg.evaluate("()=>{ const x=S.phones[0]; x.sale.pays.forEach(e=>e.void=1) }"); ok('إرجاع بعد إلغاء كل الدفعات: بيرجع للمخزون وبتضل بالسجل',pg.evaluate("()=>{ const x=S.phones[0]; o('phreturn',{uid:x.uid}); return x.st==='stock'&&!x.sale&&x.hist.length===1 }"))
    # حذف
    ok('حذف جهاز مباع: بينرفض. جهاز بالمخزون: للسلة وبينرجّع',pg.evaluate("()=>{ o('phsell',{uid:S.phones[1].uid,price:1900,paid:1900}); o('phdel',{uid:S.phones[1].uid}); const a=S.phones.length; o('phdel',{uid:S.phones[0].uid}); const t=S.trash.find(x=>x.k==='phone'); return a===2&&S.phones.length===1&&t&&trashRestore(t)===''&&S.phones.length===2 }"))
    # فحص بيانات
    pg.evaluate(SETUP,'main'); pg.evaluate("()=>{ o('phadd',{phd:{uid:'A',model:'م1',imei:'111111111111111',cost:100,price:200}}); o('phadd',{phd:{uid:'B',model:'م2',imei:'222222222222222',cost:100,price:200}}) }")
    ok('بيانات سليمة: الفحص ما بيلقى شي',pg.evaluate("()=>dataCheck().length")==0)
    pg.evaluate("()=>{ S.phones[1].imei='111111111111111'; S.phones[0].st='sold' }"); m=pg.evaluate("()=>dataCheck().map(f=>f.msg).join('|')"); ok('IMEI مكرر ومباع بدون سجل بيع: بيلقاهم',('مكرر' in m) and ('مباع بدون سجل' in m),m[:120])
    # أجهزة تابعة + استرجاع
    pg=page('seller'); pg.evaluate("()=>{ A.phForm({}); $('#phMo').value='A54'; $('#phI').value='352111111111111'; $('#phCo').value='500'; $('#phPr').value='700'; PHCOND='new'; A.phFormGo() }"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ A.phSellForm({u:S.phones[0].uid}); $('#phSn').value='سعد'; $('#phSpr').value='700'; A.phSellGo() }"); pg.wait_for_timeout(300)
    ops=pg.evaluate("()=>OPQ.map(o=>[o.k,o.t])"); ok('جهاز تابع: عمليات rec بدون استلام دور',ops==[['rec','phadd'],['rec','phsell']],ops)
    r=pg.evaluate("()=>{ const q=JSON.parse(JSON.stringify(OPQ)); S=norm(JSON.parse(BASE)); S.phShop={on:1}; q.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); q.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); return {n:S.phones.length,st:S.phones[0].st,paid:phPaid(S.phones[0])} }"); ok('تطبيق عمليات التابع على الأساسي مرتين: مرة وحدة',r['n']==1 and r['st']=='sold' and r['paid']==700,r)
    pg=page('main'); r=pg.evaluate("""async()=>{ CL=Object.assign(CL||{},{token:'t',main:devInfo().id,ver:9}); const base=JSON.stringify(S); await idb('readwrite',st=>st.put(JSON.stringify({txt:base,ver:9}),SBK));
      o('phadd',{phd:{uid:'A',brand:'Xiaomi',model:'Note 12',color:'رمادي',storage:128,imei:'111222333444555',cost:300,price:450}}); o('phsell',{uid:'A',price:450,paid:200,m:'cash',cname:'خالد',warranty:30}); o('phpay',{uid:'A',amt:100,m:'app'}); o('phadd',{phd:{uid:'B',model:'قديم',cost:1,price:2}});
      const snap=()=>JSON.stringify(S.phones.map(d=>[d.uid,d.model,d.st,d.price,phPaid(d),phDue(d),d.sale&&d.sale.warranty])); const want=snap(), rec=await recoverOps(); const keep=S; S=norm(JSON.parse(base)); rec.ops.filter(x=>/^ph/.test(x.t)).sort((a,b)=>a.ts-b.ts).forEach(x=>applyOp(JSON.parse(JSON.stringify(x)))); const got=snap(); rec.ops.filter(x=>/^ph/.test(x.t)).sort((a,b)=>a.ts-b.ts).forEach(x=>applyOp(JSON.parse(JSON.stringify(x)))); const twice=snap(); S=keep; return {same:got===want,twice:twice===want} }""")
    ok('استرجاع العمليات: الجوالات ترجع نفسها بالضبط ومرة وحدة',r.get('same') is True and r.get('twice') is True,r)
    # أزرار وتخطيط
    pg=page(); pg.set_viewport_size({'width':360,'height':740}); pg.evaluate("()=>{ o('phadd',{phd:{uid:'A',brand:'Samsung',model:'Galaxy S23 Ultra 5G',color:'أسود فانتوم',storage:512,ram:12,imei:'111222333444555',cost:3000,price:3600}}); PHV='stock'; tab='home'; render() }")
    ok('360px: ما في أزرار بدون دوال ولا تجاوز عرض',pg.evaluate("()=>{ const miss=[...document.querySelectorAll('[data-act]')].filter(e=>typeof A[e.dataset.act]!=='function').length; const W=document.documentElement.clientWidth; const ov=[...document.querySelectorAll('#view *')].filter(e=>e.getBoundingClientRect().right>W+2).length; return miss===0&&ov===0 }"))
    pg.evaluate("()=>{ tab='more'; sub='menu'; render() }"); t=pg.evaluate("()=>document.querySelector('#view').innerText"); ok('«المزيد»: بدون تأجير الفساتين ومجال العمل',all(x not in t for x in ['تأجير فساتين أو بدل','مجال العمل']))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
