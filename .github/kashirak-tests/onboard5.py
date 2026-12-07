# تسجيل جديد: لازم يختار نوع البرنامج أول (5 خيارات)، ما بينسكّر، السوبر ماركت بيفتح الأصناف الجاهزة بس، والباقي بيتفعّل، وحساب قديم ما بيتأثر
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
NEW="""(req)=>{ try{ ['ksr-biz-ob','ksr-biz-ob2','ksr-biz-mk','ksr-biz-req','ksr-biz-force'].forEach(k=>localStorage.removeItem(k)); localStorage.setItem('ksr-biz-force','1'); if(req) localStorage.setItem('ksr-biz-req','1') }catch(e){} closeSheet(); try{ closeLand&&closeLand() }catch(e){} S.items=[]; S.cloth=false; S.rentOn=0; if(S.chg) S.chg.on=0; if(S.pw) S.pw.on=0; S.tplDone={}; S.mode='owner';
  CL={token:'t',main:devInfo().id,multi:true,sellers:[],ver:5,acct:1,phone:'0599',owner:'م',shopId:'x'}; LICREADY=false; render(); bizOnboard() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(req):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(NEW,req); pg.wait_for_timeout(500); return pg
    pg=page(True)
    ks=pg.evaluate("()=>[...document.querySelectorAll('#sheetBox [data-act=bizPick]')].map(b=>b.dataset.k)")
    ok('حساب جديد: 8 خيارات بالضبط',ks==['market','rent','power','charge','gas','rest','phone','cloth'],ks)
    ok('ما في زر إغلاق ولا «بعدين»',pg.evaluate("()=>!document.querySelector('#sheetBox [data-act=close]')"))
    pg.evaluate("()=>{ closeSheet() }"); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('ما بينسكّر (إغلاق برمجي وEscape)',pg.evaluate("()=>document.querySelector('#sheet').classList.contains('open')&&document.querySelectorAll('#sheetBox [data-act=bizPick]').length===8"))
    pg.screenshot(path='/tmp/claude-0/pw/onb_stage1.png')
    pg.evaluate("()=>{ document.querySelector('[data-act=bizPick][data-k=market]').click() }"); pg.wait_for_timeout(700)
    r=pg.evaluate("()=>({open:document.querySelector('#sheet').classList.contains('open'),prog:[...document.querySelectorAll('#sheetBox .bzm,#sheetBox .bizc')].map(e=>e.textContent.trim().slice(0,12)),close:!!document.querySelector('#sheetBox [data-act=close]'),req:localStorage.getItem('ksr-biz-req')})")
    pg.screenshot(path='/tmp/claude-0/pw/onb_stage2.png')
    ok('سوبر ماركت: بتنفتح الأصناف الجاهزة، بدون بطاقات الفساتين والشحن والملابس، والإلزام انتهى',r['open'] and not any(('فساتين' in x or 'شحن' in x or 'ملابس' in x) for x in r['prog']) and r['close'] and not r['req'],r)
    pg.close()
    for k,prog in [('power','power'),('cloth','cloth')]:
        pg=page(True); pg.evaluate("(k)=>{ document.querySelector('[data-act=bizPick][data-k='+k+']').click() }",k); pg.wait_for_timeout(600)
        ok(f'اختيار {k}: بيتفعّل مباشرة',pg.evaluate("()=>progOf()")==prog,pg.evaluate("()=>progOf()"))
        pg.evaluate("()=>bizOnboard()"); pg.wait_for_timeout(400); ok(f'بعد {k}: ما بيرجع الإلزام ولا شاشة الاختيار',pg.evaluate("()=>document.querySelectorAll('#sheetBox [data-act=bizPick]').length")==0)
        pg.close()
    for k in ['rent','charge']:
        pg=page(True); pg.evaluate("(k)=>{ document.querySelector('[data-act=bizPick][data-k='+k+']').click() }",k); pg.wait_for_timeout(500)
        ok(f'اختيار {k}: بتنفتح شاشة تجهيزه',pg.evaluate("()=>document.querySelector('#sheet').classList.contains('open')&&!document.querySelector('[data-act=bizPick]')"))
        pg.evaluate("()=>closeSheet()"); pg.evaluate("()=>bizOnboard()"); pg.wait_for_timeout(500)
        ok(f'لو سكّر شاشة {k} من غير تفعيل: بترجع شاشة الاختيار الإلزامية',pg.evaluate("()=>document.querySelectorAll('#sheetBox [data-act=bizPick]').length===8"))
        pg.close()
    # حساب قديم (بدون علم الإلزام): ما بتطلع الشاشة
    pg=page(False); ok('حساب قديم/استرجاع (بدون إلزام): شاشة الاختيار الإلزامية ما بتطلع',pg.evaluate("()=>document.querySelectorAll('#sheetBox [data-act=bizPick]').length")==0)
    ok('والشاشة القديمة العادية ظاهرة وفيها زر «بعدين»',pg.evaluate("()=>!!document.querySelector('#sheetBox [data-act=close]')")); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
