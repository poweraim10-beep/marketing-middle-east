# حماية من تكرار «دين سابق»: تنبيه قبل الإضافة (نفس المبلغ، إجمالي+تفصيل، ضغطتين)، وشاشة مراجعة للمالك، وما بتمنع الإضافة الحقيقية
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP=open('olddebtop.py',encoding='utf8').read().split('SETUP="""')[1].split('"""')[0]
src=open('olddebtop.py',encoding='utf8').read()
OPEN=src.split('OPEN="""')[1].split('"""')[0]
CLICK=src.split('CLICK="')[1].split('"\n')[0] if 'CLICK="' in src else None
CLK="([a,d])=>{ const b=document.createElement('button'); b.dataset.act=a; Object.entries(d||{}).forEach(([k,v])=>b.dataset[k]=String(v)); b.hidden=true; document.body.appendChild(b); b.click(); b.remove() }"
LED="()=>{ const c=S.customers.find(x=>x.id===777); return {n:c.ledger.length,bal:balance(c)} }"
T=1796000000000
def seed(pg,ledger):
    pg.evaluate("(L)=>{ const c=S.customers.find(x=>x.id===777); c.ledger=L; if(typeof BASE!=='undefined'&&BASE!=null) BASE=JSON.stringify(S); save() }",ledger)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode,accept=True):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.msgs=[]
        def dlg(d): pg.msgs.append(d.message); d.accept() if accept else d.dismiss()
        pg.on('dialog',dlg)
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode); return pg
    def add(pg,amt,note=''):
        pg.evaluate(OPEN,{'kind':'customers','id':777,'amt':str(amt),'note':note}); pg.evaluate(CLK,['addOldDebt',{'kind':'customers','id':777}]); pg.wait_for_timeout(350)
    base=[{'ts':T,'amt':98,'note':'دين سابق'},{'ts':T+1000,'amt':43,'note':'دين سابق: 25/11'}]
    # 1) إجمالي موجود + تفصيل أول، والتفصيل التاني بيكمّل المجموع => تنبيه. إلغاء = ما بينضاف
    pg=page('main',accept=False); seed(pg,base); add(pg,55,'26/11')
    ok('إضافة 55 (مع 43 = الإجمالي 98 الموجود): طلع تنبيه إجمالي+تفصيل، والإلغاء ما بيضيف',any('إجمالي' in m and 'مرتين' in m for m in pg.msgs) and pg.evaluate(LED)['n']==2,pg.msgs); pg.close()
    pg=page('main',accept=True); seed(pg,base); add(pg,55,'26/11')
    ok('«موافق»: بينضاف مع ذلك (الحالة الحقيقية ما بتنمنع)',pg.evaluate(LED)['n']==3 and any('⚠️' in m for m in pg.msgs)); pg.close()
    # 2) العكس: التفاصيل موجودة، وبتكتب الإجمالي
    pg=page('main',accept=False); seed(pg,[{'ts':T,'amt':43,'note':'دين سابق: 25/11'},{'ts':T+1000,'amt':55,'note':'دين سابق: 26/11'}]); add(pg,98)
    ok('إضافة الإجمالي 98 والتفاصيل 43+55 موجودة: تنبيه',len(pg.msgs)==1 and pg.evaluate(LED)['n']==2,pg.msgs); pg.close()
    # 3) نفس المبلغ موجود
    pg=page('main',accept=False); seed(pg,[{'ts':T,'amt':40,'note':'دين سابق'}]); add(pg,40,'')
    ok('نفس القيد (دين سابق بدون ملاحظة بنفس المبلغ) موجود: تنبيه',len(pg.msgs)==1 and 'عنده أصلاً' in pg.msgs[0],pg.msgs); pg.close()
    # مشتريات حقيقية بنفس المبلغ (ملاحظات وصف): ما في إنذار كاذب
    pg=page('main',accept=False); seed(pg,[{'ts':T,'amt':5,'note':'دين سابق: زعتر'},{'ts':T+1000,'amt':13,'note':'دين سابق: حلو'},{'ts':T+2000,'amt':4,'note':'دين سابق: خضار'}]); add(pg,5,'زعتر'); add(pg,17,'جلي')
    ok('نفس الوصف والمبلغ (زعتر 5) أو مجموع مشتريات: ما في تنبيه (مش تكرار)',pg.msgs==[] ,pg.msgs); pg.close()
    # تفاصيل بتواريخ بعد الإجمالي = مشتريات جديدة، مش تكرار (حالة محل ثاني حقيقية)
    pg=page('main',accept=False); seed(pg,[{'ts':T,'amt':51,'note':'دين سابق'},{'ts':T+1000,'amt':14,'note':'دين سابق: 1/12'},{'ts':T+2000,'amt':37,'note':'دين سابق: 3/12'}]); pg.evaluate("()=>{ S.mode='owner'; tab='debts'; render() }"); pg.wait_for_timeout(150)
    ok('تفاصيل تواريخها بعد يوم الإجمالي: ما بتنعدّ تكرار (ما في بطاقة)',pg.evaluate("()=>!document.querySelector('[data-act=susOpen]')")); add(pg,20,'4/12'); ok('وما في تنبيه عند الإضافة',pg.msgs==[] ,pg.msgs); pg.close()
    # 4) ضغطتين
    pg=page('main',accept=True); seed(pg,[]); add(pg,12,'مخلل'); add(pg,12,'مخلل')
    ok('ضغطتين بنفس المبلغ والملاحظة: تنبيه (قبل لحظات)',any('قبل لحظات' in m for m in pg.msgs),pg.msgs); pg.close()
    # 5) إضافة عادية بدون تنبيه
    pg=page('main',accept=True); seed(pg,[{'ts':T,'amt':40,'note':'دين سابق: كاكاو'}]); add(pg,17,'نشا')
    ok('إضافة عادية (مبلغ مختلف بلا نمط): بدون أي تنبيه',pg.msgs==[] and pg.evaluate(LED)['n']==2,pg.msgs); pg.close()
    # 6) جهاز تابع: التنبيه بيطلع، والإلغاء = ما في عملية
    pg=page('seller',accept=False); seed(pg,base); add(pg,55,'26/11'); ok('جهاز تابع: الإلغاء = ما في عملية',len(pg.msgs)==1 and pg.evaluate("()=>OPQ.length")==0,pg.msgs); pg.close()
    # 7) مراجعة المشبوه
    pg=page('main'); seed(pg,base+[{'ts':T+2000,'amt':55,'note':'دين سابق: 26/11'}]); pg.evaluate("()=>{ S.mode='owner'; tab='debts'; render() }"); pg.wait_for_timeout(200)
    ok('المالك: بطاقة «ديون ممكن تكون مكررة» بتظهر بتبويب الديون',pg.evaluate("()=>!!document.querySelector('[data-act=susOpen]')"))
    pg.evaluate("()=>A.susOpen()"); pg.wait_for_timeout(150); t=pg.evaluate("()=>document.querySelector('#sheetBox').innerText"); ok('قائمة المراجعة: بتعرض الإجمالي والتفاصيل (98 = 43 + 55)','98' in t and '43' in t and '55' in t,t[:120])
    pg.evaluate("()=>{ S.mode='cashier'; tab='debts'; render() }"); pg.wait_for_timeout(150); ok('الكاشير: ما بيشوف البطاقة',pg.evaluate("()=>!document.querySelector('[data-act=susOpen]')"))
    pg.evaluate("()=>{ S.mode='owner' }"); seed(pg,[{'ts':T,'amt':40,'note':'دين سابق: كاكاو'},{'ts':T+1000,'amt':17,'note':'دين سابق: نشا'},{'ts':T+2000,'amt':5,'note':'فاتورة','sid':1}]); pg.evaluate("()=>{ tab='debts'; render() }"); pg.wait_for_timeout(150)
    ok('زبون عادي: ما في بطاقة (ما في إنذار كاذب)',pg.evaluate("()=>!document.querySelector('[data-act=susOpen]')")); pg.close()
    # 8) حذف القيد من المراجعة بيشتغل (ledDel) ويقلّل الدين
    pg=page('main'); seed(pg,base+[{'ts':T+2000,'amt':55,'note':'دين سابق: 26/11'}]); b0=pg.evaluate(LED)['bal']; pg.evaluate(CLK,['ledDel',{'id':777,'ts':T,'amt':98}]); pg.wait_for_timeout(200); ok('حذف الإجمالي: الدين نقص 98',abs(b0-pg.evaluate(LED)['bal']-98)<0.001); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
