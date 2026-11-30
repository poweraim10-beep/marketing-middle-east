from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for sf in ('light','dark'):
        pg=b.new_page(viewport={'width':390,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; "+RENT2+" closeSheet(); tab='home'; sub=''; render() }")
        # حجز جديد بعربون 50 لزبونة، وبعدين إلغاء بدون إرجاع العربون
        rid=pg.evaluate("""async()=>{ const d=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); const t=ymd(Date.now()+5*DAY+12*36e5);
            A.go({tab:'sell'}); A.rpkOpen({}); A.rpkTap({id:d.id}); $('#rfName').value='سلمى التجربة'; $('#rfPhone').value='0599123456'; $('#rfPrice').value='200'; const dp=$('#rfDep')||$('#rfPaid'); if(dp) dp.value='50';
            await A.rentSave({id:0}); closeSheet(); const r=S.rentals.find(r=>r.cname==='سلمى التجربة'); if(r&&!rPaid(r)){ r.pays=r.pays||[]; r.pays.push({ts:Date.now(),amt:50,m:'cash',k:'dep'}) } save(); return r.id }""")
        pg.evaluate(f"()=>{{ A.rentCancel({{id:{rid}}}) }}"); pg.click('[data-act=rentCancelGo]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] الحجز انلغى والعربون صار رصيد', pg.evaluate(f"()=>{{ const r=S.rentals.find(x=>x.id==={rid}); return [r.st,r.keep] }}")==['cancel',50])
        # زر «رجّع الحجز» داخل الحجز الملغي نفسه (مش بس من داخل الفستان)
        pg.evaluate(f"()=>{{ A.rentView({{id:{rid}}}) }}"); pg.wait_for_timeout(150)
        ok(f'[{sf}] الحجز الملغي: زر «رجّع الحجز» بيشتغل', pg.evaluate("()=>{ const b=document.querySelector('#sheet.open [data-act=rentReviveAsk]'); if(!b) return false; b.click(); return !!document.querySelector('#sheet.open [data-act=rentReviveGo]') }"))
        pg.evaluate("()=>closeSheet()")
        # الرئيسية: اختصار التأجير المفتوح والمؤجّلة
        pg.evaluate("()=>{ closeSheet(); tab='home'; sub=''; render() }")
        sc=pg.evaluate("()=>[...document.querySelectorAll('.rsb')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
        ok(f'[{sf}] الاختصارات: التأجير المفتوح (1) والمؤجّلة، وما انشال إشي', any('التأجير المفتوح 1' in x for x in sc) and any('المؤجّلة' in x for x in sc) and all(any(w in x for x in sc) for w in ['الهويات','الاستلام من الزبائن','شغل اليوم','المتأخرة','الحجوزات الملغية']), sc)
        pg.evaluate("()=>document.querySelector('.rsc').scrollIntoView({block:'center'})"); pg.screenshot(path=f'/tmp/ro_home_{sf}.png')
        pg.click('.rsb[data-s=ropen]'); pg.wait_for_timeout(200)
        t=pg.evaluate("()=>document.querySelector('#view').innerText")
        ok(f'[{sf}] صفحة التأجير المفتوح: الزبونة ورصيدها 50', 'سلمى التجربة' in t and '50' in t, t[:120]); pg.screenshot(path=f'/tmp/ro_open_{sf}.png')
        # احجز إلها: بيفتح الحجز بالاسم والرقم، والرصيد محسوب
        pg.click('[data-act=ropenBook]'); pg.wait_for_timeout(300)
        r=pg.evaluate("()=>[tab, $('#rfName').value, $('#rfPhone').value, !!$('#rfCredOn')&&$('#rfCredOn').checked]")
        ok(f'[{sf}] «احجز إلها»: الحجز مفتوح بالاسم والرقم، والرصيد محسوب', r==['sell','سلمى التجربة','0599123456',True], r)
        # رجّع الحجز من داخل الفستان
        did=pg.evaluate(f"()=>S.rentals.find(x=>x.id==={rid}).dressId")
        pg.evaluate(f"()=>{{ VIEWDIRTY=0; tab='home'; render(); A.dressRec({{id:{did}}}) }}"); pg.wait_for_timeout(200)
        ok(f'[{sf}] داخل الفستان: الحجز الملغي وزر «رجّع الحجز»', pg.evaluate("()=>!!document.querySelector('#sheet.open [data-act=rentReviveAsk]')"))
        pg.evaluate("()=>document.querySelector('#sheet.open [data-act=rentReviveAsk]').scrollIntoView({block:'center'})"); pg.screenshot(path=f'/tmp/ro_dress_{sf}.png')
        pg.click('#sheet.open [data-act=rentReviveAsk]'); pg.wait_for_timeout(150); pg.screenshot(path=f'/tmp/ro_ask_{sf}.png')
        pg.click('[data-act=rentReviveGo]'); pg.wait_for_timeout(300)
        r=pg.evaluate(f"()=>{{ const r=S.rentals.find(x=>x.id==={rid}); return [r.st, r.keep||0, rPaid(r), rCredit(r.cphone,r.cname), (r.revs||[]).length] }}")
        ok(f'[{sf}] رجع الحجز: محجوز، والعربون رجع عليه، وما ضل رصيد مفتوح', r==['booked',0,50,0,1], r)
        # تأجيل ← المؤجّلة
        pg.evaluate(f"()=>{{ closeSheet(); A.rentPost({{id:{rid}}}) }}"); nd=pg.evaluate("()=>ymd(Date.now()+20*DAY+12*36e5)"); pg.fill('#rpEv',nd); pg.click('[data-act=rentPostGo]'); pg.wait_for_timeout(250)
        pg.evaluate("()=>{ closeSheet(); A.rPg({s:'rpost'}) }"); pg.wait_for_timeout(150)
        t=pg.evaluate("()=>document.querySelector('#view').innerText")
        ok(f'[{sf}] صفحة المؤجّلة: الحجز ومن وين لوين', 'سلمى التجربة' in t and 'تأجّل' in t, t[:160]); pg.screenshot(path=f'/tmp/ro_post_{sf}.png')
        # حماية: رصيد انصرف بحجز ثاني ← ما بيرجع الحجز القديم
        r=pg.evaluate("""()=>{ const r=S.rentals.find(x=>x.cname==='سلمى التجربة'); r.st='cancel'; r.keep=50; const o=S.rentals.find(x=>x.id!==r.id&&x.st==='booked'); o.cphone=r.cphone; o.cname=r.cname; (o.pays=o.pays||[]).push({ts:Date.now(),amt:50,m:'none',k:'cred'}); save(); A.rentReviveAsk({id:r.id}); return [!document.querySelector('[data-act=rentReviveGo]'), document.querySelector('#sheet.open').innerText.includes('انحسب')] }""")
        ok(f'[{sf}] إذا العربون انحسب بحجز ثاني: ما بيرجع الحجز (ما في حساب مرتين)', r==[True,True], r)
        pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
