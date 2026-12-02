# إضافة دين قديم من أي جهاز: الجهاز التابع بيبعتها كعملية (بدون ما يستنى استلام الدور)، والأساسي بيطبّقها مرة وحدة بس. واستلام الدور لو فشل: الفورم بيضل مفتوح.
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
OPEN="""async(o)=>{ A.party({kind:o.kind,id:o.id}); await new Promise(r=>setTimeout(r,200)); document.querySelector('#oldAmt').value=o.amt; const n=document.querySelector('#oldNote'); if(n) n.value=o.note||''; return true }"""
LED="([kind,id])=>{ const c=S[kind].find(x=>x.id===id); return {n:c.ledger.length, amt:c.ledger[0]&&c.ledger[0].amt, note:c.ledger[0]&&c.ledger[0].note, bal:balance(c)} }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode); return pg
    # 1) جهاز تابع: عملية بدون طلب دور، والدين بيبين فوراً
    pg=page('seller'); pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'16','note':'25/11'}); pg.evaluate(CLICK,{'kind':'customers','id':777}); pg.wait_for_timeout(500)
    calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t,coll:o.coll,id:o.id,s2:o.s2}))"); led=pg.evaluate(LED,['customers',777])
    ok('جهاز تابع: ما طلب استلام الدور (ما في /main)','/main' not in calls,calls)
    ok('انبعتت عمليتين (دين + سجل) بأرقام فريدة',len(ops)==2 and ops[0]['k']=='rec' and ops[0]['t']=='led' and ops[1]['coll']=='audit' and len({o['id'] for o in ops})==2,ops)
    ok('الدين بان فوراً عند الجهاز التابع (16 ₪ مع الملاحظة)',led['n']==1 and led['amt']==16 and '25/11' in (led['note'] or '') and led['bal']==16,led)
    opjson=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    # 2) الجهاز الأساسي بيطبّق العملية مرة وحدة بس (حتى لو وصلت مرتين)
    pg=page('main'); r=pg.evaluate("(j)=>{ const ops=JSON.parse(j); ops.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); ops.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); const c=S.customers.find(x=>x.id===777); return {n:c.ledger.length,amt:c.ledger[0]&&c.ledger[0].amt,bal:balance(c),aud:S.audit.filter(a=>a.what.includes('إضافة دين سابق')).length} }",opjson)
    ok('الجهاز الأساسي: الدين انضاف مرة وحدة (حتى لو العملية وصلت مرتين) وانكتب بالسجل',r['n']==1 and r['amt']==16 and r['bal']==16 and r['aud']==1,r); pg.close()
    # 3) مورد
    pg=page('seller'); pg.evaluate(OPEN,{'kind':'suppliers','id':778,'amt':'40','note':''}); pg.evaluate(CLICK,{'kind':'suppliers','id':778}); pg.wait_for_timeout(500); led=pg.evaluate(LED,['suppliers',778])
    ok('مورد من جهاز تابع: الدين انضاف',led['n']==1 and led['amt']==40,led); pg.close()
    # 4) مبلغ فاضي
    pg=page('seller'); pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'','note':''}); pg.evaluate(CLICK,{'kind':'customers','id':777}); pg.wait_for_timeout(400)
    ok('بدون مبلغ: ما بتنبعت عملية',pg.evaluate("()=>OPQ.length")==0 and pg.evaluate(LED,['customers',777])['n']==0); pg.close()
    # 5) الجهاز الأساسي: نفس السلوك القديم (مباشر)
    pg=page('main'); pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'16','note':'25/11'}); pg.evaluate(CLICK,{'kind':'customers','id':777}); pg.wait_for_timeout(500); led=pg.evaluate(LED,['customers',777])
    ok('الجهاز الأساسي: الدين بينضاف مباشرة زي قبل',led['n']==1 and led['amt']==16 and pg.evaluate("()=>OPQ.length")==0,led); pg.close()
    # 6) الصلاحيات: addOldDebt ما عاد بدها الأساسي، والباقي لسا
    pg=page('seller'); h=pg.evaluate("()=>({old:SELLER_NO.has('addOldDebt'),delSale:SELLER_NO.has('supPre'),addParty:SELLER_NO.has('delParty'),n:SELLER_NO.size})")
    ok('addOldDebt طلعت من قائمة «بدها الأساسي»، والباقي (دفع المورد المسبق، حذف حساب...) لسا فيها',(not h['old']) and h['delSale'] and h['addParty'],h); pg.close()
    # 7) استلام الدور فشل (الأساسي عنده شغل ما انرفع): بنسأل، والفورم بيضل
    for code in ('dirty','here'):
        pg=page('seller'); pg.evaluate("(c)=>{ window.__mainMode=c; const os=window.setTimeout; window.setTimeout=(f,t,...a)=>os(f,t>=3000?15:t,...a); window.__asked=0 }",code)
        pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'16','note':'25/11'})
        pg.evaluate("()=>{ confirm=()=>{ window.__asked++; return false }; A._hubNext=['addOldDebt',{kind:'customers',id:'777'}]; A.takeHub({}) }"); pg.wait_for_timeout(1800)
        s=pg.evaluate("()=>({asked:window.__asked, form:(document.querySelector('#oldAmt')||{}).value, pending:A._hubNext, force:window.__api.some(x=>x[0]==='/main'&&x[1]&&x[1].force), debt:S.customers.find(x=>x.id===777).ledger.length})")
        ok(f'استلام الدور رفض ({code}) والمستخدم قال «إلغاء»: سؤال واحد، الفورم مكانه (16)، وما صار قوة ولا دين',s['asked']==1 and s['form']=='16' and s['pending'] is None and not s['force'] and s['debt']==0,s); pg.close()
    pg=page('seller'); pg.evaluate("()=>{ window.__mainMode='dirty'; const os=window.setTimeout; window.setTimeout=(f,t,...a)=>os(f,t>=3000?15:t,...a) }")
    pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':'16','note':'25/11'})
    pg.evaluate("()=>{ confirm=()=>true; A._hubNext=['addOldDebt',{kind:'customers',id:'777'}]; A.takeHub({}) }"); pg.wait_for_timeout(2500)
    s=pg.evaluate("()=>({force:window.__api.some(x=>x[0]==='/main'&&x[1]&&x[1].force), main:isMain(), debt:S.customers.find(x=>x.id===777).ledger.length, amt:(S.customers.find(x=>x.id===777).ledger[0]||{}).amt})")
    ok('والمستخدم قال «موافق»: استلم بالقوة وكمّل العملية بنفس المعلومات اللي كتبها (16)',s['force'] and s['main'] and s['debt']==1 and s['amt']==16,s); pg.close()
    pg=page('seller'); pg.evaluate("()=>{ window.__mainMode='dirty'; const os=window.setTimeout; window.setTimeout=(f,t,...a)=>os(f,t>=3000?15:t,...a); A._hubNext=null; A.takeHub({}) }"); pg.wait_for_timeout(1800)
    ok('استلام يدوي (بدون عملية مستنية): لسا بيعرض النافذة القديمة',pg.evaluate("()=>!!document.querySelector('#sheetBox [data-act=takeHub]')")); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
