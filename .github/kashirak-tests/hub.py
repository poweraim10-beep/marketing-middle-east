# كل الأجهزة متساوية: عملية «للمحل كله» من جهاز مش ماسك الدور بتكمّل لحالها، بدون «لحظة» وبدون شباك يوقف المستخدم
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("""()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; """+RENT2+""" closeSheet(); save();
      CL={token:'t',main:'OTHER',multi:true,sellers:[],ver:5}; BASE=JSON.stringify(S); window.__calls=0; window.__toasts=[]; const _t=toast; toast=(m)=>{ window.__toasts.push(m); _t(m) };
      const snap=JSON.stringify(S); api=async(u,o)=>{ if(u==='/main'){ window.__calls++; if(window.__calls<=2){ const e=new Error('dirty'); e.code='main_dirty'; e.data={label:'لابتوب'}; throw e } return {shop:{main:devInfo().id,sellers:[]}} }
        if(u.startsWith('/state')) return {shop:{version:6,updated:Date.now(),main:devInfo().id}, data:await gz(snap)}; return {ok:true} };
      tab='more'; sub='menu'; render() }""")
    ok('الجهاز مش ماسك الدور', pg.evaluate("()=>isSeller2()"))
    pg.click('.progb'); pg.click('.progc[data-act=progCharge]'); pg.wait_for_timeout(300)
    ok('ما في «لحظة… بنجهّز الحساب»', not any('بنجهّز' in t for t in pg.evaluate("()=>window.__toasts")), pg.evaluate("()=>window.__toasts"))
    ok('ما في شباك بيوقف المستخدم', not pg.evaluate("()=>/لحظة وحدة/.test((document.querySelector('#sheet.open')||{}).innerText||'')"))
    pg.wait_for_timeout(7500)
    r=pg.evaluate("()=>[window.__calls, isMain(), !!document.querySelector('#sheet.open [data-act=chOnGo]')]")
    ok('كمّل لحاله: استلم الدور بعد ما الثاني رفع شغله، وفتح تفعيل نقطة الشحن', r==[3,True,True], r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
