from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true }")
    def H(setup,want,old=None,name=''):
        pg.evaluate("()=>{ closeSheet(); "+setup+"; render(); A.help({}) }"); pg.wait_for_timeout(150)
        t=pg.evaluate("()=>document.querySelector('#sheet.open')?document.querySelector('#sheet.open').innerText:''")
        ok(name, all(w in t for w in want) and (old is None or old in t), t[:70].replace('\n',' '))
    # سوبر ماركت
    H("S.rentOn=0; S.chg={on:0}; tab='more'; sub='menu'",['نوع البرنامج'],None,'سوبر ماركت · المزيد')
    H("tab='more'; sub='buy'",['سعر البيع'],'المشتريات','سوبر ماركت · المشتريات (جديد + القديم)')
    H("tab='more'; sub='sup'",['بيتعدّل مكانه'],'الموردين','سوبر ماركت · الموردين')
    H("tab='more'; sub='set'",['كاميرا الجوال'],'الإعدادات','الإعدادات · الكاميرا')
    H("tab='home'",['الرئيسية'],None,'سوبر ماركت · الرئيسية (زي ما هي)')
    # فساتين
    pg.evaluate("()=>{ "+RENT2+" closeSheet() }")
    H("tab='home'; sub=''",['التأجير المفتوح','المؤجّلة','تاريخها متبدّل'],'نظرة وحدة','فساتين · الرئيسية')
    H("tab='sell'",['يوم/شهر/سنة','قصدي'],'تأكيد الحجز','فساتين · الحجز')
    H("tab='items'",['حذف الفستان','رجّع الحجز'],None,'فساتين · الفساتين')
    H("tab='more'; sub='rent'",['رجّع الحجز','تأجير مفتوح'],None,'فساتين · الحجوزات')
    H("tab='more'; sub='ropen'",['احجز إلها'],None,'فساتين · التأجير المفتوح')
    H("tab='more'; sub='rpost'",['مؤجّلة وشغّالة'],None,'فساتين · المؤجّلة')
    H("tab='more'; sub='rcan'",['رجّع الحجز'],None,'فساتين · الملغية')
    H("tab='more'; sub='rwk'",['إضافة عامل'],None,'فساتين · العمال')
    # نقطة شحن
    pg.evaluate("()=>{ S.rentOn=0; S.chg={on:1,slots:300,fee:2,seq:0,cseq:0,slotsSet:1}; save() }")
    H("tab='home'; sub=''",['سعر الشحن لهالجهاز','يوم جديد'],None,'نقطة شحن · الرئيسية (مش شرح السوبر ماركت)')
    H("tab='more'; sub='menu'",['نوع البرنامج'],None,'نقطة شحن · المزيد')
    pg.evaluate("()=>{ closeSheet(); tab='home'; render(); A.help({}) }"); pg.wait_for_timeout(200); pg.screenshot(path='/tmp/hl_c.png')
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
