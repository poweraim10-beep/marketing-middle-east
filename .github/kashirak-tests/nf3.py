# بيع فستان للبيع بمحل الفساتين، من الشاشة نفسها (ضغط أزرار حقيقي)
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import subprocess,time
subprocess.Popen('cd /home/claude/marketing-middle-east && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &',shell=True); time.sleep(1)
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for dark in (0,1):
        sf='dark' if dark else 'light'
        pg=b.new_page(viewport={'width':390,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{closeSheet(); LICREADY=false; "+RENT2+" closeSheet(); expMayKeep=()=>true; S.items.push({id:9001,name:'فستان خطوبة أبيض',price:350,cost:200,qty:2,cat:'rd_sale',min:1}); save(); A.go({tab:'home'}) }")
        ok(f'[{sf}] rent mode on', pg.evaluate("()=>rentMode()"))
        pg.click('.qg5 .qk:nth-child(3)'); pg.wait_for_timeout(200)
        pg.click('[data-act=dSell][data-id="9001"]'); pg.wait_for_timeout(300)
        r=pg.evaluate("()=>[!!document.querySelector('#sheet.open [data-act=dSellGo]'), document.querySelector('#sheet').innerText.includes('فستان خطوبة أبيض')]")
        ok(f'[{sf}] تضغط على الفستان → شاشة البيع', all(r), r)
        pg.screenshot(path=f'/tmp/s_{sf}.png')
        n0=pg.evaluate("()=>S.sales.length")
        pg.click('[data-act=dSellGo]'); pg.wait_for_timeout(500)
        r=pg.evaluate("([n0])=>[S.sales.length-n0, itemById(9001).qty, S.sales.at(-1)&&S.sales.at(-1).total]",[n0])
        ok(f'[{sf}] إتمام البيع: انسجلت بيعة، والكمية نقصت', r[0]==1 and r[1]==1, r)
        pg.evaluate("()=>closeSheet()")
        pg.click('.fab'); pg.wait_for_timeout(200)
        ok(f'[{sf}] زر «حجز» تحت بيفتح شاشة الحجز', pg.evaluate("()=>tab==='sell'&&!document.querySelector('#view [data-act=checkout]')"))
        pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
