# قسم الطابعات: اختيار نوع الطابعة (عادية، بلوتوث حرارية، زيبرا)، ربطها، اختبارها، وزر «طباعة» بالفاتورة بيطبع بالمختارة. وزر النسخة الاحتياطية بالمزيد قبل تسجيل الخروج.
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
MOCK="""()=>{ window.__w=[]; const ch={properties:{writeWithoutResponse:true,write:true},writeValueWithoutResponse:async(b)=>{ window.__w.push(Array.from(b)) },writeValue:async(b)=>{ window.__w.push(Array.from(b)) }};
  Object.defineProperty(navigator,'bluetooth',{configurable:true,value:{requestDevice:async(o)=>{ window.__req=o; const svc={uuid:'0000ffe0-0000-1000-8000-00805f9b34fb',getCharacteristics:async()=>{ ch.service=svc; return [ch] }}; const dev={name:'Zebra-ZQ320',gatt:{connected:true,connect:async()=>({getPrimaryService:async()=>{throw new Error('no')},getPrimaryServices:async()=>[svc]})}}; svc.device=dev; return dev }}}); BT.ch=null }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; localStorage.removeItem('ksr-prn'); window.__t=[]; const _t=toast; toast=function(x){ window.__t.push(String(x)); return _t.apply(this,arguments) } }")
    # المزيد: صف الطابعات + زر النسخة قبل تسجيل الخروج
    pg.evaluate("()=>{ CL={token:'t',main:devInfo().id,ver:5}; tab='more'; sub='menu'; render() }"); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>{ const q=s=>document.querySelector(s); const bk=q('[data-act=bkFile]'), lo=q('[data-act=logoutAsk]'); return {prn:!!q('[data-act=sub][data-s=prn]'),bk:!!bk,logout:!!lo,order:bk&&lo?!!(bk.compareDocumentPosition(lo)&Node.DOCUMENT_POSITION_FOLLOWING):null,txt:bk?bk.innerText:''} }")
    ok('المزيد: صف «الطابعات» موجود',r['prn'],r)
    pg.evaluate("()=>{ S.lastBackup=0 }")
    ok('المزيد: زر «تنزيل نسخة احتياطية» موجود قبل تسجيل الخروج',r['bk'] and r['logout'] and r['order'] is True,r)
    # الشاشة
    pg.evaluate("()=>{ sub='prn'; render() }"); pg.wait_for_timeout(200)
    t=pg.evaluate("()=>document.querySelector('#view').innerText")
    ok('شاشة الطابعات: الخيارات التلاتة (عادية، بلوتوث حرارية، زيبرا)',all(x in t for x in ['طابعة عادية','طابعة بلوتوث حرارية','طابعة زيبرا بلوتوث']),t[:60])
    ok('الافتراضي: طابعة عادية، وما في قسم ربط',pg.evaluate("()=>prnKind()")=='sys' and 'ربط الطابعة' not in t)
    pg.evaluate("()=>A.prnSet({v:'zbr'})"); pg.wait_for_timeout(200); t=pg.evaluate("()=>document.querySelector('#view').innerText")
    ok('اختيار زيبرا: انحفظ على الجهاز، وظهر قسم الربط وأدوات زيبرا (ضبط + تشخيص)',pg.evaluate("()=>localStorage.getItem('ksr-prn')")=='zbr' and 'ربط الطابعة' in t and 'تشخيص زيبرا' in t and 'ضبط لغة الطابعة' in t,t[-120:])
    # ربط واختبار (بلوتوث وهمي)
    pg.evaluate(MOCK); pg.evaluate("()=>A.prnPair()"); pg.wait_for_timeout(800); t=pg.evaluate("()=>document.querySelector('#view').innerText")
    ok('ربط الطابعة: بيبيّن اسمها وحالة «متصلة»',('Zebra-ZQ320' in t) and ('متصلة' in t),t[:0] or 'متصلة' in t)
    pg.evaluate("()=>{ window.__w=[] }"); pg.evaluate("()=>A.prnTest()"); pg.wait_for_timeout(1500); w=bytes(sum(pg.evaluate("()=>window.__w"),[]))
    ok('اختبار زيبرا: بيبعت ZPL كامل (^XA ... ^XZ)',w.startswith(b'^XA') and w.rstrip().endswith(b'^XZ') and b'^PW576' in w,w[:20])
    pg.evaluate("()=>A.prnSet({v:'esc'})"); pg.evaluate("()=>{ window.__w=[] }"); pg.evaluate("()=>A.prnTest()"); pg.wait_for_timeout(1500); w=bytes(sum(pg.evaluate("()=>window.__w"),[]))
    ok('اختبار البلوتوث الحراري: بيبعت ESC/POS (ESC @ ... GS v 0)',w[:2]==bytes([0x1b,0x40]) and b'^XA' not in w[:20],w[:8])
    # زر «طباعة» بالفاتورة حسب الطابعة المختارة
    sid=pg.evaluate("()=>{ const it=S.items[0]; opSale({id:'PR1',k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',1)],disc:0,fee:0,total:it.price,cost:it.cost,pays:{cash:it.price,app:0,debt:0}}); return S.sales[S.sales.length-1].id }")
    pg.evaluate("()=>{ window.__called=[]; const a=A.btPrint, z=A.btPrintZ, o=A.prOpen; A.btPrint=function(d){ window.__called.push('esc') }; A.btPrintZ=function(d){ window.__called.push('zbr') }; A.prOpen=function(d){ window.__called.push('sys') } }")
    res=[]
    for k in ('esc','zbr','sys'):
        pg.evaluate("([k])=>{ localStorage.setItem('ksr-prn',k) }",[k]); pg.evaluate("(id)=>{ window.__called=[]; A.printSale({id}) }",sid); res.append(pg.evaluate("()=>window.__called")[0])
    ok('زر «طباعة» بالفاتورة: بيطبع بالطابعة المختارة (بلوتوث حراري / زيبرا / عادية)',res==['esc','zbr','sys'],res)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
