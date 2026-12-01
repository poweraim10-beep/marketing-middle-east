# حذف شحنة ألغاها الزبون وحذف بطاقة انباعت بالغلط بنقطة الشحن: بيروحوا لسلة المحذوفات وبيترجعوا، والفلوس والبطاقة والغرفة بتتظبط، والبيانات ما بتضيع.
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP="""()=>{ closeSheet(); LICREADY=false; CL={token:'t',main:devInfo().id,ver:5,acct:1,phone:'0599',owner:'م'}; S.mode='owner'; S.trash=[]; S.chgDel=[];
  S.chg={on:1,slots:6,fee:5,cardN:10,cardP:30,seq:20,cseq:5,slotsSet:1}; const t=Date.now();
  S.chCards=[{id:9001,no:1,name:'زبون بطاقة',phone:'0599111111',n:10,left:7,price:30,pm:'cash',ts:t-9e6,created:t-9e6},      /* مستعملة: 3 من 10 */
             {id:9002,no:2,name:'بطاقة جديدة',phone:'0599222222',n:10,left:10,price:30,pm:'cash',ts:t-8e6,created:t-8e6}];     /* ما انستعملت */
  S.charges=[{id:9101,no:11,slot:1,name:'نقد',phone:'0599333333',ts:t-5e6,created:t-5e6,fee:5,paid:1,pm:'cash',pts:t-5e6,out:0},          /* مدفوعة كاش، ما انسلّمت */
             {id:9102,no:12,slot:2,name:'ببطاقة',phone:'0599111111',ts:t-4e6,created:t-4e6,fee:0,paid:1,pm:'card',cardId:9001,pts:t-4e6,out:0}, /* مدفوعة من البطاقة، ما انسلّمت */
             {id:9103,no:13,slot:3,name:'مسلّم',phone:'0599444444',ts:t-3e6,created:t-3e6,fee:5,paid:1,pm:'cash',pts:t-3e6,out:t-2e6},      /* انسلّمت */
             {id:9104,no:14,slot:4,name:'ما دفع',phone:'0599555555',ts:t-2e6,created:t-2e6,fee:5,paid:0,out:0}];                              /* ما دفع، ما انسلّمت */
  save(); return true }"""
STATE="()=>({ch:JSON.stringify(S.charges.slice().sort((a,b)=>a.id-b.id)), cards:JSON.stringify(S.chCards.slice().sort((a,b)=>a.id-b.id)), n:S.charges.length, nc:S.chCards.length, left:Object.fromEntries(S.chCards.map(c=>[c.id,c.left])), trash:(S.trash||[]).filter(x=>!x.back).length, income:chIncome(0), open:chOpen().map(x=>x.slot), ids:S.charges.map(x=>x.id)})"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page():
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP); return pg
    BACK="()=>{ const t=S.trash.find(x=>!x.back); return A.trashBack({id:t.id}) }"
    # 1) شحنة مدفوعة كاش وما انسلّمت: حذف
    pg=page(); s0=pg.evaluate(STATE); pg.evaluate("()=>A.chDelGo({id:9101})"); s1=pg.evaluate(STATE)
    ok('حذف شحنة (كاش، ما انسلّمت): انشالت وراحت للسلة',s1['n']==s0['n']-1 and 9101 not in s1['ids'] and s1['trash']==1,(s0['n'],s1['n'],s1['trash']))
    ok('الغرفة فضيت',1 not in s1['open'] and 1 in s0['open'],s1['open'])
    ok('دخل الشحن نقص بقيمة الشحنة (5 ₪)',abs((s0['income']-s1['income'])-5)<1e-9,(s0['income'],s1['income']))
    ok('انكتب بسجل العمليات وانحط قبر للمزامنة',pg.evaluate("()=>S.audit.some(a=>a.what.includes('حذف شحنة #11'))&&S.chgDel.some(t=>t.k==='c'&&t.id===9101)"))
    pg.evaluate(BACK); s2=pg.evaluate(STATE)
    ok('الاسترجاع من السلة: كل شي رجع بالضبط زي ما كان (الشحنات والبطاقات والدخل)',s2['ch']==s0['ch'] and s2['cards']==s0['cards'] and s2['income']==s0['income'] and s2['trash']==0,(s2['n'],s2['income']))
    ok('الاسترجاع شال القبر',pg.evaluate("()=>!S.chgDel.some(t=>t.id===9101)")); pg.close()
    # 2) شحنة مدفوعة من البطاقة: ترجع الشحنة للبطاقة، والاسترجاع بيخصمها من جديد
    pg=page(); s0=pg.evaluate(STATE); pg.evaluate("()=>A.chDelGo({id:9102})"); s1=pg.evaluate(STATE)
    ok('شحنة من البطاقة: انحذفت ورجعت الشحنة للبطاقة (7 ← 8)',s1['n']==s0['n']-1 and s0['left']['9001']==7 and s1['left']['9001']==8,(s0['left'],s1['left']))
    pg.evaluate(BACK); s2=pg.evaluate(STATE)
    ok('الاسترجاع: الشحنة رجعت والبطاقة انخصمت من جديد (8 ← 7)',s2['n']==s0['n'] and s2['left']['9001']==7 and s2['ch']==s0['ch'],(s2['left'],)); pg.close()
    # 3) حماية: شحنة انسلّمت، وجهاز مش أساسي، وضغطتين
    pg=page(); s0=pg.evaluate(STATE); pg.evaluate("()=>A.chDelGo({id:9103})"); s1=pg.evaluate(STATE)
    ok('شحنة انسلّمت: ما بتنحذف (السجل بيضل)',s1['ch']==s0['ch'] and s1['trash']==0)
    pg.evaluate("()=>{ CL.main='OTHER' }"); pg.evaluate("()=>A.chDelGo({id:9101})"); s2=pg.evaluate(STATE)
    ok('جهاز مش أساسي: ما بيحذف',s2['ch']==s0['ch'] and s2['trash']==0)
    pg.evaluate("()=>{ CL.main=devInfo().id }"); pg.evaluate("()=>{ A.chDelGo({id:9101}); A.chDelGo({id:9101}) }"); s3=pg.evaluate(STATE)
    ok('ضغطتين ورا بعض: بتنحذف مرة وحدة وبتروح للسلة مرة وحدة',s3['n']==s0['n']-1 and s3['trash']==1,(s3['n'],s3['trash'])); pg.close()
    # 4) بطاقات
    pg=page(); s0=pg.evaluate(STATE); pg.evaluate("()=>A.chCardDelGo({id:9001})"); s1=pg.evaluate(STATE)
    ok('بطاقة انستعمل منها (3 شحنات): ما بتنحذف',s1['cards']==s0['cards'] and s1['trash']==0)
    pg.evaluate("()=>{ S.chCards.find(c=>c.id===9002).left=10; S.charges.push({id:9105,no:15,slot:5,name:'x',phone:'0599222222',ts:Date.now(),created:Date.now(),fee:0,paid:1,pm:'card',cardId:9002,out:0}) }")
    pg.evaluate("()=>A.chCardDelGo({id:9002})"); s2=pg.evaluate(STATE)
    ok('بطاقة في شحنة مربوطة فيها: ما بتنحذف',s2['nc']==s0['nc'])
    pg.evaluate("()=>{ S.charges=S.charges.filter(x=>x.id!==9105) }"); inc0=pg.evaluate("()=>chIncome(0)"); pg.evaluate("()=>A.chCardDelGo({id:9002})"); s3=pg.evaluate(STATE)
    ok('بطاقة ما انستعمل منها: انحذفت وراحت للسلة وانشال سعرها من الدخل (30 ₪)',s3['nc']==s0['nc']-1 and s3['trash']==1 and abs((inc0-s3['income'])-30)<1e-9,(s3['nc'],inc0,s3['income']))
    pg.evaluate(BACK); s4=pg.evaluate(STATE)
    ok('استرجاع البطاقة: رجعت زي ما كانت',s4['nc']==s0['nc'] and abs(s4['income']-inc0)<1e-9 and s4['left']['9002']==10); pg.close()
    # 5) استرجاع شحنة لغرفة صارت مشغولة: ما بيغيّر إشي
    pg=page(); pg.evaluate("()=>A.chDelGo({id:9101})"); pg.evaluate("()=>S.charges.push({id:9200,no:30,slot:1,name:'جديد',phone:'0599666666',ts:Date.now(),created:Date.now(),fee:5,paid:0,out:0})"); s0=pg.evaluate(STATE)
    msg=pg.evaluate("()=>{ const t=S.trash.find(x=>!x.back); return trashRestore(t) }"); s1=pg.evaluate(STATE)
    ok('استرجاع شحنة لغرفة صارت مشغولة: بيرفض برسالة وما بيغيّر إشي','مشغولة' in msg and s1['ch']==s0['ch'] and s1['trash']==1,msg); pg.close()
    # 6) المزامنة: جهاز تابع بعت نسخة قديمة من شحنة انحذفت، ما بترجع
    pg=page(); pg.evaluate("()=>A.chDelGo({id:9101})"); s0=pg.evaluate(STATE)
    pg.evaluate("()=>{ const old={id:9101,no:11,slot:1,name:'نقد',phone:'0599333333',ts:1,created:S.chgDel.find(t=>t.id===9101).created,fee:5,paid:1,pm:'cash',out:Date.now()}; applyOp({id:'sync1',k:'chg',ts:Date.now(),charges:[old],cards:[],cfg:null,s2:1,dev:'OTHER'}) }"); s1=pg.evaluate(STATE)
    ok('عملية قديمة من جهاز تابع ما بترجّع شحنة انحذفت (القبر)',s1['n']==s0['n'] and 9101 not in s1['ids'],(s0['n'],s1['n'])); pg.close()
    # 7) الواجهة
    pg=page(); h=pg.evaluate("()=>{ A.chView({id:9101}); const a=!!document.querySelector('#sheetBox [data-act=chDelAsk]'); closeSheet(); A.chView({id:9103}); const b=!!document.querySelector('#sheetBox [data-act=chDelAsk]'); closeSheet(); return {undelivered:a,delivered:b} }")
    ok('زر «حذف الشحنة» بيظهر للشحنة اللي ما انسلّمت بس',h['undelivered'] and not h['delivered'],h)
    h=pg.evaluate("()=>{ A.chNav({v:'cards'}); return {shown:document.querySelector('#view').innerText.includes('بطاقات الشحن المسبقة'), rows:document.querySelectorAll('#view .li').length, del:[...document.querySelectorAll('[data-act=chCardDelAsk]')].map(b=>+b.dataset.id)} }")
    ok('شاشة البطاقات انفتحت وفيها البطاقتين',h['shown'] and h['rows']>=2,h)
    ok('زر حذف البطاقة بيظهر للي ما انستعملت بس (9002 مش 9001)',h['del']==[9002],h['del'])
    pg.evaluate("()=>A.chDelAsk({id:9101})"); ok('نافذة التأكيد بتحذّر من الفلوس (كاش 5 ₪)',pg.evaluate("()=>document.querySelector('#sheetBox').innerText.includes('رجّعت له المبلغ')"))
    ok('أنواع السلة معروفة (شحنة/بطاقة)',pg.evaluate("()=>TRK.chg&&TRK.chcard")); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
