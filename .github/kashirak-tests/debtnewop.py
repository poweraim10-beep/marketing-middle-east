# «دين جديد» من شاشة الديون على أي جهاز: بتنبعت كعملية بدون استلام دور، والأساسي بيطبّقها مرة وحدة، بدون زبون مكرر، وما بيتأثر المخزون ولا الفواتير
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
SNAP="()=>({items:JSON.stringify(S.items.map(i=>[i.id,i.qty])),sales:S.sales.length,others:JSON.stringify(S.customers.filter(c=>c.id!==777).map(c=>[c.id,c.ledger.length]))})"
OPEN="""async(o)=>{ closeSheet(); const b=document.createElement('button'); b.dataset.act='debtNew'; if(o.q) b.dataset.q='1'; document.body.appendChild(b); b.click(); b.remove(); await new Promise(r=>setTimeout(r,250));
  document.querySelector('#dnName').value=o.name; document.querySelector('#dnAmt').value=o.amt; const n=document.querySelector('#dnNote'); if(n) n.value=o.note||''; const g=document.createElement('button'); g.dataset.act='debtNewGo'; document.body.appendChild(g); g.click(); g.remove(); return true }"""
LED="(nm)=>S.customers.filter(c=>c.name===nm).map(c=>c.ledger.map(e=>[e.amt,e.note,!!e.urg]))"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode); return pg
    # 1) جهاز تابع: على زبون موجود
    pg=page('seller'); s0=pg.evaluate(SNAP); pg.evaluate(OPEN,{'name':'زبون تجريبي','amt':'30','note':'دفتر'}); pg.wait_for_timeout(600)
    calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t,coll:o.coll}))"); led=pg.evaluate(LED,'زبون تجريبي')
    ok('جهاز تابع: ما طلب استلام الدور','/main' not in calls,calls)
    ok('انبعتت عمليتين (دين + سجل)',len(ops)==2 and ops[0]['t']=='led' and ops[1]['coll']=='audit',ops)
    ok('الدين بان فوراً على الزبون الموجود 30 ₪ بنفس الملاحظة',led==[[[30,'دين سابق: دفتر',False]]],led)
    s1=pg.evaluate(SNAP); ok('المخزون والفواتير وباقي الزبائن ما انلمسوا',s1==s0,(s0,s1)); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    # 2) الأساسي: مرة وحدة حتى لو وصلت مرتين
    pg=page('main'); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(o)); JSON.parse(j).forEach(o=>applyOp(o)) }",opj)
    ok('الأساسي: الدين انضاف مرة وحدة (حتى لو العملية وصلت مرتين)',pg.evaluate(LED,'زبون تجريبي')==[[[30,'دين سابق: دفتر',False]]],pg.evaluate(LED,'زبون تجريبي')); pg.close()
    # 3) زبون جديد + مستعجل
    pg=page('seller'); pg.evaluate(OPEN,{'name':'ابو دين جديد','amt':'12','note':'','q':1}); pg.wait_for_timeout(500); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); n0=pg.evaluate("()=>S.customers.length"); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(o)); JSON.parse(j).forEach(o=>applyOp(o)) }",opj)
    ok('زبون جديد: انعمل مرة وحدة عند الأساسي ومعه الدين المستعجل',pg.evaluate("()=>S.customers.length")==n0+1 and pg.evaluate(LED,'ابو دين جديد')==[[[12,'دين مستعجل',True]]],pg.evaluate(LED,'ابو دين جديد')); pg.close()
    # 4) الأساسي مباشرة: نفس السلوك القديم
    pg=page('main'); pg.evaluate(OPEN,{'name':'زبون تجريبي','amt':'30','note':'دفتر'}); pg.wait_for_timeout(500)
    ok('الأساسي مباشرة: نفس النتيجة بدون عمليات',pg.evaluate(LED,'زبون تجريبي')==[[[30,'دين سابق: دفتر',False]]] and pg.evaluate("()=>OPQ.length")==0); pg.close()
    # 5) الصلاحيات
    pg=page('seller'); r=pg.evaluate("()=>({a:SELLER_NO.has('debtNew'),g:SELLER_NO.has('debtNewGo'),d:SELLER_NO.has('supPre'),b:SELLER_NO.has('wipe')})")
    ok('debtNew/debtNewGo مفتوحين، ودفع المورد المسبق ومسح البيانات لسا مقفلين',r['a'] is False and r['g'] is False and r['d'] and r['b'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
