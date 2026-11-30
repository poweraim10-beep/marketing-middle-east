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
        # محل قديم: 10 غرف (الافتراضي القديم) → بيصيروا 300
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.chg={on:1,slots:10,fee:2,cardN:10,cardP:15,seq:0,cseq:0}; S.charges=[]; S.chCards=[{id:S.nextId++,no:1,name:'سامي',phone:'0599888777',n:10,left:7,price:15,pm:'cash',ts:Date.now()-9e6}]; save(); tab='more'; sub='chg'; CHV='rooms'; render() }")
        r=pg.evaluate("()=>[chC().slots, document.querySelectorAll('.chgrid .chs').length, !!document.querySelector('.chgrid.chscr')]")
        ok(f'[{sf}] الغرف صاروا 300 (والشبكة بتنزل بسكرول)', r==[300,300,True], r)
        # استلام: أول غرفة فاضية لحالها، وبنكتب رقم غرفة
        pg.click('[data-act=chNew]'); pg.wait_for_timeout(150)
        ok(f'[{sf}] الاستلام بيختار أول غرفة فاضية لحاله', pg.evaluate("()=>CHSL===1&&$('#chSlN').value==='1'"))
        pg.fill('#chN','سامي'); pg.fill('#chP','0599888777'); pg.fill('#chI','401234567'); pg.fill('#chSlN','250'); pg.evaluate("()=>{ const c=$('#chUseCard'); if(c) c.checked=false }")
        pg.click('[data-act=chNewGo]'); pg.wait_for_timeout(200); pg.evaluate("()=>closeSheet()")
        ok(f'[{sf}] انحط بالغرفة 250', pg.evaluate("()=>S.charges[0].slot")==250)
        pg.evaluate("()=>{ S.charges.push({id:S.nextId++,no:0,slot:3,name:'سامي',phone:'0599888777',nid:'401234567',ts:Date.now()-5e8,fee:2,paid:1,pm:'cash',pts:Date.now()-5e8,out:Date.now()-4.9e8}); save(); render() }")
        # البحث برقم الجوال → صفحة الزبون
        pg.fill('#chQ','0599888777'); pg.wait_for_timeout(150)
        r=pg.evaluate("()=>{ const c=document.querySelector('#chRes .chcust'); return c&&[c.innerText.includes('سامي'), c.innerText.includes('لسا ما استلم'), c.innerText.includes('7 شحنة'), !!c.querySelector('[data-act=chPayAll]'), c.innerText.includes('عدد المرات')] }")
        ok(f'[{sf}] بحث برقم الجوال → صفحة الزبون (ما استلم، إله 7 شحنات، زر الدفع، عدد المرات)', r==[True,True,True,True,True], r)
        pg.fill('#chQ',''); pg.fill('#chQ','401234567'); pg.wait_for_timeout(150)
        ok(f'[{sf}] بحث بالهوية → نفس الصفحة', pg.evaluate("()=>!!document.querySelector('#chRes .chcust')"))
        # إضافة: كيبل 10
        pg.click('#chRes [data-act=chExtAdd]'); pg.wait_for_timeout(150); pg.click('[data-act=chExtPick][data-v="كيبل"]'); pg.fill('#chEA','10'); pg.click('[data-act=chExtGo]'); pg.wait_for_timeout(200)
        r=pg.evaluate("()=>{ const x=S.charges.find(y=>y.slot===250); return [chDue(x), chTot(x), document.querySelector('#chRes').innerText.includes('كيبل')] }")
        ok(f'[{sf}] الإضافة انحسبت: عليه 12 (شحن 2 + كيبل 10)', r==[12,12,True], r)
        pg.screenshot(path=f'/tmp/ch1_{sf}.png')
        # الدفع أول وبعدين التسليم
        pg.click('#chRes [data-act=chPayAll][data-m=cash]'); pg.wait_for_timeout(200)
        r=pg.evaluate("()=>{ const x=S.charges.find(y=>y.slot===250); return [chDue(x), x.paid, x.ext[0].paid, chIncome(sod())] }")
        ok(f'[{sf}] دفع كاش 12: خالص، والدخل زاد 12', r[0]==0 and r[1]==1 and r[2]==1 and r[3]==27, r)
        pg.click('#chRes [data-act=chOut]'); pg.wait_for_timeout(200)
        r=pg.evaluate("()=>{ const x=S.charges.find(y=>y.slot===250); return [!!x.out, !!document.querySelector('#chRes .chcust'), document.querySelector('#chRes').innerText.includes('ما إله أجهزة بالغرف')] }")
        ok(f'[{sf}] التسليم: استلم، وصفحة الزبون ضلت ظاهرة', r==[True,True,True], r)
        pg.screenshot(path=f'/tmp/ch2_{sf}.png')
        # زيادة الغرف براحته
        pg.evaluate("()=>{ CHV='set'; render() }"); pg.fill('#chSl','500'); pg.click('[data-act=chCfgSave]'); pg.wait_for_timeout(150)
        ok(f'[{sf}] زيادة الغرف لـ500', pg.evaluate("()=>[chC().slots,S.chg.slotsSet]")==[500,1])
        pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
