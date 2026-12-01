# تسجيل فاتورة دين: اسم الزبون بيطلّع الزبائن الموجودين من أول حرف، بيطابق مع اختلاف المسافات (ابو دقة / ابودقة)، والاختيار بينفّذ على نفس الحساب بدون زبون مكرر
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP="""()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.customers.push({id:901,name:'ابراهيم اسماعيل ابو دقة',phone:'',ledger:[{ts:Date.now()-1e6,amt:34,note:'x'}]},{id:902,name:'سامي',phone:'',ledger:[]}); save();
  const it=S.items[0]; opSale({id:'SD1',k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',1)],disc:0,fee:0,total:it.price,cost:it.cost,pays:{cash:it.price,app:0,debt:0}}); save(); return S.sales[S.sales.length-1].id }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    sid=pg.evaluate(SETUP)
    pg.evaluate("(id)=>A.saleDebtAsk({id})",sid); pg.wait_for_timeout(300)
    def typ(t):
        pg.fill('#sdName',t); pg.wait_for_timeout(150); return pg.evaluate("()=>[...document.querySelectorAll('#sdSug .dns')].map(x=>x.textContent)")
    r=typ('اب'); ok('أول حرفين: بيطلع الزبون الموجود', any('ابو دقة' in x for x in r), r)
    r=typ('ابودقة'); ok('ابودقة (بدون مسافة) بيطابق «ابو دقة»', any('ابو دقة' in x for x in r), r)
    r=typ('أبو  دقه'); ok('همزة وتاء مربوطة ومسافات زيادة', any('ابو دقة' in x for x in r), r)
    r=typ('زززز'); ok('اسم جديد: بيقول زبون جديد وما بيطلع شي', r==[] and 'زبون جديد' in pg.inner_text('#sdSug'), r)
    typ('ابود'); pg.click('#sdSug .dns'); pg.wait_for_timeout(150)
    ok('الضغط على الاسم بيعبّيه كامل', pg.input_value('#sdName')=='ابراهيم اسماعيل ابو دقة', pg.input_value('#sdName'))
    n0=pg.evaluate("()=>S.customers.length"); pg.fill('#sdAmt','1'); pg.click('[data-act=saleDebtGo]'); pg.wait_for_timeout(400)
    r=pg.evaluate("()=>({n:S.customers.length,led:S.customers.find(x=>x.id===901).ledger.length})")
    ok('التسجيل على نفس الحساب بدون زبون جديد', r['n']==n0 and r['led']==2, r)
    # شبكة أمان: كتب الاسم بدون مسافة وما اختار
    sid2=pg.evaluate("()=>{ const it=S.items[0]; opSale({id:'SD2',k:'sale',ts:Date.now()+5,lines:[lineOf(it,'piece',1)],disc:0,fee:0,total:it.price,cost:it.cost,pays:{cash:it.price,app:0,debt:0}}); save(); return S.sales[S.sales.length-1].id }")
    pg.evaluate("(id)=>A.saleDebtAsk({id})",sid2); pg.wait_for_timeout(300)
    pg.fill('#sdName','ابراهيم اسماعيل ابودقة'); pg.fill('#sdAmt','1'); pg.click('[data-act=saleDebtGo]'); pg.wait_for_timeout(400)
    r=pg.evaluate("()=>({n:S.customers.length,led:S.customers.find(x=>x.id===901).ledger.length})")
    ok('كتب «ابراهيم اسماعيل ابودقة» بدون ما يختار: ما انعمل زبون مكرر', r['n']==n0 and r['led']==3, r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
