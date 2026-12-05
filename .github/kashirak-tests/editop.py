# تعديل فاتورة من أي جهاز: بتنبعت كعملية بدون استلام دور، والأساسي بيطبّقها مرة وحدة بنفس حساب التعديل المباشر بالضبط (مخزون، مبلغ، دين)، وبتنتخطى بأمان لو المخزون ما بيكفي، وما بيتأثر باقي الفواتير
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
MKSALE="""(k)=>{ const it=S.items[0]; const pays=k==='debt'?{cash:0,app:0,debt:it.price*3}:{cash:it.price*3,app:0,debt:0}; opSale({id:'ED'+k,k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',3)],disc:0,fee:0,total:it.price*3,cost:it.cost*3,pays,dName:k==='debt'?'زبون تجريبي':''}); const ns=S.sales.find(x=>x.op==='ED'+k)||S.sales[S.sales.length-1]; ns.ts=1796100000000; save(); return ns.id }"""
SNAP="(sid)=>({others:JSON.stringify(S.items.filter(i=>i.id!==S.items[0].id).map(i=>[i.id,i.qty])),osales:JSON.stringify(S.sales.filter(s=>s.id!==sid).map(s=>[s.id,s.total,JSON.stringify(s.pays)])),cust:JSON.stringify(S.customers.filter(c=>c.id!==777).map(c=>[c.id,c.ledger.length]))})"
VIEW="(sid)=>{ const s=S.sales.find(x=>x.id===sid), it=S.items[0], c=S.customers.find(x=>x.id===777); return {q:it.qty,cnt:s.lines.map(l=>l.count),total:s.total,pays:JSON.stringify(s.pays),cost:s.cost,led:c.ledger.map(e=>[e.amt,e.note]),aud:S.audit.filter(a=>/تعديل فاتورة/.test(a.what)).map(a=>a.what)} }"
GO="""async(o)=>{ closeSheet(); const b=document.createElement('button'); b.dataset.act='edInv'; b.dataset.id=String(o.sid); b.hidden=true; document.body.appendChild(b); b.click(); b.remove(); await new Promise(r=>setTimeout(r,250));
  if(typeof EDV==='undefined'||!EDV) return false; for(let i=0;i<Math.abs(o.d);i++){ const q=document.createElement('button'); q.dataset.act='edInvQ'; q.dataset.k='0'; q.dataset.v=o.d>0?'1':'-1'; document.body.appendChild(q); q.click(); q.remove() }
  const g=document.createElement('button'); g.dataset.act='edInvSave'; document.body.appendChild(g); g.click(); g.remove(); return true }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode,kind='cash'):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.customers.push({id:777,name:'زبون تجريبي',phone:'0599',ledger:[]}); save() }")
        sid=pg.evaluate(MKSALE,kind); pg.evaluate(SETUP,mode); return pg,sid
    def align(pg,opj): pg.evaluate("(j)=>{ const o=JSON.parse(j)[0]; S.sales.find(x=>x.id===o.sid).ts=o.sts }",opj)
    for kind,d,tag in (('cash',2,'نقدي، زيادة صنفين'),('debt',2,'دين، زيادة صنفين'),('debt',-1,'دين، نقص صنف')):
        pg,sid=page('seller',kind); s0=pg.evaluate(SNAP,sid); v0=pg.evaluate(VIEW,sid); got=pg.evaluate(GO,{'sid':sid,'d':d}); pg.wait_for_timeout(700)
        calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t}))"); v=pg.evaluate(VIEW,sid)
        ok(f'[{tag}] محرّر الفاتورة بيشتغل على الجهاز التابع',got)
        ok(f'[{tag}] ما طلب استلام الدور','/main' not in calls,calls)
        ok(f'[{tag}] انبعتت عملية تعديل وحدة',len(ops)==1 and ops[0]['t']=='edinv',ops)
        ok(f'[{tag}] بان فوراً: الكمية والمخزون والمبلغ',v['cnt']==[3+d] and v['q']==v0['q']-d and v['total']!=v0['total'],(v0,v))
        s1=pg.evaluate(SNAP,sid); ok(f'[{tag}] باقي الفواتير والأصناف والزبائن ما انلمسوا',s1==s0)
        opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
        pg,sid=page('main',kind); align(pg,opj); v0=pg.evaluate(VIEW,sid)
        pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj); vm=pg.evaluate(VIEW,sid)
        ok(f'[{tag}] الأساسي: انطبق مرة وحدة (حتى لو وصلت مرتين)',vm['cnt']==[3+d] and vm['q']==v0['q']-d and len(vm['aud'])==len(v0['aud'])+1,(v0,vm)); pg.close()
        pg,sid=page('main',kind); pg.evaluate(GO,{'sid':sid,'d':d}); pg.wait_for_timeout(700); vd=pg.evaluate(VIEW,sid)
        ok(f'[{tag}] الأساسي مباشرة: نفس نتيجة العملية بالضبط (كميات، مخزون، مبلغ، دفع، دين، تكلفة)',vd['cnt']==vm['cnt'] and vd['q']==vm['q'] and vd['total']==vm['total'] and vd['pays']==vm['pays'] and vd['cost']==vm['cost'] and vd['led']==vm['led'] and pg.evaluate("()=>OPQ.length")==0,(vd,vm)); pg.close()
    # المخزون ما بيكفي عند الأساسي: بتنتخطى بأمان وبتتسجّل
    pg,sid=page('seller'); pg.evaluate(GO,{'sid':sid,'d':2}); pg.wait_for_timeout(500); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg,sid=page('main'); align(pg,opj); pg.evaluate("()=>{ S.items[0].qty=0 }"); v0=pg.evaluate(VIEW,sid); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(o)) }",opj); vm=pg.evaluate(VIEW,sid)
    ok('المخزون ما بيكفي عند الأساسي: ما انعدّلت الفاتورة وما تغيّر شي، وانكتب بالسجل',vm['cnt']==v0['cnt'] and vm['q']==0 and vm['total']==v0['total'] and any('ما انطبق' in a for a in vm['aud']),vm); pg.close()
    # فاتورة فيها إرجاع: بتنرفض من الشاشة
    pg,sid=page('seller'); pg.evaluate("(sid)=>{ S.sales.find(x=>x.id===sid).ret={0:1}; BASE=JSON.stringify(S) }",sid); pg.evaluate(GO,{'sid':sid,'d':1}); pg.wait_for_timeout(400)
    ok('فاتورة فيها إرجاع: ما انبعتت عملية',pg.evaluate("()=>OPQ.length")==0); pg.close()
    pg,sid=page('seller'); r=pg.evaluate("()=>({e:SELLER_NO.has('edInvSave'),a:SELLER_NO.has('edInv'),s:SELLER_NO.has('staffNew'),w:SELLER_NO.has('wipe')})")
    ok('تعديل الفاتورة مفتوح، والباقي (دفع مسبق للمورد، مسح البيانات) لسا مقفل',not r['e'] and not r['a'] and r['s'] and r['w'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
