# أسعار الباقات: الأسعار المعتمدة، وأرقام «بالشهر» و«وفّر» لازم تنحسب منها (وفّر = سعر الشهر × عدد الشهور − سعر الباقة)، وبتظهر بالبطاقات ورسالة الواتساب.
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
PRICE={'m1':50,'m3':140,'m6':260,'y1':500,'life':800}; MONTHS={'m1':1,'m3':3,'m6':6,'y1':12}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pl=pg.evaluate("()=>PLANS.map(x=>({k:x.k,p:x.p,per:x.per,save:x.save||0}))"); by={x['k']:x for x in pl}
    ok('الأسعار المعتمدة (شهر 50، 3 شهور 140، 6 شهور 260، سنة 500، دائم 800)',{k:v['p'] for k,v in by.items()}==PRICE,{k:v['p'] for k,v in by.items()})
    m1=by['m1']['p']
    ok('«وفّر» = سعر الشهر × عدد الشهور − سعر الباقة',all(by[k]['save']==m1*n-by[k]['p'] for k,n in MONTHS.items() if k!='m1') and by['m1']['save']==0,{k:by[k]['save'] for k in MONTHS})
    ok('«بالشهر» = سعر الباقة ÷ عدد الشهور (مقرّب)',all(f"{round(by[k]['p']/n)} ₪ بالشهر"==by[k]['per'] for k,n in MONTHS.items()),{k:by[k]['per'] for k in MONTHS})
    html=pg.evaluate("()=>planCards()")
    ok('كل الأسعار بتظهر ببطاقات الباقات',all(f'<span class="num">{v}</span> ₪' in html for v in PRICE.values()))
    wa=pg.evaluate("()=>{ const o={}; for(const k of ['m1','m3','m6','y1','life']){ PSEL=k; o[k]=planWaTxt() } return o }")
    ok('رسالة الواتساب فيها السعر الجديد لكل باقة',all(f'{PRICE[k]} ₪' in wa[k] for k in PRICE),wa)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
