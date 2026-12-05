# شحن رصيد مسبق من أي جهاز: بتنبعت كعملية بدون استلام دور، والأساسي بيطبّقها مرة وحدة، وما بيتأثر المخزون ولا الفواتير ولا زبائن ثانيين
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
OPEN="""async(o)=>{ closeSheet(); A.party({kind:'customers',id:777}); await new Promise(r=>setTimeout(r,250)); const a=document.querySelector('#topAmt'); if(!a) return false; a.value=o.amt; const d=document.querySelector('#topDet'); if(d) d.value=o.det||''; const g=document.createElement('button'); g.dataset.act='topUp'; g.dataset.id='777'; document.body.appendChild(g); g.click(); g.remove(); return true }"""
LED="()=>S.customers.find(c=>c.id===777).ledger.map(e=>[e.amt,e.note,e.det||''])"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode); return pg
    pg=page('seller'); s0=pg.evaluate(SNAP); found=pg.evaluate(OPEN,{'amt':'50','det':'تحويل'}); pg.wait_for_timeout(600)
    ok('حقل الشحن موجود بالشاشة',found)
    calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t,coll:o.coll}))")
    ok('جهاز تابع: ما طلب استلام الدور','/main' not in calls,calls)
    ok('انبعتت عمليتين (رصيد + سجل)',len(ops)==2 and ops[0]['t']=='led' and ops[1]['coll']=='audit',ops)
    ok('الرصيد بان فوراً: قيد -50 بنفس النص والتفاصيل',pg.evaluate(LED)==[[-50,'شحن رصيد مسبق','تحويل']],pg.evaluate(LED))
    ok('المخزون والفواتير وباقي الزبائن ما انلمسوا',pg.evaluate(SNAP)==s0); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(o)); JSON.parse(j).forEach(o=>applyOp(o)) }",opj)
    ok('الأساسي: انطبق مرة وحدة (حتى لو العملية وصلت مرتين)',pg.evaluate(LED)==[[-50,'شحن رصيد مسبق','تحويل']],pg.evaluate(LED)); pg.close()
    pg=page('main'); pg.evaluate(OPEN,{'amt':'50','det':'تحويل'}); pg.wait_for_timeout(500)
    ok('الأساسي مباشرة: نفس النتيجة بدون عمليات',pg.evaluate(LED)==[[-50,'شحن رصيد مسبق','تحويل']] and pg.evaluate("()=>OPQ.length")==0); pg.close()
    pg=page('seller'); pg.evaluate(OPEN,{'amt':'','det':''}); pg.wait_for_timeout(300)
    ok('بدون مبلغ: ما بتنبعت عملية',pg.evaluate("()=>OPQ.length")==0 and pg.evaluate(LED)==[]); pg.close()
    pg=page('seller'); r=pg.evaluate("()=>({t:SELLER_NO.has('topUp'),r:SELLER_NO.has('redeem'),d:SELLER_NO.has('staffNew')})")
    ok('topUp مفتوحة، والباقي (استبدال نقاط، مسح البيانات) لسا مقفل',r['t'] is False and r['r'] and r['d'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
