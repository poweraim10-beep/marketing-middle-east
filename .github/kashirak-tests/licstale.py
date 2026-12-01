# الاشتراك على الجهاز لما رقم المحل المحفوظ (shopId) يكون قديم، مثلاً بعد ما الإدارة أوقفت الحساب القديم وفتحت جديد: لازم الجهاز يبيّن اشتراك الحساب الجديد.
# وبنفس الوقت: ما بنقبل شهادة محل ثاني ولا شهادة بتوقيع غلط ولا شهادة مخزّنة بدون ما تطابق.
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
PRE="""closeSheet(); window.__mk=(o)=>{ const b=s=>btoa(unescape(encodeURIComponent(s))).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,''); return b(JSON.stringify(o))+'.'+b('x'.repeat(64)) };
  window.__day=dayNum(Date.now()); window.__cert=(id)=>__mk({t:'shop',id,a:512980,d:'MAINDEV',s:[],e:__day+25,tr:Date.now()-5*864e5,p:'m1',i:Date.now()});
  window.__real=crypto.subtle.verify.bind(crypto.subtle); window.__ok=()=>{ crypto.subtle.verify=async()=>true }; window.__realOn=()=>{ crypto.subtle.verify=window.__real };
  api=async(u,o)=>{ if(u==='/join') return {token:'newtok',shop:{id:'NEWSHOP',acct:512980,haspass:true,main:devInfo().id,phone:'0599',owner:'م',version:1,updated:Date.now()},license:__cert('NEWSHOP')}; if(u.startsWith('/license')) return {license:__cert('NEWSHOP'),main:devInfo().id}; return {ok:true} };
  LICREADY=true; LIC=null; S.licTok=undefined; S.licExp=null; S.phone='0599';"""
OLD="CL={token:'oldtok',shopId:'OLDSHOP',phone:'0599',owner:'م',acct:516351,main:devInfo().id,ver:3}"
SNAP="()=>{ const st=status(), tag=document.querySelector('#planTag'); return {shopId:CL&&CL.shopId, LIC:!!LIC, active:st.active, paid:st.paid, why:st.why, tag:tag&&!tag.hidden?tag.textContent:null} }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page():
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate("()=>{"+PRE+"}"); return pg
    # 1) إعادة اتصال تلقائي لحساب جديد (الحساب القديم انوقف)
    pg=page(); pg.evaluate("()=>{ __ok(); "+OLD+" }"); pg.evaluate("async()=>{ await cloudSignedOut() }"); pg.wait_for_timeout(600); r=pg.evaluate(SNAP)
    ok('إعادة اتصال لحساب جديد: الجهاز بيبيّن الاشتراك (شهر) ورقم المحل تحدّث',r['shopId']=='NEWSHOP' and r['LIC'] and r['active'] and r['paid'] and r['why']=='paid' and r['tag'] and 'شهر' in r['tag'],r); pg.close()
    # 2) تجديد الترخيص بالخلفية والجهاز رقم المحل القديم عنده
    pg=page(); pg.evaluate("()=>{ __ok(); "+OLD+" }"); pg.evaluate("async()=>{ await licRefresh() }"); pg.wait_for_timeout(600); r=pg.evaluate(SNAP)
    ok('تجديد الترخيص بالخلفية: الجهاز بيتبنّى رقم المحل الجديد وبيبيّن الاشتراك',r['shopId']=='NEWSHOP' and r['LIC'] and r['active'] and r['paid'],r)
    pg.evaluate("async()=>{ await licCheckStored() }"); pg.wait_for_timeout(300); r2=pg.evaluate(SNAP)
    ok('وبعد ما يتحدّث، الفحص المخزّن بيضل يقبل الشهادة (ما بيرجع يختفي الاشتراك)',r2['LIC'] and r2['active'] and r2['shopId']=='NEWSHOP',r2); pg.close()
    # 3) أمان: شهادة مخزّنة لمحل ثاني بتنرفض وما بتغيّر shopId
    pg=page(); pg.evaluate("()=>{ __ok(); api=async()=>{ throw Object.assign(new Error('net'),{status:0}) }; CL={token:'t',shopId:'A',phone:'0599',owner:'م',acct:1,main:devInfo().id,ver:3}; S.licTok=__cert('B') }"); pg.evaluate("async()=>{ await licCheckStored() }"); pg.wait_for_timeout(300); r=pg.evaluate(SNAP)  # السيرفر مقطوع: بنعزل رفض الشهادة المخزّنة عن تصحيح السيرفر
    ok('شهادة مخزّنة لمحل ثاني: بتنرفض (بدون اشتراك) وshopId ما بيتغيّر',(not r['LIC']) and r['shopId']=='A' and not r['active'],r); pg.close()
    # 4) أمان: جهاز مش مسجّل دخول (بدون توكن) ما بيتبنّى شي
    pg=page(); pg.evaluate("()=>{ __ok(); CL={shopId:'A',phone:'0599',owner:'م',acct:1} }"); res=pg.evaluate("async()=>{ const o=await licVerify(__cert('B'),true); return {o:!!o, shopId:CL.shopId} }")
    ok('جهاز بدون توكن: ما بيتبنّى رقم محل من شهادة',(not res['o']) and res['shopId']=='A',res); pg.close()
    # 5) أمان: شهادة بتوقيع غلط بتنرفض حتى مع التبنّي، وshopId ما بيتغيّر (التوقيع بينفحص قبل التبنّي)
    pg=page(); pg.evaluate("()=>{ __realOn(); "+OLD+" }"); res=pg.evaluate("async()=>{ const o=await licVerify(__cert('NEWSHOP'),true); return {o:!!o, shopId:CL.shopId} }")
    ok('شهادة بتوقيع مزوّر: بتنرفض وshopId ما بيتغيّر',(not res['o']) and res['shopId']=='OLDSHOP',res); pg.close()
    # 6) الحالة العادية ما تغيّرت
    pg=page(); pg.evaluate("()=>{ __ok(); CL={token:'t',shopId:'NEWSHOP',phone:'0599',owner:'م',acct:512980,main:devInfo().id,ver:3} }"); pg.evaluate("async()=>{ await licRefresh() }"); pg.wait_for_timeout(500); r=pg.evaluate(SNAP)
    ok('الحالة العادية (رقم المحل مطابق): بتشتغل زي قبل',r['shopId']=='NEWSHOP' and r['LIC'] and r['active'] and r['paid'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
