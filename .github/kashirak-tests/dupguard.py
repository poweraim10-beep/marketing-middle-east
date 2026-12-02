# قاعدة ثابتة: قيد دفتر مطابق تماماً ما بينضاف مرتين (مهما كان السبب: عملية بأرقام مختلفة لنفس الشغل). بالدفعة، والدين، والإرجاع، والشراء. والقيود المختلفة فعلاً بتضل. ومصلّح القيود المكررة بيشيل النسخ (حتى المرتبطة بفاتورة) بالمحل المسموح بس، والأصلي بيضل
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
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode='main'):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.customers.push({id:777,name:'زبون تجريبي',phone:'0599',ledger:[]}); save() }")
        pg.evaluate(SETUP,mode); return pg
    L="()=>S.customers.find(c=>c.id===777).ledger.map(e=>[e.amt,e.note])"
    # 1) دفعة بعمليتين مختلفتين لنفس الشغل (نفس الوقت)
    pg=page(); pg.evaluate("()=>{ const o={k:'pay',ts:1796100000123,cid:777,cname:'زبون تجريبي',amt:300,det:'بنك'}; applyOp(Object.assign({id:'p1'},o)); applyOp(Object.assign({id:'p2'},o)) }")
    ok('دفعة بعمليتين بأرقام مختلفة ونفس الوقت: قيد واحد',pg.evaluate(L)==[[-300,'دفعة نقدية']],pg.evaluate(L))
    pg.evaluate("()=>{ applyOp({id:'p3',k:'pay',ts:1796100000999,cid:777,cname:'زبون تجريبي',amt:300,det:'بنك'}) }")
    ok('دفعة ثانية فعلاً (وقت مختلف، نفس المبلغ): بتنضاف',len(pg.evaluate(L))==2,pg.evaluate(L)); pg.close()
    # 2) دين (rec/led)
    pg=page(); pg.evaluate("()=>{ const o={k:'rec',t:'led',kind:'customers',pid:777,pname:'زبون تجريبي',bname:'زبون تجريبي',e:{ts:1796100000456,amt:9,note:'دين سابق: 25/11'}}; applyOp(Object.assign({id:'l1'},JSON.parse(JSON.stringify(o)))); applyOp(Object.assign({id:'l2'},JSON.parse(JSON.stringify(o)))); applyOp(Object.assign({id:'l3'},JSON.parse(JSON.stringify(o)),{e:{ts:1796100000457,amt:9,note:'دين سابق: 25/11'}})) }")
    ok('دين بعمليتين مختلفتين لنفس القيد: قيد واحد، وقيد بوقت مختلف بينضاف',pg.evaluate(L)==[[9,'دين سابق: 25/11'],[9,'دين سابق: 25/11']] and pg.evaluate("()=>S.customers.find(c=>c.id===777).ledger.map(e=>e.ts)")==[1796100000456,1796100000457],pg.evaluate(L)); pg.close()
    # 3) إرجاع
    pg=page(); sid=pg.evaluate("()=>{ const it=S.items[0]; opSale({id:'RTx',k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',3)],disc:0,fee:0,total:it.price*3,cost:it.cost*3,pays:{cash:it.price*3,app:0,debt:0}}); const s=S.sales.find(x=>x.op==='RTx')||S.sales[S.sales.length-1]; return [s.id,s.ts] }")
    q0=pg.evaluate("()=>S.items[0].qty"); pg.evaluate("([id,ts])=>{ const o={k:'rec',t:'ret',ts:1796100000789,sid:id,sts:ts,items:[[0,1]],method:'cash'}; applyOp(Object.assign({id:'r1'},o)); applyOp(Object.assign({id:'r2'},o)) }",sid)
    ok('إرجاع بعمليتين مختلفتين لنفس الشغل: مرة وحدة (مخزون +1، مرتجع 1)',pg.evaluate("()=>S.items[0].qty")==q0+1 and pg.evaluate("()=>S.returns.length")==1,(q0,pg.evaluate("()=>S.items[0].qty"))); pg.close()
    # 4) شراء
    pg=page(); q0=pg.evaluate("()=>S.items[0].qty"); pg.evaluate("()=>{ const it=S.items[0]; const o={k:'rec',t:'buy',ts:1796100000888,iid:it.id,iname:it.name,sid:0,sname:'',qty:5,cost:2,uq:5,uc:2,unit:'piece',f:1,paid:'cash',wal:'',chg:false,cm:'',np:0,nw:0,pwEmpty:false,cs:0}; applyOp(Object.assign({id:'b1'},o)); applyOp(Object.assign({id:'b2'},o)) }")
    ok('شراء بعمليتين مختلفتين لنفس الشغل: مرة وحدة (مخزون +5، مشتريات 1)',pg.evaluate("()=>S.items[0].qty")==q0+5 and pg.evaluate("()=>S.purchases.filter(p=>p.ts===1796100000888).length")==1,(q0,pg.evaluate("()=>S.items[0].qty"))); pg.close()
    # 5) الطرق المباشرة ما تأثرت: دينين حقيقيين بنفس المبلغ بوقتين
    pg=page(); 
    for i in (1,2):
        pg.evaluate("async()=>{ A.party({kind:'customers',id:777}); await new Promise(r=>setTimeout(r,150)); document.querySelector('#oldAmt').value='20'; const g=document.createElement('button'); g.dataset.act='addOldDebt'; g.dataset.kind='customers'; g.dataset.id='777'; document.body.appendChild(g); g.click(); g.remove(); await new Promise(r=>setTimeout(r,200)) }")
        pg.wait_for_timeout(50)
    ok('دينين حقيقيين بنفس المبلغ بوقتين مختلفين (مباشر): بيضلوا قيدين',len(pg.evaluate(L))==2,pg.evaluate(L)); pg.close()
    # 6) المصلّح
    FIX="""(shop)=>{ CL=Object.assign(CL||{},{token:'t',main:devInfo().id,shopId:shop}); const c=S.customers.find(x=>x.id===777); const mk=(ts,amt,note,sid)=>Object.assign({ts,amt,note},sid?{sid}:{});
      c.ledger=[mk(1,374,'دين سابق'),mk(2,2,'فاتورة رقم 1190',1190),mk(3,9,'دين سابق: 25/11'),mk(4,-300,'دفعة نقدية'),mk(3,9,'دين سابق: 25/11'),mk(4,-300,'دفعة نقدية'),mk(2,2,'فاتورة رقم 1190',1190),mk(5,9,'دين سابق: 25/11'),mk(6,9,'دين سابق: 25/11')]; const before=c.ledger.length;
      const n=ledDupFix(); return {n,before,after:c.ledger.length,amts:c.ledger.map(e=>e.amt),bal:balance(c),aud:S.audit.filter(a=>/قيود دفتر مكررة/.test(a.what)).length,fixed:S._dupLedFixed,bk:!!S._dupLedBk} }"""
    pg=page(); r=pg.evaluate(FIX,'b04f534587d8c70f5029')
    ok('المصلّح بمحل دكان المصري: شال 3 نسخ (بما فيها فاتورة)، والأصلي بيضل، والقيود المختلفة بتضل',r['n']==3 and r['before']==9 and r['after']==6 and r['amts']==[374,2,9,-300,9,9] and r['bal']==103 and r['aud']==1 and r['fixed']==3 and r['bk'],r); pg.close()
    pg=page(); r=pg.evaluate(FIX,'someOtherShop')
    ok('محل ثاني (مش مسموح): ما انلمس إشي',r['n']==0 and r['after']==r['before'],r); pg.close()
    pg=page(); r=pg.evaluate(FIX,'b04f534587d8c70f5029'); r2=pg.evaluate("()=>ledDupFix()")
    ok('تشغيل المصلّح مرة ثانية: ما بيشيل إشي زيادة',r2==0,r2); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
