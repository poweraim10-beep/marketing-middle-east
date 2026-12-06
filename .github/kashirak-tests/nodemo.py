# ما في دخول «زائر/تجريبي»: شاشة البداية فيها إنشاء حساب أو دخول بحساب بس
from playwright.sync_api import sync_playwright
import http.server, functools, os, threading
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
try:
    SRV=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)); threading.Thread(target=SRV.serve_forever,daemon=True).start()
except OSError: pass
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html?app=1'); pg.evaluate("()=>{ localStorage.clear(); try{ localStorage.setItem('ksr-intro','1'); localStorage.setItem('ksr-land','1') }catch(e){} }"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{ try{ closeLand&&closeLand() }catch(e){} }")
    t=pg.evaluate("()=>({setup:!!document.querySelector('.setup'),demo:!!document.querySelector('[data-demo]'),txt:document.body.innerText,create:!!document.querySelector('#suNew [data-act=setupGo]'),have:!!document.querySelector('[data-act=cloudLogin]')})")
    ok('شاشة البداية ظاهرة (إنشاء حساب + دخول)',t['setup'] and t['create'] and t['have'],t['setup'])
    ok('ما في زر تجربة ببيانات أمثلة',not t['demo'] and 'أجرّب' not in t['txt'] and 'زائر' not in t['txt'])
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
