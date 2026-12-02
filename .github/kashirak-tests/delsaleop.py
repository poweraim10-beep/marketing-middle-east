# حذف فاتورة من أي جهاز: بتنبعت كعملية بدون استلام دور، والأساسي بيطبّقها مرة وحدة بنفس حساب الحذف المباشر بالضبط (مخزون، دين، سلة المحذوفات)، وما بيتأثر باقي الفواتير والأصناف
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
MKSALE="""(k)=>{ const it=S.items[0]; const pays=k==='debt'?{cash:0,app:0,debt:it.price*3}:{cash:it.price*3,app:0,debt:0}; opSale({id:'DS'+k,k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',3)],disc:0,fee:0,total:it.price*3,cost:it.cost*3,pays,dName:k==='debt'?'زبون تجريبي':''}); const ns=S.sales.find(x=>x.op==='DS'+k)||S.sales[S.sales.length-1]; ns.ts=1796100000000; save(); return ns.id }"""
SNAP="(sid)=>({items:JSON.stringify(S.items.map(i=>[i.id,i.qty])),others:JSON.stringify(S.sales.filter(s=>s.id!==sid).map(s=>[s.id,s.total,JSON.stringify(s.pays)])),cust:JSON.stringify(S.customers.filter(c=>c.id!==777).map(c=>[c.id,c.ledger.length]))})"
VIEW="(sid)=>{ const it=S.items[0], c=S.customers.find(x=>x.id===777); return {q:it.qty,has:S.sales.some(x=>x.id===sid),nsales:S.sales.length,led:c.ledger.map(e=>[e.amt,e.note]),trash:(S.trash||[]).filter(t=>t.k==='sale').length,aud:S.audit.filter(a=>/حذف فاتورة/.test(a.what)).length} }"
GO="""async(o)=>{ closeSheet(); const b=document.createElement('button'); b.dataset.act='delSaleAsk'; b.dataset.id=String(o.sid); b.hidden=true; document.body.appendChild(b); b.click(); b.remove(); await new Promise(r=>setTimeout(r,250));
  const g=document.querySelector('[data-act=delSale]'); if(!g) return false; g.click(); return true }"""
PRER="""async([sid,q])=>{ const s=S.sales.find(x=>x.id===sid); const sub=s.lines.reduce((a,l)=>a+l.price*l.count,0)||1, k=(s.total-(s.fee||0))/sub; const l=s.lines[0], per=l.baseQty/l.count; s.ret={0:q}; const it=S.items[0]; it.qty=r3(it.qty+per*q); S.returns.push({id:Date.now(),ts:Date.now(),saleId:s.id,lines:[{name:l.name,itemId:l.itemId,count:q,baseQty:r3(per*q),amount:r2(l.price*q*k),cost:r2(l.cost*per*q)}],amount:r2(l.price*q*k),cost:r2(l.cost*per*q),method:'cash'}); s.returns=[r2(l.price*q*k)]; save() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode,kind='cash',preret=0):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.customers.push({id:777,name:'زبون تجريبي',phone:'0599',ledger:[]}); save() }")
        sid=pg.evaluate(MKSALE,kind)
        if preret: pg.evaluate(PRER,[sid,preret])
        pg.evaluate(SETUP,mode); return pg,sid
    def align(pg,opj): pg.evaluate("(j)=>{ const o=JSON.parse(j)[0]; S.sales.find(x=>x.id===o.sid).ts=o.sts }",opj)
    for kind,pre,tag in (('cash',0,'نقدي'),('debt',0,'دين'),('debt',1,'دين + إرجاع جزئي قبل')):
        pg,sid=page('seller',kind,pre); s0=pg.evaluate(SNAP,sid); v0=pg.evaluate(VIEW,sid); got=pg.evaluate(GO,{'sid':sid}); pg.wait_for_timeout(600)
        calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t}))"); v=pg.evaluate(VIEW,sid)
        ok(f'[{tag}] شاشة الحذف بتفتح من الجهاز التابع',got)
        ok(f'[{tag}] ما طلب استلام الدور','/main' not in calls,calls)
        ok(f'[{tag}] انبعتت عملية حذف وحدة',len(ops)==1 and ops[0]['t']=='delsale',ops)
        ok(f'[{tag}] بان فوراً: الفاتورة انحذفت، المخزون رجع، والسلة فيها نسخة',(not v['has']) and v['nsales']==v0['nsales']-1 and v['trash']==v0['trash']+1,(v0,v))
        s1=pg.evaluate(SNAP,sid); ok(f'[{tag}] باقي الفواتير وزبائن ثانيين ما انلمسوا',s1['others']==s0['others'] and s1['cust']==s0['cust'])
        opj=pg.evaluate("()=>JSON.stringify(OPQ)"); vs=v; pg.close()
        pg,sid=page('main',kind,pre); align(pg,opj); v0=pg.evaluate(VIEW,sid)
        pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj); vm=pg.evaluate(VIEW,sid)
        ok(f'[{tag}] الأساسي: انطبق مرة وحدة (حتى لو وصلت مرتين)',(not vm['has']) and vm['nsales']==v0['nsales']-1 and vm['trash']==v0['trash']+1 and vm['aud']==v0['aud']+1,(v0,vm)); pg.close()
        pg,sid=page('main',kind,pre); pg.evaluate(GO,{'sid':sid}); pg.wait_for_timeout(600); vd=pg.evaluate(VIEW,sid)
        ok(f'[{tag}] الأساسي مباشرة: نفس نتيجة العملية بالضبط (مخزون، دين، سلة، سجل)',vd['q']==vm['q'] and vd['led']==vm['led'] and vd['trash']==vm['trash'] and vd['nsales']==vm['nsales'] and pg.evaluate("()=>OPQ.length")==0,(vd,vm)); pg.close()
    # فاتورة فيها إضافات: ما بتنحذف
    pg,sid=page('seller'); pg.evaluate("(sid)=>{ S.sales.find(x=>x.id===sid).adds=[999]; BASE=JSON.stringify(S) }",sid); pg.evaluate(GO,{'sid':sid}); pg.wait_for_timeout(400)
    ok('فاتورة فيها إضافات: ما انبعتت عملية',pg.evaluate("()=>OPQ.length")==0); pg.close()
    pg,sid=page('seller'); r=pg.evaluate("()=>({a:SELLER_NO.has('delSale'),b:SELLER_NO.has('delSaleAsk'),e:SELLER_NO.has('supPre'),f:SELLER_NO.has('wipe')})")
    ok('حذف الفاتورة مفتوح، ودفع المورد المسبق ومسح البيانات لسا مقفلين',not r['a'] and not r['b'] and r['e'] and r['f'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
