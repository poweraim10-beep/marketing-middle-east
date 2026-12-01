# تصليح الفواتير المكررة: بس بالمحل اللي وافق، الأصلية بتضل، المخزون والدين بيرجعوا صح، وباقي المحلات ما بتنلمس
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
MK="""(shop)=>{ closeSheet(); LICREADY=false; CL=Object.assign(CL||{},{token:'t',main:devInfo().id,shopId:shop,ver:3}); CLS.busy=true;
  const it=S.items[0], q0=it.qty; S.customers.push({id:S.nextId++,name:'زبون مكرر',phone:'',ledger:[]}); const c=S.customers[S.customers.length-1];
  const t=Date.now()-3600e3, base={k:'sale',ts:t,s2:1,lines:[lineOf(it,'piece',2)],disc:0,fee:0,total:it.price*2,cost:it.cost*2,pays:{cash:0,app:0,debt:it.price*2},dName:'زبون مكرر'};
  for(let i=0;i<4;i++) opSale(Object.assign(JSON.parse(JSON.stringify(base)),{id:'X'+i}));
  opSale({id:'Y',k:'sale',ts:t+5,lines:[lineOf(it,'piece',1)],disc:0,fee:0,total:it.price,cost:it.cost,pays:{cash:it.price,app:0,debt:0}});
  save(); return {q0, n0:S.sales.length, bal:balance(c), cid:c.id, iid:it.id} }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for shop,allowed in (('0f3d7b8c2b38d61cce8a',True),('otherShop123',False)):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        a=pg.evaluate(MK, shop)
        r=pg.evaluate(f"""()=>{{ const before=dupCount(); const n=dupFix(); const c=S.customers.find(x=>x.id==={a['cid']}), it=S.items.find(x=>x.id==={a['iid']});
          return {{before, n, after:dupCount(), sales:S.sales.length, qty:it.qty, bal:balance(c), led:c.ledger.length, meta:cloudMeta().dup, audit:(S.audit[S.audit.length-1]||{{}}).what||''}} }}""")
        if allowed:
            ok('الرائد: لقى 3 نسخ مكررة', r['before']==3, r)
            ok('الرائد: شال النسخ الثلاث وخلّى الأصلية والفاتورة الثانية', r['n']==3 and r['sales']==a['n0']-3 and r['after']==0, (a,r))
            ok('الرائد: المخزون رجع (نقص مرة وحدة بس)', abs(r['qty']-(a['q0']-2-1))<1e-9, (a,r))
            ok('الرائد: الدين صار مرة وحدة بس', r['led']==1 and abs(r['bal']-a['bal']/4)<1e-9, (a,r))
            ok('الرائد: انكتب بسجل العمليات', 'تصليح فواتير مكررة' in r['audit'], r['audit'][:80])
            ok('الرائد: انحفظت نسخة كاملة قبل التصليح', pg.evaluate("async()=>!!(S._dupBk&&await idb('readonly',st=>st.get(S._dupBk)))"))
        else:
            ok('محل ثاني (ما وافق): ما انلمس إشي', r['n']==0 and r['sales']==a['n0'], (a,r))
            ok('محل ثاني: العدد بيوصل للوحة بس', r['meta']==3, r)
        pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
