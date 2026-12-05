# تعديل العربون: حركة فرق (زيادة أو نقص) بنفس طريقة الدفع، الأصلي بيضل، الباقي بيتحسب، ما بيتعدّى سعر الإيجار، للمالك وبالحجز المفتوح بس، وبيوصل من أي جهاز، وما بيلمس باقي الحجوزات
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
MK="""()=>{ closeSheet(); LICREADY=false; S.mode='owner'; const t=Date.now(), dr=S.dresses[0];
  const mk=(id,no,pays,st,price)=>({id,no,dressId:dr.id,dname:dr.name,cname:'زبونة '+no,cphone:'059'+no,event:ymd(t+9*86400000),pick:ymd(t+8*86400000),ret:ymd(t+10*86400000),price:price||100,ins:0,st:st||'booked',pays,created:t-5000*no,ts:t-5000*no,ex:[]});
  S.rentals=[mk(9001,901,[{ts:t-9e5,amt:30,m:'cash',k:'dep'}]), mk(9002,902,[{ts:t-8e5,amt:30,m:'app',am:'بنك فلسطين',k:'dep'}]), mk(9003,903,[{ts:t-7e5,amt:20,m:'cash',k:'dep'},{ts:t-6e5,amt:70,m:'cash',k:'rent'}]), mk(9004,904,[{ts:t-5e5,amt:30,m:'cash',k:'dep'}],'cancel'), mk(9005,905,[{ts:t-4e5,amt:30,m:'cash',k:'dep'}])]; save() }"""
GO="""async([id,v])=>{ A.rentDepEdit({id}); await new Promise(r=>setTimeout(r,200)); const e=document.querySelector('#rdNew'); if(!e) return {noForm:true}; e.value=String(v); window.__t=[]; A.rentDepGo({id}); const r=S.rentals.find(x=>x.id===id); return {pays:r.pays.map(p=>[p.amt,p.m,p.k,p.am||'',!!p.adj]),paid:rPaid(r),left:rLeft(r),toasts:window.__t} }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode='main'):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate("()=>{ closeSheet(); LICREADY=false; "+RENT2+" closeSheet() }"); pg.evaluate(MK)
        pg.evaluate("()=>{ window.__t=[]; const _t=toast; toast=function(x){ window.__t.push(String(x)); return _t.apply(this,arguments) } }")
        if mode=='seller': pg.evaluate("()=>{ CL={token:'t',main:'OTHER',multi:true,sellers:[devInfo().id],ver:5}; BASE=JSON.stringify(S); OPQ=[]; SRVOPS=[]; api=async(u,o)=>{ window.__api=(window.__api||[]); window.__api.push(u); return {ok:true,skipped:[]} } }")
        return pg
    pg=page(); s0=pg.evaluate("()=>JSON.stringify(S.rentals.filter(r=>r.id!==9001))")
    r=pg.evaluate(GO,[9001,20]); ok('نقص العربون 30 ← 20: حركة فرق -10 كاش، الأصلي بضل، المدفوع 20، الباقي 80',r['pays']==[[30,'cash','dep','',False],[-10,'cash','dep','',True]] and r['paid']==20 and r['left']==80,r)
    ok('باقي الحجوزات ما انلمست',pg.evaluate("()=>JSON.stringify(S.rentals.filter(r=>r.id!==9001))")==s0)
    ok('انكتب بسجل العمليات',pg.evaluate("()=>S.audit.some(a=>/تعديل عربون حجز فستان #901 من 30.00 إلى 20.00/.test(a.what))"))
    r=pg.evaluate(GO,[9001,45]); ok('زيادة العربون 20 ← 45: حركة +25',r['pays'][-1]==[25,'cash','dep','',True] and r['paid']==45,r)
    r=pg.evaluate(GO,[9002,50]); ok('عربون بتحويل بنكي: الفرق بنفس الطريقة والحساب (app / بنك فلسطين)',r['pays'][-1]==[20,'app','dep','بنك فلسطين',True] and r['paid']==50,r)
    r=pg.evaluate(GO,[9003,35]); ok('أكبر من المسموح (عربون 35 + إيجار 70 > 100): مرفوض',r['pays']==[[20,'cash','dep','',False],[70,'cash','rent','',False]] and any('أكبر من المسموح' in t for t in r['toasts']),r)
    r=pg.evaluate(GO,[9003,30]); ok('عربون 30 مع إيجار 70 (المجموع 100): مسموح',r['paid']==100 and r['left']==0,r)
    r=pg.evaluate(GO,[9005,30]); ok('بدون تغيير: ما بينكتب شي',len(r['pays'])==1 and any('ما في تغيير' in t for t in r['toasts']),r)
    r=pg.evaluate(GO,[9005,-5]); ok('قيمة سالبة: مرفوضة',len(r['pays'])==1,r)
    r=pg.evaluate(GO,[9004,10]); ok('حجز ملغي: ما بينعدّل',r.get('noForm') or len(r['pays'])==1,r)
    pg.evaluate("()=>{ S.mode='cashier'; S.owner=1 }"); has=pg.evaluate("()=>{ const r=S.rentals.find(x=>x.id===9005); return !!(isOwner())||false }")
    pg.evaluate("()=>{ S.mode='cashier' }"); r=pg.evaluate(GO,[9005,10]); ok('كاشير (مش المالك): ما بيقدر يعدّل العربون',r.get('noForm') or len(r['pays'])==1,r)
    pg.evaluate("()=>{ S.mode='owner'; A.rentView({id:9005}) }"); pg.wait_for_timeout(300)
    ok('الزر «✏️ تعديل العربون» بيظهر للمالك بصفحة الحجز',pg.evaluate("()=>!!document.querySelector('[data-act=rentDepEdit]')")); pg.close()
    # من جهاز ثاني: بينبعت كعملية تأجير والأساسي بيطبّقها مرة وحدة
    pg=page('seller'); r=pg.evaluate(GO,[9001,20]); pg.wait_for_timeout(500)
    ops=pg.evaluate("()=>OPQ.filter(o=>o.k==='rent').map(o=>o.rentals.map(x=>[x.id,x.pays.length]))"); calls=pg.evaluate("()=>window.__api||[]")
    ok('جهاز تابع: بينبعت كعملية تأجير (بدون استلام دور)، والأصل بيضل',ops and ops[-1]==[[9001,2]] and '/main' not in calls,(ops,calls))
    opj=pg.evaluate("()=>JSON.stringify(OPQ)"); pg.close()
    pg=page(); pg.evaluate("(j)=>{ const ops=JSON.parse(j), o=ops.find(x=>x.k==='rent'); S.rentals.find(x=>x.id===9001).created=o.rentals[0].created; ops.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); ops.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))) }",opj)
    ok('الأساسي: انطبقت مرة وحدة (حتى لو وصلت مرتين)',pg.evaluate("()=>{ const r=S.rentals.find(x=>x.id===9001); return [r.pays.length,rPaid(r)] }")==[2,20],pg.evaluate("()=>S.rentals.find(x=>x.id===9001).pays.length")); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
