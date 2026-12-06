# فاتورة المورد بعدة أسطر: صنف جديد مش موجود ما بينرفض. بيسأل عن سعر البيع وبينعمل لحاله، والفاتورة بتنحفظ. ومن جهاز تابع كعمليات (قبل: كان بيضيع)
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP=open('olddebtop.py',encoding='utf8').read().split('SETUP="""')[1].split('"""')[0]
ROWS="""([rows,sup,paid])=>{ closeSheet(); tab='more'; sub='buy'; BUYSUP=sup||''; BUYT=rows; render(); const s=document.querySelector('#btSup'); if(s) s.value=String(sup||''); const p=document.querySelector('#btPay'); if(p) p.value=paid||'cash' }"""
SNAP="()=>({items:JSON.stringify(S.items.filter(i=>!/^حافظه|^جديد/.test(i.name)).map(i=>[i.id,i.name,i.qty,i.price,i.cost])),purch:S.purchases.length,sup:JSON.stringify(S.suppliers.map(c=>[c.id,c.ledger.length]))})"
VIEW="(n)=>{ const it=S.items.find(i=>i.name===n); const sup=S.suppliers.find(x=>x.id===778); return it?{q:it.qty,cost:it.cost,price:it.price,purch:S.purchases.filter(p=>p.itemId===it.id).length,supled:sup.ledger.length,aud:S.audit.filter(a=>a.what.includes(n)).length}:null }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode)
        pg.evaluate("()=>{ window.__t=[]; const _t=toast; toast=function(x){ window.__t.push(String(x)); return _t.apply(this,arguments) } }"); return pg
    NEW='حافظه + 2 كاسه'
    # 1) الأساسي: صنف جديد
    pg=page('main'); s0=pg.evaluate(SNAP); pg.evaluate(ROWS,[[{'n':NEW,'q':'20','c':'15','u':'piece'}],778,'credit']); pg.evaluate("()=>A.btSave()"); pg.wait_for_timeout(300)
    ok('صنف جديد: ما رُفض، طلع سؤال عن سعر البيع (مش «اختاره من القائمة»)',pg.evaluate("()=>/أصناف جديدة/.test(document.querySelector('#sheetBox').innerText)") and not any('اختاره من القائمة' in t for t in pg.evaluate("()=>window.__t")))
    ok('لسا ما انعمل أي شي قبل التأكيد',pg.evaluate(VIEW,NEW) is None)
    pg.evaluate("()=>A.btNewGo()"); pg.wait_for_timeout(250); ok('بدون سعر بيع: بيطلب السعر وما بيعمل شي',pg.evaluate(VIEW,NEW) is None and any('سعر بيع' in t for t in pg.evaluate("()=>window.__t")))
    pg.evaluate("()=>{ document.querySelector('#bnp0').value='20'; A.btNewGo() }"); pg.wait_for_timeout(500); v=pg.evaluate(VIEW,NEW)
    ok('بعد سعر البيع: انعمل الصنف (بيع 20)، انضافت الكمية 20 بتكلفة 15، وانسجّلت مشتريات، ودين المورد زاد',v and v['q']==20 and v['cost']==15 and v['price']==20 and v['purch']==1 and v['supled']==1,v)
    ok('الفاتورة انحفظت (تصفّر الأسطر)',pg.evaluate("()=>BUYT.length===1&&!BUYT[0].n")); direct=v; s1=pg.evaluate(SNAP); ok('باقي الأصناف ما انلمست',s1['items']==s0['items']); pg.close()
    # 2) الاسم المطابق بدون فرق همزة/مسافة: ما بينعمل صنف جديد
    pg=page('main'); pg.evaluate("()=>{ S.items.push({id:9100,name:'حافظة + 2 كاسة',barcode:'',cost:10,price:15,qty:0,min:0,cartonSize:0,cartonPrice:0,packs:[],byWeight:false}); save() }")
    pg.evaluate(ROWS,[[{'n':'حافظه + 2 كاسه','q':'3','c':'11','u':'piece'}],0,'cash']); pg.evaluate("()=>A.btSave()"); pg.wait_for_timeout(300)
    ok('اسم بنفس الحروف بفرق (ة/ه): بيستعمل الصنف الموجود بدون سؤال وما بينعمل مكرر',pg.evaluate("()=>S.items.filter(i=>/حاف/.test(i.name)).length")==1 and pg.evaluate("()=>S.items.find(i=>i.id===9100).qty")==3); pg.close()
    # 3) إلغاء: ما بينعمل شي
    pg=page('main'); s0=pg.evaluate(SNAP); pg.evaluate(ROWS,[[{'n':NEW,'q':'5','c':'4','u':'piece'}],0,'cash']); pg.evaluate("()=>A.btSave()"); pg.wait_for_timeout(300); pg.evaluate("()=>closeSheet()"); ok('«رجوع»: ما بينعمل صنف ولا مشتريات',pg.evaluate(VIEW,NEW) is None and pg.evaluate(SNAP)['purch']==s0['purch']); pg.close()
    # 4) سطر ناقص (بدون عدد): رسالة، بدون إنشاء
    pg=page('main'); pg.evaluate(ROWS,[[{'n':NEW,'q':'','c':'4','u':'piece'}],0,'cash']); pg.evaluate("()=>A.btSave()"); pg.wait_for_timeout(200); ok('اسم جديد بدون عدد: «اكتب العدد والسعر» بدون سؤال ولا إنشاء',pg.evaluate(VIEW,NEW) is None and any('اكتب العدد' in t for t in pg.evaluate("()=>window.__t"))); pg.close()
    # 5) جهاز تابع: عمليات، بدون استلام دور، وبتبان فوراً
    pg=page('seller'); pg.evaluate(ROWS,[[{'n':NEW,'q':'20','c':'15','u':'piece'}],778,'credit']); pg.evaluate("()=>A.btSave()"); pg.wait_for_timeout(300); pg.evaluate("()=>{ document.querySelector('#bnp0').value='20'; A.btNewGo() }"); pg.wait_for_timeout(600)
    calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>[o.k,o.t||''])"); v=pg.evaluate(VIEW,NEW)
    ok('جهاز تابع: عملية صنف + عملية شراء، بدون استلام دور',('/main' not in calls) and ['item',''] in ops and ['rec','buy'] in ops,(ops,calls))
    ok('وبان فوراً (كمية 20، تكلفة 15، بيع 20، مشتريات، دين المورد)',v and v['q']==20 and v['cost']==15 and v['price']==20 and v['purch']==1 and v['supled']==1,v)
    opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); pg.evaluate("(j)=>{ const L=JSON.parse(j); L.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); L.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj); v2=pg.evaluate(VIEW,NEW)
    ok('الأساسي: انطبقت مرة وحدة (حتى لو وصلت مرتين) ونفس نتيجة الطريق المباشر (كمية، تكلفة، بيع، مشتريات، دين المورد)',v2 and all(v2[k]==direct[k] for k in ('q','cost','price','purch','supled')),(v2,direct)); pg.close()
    # 6) جهاز تابع بصنف موجود: كانت بتضيع (توست نجاح وما في شي). هلأ عملية
    pg=page('seller'); pg.evaluate(ROWS,[[{'n':'','q':'','c':''}],0,'cash']); it=pg.evaluate("()=>S.items[0].name")
    pg.evaluate(ROWS,[[{'n':it,'q':'5','c':'2','u':'piece'}],0,'cash']); q0=pg.evaluate("()=>S.items[0].qty"); pg.evaluate("()=>A.btSave()"); pg.wait_for_timeout(500)
    ok('جهاز تابع، صنف موجود: الكمية زادت 5 وانبعتت عملية (قبل: التوست بيقول انحفظت وما بتنحفظ)',pg.evaluate("()=>S.items[0].qty")==q0+5 and pg.evaluate("()=>OPQ.some(o=>o.t==='buy')"),(q0,pg.evaluate("()=>S.items[0].qty"))); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
