from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for dark in (0,1):
        sf='dark' if dark else 'light'
        pg=b.new_page(viewport={'width':390,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.chg={on:1,slots:300,fee:2,cardN:10,cardP:15,seq:0,cseq:0,slotsSet:1}; S.charges=[]; S.chCards=[]; save(); tab='home'; sub=''; render() }")
        ok(f'[{sf}] تفعيل نقطة الشحن = البرنامج كله نقطة شحن (حتى لو عنده مبيعات قديمة)', pg.evaluate("()=>chMode()&&progOf()==='charge'"))
        r=pg.evaluate("()=>[...document.querySelectorAll('#view .chq .chqb b')].map(x=>x.innerText)")
        ok(f'[{sf}] رئيسية نقطة الشحن فيها الأزرار الستة (مرة وحدة)', r==['استلام جهاز','تسليم جهاز','يوم جديد','السجل اليومي','بيع بطاقة','ملخص اليوم'], r)
        ok(f'[{sf}] ما في كرت محل جوا نقطة الشحن', not pg.evaluate("()=>!!document.querySelector('.chhome')"))
        pg.screenshot(path=f'/tmp/hc_{sf}.png')
        acts=[('chNew',"!!document.querySelector('#sheet.open [data-act=chNewGo]')"),('chNewDay',"!!document.querySelector('#sheet.open [data-act=chNewDayGo]')"),('chTab',"CHV==='day'"),('chCardNew',"!!document.querySelector('#sheet.open [data-act=chCardGo]')")]
        for a,chk in acts:
            pg.evaluate("()=>{ closeSheet(); CHV='rooms'; tab='home'; sub=''; render() }")
            pg.click(f'#view .chq [data-act={a}]'); pg.wait_for_timeout(200)
            ok(f'[{sf}] زر {a} بيشتغل', pg.evaluate("()=>"+chk))
        pg.evaluate("()=>{ closeSheet(); CHV='rooms'; render() }")
        ok(f'[{sf}] ما في رابط «نقطة شحن بس»', not pg.evaluate("()=>!!document.querySelector('[data-v=only]')"))
        pg.evaluate("()=>{ closeSheet(); S.chg.on=0; save(); tab='home'; sub=''; render() }")
        ok(f'[{sf}] بعد الإلغاء: سوبر ماركت، وبدون كرت نقطة الشحن', pg.evaluate("()=>!chMode()&&!document.querySelector('.chhome')&&[...document.querySelectorAll('#nav button')].some(b=>b.innerText.includes('الأصناف'))"))
        pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
