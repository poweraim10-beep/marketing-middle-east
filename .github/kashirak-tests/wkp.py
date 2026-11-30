# ملف العمال (PDF): كرت لكل حجز، النص كامل وواضح (مش مضغوط)، والجوال كامل
import base64, os
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
OUT='out' if os.path.isdir('out') else '/tmp'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    r=pg.evaluate("""()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; """+RENT2+""" closeSheet();
      const k=rTm(), ev=ymd(ymdT2(k)+DAY+12*36e5), ret=ymd(ymdT2(k)+2*DAY+12*36e5), DD=S.dresses;
      S.rentals.push({id:S.nextId++,no:41,dressId:DD[0].id,ex:[],dname:DD[0].name,cname:'محمد ابو عيسى',cphone:'0592811611',cidNo:'401234567',alt:'عاوي على طول الكعب، تقصير طبقة حمالات جلد (أسيل)، تضييق الخصر 3 سم من الجنبين',note:'بدها تجربه قبل بيوم',event:ev,pick:k,ret,price:300,ins:0,pays:[],st:'booked',created:Date.now()});
      S.rentals.push({id:S.nextId++,no:42,dressId:DD[1].id,ex:[{id:DD[2].id,name:DD[2].name,who:'أختها',price:150,alt:'تقصير 5 سم'}],dname:DD[1].name+' + '+DD[2].name,cname:'لؤي التعبان',cphone:'0599925405',alt:'تضييق من جهة الصدر، تقصير 3 طبقات',event:ev,pick:k,ret,price:700,ins:0,pays:[],st:'booked',created:Date.now()});
      save(); window.__pg=null; makePdf=pages=>{ window.__pg=pages.map(p=>p.cv.toDataURL('image/png')); return new Uint8Array([1]) };
      const W2=wkPdf(k); return [W2[1],W2[2],window.__pg.length] }""")
    ok('ملف العمال انعمل', r[2]>=1, r[:2])
    for i,u in enumerate(pg.evaluate("()=>window.__pg")): open(f'{OUT}/wkp_{i}.png','wb').write(base64.b64decode(u.split(',')[1]))
    an=pg.evaluate("""()=>{ let n=''; const s=sharePdf; return new Promise(res=>{ Object.defineProperty(navigator,'userAgent',{get:()=>'Mozilla/5.0 (Linux; Android 14)'}); navigator.canShare=()=>true; navigator.share=async o=>{ res(o.files[0].name) }; A.wkSend({d:rTm()}) }) }""")
    ok('اسم الملف على أندرويد مقروء (مش مخربط)', an.startswith('Bookings Tomorrow ') and an.endswith('.pdf'), an)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
