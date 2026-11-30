from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
UA='Mozilla/5.0 (Linux; Android 14; SM-A145F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36'
with sync_playwright() as p:
    errs=[]
    for mode in ('allow','deny'):
        args=['--no-sandbox','--use-fake-device-for-media-stream']+(['--use-fake-ui-for-media-stream'] if mode=='allow' else [])
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=args)
        for sf in ('light','dark'):
            ctx=b.new_context(viewport={'width':390,'height':844},color_scheme=sf,user_agent=UA)
            if mode=='allow': ctx.grant_permissions(['camera'],origin='http://localhost:8765')
            pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
            pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
            pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
            if mode=='deny': pg.evaluate("()=>{ window.BarcodeDetector=class{ static async getSupportedFormats(){return ['ean_13']} async detect(){return []} }; navigator.mediaDevices.getUserMedia=async()=>{ throw Object.assign(new Error('denied'),{name:'NotAllowedError'}) } }")
            pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.rentOn=0; tab='more'; sub='set'; render() }"); pg.wait_for_timeout(200)
            pg.get_by_text('قارئ الباركود والمسح',exact=True).first.click(); pg.wait_for_timeout(250)
            has=pg.evaluate("()=>{ const b=document.querySelector('[data-act=camPermAsk]'); return !!b&&b.offsetParent!==null }")
            ok(f'[{mode}/{sf}] قسم إذن الكاميرا بالإعدادات', has)
            pg.evaluate("()=>document.querySelector('.cpermc').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
            st0=pg.evaluate("()=>document.querySelector('#camPermSt').textContent")
            pg.screenshot(path=f'/tmp/cam_{mode}_{sf}.png')
            pg.click('[data-act=camPermAsk]'); pg.wait_for_timeout(1200)
            if mode=='allow':
                r=pg.evaluate("()=>[document.querySelector('#camPermSt')&&document.querySelector('#camPermSt').textContent, !!document.querySelector('#sheet.open')]")
                ok(f'[allow/{sf}] الكاميرا اشتغلت، والحالة «مسموح»', r[0]=='✓ مسموح' and not r[1], (st0,r))
            else:
                t=pg.evaluate("()=>document.querySelector('#sheet.open')?document.querySelector('#sheet.open').innerText:''")
                ok(f'[deny/{sf}] مرفوض: بتطلع خطوات أندرويد (Chrome ← إعدادات المواقع)', 'إعدادات المواقع' in t and 'Chrome' in t and 'جرّب الكاميرا مرة ثانية' in t, t[:90])
                pg.screenshot(path=f'/tmp/camh_{sf}.png')
                pg.evaluate("()=>{ closeSheet(); tab='sell'; sub=''; S.liveCam=true; LIVE.err=0; render() }"); pg.wait_for_timeout(1200)
                m=pg.evaluate("()=>(document.querySelector('#liveMsg')||{}).textContent||''")
                ok(f'[deny/{sf}] رسالة شاشة البيع بتدل على الإعدادات', 'قارئ الباركود والمسح' in m, m[:120])
            ctx.close()
        b.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL')
