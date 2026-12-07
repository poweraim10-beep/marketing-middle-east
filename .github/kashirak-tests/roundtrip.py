# حفظ ومزامنة ونسخ احتياطي: بيانات المولد والغاز بتنحفظ وترجع كاملة (نفس الأرقام بالضبط) بعد الحفظ المحلي، والرفع/الاستلام، والنسخ الاحتياطي، وعلى جهاز تابع
from playwright.sync_api import sync_playwright
import http.server, functools, os, threading
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
try:
    SRV=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)); threading.Thread(target=SRV.serve_forever,daemon=True).start()
except OSError: pass
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
FILL="""()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.pw={on:1,name:'م',rate:4.1,lateDays:3,dueDays:2}; S.pwSubs=[]; S.gas={on:1,name:'غ',grace:3}; S.gasLists=[];
 const o=(t,x)=>applyOp(Object.assign({t,k:'rec',id:'o'+Math.random(),ts:Date.now(),who:'x'},x));
 o('pwsub',{sub:{uid:'A',name:'علي',idNo:'111',phone:'0599',startRead:100,fee:50,rate:0.5}}); o('pwread',{uid:'A',cur:130.25,rate:0.5}); o('pwpay',{uid:'A',amt:20,m:'app'});
 o('gslist',{list:{uid:'L',name:'كشف 1',cat:'8'}}); o('gsadd',{lu:'L',people:[{puid:'p',name:'منى',idNo:'9',phone:'0569',size:12}]}); o('gsrecv',{lu:'L',pu:'p',price:35,paid:10,m:'cash'}); o('gsfill',{lu:'L',pus:['p'],grace:2});
 window.__snap=()=>JSON.stringify([S.pwSubs,S.gasLists,S.pw,S.gas,pwBal(S.pwSubs[0]),gsDue(S.gasLists[0].people[0]),pwIncome(0),gsIncome(0)]); window.__ref=window.__snap(); save() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page():
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); return pg
    pg=page(); pg.evaluate(FILL)
    pg.evaluate(FILL); ref=pg.evaluate("()=>window.__ref")
    r=pg.evaluate("()=>{ const txt=JSON.stringify(S); CL={token:'t',main:devInfo().id,multi:true,sellers:[],ver:5,acct:1,phone:'0599',owner:'م',shopId:'x'}; applyRemote(txt,6,Date.now()); return window.__snap()===window.__ref }"); ok('رفع واستلام (نسخة السيرفر): نفس البيانات والأرصدة بالضبط',r)
    r=pg.evaluate("()=>{ const t=JSON.stringify(S); S=norm(JSON.parse(t)); const a=window.__snap(); S=norm(JSON.parse(JSON.stringify(S))); return a===window.__ref&&window.__snap()===window.__ref }"); ok('نسخة احتياطية واسترجاع مرتين: ما بتتغيّر ولا بتتضاعف',r)
    r=pg.evaluate("()=>{ const t=JSON.stringify(S); BASE=t; CL={token:'t',main:'OTHER',multi:true,sellers:[devInfo().id],ver:5,acct:1,phone:'0599',owner:'م'}; OPQ=[]; S=norm(JSON.parse(t)); const before=window.__snap(); const op={t:'pwpay',k:'rec',id:'n1',ts:Date.now(),who:'x',uid:'A',amt:5,m:'cash',s2:1,dev:devInfo().id}; opQueue(op); const after=JSON.parse(window.__snap()); return {bal:after[4],subs:S.pwSubs.length,lists:S.gasLists.length,opq:OPQ.length} }")
    ok('جهاز تابع: بيرى كل البيانات ويضيف دفعة بدون ما يخرّب (الرصيد 5 أقل)',r['subs']==1 and r['lists']==1 and r['opq']==1 and abs(r['bal']-(pg.evaluate("()=>JSON.parse(window.__ref)[4]")-5))<0.001,r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
