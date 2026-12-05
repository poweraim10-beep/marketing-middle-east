# وضع الظل (محلي فقط، بدون سيرفر): نفس سلسلة العمليات بترتيبات وتكرارات مختلفة لازم تعطي نفس البيانات بالضبط
# هاد شرط أساسي قبل ما السيرفر يطبّق العمليات: النتيجة ما تعتمد على ترتيب الوصول ولا على التكرار
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP=open('olddebtop.py',encoding='utf8').read().split('SETUP="""')[1].split('"""')[0]
CLICK="([a,d])=>{ const b=document.createElement('button'); b.dataset.act=a; Object.entries(d||{}).forEach(([k,v])=>b.dataset[k]=String(v)); b.hidden=true; document.body.appendChild(b); b.click(); b.remove() }"
HASH="()=>{ const f=x=>JSON.stringify(x); return f({items:S.items.map(i=>[i.id,i.name,i.qty]).sort(),cust:S.customers.map(c=>[c.id,c.name,c.ledger.map(e=>[e.ts,e.amt,e.note])]).sort(),sup:(S.suppliers||[]).map(c=>[c.id,c.name,c.ledger.map(e=>[e.ts,e.amt,e.note])]).sort(),sales:S.sales.map(s=>[s.ts,s.total]).sort(),exp:(S.expenses||[]).map(e=>[e.ts,e.amt]).sort(),closes:S.closes.map(c=>[c.ts,c.counted]),trash:(S.trash||[]).map(t=>[t.k,t.t]).sort(),audit:S.audit.length}) }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode,fixed=False):
        pg=b.new_page(viewport={'width':390,'height':844});
        if fixed: pg.clock.set_fixed_time('2026-12-05T10:00:00')
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.items=S.items.filter(x=>x.id!==9999); S.items.push({id:9999,name:'صنف للحذف',barcode:'',cost:1,price:2,qty:3,min:0}); save() }")
        pg.evaluate(SETUP,mode); return pg
    # نولّد عمليات حقيقية من جهاز تابع
    pg=page('seller')
    pg.evaluate("()=>{ document.body.insertAdjacentHTML('beforeend','<input id=\"cnt\" value=\"5\">'); A.closeDay() }"); pg.wait_for_timeout(50)
    pg.evaluate(CLICK,['delItem',{'id':9999}]); pg.wait_for_timeout(50)
    pg.evaluate("()=>{ A.party({kind:'suppliers',id:778}) }"); pg.wait_for_timeout(250)
    pg.evaluate("()=>{ document.querySelector('#spAmt').value='40'; document.querySelector('#spDet').value='x' }"); pg.evaluate(CLICK,['supPre',{'id':778}]); pg.wait_for_timeout(300)
    ops=pg.evaluate("()=>JSON.parse(JSON.stringify(OPQ))"); pg.close()
    ok('تولّدت عدة عمليات حقيقية من جهاز تابع',len(ops)>=3,[(o['k'],o.get('t')) for o in ops])
    import json, random
    J=json.dumps
    def replay(seq,sort):
        pg=page('main',True); h0=pg.evaluate(HASH)
        pg.evaluate("([j,s])=>{ let L=JSON.parse(j); if(s) L.sort((a,b)=>a.ts-b.ts); L.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",[J(seq),sort])
        h=pg.evaluate(HASH); pg.close(); return h0,h
    h0,hA=replay(ops,True)
    ok('الأساس تغيّر فعلاً بعد تطبيق العمليات (الفحص مش فاضي)',h0!=hA)
    dup=ops+ops+ops[::-1]
    _,hB=replay(dup,True); ok('تكرار العمليات (3 مرات وبترتيب مقلوب) مع ترتيب بالوقت: نفس النتيجة بالضبط',hA==hB,'' if hA==hB else (hA[-400:],hB[-400:]))
    random.seed(7); ok_all=True
    for i in range(5):
        sh=ops[:]; random.shuffle(sh); sh=sh+random.sample(ops,len(ops)); _,hC=replay(sh,True); ok_all&=(hC==hA)
    ok('5 ترتيبات عشوائية مع تكرار (والسيرفر بيرتّب بالوقت): نفس النتيجة بالضبط',ok_all)

    # مجموعة ثانية: بيع نقدي وبيع دين ودفعة ومصروف ومرتجع وحذف فاتورة وشراء (عمليات مبنية بنفس شكل اللي بيبعتها الجهاز التابع)
    pg=page('seller',True)
    ops2=pg.evaluate("""()=>{ const T=Date.parse('2026-12-05T10:00:00')+1000, a=S.items[0], b=S.items[1];
      const sale=(id,ts,it,n,debt)=>({id,k:'sale',ts,lines:[lineOf(it,'piece',n)],disc:0,fee:0,total:it.price*n,cost:it.cost*n,pays:debt?{cash:0,app:0,debt:it.price*n}:{cash:it.price*n,app:0,debt:0},dName:debt?'زبون تجريبي':''});
      return [ sale('X1',T,a,3,false), sale('X2',T+10,b,2,true), {id:'X3',k:'pay',ts:T+20,cid:777,cname:'زبون تجريبي',amt:5},
        {id:'X4',k:'exp',ts:T+30,name:'كهرباء',amt:12,per:'day'},
        {id:'X5',k:'rec',t:'ret',ts:T+40,sid:0,sts:T,tot:a.price*3,items:[[0,1]],who:'x'},
        {id:'X6',k:'rec',t:'buy',ts:T+50,iid:a.id,iname:a.name,qty:4,cost:a.cost,paid:'cash',who:'x'},
        {id:'X7',k:'rec',t:'delsale',ts:T+60,sid:0,sts:T+10,tot:b.price*2,who:'x'} ] }"""); pg.close()
    ops_all=ops+ops2
    h0,hA=replay(ops_all,True)
    ok('بيع، دين، دفعة، مصروف، مرتجع، شراء، حذف فاتورة: الأساس تغيّر',h0!=hA)
    _,hB=replay(ops_all+ops_all[::-1]+ops_all,True); ok('كل الأنواع: تكرار 3 مرات وبترتيب مقلوب: نفس النتيجة بالضبط',hA==hB,'' if hA==hB else (hA[:300],hB[:300]))

    pg=page('main',True); b0=pg.evaluate("()=>[S.returns.length,S.expenses.length,S.sales.length,(S.trash||[]).filter(t=>t.k==='sale').length,S.items[0].qty,S.customers.find(x=>x.id===777).ledger.length]")
    pg.evaluate("(j)=>{ JSON.parse(j).sort((a,b)=>a.ts-b.ts).forEach(o=>applyOp(o)) }",J(ops2)); b1=pg.evaluate("()=>[S.returns.length,S.expenses.length,S.sales.length,(S.trash||[]).filter(t=>t.k==='sale').length,S.items[0].qty,S.customers.find(x=>x.id===777).ledger.length]"); pg.close()
    ok('كل نوع عملية انطبق فعلاً (مش انتخطى): مرتجع +1، مصروف +1، فواتير +1 (بيعتين وحذف وحدة)، سلة +1',b1[0]==b0[0]+1 and b1[1]==b0[1]+1 and b1[2]==b0[2]+1 and b1[3]==b0[3]+1,(b0,b1))
    ok_all=True
    for i in range(8):
        sh=ops_all[:]; random.shuffle(sh); sh=sh+random.sample(ops_all,len(ops_all)); _,hC=replay(sh,True); ok_all&=(hC==hA)
    ok('كل الأنواع: 8 ترتيبات عشوائية مع تكرار: نفس النتيجة بالضبط',ok_all)

    # نفس العمليات بكود applyOp الحقيقي لكن خارج المتصفح (Node): لازم تطلع نفس بصمة المتصفح بالضبط
    import subprocess, tempfile, os
    pg=page('main',True); base=pg.evaluate("()=>JSON.stringify(S)"); pg.close()
    pg=page('main',True); pg.evaluate("(j)=>{ JSON.parse(j).sort((a,b)=>a.ts-b.ts).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",J(ops_all)); hBr=pg.evaluate(HASH); pg.close()
    d=tempfile.mkdtemp(); open(d+'/in.json','w',encoding='utf8').write(J({'base':base,'ops':ops_all}))
    r=subprocess.run(['node','nodeapply.js','../../kashirak/index.html',d+'/in.json'],capture_output=True,text=True,encoding='utf8')
    hNode=r.stdout; ok('Node شغّل applyOp الحقيقي بدون أخطاء',r.returncode==0 and len(hNode)>50,r.stderr[:300])
    ok('نتيجة Node (خارج المتصفح) = نتيجة المتصفح بالضبط، لكل أنواع العمليات',hNode==hBr,'' if hNode==hBr else (hBr[:250],hNode[:250]))

    # اختياري (يدوي، مش بالبوابة): نفس العمليات داخل workerd (بيئة Cloudflare المحلية). SHADOW_WORKER=http://localhost:8799
    if os.environ.get('SHADOW_WORKER'):
        import urllib.request
        rq=urllib.request.Request(os.environ['SHADOW_WORKER'],data=open(d+'/in.json','rb').read(),method='POST'); hW=urllib.request.urlopen(rq,timeout=120).read().decode('utf8')
        ok('نتيجة workerd (بيئة Cloudflare) = نتيجة المتصفح بالضبط',hW==hBr,'' if hW==hBr else (hBr[:250],hW[:250]))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
