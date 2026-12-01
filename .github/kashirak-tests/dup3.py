# البيعة ما بتنسجل مرتين أو ثلاث: استرجاع شغل الجهاز لو انطلب أكثر من مرة، والعملية لو وصلت مكررة
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    r=pg.evaluate("""async()=>{ closeSheet(); LICREADY=false; CL=Object.assign(CL||{},{token:'t',main:devInfo().id,ver:9});
      await idb('readwrite',st=>st.put(JSON.stringify({txt:JSON.stringify(S),ver:9}),SBK));
      const n0=S.sales.length, it=S.items[0], q0=it.qty;
      opSale({id:opId(),k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',1)],disc:0,fee:0,total:it.price,cost:it.cost,pays:{cash:it.price,app:0,debt:0}}); save();
      const a=await recoverOps(), b2=await recoverOps(); const sa=a.ops.filter(o=>o.k==='sale'), sb=b2.ops.filter(o=>o.k==='sale');
      // الجهاز الماسك الجديد (نسخة قبل البيعة) بيستلم نفس البيعة مرتين أو ثلاث
      const keep=S; let n1=null, q1=null; try{ S=norm(JSON.parse(JSON.parse((await idb('readonly',st=>st.get(SBK)))).txt)); const m0=S.sales.length, i0=S.items[0].qty;
        [sa[0],sb[0],Object.assign({},sb[0],{})].forEach(o=>{ const c=JSON.parse(JSON.stringify(o)); S._ops=(S._ops||[]).filter(x=>x!==c.id); applyOp(c) });
        n1=S.sales.length-m0; q1=i0-S.items[0].qty } finally{ S=keep }
      return {same:sa.length===1&&sb.length===1&&sa[0].id===sb[0].id, ids:[sa[0]&&sa[0].id,sb[0]&&sb[0].id], added:n1, stock:q1} }""")
    ok('الاسترجاع مرتين بيطلع نفس رقم العملية', r['same'], r)
    ok('البيعة المكررة بتنسجل مرة وحدة بس', r['added']==1, r)
    ok('المخزون بينقص مرة وحدة بس', r['stock']==1, r)
    r=pg.evaluate("""async()=>{ let n=0; const keep=cloudLostMain0; cloudLostMain0=async()=>{ n++; await new Promise(z=>setTimeout(z,300)) };
      await Promise.all([cloudLostMain({main:'X'}),cloudLostMain({main:'X'}),cloudLostMain({main:'X'})]); cloudLostMain0=keep; return n }""")
    ok('«جهاز ثاني استلم» لو انطلبت 3 مرات بنفس اللحظة بتشتغل مرة وحدة', r==1, r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
