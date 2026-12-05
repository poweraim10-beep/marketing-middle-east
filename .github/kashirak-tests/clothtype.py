# «محل ملابس» نوع برنامج بالقائمة (نوع البرنامج): واجهته إلها رئيسية خاصة وتبويب «الموديلات»، والرجوع للسوبر ماركت بيحافظ على كل الأصناف
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.rentOn=0; if(S.chg) S.chg.on=0; save() }")
    n0=pg.evaluate("()=>S.items.length")
    ok('الأصل سوبر ماركت',pg.evaluate("()=>progOf()")=='market' and pg.evaluate("()=>TABS.find(x=>x[0]==='items')[1]")=='الأصناف')
    pg.evaluate("()=>A.progOpen()"); pg.wait_for_timeout(150); ok('«نوع البرنامج» فيها بطاقة محل ملابس',pg.evaluate("()=>!!document.querySelector('[data-act=progCloth]')"))
    pg.evaluate("()=>A.progCloth()"); pg.wait_for_timeout(200)
    ok('بعد الاختيار: النوع ملابس، والتبويب «الموديلات»',pg.evaluate("()=>progOf()")=='cloth' and pg.evaluate("()=>TABS.find(x=>x[0]==='items')[1]")=='الموديلات')
    ok('الرئيسية فيها بطاقة محل الملابس (موديل جديد)',pg.evaluate("()=>{ tab='home'; render(); return !!document.querySelector('#view [data-act=clothNew]') }"))
    ok('زر نوع البرنامج بيعرض «محل ملابس»',pg.evaluate("()=>{ tab='more'; sub='menu'; render(); return /محل ملابس/.test(document.querySelector('[data-act=progOpen]').innerText) }"))
    ok('البيع والأصناف والباقي شغالين (ما في أخطاء بالتبويبات)',pg.evaluate("()=>{ ['home','sell','items','debts','more'].forEach(t=>{ tab=t; sub=t==='more'?'menu':''; render() }); return true }") and not errs,errs)
    pg.evaluate("()=>A.progMarket()"); pg.wait_for_timeout(200)
    ok('الرجوع لسوبر ماركت: كل الأصناف زي ما هي، والتبويب رجع «الأصناف»',pg.evaluate("()=>progOf()")=='market' and pg.evaluate("()=>S.items.length")==n0 and pg.evaluate("()=>TABS.find(x=>x[0]==='items')[1]")=='الأصناف')
    pg.evaluate("()=>{ S.rentOn=1 }"); pg.evaluate("()=>A.progCloth()"); pg.wait_for_timeout(100)
    ok('من نوع تاني: ما بيقلب لحاله، بيطلب الرجوع لسوبر ماركت أول',pg.evaluate("()=>progOf()")=='rent' and not pg.evaluate("()=>S.cloth"))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
