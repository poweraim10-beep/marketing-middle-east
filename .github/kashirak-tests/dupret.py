# تصليح الفواتير المكررة المرجّعة: بيشيل الفاتورة المكررة مع إرجاعها مع بعض، والصافي بالمخزون والدين صفر. بس بالمحل اللي وافق، وبيتخطى أي مجموعة أرقامها ما ظبطت.
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
# mode: full = 3 مكررة كلها مرجّعة | partial = وحدة مرجّعة نص كميتها بس | tamper = إرجاع كامل بس سطر الدين بالدفتر ناقص | mixed = وحدة مرجّعة ووحدة لا
MK="""([shop,mode])=>{ closeSheet(); LICREADY=false; CL=Object.assign(CL||{},{token:'t',main:devInfo().id,shopId:shop,ver:3}); CLS.busy=true;
  const it=S.items[0]; S.customers.push({id:S.nextId++,name:'زبون مرجّع',phone:'',ledger:[]}); const c=S.customers[S.customers.length-1];
  const t=Date.now()-3600e3, base={k:'sale',ts:t,s2:1,lines:[lineOf(it,'piece',2)],disc:0,fee:0,total:it.price*2,cost:it.cost*2,pays:{cash:0,app:0,debt:it.price*2},dName:'زبون مرجّع'};
  for(let i=0;i<4;i++) opSale(Object.assign(JSON.parse(JSON.stringify(base)),{id:'X'+i}));
  opSale({id:'Y',k:'sale',ts:t+5,lines:[lineOf(it,'piece',1)],disc:0,fee:0,total:it.price,cost:it.cost,pays:{cash:it.price,app:0,debt:0}});
  const G=S.sales.filter(s=>s.op&&s.op.startsWith('X')).sort((a,b)=>a.id-b.id), keep=G[0];
  const ret=(s,cnt,withLedger)=>{ const l=s.lines[0], per=l.baseQty/l.count, amount=r2(l.price*cnt*((s.total-(s.fee||0))/(l.price*l.count)));
    s.ret=s.ret||{}; s.ret[0]=cnt; S.returns.push({id:Date.now()+s.id,ts:Date.now(),saleId:s.id,lines:[{name:l.name,itemId:l.itemId,count:cnt,baseQty:r3(per*cnt),amount,cost:r2(l.cost*per*cnt)}],amount,cost:0,method:'debt'});
    s.returns=(s.returns||[]).concat(amount); if(withLedger) c.ledger.push({ts:Date.now()+s.id,amt:-amount,note:'إرجاع من فاتورة '+s.id,noCash:true}); it.qty=r3(it.qty+per*cnt) };
  const dups=G.slice(1);
  if(mode==='full'){ dups.forEach(s=>ret(s,2,true)) }
  if(mode==='partial'){ ret(dups[0],1,true); ret(dups[1],2,true); ret(dups[2],2,true) }
  if(mode==='tamper'){ ret(dups[0],2,false); ret(dups[1],2,true); ret(dups[2],2,true) }
  if(mode==='mixed'){ ret(dups[0],2,true) }
  save(); return {keep:keep.id, ids:G.map(s=>s.id), cid:c.id, iid:it.id, tot:keep.total, per:keep.lines[0].baseQty} }"""
SNAP="""(a)=>{ const c=S.customers.find(x=>x.id===a.cid), it=S.items.find(x=>x.id===a.iid); return {sales:S.sales.length, rets:S.returns.length, led:c.ledger.length, bal:balance(c), qty:it.qty, ids:S.sales.map(s=>s.id).filter(i=>a.ids.includes(i))} }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(shop,mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        a=pg.evaluate(MK,[shop,mode]); return pg,a,pg.evaluate(SNAP,a)
    RA='0f3d7b8c2b38d61cce8a'
    # 1) الحالة الحقيقية: 3 مكررة كلها مرجّعة
    pg,a,s0=page(RA,'full'); n=pg.evaluate("()=>dupRetFix()"); s1=pg.evaluate(SNAP,a)
    ok('الرائد (3 مرجّعة): شال الفواتير الثلاث وخلّى الأصلية',n==3 and s1['sales']==s0['sales']-3 and s1['ids']==[a['keep']],(s0,s1))
    ok('الرائد: شال الإرجاعات الثلاثة وأسطر الدفتر الستة (3 فاتورة + 3 إرجاع)',s1['rets']==s0['rets']-3 and s1['led']==s0['led']-6,(s0,s1))
    ok('الرائد: الدين بالضبط زي ما كان (الصافي صفر)',s1['bal']==s0['bal'],(s0['bal'],s1['bal']))
    ok('الرائد: المخزون بالضبط زي ما كان (الصافي صفر)',abs(s1['qty']-s0['qty'])<1e-9,(s0['qty'],s1['qty']))
    ok('الرائد: انحفظت نسخة كاملة قبل التصليح وانكتب بالسجل',pg.evaluate("async()=>!!(S._dupRetBk&&await idb('readonly',st=>st.get(S._dupRetBk)))") and 'مرجّعة' in pg.evaluate("()=>S.audit[S.audit.length-1].what"))
    ok('الرائد: التشغيل مرة ثانية ما بيغيّر إشي',pg.evaluate("()=>dupRetFix()")==0 and pg.evaluate(SNAP,a)==s1); pg.close()
    # 2) حماية: ما بيلمس لما الأرقام ما بتظبط
    for mode,why in (('partial','إرجاع جزئي'),('tamper','سطر دين ناقص بالدفتر')):
        pg,a,s0=page(RA,mode); n=pg.evaluate("()=>dupRetFix()"); s1=pg.evaluate(SNAP,a)
        ok(f'الرائد ({why}): ما انلمس إشي',n==0 and s1==s0,(s0,s1)); pg.close()
    # 3) مجموعة فيها مرجّعة وغير مرجّعة: المرجّعة صافيها صفر، وغير المرجّعة بترجع كميتها زي dupFix
    pg,a,s0=page(RA,'mixed'); n=pg.evaluate("()=>dupRetFix()"); s1=pg.evaluate(SNAP,a)
    ok('الرائد (مرجّعة + غير مرجّعة): شال النسخ الثلاث وخلّى الأصلية بس',n==3 and s1['ids']==[a['keep']] and s1['rets']==0,(s0,s1))
    ok('الرائد (مختلطة): الدين صار مرة وحدة، والمخزون رجع للنسختين غير المرجّعتين بس (المرجّعة صافيها صفر)',s1['led']==1 and s1['bal']==a['tot'] and abs(s1['qty']-(s0['qty']+2*a['per']))<1e-9,(a,s0,s1)); pg.close()
    # 4) محل ثاني: ما بيلمس إشي
    pg,a,s0=page('otherShop123','full'); n=pg.evaluate("()=>dupRetFix()"); s1=pg.evaluate(SNAP,a)
    ok('محل ثاني (ما وافق): ما انلمس إشي',n==0 and s1==s0,(s0,s1)); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
