# منتج جديد من شاشة الشراء: اسم + سعر شراء + سعر بيع + كمية بخطوة وحدة: بينعمل الصنف وبينضاف للمخزون كمشتريات. لو الاسم موجود بنختاره بدل التكرار. من أي جهاز.
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP="""(m)=>{ closeSheet(); LICREADY=false; window.__api=[]; window.__toast=[]; const _t=toast; toast=function(x){ window.__toast.push(String(x)); return _t.apply(this,arguments) };
  S.customers.push({id:777,name:'زبون تجريبي',phone:'0599',ledger:[]}); S.suppliers=S.suppliers||[]; S.suppliers.push({id:778,name:'مورد تجريبي',phone:'',ledger:[]}); S.mode='owner'; save();
  CL={token:'t',main:m==='main'?devInfo().id:'OTHER',multi:true,sellers:m==='main'?[]:[devInfo().id],ver:5,acct:1,phone:'0599',owner:'م'}; BASE=JSON.stringify(S); OPQ=[]; SRVOPS=[];
  api=async(u,o)=>{ window.__api.push([u,(o&&o.body)||null]); if(u==='/ops') return {ok:true,skipped:[]};
    if(u==='/main'){ if(window.__mainMode==='dirty'&&!(o&&o.body&&o.body.force)) throw Object.assign(new Error('x'),{code:'main_dirty',data:{label:'جوال تاني'}}); if(window.__mainMode==='here'&&!(o&&o.body&&o.body.force)) throw Object.assign(new Error('الجهاز الأساسي شغّال'),{code:'main_here'}); return {shop:{main:devInfo().id,sellers:[]}} }
    if(u.startsWith('/state')) return {data:await gz(BASE),shop:{version:6,updated:Date.now(),main:devInfo().id}}; return {ok:true} }; return true }"""
OPEN="""async(o)=>{ closeSheet(); tab='more'; sub='buy'; render(); await new Promise(r=>setTimeout(r,250)); const b=document.createElement('button'); b.dataset.act='buyNew'; b.hidden=true; document.body.appendChild(b); b.click(); b.remove(); await new Promise(r=>setTimeout(r,200)); const set=(id,v)=>{ const e=document.querySelector('#'+id); if(e) e.value=v }; set('bnName',o.name); set('bnCost',o.cost); set('bnPrice',o.price); set('bnQty',o.qty); window.__t=[]; const g=document.createElement('button'); g.dataset.act='buyNewGo'; g.hidden=true; document.body.appendChild(g); g.click(); g.remove(); await new Promise(r=>setTimeout(r,500)); return true }"""
VIEW="(nm)=>{ const its=S.items.filter(i=>i.name===nm); return {n:its.length,qty:its[0]&&its[0].qty,cost:its[0]&&its[0].cost,price:its[0]&&its[0].price,np:S.purchases.filter(p=>p.name===nm).length,last:S.purchases.filter(p=>p.name===nm).slice(-1).map(p=>[p.qty,p.cost,p.total])[0],toasts:window.__t||[]} }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode='main'):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.suppliers.push({id:778,name:'مورد تجريبي',phone:'',ledger:[]}); save() }")
        pg.evaluate(SETUP,mode); pg.evaluate("()=>{ window.__t=[]; const _t=toast; toast=function(x){ window.__t.push(String(x)); return _t.apply(this,arguments) } }"); return pg
    # 1) الأساسي: منتج جديد
    pg=page(); n0=pg.evaluate("()=>S.items.length"); a=pg.evaluate("()=>JSON.stringify(S.items.map(i=>[i.id,i.qty]))"); ok0=pg.evaluate(OPEN,{'name':'منتج جديد تجربة','cost':'3','price':'5','qty':'12'}); v=pg.evaluate(VIEW,'منتج جديد تجربة')
    ok('الأساسي: انعمل الصنف مرة وحدة بسعر الشراء والبيع، والكمية 12 بالمخزون، ومشتريات وحدة',v['n']==1 and v['qty']==12 and v['cost']==3 and v['price']==5 and v['np']==1 and v['last'][0]==12 and pg.evaluate("()=>S.items.length")==n0+1,v)
    ok('باقي الأصناف ما انلمست',pg.evaluate("()=>JSON.stringify(S.items.filter(i=>i.name!=='منتج جديد تجربة').map(i=>[i.id,i.qty]))")==a)
    ok('انكتب بسجل العمليات',pg.evaluate("()=>S.audit.some(a=>/إضافة صنف منتج جديد تجربة/.test(a.what))"))
    # 2) نفس الاسم موجود: ما بينكرر
    ex=pg.evaluate("()=>S.items[0].name"); q0=pg.evaluate("()=>S.items[0].qty"); n1=pg.evaluate("()=>S.items.length"); pg.evaluate(OPEN,{'name':ex,'cost':'2','price':'4','qty':'5'})
    ok('اسم موجود: ما انعمل صنف مكرر، وانضافت الكمية للموجود',pg.evaluate("()=>S.items.length")==n1 and pg.evaluate("()=>S.items[0].qty")==q0+5,(q0,pg.evaluate("()=>S.items[0].qty")))
    # 3) تحقق من الحقول
    pg.evaluate(OPEN,{'name':'ناقص','cost':'','price':'5','qty':'3'}); ok('بدون سعر شراء: ما بينعمل شي',pg.evaluate("()=>S.items.filter(i=>i.name==='ناقص').length")==0 and any('سعر الشراء' in t for t in pg.evaluate("()=>window.__t||[]")))
    pg.close()
    # 4) جهاز تابع: عمليتين (صنف + شراء)، والأساسي بيطبّقهم مرة وحدة
    pg=page('seller'); pg.evaluate(OPEN,{'name':'منتج جديد تجربة','cost':'3','price':'5','qty':'12'}); calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>[o.k,o.t||''])"); v=pg.evaluate(VIEW,'منتج جديد تجربة'); opj=pg.evaluate("()=>JSON.stringify(OPQ)")
    ok('جهاز تابع: بدون استلام دور، وعمليتين (صنف + شراء)، وبان فوراً',('/main' not in calls) and ['item',''] in ops and ['rec','buy'] in ops and v['n']==1 and v['qty']==12,(calls,ops,v)); pg.close()
    pg=page(); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj); v=pg.evaluate(VIEW,'منتج جديد تجربة')
    ok('الأساسي: انطبقوا مرة وحدة (حتى لو وصلوا مرتين): صنف وحد، كمية 12، مشتريات وحدة',v['n']==1 and v['qty']==12 and v['np']==1,v); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
