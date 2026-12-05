# وضع محل الملابس: موديل بمقاسات وألوان = أصناف عادية (باركود وكمية وسعر لكل قطعة)، من الأساسي ومن أي جهاز تابع، وبدون ما ينلمس باقي الأصناف
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP=open('olddebtop.py',encoding='utf8').read().split('SETUP="""')[1].split('"""')[0]
SNAP="()=>JSON.stringify(S.items.filter(i=>!i.model).map(i=>[i.id,i.name,i.qty,i.price,i.barcode]))"
FLOW="""async()=>{ A.clothNew(); await new Promise(r=>setTimeout(r,100));
  document.querySelector('#cmName').value='قميص كلاسيك'; document.querySelector('#cmCode').value='1045'; document.querySelector('#cmCost').value='30'; document.querySelector('#cmPrice').value='60'; document.querySelector('#cmColors').value='أسود, أبيض'; document.querySelector('#cmSizeX').value='';
  A.clothSz({s:'XL'}); A.clothSz({s:'L'}); A.clothNext(); await new Promise(r=>setTimeout(r,100));
  const n=document.querySelectorAll('[id^=cq]').length; ['5','0','3','2'].forEach((v,i)=>{ const e=document.querySelector('#cq'+i); if(e) e.value=v }); document.querySelector('#cmMin').value='1'; A.clothSave(); return n }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; save() }"); pg.evaluate(SETUP,mode); return pg
    pg=page('main'); s0=pg.evaluate(SNAP)
    ok('بدون تفعيل: ما في زر «موديل جديد»',pg.evaluate("()=>{ tab='items'; render(); return !document.querySelector('[data-act=clothNew]') }"))
    pg.evaluate("()=>A.clothOn()"); ok('بعد التفعيل: الزر ظاهر',pg.evaluate("()=>{ tab='items'; render(); return !!document.querySelector('[data-act=clothNew]') }"))
    n=pg.evaluate(FLOW); pg.wait_for_timeout(200)
    it=pg.evaluate("()=>S.items.filter(i=>i.model==='قميص كلاسيك').map(i=>[i.msize,i.mcolor,i.qty,i.price,i.cost,i.min,i.mcode,!!i.barcode,i.name])")
    ok('شاشة الكميات: لونين × مقاسين (S,M) = 4 خانات',n==4,n)
    ok('انعملت 4 قطع صنف عادي بالمقاس واللون والسعر والتكلفة ورقم الموديل وباركود',len(it)==4 and all(x[3]==60 and x[4]==30 and x[5]==1 and x[6]=='1045' and x[7] for x in it),it[:2])
    ok('الكميات انحفظت لكل قطعة (5،0،3،2 للأربعة الأولى)',[x[2] for x in it][:4]==[5,0,3,2],[x[2] for x in it])
    ok('الباركودات كلها مختلفة',pg.evaluate("()=>new Set(S.items.filter(i=>i.model).map(i=>i.barcode)).size")==4)
    ok('باقي الأصناف ما انلمست أبداً (بنفس الكميات والأسعار والباركودات)',pg.evaluate(SNAP)==s0)
    pg.evaluate("()=>A.clothView({m:'قميص كلاسيك'})"); pg.wait_for_timeout(150); ok('جدول المقاسات بيطلع (مقاسات بالأعمدة وألوان بالصفوف)',pg.evaluate("()=>{ const t=document.querySelector('#sheetBox table'); return !!t&&t.querySelectorAll('tr').length===3&&t.querySelectorAll('th').length>=5 }"))
    r=pg.evaluate("async()=>{ closeSheet(); A.clothNew(); await new Promise(r=>setTimeout(r,80)); document.querySelector('#cmName').value='قميص كلاسيك'; document.querySelector('#cmPrice').value='60'; A.clothNext(); return S.items.filter(i=>i.model).length }"); ok('موديل بنفس الاسم ما بينعمل مرتين',r==4,r)
    pg.evaluate("()=>{ closeSheet(); A.clothOff() }"); ok('الإلغاء: الأصناف كلها بتضل (4 + الباقي)، والزر بيختفي',pg.evaluate("()=>S.items.filter(i=>i.model).length")==4 and pg.evaluate("()=>{ tab='items'; render(); return !document.querySelector('[data-act=clothNew]') }")); pg.close()
    # من جهاز تابع
    pg=page('seller'); pg.evaluate("()=>{ S.cloth=true; BASE=JSON.stringify(S) }"); s0=pg.evaluate(SNAP); n=pg.evaluate(FLOW); pg.wait_for_timeout(300)
    ops=pg.evaluate("()=>OPQ.map(o=>[o.k,o.iid,o.data.model,o.data.msize])"); calls=pg.evaluate("()=>window.__api.map(x=>x[0])")
    ok('جهاز تابع: 4 عمليات صنف بدون استلام دور',len(ops)==4 and all(o[0]=='item' for o in ops) and '/main' not in calls,(len(ops),calls))
    ok('وبانت فوراً عند الجهاز التابع (8 قطع)',pg.evaluate("()=>S.items.filter(i=>i.model).length")==4)
    opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); s0=pg.evaluate(SNAP); pg.evaluate("(j)=>{ const L=JSON.parse(j); L.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); L.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj)
    ok('الأساسي: انطبقت 4 قطع مرة وحدة (حتى لو وصلت مرتين) وباقي الأصناف بلا لمس',pg.evaluate("()=>S.items.filter(i=>i.model==='قميص كلاسيك').length")==4 and pg.evaluate(SNAP)==s0,pg.evaluate("()=>S.items.filter(i=>i.model).map(i=>i.name).slice(0,3)"))

    ok('الباركودات مختلفة كمان بعد وصولها للأساسي',pg.evaluate("()=>new Set(S.items.filter(i=>i.model).map(i=>i.barcode)).size")==4)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
