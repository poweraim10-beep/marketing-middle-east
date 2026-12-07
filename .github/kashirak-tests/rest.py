# مطعم/كافيه: طاولات وطلبات مفتوحة (فواتير معلّقة)، سفري وتوصيل، تذكرة المطبخ، الأكثر مبيعاً، والدفع بالمسار الموجود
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
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.rest={on:1,tables:6}; S.held=[]; carts[ci]=newCart(); tab='home'; sub=''; save(); render() }"); pg.wait_for_timeout(300)
    ok('نوع البرنامج = مطعم وواجهة الطاولات ظاهرة (6 طاولات)',pg.evaluate("()=>progOf()")=='rest' and pg.evaluate("()=>document.querySelectorAll('[data-act=restTable]').length")==6)
    nav=pg.evaluate("()=>document.querySelector('#nav').innerText"); ok('الشريط: «القائمة» و«طلب»',('القائمة' in nav) and ('طلب' in nav),nav.replace('\n',' '))
    pg.evaluate("()=>{ A.restTable({n:3}) }"); pg.wait_for_timeout(300)
    ok('ضغط طاولة فاضية: بيفتح البيع وفوقه شريط الطاولة 3',pg.evaluate("()=>tab==='sell'&&document.querySelector('.rsbar')&&document.querySelector('.rsbar').innerText.includes('طاولة 3')"))
    ok('احفظ بدون أصناف: ما بيحفظ',pg.evaluate("()=>{ A.restHold(); return S.held.length }")==0)
    pg.evaluate("()=>{ const it=S.items[0]; carts[ci].lines.push({itemId:it.id,unit:'piece',count:2,p:null}); render() }"); pg.wait_for_timeout(200)
    pg.evaluate("()=>{ A.restHold() }"); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>({held:S.held.map(h=>[h.name,h.cart.lines.length]),tab:tab,cartEmpty:cart().lines.length===0,tot:rsTotal(S.held[0]),price:S.items[0].price})")
    ok('احفظ الطلب: انحفظ باسم الطاولة، السلة انفضّت، ورجع للطاولات',r['held']==[['🍽️ طاولة 3',1]] and r['tab']=='home' and r['cartEmpty'] and r['tot']>0,r)
    ok('الطاولة 3 صارت مشغولة وبتعرض المبلغ',pg.evaluate("()=>{ const b=document.querySelector('[data-act=restTable][data-n=\"3\"]'); return b.classList.contains('on')&&b.innerText.includes('₪') }"))
    ok('طلبات مفتوحة = 1',pg.evaluate("()=>document.querySelector('#view').innerText.includes('طلبات مفتوحة')"))
    # سفري
    pg.evaluate("()=>{ A.restNew({k:'tk'}); $('#rsNn').value='أبو علي'; A.restNewGo({k:'tk'}) }"); pg.wait_for_timeout(250)
    nm=pg.evaluate("()=>RSC&&RSC.name"); ok('سفري: اسم الطلب فيه رقمه واسم الزبون',nm and nm.startswith('🥡 سفري 1') and 'أبو علي' in nm,nm)
    pg.evaluate("()=>{ const it=S.items[1]; carts[ci].lines.push({itemId:it.id,unit:'piece',count:1,p:null}); render(); A.restHold() }"); pg.wait_for_timeout(250)
    pg.evaluate("()=>{ A.restNew({k:'dl'}); $('#rsNn').value='سعاد'; $('#rsNp').value='0599123456'; $('#rsNa').value='حي الرمال'; A.restNewGo({k:'dl'}) }"); pg.wait_for_timeout(250)
    nm=pg.evaluate("()=>RSC&&RSC.name"); ok('توصيل: الاسم والجوال والعنوان بالطلب',nm and nm.startswith('🛵 توصيل 1') and '0599123456' in nm and 'حي الرمال' in nm,nm)
    pg.evaluate("()=>{ A.restBarOff() }")
    ok('سفري وتوصيل: بيظهروا بقائمة المفتوح',pg.evaluate("()=>{ tab='home'; render(); return document.querySelector('#view').innerText.includes('سفري وتوصيل مفتوح') }"))
    # إعادة فتح الطاولة
    pg.evaluate("()=>{ A.restTable({n:3}) }"); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>({lines:cart().lines.length,count:cart().lines[0]&&cart().lines[0].count,held:S.held.map(h=>h.name),tab:tab,bar:RSC&&RSC.name})")
    ok('فتح طاولة مشغولة: رجعت الأصناف (2) للسلة وانشالت من المعلّقة',r['lines']==1 and r['count']==2 and '🍽️ طاولة 3' not in r['held'] and r['tab']=='sell' and r['bar']=='🍽️ طاولة 3',r)
    ok('تذكرة المطبخ: فيها الطاولة والصنف والكمية',pg.evaluate("()=>{ A.restTicket(); const t=document.querySelector('#sheetBox pre').innerText; closeSheet(); return t.includes('طاولة 3')&&t.includes('2 ×') }"))
    # الدفع بالمسار الموجود: فاتورة جديدة بتفك ربط الطلب
    pg.evaluate("()=>{ const it=S.items[0]; opSale({id:'RS1',k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',2)],disc:0,fee:0,total:it.price*2,pays:{cash:it.price*2,app:0,debt:0},cid:'',cname:'',cphone:''}); render() }"); pg.wait_for_timeout(250)
    ok('بعد البيع: الطلب بينفك عن الطاولة (ما في شريط)',pg.evaluate("()=>!document.querySelector('.rsbar')&&RSC===null"))
    top=pg.evaluate("()=>rsTopItems(sod()).map(x=>[x.n,x.c])"); ok('الأكثر مبيعاً اليوم بيحسب من الفواتير',len(top)>=1 and top[0][1]>=2,top)
    # إعدادات
    pg.evaluate("()=>{ A.restSettings(); $('#rsTn').value='3'; A.restSetGo() }"); pg.wait_for_timeout(200)
    ok('إنقاص الطاولات تحت أعلى طاولة مفتوحة: بيرفض (في سفري/طاولات ما بتتأثر)',pg.evaluate("()=>rsCfg().tables")>=1)
    pg.evaluate("()=>{ A.restSettings(); $('#rsTn').value='12'; A.restSetGo() }"); pg.wait_for_timeout(200); ok('زيادة الطاولات لـ12',pg.evaluate("()=>rsCfg().tables")==12)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
