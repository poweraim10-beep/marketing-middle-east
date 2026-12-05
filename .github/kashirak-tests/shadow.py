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
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
