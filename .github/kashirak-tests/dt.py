from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=en-US']); errs=[]
    for sf,vw in (('light',1280),('dark',390)):
        ctx=b.new_context(viewport={'width':vw,'height':844},color_scheme=sf,locale='en-US'); pg=ctx.new_page(); pg.clock.set_fixed_time('2026-12-01T10:00:00'); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.dismiss())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        tg=f'{sf}{vw}'
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; "+RENT2+" closeSheet(); A.go({tab:'sell'}) }"); pg.wait_for_timeout(300)
        # المستخدم كتب 01/12/2026 على لابتوب إنجليزي = 12 يناير
        pg.fill('#rfEvent','2026-01-12'); pg.wait_for_timeout(250)
        t=pg.evaluate("()=>[$('#rfEvent').parentNode.querySelector('.dfo').textContent, $('#rfPick').parentNode.querySelector('.dfo').textContent, document.querySelector('[data-w=rfEvent]').textContent]")
        ok(f'[{tg}] التاريخ بيبيّن يوم/شهر/سنة + الشهر بالاسم', t[0]=='12/1/2026' and t[1]=='11/1/2026' and 'يناير' in t[2], t)
        fx=pg.evaluate("()=>{ const b=document.querySelector('#dfx_rfEvent'); return b?[b.innerText, b.querySelector('[data-act=dqSet]')&&b.querySelector('[data-act=dqSet]').dataset.v]:null }")
        ok(f'[{tg}] تنبيه «فات» + «قصدي 1 ديسمبر»', fx and fx[1]=='2026-12-01' and 'ديسمبر' in fx[0], fx)
        pg.evaluate("()=>document.querySelector('#rfEvent').scrollIntoView({block:'center'})"); pg.screenshot(path=f'/tmp/dt1_{tg}.png')
        pg.click('#dfx_rfEvent [data-act=dqSet]'); pg.wait_for_timeout(250)
        r=pg.evaluate("()=>[$('#rfEvent').value,$('#rfPick').value,$('#rfRet').value,!document.querySelector('#dfx_rfEvent'),$('#rfEvent').parentNode.querySelector('.dfo').textContent,document.querySelector('[data-w=rfEvent]').textContent]")
        ok(f'[{tg}] بضغطة: المناسبة 1/12، الاستلام 30/11، الإرجاع 2/12، والتنبيه راح', r[:4]==['2026-12-01','2026-11-30','2026-12-02',True] and r[4]=='1/12/2026', r)
        pg.screenshot(path=f'/tmp/dt2_{tg}.png')
        # حفظ حجز جديد موعده فات: بيسأل (ورفضنا) فما بينحفظ
        n0=pg.evaluate("()=>S.rentals.length")
        pg.evaluate("()=>{ const d=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); A.rpkOpen({}); A.rpkTap({id:d.id}); $('#rfName').value='زبونة تاريخ'; $('#rfPhone').value='0599'; $('#rfPrice').value='100'; $('#rfPick').value='2026-01-11'; $('#rfRet').value='2026-01-13' }")
        pg.click('[data-act=rentSave]'); pg.wait_for_timeout(300)
        ok(f'[{tg}] حجز جديد بتاريخ فات: بيسأل قبل الحفظ', pg.evaluate("()=>S.rentals.length")==n0)
        # حجز قديم انحفظ بالغلط: بيطلع تنبيه بالرئيسية وتصحيح بضغطة
        pg.evaluate("""()=>{ const d=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); S.rentals.push({id:S.nextId++,no:99,dressId:d.id,ex:[],dname:d.name,cname:'زبونة يناير',cphone:'0598',event:'2026-01-12',pick:'2026-01-11',ret:'2026-01-13',price:100,ins:0,pays:[],st:'booked',created:Date.now()-3600e3}); save(); VIEWDIRTY=0; tab='home'; sub=''; render() }""")
        ok(f'[{tg}] الرئيسية: تنبيه «حجز تاريخه متبدّل»', pg.evaluate("()=>!!document.querySelector('.dfixc [data-act=rDateFix]')"))
        pg.evaluate("()=>document.querySelector('.dfixc').scrollIntoView({block:'center'})"); pg.screenshot(path=f'/tmp/dt3_{tg}.png')
        pg.on('dialog',lambda d:None); pg.remove_listener('dialog',pg.listeners('dialog')[0]) if hasattr(pg,'listeners') else None
        ctx2=None
        pg.evaluate("()=>{ window.confirm=()=>true }"); pg.click('.dfixc [data-act=rDateFix]'); pg.wait_for_timeout(250)
        r=pg.evaluate("()=>{ const r=S.rentals.find(x=>x.cname==='زبونة يناير'); return [r.event,r.pick,r.ret,!document.querySelector('.dfixc')] }")
        ok(f'[{tg}] تصحيح الحجز القديم: 1/12 (30/11 ← 2/12) والتنبيه راح', r==['2026-12-01','2026-11-30','2026-12-02',True], r)
        # خانة تاريخ مخفية ما بيطلع فوقها نص
        ok(f'[{tg}] ما في نص «يوم/شهر/سنة» طاير', pg.evaluate("()=>[...document.querySelectorAll('.dfo')].every(t=>{ const i=t.parentNode.querySelector('input'); return !i||i.offsetParent!==null||t.offsetParent===null })"))
        ctx.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
