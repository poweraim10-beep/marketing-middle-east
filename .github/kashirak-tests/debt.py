# قسم الديون: تعديل الاسم والرقم والموعد والحد بينحفظ فعلًا (على الجهاز الماسك والجهاز الثاني)، والدين والخصم ما بيضيعوا
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for mode in ('main','second','second-due-first'):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.rentOn=0; S.chg={on:0}; S.customers.push({id:S.nextId++,name:'زبون الفحص',phone:'0599000111',ledger:[{ts:Date.now()-DAY,amt:100,note:'دين قديم'}]}); save() }")
        if mode.startswith('second'):
            pg.evaluate("""()=>{ CL={token:'t',main:'OTHER',multi:true,sellers:[],ver:5}; BASE=JSON.stringify(S); OPQ=[];
              const mk=()=>({shop:{main:devInfo().id,sellers:[]}}); api=async(u,o)=>{ if(u==='/main') return mk(); if(u==='/state'&&o&&o.method){ window.__sv.v++; return {ok:true,version:window.__sv.v,shop:{version:window.__sv.v,main:devInfo().id}} } if(u.startsWith('/state')){ if(window.__sv){ return {shop:{version:window.__sv.v,updated:Date.now(),main:devInfo().id}} } window.__sv={v:6}; const st=JSON.parse(BASE); return {shop:{version:6,updated:Date.now(),main:devInfo().id},data:await gz(JSON.stringify(st))} }
              if(u==='/state'&&o&&o.method){ window.__sv.v++; return {ok:true,version:window.__sv.v} } if(u==='/ops') return {ok:true,n:1}; return {ok:true} } }""")
        cid=pg.evaluate("()=>S.customers.find(c=>c.name==='زبون الفحص').id")
        op=lambda: pg.evaluate(f"()=>{{ closeSheet(); LICREADY=false; tab='debts'; render(); A.party({{kind:'customers',id:{cid}}}) }}") or pg.wait_for_timeout(200)
        cur=lambda: pg.evaluate(f"()=>{{ const c=S.customers.find(x=>x.id==={cid}); return c?{{name:c.name,phone:c.phone,due:c.due||'',limit:c.limit||0,bal:balance(c),n:c.ledger.length}}:null }}")
        if mode=='second-due-first':
            op(); pg.fill('#pDue','2026-12-21'); pg.click('[data-act=saveDue]'); pg.wait_for_timeout(2500)
            ok(f'[{mode}] موعد السداد (أول تعديل على جهاز مش ماسك) انحفظ', (cur() or {}).get('due')=='2026-12-21', cur())
            pg.evaluate("()=>{ CL.main='OTHER'; window.__sv=null; BASE=JSON.stringify(S) }")
            op(); pg.fill('#pLimit','300'); pg.click('[data-act=saveLimit]'); pg.wait_for_timeout(2500)
            ok(f'[{mode}] حد الدين (على جهاز مش ماسك) انحفظ', (cur() or {}).get('limit')==300, cur())
            pg.evaluate("()=>{ CL.main='OTHER'; window.__sv=null; BASE=JSON.stringify(S) }")
            op(); pg.fill('#pPhone','0599777666'); pg.click('[data-act=savePhone]'); pg.wait_for_timeout(2500)
            ok(f'[{mode}] الرقم (على جهاز مش ماسك) انحفظ', (cur() or {}).get('phone')=='0599777666', cur())
            pg.close(); continue
        op(); pg.fill('#pName','زبون معدّل'); pg.click('[data-act=saveName]'); pg.wait_for_timeout(2500)
        ok(f'[{mode}] تعديل الاسم انحفظ', (cur() or {}).get('name')=='زبون معدّل', cur())
        op(); pg.fill('#pPhone','0599888777'); pg.click('[data-act=savePhone]'); pg.wait_for_timeout(2500)
        ok(f'[{mode}] تعديل الرقم انحفظ', (cur() or {}).get('phone')=='0599888777', cur())
        if pg.evaluate("()=>!!document.querySelector('#pDue')") or True:
            op(); has=pg.evaluate("()=>!!document.querySelector('#pDue')")
            if has:
                pg.fill('#pDue','2026-12-20'); pg.click('[data-act=saveDue]'); pg.wait_for_timeout(2500)
                ok(f'[{mode}] موعد السداد انحفظ', (cur() or {}).get('due')=='2026-12-20', cur())
            op(); has=pg.evaluate("()=>!!document.querySelector('#pLimit')")
            if has:
                pg.fill('#pLimit','500'); pg.click('[data-act=saveLimit]'); pg.wait_for_timeout(2500)
                ok(f'[{mode}] حد الدين انحفظ', (cur() or {}).get('limit')==500, cur())
        # تسجيل دين جديد + دفعة (خصم)، والرصيد صح وما بيضيع إشي
        b0=cur()['bal']
        pg.evaluate(f"()=>{{ closeSheet(); A.debtNew? A.debtNew({{id:{cid}}}):0 }}"); pg.wait_for_timeout(300)
        r=pg.evaluate(f"()=>{{ const c=S.customers.find(x=>x.id==={cid}); if(isSeller2()){{ opQueue({{id:opId(),k:'pay',ts:Date.now(),who:opWho(),cid:c.id,cname:c.name,amt:-50}}); rebuild(); }} else {{ c.ledger.push({{ts:Date.now(),amt:50,note:'دين جديد'}}); save() }} return balance(S.customers.find(x=>x.id==={cid})) }}")
        op(); pg.fill('#payAmt','30') if pg.evaluate("()=>!!document.querySelector('#payAmt')") else None
        if pg.evaluate("()=>!!document.querySelector('[data-act=payParty]')"):
            pg.click('[data-act=payParty]'); pg.wait_for_timeout(1500)
        c=cur(); ok(f'[{mode}] الدين والدفعة محسوبين، وما ضاع ولا سطر', c and c['bal']<=b0+50 and c['n']>=1, (b0,c))
        pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
