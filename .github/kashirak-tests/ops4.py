# إقفال الصندوق، الدفع المسبق للمورد، حذف صنف، حذف حساب زبون: من أي جهاز كعملية (بدون استلام دور)، والأساسي بيطبّقها مرة وحدة بنفس نتيجة الطريق المباشر
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP=open('olddebtop.py',encoding='utf8').read().split('SETUP="""')[1].split('"""')[0]
CLICK="([a,d])=>{ const b=document.createElement('button'); b.dataset.act=a; Object.entries(d||{}).forEach(([k,v])=>b.dataset[k]=String(v)); b.hidden=true; document.body.appendChild(b); b.click(); b.remove() }"
SNAP="()=>({items:JSON.stringify(S.items.map(i=>[i.id,i.name,i.qty])),sales:S.sales.length,cust:JSON.stringify(S.customers.map(c=>[c.id,c.name,c.ledger.length])),sup:JSON.stringify(S.suppliers.map(c=>[c.id,c.name,c.ledger.length])),closes:S.closes.length,trash:(S.trash||[]).length})"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.items=S.items.filter(x=>x.id!==9999); S.items.push({id:9999,name:'صنف للحذف',barcode:'',cost:1,price:2,qty:3,min:0}); save() }")
        pg.evaluate(SETUP,mode); return pg
    def ops(pg): return pg.evaluate("()=>OPQ.map(o=>[o.k,o.t||'',o.coll||''])"), pg.evaluate("()=>window.__api.map(x=>x[0])")
    def apply2(pg,opj): pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj)
    # 1) إقفال الصندوق
    CD="()=>{ document.querySelectorAll('#cnt').forEach(e=>e.remove()); document.body.insertAdjacentHTML('beforeend','<input id=\"cnt\" value=\"1\">'); A.closeDay() }"
    pg=page('seller'); s0=pg.evaluate(SNAP); pg.evaluate(CD); o,c=ops(pg)
    ok('إقفال الصندوق من جهاز تابع: عملية بدون استلام دور',('/main' not in c) and ['rec','closeday',''] in o,(o,c)); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); n0=pg.evaluate("()=>S.closes.length"); apply2(pg,opj); ok('الأساسي: سجل إقفال واحد (حتى لو وصلت مرتين)، ومعه سطر بالسجل لأن في فرق',pg.evaluate("()=>S.closes.length")==n0+1 and pg.evaluate("()=>S.audit.some(a=>/إقفال صندوق بفرق/.test(a.what))"),pg.evaluate("()=>S.closes.slice(-1)")); r1=pg.evaluate("()=>JSON.stringify(S.closes.slice(-1).map(c=>[c.expected,c.counted,c.diff]))"); pg.close()
    pg=page('main'); pg.evaluate(CD); r2=pg.evaluate("()=>JSON.stringify(S.closes.slice(-1).map(c=>[c.expected,c.counted,c.diff]))"); ok('نفس نتيجة الإقفال المباشر (المتوقع، المعدود، الفرق)',r1==r2,(r1,r2)); pg.close()
    # 2) دفع مسبق للمورد
    SP="()=>{ A.party({kind:'suppliers',id:778}) }"
    pg=page('seller'); pg.evaluate(SP); pg.wait_for_timeout(250); has=pg.evaluate("()=>!!document.querySelector('#spAmt')")
    pg.evaluate("()=>{ const a=document.querySelector('#spAmt'); if(a) a.value='40'; const d=document.querySelector('#spDet'); if(d) d.value='تحويل' }"); pg.evaluate(CLICK,['supPre',{'id':778}]); pg.wait_for_timeout(500); o,c=ops(pg); led=pg.evaluate("()=>S.suppliers.find(x=>x.id===778).ledger.map(e=>[e.amt,e.note,e.det||''])")
    ok('دفع مسبق للمورد من جهاز تابع: عملية، بدون استلام دور، وبان فوراً (-40 وتفاصيل)',has and ('/main' not in c) and ['rec','led',''] in o and led==[[-40,'دفع مسبق للمورد','تحويل']],(o,c,led)); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); apply2(pg,opj); l1=pg.evaluate("()=>S.suppliers.find(x=>x.id===778).ledger.map(e=>[e.amt,e.note,e.det||''])"); ok('الأساسي: انطبق مرة وحدة',l1==[[-40,'دفع مسبق للمورد','تحويل']],l1); pg.close()
    pg=page('main'); pg.evaluate(SP); pg.wait_for_timeout(250); pg.evaluate("()=>{ document.querySelector('#spAmt').value='40'; document.querySelector('#spDet').value='تحويل' }"); pg.evaluate(CLICK,['supPre',{'id':778}]); pg.wait_for_timeout(300); l2=pg.evaluate("()=>S.suppliers.find(x=>x.id===778).ledger.map(e=>[e.amt,e.note,e.det||''])"); ok('نفس نتيجة الطريق المباشر',l1==l2,l2); pg.close()
    # 3) حذف صنف
    pg=page('seller'); s0=pg.evaluate(SNAP); pg.evaluate(CLICK,['delItem',{'id':9999}]); pg.wait_for_timeout(400); o,c=ops(pg); gone=pg.evaluate("()=>!S.items.some(i=>i.id===9999)")
    ok('حذف صنف من جهاز تابع: عملية بدون استلام دور، وبان فوراً',('/main' not in c) and ['rec','delitem',''] in o and gone,(o,c)); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); t0=pg.evaluate("()=>(S.trash||[]).length"); n0=pg.evaluate("()=>S.items.length"); apply2(pg,opj)
    ok('الأساسي: الصنف انحذف مرة وحدة وراح للسلة وانكتب بالسجل، وباقي الأصناف ما انلمست',pg.evaluate("()=>S.items.length")==n0-1 and pg.evaluate("()=>(S.trash||[]).length")==t0+1 and pg.evaluate("()=>S.audit.some(a=>/حذف صنف صنف للحذف/.test(a.what))"),(n0,pg.evaluate("()=>S.items.length")))
    st1=pg.evaluate("()=>JSON.stringify([S.items.length,(S.trash||[]).length,S.audit.filter(a=>/حذف صنف صنف للحذف/.test(a.what)).length])"); pg.close()
    pg=page('main'); pg.evaluate(CLICK,['delItem',{'id':9999}]); pg.wait_for_timeout(300); st2=pg.evaluate("()=>JSON.stringify([S.items.length,(S.trash||[]).length,S.audit.filter(a=>/حذف صنف صنف للحذف/.test(a.name||a.what)).length])"); ok('نفس نتيجة الطريق المباشر',st1==st2,(st1,st2)); pg.close()
    # 4) حذف حساب زبون
    pg=page('seller'); pg.evaluate(CLICK,['delParty',{'id':777}]); pg.wait_for_timeout(400); o,c=ops(pg); gone=pg.evaluate("()=>!S.customers.some(x=>x.id===777)")
    ok('حذف حساب زبون من جهاز تابع: عملية بدون استلام دور، وبان فوراً',('/main' not in c) and ['rec','delparty',''] in o and gone,(o,c)); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); n0=pg.evaluate("()=>S.customers.length"); t0=pg.evaluate("()=>(S.trash||[]).length"); apply2(pg,opj)
    tr=pg.evaluate("()=>(S.trash||[]).filter(t=>t.k==='party').slice(-1).map(t=>[t.d.name,t.d.ledger.length])")
    ok('الأساسي: الحساب انحذف مرة وحدة وراح للسلة بدفتره (ترجعه منها)',pg.evaluate("()=>S.customers.length")==n0-1 and pg.evaluate("()=>(S.trash||[]).length")==t0+1 and tr==[['زبون تجريبي',0]],(n0,tr)); pg.close()
    pg=page('seller'); r=pg.evaluate("()=>({a:SELLER_NO.has('closeDay'),b:SELLER_NO.has('supPre'),c:SELLER_NO.has('delItem'),d:SELLER_NO.has('delParty'),e:SELLER_NO.has('wipe'),f:SELLER_NO.has('staffNew')})")
    ok('الأربعة مفتوحين للجهاز التابع، ومسح البيانات وإضافة عامل لسا مقفلين',not r['a'] and not r['b'] and not r['c'] and not r['d'] and r['e'] and r['f'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
