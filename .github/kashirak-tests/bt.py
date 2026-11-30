from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':390,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1400)
    pg.evaluate("()=>{closeSheet();LICREADY=false;A.openSub({s:'buy'});document.querySelectorAll('.hhint').forEach(e=>e.remove())}"); pg.wait_for_timeout(300)
    n=pg.evaluate("()=>S.items.slice(0,3).map(i=>i.name)"); q0=pg.evaluate("()=>S.items.slice(0,3).map(i=>i.qty)")
    for k,nm in enumerate(n):
        if k: pg.evaluate("()=>A.btAdd()"); pg.wait_for_timeout(150)
        pg.fill(f'.bti[data-k="{k}"]',nm); pg.wait_for_timeout(100); pg.fill(f'.btq[data-k="{k}"]',str(5*(k+1)))
    pg.wait_for_timeout(200); pg.evaluate("()=>document.querySelector('.btc').scrollIntoView({block:'center'})"); pg.screenshot(path='bt1.png')
    pg.evaluate("()=>A.btSave()"); pg.wait_for_timeout(300)
    print(n,q0, pg.evaluate("()=>[S.items.slice(0,3).map(i=>i.qty), S.purchases.slice(-3).map(p=>[p.name,p.qty,p.total])]"), errs)
    pg.evaluate("()=>{A.openSub({s:'lab'})}"); pg.wait_for_timeout(200); pg.evaluate("()=>A.labGen()"); pg.wait_for_timeout(300)
    print(pg.evaluate("()=>[S.items.filter(i=>!eanValid(i.barcode||'')).length, Object.keys(LABS).length, S.items.filter(i=>String(i.barcode).startsWith('209')).every(i=>eanValid(i.barcode))]"))
    pg.evaluate("()=>{window.print=()=>{window._pr=document.querySelectorAll('#printArea .lb').length}; A.labN({id:S.items[0].id,d:2}); scrollTo(0,0)}"); pg.wait_for_timeout(200); pg.screenshot(path='lb1.png')
    pg.evaluate("()=>A.labPrint()"); print('labels',pg.evaluate("()=>window._pr"), errs)
    b.close()
