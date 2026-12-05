# رقم جوال واسم الزبون (اختياري) على أي فاتورة بيع، وبيع بتاريخ قديم من أي جهاز (المالك)
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
CLICK="([a,d])=>{ const b=document.createElement('button'); b.dataset.act=a; Object.entries(d||{}).forEach(([k,v])=>b.dataset[k]=String(v)); b.hidden=true; document.body.appendChild(b); b.click(); b.remove() }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(loy=False):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("([l])=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.loyal.on=!!l; save(); A.go({tab:'sell'}); addToCart(S.items[0].id) }",[loy]); pg.wait_for_timeout(200); return pg
    # الحقول
    pg=page(); has=pg.evaluate("()=>({name:!!$('#cuName'),phone:!!$('#cuPhone')})"); ok('بيع كاش: خانتين (اسم + جوال) اختياريين',has['name'] and has['phone'],has)
    pg.evaluate("()=>{ cart().custName='ابو محمد'; cart().custPhone='0591234567' }"); n0=pg.evaluate("()=>S.sales.length"); pg.evaluate(CLICK,['checkout',{}]); pg.wait_for_timeout(600)
    s=pg.evaluate("()=>{ const x=S.sales[S.sales.length-1]; return {n:S.sales.length,ph:x.cphone,nm:x.cname,cust:x.custId||0,html:invHTML(x,invCfg()),ok:!!receiptCanvas(x)} }")
    ok('الفاتورة بتحفظ الجوال والاسم، وبتبيّنهم بالفاتورة المطبوعة وبالإيصال',s['n']==n0+1 and s['ph']=='0591234567' and s['nm']=='ابو محمد' and ('0591234567' in s['html']) and s['ok'],{k:s[k] for k in ('ph','nm')}); pg.close()
    pg=page(); pg.evaluate(CLICK,['checkout',{}]); pg.wait_for_timeout(500); s=pg.evaluate("()=>{ const x=S.sales[S.sales.length-1]; return [x.cphone||'',x.cname||''] }"); ok('بدون جوال واسم: ما بينحفظ شي (زي قبل)',s==['',''],s); pg.close()
    pg=page(loy=True); has=pg.evaluate("()=>({lname:!!$('#lName'),name:!!$('#cuName'),phone:!!$('#cuPhone')})"); ok('مع نقاط الولاء: خانة الاسم الموجودة + خانة الجوال بس (بدون تكرار الاسم)',has['lname'] and not has['name'] and has['phone'],has); pg.close()
    pg=page(); pg.evaluate("()=>{ cart().pay='debt'; render() }"); has=pg.evaluate("()=>({cu:!!$('#cuPhone'),d:!!$('#dPhone')})"); ok('دين: خانة الجوال الخاصة بالدين بس (بدون تكرار)',has['d'] and not has['cu'],has); pg.close()
    # بيع بتاريخ قديم من جهاز تابع
    pg=page(); pg.evaluate("()=>{ CL={token:'t',main:'OTHER',multi:true,sellers:[devInfo().id],ver:5}; BASE=JSON.stringify(S); OPQ=[]; SRVOPS=[]; api=async(u,o)=>({ok:true,skipped:[]}); render() }"); pg.wait_for_timeout(200)
    has=pg.evaluate("()=>!!document.querySelector('.bdx')"); ok('جهاز تابع (المالك): خيار «بيع بتاريخ قديم» ظاهر',has)
    old=pg.evaluate("()=>ymd(Date.now()-3*86400000)"); pg.evaluate("([d])=>{ cart().bd=d }",[old]); pg.evaluate(CLICK,['checkout',{}]); pg.wait_for_timeout(600)
    op=pg.evaluate("()=>{ const o=OPQ.find(x=>x.k==='sale'); return o&&{late:!!o.late,day:ymd(o.ts)} }")
    ok('البيع القديم من الجهاز التابع: انبعت كعملية بتاريخ اليوم القديم (ومعلّم متأخر)',op and op['late'] and op['day']==old,(op,old)); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
