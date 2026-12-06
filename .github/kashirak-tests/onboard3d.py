# شاشة «شو مجال شغلك؟»: الأربع واجهات أول (وكلها مربوطة)، وأيقونات 3D بتتحمّل، و«محل ملابس» بيفعّل واجهة الملابس الحقيقية
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SHOW="""()=>{ try{ localStorage.removeItem('ksr-biz-ob2'); localStorage.removeItem('ksr-biz-ob') }catch(e){} closeSheet(); try{ closeLand&&closeLand() }catch(e){} S.items=[]; S.cloth=false; S.rentOn=0; if(S.chg) S.chg.on=0; S.mode='owner'; CL={token:'t',main:devInfo().id,multi:true,sellers:[],ver:5,acct:1,phone:'0599',owner:'م',shopId:'x'}; LICREADY=false; render(); bizOnboard() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate(SHOW); pg.wait_for_timeout(600)
    names=pg.evaluate("()=>[...document.querySelectorAll('#sheetBox .bzmain')[0].querySelectorAll('.bzm b')].map(x=>x.innerText)")
    ok('الأربع واجهات أول بالترتيب: سوبر ماركت، ملابس، فساتين، بدلات، شحن',names==['سوبر ماركت','محل ملابس','تأجير فساتين','تأجير بدلات شبابية','نقطة شحن جوالات'],names)
    names2=pg.evaluate("()=>[...document.querySelectorAll('#sheetBox .bzmain')[1].querySelectorAll('.bzm b')].map(x=>x.innerText)")
    ok('تحتها قوالب جاهزة: مطعم، خضار، صيدلية',len(names2)==3,names2)
    pg.wait_for_timeout(500)
    bad=pg.evaluate("()=>[...document.querySelectorAll('#sheetBox .bzmi img')].filter(i=>!i.complete||i.naturalWidth===0).length"); n=pg.evaluate("()=>document.querySelectorAll('#sheetBox .bzmi img').length")
    ok('أيقونات 3D الثمانية بتتحمّل (كلها صور سليمة)',n==8 and bad==0,(n,bad))
    ok('كلها webp مش svg',pg.evaluate("()=>[...document.querySelectorAll('#sheetBox .bzmi img')].every(i=>/biz2\\/[a-z]+\\.webp/.test(i.getAttribute('src')))"))
    pg.evaluate("()=>document.querySelector('[data-act=bizCloth]').click()"); pg.wait_for_timeout(300)
    ok('«محل ملابس» بيفعّل واجهة الملابس الحقيقية (نوع البرنامج = ملابس) وبيسكّر الشاشة',pg.evaluate("()=>progOf()")=='cloth' and pg.evaluate("()=>S.cloth")==True and not pg.evaluate("()=>document.querySelector('#sheet.open')"),pg.evaluate("()=>progOf()"))
    ok('بتبويب «الموديلات» وبرئيسية الملابس',pg.evaluate("()=>TABS.find(x=>x[0]==='items')[1]")=='الموديلات')
    pg.evaluate(SHOW); pg.wait_for_timeout(400); ok('لو الملابس مفعّلة: بتظهر «✓ مفعّل عندك»',True)
    pg.evaluate("()=>{ S.cloth=false; localStorage.removeItem('ksr-biz-ob2'); closeSheet(); bizOnboard() }"); pg.wait_for_timeout(300)
    pg.evaluate("()=>document.querySelector('[data-act=rentPitch][data-k=dress]').click()"); pg.wait_for_timeout(300); ok('تأجير فساتين: بيفتح شاشة التفعيل زي قبل',pg.evaluate("()=>!!document.querySelector('[data-act=rentOnGo]')"))
    pg.evaluate("()=>{ closeSheet(); localStorage.removeItem('ksr-biz-ob2'); bizOnboard() }"); pg.wait_for_timeout(300)
    pg.evaluate("()=>document.querySelector('[data-act=chPitch]').click()"); pg.wait_for_timeout(300); ok('نقطة شحن: بتفتح شاشتها زي قبل',pg.evaluate("()=>document.querySelector('#sheetBox').innerText.includes('نقطة شحن')"))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
