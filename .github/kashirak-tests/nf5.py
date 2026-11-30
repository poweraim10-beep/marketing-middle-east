from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import base64
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for dark,style in ((0,''),(1,'paper')):
        sf='dark' if dark else 'light'
        pg=b.new_page(viewport={'width':390,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("([st])=>{closeSheet(); LICREADY=false; "+RENT2+" closeSheet(); expMayKeep=()=>true; S.rentCfg=Object.assign(S.rentCfg||{},{style:st}); S.items.push({id:9101,name:'فستان سهرة ذهبي',price:450,cost:250,qty:3,cat:'rd_sale',min:0,dcode:'G7',dsize:'40',dcolor:'ذهبي'}); save(); A.go({tab:'home'}) }",[style])
        pg.click('.qg5 .qk:nth-child(3)'); pg.wait_for_timeout(150); pg.click('[data-act=dSell][data-id="9101"]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] خانة ملاحظات موجودة، وخيارات التحويل مخفية للكاش', pg.evaluate("()=>!!document.querySelector('#dsNote')&&document.querySelector('#dsApp').hidden"))
        pg.click('[data-act=dSellM][data-v=app]'); pg.wait_for_timeout(100)
        w=pg.evaluate("()=>[!document.querySelector('#dsApp').hidden,[...document.querySelectorAll('[data-act=dSellW]')].map(b=>b.dataset.m)]")
        ok(f'[{sf}] تحويل → بيطلع بنك فلسطين / جوال باي / بال باي واسم صاحب الحساب', w[0] and 'بنك فلسطين' in w[1] and 'جوال باي' in w[1] and 'PalPay' in w[1] and pg.evaluate("()=>!!document.querySelector('#dsPy')"), w)
        pg.screenshot(path=f'/tmp/t1_{sf}.png')
        pg.click('[data-act=dSellW][data-m="جوال باي"]'); pg.fill('#dsN','سلمى'); pg.fill('#dsP','0599123123'); pg.fill('#dsNote','تقصير الطول 3 سم')
        pg.click('[data-act=dSellGo]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] بدون اسم صاحب الحساب ما بيكمل', pg.evaluate("()=>!!document.querySelector('#sheet.open [data-act=dSellGo]')"))
        pg.fill('#dsPy','أحمد سالم'); pg.click('[data-act=dSellGo]'); pg.wait_for_timeout(1500)
        r=pg.evaluate("()=>{ const s=S.sales.at(-1); return [s.appMethod,s.payer,s.note,s.dsale,payOf(s).app,s.total, !!document.querySelector('#dsImg img')] }")
        ok(f'[{sf}] انحفظ: جوال باي، باسم أحمد سالم، الملاحظة، والسند طلع صورة', r==['جوال باي','أحمد سالم','تقصير الطول 3 سم',1,450,450,True], r)
        src=pg.evaluate("()=>{ const i=document.querySelector('#dsImg img'); return i&&i.src }")
        if src: open(f'/tmp/rc_{style or "std"}.jpg','wb').write(base64.b64decode(src.split(',')[1]))
        pg.screenshot(path=f'/tmp/t2_{sf}.png')
        r=pg.evaluate("()=>{ const s=S.sales.at(-1); closeSheet(); A.sale({id:s.id}); return !!document.querySelector('#sheet [data-act=dSaleRcpt]') }")
        ok(f'[{sf}] من تفاصيل الفاتورة بترجع لسند القبض', r)
        pg.evaluate("async()=>{ const s=S.sales.at(-1); closeSheet(); await A.prOpen({k:'ds',id:s.id}) }"); pg.wait_for_timeout(600)
        ok(f'[{sf}] الطباعة بتاخد نفس السند', pg.evaluate("()=>!!(PRJ&&PRJ.src&&PRJ.src.startsWith('data:image'))"))
        pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
