# زر «رجوع» (data-act=closeSheet) لازم يسكّر النافذة: كان بدون دالة فما كان يعمل شي
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ closeSheet(); LICREADY=false; openSheet('<p>نافذة تجريبية</p><button class=\"btn block\" data-act=\"closeSheet\">رجوع</button>') }")
    ok('النافذة مفتوحة قبل الضغط',pg.evaluate("()=>!!document.querySelector('#sheet.open')"))
    pg.click('#sheet [data-act=closeSheet]'); pg.wait_for_timeout(250)
    ok('«رجوع» بيسكّر النافذة',pg.evaluate("()=>!document.querySelector('#sheet.open')"))
    ok('للتطبيق دالة closeSheet بالمعالجات (A.closeSheet)',pg.evaluate("()=>typeof A.closeSheet==='function'"))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
