# حذف أصناف المصري اللي كميتها صفر (بطلب المالك): للمحل هذا بس، بمرة وحدة، وبعد تصليح الأرقام المكررة، وبس لو كميتها لسا صفر، والمنشال بالسلة
from playwright.sync_api import sync_playwright
import http.server, functools, os, threading
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
try:
    SRV=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start() if False else threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)).serve_forever,daemon=True).start()
except OSError: pass
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SHOP='b04f534587d8c70f5029'
MK="""(shop)=>{ closeSheet(); LICREADY=false; S.mode='owner'; const mk=(id,name,qty)=>({id,no:id,name,barcode:'b'+id,cost:1,price:2,qty,wqty:0,min:0,cartonSize:0,cartonPrice:0,exp:'',byWeight:false,priceW:0,promoBuy:0,promoGet:0,unitName:'حبة',packs:[],img:'',noCost:false,cat:'',qb:0});
 const Z=ZFIX_IDS; S.items=S.items.filter(i=>!Z.includes(i.id)); S.trash=[]; S.held=[]; delete S._zeroFix; S._itemFix=1;
 S.items.push(mk(Z[0],'صفر1',0),mk(Z[1],'صفر2',0),mk(Z[2],'صفر3',0),mk(Z[3],'صار فيه كمية',5),mk(Z[4],'بطلب مفتوح',0),mk(9999991,'صفر مش بالقائمة',0),mk(Z[5],'مكرر',0),mk(Z[5],'مكرر',0),mk(9999992,'عادي',7));
 S.held.push({id:1,name:'طلب',ts:Date.now(),cart:{lines:[{itemId:Z[4],unit:'piece',count:1}]}});
 CL={token:'t',main:devInfo().id,multi:true,sellers:[],ver:5,acct:1,phone:'0599',owner:'م',shopId:shop}; window.__b={sales:JSON.stringify(S.sales),cust:JSON.stringify(S.customers)} }"""
VIEW="()=>({names:S.items.filter(i=>i.id>=9999990||ZFIX_IDS.slice(0,6).includes(i.id)).map(i=>[i.name,i.qty]),trash:S.trash.filter(t=>t.k==='item').length,flag:S._zeroFix,aud:S.audit.filter(a=>/كميتها صفر/.test(a.what)).length,same:JSON.stringify(S.sales)===window.__b.sales&&JSON.stringify(S.customers)===window.__b.cust})"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate(MK,SHOP); n=pg.evaluate("()=>zeroFix()"); v=pg.evaluate(VIEW); names=[x[0] for x in v['names']]
    ok('انشال 3 أصناف كميتها صفر بالضبط',n==3 and v['trash']==3,(n,v['trash']))
    ok('اللي صارت كميته 5 ما انلمس، واللي عليه طلب مفتوح ما انلمس، والمكرر ما انلمس، والمش بالقائمة ما انلمس',all(x in names for x in ['صار فيه كمية','بطلب مفتوح','مكرر','صفر مش بالقائمة','عادي']) and not any(x in names for x in ['صفر1','صفر2','صفر3']),v['names'])
    ok('الفواتير والزبائن ما انلمسوا، وسجل واحد وعلم «تم»',v['same'] and v['aud']==1 and v['flag']==1)
    ok('بمرة وحدة',pg.evaluate("()=>zeroFix()")==0)
    ok('الاسترجاع من السلة بيرجّع الصنف',pg.evaluate("()=>{ const t=S.trash.find(x=>x.k==='item'&&x.d.name==='صفر1'); const m=trashRestore(t); return m===''&&S.items.some(i=>i.name==='صفر1') }"))
    pg.evaluate(MK,'ANOTHER'); ok('محل ثاني: ما بيتغيّر شي',pg.evaluate("()=>zeroFix()")==0)
    pg.evaluate(MK,SHOP); pg.evaluate("()=>{ delete S._itemFix }"); ok('قبل تصليح الأرقام المكررة: ما بيشتغل',pg.evaluate("()=>zeroFix()")==0)
    pg.evaluate(MK,SHOP); pg.evaluate("()=>{ CL.main='OTHER' }"); ok('جهاز مش أساسي: ما بيشتغل',pg.evaluate("()=>zeroFix()")==0)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
