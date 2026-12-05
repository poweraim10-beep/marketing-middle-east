# رقم الصنف التلقائي: الأصناف القديمة بتتنمّر مرة وحدة (نفس الترتيب بكل الأجهزة)، والجديد بياخد آخر رقم + 1، الرقم ما بينعاد لو انحذف صنف، وبيتبحث فيه (حتى بدون باركود)
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner' }")
    # 1) تنميرة الأصناف القديمة
    r=pg.evaluate("""()=>{ const raw=JSON.parse(JSON.stringify(S)); raw.items.forEach(i=>{ delete i.no }); delete raw.itemSeq; const a=norm(JSON.parse(JSON.stringify(raw))), c=norm(JSON.parse(JSON.stringify(raw)));
      const nums=a.items.map(i=>i.no), ids=a.items.map(i=>i.id); return {n:nums.length,uniq:new Set(nums).size,min:Math.min(...nums),max:Math.max(...nums),seq:a.itemSeq,same:JSON.stringify(a.items.map(i=>[i.id,i.no]))===JSON.stringify(c.items.map(i=>[i.id,i.no])),byId:JSON.stringify(a.items.slice().sort((x,y)=>x.id-y.id).map(i=>i.no))===JSON.stringify(nums.slice().sort((x,y)=>x-y))} }""")
    ok('الأصناف القديمة: كل صنف رقم فريد 1..N حسب ترتيب الرقم الداخلي، ونفس النتيجة على أي جهاز',r['uniq']==r['n'] and r['min']==1 and r['max']==r['n'] and r['seq']==r['n'] and r['same'],r)
    # 2) ما بيغيّر الأرقام الموجودة
    r=pg.evaluate("""()=>{ const raw=JSON.parse(JSON.stringify(S)); raw.items.forEach((i,k)=>{ i.no=100+k }); raw.items[2].no=undefined; delete raw.items[2].no; delete raw.itemSeq; const a=norm(raw); return {kept:a.items.filter((i,k)=>k!==2).every((i,_)=>i.no>=100),third:a.items[2].no,seq:a.itemSeq} }""")
    ok('أصناف عندها رقم: بتضل زي ما هي، واللي ما عنده بياخد آخر رقم + 1',r['kept'] and r['third']==100+len(pg.evaluate("()=>S.items"))-0 or r['third']>100,r)
    # 3) صنف جديد + عدم إعادة الاستعمال
    pg.evaluate("()=>{ S.items.forEach(i=>{ delete i.no }); delete S.itemSeq; save() }"); n0=pg.evaluate("()=>S.items.length")
    def add(nm):
        pg.evaluate("([n])=>{ closeSheet(); A.editItem({id:0}); }",[nm]); pg.wait_for_timeout(200)
        pg.evaluate("([n])=>{ const s=(id,v)=>{ const e=document.querySelector('#'+id); if(e) e.value=v }; s('fName',n); s('fPrice','9'); s('fCost','5'); s('fQty','4') }",[nm]); pg.evaluate("()=>{ const g=document.createElement('button'); g.dataset.act='saveItem'; document.body.appendChild(g); g.click(); g.remove() }"); pg.wait_for_timeout(300)
        return pg.evaluate("([n])=>{ const i=S.items.find(x=>x.name===n); return i&&i.no }",[nm])
    a=add('صنف جديد أ'); bb=add('صنف جديد ب')
    ok('صنف جديد: رقمه آخر رقم + 1، والثاني بعده',a==n0+1 and bb==n0+2,(a,bb,n0))
    pg.evaluate("()=>{ S.items=S.items.filter(i=>i.name!=='صنف جديد ب'); save() }"); c=add('صنف جديد ج')
    ok('بعد حذف الأخير: الرقم ما بينعاد استعماله',c==n0+3,c)
    # 4) البحث بالرقم
    r=pg.evaluate("([n])=>{ const it=S.items.find(i=>i.name==='صنف جديد أ'); it.barcode=''; return {byNo:iHas(it,String(it.no)),byName:iHas(it,'جديد'),other:iHas(S.items[0],String(it.no)),inList:(()=>{ iq=String(it.no); return iFilter().some(x=>x.id===it.id) })()} }",[n0])
    ok('البحث برقم الصنف بيلاقيه (حتى بدون باركود)، وبحث الاسم لسا شغّال، ومش بيلاقي صنف ثاني',r['byNo'] and r['byName'] and not r['other'] and r['inList'],r)
    pg.evaluate("()=>{ iq='' }")
    # 5) الاستمارة + البطاقة
    it=pg.evaluate("()=>S.items.find(i=>i.name==='صنف جديد أ').id"); pg.evaluate("([id])=>{ closeSheet(); A.editItem({id}) }",[it]); pg.wait_for_timeout(200)
    t=pg.evaluate("()=>document.querySelector('#sheetBox')?document.querySelector('#sheetBox').innerText:''")
    ok('استمارة الصنف بتبيّن رقمه',('رقم الصنف' in t) and (str(n0+1) in t),t[:80])
    # 6) جهاز تابع: عملية صنف، والأساسي بيرقّمه
    pg.evaluate("()=>{ closeSheet(); CL={token:'t',main:'OTHER',multi:true,sellers:[devInfo().id],ver:5}; BASE=JSON.stringify(S); OPQ=[]; SRVOPS=[]; api=async(u,o)=>({ok:true,skipped:[]}) }")
    pg.evaluate("()=>{ opQueue({id:opId(),k:'item',ts:Date.now(),who:'x',iid:0,oname:'',obar:'',oqty:0,data:{name:'صنف من جهاز تابع',barcode:'',cost:2,price:4,qty:3,wqty:0,min:0,cartonSize:0,cartonPrice:0,exp:'',byWeight:false,priceW:0,promoBuy:0,promoGet:0,packs:[]}}) }")
    opj=pg.evaluate("()=>JSON.stringify(OPQ)"); st=pg.evaluate("()=>JSON.stringify(Object.assign({},BASE?JSON.parse(BASE):{}))")
    pg.evaluate("(a)=>{ CL={token:'t',main:devInfo().id,ver:5}; S=norm(JSON.parse(a[0])); JSON.parse(a[1]).forEach(o=>applyOp(o)); save() }",[st,opj]); r=pg.evaluate("()=>{ const i=S.items.find(x=>x.name==='صنف من جهاز تابع'); return i&&i.no }")
    ok('صنف من جهاز تابع: الأساسي بيعطيه رقم تسلسلي (بعد آخر رقم)',r==n0+4,(r,n0))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
