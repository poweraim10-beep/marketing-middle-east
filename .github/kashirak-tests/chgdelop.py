# حذف شحنة/بطاقة شحن من أي جهاز: بتنبعت كعملية بدون استلام دور، والأساسي بيطبّقها مرة وحدة بنفس منطق الحذف المباشر (سلة المحذوفات، الغرفة، البطاقة)، وبتنتخطى بأمان لو الجوال انسلّم
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP_CH="""()=>{ closeSheet(); LICREADY=false; CL={token:'t',main:devInfo().id,ver:5,acct:1,phone:'0599',owner:'م'}; S.mode='owner'; S.trash=[]; S.chgDel=[];
  S.chg={on:1,slots:6,fee:5,cardN:10,cardP:30,seq:20,cseq:5,slotsSet:1}; const t=Date.now();
  S.chCards=[{id:9001,no:1,name:'زبون بطاقة',phone:'0599111111',n:10,left:7,price:30,pm:'cash',ts:t-9e6,created:t-9e6},      /* مستعملة: 3 من 10 */
             {id:9002,no:2,name:'بطاقة جديدة',phone:'0599222222',n:10,left:10,price:30,pm:'cash',ts:t-8e6,created:t-8e6}];     /* ما انستعملت */
  S.charges=[{id:9101,no:11,slot:1,name:'نقد',phone:'0599333333',ts:t-5e6,created:t-5e6,fee:5,paid:1,pm:'cash',pts:t-5e6,out:0},          /* مدفوعة كاش، ما انسلّمت */
             {id:9102,no:12,slot:2,name:'ببطاقة',phone:'0599111111',ts:t-4e6,created:t-4e6,fee:0,paid:1,pm:'card',cardId:9001,pts:t-4e6,out:0}, /* مدفوعة من البطاقة، ما انسلّمت */
             {id:9103,no:13,slot:3,name:'مسلّم',phone:'0599444444',ts:t-3e6,created:t-3e6,fee:5,paid:1,pm:'cash',pts:t-3e6,out:t-2e6},      /* انسلّمت */
             {id:9104,no:14,slot:4,name:'ما دفع',phone:'0599555555',ts:t-2e6,created:t-2e6,fee:5,paid:0,out:0}];                              /* ما دفع، ما انسلّمت */
  save(); return true }"""
STATE="()=>({ch:(S.charges||[]).map(x=>x.id),cards:(S.chCards||[]).map(x=>x.id),left:Object.fromEntries((S.chCards||[]).map(c=>[c.id,c.left])),trash:(S.trash||[]).length,tomb:(S.chgDel||[]).length,aud:S.audit.filter(a=>/حذف شحنة|حذف بطاقة/.test(a.what)).length})"
ALIGN="(j)=>{ const o=JSON.parse(j)[0]; const arr=o.kind==='k'?S.chCards:S.charges; const x=arr.find(y=>y.id===o.cid); if(x) x.created=o.created }"
CLICK="(o)=>{ const b=document.createElement('button'); b.dataset.act=o.a; b.dataset.id=String(o.id); b.hidden=true; document.body.appendChild(b); b.click(); b.remove() }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP_CH)
        if mode=='seller': pg.evaluate("()=>{ window.__api=[]; CL.main='OTHER'; CL.multi=true; CL.sellers=[devInfo().id]; BASE=JSON.stringify(S); OPQ=[]; SRVOPS=[]; api=async(u,o)=>{ window.__api.push([u,(o&&o.body)||null]); return {ok:true,skipped:[]} } }")
        else: pg.evaluate("()=>{ window.__api=[]; OPQ=[] }")
        return pg
    for tag,act,id_,kind in (('شحنة (كاش)','chDelGo',9101,'c'),('شحنة من البطاقة','chDelGo',9102,'c'),('بطاقة ما انستعملت','chCardDelGo',9002,'k')):
        pg=page('seller'); s0=pg.evaluate(STATE); pg.evaluate(CLICK,{'a':act,'id':id_}); pg.wait_for_timeout(600)
        calls=pg.evaluate("()=>window.__api.map(x=>x[0])"); ops=pg.evaluate("()=>OPQ.map(o=>({k:o.k,t:o.t,kind:o.kind}))"); s1=pg.evaluate(STATE)
        ok(f'[{tag}] ما طلب استلام الدور','/main' not in calls,calls)
        ok(f'[{tag}] انبعتت عملية حذف وحدة',len(ops)==1 and ops[0]['t']=='chdel' and ops[0]['kind']==kind,ops)
        gone=(id_ not in s1['ch']) if kind=='c' else (id_ not in s1['cards'])
        ok(f'[{tag}] بان فوراً: انحذفت وراحت للسلة',gone and s1['trash']==s0['trash']+1,(s0,s1))
        opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
        pg=page('main'); pg.evaluate(ALIGN,opj); s0=pg.evaluate(STATE); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); JSON.parse(j).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj); sm=pg.evaluate(STATE)
        ok(f'[{tag}] الأساسي: انطبقت مرة وحدة (حتى لو وصلت مرتين)',sm['trash']==s0['trash']+1 and sm['tomb']==s0['tomb']+1 and sm['aud']==s0['aud']+1 and ((id_ not in sm['ch']) if kind=='c' else (id_ not in sm['cards'])),(s0,sm)); pg.close()
        pg=page('main'); pg.evaluate(CLICK,{'a':act,'id':id_}); pg.wait_for_timeout(500); sd=pg.evaluate(STATE)
        ok(f'[{tag}] الأساسي مباشرة: نفس نتيجة العملية بالضبط (سلة، قبر، البطاقة، السجل)',sd==sm,(sd,sm)); pg.close()
    # الشحنة من البطاقة: الشحنة بترجع للبطاقة
    pg=page('seller'); pg.evaluate(CLICK,{'a':'chDelGo','id':9102}); pg.wait_for_timeout(400); opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page('main'); pg.evaluate(ALIGN,opj); pg.evaluate("(j)=>{ JSON.parse(j).forEach(o=>applyOp(o)) }",opj); sm=pg.evaluate(STATE)
    ok('شحنة من البطاقة عند الأساسي: رجعت الشحنة للبطاقة (7 ← 8)',sm['left']['9001']==8,sm['left']); pg.close()
    # شحنة انسلّمت: ما بتنبعت من الشاشة، وعند الأساسي لو وصلت عملية بتنتخطى وبتنكتب
    pg=page('seller'); pg.evaluate(CLICK,{'a':'chDelGo','id':9103}); pg.wait_for_timeout(400)
    ok('شحنة انسلّمت: ما انبعتت عملية',pg.evaluate("()=>OPQ.length")==0); pg.close()
    pg=page('main'); s0=pg.evaluate(STATE); pg.evaluate("()=>{ applyOp({id:'x1',k:'rec',t:'chdel',ts:Date.now(),kind:'c',cid:9103,created:S.charges.find(c=>c.id===9103).created}) }"); sm=pg.evaluate(STATE)
    ok('عملية على شحنة انسلّمت: بتنتخطى (ما في حذف) وبتنكتب بالسجل',sm['ch']==s0['ch'] and sm['trash']==0 and sm['aud']==1,(s0,sm)); pg.close()
    # بطاقة انستعملت: ما بتنحذف
    pg=page('main'); s0=pg.evaluate(STATE); pg.evaluate("()=>{ applyOp({id:'x2',k:'rec',t:'chdel',ts:Date.now(),kind:'k',cid:9001,created:S.chCards.find(c=>c.id===9001).created}) }"); sm=pg.evaluate(STATE)
    ok('عملية على بطاقة انستعمل منها: بتنتخطى',sm['cards']==s0['cards'] and sm['trash']==0,(s0,sm)); pg.close()
    pg=page('seller'); r=pg.evaluate("()=>({a:SELLER_NO.has('chDelGo'),b:SELLER_NO.has('chCardDelGo')})")
    ok('chDelGo/chCardDelGo مفتوحين للجهاز التابع',not r['a'] and not r['b'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
