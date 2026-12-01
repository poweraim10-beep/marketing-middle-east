# «تم» على التحويلات البنكية: على الجهاز مش الماسك بتنبعت كعملية وما بتسحب الدور، وعلى الماسك اللي خسر الدور بترجع لحالها بدل تنبيه «تعديلات ما انتقلت»
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
MK="""()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.rentOn=0; S.chg={on:0};
  const t=Date.now()-3600e3; S.sales.push({id:S.nextId++,ts:t,lines:[],total:7,cost:0,pays:{cash:0,app:7},appMethod:'جوال باي',payer:'زبون التحويل'}); save(); return S.sales[S.sales.length-1].id }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    # 1) جهاز مش ماسك
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    sid=pg.evaluate(MK)
    pg.evaluate("""()=>{ CL={token:'t',main:'OTHER',multi:true,sellers:[],ver:5}; BASE=JSON.stringify(S); OPQ=[]; window.__main=0;
      api=async(u,o)=>{ if(u==='/main'){ window.__main++; return {shop:{main:devInfo().id,sellers:[]}} } if(u==='/ops') return {ok:true,n:1}; return {ok:true} } }""")
    pg.evaluate(f"()=>A.confirmPay({{id:{sid}}})"); pg.wait_for_timeout(1500)
    r=pg.evaluate(f"""()=>{{ const op=OPQ.find(o=>o.k==='rec'&&o.t==='conf'); const mine=S.sales.find(x=>x.id==={sid});
      const keep=S; let onMain=null; try{{ S=norm(JSON.parse(BASE)); applyOp(JSON.parse(JSON.stringify(op))); applyOp(JSON.parse(JSON.stringify(op))); onMain=!!S.sales.find(x=>x.id==={sid}).confirmed }} finally{{ S=keep }}
      return {{op:!!op,mine:!!(mine&&mine.confirmed),onMain,hub:window.__main,seller2:isSeller2()}} }}""")
    ok('جهاز مش ماسك: «تم» بتنحفظ عنده', r['mine'], r)
    ok('جهاز مش ماسك: بتنبعت كعملية للجهاز الماسك', r['op'], r)
    ok('الجهاز الماسك بيطبّقها (ومرتين ما بتخرّب)', r['onMain'], r)
    ok('ما بتسحب الدور من الجهاز الثاني', r['hub']==0 and r['seller2'], r)
    pg.close()
    # 2) جهاز كان ماسك وخسر الدور قبل ما يرفع «تم»
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    sid=pg.evaluate(MK)
    r=pg.evaluate(f"""async()=>{{ CL=Object.assign(CL||{{}},{{token:'t',main:devInfo().id,ver:9}}); await idb('readwrite',st=>st.put(JSON.stringify({{txt:JSON.stringify(S),ver:9}}),SBK));
      const s=S.sales.find(x=>x.id==={sid}); s.confirmed=true; save();
      const rec=await recoverOps(); return rec?{{conf:rec.ops.filter(o=>o.t==='conf'&&o.sid==={sid}).length,other:rec.other}}:null }}""")
    ok('خسر الدور: «تم» بترجع كعملية', r and r['conf']==1, r)
    ok('خسر الدور: ما في تنبيه «فواتير ما انتقلت» بسبب «تم»', r and 'فواتير' not in r['other'], r)
    pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
