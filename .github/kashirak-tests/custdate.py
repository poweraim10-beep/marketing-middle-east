# دين سابق بتاريخ سابق: الحقل اختياري (فاضي = زي قبل بالضبط)، والتاريخ بيتسجّل على القيد بس، وما بيتأثر المخزون ولا الفواتير ولا زبائن ثانيين، ويشتغل من الجهاز التابع، ومرفوض لو بالمستقبل
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
CLICK="(o)=>{ const b=document.createElement('button'); b.dataset.act='addOldDebt'; b.dataset.kind=o.kind; b.dataset.id=String(o.id); b.hidden=true; document.body.appendChild(b); b.click(); b.remove() }"
SETUP="""(m)=>{ closeSheet(); LICREADY=false; window.__api=[]; window.__toast=[]; const _t=toast; toast=function(x){ window.__toast.push(String(x)); return _t.apply(this,arguments) };
  S.customers.push({id:777,name:'زبون تجريبي',phone:'0599',ledger:[]}); S.suppliers=S.suppliers||[]; S.suppliers.push({id:778,name:'مورد تجريبي',phone:'',ledger:[]}); S.mode='owner'; save();
  CL={token:'t',main:m==='main'?devInfo().id:'OTHER',multi:true,sellers:m==='main'?[]:[devInfo().id],ver:5,acct:1,phone:'0599',owner:'م'}; BASE=JSON.stringify(S); OPQ=[]; SRVOPS=[];
  api=async(u,o)=>{ window.__api.push([u,(o&&o.body)||null]); if(u==='/ops') return {ok:true,skipped:[]};
    if(u==='/main'){ if(window.__mainMode==='dirty'&&!(o&&o.body&&o.body.force)) throw Object.assign(new Error('x'),{code:'main_dirty',data:{label:'جوال تاني'}}); if(window.__mainMode==='here'&&!(o&&o.body&&o.body.force)) throw Object.assign(new Error('الجهاز الأساسي شغّال'),{code:'main_here'}); return {shop:{main:devInfo().id,sellers:[]}} }
    if(u.startsWith('/state')) return {data:await gz(BASE),shop:{version:6,updated:Date.now(),main:devInfo().id}}; return {ok:true} }; return true }"""
OPEN="""async(o)=>{ A.party({kind:o.kind,id:o.id}); await new Promise(r=>setTimeout(r,200)); document.querySelector('#oldAmt').value=o.amt; const n=document.querySelector('#oldNote'); if(n) n.value=o.note||''; const dd=document.querySelector('#oldDate'); if(dd) dd.value=o.date||''; return !!dd }"""
LED="([kind,id])=>{ const c=S[kind].find(x=>x.id===id); return {n:c.ledger.length, amt:c.ledger[0]&&c.ledger[0].amt, note:c.ledger[0]&&c.ledger[0].note, bal:balance(c)} }"

SNAP="()=>({items:JSON.stringify(S.items.map(i=>[i.id,i.qty])),sales:S.sales.length,other:JSON.stringify(S.customers.filter(c=>c.id!==777).map(c=>[c.id,c.ledger.length])),sup:JSON.stringify(S.suppliers.map(c=>[c.id,c.ledger.length]))})"
DAYS="(n)=>{ const d=new Date(Date.now()-n*864e5); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0') }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode); return pg
    # 1) بدون تاريخ: زي قبل بالضبط
    pg=page('main'); s0=pg.evaluate(SNAP); has=pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'16','note':'x'}); pg.evaluate(CLICK,{'kind':'customers','id':777}); pg.wait_for_timeout(500)
    e=pg.evaluate("()=>{const c=S.customers.find(x=>x.id===777); return {ts:c.ledger[0].ts,note:c.ledger[0].note,n:c.ledger.length,aud:S.audit[S.audit.length-1].what}}")
    ok('الحقل موجود بالشاشة',has)
    ok('بدون تاريخ: القيد باليوم والملاحظة زي قبل والسجل بدون «بتاريخ»',e['n']==1 and abs(e['ts']-pg.evaluate("()=>Date.now()"))<20000 and e['note']=='دين سابق: x' and 'بتاريخ' not in e['aud'],e)
    ok('بدون تاريخ: المخزون والفواتير وباقي الزبائن ما انلمسوا',pg.evaluate(SNAP)==s0,(s0,pg.evaluate(SNAP))); pg.close()
    # 2) بتاريخ قبل 5 أيام
    pg=page('main'); s0=pg.evaluate(SNAP); d5=pg.evaluate(DAYS,5); pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'16','note':'دفتر','date':d5}); pg.evaluate(CLICK,{'kind':'customers','id':777}); pg.wait_for_timeout(500)
    e=pg.evaluate("()=>{const c=S.customers.find(x=>x.id===777); return {day:ymd(c.ledger[0].ts),amt:c.ledger[0].amt,note:c.ledger[0].note,bal:balance(c),aud:S.audit[S.audit.length-1].what}}")
    ok('بتاريخ قبل 5 أيام: القيد بنفس اليوم المختار والمبلغ والملاحظة صح',e['day']==d5 and e['amt']==16 and e['note']=='دين سابق: دفتر' and e['bal']==16,(d5,e))
    ok('السجل بيذكر التاريخ',d5 in e['aud'],e['aud'])
    ok('بتاريخ سابق: المخزون والفواتير وباقي الزبائن والموردين ما انلمسوا',pg.evaluate(SNAP)==s0,(s0,pg.evaluate(SNAP)))
    # قيدين بنفس المبلغ والتاريخ: لازم يكونوا مختلفين بالوقت (عشان مصلّح التكرار ما يعتبرهم نسخ)
    pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'16','note':'دفتر','date':d5}); pg.evaluate(CLICK,{'kind':'customers','id':777}); pg.wait_for_timeout(500)
    ts=pg.evaluate("()=>S.customers.find(x=>x.id===777).ledger.map(e=>e.ts)")
    ok('قيدين بنفس المبلغ والتاريخ: وقتهم مختلف (مش نسخ)',len(ts)==2 and ts[0]!=ts[1],ts); pg.close()
    # 3) تاريخ بالمستقبل: مرفوض
    pg=page('main'); s0=pg.evaluate(SNAP); pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'16','note':'','date':pg.evaluate(DAYS,-3)}); pg.evaluate(CLICK,{'kind':'customers','id':777}); pg.wait_for_timeout(400)
    ok('تاريخ بالمستقبل: ما انضاف شي ورسالة',pg.evaluate("()=>S.customers.find(x=>x.id===777).ledger.length")==0 and any('التاريخ' in t for t in pg.evaluate("()=>window.__toast")),pg.evaluate("()=>window.__toast")); pg.close()
    # 4) جهاز تابع: بتنبعت كعملية بالتاريخ المختار، والأساسي بيطبّقها مرة وحدة
    pg=page('seller'); d9=pg.evaluate(DAYS,9); pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'25','note':'','date':d9}); pg.evaluate(CLICK,{'kind':'customers','id':777}); pg.wait_for_timeout(500)
    ops=pg.evaluate("()=>JSON.stringify(OPQ)"); led=pg.evaluate("()=>S.customers.find(x=>x.id===777).ledger.map(e=>[ymd(e.ts),e.amt])")
    ok('جهاز تابع: بان الدين فوراً بالتاريخ المختار وبدون استلام دور',led==[[d9,25]] and '/main' not in pg.evaluate("()=>window.__api.map(x=>x[0])"),led); pg.close()
    pg=page('main'); r=pg.evaluate("(j)=>{ const ops=JSON.parse(j); ops.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); ops.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); const c=S.customers.find(x=>x.id===777); return c.ledger.map(e=>[ymd(e.ts),e.amt]) }",ops)
    ok('الأساسي: انطبق مرة وحدة (حتى لو وصلت مرتين) بنفس التاريخ',r==[[d9,25]],r); pg.close()
    # 5) مورد
    pg=page('main'); d3=pg.evaluate(DAYS,3); pg.evaluate(OPEN,{'kind':'suppliers','id':778,'amt':'40','note':'','date':d3}); pg.evaluate(CLICK,{'kind':'suppliers','id':778}); pg.wait_for_timeout(500)
    ok('مورد: نفس الشي بتاريخ سابق',pg.evaluate("()=>S.suppliers.find(x=>x.id===778).ledger.map(e=>[ymd(e.ts),e.amt])")==[[d3,40]]); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
