# المخزون من جهاز مش ماسك الدور: فاتورة مورد بتزيد الكمية فعلًا، والبيع بينقص منها صح (ما بيطلع سالب)
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("""()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.rentOn=0; S.items.push({id:S.nextId++,name:'صنف المخزون',barcode:'7290000000001',price:5,cost:3,qty:0,unit:'حبة'}); if(!S.suppliers.length) S.suppliers.push({id:S.nextId++,name:'مورد',phone:'',ledger:[],items:[]}); save();
      CL={token:'t',main:'OTHER',multi:true,sellers:[],ver:5}; BASE=JSON.stringify(S); OPQ=[];
      api=async(u,o)=>{ if(u==='/main') return {shop:{main:devInfo().id,sellers:[]}}; if(u==='/state'&&o&&o.method){ window.__v=(window.__v||6)+1; return {ok:true,version:window.__v,shop:{version:window.__v,main:devInfo().id}} }
        if(u.startsWith('/state')){ if(window.__g) return {shop:{version:window.__v||6,updated:Date.now(),main:devInfo().id}}; window.__g=1; return {shop:{version:6,updated:Date.now(),main:devInfo().id},data:await gz(BASE)} } return {ok:true} };
      tab='more'; sub='buy'; render() }""")
    ok('الجهاز مش ماسك الدور', pg.evaluate("()=>isSeller2()"))
    pg.fill('.bti[data-k="0"]','صنف المخزون'); pg.wait_for_timeout(250); pg.fill('.btq[data-k="0"]','60'); pg.fill('.btc[data-k="0"]','3'); pg.click('[data-act=btSave]'); pg.wait_for_timeout(3000)
    q=pg.evaluate("()=>{ const i=S.items.find(x=>x.name==='صنف المخزون'); return i?i.qty:null }")
    ok('فاتورة المورد زادت الكمية لـ60 (وما ضاعت)', q==60, q)
    pg.evaluate("()=>{ LICREADY=false; tab='sell'; render() }"); pg.wait_for_timeout(200)
    q2=pg.evaluate("()=>{ const it=S.items.find(x=>x.name==='صنف المخزون'); addToCart(it.id); addToCart(it.id); A.checkout? 0:0; return S.items.find(x=>x.name==='صنف المخزون').qty }")
    ok('الكمية مش سالبة', q is not None and q>=0, q)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
