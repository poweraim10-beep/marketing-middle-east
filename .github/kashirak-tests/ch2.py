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
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.chg={on:1,slots:300,fee:2,cardN:10,cardP:15,seq:0,cseq:0,slotsSet:1}; S.charges=[{id:S.nextId++,no:0,slot:9,name:'قديم',phone:'0597000000',ts:Date.now()-3e6,fee:2,paid:0,out:0}]; S.chCards=[]; save(); tab='more'; sub='chg'; CHV='rooms'; render() }")
        ok(f'[{sf}] الشحنات القديمة بتنعرض «جوال»', pg.evaluate("()=>chKind(S.charges[0])==='جوال'"))
        pg.click('.chqb[data-act=chNew]'); pg.wait_for_timeout(150)
        pg.screenshot(path=f'/tmp/k1_{sf}.png')
        pg.click('[data-act=chKind][data-v="بطارية"]'); pg.fill('#chN','أبو سمير'); pg.fill('#chP','0599222333'); pg.click('[data-act=chNewGo]'); pg.wait_for_timeout(200)
        t=pg.evaluate("()=>document.querySelector('#sheet .chtk').innerText")
        ok(f'[{sf}] بطارية: انحفظت، والورقة «ورقة استلام بطارية»', pg.evaluate("()=>S.charges.at(-1).kind")=='بطارية' and 'ورقة استلام بطارية' in t, t[:60])
        pg.evaluate("()=>closeSheet()")
        pg.click('.chqb[data-act=chNew]'); pg.wait_for_timeout(150)
        pg.click('[data-act=chKind][data-v=""]'); pg.fill('#chN','أبو سمير'); pg.fill('#chP','0599222333'); pg.click('[data-act=chNewGo]'); pg.wait_for_timeout(150)
        ok(f'[{sf}] «شي ثاني» بدون كتابة ما بيقبل', pg.evaluate("()=>!!document.querySelector('#sheet.open [data-act=chNewGo]')"))
        pg.fill('#chKo','راوتر'); pg.click('[data-act=chNewGo]'); pg.wait_for_timeout(150); pg.evaluate("()=>closeSheet()")
        ok(f'[{sf}] «شي ثاني»: راوتر', pg.evaluate("()=>S.charges.at(-1).kind")=='راوتر')
        pg.click('.chqb[data-act=chNew]'); pg.wait_for_timeout(150); pg.fill('#chN','زبون جوال'); pg.click('[data-act=chNewGo]'); pg.wait_for_timeout(150); pg.evaluate("()=>closeSheet()")
        ok(f'[{sf}] بدون اختيار = جوال (وما بينحفظ حقل زيادة)', pg.evaluate("()=>!('kind' in S.charges.at(-1))&&chKind(S.charges.at(-1))==='جوال'"))
        pg.fill('#chQ','0599222333'); pg.wait_for_timeout(150)
        r=pg.evaluate("()=>{ const t=document.querySelector('#chRes').innerText; return [t.includes('بطارية'), t.includes('راوتر'), t.includes('أجهزته هلأ عندنا (2)'), t.includes('تسليم بطارية')] }")
        ok(f'[{sf}] صفحة الزبون: الجهازين بأنواعهم', all(r), r)
        pg.screenshot(path=f'/tmp/k2_{sf}.png')
        pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
