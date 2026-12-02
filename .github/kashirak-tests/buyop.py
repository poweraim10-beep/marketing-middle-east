# شراء بضاعة من أي جهاز: بتنبعت كعملية بدون استلام دور، والأساسي بيطبّقها مرة وحدة بنفس حساب الشراء المباشر بالضبط (المتوسط المرجّح للتكلفة، الكمية، الأسعار، دين المورد)، وما بيتأثر باقي الأصناف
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
SNAP="()=>({others:JSON.stringify(S.items.filter(i=>i.id!==S.items[0].id).map(i=>[i.id,i.qty,i.cost,i.price])),sales:S.sales.length,cust:JSON.stringify(S.customers.map(c=>[c.id,c.ledger.length])),supo:JSON.stringify(S.suppliers.filter(c=>c.id!==778).map(c=>[c.id,c.ledger.length]))})"
VIEW="()=>{ const it=S.items[0], sp=S.suppliers.find(x=>x.id===778); return {q:it.qty,cost:it.cost,price:it.price,pw:it.priceW||0,np:S.purchases.length,last:S.purchases[S.purchases.length-1]&&[S.purchases[S.purchases.length-1].qty,S.purchases[S.purchases.length-1].cost,S.purchases[S.purchases.length-1].total,S.purchases[S.purchases.length-1].paid,S.purchases[S.purchases.length-1].supId],led:sp.ledger.map(e=>[e.amt,e.note]),sitems:JSON.stringify(sp.items||[]),aud:S.audit.filter(a=>/تغيير سعر/.test(a.what)).length} }"
GO="""async(o)=>{ closeSheet(); tab='more'; sub='buy'; render(); await new Promise(r=>setTimeout(r,250)); const set=(id,v)=>{ const e=document.querySelector('#'+id); if(e){ e.value=v; e.dispatchEvent(new Event('change',{bubbles:true})) } };
  set('pItem',String(S.items[0].id)); set('pSup',o.sup?'778':''); set('pUnit','piece'); set('pQty',o.qty); set('pCost',o.cost); set('pPaid',o.paid);
  if(o.chg){ const c=document.querySelector('#pChg'); if(c){ c.checked=true; c.dispatchEvent(new Event('change',{bubbles:true})) } set('pPrice',o.np); }
  const g=document.createElement('button'); g.dataset.act='addBuy'; g.hidden=true; document.body.appendChild(g); g.click(); g.remove(); return !!document.querySelector('#pQty') }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.customers.push({id:777,name:'زبون تجريبي',phone:'0599',ledger:[]}); S.suppliers.push({id:778,name:'مورد تجريبي',phone:'',ledger:[]}); save() }")
        pg.evaluate(SETUP,mode); return pg
    CASES=[({'qty':'10','cost':'3','paid':'cash','sup':0},'نقدًا'),({'qty':'6','cost':'4','paid':'credit','sup':1},'على حساب المورد'),({'qty':'5','cost':'7','paid':'cash','sup':1,'chg':1,'np':'25'},'مع تغيير سعر البيع')]
    for o,tag in CASES:
        pg=page('seller'); s0=pg.evaluate(SNAP); v0=pg.evaluate(VIEW); has=pg.evaluate(GO,o); pg.wait_for_timeout(700)
        calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t,qty:o.qty,paid:o.paid}))"); v=pg.evaluate(VIEW)
        ok(f'[{tag}] شاشة الشراء موجودة',has)
        ok(f'[{tag}] ما طلب استلام الدور','/main' not in calls,calls)
        ok(f'[{tag}] انبعتت عملية شراء وحدة',len(ops)==1 and ops[0]['t']=='buy' and ops[0]['qty']==float(o['qty']),ops)
        ok(f'[{tag}] بان فوراً: المخزون زاد والمشتريات +1',v['q']==v0['q']+float(o['qty']) and v['np']==v0['np']+1,(v0,v))
        s1=pg.evaluate(SNAP); ok(f'[{tag}] باقي الأصناف والفواتير والزبائن والموردين ما انلمسوا',s1==s0)
        opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
        pg=page('main'); v0=pg.evaluate(VIEW); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj); vm=pg.evaluate(VIEW)
        ok(f'[{tag}] الأساسي: انطبق مرة وحدة (حتى لو وصلت مرتين)',vm['np']==v0['np']+1 and vm['q']==v0['q']+float(o['qty']),(v0,vm)); pg.close()
        pg=page('main'); pg.evaluate(GO,o); pg.wait_for_timeout(700); vd=pg.evaluate(VIEW)
        ok(f'[{tag}] الأساسي مباشرة: نفس نتيجة العملية بالضبط (كمية، تكلفة، سعر، مشتريات، دين المورد)',vd['q']==vm['q'] and vd['cost']==vm['cost'] and vd['price']==vm['price'] and vd['last']==vm['last'] and vd['led']==vm['led'] and vd['sitems']==vm['sitems'] and vd['aud']==vm['aud'] and pg.evaluate("()=>OPQ.length")==0,(vd,vm)); pg.close()
    pg=page('seller'); pg.evaluate("()=>{ PHOTO.data='data:image/png;base64,AAAA'; PHOTO.id='' }"); pg.evaluate(GO,{'qty':'2','cost':'3','paid':'cash','sup':0}); pg.wait_for_timeout(800)
    ok('شراء معه صورة: بيحوّل الدور (مش عملية)',('/main' in pg.evaluate("()=>window.__api.map(x=>x[0])")) and pg.evaluate("()=>OPQ.filter(o=>o.t==='buy').length")==0,pg.evaluate("()=>window.__api.map(x=>x[0])")); pg.close()
    pg=page('seller'); r=pg.evaluate("()=>({b:SELLER_NO.has('addBuy'),e:SELLER_NO.has('edInv'),s:SELLER_NO.has('supPre')})")
    ok('الشراء مفتوح، وتعديل الفاتورة لسا مقفل',not r['b'] and r['e'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
