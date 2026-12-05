# آيفون (سفاري/WebKit): الشاشات المهمة بدون أخطاء، وكل خانة تاريخ فيها رقم واحد بس
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    dev=p.devices['iPhone 13']; b=p.webkit.launch(); errs=[]
    for sf in ('light','dark'):
        ctx=b.new_context(**dev,color_scheme=sf,locale='ar'); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}', headers={'access-control-allow-origin':'*','access-control-allow-methods':'GET, POST, PUT, OPTIONS','access-control-allow-headers':'authorization, content-type, x-device'}))  # نفس ترويسات CORS اللي بيبعتها السيرفر الحقيقي، وإلا سفاري بيرفض الرد لأن الصفحة من عنوان والسيرفر من عنوان ثاني
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED)
        try: pg.wait_for_load_state('networkidle',timeout=5000)
        except Exception: pass
        pg.wait_for_timeout(2000)  # طلبات الشبكة اللي بدأت مع أول فتح بتخلص قبل إعادة التحميل (سفاري بيعتبر الطلب المقطوع بالتنقّل «access control» غلط)
        pg.reload()
        try: pg.wait_for_load_state('networkidle',timeout=5000)
        except Exception: pass
        pg.wait_for_timeout(1500); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true }")
        for nm,st in [('home',"A.go({tab:'home'})"),('sell',"A.go({tab:'sell'})"),('items',"A.go({tab:'items'})"),('debts',"A.go({tab:'debts'})"),('buy',"A.openSub({s:'buy'})"),('set',"A.openSub({s:'set'})")]:
            pg.evaluate("()=>{ closeSheet(); "+st+" }"); pg.wait_for_timeout(300); pg.screenshot(path=f'out/wk_{sf}_{nm}.png')
        pg.evaluate("()=>{ "+RENT2+" closeSheet(); A.go({tab:'sell'}) }"); pg.wait_for_timeout(500)
        pg.fill('#rfEvent','2026-12-01'); pg.wait_for_timeout(400); pg.screenshot(path=f'out/wk_{sf}_rentsell.png')
        r=pg.evaluate("()=>[...document.querySelectorAll('input[type=date]')].filter(i=>i.offsetParent).map(i=>{ const w=i.parentNode; return [i.id, w.querySelectorAll('.dfo').length, getComputedStyle(i).color, w.querySelector('.dfo')&&w.querySelector('.dfo').textContent] })")
        ok(f'[{sf}] كل خانة تاريخ فيها نص واحد (يوم/شهر/سنة)', r and all(x[1]==1 for x in r) and any(x[3]=='1/12/2026' for x in r), r)
        for nm,st in [('rhome',"A.go({tab:'home'})"),('rent',"A.openSub({s:'rent'})"),('ritems',"A.go({tab:'items'})")]:
            pg.evaluate("()=>{ closeSheet(); "+st+" }"); pg.wait_for_timeout(300); pg.screenshot(path=f'out/wk_{sf}_{nm}.png')
        try: pg.wait_for_load_state('networkidle',timeout=5000)
        except Exception: pass
        pg.wait_for_timeout(1500)  # نخلّي أي طلب شبكة جاري ينتهي قبل ما نسكّر الصفحة (سفاري بيعتبر الطلب المقطوع «access control» غلط)
        ctx.close()
    ok('بدون أخطاء على سفاري', not errs, errs[:5])
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) else 'FAIL'); b.close()
