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
        pg.evaluate("""()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; const n=Date.now(); window.__open=[]; window.open=u=>window.__open.push(u);
          S.chg={on:1,slots:300,fee:2,cardN:10,cardP:15,seq:5,cseq:0,slotsSet:1}; S.chCards=[];
          S.charges=[{id:7701,no:1,slot:5,name:'أحمد',phone:'0591111111',ts:n-3e6,fee:2,paid:1,pm:'cash',pts:n-3e6,out:0},{id:7702,no:2,slot:9,name:'سامي',phone:'0592222222',ts:n-2e6,fee:3,paid:0,out:0,kind:'بطارية'},{id:7703,no:3,slot:12,name:'هبة',phone:'0593333333',ts:n-1e6,fee:2,paid:1,pm:'app',pts:n-1e6,out:n-5e5}];
          save(); tab='more'; sub='chg'; CHV='rooms'; render() }""")
        r=pg.evaluate("()=>{ const t=document.querySelector('#view').innerText; return [!!document.querySelector('.chst'), [...document.querySelectorAll('.chqb b')].map(x=>x.innerText)] }")
        ok(f'[{sf}] الواجهة: ملخص فوق + 6 أزرار سريعة', r[0] and r[1]==['استلام جهاز','تسليم جهاز','يوم جديد','السجل اليومي','بيع بطاقة','ملخص اليوم'], r)
        r=pg.evaluate("()=>[...document.querySelectorAll('.chst b')].map(x=>x.innerText)")
        ok(f'[{sf}] الملخص: دخل 4 (2 كاش + 2 تطبيق)، بالغرف 2، عليهم 1، استلمنا 3 · سلّمنا 1', '4.00' in r[0] and r[1].startswith('2') and r[2]=='1' and r[3]=='3 · 1', r)
        pg.screenshot(path=f'/tmp/h1_{sf}.png')
        # فلتر الغرف
        pg.click('[data-act=chRoomF][data-v=busy]'); n1=pg.evaluate("()=>document.querySelectorAll('.chgrid .chs').length")
        pg.click('[data-act=chRoomF][data-v=due]'); n2=pg.evaluate("()=>document.querySelectorAll('.chgrid .chs').length")
        pg.click('[data-act=chRoomF][data-v=all]'); n3=pg.evaluate("()=>document.querySelectorAll('.chgrid .chs').length")
        ok(f'[{sf}] فلتر الغرف: المشغولة 2، عليهم مصاري 1، الكل 300', [n1,n2,n3]==[2,1,300], [n1,n2,n3])
        pg.click('.chqb[data-act=chFind]'); pg.wait_for_timeout(150)
        ok(f'[{sf}] «تسليم جهاز» بيروح للبحث', pg.evaluate("()=>document.activeElement&&document.activeElement.id==='chQ'"))
        pg.click('.chqb[data-act=chNew]'); pg.wait_for_timeout(150)
        ok(f'[{sf}] «استلام جهاز» بيفتح الاستلام', pg.evaluate("()=>!!document.querySelector('#sheet.open [data-act=chNewGo]')")); pg.evaluate("()=>closeSheet()")
        # يوم جديد
        pg.click('.chqb[data-act=chNewDay]'); pg.wait_for_timeout(150)
        r=pg.evaluate("()=>{ const t=document.querySelector('#sheet').innerText; return [t.includes('4.00'), t.includes('ولا إشي بينمسح')] }")
        ok(f'[{sf}] «يوم جديد» بيعرض ملخص اليوم قبل التسكير', all(r), r)
        pg.screenshot(path=f'/tmp/h2_{sf}.png')
        pg.click('[data-act=chNewDayGo]'); pg.wait_for_timeout(200)
        r=pg.evaluate("()=>[S.chg.days.length, !!S.chg.dayStart, [...document.querySelectorAll('.chst b')].map(x=>x.innerText), document.querySelector('.chtd').innerText, S.charges.length]")
        ok(f'[{sf}] بعد اليوم الجديد: صفحة نظيفة (دخل 0، استلمنا 0)، الغرف زي ما هي، والبيانات كلها موجودة', r[0]==1 and r[1] and '0.00' in r[2][0] and r[2][1].startswith('2') and r[2][3]=='0 · 0' and 'رقم 2' in r[3] and r[4]==3, r)
        # شغل باليوم الجديد
        pg.evaluate("()=>{ const x=S.charges.find(y=>y.id===7702); A.chPayAll({id:x.id,m:'cash'}); A.chOut({id:x.id}) }"); pg.wait_for_timeout(150)
        r=pg.evaluate("()=>[...document.querySelectorAll('.chst b')].map(x=>x.innerText)")
        ok(f'[{sf}] الدفع والتسليم باليوم الجديد بينحسبوا فيه (دخل 3، سلّمنا 1)', '3.00' in r[0] and r[3]=='0 · 1', r)
        # السجل اليومي بالأيام
        pg.click('.chqb[data-act=chTab][data-v=day]'); pg.wait_for_timeout(150)
        r=pg.evaluate("()=>document.querySelector('#view').innerText.includes('يوم رقم 2')")
        pg.click('[data-act=chDayI][data-v="0"]'); pg.wait_for_timeout(150)
        r2=pg.evaluate("()=>{ const t=document.querySelector('#view').innerText; return [t.includes('يوم رقم 1'), [...document.querySelectorAll('.tile .val')].map(x=>x.innerText).slice(0,3)] }")
        ok(f'[{sf}] السجل: اليوم 2 الحالي، واليوم 1 فيه دخله 4 واستلمنا 3 وسلّمنا 1', r and r2[0] and '4.00' in r2[1][0] and r2[1][1]=='3' and r2[1][2]=='1', [r,r2])
        pg.screenshot(path=f'/tmp/h3_{sf}.png')
        pg.click('[data-act=chDayList]'); pg.wait_for_timeout(150)
        ok(f'[{sf}] «كل الأيام» قائمة باليومين', pg.evaluate("()=>document.querySelectorAll('#sheet [data-act=chDayGo]').length")==2)
        pg.evaluate("()=>closeSheet()")
        pg.click('[data-act=chDaySum]'); w=pg.evaluate("()=>decodeURIComponent(window.__open.at(-1)||'')")
        ok(f'[{sf}] ملخص اليوم 1 على واتساب', 'استلمنا: 3' in w and 'الدخل: 4' in w, w[:120])
        pg.evaluate("()=>{ tab='home'; CHV='rooms'; render() }")
        ok(f'[{sf}] رئيسية نقطة الشحن بتحسب دخل اليوم الحالي (3)', '3.00' in pg.evaluate("()=>(document.querySelector('#view .chtop .chst .hl b')||{}).innerText||''"))
        pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
