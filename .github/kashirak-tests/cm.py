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
        # نقطة شحن جديدة بدون مبيعات (زي محل الزبون)
        pg.evaluate("""()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.sales=[]; const n=Date.now();
          S.chg={on:1,slots:300,fee:2,cardN:10,cardP:15,seq:5,cseq:0,slotsSet:1}; S.chCards=[];
          S.charges=[{id:7701,no:1,slot:5,name:'أحمد',phone:'0591111111',ts:n-3e6,fee:2,paid:1,pm:'cash',pts:n-3e6,out:0},{id:7702,no:2,slot:9,name:'سامي',phone:'0592222222',nid:'400111222',ts:n-2e6,fee:3,paid:0,out:0,kind:'بطارية'},{id:7703,no:3,slot:12,name:'سامي',phone:'0592222222',ts:n-9e7,fee:2,paid:1,pm:'cash',pts:n-9e7,out:n-8e7}];
          save(); tab='home'; sub=''; render() }""")
        ok(f'[{sf}] محل بدون مبيعات ونقطة شحن مفعّلة = وضع نقطة الشحن', pg.evaluate("()=>chMode()"))
        r=pg.evaluate("()=>[!!document.querySelector('#view .chq'), [...document.querySelectorAll('#nav button')].map(b=>b.innerText.trim())]")
        ok(f'[{sf}] الرئيسية = نقطة الشحن، والأزرار تحت لنقطة الشحن', r[0] and r[1]==['الرئيسية','السجل','الزبائن','بطاقات','مصاريف','المزيد','استلام'], r)
        pg.screenshot(path=f'/tmp/cm1_{sf}.png')
        # ما في إشي محل بالأزرار
        t=pg.evaluate("()=>document.querySelector('#nav').innerText")
        ok(f'[{sf}] ما في بيع/أصناف/مشتريات/ديون تحت', not any(w in t for w in ['بيع','الأصناف','مشتريات','الديون']), t)
        pg.click('#nav .fab'); pg.wait_for_timeout(150)
        ok(f'[{sf}] الزر الوسط = استلام جهاز', pg.evaluate("()=>!!document.querySelector('#sheet.open [data-act=chNewGo]')")); pg.evaluate("()=>closeSheet()")
        pg.click('#nav [data-act=chNav][data-v=cust]'); pg.wait_for_timeout(150)
        r=pg.evaluate("()=>{ const t=document.querySelector('#view').innerText; return [t.includes('سامي'), t.includes('أحمد'), t.includes('2 مرة'), t.includes('عليه 3')] }")
        ok(f'[{sf}] الزبائن: كل زبون مرة وحدة، عدد مراته، وعليه قديش', all(r), r)
        pg.screenshot(path=f'/tmp/cm2_{sf}.png')
        pg.fill('#chCQ','0592'); pg.wait_for_timeout(100)
        ok(f'[{sf}] بحث الزبائن', pg.evaluate("()=>{ const t=document.querySelector('#view').innerText; return t.includes('سامي')&&!t.includes('أحمد') }"))
        pg.click('#view [data-act=chCust]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] الضغط على الزبون بيفتح صفحته', pg.evaluate("()=>!!document.querySelector('#chRes .chcust')&&tab==='home'"))
        pg.click('#nav [data-act=chNav][data-v=day]'); pg.wait_for_timeout(100)
        ok(f'[{sf}] السجل من تحت', pg.evaluate("()=>CHV==='day'&&!!document.querySelector('.chday')"))
        pg.click('#nav [data-act=chNav][data-v=cards]'); pg.wait_for_timeout(100)
        ok(f'[{sf}] البطاقات من تحت', pg.evaluate("()=>CHV==='cards'&&!!document.querySelector('[data-act=chCardNew]')"))
        pg.click('#nav [data-act=openSub][data-s=exp]'); pg.wait_for_timeout(100)
        ok(f'[{sf}] المصروفات من تحت', pg.evaluate("()=>tab==='more'&&sub==='exp'"))
        # المزيد
        pg.click('#nav [data-act=go][data-tab=more]'); pg.wait_for_timeout(150)
        t=pg.evaluate("()=>document.querySelector('#view').innerText")
        ok(f'[{sf}] المزيد: قسم نقطة الشحن، وبدون المشتريات/الموردين/سجل المبيعات/الأصناف', 'نقطة الشحن' in t and 'الغرف والاستلام' in t and not any(w in t for w in ['المشتريات','الموردين','سجل المبيعات','ملصقات الباركود','كتالوج واتساب','الشيكات','نقاط الولاء']) and 'المصروفات' in t and 'تسجيل خروج' not in 'x', [w for w in ['المشتريات','الموردين','سجل المبيعات'] if w in t])
        pg.screenshot(path=f'/tmp/cm3_{sf}.png')
        pg.click('#view [data-act=chNavS]'); pg.wait_for_timeout(150)
        ok(f'[{sf}] من المزيد ← إعدادات نقطة الشحن', pg.evaluate("()=>CHV==='set'&&tab==='home'&&!!document.querySelector('[data-act=chOff]')"))
        # المحاولة تروح لشاشة محل (بيع/أصناف) بترجع لنقطة الشحن
        pg.evaluate("()=>{ A.go({tab:'items'}) }"); ok(f'[{sf}] الأصناف ما بتطلع بوضع نقطة الشحن', pg.evaluate("()=>!!document.querySelector('#view .chmh')"))
        # الإلغاء: بيرجع سوبر ماركت كامل، والبيانات محفوظة
        pg.evaluate("()=>{ A.chNav({v:'set'}) }"); pg.click('[data-act=chOff]'); pg.wait_for_timeout(200)
        r=pg.evaluate("()=>[chMode(), [...document.querySelectorAll('#nav button')].map(b=>b.innerText.trim()).join(','), S.charges.length]")
        ok(f'[{sf}] إلغاء التفعيل بيرجع السوبر ماركت كامل، وسجلات الشحن محفوظة', r[0]==False and 'الأصناف' in r[1] and r[2]==3, r)
        pg.evaluate("()=>{ S.chg.on=1; save(); render() }")
        ok(f'[{sf}] وإعادة التفعيل بترجع نقطة الشحن ببياناتها', pg.evaluate("()=>chMode()&&!!document.querySelector('#view .chmh')&&S.charges.length===3"))
        pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
