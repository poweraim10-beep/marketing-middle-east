from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import subprocess,time
subprocess.Popen('cd /home/claude/marketing-middle-east && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &',shell=True); time.sleep(1)
B0=open('promo4.py').read().split('B0=RENT2+"')[1].split('"\n')[0]
CHK="()=>{ const bad=[]; const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT); let n; while(n=w.nextNode()){ const t=n.nodeValue.trim(); if(/(^|[\\s>])(true|false|undefined|NaN|null|\\[object Object\\])($|[\\s<])/.test(t) && !n.parentNode.closest('script,style,pre')) bad.push(t.slice(0,60)) } return bad.slice(0,5) }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':390,'height':844}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1400); pg.evaluate(X)
    pg.evaluate("()=>{closeSheet(); LICREADY=false; S.suppliers[0].ledger.push({ts:Date.now(),amt:-50,note:'x'}); save()}")
    V=[]
    for mode in ['owner','cashier']:
        pg.evaluate(f"()=>{{S.mode='{mode}'; save()}}")
        for js in ["A.go({tab:'home'})","A.go({tab:'sell'})","A.go({tab:'items'})","A.go({tab:'debts'})","A.party({kind:'customers',id:S.customers[0].id})","A.party({kind:'customers',id:S.customers[1].id})","A.party({kind:'suppliers',id:S.suppliers[0].id})","A.editItem({id:S.items[0].id})","A.editItem({id:0})","A.debtNew({})","A.openSub({s:'menu'})","A.openSub({s:'perm'})","A.openSub({s:'sup'})","A.openSub({s:'exp'})","A.openSub({s:'log'})","A.openSub({s:'cash'})","A.openSub({s:'rep'})","A.openSub({s:'trash'})","A.openSub({s:'lab'})","saleSheet(S.sales[S.sales.length-1],'')"]:
            pg.evaluate("()=>{closeSheet(); try{"+js+"}catch(e){window.__e=String(e)}}"); pg.wait_for_timeout(150)
            bad=pg.evaluate(CHK); has_old=pg.evaluate("()=>!!document.querySelector('#oldAmt')")
            if bad: V.append((mode,js,bad))
            if js.startswith("A.party") and 'customers' in js: print(mode, 'customer page add-old-debt card:', has_old)
            if js.startswith("A.party") and 'suppliers' in js: print(mode, 'supplier page add-old-debt card:', has_old)
    pg.evaluate("()=>{S.mode='owner'; save(); closeSheet(); "+RENT2+B0+"}"); pg.wait_for_timeout(400)
    for js in ["A.go({tab:'home'})","A.go({tab:'sell'})","A.rpkOpen({})","A.rPg({s:'rday',v:'0'})","A.rPg({s:'rday',v:'1'})","A.rPg({s:'rlate'})","A.rPg({s:'rrecv'})","A.rPg({s:'rids'})","A.rPg({s:'rcan'})","A.rPg({s:'rwork'})","A.rentView({id:S.rentals[0].id})","A.rentView({id:S.rentals[2].id})","A.rentOut({id:S.rentals[2].id})","A.rentBack({id:S.rentals[1].id})","A.dressEdit({id:S.dresses[0].id})","A.go({tab:'debts'})","A.openSub({s:'rent'})","A.wkPick()","A.idFind({})"]:
        pg.evaluate("()=>{closeSheet(); A.rpkClose&&A.rpkClose(); try{"+js+"}catch(e){window.__e=String(e)}}"); pg.wait_for_timeout(150)
        bad=pg.evaluate(CHK)
        if bad: V.append(('rent',js,bad))
    print('JUNK:', V or 'none'); print('errors:', errs, pg.evaluate("()=>window.__e||''")); b.close()
