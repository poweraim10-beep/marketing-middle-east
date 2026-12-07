from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
NAV="()=>[...document.querySelectorAll('#nav button')].map(b=>b.innerText.trim()).join(',')"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for dark in (0,1):
        sf='dark' if dark else 'light'
        pg=b.new_page(viewport={'width':390,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; tab='home'; sub=''; render() }")
        n0=pg.evaluate("()=>[S.items.length,S.sales.length,S.customers.length]")
        ok(f'[{sf}] الأساسي سوبر ماركت', pg.evaluate("()=>progOf()")=='market' and 'الأصناف' in pg.evaluate(NAV) and not pg.evaluate("()=>!!document.querySelector('.chhome')"))
        # المزيد ← نوع البرنامج
        pg.evaluate("()=>{ tab='more'; sub='menu'; render() }")
        ok(f'[{sf}] بالمزيد: «نوع البرنامج: سوبر ماركت»', 'سوبر ماركت' in pg.evaluate("()=>document.querySelector('.progb').innerText"))
        pg.screenshot(path=f'/tmp/pg1_{sf}.png')
        pg.click('.progb'); pg.wait_for_timeout(150)
        r=pg.evaluate("()=>[...document.querySelectorAll('.progc')].map(b=>[b.innerText.split('\\n')[0],b.disabled])")
        ok(f'[{sf}] شاشة الاختيار: 8 برامج (سوبر ماركت، فساتين، شحن، مولد، غاز، مطعم، جوالات، ملابس)، والسوبر ماركت مفعّل', len(r)==8 and r[0][1]==True and not any(x[1] for x in r[1:]), r)
        pg.screenshot(path=f'/tmp/pg2_{sf}.png')
        # تفعيل نقطة الشحن
        pg.click('.progc[data-act=progCharge]'); pg.wait_for_timeout(150)
        ok(f'[{sf}] نقطة الشحن: شاشة تفعيل خاصة', pg.evaluate("()=>!!document.querySelector('#sheet.open [data-act=chOnGo]')&&!document.querySelector('#chOnly0')"))
        pg.click('[data-act=chOnGo]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] بعد التفعيل: البرنامج كله نقطة شحن', pg.evaluate("()=>progOf()")=='charge' and pg.evaluate(NAV)=='الرئيسية,السجل,الزبائن,بطاقات,مصاريف,المزيد,استلام' and pg.evaluate("()=>!!document.querySelector('#view .chq')"), pg.evaluate(NAV))
        # إلغاء التفعيل
        pg.evaluate("()=>{ A.chNav({v:'set'}) }"); pg.wait_for_timeout(150)
        t=pg.evaluate("()=>document.querySelector('[data-act=chOff]')?.innerText||''"); ok(f'[{sf}] بإعدادات الشحن: زر «إلغاء التفعيل والرجوع للسوبر ماركت»، وما في زر «نقطة شحن بس»', "سوبر ماركت" in t and not pg.evaluate("()=>!!document.querySelector('#chOnlySw')"), t)
        pg.click('[data-act=chOff]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] الإلغاء رجّعه سوبر ماركت، وما بتطلع نقطة الشحن بالرئيسية', pg.evaluate("()=>progOf()")=='market' and 'الأصناف' in pg.evaluate(NAV) and not pg.evaluate("()=>!!document.querySelector('.chhome')"))
        # تفعيل الفساتين
        pg.evaluate("()=>{ tab='more'; sub='menu'; render() }"); pg.click('.progb'); pg.click('.progc[data-act=progRent]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] الفساتين: شاشة تفعيل خاصة، بدون خيار «ببيع وبأجّر مع بعض»', pg.evaluate("()=>!!document.querySelector('#sheet.open [data-act=rentOnGo]')&&!document.querySelector('[data-m=side]')"))
        pg.evaluate("()=>{ RKIND='dress'; A.rentOnGo({m:'full'}) }"); pg.wait_for_timeout(200)
        ok(f'[{sf}] بعد التفعيل: البرنامج كله فساتين', pg.evaluate("()=>progOf()")=='rent' and 'الفساتين' in pg.evaluate(NAV), pg.evaluate(NAV))
        pg.evaluate("()=>{ S.dresses.push({id:S.nextId++,name:'فستان اختبار',price:100}); save() }")
        # من الفساتين لنقطة الشحن مباشرة: الفساتين بتنطفي، وبياناتها بتضل
        pg.evaluate("()=>{ tab='more'; sub='menu'; render() }"); pg.click('.progb'); pg.click('.progc[data-act=progCharge]'); pg.click('[data-act=chOnGo]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] من فساتين لنقطة شحن: واحد بس شغّال، والفساتين محفوظة', pg.evaluate("()=>[progOf(),!!S.rentOn,S.dresses.some(d=>d.name==='فستان اختبار')]")==['charge',False,True])
        # ورجوع للفساتين: بيرجع بدون ما يسأل من جديد، والفساتين موجودة
        pg.evaluate("()=>{ A.progOpen() }"); pg.click('.progc[data-act=progRent]'); pg.wait_for_timeout(200)
        ok(f'[{sf}] رجوع للفساتين: بيرجع ببياناته، ونقطة الشحن بتنطفي', pg.evaluate("()=>[progOf(),!!S.chg.on,S.dresses.some(d=>d.name==='فستان اختبار')]")==['rent',False,True])
        # إلغاء الفساتين → سوبر ماركت
        pg.evaluate("()=>A.rentOff()"); pg.wait_for_timeout(150)
        ok(f'[{sf}] إلغاء الفساتين → سوبر ماركت، وكل البيانات محفوظة', pg.evaluate("()=>progOf()")=='market' and pg.evaluate("()=>[S.items.length,S.sales.length,S.customers.length]")==n0 and 'الأصناف' in pg.evaluate(NAV))
        pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
# محل قديم مفعّل الثنتين: الفساتين بتضل
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':390,'height':844})
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    r=pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.rentOn=1; S.rentSide=0; S.chg={on:1,slots:300}; render(); return [progOf(),rentMode(),chMode()] }")
    print(('✅' if r==['rent',True,False] else '❌'),'محل قديم مفعّل الثنتين بيضل فساتين',r); b.close()
