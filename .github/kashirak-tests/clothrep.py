# جدول الموديل: المباع والأكثر مبيعاً وتنبيه القطع القليلة وملصقات الموديل (قراءة وطباعة فقط، بدون أي تغيير ببيانات)
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("""()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.cloth=true;
      ['S','M'].forEach((z,j)=>S.items.push({id:9000+j,name:'قميص - '+z,barcode:newInternalCode(),cost:30,price:60,qty:[0,5][j],min:1,model:'قميص',msize:z,mcolor:'أسود',cartonSize:0,cartonPrice:0,packs:[],byWeight:false}));
      const m=S.items.find(i=>i.id===9001); opSale({id:'T1',k:'sale',ts:Date.now(),lines:[lineOf(m,'piece',3)],disc:0,fee:0,total:180,cost:90,pays:{cash:180,app:0,debt:0},dName:''}); save() }""")
    snap=pg.evaluate("()=>JSON.stringify([S.items.map(i=>[i.id,i.qty]),S.sales.length,S.returns.length])")
    pg.evaluate("()=>A.clothView({m:'قميص'})"); pg.wait_for_timeout(200); t=pg.evaluate("()=>document.querySelector('#sheetBox').innerText")
    ok('بيعرض المباع (3 قطع) والأكثر مبيعاً (M)','انباع 3' in t and 'M' in t,t[:200])
    ok('بينبه على القطع القليلة (S خالص)','بدها تجهيز' in t and 'S' in t)
    pg.evaluate("()=>A.clothLabels({m:'قميص'})"); pg.wait_for_timeout(200)
    L=pg.evaluate("()=>JSON.stringify(LABS)"); ok('الملصقات: S خالص بيطلع 1، M ضل 2 (5-3) بعدد القطع',L=='{"9000":1,"9001":2}',L)
    ok('فتحت شاشة الملصقات',pg.evaluate("()=>tab==='more'&&sub==='lab'"))
    ok('البيانات ما تغيّرت أبداً (أصناف، كميات، فواتير، مرتجعات)',pg.evaluate("()=>JSON.stringify([S.items.map(i=>[i.id,i.qty]),S.sales.length,S.returns.length])")==snap)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
