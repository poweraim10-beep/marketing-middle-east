# تصليح مرة وحدة لدكان المصري: دين سابق مكرر (إجمالي + تفاصيله). بيانات تركيبية بنفس بنية القائمة الحقيقية (بدون أي بيانات حقيقية)
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
BUILD="""()=>{ closeSheet(); LICREADY=false; S.mode='owner'; CL={token:'t',main:devInfo().id,multi:true,sellers:[],ver:5,acct:1,phone:'0',owner:'م',shopId:MANFIX_SHOP};
  S.customers=MANFIX.map(([cid,ts,amt,parts],i)=>({id:cid,name:'ز'+i,phone:'',ledger:[{ts,amt,note:'دين سابق'},...parts.map(([pt,pa],k)=>({ts:pt,amt:pa,note:'دين سابق: 2'+k+'/11'})),{ts:ts+5,amt:7,note:'فاتورة',sid:1},{ts:ts+6,amt:-3,note:'دفعة نقدية'}]}));
  S.customers.push({id:999001,name:'زبون عادي',phone:'',ledger:[{ts:5,amt:50,note:'دين سابق'},{ts:6,amt:20,note:'دين سابق: 24/11'},{ts:7,amt:30,note:'دين سابق: 25/11'}]});
  delete S._manFix; S.trash=[]; window.__tot=()=>S.customers.map(c=>balance(c)).reduce((a,b)=>a+b,0) }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate(BUILD); n=pg.evaluate("()=>MANFIX.length"); tot=pg.evaluate("()=>MANFIX.reduce((a,x)=>a+x[2],0)"); t0=pg.evaluate("()=>__tot()")
    ok('القائمة 9 قيود بمجموع 270',n==9 and tot==270,(n,tot))
    r=pg.evaluate("()=>manFix()"); t1=pg.evaluate("()=>__tot()")
    ok('انشال 9 قيود، والمجموع نقص 270 بالضبط',r==9 and abs((t0-t1)-270)<0.001,(r,t0,t1))
    ok('السلة فيها 9 والسجل فيه سطر، والعلامة انحطت',pg.evaluate("()=>S.trash.filter(t=>t.k==='led').length")==9 and pg.evaluate("()=>S.audit.filter(a=>/تصليح دين سابق مكرر/.test(a.what)).length")==1 and pg.evaluate("()=>S._manFix")==1)
    ok('الفاتورة والدفعة والتفاصيل بقيت، والزبون العادي ما انلمس',pg.evaluate("()=>S.customers.every(c=>c.id===999001?c.ledger.length===3:(!c.ledger.some(e=>e.note==='دين سابق')&&c.ledger.some(e=>e.sid===1)&&c.ledger.some(e=>e.note==='دفعة نقدية')&&c.ledger.filter(e=>/^دين سابق: /.test(e.note)).length>=2))"))
    ok('مرة وحدة بس',pg.evaluate("()=>manFix()")==0)
    pg.evaluate(BUILD); pg.evaluate("()=>{ S.customers[0].ledger=S.customers[0].ledger.filter(e=>!/دين سابق: 20/.test(e.note)) }"); r=pg.evaluate("()=>manFix()")
    ok('إذا تفصيل واحد ناقص عند زبون: بيتخطاه هو بس (8 من 9)',r==8 and pg.evaluate("()=>S.customers[0].ledger.some(e=>e.note==='دين سابق')"),r)
    pg.evaluate(BUILD); pg.evaluate("()=>{ CL.shopId='x' }"); ok('محل ثاني: ما بيشتغل',pg.evaluate("()=>manFix()")==0)
    pg.evaluate(BUILD); pg.evaluate("()=>{ CL.main='OTHER' }"); ok('جهاز غير الأساسي: ما بيشتغل',pg.evaluate("()=>manFix()")==0)
    pg.evaluate(BUILD); tid=pg.evaluate("()=>{ manFix(); return S.trash.find(t=>t.k==='led').id }"); b0=pg.evaluate("()=>__tot()"); pg.evaluate("(id)=>A.trashBack({id})",tid); b1=pg.evaluate("()=>__tot()")
    ok('الاسترجاع من السلة بيرجع القيد',b1>b0,(b0,b1))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
