# حذف قيد «دين سابق» مكرر (للمالك فقط): بيقلّ الدين بنفس المبلغ، بيروح لسلة المحذوفات وبينرجّع، ومن أي جهاز بيصير عملية، والأساسي بيطبّقها مرة وحدة
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP=open('olddebtop.py',encoding='utf8').read().split('SETUP="""')[1].split('"""')[0]
LED="()=>{ const c=S.customers.find(x=>x.id===777); return {n:c.ledger.length,bal:balance(c),trash:(S.trash||[]).filter(t=>t.k==='led').length,aud:S.audit.filter(a=>/حذف قيد دين سابق/.test(a.what)).length,others:JSON.stringify(S.customers.filter(x=>x.id!==777).map(x=>[x.id,x.ledger.length])) } }"
SEEDL="()=>{ const c=S.customers.find(x=>x.id===777); const T=1796000000000; c.ledger=[{ts:T,amt:98,note:'دين سابق'},{ts:T+1000,amt:43,note:'دين سابق: 25/11'},{ts:T+2000,amt:55,note:'دين سابق: 26/11'},{ts:T+3000,amt:-10,note:'دفعة نقدية'},{ts:T+4000,amt:7,note:'فاتورة 5',sid:5}]; save() }"
CLK="([a,d])=>{ const b=document.createElement('button'); b.dataset.act=a; Object.entries(d||{}).forEach(([k,v])=>b.dataset[k]=String(v)); b.hidden=true; document.body.appendChild(b); b.click(); b.remove() }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode,role='owner'):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.customers.push({id:777,name:'زبون تجريبي',phone:'0599',ledger:[]}); save() }"); pg.evaluate(SEEDL)
        pg.evaluate(SETUP,mode); pg.evaluate("(r)=>{ S.mode=r }",role); return pg
    pg=page('main'); pg.evaluate("()=>A.party({kind:'customers',id:777})"); pg.wait_for_timeout(200)
    nb=pg.evaluate("()=>document.querySelectorAll('[data-act=ledDel]').length"); ok('المالك: زر الحذف ظاهر لقيود «دين سابق» التلاتة بس (مش الدفعة ولا الفاتورة)',nb==3,nb)
    pg.close()
    pg=page('main','cashier'); pg.evaluate("()=>A.party({kind:'customers',id:777})"); pg.wait_for_timeout(200); ok('الكاشير: ما في زر حذف',pg.evaluate("()=>document.querySelectorAll('[data-act=ledDel]').length")==0); pg.close()
    pg=page('main'); l0=pg.evaluate(LED); pg.evaluate(CLK,['ledDel',{'id':777,'ts':1796000000000,'amt':98}]); pg.wait_for_timeout(300); l1=pg.evaluate(LED)
    ok('حذف الأصل 98: الدين نقص 98 بالضبط، القيد للسلة، وانكتب بالسجل',l1['n']==l0['n']-1 and abs((l0['bal']-l1['bal'])-98)<0.001 and l1['trash']==1 and l1['aud']==1,(l0,l1))
    ok('باقي الزبائن ما انلمسوا',l1['others']==l0['others'])
    pg.evaluate(CLK,['ledDel',{'id':777,'ts':1796000004000,'amt':7}]); pg.wait_for_timeout(100); ok('قيد الفاتورة ما بينحذف من هون',pg.evaluate(LED)['n']==l1['n'])
    tid=pg.evaluate("()=>(S.trash||[]).find(t=>t.k==='led').id"); pg.evaluate("(id)=>{ A.trashBack({id}) }",tid); pg.wait_for_timeout(200); l2=pg.evaluate(LED)
    ok('الاسترجاع من السلة: رجع القيد والدين زي ما كان، بدون تكرار',l2['n']==l0['n'] and abs(l2['bal']-l0['bal'])<0.001,(l0,l2)); pg.close()
    # جهاز تابع
    pg=page('seller'); pg.evaluate(CLK,['ledDel',{'id':777,'ts':1796000000000,'amt':98}]); pg.wait_for_timeout(400)
    ops=pg.evaluate("()=>OPQ.map(o=>[o.k,o.t])"); calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ok('جهاز تابع: عملية بدون استلام دور، وبان فوراً',ops==[['rec','delled']] and '/main' not in calls and pg.evaluate(LED)['n']==4,(ops,calls)); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); a=pg.evaluate(LED); pg.evaluate("(j)=>{ const L=JSON.parse(j); L.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); L.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj); c=pg.evaluate(LED)
    ok('الأساسي: انطبقت مرة وحدة (حتى لو وصلت مرتين)',c['n']==a['n']-1 and abs((a['bal']-c['bal'])-98)<0.001 and c['trash']==1 and c['aud']==1,(a,c)); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
