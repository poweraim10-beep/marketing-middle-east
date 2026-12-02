# إضافة زبون/مورد من أي جهاز: بتنبعت كعملية بدون استلام دور، والأساسي بيطبّقها مرة وحدة (بدون مكرر)، ومن شاشة الشراء بنحوّل الدور (عشان اختيار المورد). ما بيتأثر المخزون ولا الفواتير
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
SNAP="()=>({items:JSON.stringify(S.items.map(i=>[i.id,i.qty])),sales:S.sales.length,led:JSON.stringify(S.customers.map(c=>[c.name,c.ledger.length]).concat(S.suppliers.map(c=>[c.name,c.ledger.length])))})"
FILL="""async(o)=>{ closeSheet(); A.addParty({kind:o.kind,from:o.from||''}); await new Promise(r=>setTimeout(r,250)); document.querySelector('#cName').value=o.name; document.querySelector('#cPhone').value=o.phone||''; const b=document.querySelector('[data-act=saveParty]'); b.click(); return true }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode); return pg
    OPEN="async(o)=>{ closeSheet(); const b=document.createElement('button'); b.dataset.act='addParty'; b.dataset.kind=o.kind; if(o.from) b.dataset.from=o.from; document.body.appendChild(b); b.click(); b.remove(); await new Promise(r=>setTimeout(r,250)); document.querySelector('#cName').value=o.name; document.querySelector('#cPhone').value=o.phone||''; const g=document.createElement('button'); g.dataset.act='saveParty'; g.dataset.kind=o.kind; g.dataset.from=o.from||''; document.body.appendChild(g); g.click(); g.remove(); return true }"
    # 1) جهاز تابع: زبون جديد بدون استلام دور
    pg=page('seller'); s0=pg.evaluate(SNAP); pg.evaluate(OPEN,{'kind':'customers','name':'زبون جديد تجربة','phone':'0591'}); pg.wait_for_timeout(600)
    calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t,kind:o.kind,pname:o.pname}))")
    ok('جهاز تابع: ما طلب استلام الدور','/main' not in calls,calls)
    ok('انبعتت عملية وحدة',len(ops)==1 and ops[0]['t']=='led' and ops[0]['kind']=='customers',ops)
    ok('الزبون بان فوراً عنده مرة وحدة',pg.evaluate("()=>S.customers.filter(c=>c.name==='زبون جديد تجربة').length")==1)
    s1=pg.evaluate(SNAP); ok('المخزون والفواتير وباقي الدفاتر ما انلمسوا',s1['items']==s0['items'] and s1['sales']==s0['sales'],(s0['sales'],s1['sales']))
    opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    # 2) الأساسي: مرة وحدة حتى لو وصلت مرتين، ومعه الجوال
    pg=page('main'); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(o)); JSON.parse(j).forEach(o=>applyOp(o)) }",opj)
    r=pg.evaluate("()=>S.customers.filter(c=>c.name==='زبون جديد تجربة').map(c=>[c.phone,c.ledger.length])")
    ok('الأساسي: انضاف مرة وحدة (حتى لو العملية وصلت مرتين) مع رقم الجوال',r==[['0591',0]],r); pg.close()
    # 3) اسم موجود: ما بينعمل مكرر
    pg=page('seller'); pg.evaluate(OPEN,{'kind':'customers','name':'زبون تجريبي','phone':''}); pg.wait_for_timeout(500); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); n0=pg.evaluate("()=>S.customers.length"); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(o)) }",opj)
    ok('اسم موجود: ما انعمل زبون مكرر عند الأساسي',pg.evaluate("()=>S.customers.length")==n0 and pg.evaluate("()=>S.customers.filter(c=>c.name==='زبون تجريبي').length")==1); pg.close()
    # 4) مورد
    pg=page('seller'); pg.evaluate(OPEN,{'kind':'suppliers','name':'مورد جديد تجربة','phone':''}); pg.wait_for_timeout(500)
    ok('مورد من جهاز تابع: انضاف بدون استلام دور',pg.evaluate("()=>S.suppliers.filter(c=>c.name==='مورد جديد تجربة').length")==1 and '/main' not in pg.evaluate("()=>window.__api.map(x=>x[0])")); pg.close()
    # 5) من شاشة الشراء: بنحوّل الدور (مش عملية)
    pg=page('seller'); pg.evaluate(OPEN,{'kind':'suppliers','name':'مورد للشراء','phone':'','from':'buy'}); pg.wait_for_timeout(800)
    ok('من شاشة الشراء: طلب تحويل الدور بدل العملية',('/main' in pg.evaluate("()=>window.__api.map(x=>x[0])")) and pg.evaluate("()=>OPQ.filter(o=>o.t==='led').length")==0,pg.evaluate("()=>window.__api.map(x=>x[0])")); pg.close()
    # 6) الصلاحيات
    pg=page('seller'); r=pg.evaluate("()=>({a:SELLER_NO.has('addParty'),s:SELLER_NO.has('saveParty'),d:SELLER_NO.has('delParty'),dn:SELLER_NO.has('wipe')})")
    ok('addParty/saveParty مفتوحين، ودفع المورد المسبق ومسح البيانات لسا مقفلين',r['a'] is False and r['s'] is False and r['d'] and r['dn'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
