# أصناف مكررة بنفس الرقم (تصليح المصري): بنشيل النسخ المنفجرة/المكررة بمرة وحدة، بنسخة احتياطية، وللمحل هذا بس. وبعد التصليح: ما في حلقة تضاعف
from playwright.sync_api import sync_playwright
import http.server, functools, os, threading, json
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
try:
    SRV=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)); threading.Thread(target=SRV.serve_forever,daemon=True).start()
except OSError: pass
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SHOP='b04f534587d8c70f5029'
MK="""(shop)=>{ closeSheet(); LICREADY=false; S.mode='owner'; const base=S.items.length, mk=(id,no,name,qty)=>({id,no,name,barcode:'b'+no,cost:1,price:2,qty,wqty:0,min:0,cartonSize:0,cartonPrice:0,exp:'',byWeight:false,priceW:0,promoBuy:0,promoGet:0,unitName:'حبة',packs:[],img:'',noCost:false,cat:'',qb:0});
 S.items=S.items.filter(i=>i.id<1000); S.items.push(mk(1090,825,'كرونة',-2488248),mk(1090,826,'كرونة',72),mk(1091,827,'اوريو',48),mk(1091,828,'اوريو',48),mk(1092,829,'ويسلي',10),mk(1092,830,'ويسلي',10),mk(1096,831,'بسكوت',54),mk(1096,832,'بسكوت',54),mk(1100,836,'مايونيز',-30098718719957),mk(1100,836,'مايونيز',3),mk(1100,837,'مايونيز',23),mk(1101,900,'عادي',7)); S.trash=[]; delete S._itemFix;
 CL={token:'t',main:devInfo().id,multi:true,sellers:[],ver:5,acct:1,phone:'0599',owner:'م',shopId:shop}; window.__before={sales:JSON.stringify(S.sales),cust:JSON.stringify(S.customers),others:JSON.stringify(S.items.filter(i=>i.id<1000||i.id===1101)),n:S.items.length} }"""
VIEW="()=>({n:S.items.length,ids:S.items.filter(i=>i.id>=1090).map(i=>[i.id,i.no,i.qty]),dup:(()=>{const c={};S.items.forEach(i=>c[i.id]=(c[i.id]||0)+1);return Object.values(c).filter(v=>v>1).length})(),trash:S.trash.filter(t=>t.k==='item').length,flag:S._itemFix,aud:S.audit.filter(a=>/أصناف مكررة/.test(a.what)).length,same:{sales:JSON.stringify(S.sales)===window.__before.sales,cust:JSON.stringify(S.customers)===window.__before.cust,others:JSON.stringify(S.items.filter(i=>i.id<1000||i.id===1101))===window.__before.others}})"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page():
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); return pg
    pg=page(); pg.evaluate(MK,SHOP); n=pg.evaluate("()=>itemFix()"); v=pg.evaluate(VIEW)
    ok('التصليح: انشالت 6 نسخ',n==6 and v['trash']==6,(n,v['trash']))
    ok('بقيت نسخة وحدة لكل رقم وما في أرقام مكررة',v['dup']==0,v['ids'])
    q={i:qq for i,_,qq in v['ids']}; ok('الكميات الباقية: 72، 48، 10، 54، و3 (مش المنفجرة)',q.get(1090)==72 and q.get(1091)==48 and q.get(1092)==10 and q.get(1096)==54 and q.get(1100)==3 and q.get(1101)==7,q)
    ok('ما انلمس أي فاتورة أو زبون أو صنف ثاني',v['same']['sales'] and v['same']['cust'] and v['same']['others'],v['same'])
    ok('سجل واحد بالتدقيق وعلم «تم»',v['aud']==1 and v['flag']==1)
    ok('بمرة وحدة: التشغيل الثاني ما بيعمل شي',pg.evaluate("()=>itemFix()")==0 and pg.evaluate(VIEW)['n']==v['n'])
    # محل ثاني: ما بيتأثر
    pg.evaluate(MK,'ANOTHER'); ok('محل ثاني: ما بيتغيّر شي',pg.evaluate("()=>itemFix()")==0 and pg.evaluate(VIEW)['n']==pg.evaluate("()=>window.__before.n"))
    # جهاز غير أساسي: ما بيشتغل
    pg.evaluate(MK,SHOP); pg.evaluate("()=>{ CL.main='OTHER' }"); ok('جهاز مش أساسي: ما بيشتغل',pg.evaluate("()=>itemFix()")==0)
    # الحماية: عملية تعديل صنف على رقم مكرر ما بتتطبّق (هي اللي كانت بتضاعف الكمية)
    pg.evaluate(MK,SHOP); pg.evaluate("()=>{ CL.main=devInfo().id }")
    r=pg.evaluate("()=>{ const a=S.items.find(i=>i.id===1090&&i.no===825), b0=a.qty; const op={id:'x1',k:'item',ts:Date.now(),iid:1090,oname:'كرونة',obar:'b826',oqty:72,data:Object.assign({},S.items.find(i=>i.id===1090&&i.no===826),{qty:60})}; applyOp(op); applyOp(Object.assign({},op,{id:'x2'})); return {before:b0,after:S.items.find(i=>i.id===1090&&i.no===825).qty,twin:S.items.find(i=>i.id===1090&&i.no===826).qty} }")
    ok('رقم مكرر: عملية تعديل الصنف ما بتنطبق (ما في تضاعف)',r['after']==r['before'] and r['twin']==72,r)
    r=pg.evaluate("()=>{ itemFix(); const it=S.items.find(i=>i.id===1090); const before=it.qty; applyOp({id:'y1',k:'item',ts:Date.now(),iid:1090,oname:'كرونة',obar:'b826',oqty:72,data:Object.assign({},it,{qty:60})}); return {before,after:S.items.find(i=>i.id===1090).qty} }")
    ok('بعد التصليح: تعديل الصنف الطبيعي بيشتغل (72 ← 60)',r['before']==72 and r['after']==60,r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
