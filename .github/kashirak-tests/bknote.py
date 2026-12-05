# رسالة توضيحية بالنسخ الاحتياطي: الملف الطويل الغريب طبيعي، ولا تفتحه
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ S.mode='owner'; A.openSub({s:'set'}) }"); pg.wait_for_timeout(300)
    t=pg.evaluate("()=>document.body.innerText+Array.from(document.querySelectorAll('details')).map(d=>d.innerText).join()")
    ok('التنبيه موجود بقسم النسخ الاحتياطي','لا تفتحه ولا تعدّل عليه' in pg.content(),'')
    S0=pg.evaluate("()=>JSON.stringify(S.items.length)+JSON.stringify(S.sales.length)")
    pg.on('dialog',lambda d:d.accept()); pg.evaluate("()=>A.bkFile()"); pg.wait_for_timeout(500)
    ok('الرسالة بعد التنزيل تنصح بعدم فتح الملف',pg.evaluate("()=>document.querySelector('#toast').textContent.includes('لا تفتح الملف')"))
    ok('البيانات ما تغيّرت',pg.evaluate("()=>JSON.stringify(S.items.length)+JSON.stringify(S.sales.length)")==S0)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
