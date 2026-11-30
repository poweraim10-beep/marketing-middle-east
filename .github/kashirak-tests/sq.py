# بحث الحجوزات: الاسم، الجوال (حتى بالأرقام العربية)، الهوية، رقم الحجز، كود الفستان واسمه — بكل الحجوزات مش بس التبويب المختار
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for sf,vw in (('light',1280),('dark',390)):
        pg=b.new_page(viewport={'width':vw,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("""()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; """+RENT2+""" closeSheet();
          const d=S.dresses[0]; d.code='Z6'; d.name='مكسم كتف دلع';
          S.rentals.push({id:S.nextId++,no:26,dressId:d.id,ex:[],dname:d.name,cname:'علي العبادله',cphone:'0599123456',cidNo:'400123987',event:ymd(Date.now()+20*DAY+12*36e5),pick:ymd(Date.now()+19*DAY+12*36e5),ret:ymd(Date.now()+21*DAY+12*36e5),price:300,ins:0,pays:[],st:'booked',created:Date.now()});
          save(); RENTF='today'; RENTV='book'; RENTQ=''; A.openSub({s:'rent'}) }""")
        pg.wait_for_timeout(300)
        def srch(q):
            pg.fill('#rentQ',q); pg.wait_for_timeout(250)
            return pg.evaluate("()=>(document.querySelector('#rentL')||document.querySelector('#view')).innerText.includes('علي العبادله')")
        for q,nm in [('علي','الاسم'),('العباد','جزء من الاسم'),('0599123456','الجوال'),('٠٥٩٩١٢٣٤٥٦','الجوال بأرقام عربية'),('123456','آخر أرقام الجوال'),('970599123456','الجوال بمقدمة 970'),('400123987','الهوية'),('26','رقم الحجز'),('#26','رقم الحجز مع #'),('Z6','كود الفستان'),('z6','كود الفستان صغير'),('مكسم','اسم الفستان')]:
            ok(f'[{sf}] بحث بـ{nm} ({q})', srch(q))
        ok(f'[{sf}] بحث بإشي مش موجود ما بيطلعه', not srch('xxxx-لا'))
        pg.fill('#rentQ','0599123456'); pg.wait_for_timeout(250); pg.evaluate("()=>document.querySelector('#rentQ').scrollIntoView({block:'center'})"); pg.screenshot(path=f'out/sq_{sf}.png' if __import__('os').path.isdir('out') else f'/tmp/sq_{sf}.png')
        # التأجيل على يوم الفستان فيه محجوز لغيرها: بينبّه وما بيتأجّل
        r=pg.evaluate("""()=>{ closeSheet(); const a=S.rentals.find(x=>x.no===26), d=a.dressId, ev=ymd(Date.now()+40*DAY+12*36e5);
            S.rentals.push({id:S.nextId++,no:27,dressId:d,ex:[],dname:'x',cname:'زبونة ثانية',cphone:'0598',event:ev,pick:ymd(Date.now()+39*DAY+12*36e5),ret:ymd(Date.now()+41*DAY+12*36e5),price:100,ins:0,pays:[],st:'booked',created:Date.now()}); save();
            const ev0=a.event; A.rentPost({id:a.id}); $('#rpEv').value=ev; A.rentPostGo({id:a.id}); return [a.event===ev0, !!document.querySelector('#rpOvL')&&document.querySelector('#rpOvL').style.display!=='none'] }""")
        ok(f'[{sf}] تأجيل على يوم الفستان محجوز فيه: بينبّه وما بيتأجّل', r==[True,True], r)
        pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
