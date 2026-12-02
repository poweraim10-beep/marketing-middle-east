# إرجاع أصناف من أي جهاز: بتنبعت كعملية بدون استلام دور، والأساسي بيطبّقها مرة وحدة بنفس حساب الإرجاع المباشر بالضبط (مخزون، مبلغ، دين)، والكمية ما بتزيد عن الباقي، وما بيتأثر باقي المخزون والفواتير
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
MKSALE="""(k)=>{ const it=S.items[0]; const pays=k==='debt'?{cash:0,app:0,debt:it.price*3}:{cash:it.price*3,app:0,debt:0}; opSale({id:'RT'+k,k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',3)],disc:0,fee:0,total:it.price*3,cost:it.cost*3,pays,dName:k==='debt'?'زبون تجريبي':''}); const ns=S.sales.find(x=>x.op==='RT'+k)||S.sales[S.sales.length-1]; ns.ts=1796100000000; save(); return ns.id }"""
SNAP="(sid)=>({items:JSON.stringify(S.items.map(i=>[i.id,i.qty])),sales:S.sales.length,others:JSON.stringify(S.sales.filter(s=>s.id!==sid).map(s=>[s.id,s.total,JSON.stringify(s.pays),JSON.stringify(s.ret||{})])),cust:JSON.stringify(S.customers.filter(c=>c.id!==777).map(c=>[c.id,c.ledger.length]))})"
VIEW="(sid)=>{ const s=S.sales.find(x=>x.id===sid), it=S.items[0], c=S.customers.find(x=>x.id===777); return {q:it.qty,ret:s.ret||{},nret:S.returns.length,amt:S.returns[0]&&S.returns[0].amount,method:S.returns[0]&&S.returns[0].method,led:c.ledger.map(e=>e.amt),aud:S.audit.filter(a=>/إرجاع/.test(a.what)).length} }"
GO="""async(o)=>{ closeSheet(); const b=document.createElement('button'); b.dataset.act='retAsk'; b.dataset.id=String(o.sid); b.hidden=true; document.body.appendChild(b); b.click(); b.remove(); await new Promise(r=>setTimeout(r,250));
  const inp=document.querySelector('.retq'); if(!inp) return false; inp.value=o.q; const m=document.querySelector('#retM'); if(m&&o.m) m.value=o.m; const g=document.createElement('button'); g.dataset.act='doReturn'; g.dataset.id=String(o.sid); document.body.appendChild(g); g.click(); g.remove(); return true }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode,kind='cash'):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.customers.push({id:777,name:'زبون تجريبي',phone:'0599',ledger:[]}); save() }")
        sid=pg.evaluate(MKSALE,kind); pg.evaluate(SETUP,mode); return pg,sid
    def align(pg,opj): pg.evaluate("(j)=>{ const o=JSON.parse(j)[0]; S.sales.find(x=>x.id===o.sid).ts=o.sts }",opj)
    for kind in ('cash','debt'):
        tag='على الدين' if kind=='debt' else 'نقدًا'
        pg,sid=page('seller',kind); s0=pg.evaluate(SNAP,sid); v0=pg.evaluate(VIEW,sid); ok2=pg.evaluate(GO,{'sid':sid,'q':'2','m':kind}); pg.wait_for_timeout(600)
        calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t,items:o.items,method:o.method}))"); v=pg.evaluate(VIEW,sid)
        ok(f'[{tag}] شاشة الإرجاع بتفتح من الجهاز التابع',ok2)
        ok(f'[{tag}] ما طلب استلام الدور','/main' not in calls,calls)
        ok(f'[{tag}] انبعتت عملية وحدة بالكمية والطريقة',len(ops)==1 and ops[0]['t']=='ret' and ops[0]['items']==[[0,2]] and ops[0]['method']==kind,ops)
        ok(f'[{tag}] بان فوراً: المخزون +2، والمرتجع 1، والمبلغ مضبوط',v['q']==v0['q']+2 and v['nret']==1 and v['ret']=={'0':2} and v['amt']>0,(v0,v))
        s1=pg.evaluate(SNAP,sid); ok(f'[{tag}] باقي الأصناف والفواتير والزبائن ما انلمسوا',s1['others']==s0['others'] and s1['cust']==s0['cust'] and s1['sales']==s0['sales'])
        opj=pg.evaluate("()=>JSON.stringify(OPQ)"); vs=v; pg.close()
        pg,sid=page('main',kind); align(pg,opj); q0=pg.evaluate(VIEW,sid)['q']
        pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj); vm=pg.evaluate(VIEW,sid)
        ok(f'[{tag}] الأساسي: انطبق مرة وحدة (حتى لو العملية وصلت مرتين): المخزون +2 والمرتجع 1',vm['q']==q0+2 and vm['nret']==1 and vm['ret']=={'0':2} and vm['aud']==1,(q0,vm))
        if kind=='debt': ok(f'[{tag}] الدين انخفض بقيمة المرتجع مرة وحدة',len(vm['led'])==2 and abs(vm['led'][-1]+vm['amt'])<1e-9,vm)
        pg.close()
        # مباشر عند الأساسي: نفس النتيجة بالضبط
        pg,sid=page('main',kind); q0=pg.evaluate(VIEW,sid)['q']; pg.evaluate(GO,{'sid':sid,'q':'2','m':kind}); pg.wait_for_timeout(600); vd=pg.evaluate(VIEW,sid)
        ok(f'[{tag}] الأساسي مباشرة: نفس نتيجة العملية بالضبط (مخزون، مبلغ، طريقة، دين)',vd['q']==vm['q'] and vd['amt']==vm['amt'] and vd['method']==vm['method'] and vd['led']==vm['led'] and vd['ret']==vm['ret'] and pg.evaluate("()=>OPQ.length")==0,(vd,vm)); pg.close()
    # الكمية ما بتزيد عن الباقي: عمليتين كل وحدة 2 من أصل 3
    pg,sid=page('seller'); pg.evaluate(GO,{'sid':sid,'q':'2'}); pg.wait_for_timeout(400); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg,sid=page('main'); align(pg,opj); q0=pg.evaluate(VIEW,sid)['q']
    pg.evaluate("(j)=>{ const o=JSON.parse(j)[0]; applyOp(JSON.parse(JSON.stringify(o))); const o2=Object.assign({},o,{id:'second-op',ts:o.ts+5}); applyOp(o2) }",opj); v=pg.evaluate(VIEW,sid)
    ok('عمليتين مختلفتين كل وحدة 2 من أصل 3: بينقص الثانية لحد الباقي (1) بس، والمخزون +3 مش +4',v['ret']=={'0':3} and v['q']==q0+3,(q0,v)); pg.close()
    pg,sid=page('seller'); r=pg.evaluate("()=>({a:SELLER_NO.has('retAsk'),b:SELLER_NO.has('doReturn'),d:SELLER_NO.has('supPre'),f:SELLER_NO.has('wipe')})")
    ok('الإرجاع مفتوح، ودفع المورد المسبق ومسح البيانات لسا مقفلين',not r['a'] and not r['b'] and r['d'] and r['f'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
