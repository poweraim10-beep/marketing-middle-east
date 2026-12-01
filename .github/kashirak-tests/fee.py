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
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.rentOn=0; S.chg={on:1,slots:300,fee:2,seq:0,cseq:0,slotsSet:1,kfee:{'بطارية':5}}; S.charges=[]; save(); CHV='rooms'; tab='home'; sub=''; render(); window.open=()=>{} }")
        pg.click('#nav .fab'); pg.wait_for_timeout(200)
        vis=pg.evaluate("()=>{ const r=document.querySelector('#chF').getBoundingClientRect(); return r.top>0&&r.bottom<innerHeight }")
        ok(f'[{sf}] خانة السعر ظاهرة فوق بدون سكرول', vis); pg.screenshot(path=f'/tmp/fee_{sf}.png')
        pg.click('[data-act=chKind][data-v=بطارية]'); ok(f'[{sf}] سعر البطارية الافتراضي بيتعبى', pg.input_value('#chF')=='5')
        n0=pg.evaluate("()=>S.charges.length"); pg.fill('#chF','7.5'); pg.fill('#chN','زبون'); pg.fill('#chP','0599111222'); pg.click('[data-act=chNewGo]'); pg.wait_for_function(f"()=>S.charges.length>{n0}",timeout=8000); pg.wait_for_timeout(200)
        ok(f'[{sf}] السعر اللي كتبه انحفظ (7.5)', pg.evaluate("()=>S.charges.at(-1).fee")==7.5)
        pg.evaluate("()=>{ closeSheet(); A.chNew({}) }"); pg.check('#chPd'); n1=pg.evaluate("()=>S.charges.length"); pg.fill('#chF','4'); pg.fill('#chN','ب'); pg.click('[data-act=chNewGo]'); pg.wait_for_function(f"()=>S.charges.length>{n1}",timeout=8000); pg.wait_for_timeout(200)
        ok(f'[{sf}] «دفع هلأ» لسا شغال', pg.evaluate("()=>[S.charges.at(-1).fee,S.charges.at(-1).paid]")==[4,1])
        pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
