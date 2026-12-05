# الطابعة بتنحفظ: أول مرة بتختارها، وبعدها بتتصل لحالها بدون قائمة اختيار (لو المتصفح بيدعم getDevices)، وبنقدر ننساها
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
MOCK="""(withGet)=>{ window.__w=[]; window.__pick=0; window.__conn=0; const ch={properties:{writeWithoutResponse:true,write:true},writeValueWithoutResponse:async(b)=>{ window.__w.push(b.length) },writeValue:async(b)=>{ window.__w.push(b.length) }};
  const svc={uuid:'38eb4a80-c570-11e3-9507-0002a5d5c51b',getCharacteristic:async(u)=>{ ch.service=svc; return ch },getCharacteristics:async()=>{ ch.service=svc; return [ch] }};
  const mkDev=()=>{ const d={id:'PRN-1',name:'ZQ320-test'}; d.gatt={connected:false,connect:async()=>{ window.__conn++; d.gatt.connected=true; return {getPrimaryService:async()=>svc,getPrimaryServices:async()=>[svc]} }}; svc.device=d; return d };
  const dev=mkDev(); window.__dev=dev; ch.service=svc;
  const nav={requestDevice:async()=>{ window.__pick++; return dev }}; if(withGet) nav.getDevices=async()=>[dev];
  Object.defineProperty(navigator,'bluetooth',{configurable:true,value:nav}); BT.ch=null }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; localStorage.removeItem('ksr-prn-dev') }")
    pg.evaluate(MOCK,True)
    pg.evaluate("()=>btSend(new Uint8Array([1,2,3]))"); pg.wait_for_timeout(200)
    ok('أول مرة: طلع اختيار الطابعة مرة وحدة',pg.evaluate("()=>window.__pick")==1)
    ok('انحفظت الطابعة (الرقم والاسم)',pg.evaluate("()=>JSON.parse(localStorage.getItem('ksr-prn-dev')||'null')")=={'id':'PRN-1','name':'ZQ320-test'})
    # قطع الاتصال (إغلاق الطابعة/أو خروج من المدى) وطباعة تانية
    pg.evaluate("()=>{ window.__dev.gatt.connected=false; BT.ch=null; window.__pick=0 }")
    pg.evaluate("()=>btSend(new Uint8Array([1,2,3,4]))"); pg.wait_for_timeout(200)
    ok('بعد قطع الاتصال: اتصلت لحالها بدون قائمة اختيار',pg.evaluate("()=>window.__pick")==0 and pg.evaluate("()=>window.__conn")>=2,(pg.evaluate("()=>window.__pick"),pg.evaluate("()=>window.__conn")))
    ok('والبيانات انبعتت',pg.evaluate("()=>window.__w.length")>=2)
    # شاشة الطابعات
    pg.evaluate("()=>{ localStorage.setItem('ksr-prn','zbr'); tab='more'; sub='prn'; render() }"); pg.wait_for_timeout(150)
    t=pg.evaluate("()=>document.querySelector('#view').innerText"); ok('الشاشة بتعرض الطابعة المحفوظة وبتقول بتتصل لحالها','ZQ320-test' in t and 'بتتصل لحالها' in t)
    pg.evaluate("()=>A.prnForget()"); pg.wait_for_timeout(100)
    ok('نسيان الطابعة بيمسح المحفوظ',pg.evaluate("()=>localStorage.getItem('ksr-prn-dev')")is None)
    # متصفح بدون getDevices: بيرجع للقائمة
    pg.evaluate(MOCK,False); pg.evaluate("()=>btSend(new Uint8Array([1]))"); pg.wait_for_timeout(150); pg.evaluate("()=>{ window.__dev.gatt.connected=false; BT.ch=null; window.__pick=0 }")
    pg.evaluate("()=>btSend(new Uint8Array([2]))"); pg.wait_for_timeout(150)
    ok('متصفح بدون الميزة: بيطلع الاختيار (ما بينكسر)',pg.evaluate("()=>window.__pick")==1)
    # بدون إنترنت: الطباعة بالبلوتوث محلية، لازم تشتغل لما النت يكون مقطوع
    pg.evaluate(MOCK,True); pg.evaluate("()=>{ localStorage.setItem('ksr-prn','zbr') }")
    pg.context.set_offline(True); pg.wait_for_timeout(200)
    ok('الجهاز فعلاً بدون إنترنت',pg.evaluate("()=>navigator.onLine")==False)
    pg.evaluate("()=>{ window.__w=[]; window.__toast=[]; const _t=toast; toast=function(x){ window.__toast.push(String(x)); return _t.apply(this,arguments) } }")
    pg.evaluate("()=>{ A.prnTest() }"); pg.wait_for_timeout(2500)
    ok('ورقة الاختبار بتنطبع بدون إنترنت (بيانات انبعتت للطابعة)',pg.evaluate("()=>window.__w.length")>0,pg.evaluate("()=>window.__toast"))
    sid=pg.evaluate("()=>{ const it=S.items[0]; opSale({id:'OFF1',k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',1)],disc:0,fee:0,total:it.price,cost:it.cost,pays:{cash:it.price,app:0,debt:0},dName:''}); return S.sales[S.sales.length-1].id }")
    pg.evaluate("()=>{ window.__w=[] }"); pg.evaluate("(id)=>A.btPrintZ({id})",sid); pg.wait_for_timeout(3000)
    ok('إيصال فاتورة بزيبرا بدون إنترنت: انبعت للطابعة',pg.evaluate("()=>window.__w.length")>0,pg.evaluate("()=>window.__toast"))
    pg.context.set_offline(False)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
