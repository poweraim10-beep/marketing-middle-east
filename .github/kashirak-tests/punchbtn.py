# زر «بصمة دخول / خروج» بشاشة بصمة العمال: لازم يفتح تبويب العمال (كل عامل بطاقة بيضغطها فبيبصم). كان بدون دالة فما كان يعمل شي.
# الزر تنقّل بس: ما بيسجّل بصمة ولا بيلمس بيانات العمال.
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.staff.push({id:S.nextId++,name:'عامل تجريبي',pin:''}); save(); tab='more'; sub='att'; render() }")
    before=pg.evaluate("()=>({punches:S.punches.length,staff:JSON.stringify(S.staff)})")
    ok('شاشة بصمة العمال فيها زر «بصمة دخول / خروج»',pg.evaluate("()=>!!document.querySelector('[data-act=punchStart]')"))
    pg.click('[data-act=punchStart]'); pg.wait_for_timeout(400)
    ok('الزر بيفتح تبويب العمال',pg.evaluate("()=>tab")=='staff')
    ok('بطاقة العامل ظاهرة وبتفتح البصمة (staffTap)',pg.evaluate("()=>!!document.querySelector('.wcard[data-act=staffTap]')"))
    after=pg.evaluate("()=>({punches:S.punches.length,staff:JSON.stringify(S.staff)})")
    ok('الزر ما سجّل بصمة وما لمس بيانات العمال',after==before,(before['punches'],after['punches']))
    r=pg.evaluate("""async()=>{ const st=S.staff[S.staff.length-1]; await punchFor(st,null,'photo'); const t1=S.punches[S.punches.length-1].type; closeSheet();
      await punchFor(st,null,'photo'); const t2=S.punches[S.punches.length-1].type; closeSheet(); tab='more'; sub='att'; render();
      return {n:S.punches.length, t1, t2, shown:document.querySelector('#view').innerText.includes('عامل تجريبي')} }""")
    ok('الرحلة كاملة: بصمة دخول ثم خروج بتتسجل (2 بصمات)',r['n']==2 and r['t1']=='in' and r['t2']=='out',r)
    ok('العامل ظاهر بتقرير بصمة العمال بعد البصمة',r['shown'],r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
