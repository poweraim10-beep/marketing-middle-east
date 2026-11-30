from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import json
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
MODE={'fail':False}
def api(route,req):
    path=req.url.split('/kashirak-api/',1)[1].split('?')[0]
    if MODE['fail'] and req.method in ('PUT','POST'): return route.fulfill(status=500,content_type='application/json',body='{"error":"x"}')
    if path=='state' and req.method=='PUT': return route.fulfill(status=200,content_type='application/json',body=json.dumps({'version':7,'updated':1}))
    if path=='ops': return route.fulfill(status=200,content_type='application/json',body='{"ok":true,"n":1,"skipped":[]}')
    return route.fulfill(status=200,content_type='application/json',body='{"ok":true}')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for dark in (0,1):
        sf='dark' if dark else 'light'
        ctx=b.new_context(viewport={'width':390,'height':844},color_scheme=sf); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', api)
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        setup="()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; CL={token:'t',main:devInfo().id,phone:'0599000111',ver:6,multi:true,sellers:[]}; clSave(); S._t=Date.now(); save(); tab='more'; sub='menu'; render() }"
        pg.evaluate(setup); n0=pg.evaluate("()=>[S.items.length,S.sales.length,S.customers.length]")
        r=pg.evaluate("()=>{ const v=document.querySelector('#view'); const bs=[...v.querySelectorAll('button,a')]; const i=bs.findIndex(x=>x.dataset.act==='logoutAsk'); return [i>=0, i>=0&&bs.slice(i+1).filter(x=>x.offsetParent&&!x.closest('.lic-foot')).length] }")
        ok(f'[{sf}] «تسجيل خروج» آخر إشي بالمزيد', r[0] and r[1]==0, r)
        pg.screenshot(path=f'/tmp/lo1_{sf}.png'); pg.evaluate("()=>{ const b=document.querySelector('[data-act=logoutAsk]'); b.scrollIntoView({block:'center'}) }"); pg.screenshot(path=f'/tmp/lo1_{sf}.png')
        pg.evaluate("()=>{ sub='set'; render() }")
        ok(f'[{sf}] وكمان بالإعدادات', pg.evaluate("()=>!!document.querySelector('#view [data-act=logoutAsk]')"))
        # فشل الرفع → ما بيطلع
        MODE['fail']=True; pg.evaluate("()=>{ const b=document.querySelector('#view [data-act=logoutAsk]'); const d=b.closest('details'); if(d) d.open=true; }"); pg.click('#view [data-act=logoutAsk]'); pg.wait_for_timeout(150); pg.screenshot(path=f'/tmp/lo2_{sf}.png'); pg.click('[data-act=logoutGo]'); pg.wait_for_timeout(1500)
        ok(f'[{sf}] إذا الرفع فشل: ما بيطلع وما بيضيع إشي', pg.evaluate("()=>linked()"), pg.evaluate("()=>[linked(),CLS.state]"))
        MODE['fail']=False; pg.evaluate("()=>closeSheet()")
        # بدون نت
        ctx.set_offline(True); pg.evaluate("()=>A.logoutAsk()"); pg.click('[data-act=logoutGo]'); pg.wait_for_timeout(300)
        ok(f'[{sf}] بدون نت: ما بيطلع', pg.evaluate("()=>linked()")); ctx.set_offline(False); pg.evaluate("()=>closeSheet()")
        # نجاح
        pg.evaluate("()=>{ S._t=Date.now(); save() }"); pg.evaluate("()=>A.logoutAsk()"); pg.click('[data-act=logoutGo]'); pg.wait_for_timeout(1500)
        r=pg.evaluate("()=>[linked(), !!document.querySelector('#sheet.open #clPhone'), [S.items.length,S.sales.length,S.customers.length]]")
        ok(f'[{sf}] تسجيل خروج: رفع أول، طلع، وفتحله شاشة الدخول، والبيانات ما انمسحت', r[0]==False and r[1] and r[2]==n0, r)
        pg.evaluate("()=>closeSheet()")
        # بدون كلمة سر
        pg.evaluate("()=>{ CL={token:'t',main:devInfo().id,phone:'0599000111',ver:7,nopass:1}; clSave(); A.logoutAsk() }")
        ok(f'[{sf}] حساب بدون كلمة سر: بيطلب يحدّدها أول', pg.evaluate("()=>!!document.querySelector('#sheet.open [data-act=cloudNew]')&&!document.querySelector('#sheet.open [data-act=logoutGo]')"))
        pg.evaluate("()=>closeSheet()")
        # جهاز ثاني فيه مبيعات ما انرفعت + فشل
        pg.evaluate("()=>{ CL={token:'t',main:'OTHER',phone:'0599000111',ver:7,multi:true,sellers:[]}; clSave(); BASE=JSON.stringify(S); OPQ=[{id:'o1',k:'exp',ts:Date.now(),name:'x',amt:1}]; opqSave() }")
        MODE['fail']=True; pg.evaluate("()=>A.logoutAsk()"); pg.click('[data-act=logoutGo]'); pg.wait_for_timeout(1500)
        ok(f'[{sf}] جهاز ثاني ومبيعاته ما انرفعت: ما بيطلع', pg.evaluate("()=>linked()&&OPQ.length===1")); MODE['fail']=False; pg.evaluate("()=>closeSheet()")
        pg.evaluate("()=>A.logoutAsk()"); pg.click('[data-act=logoutGo]'); pg.wait_for_timeout(1500)
        ok(f'[{sf}] لما انرفعت: طلع', pg.evaluate("()=>!linked()")); pg.evaluate("()=>closeSheet()")
        # الكاشير بيشوفه
        pg.evaluate("()=>{ CL={token:'t',main:devInfo().id,phone:'0599000111',ver:7,multi:true,sellers:[]}; clSave(); A.mode&&0; MODE_C=1 }")
        r=pg.evaluate("()=>{ const o=S.mode; S.mode='cashier'; tab='more'; sub='menu'; render(); const v=!!document.querySelector('#view [data-act=logoutAsk]'); document.querySelector('#view [data-act=logoutAsk]').click(); const s=!!document.querySelector('#sheet.open [data-act=logoutGo]'); closeSheet(); S.mode=o; return [v,s] }")
        ok(f'[{sf}] الكاشير كمان عنده تسجيل خروج', r==[True,True], r)
        ctx.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
