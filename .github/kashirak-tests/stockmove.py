# دوال المخزون الثلاث: stockMove / stockSet / itemApply بتتصرف زي ما لازم، والبيع والشراء والإرجاع بيمروا منها
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    r=pg.evaluate("""()=>{ closeSheet(); const o={}; const it={qty:10};
      stockMove(it,-2.5,'t'); o.a=it.qty; stockMove(it,0.1,'t'); stockMove(it,0.1,'t'); o.b=it.qty;                 // تقريب 3 خانات: 7.7
      const f={qty:1}; stockMove(f,-5,'t',{floor:0}); o.floor=f.qty; const g={qty:1}; stockMove(g,-5,'t'); o.nofloor=g.qty;
      o.nul=stockMove(null,1,'t'); o.str=(()=>{ const s={qty:'5'}; stockMove(s,2,'t'); return s.qty })(); o.und=(()=>{ const s={}; stockMove(s,3,'t'); return s.qty })();
      const s={qty:3}; stockSet(s,8,'t'); o.set=s.qty;
      const d={name:'x',price:5,qty:9}, t={name:'old',price:1,qty:2,cost:3}; itemApply(t,d,'t'); o.ap={n:t.name,p:t.price,q:t.qty,c:t.cost,dq:d.qty};
      const d2={price:7}, t2={qty:4,price:1}; itemApply(t2,d2,'t'); o.ap2={p:t2.price,q:t2.qty};
      // بيع حقيقي بيمر من stockMove: الكمية بتنقص مرة وحدة
      const x=S.items[0], q0=x.qty; opSale({id:opId(),k:'sale',ts:Date.now(),lines:[lineOf(x,'piece',2)],disc:0,fee:0,total:x.price*2,cost:x.cost*2,pays:{cash:x.price*2,app:0,debt:0}}); o.sale=r3(q0-x.qty);
      receive(x,5,x.cost); o.buy=r3(x.qty-(q0-2)); return o }""")
    ok('stockMove: تقريب 3 خانات',r['a']==7.5 and r['b']==7.7,r)
    ok('stockMove: الحد الأدنى بس لما نطلبه',r['floor']==0 and r['nofloor']==-4,r)
    ok('stockMove: صنف مفقود ما بيكسر',r['nul'] is False,r)
    ok('stockMove: كمية نص أو فاضية بتتحسب كرقم (مش دمج نصوص)',r['str']==7 and r['und']==3,r)
    ok('stockSet: بيحط الرقم',r['set']==8,r)
    ok('itemApply: بينسخ الحقول والكمية، وما بيغيّر الأصل',r['ap']=={'n':'x','p':5,'q':9,'c':3,'dq':9},r)
    ok('itemApply: بدون كمية بيخلّي الكمية زي ما هي',r['ap2']=={'p':7,'q':4},r)
    ok('البيع بينقص الكمية بالضبط، والشراء بيزيدها',r['sale']==2 and r['buy']==5,r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
