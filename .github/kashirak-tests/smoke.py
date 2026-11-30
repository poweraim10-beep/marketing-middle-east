from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
SC=["A.go({tab:'home'})","A.go({tab:'sell'})","A.go({tab:'items'})","A.go({tab:'debts'})","A.go({tab:'staff'})","A.openSub({s:'acc'})","A.openSub({s:'buy'})","A.openSub({s:'chq'})","A.openSub({s:'exp'})","A.openSub({s:'late'})","A.openSub({s:'log'})","A.openSub({s:'payroll'})","A.openSub({s:'pexp'})","A.openSub({s:'rep'})","A.openSub({s:'sup'})","A.openSub({s:'help'})","A.go({tab:'more'})","A.openSub({s:'cash'})","A.openSub({s:'acct'})","A.openSub({s:'set'})","A.trfOpen()","A.printSale({id:S.sales[S.sales.length-1].id})","A.sale({id:S.sales[S.sales.length-1].id})","A.cloudLogin()","A.chPitch()","S.chg={on:1,slots:10,fee:2};A.openSub({s:'chg'})","S.chg={on:1,slots:10,fee:2};A.openSub({s:'chg'});A.chTab({v:'day'})","S.chg={on:1,slots:10,fee:2};A.openSub({s:'chg'});A.chTab({v:'cards'})","S.chg={on:1,slots:10,fee:2};A.openSub({s:'chg'});A.chTab({v:'set'})","S.chg={on:1,slots:10,fee:2};A.chNew({})","A.openSub({s:'biz'})","S.chg={on:1};A.go({tab:'home'})","A.trashOpen()","A.gsOpen()","A.supOrder()",
 RENT2+"A.go({tab:'home'})",RENT2+"A.go({tab:'sell'})",RENT2+"A.openSub({s:'rent'})",RENT2+"A.openSub({s:'rent'});A.rentTab({v:'inv'})",RENT2+"A.openSub({s:'rent'});A.rentTab({v:'date'})",RENT2+"A.openSub({s:'rent'});A.rentTab({v:'dress'})",RENT2+"A.openSub({s:'rent'});A.rentTab({v:'set'})",RENT2+"A.openSub({s:'rent'});A.rcptEdit()",RENT2+"A.go({tab:'debts'})",RENT2+"A.openSub({s:'rent'});A.rentTab({v:'date'});A.rdMode({v:'month'})",RENT2+"const r=S.rentals[0];A.rentView({id:r.id})",RENT2+"const r=S.rentals.find(x=>x.st==='booked');A.rentPost({id:r.id})",RENT2+"const r=S.rentals.find(x=>x.st==='booked');A.rentCancel({id:r.id})"]
for scheme in ['light','dark']:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':844},color_scheme=scheme); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
    pg.on('console',lambda m: errs.append('console:'+m.text[:150]) if m.type=='error' and 'Failed to load resource' not in m.text and 'net::' not in m.text else None)
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1500)
    for st in SC:
        n=len(errs)
        try: pg.evaluate("()=>{"+X+"closeSheet();LICREADY=false;"+st+"}"); pg.wait_for_timeout(350)
        except Exception as e: errs.append('EVAL '+str(e)[:150])
        if len(errs)>n: print(scheme,'|',st[-60:],'=>',errs[n:])
    print(scheme,'total errors',len(errs), 'overflow', pg.evaluate('()=>document.documentElement.scrollWidth'))
    b.close()
