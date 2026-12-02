# تسجيل فاتورة دين من أي جهاز: الجهاز التابع بيبعتها كعملية (بدون استلام دور)، والأساسي بيطبّقها مرة وحدة، والنتيجة نفس النتيجة المباشرة بالضبط، وما بيتأثر المخزون ولا باقي الفواتير والزبائن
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
MKSALE="()=>{ const it=S.items[0]; opSale({id:'SDX1',k:'sale',ts:1796100000000,lines:[lineOf(it,'piece',2)],disc:0,fee:0,total:it.price*2,cost:it.cost*2,pays:{cash:it.price,app:it.price,debt:0}}); save(); return S.sales[S.sales.length-1].id }"
SNAP="(sid)=>({items:JSON.stringify(S.items.map(i=>[i.id,i.qty])),sales:S.sales.length,others:JSON.stringify(S.sales.filter(s=>s.id!==sid).map(s=>[s.id,s.total,JSON.stringify(s.pays)])),cust:JSON.stringify(S.customers.filter(c=>c.id!==777).map(c=>[c.id,c.ledger.length]))})"
VIEW="(sid)=>{ const s=S.sales.find(x=>x.id===sid), c=S.customers.find(x=>x.id===s.custId); return {pays:s.pays,cid:s.custId,cname:c&&c.name,led:c&&c.ledger.filter(e=>e.sid===sid).map(e=>[e.amt,e.note,!!e.noCash]),ncust:S.customers.length} }"
GO="""async(o)=>{ const b=document.createElement('button'); b.dataset.act='saleDebtAsk'; b.dataset.id=String(o.sid); b.hidden=true; document.body.appendChild(b); b.click(); b.remove(); await new Promise(r=>setTimeout(r,250));
  document.querySelector('#sdName').value=o.name; document.querySelector('#sdAmt').value=o.amt; const g=document.createElement('button'); g.dataset.act='saleDebtGo'; g.dataset.id=String(o.sid); g.hidden=true; document.body.appendChild(g); g.click(); g.remove(); return true }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        sid=pg.evaluate(MKSALE); pg.evaluate(SETUP,mode); return pg,sid
    # 1) جهاز تابع: عملية بدون طلب دور، والنتيجة بتبين فوراً
    pg,sid=page('seller'); s0=pg.evaluate(SNAP,sid); pg.evaluate(GO,{'sid':sid,'name':'زبون تجريبي','amt':'7'}); pg.wait_for_timeout(600)
    calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t,a:o.a,sid:o.sid}))"); v=pg.evaluate(VIEW,sid)
    ok('جهاز تابع: ما طلب استلام الدور','/main' not in calls,calls)
    ok('انبعتت عملية وحدة',len(ops)==1 and ops[0]['t']=='sdebt' and ops[0]['a']==7,ops)
    ok('بان الدين فوراً على الزبون الموجود 7 ₪ وانخصم من المدفوع',v['cid']==777 and v['pays']['debt']==7 and v['pays']['cash']+v['pays']['app']>0 and len(v['led'])==1 and v['led'][0][0]==7 and v['led'][0][2] is True,v)
    ok('المخزون والفواتير الثانية وباقي الزبائن ما انلمسوا',pg.evaluate(SNAP,sid)==s0,(s0,pg.evaluate(SNAP,sid)))
    opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    # 2) الأساسي: مرة وحدة حتى لو وصلت مرتين، ونفس نتيجة التسجيل المباشر
    pg,sid=page('main'); s0=pg.evaluate(SNAP,sid)
    pg.evaluate("(j)=>{ const ops=JSON.parse(j); const s=S.sales.find(x=>x.id===ops[0].sid); s.ts=ops[0].sts; ops.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); ops.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj)
    v2=pg.evaluate(VIEW,sid); ok('الأساسي: الدين انضاف مرة وحدة (حتى لو العملية وصلت مرتين)',v2['pays']['debt']==7 and len(v2['led'])==1 and v2['cid']==777,v2); pg.close()
    pg,sid=page('main'); pg.evaluate(GO,{'sid':sid,'name':'زبون تجريبي','amt':'7'}); pg.wait_for_timeout(500); v3=pg.evaluate(VIEW,sid)
    ok('الأساسي: التسجيل المباشر بنفس النتيجة بالضبط (المدفوع، الدين، نص القيد)',v3['pays']==v2['pays'] and v3['led']==v2['led'] and v3['cid']==v2['cid'],(v2,v3)); pg.close()
    # 3) مبلغ أكبر من المدفوع: ما بتنبعت عملية
    pg,sid=page('seller'); pg.evaluate(GO,{'sid':sid,'name':'زبون تجريبي','amt':'99999'}); pg.wait_for_timeout(400)
    ok('مبلغ أكبر من المدفوع: ما انبعتت عملية',pg.evaluate("()=>OPQ.length")==0 and pg.evaluate(VIEW,sid)['pays']['debt']==0); pg.close()
    # 4) زبون جديد: بيتنشأ مرة وحدة عند الأساسي بس
    pg,sid=page('seller'); pg.evaluate(GO,{'sid':sid,'name':'زبون جديد كلياً','amt':'3'}); pg.wait_for_timeout(500); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); n0=pg.evaluate("()=>S.customers.length"); pg.close()
    pg,sid=page('main'); n1=pg.evaluate("()=>S.customers.length"); pg.evaluate("(j)=>{ const ops=JSON.parse(j); S.sales.find(x=>x.id===ops[0].sid).ts=ops[0].sts; JSON.parse(j).forEach(o=>applyOp(o)); JSON.parse(j).forEach(o=>applyOp(o)) }",opj); v=pg.evaluate(VIEW,sid)
    ok('زبون جديد: انعمل مرة وحدة عند الأساسي وعليه الدين',v['ncust']==n1+1 and v['cname']=='زبون جديد كلياً' and v['pays']['debt']==3 and len(v['led'])==1,v); pg.close()
    # 5) الصلاحيات: saleDebtGo ما عاد بدها الأساسي، والباقي لسا
    pg,sid=page('seller'); r=pg.evaluate("()=>({go:SELLER_NO.has('saleDebtGo'),edInv:SELLER_NO.has('edInv'),edInvSave:SELLER_NO.has('edInvSave')})")
    ok('saleDebtGo مفتوحة للجهاز التابع، وتعديل الفواتير لسا مقفلة',r['go'] is False and r['edInv'] and r['edInvSave'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
