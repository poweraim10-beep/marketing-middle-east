from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for sf in ('light','dark'):
        pg=b.new_page(viewport={'width':390,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; "+RENT2+" closeSheet(); render() }")
        n0=pg.evaluate("()=>[S.dresses.length,S.rentals.length]")
        # فستان عليه حجز شغّال: ممنوع
        bid=pg.evaluate("()=>{ const r=S.rentals.find(r=>r.st==='booked'||r.st==='out'); return r?r.dressId:0 }")
        free=pg.evaluate("()=>S.dresses.find(d=>!S.rentals.some(r=>rHas(r,d.id)&&(r.st==='booked'||r.st==='out'))).id")
        if bid:
            pg.evaluate(f"()=>{{ A.dressRec?A.dressRec({{id:{bid}}}):A.dressEdit({{id:{bid}}}) }}"); pg.wait_for_timeout(150)
            pg.click('#sheet.open [data-act=dressDelAsk]'); pg.wait_for_timeout(150)
            ok(f'[{sf}] فستان عليه حجز شغّال: ما بينحذف، وبيقله ليش', pg.evaluate("()=>!document.querySelector('[data-act=dressDelGo]')&&document.querySelector('#sheet.open').innerText.includes('حجز')") and pg.evaluate("()=>S.dresses.length")==n0[0])
        # فستان فاضي: من سجل الفستان
        pg.evaluate(f"()=>{{ closeSheet(); A.dressEdit({{id:{free}}}) }}"); pg.wait_for_timeout(150)
        ok(f'[{sf}] زر الحذف بشاشة الفستان', pg.evaluate("()=>!!document.querySelector('#sheet.open [data-act=dressDelAsk]')"))
        pg.click('#sheet.open [data-act=dressDelAsk]'); pg.wait_for_timeout(150); pg.screenshot(path=f'/tmp/ddel_{sf}.png')
        pg.click('[data-act=dressDelGo]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] انحذف الفستان، والحجوزات ما انلمست', pg.evaluate(f"()=>[!S.dresses.some(d=>d.id==={free}),S.dresses.length,S.rentals.length]")==[True,n0[0]-1,n0[1]])
        ok(f'[{sf}] راح على سلة المحذوفات', pg.evaluate(f"()=>S.trash.some(t=>t.k==='dress'&&t.d.id==={free}&&!t.back)"))
        pg.evaluate("()=>A.trashOpen()"); ok(f'[{sf}] بيبيّن بالسلة «فستان»', '👗 فستان' in pg.evaluate("()=>document.querySelector('#sheet.open').innerText"))
        pg.click('#sheet.open [data-act=trashBack]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] رجع من السلة بضغطة', pg.evaluate(f"()=>S.dresses.some(d=>d.id==={free})&&S.dresses.length")==n0[0])
        # كاشير ما بيقدر
        r=pg.evaluate(f"()=>{{ closeSheet(); return OWNER_ONLY.has('dressDelAsk')&&OWNER_ONLY.has('dressDelGo') }}"); ok(f'[{sf}] الحذف للمالك بس', r)
        pg.close()
    # جهاز ثاني بيحذف ← الأساسي
    pg=b.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true,"n":1,"skipped":[]}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{closeSheet(); LICREADY=false; "+RENT2+" closeSheet(); save(); BASE=JSON.stringify(S); CL={token:'t',main:'OTHER',multi:true,sellers:[]}; OPQ=[]; SRVOPS=[]; }")
    free=pg.evaluate("()=>S.dresses.find(d=>!S.rentals.some(r=>rHas(r,d.id)&&(r.st==='booked'||r.st==='out'))).id")
    pg.evaluate(f"()=>{{ A.dressDelGo({{id:{free}}}) }}")
    ops=pg.evaluate("()=>JSON.stringify(OPQ)"); base=pg.evaluate("()=>BASE")
    ok('الجهاز الثاني: الحذف انبعت عملية', '"delD"' in ops)
    m=b.new_page(); m.goto('http://localhost:8765/kashirak/index.html'); m.wait_for_timeout(1000)
    r=m.evaluate(f"([base,ops])=>{{ closeSheet(); LICREADY=false; S=norm(JSON.parse(base)); const n=S.dresses.length; JSON.parse(ops).forEach(o=>applyOp(o)); return [n-S.dresses.length, !S.dresses.some(d=>d.id==={free}), S.trash.some(t=>t.k==='dress')] }}",[base,ops])
    ok('الأساسي استلم الحذف، وحطه بالسلة', r==[1,True,True], r)
    # حذف بالاسم الغلط ما بيمسح فستان ثاني
    r=m.evaluate("()=>{ const d=S.dresses[0], n=S.dresses.length; applyOp({id:'zz1',k:'rent',ts:Date.now(),rentals:[],dresses:[],delD:[{id:d.id,name:'اسم مختلف'}]}); return n-S.dresses.length }")
    ok('حذف بنفس الرقم واسم مختلف ما بيمسح إشي', r==0, r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
