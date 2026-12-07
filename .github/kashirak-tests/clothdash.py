# واجهة الملابس الخاصة: لوحة وصفحة موديلات (مش السوبر ماركت)، بحث وأقسام، تجهيز ناقص، الأكثر مبيعاً، وقائمة المزيد بدون أشياء ما إلها علاقة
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
DATA="""()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.cloth=true; sessionStorage.setItem('ksr-m','1'); S.items=[]; S.sales=[];
 const mk=(model,code,cat,sz,co,qty,price)=>S.items.push({id:S.nextId++,name:`${model} - ${sz} - ${co}`,barcode:'2'+String(S.nextId).padStart(12,'0'),cost:20,price,qty,wqty:0,min:1,cartonSize:0,cartonPrice:0,exp:'',byWeight:false,priceW:0,promoBuy:0,promoGet:0,unitName:'',packs:[],img:'',noCost:0,model,msize:sz,mcolor:co,mcode:code,mcat:cat});
 ['S','M','L'].forEach(z=>['أسود','أزرق'].forEach(c=>mk('قميص كلاسيك','101','رجالي',z,c,z==='M'&&c==='أسود'?0:5,60)));
 ['36','38','40'].forEach(z=>mk('حذاء رياضي','202','أحذية',z,'أبيض',z==='38'?0:3,150)); ['M','L'].forEach(z=>mk('فستان صيفي','303','نسائي',z,'وردي',4,90));
 const it=S.items[0]; opSale({id:'CS1',k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',2)],disc:0,fee:0,total:it.price*2,cost:it.cost*2,pays:{cash:it.price*2,app:0,debt:0}}); tab='home'; sub=''; CLQ=''; CLCAT='all'; CLALL=false; save(); render() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(DATA); pg.wait_for_timeout(300)
    t=pg.evaluate("()=>document.querySelector('#view').innerText")
    ok('الرئيسية: لوحة الملابس (مش السوبر ماركت): مبيعات اليوم، قطع، موديلات، بدها تجهيز، الأكثر مبيعاً',all(x in t for x in ['مبيعات اليوم','قطع انباعت','موديل جديد','بدها تجهيز','الأكثر مبيعاً','قميص كلاسيك']) and 'الأصناف' not in t.split('السجلات المهمة')[0],t[:160].replace('\n',' '))
    ok('المحل الفاضي بدون ديون السوبر ماركت والموردين بالرئيسية',('ديون على الزبائن' not in t) and ('طلبية للمورد' not in t))
    ok('«بدها تجهيز» بتذكر الأحجام الخالصة (قميص M أسود، حذاء 38)',('M أسود' in t) and ('38' in t),'')
    pg.fill('#clQ','حذاء'); pg.wait_for_timeout(200); ok('بحث على الرئيسية: بيلاقي الموديل بمقاساته',pg.evaluate("()=>document.querySelector('#view').innerText.includes('36:3')"))
    pg.evaluate("()=>{ CLQ=''; tab='items'; render() }"); pg.wait_for_timeout(200); t=pg.evaluate("()=>document.querySelector('#view').innerText")
    ok('تبويب الموديلات: صفحة موديلات (مش جدول الأصناف) فيها الأقسام',all(x in t for x in ['الموديلات','رجالي','أحذية','نسائي']) and 'استيراد Excel' not in t)
    pg.evaluate("()=>{ A.clCat({c:'أحذية'}) }"); ok('فلتر قسم «أحذية»: موديل واحد',pg.evaluate("()=>document.querySelectorAll('#view .list .li').length")==1)
    pg.evaluate("()=>{ A.clAll() }"); t=pg.evaluate("()=>document.querySelector('#view').innerText"); ok('«كل القطع والاستيراد»: جدول الأصناف الكامل + زر رجوع',('استيراد' in t) and pg.evaluate("()=>!!document.querySelector('[data-act=clBack]')"))
    pg.evaluate("()=>{ A.clBack() }"); ok('رجوع للموديلات',pg.evaluate("()=>document.querySelector('#view').innerText.includes('رجالي')"))
    pg.evaluate("()=>{ A.clothNew(); CLM.name='جاكيت'; CLM.price='200'; CLM.cost='100'; A.clothCatSet({c:'رجالي'}) }"); ok('موديل جديد: اختيار القسم بيتحفظ',pg.evaluate("()=>CLM.cat")=='رجالي')
    pg.evaluate("()=>{ closeSheet(); tab='more'; sub='menu'; render() }"); t=pg.evaluate("()=>document.querySelector('#view').innerText")
    ok('«المزيد»: بدون تأجير الفساتين ومجال العمل، ومعه الصندوق والتقارير والملصقات',all(x not in t for x in ['تأجير فساتين أو بدل','مجال العمل']) and all(x in t for x in ['الصندوق','التقارير','ملصقات الباركود']))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
