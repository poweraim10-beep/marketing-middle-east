# تسجيل الخروج لما الاشتراك أو التجربة منتهية: لازم يشتغل (مش يطلع كود التفعيل)، ولازم ما يضيّع شغل ما انرفع.
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
CLICK="(a)=>{ const b=document.createElement('button'); b.dataset.act=a; b.hidden=true; document.body.appendChild(b); b.click(); b.remove() }"
SHEET="()=>{ const sh=document.querySelector('#sheetBox'), o=!!document.querySelector('#sheet.open'); return {open:o, lic:!!(o&&sh.querySelector('#licIn')), out:!!(o&&sh.querySelector('[data-act=logoutGo]')), login:!!(o&&sh.querySelector('#clPhone,#clPass,[data-act=cloudLoginGo]'))} }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page():
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); return pg
    EXP="status=()=>({dev:devInfo().id,acct:123,active:false,paid:false,daysLeft:0,end:0,why:'expired'})"
    # 1) جهاز أساسي، اشتراك منتهي
    pg=page(); pg.evaluate("(e)=>{ closeSheet(); LICREADY=true; CL={token:'t',main:devInfo().id,ver:5,acct:123,phone:'0599111222',owner:'م'}; eval(e) }",EXP)
    pg.evaluate(CLICK,'logoutAsk'); pg.wait_for_timeout(250); s=pg.evaluate(SHEET)
    ok('اشتراك منتهي: «تسجيل خروج» بيفتح تأكيد الخروج (مش كود التفعيل)',s['out'] and not s['lic'],s)
    pg.evaluate("()=>{ cloudPush=async()=>{ CLS.state='ok' } }"); pg.evaluate(CLICK,'logoutGo'); pg.wait_for_timeout(500)
    ok('بعد التأكيد: انسجّل الخروج وانفتحت شاشة الدخول لحساب ثاني',pg.evaluate("()=>CL===null")==True and pg.evaluate(SHEET)['open'],pg.evaluate(SHEET)); pg.close()
    # 2) حماية: جهاز تابع فيه مبيعات ما انرفعت، ما بيطلع ولا بيضيّعها
    pg=page(); pg.evaluate("(e)=>{ closeSheet(); LICREADY=true; CL={token:'t',main:'OTHER',multi:true,sellers:[devInfo().id],ver:5,acct:123,phone:'0599',owner:'م'}; eval(e); OPQ=[{id:'x1',k:'sale',ts:Date.now()}]; opSend=async()=>{} }",EXP)
    pg.evaluate(CLICK,'logoutAsk'); pg.wait_for_timeout(250); pg.evaluate(CLICK,'logoutGo'); pg.wait_for_timeout(500)
    ok('جهاز فيه مبيعات ما انرفعت: ما بيطلع، والمبيعات بتضل (ما بتضيع)',pg.evaluate("()=>CL!==null&&OPQ.length===1"),pg.evaluate("()=>({linked:CL!==null,ops:OPQ.length})")); pg.close()
    # 3) أزرار الحساب كلها مسموحة لما الاشتراك منتهي
    pg=page(); miss=pg.evaluate("()=>['logoutAsk','logoutGo','switchAcct','cloudOut','cloudOutGo','cloudSheet','cloudLogin','cloudLoginGo','close'].filter(a=>!EXP_OK.has(a))")
    ok('كل أزرار الخروج وتغيير الحساب مسموحة لما الاشتراك منتهي',not miss,miss); pg.close()
    # 4) اشتراك فعّال: ما تغيّر شي
    pg=page(); pg.evaluate("()=>{ closeSheet(); LICREADY=true; CL={token:'t',main:devInfo().id,ver:5,acct:123,phone:'0599',owner:'م'}; status=()=>({dev:devInfo().id,acct:123,active:true,paid:true,daysLeft:50,end:0,why:'paid'}) }")
    pg.evaluate(CLICK,'logoutAsk'); pg.wait_for_timeout(250); s=pg.evaluate(SHEET)
    ok('اشتراك فعّال: «تسجيل خروج» بيشتغل زي قبل',s['out'] and not s['lic'],s); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
