# نظام الأمان: إشارة حمرا لأي عملية ما انسجّلت، فحص بيانات المولد والغاز، واسترجاع عمليات المولد والغاز الضايعة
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
SETUP="""()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.pw={on:1,name:'م',rate:4,lateDays:3,dueDays:2}; S.pwSubs=[]; S.gas={on:1,name:'غ',grace:3}; S.gasLists=[]; S.trash=[]; S.alerts=[]; DOSIG={}; tab='home'; sub=''; save();
 window.o=(t,x)=>{ const op=Object.assign({t,k:'rec',id:'o'+Math.random(),ts:Date.now(),who:'x'},x); applyOp(op); return op }; render() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP)
    # ===== إشارة حمرا =====
    ok('بدون مشاكل: ما في شريط حمر',pg.evaluate("()=>{ alertBarUI(); const b=document.querySelector('#alertBar'); return !b||b.hidden }"))
    pg.evaluate("()=>{ o('pwsub',{sub:{uid:'A',name:'علي',startRead:0}}); o('pwread',{uid:'A',cur:10,rate:4}); o('pwread',{uid:'A',cur:5,rate:4}) }")
    r=pg.evaluate("()=>({n:(S.alerts||[]).length,red:(S.alerts||[]).filter(a=>a.lvl==='red').length,bar:(()=>{const b=document.querySelector('#alertBar'); return b&&!b.hidden&&b.innerText.includes('ما انسجّلت')})(),toast:document.querySelector('#toast').className})")
    ok('قراءة غلط (أقل من السابقة): إشارة حمرا + شريط + توست أحمر',r['red']>=1 and r['bar'] and 'err' in r['toast'],r)
    ok('عملية على مشترك مش موجود: بتنرفض وبتنبّه (مش بصمت)',pg.evaluate("()=>{ const n=S.alerts.length; o('pwpay',{uid:'ZZZ',amt:10,m:'cash'}); return S.alerts.length>n }"))
    ok('دفعة بمبلغ غلط: بتنبّه',pg.evaluate("()=>{ const n=S.alerts.length; o('pwpay',{uid:'A',amt:-5,m:'cash'}); return S.alerts.length>n }"))
    pg.evaluate("()=>{ o('gslist',{list:{uid:'L',name:'ك'}}); o('gsadd',{lu:'L',people:[{puid:'p1',name:'أحمد',size:12}]}) }")
    ok('تسليم جرة مش معبّأة: بينبّه',pg.evaluate("()=>{ const n=S.alerts.length; o('gsdone',{lu:'L',pu:'p1'}); return S.alerts.length>n }"))
    ok('تعبئة جرة مش مستلمة: بينبّه',pg.evaluate("()=>{ const n=S.alerts.length; o('gsfill',{lu:'L',pus:['p1'],grace:2}); return S.alerts.length>n }"))
    ok('استلام جرة مستلمة من قبل: بينبّه',pg.evaluate("()=>{ o('gsrecv',{lu:'L',pu:'p1',price:30,paid:30,m:'cash'}); const n=S.alerts.length; o('gsrecv',{lu:'L',pu:'p1',price:30,paid:30,m:'cash'}); return S.alerts.length>n }"))
    ok('عملية على كشف مش موجود: بتنبّه',pg.evaluate("()=>{ const n=S.alerts.length; o('gsadd',{lu:'NOPE',people:[{puid:'x',name:'س'}]}); return S.alerts.length>n }"))
    pg.evaluate("()=>{ alertsOpen = null }") if False else None
    ok('زر «تم» بيخفي الشريط والسجل بيضل',pg.evaluate("()=>{ const n=S.alerts.length; A.alertsOk(); const b=document.querySelector('#alertBar'); return b.hidden&&S.alerts.length===n&&S.alerts.every(a=>a.seen) }"))
    ok('خطأ داخلي بالبرنامج: بينعمل تنبيه برتقالي',pg.evaluate("()=>{ const n=S.alerts.length; window.dispatchEvent(new ErrorEvent('error',{message:'boom test',error:new Error('boom test')})); return S.alerts.length>n&&S.alerts[S.alerts.length-1].lvl==='amber' }"))
    # ===== فحص البيانات =====
    pg.evaluate(SETUP)
    ok('بيانات سليمة: الفحص ما بيلقى شي',pg.evaluate("()=>{ o('pwsub',{sub:{uid:'A',name:'علي',idNo:'1',startRead:0}}); o('pwread',{uid:'A',cur:10,rate:4}); o('pwpay',{uid:'A',amt:10,m:'cash'}); o('gslist',{list:{uid:'L',name:'ك'}}); o('gsadd',{lu:'L',people:[{puid:'p1',name:'أحمد',idNo:'5',size:12}]}); o('gsrecv',{lu:'L',pu:'p1',price:30,paid:30,m:'cash'}); return dataCheck().length }")==0)
    pg.evaluate("()=>{ S.pwSubs.push(JSON.parse(JSON.stringify(Object.assign(S.pwSubs[0],{}))) ); S.pwSubs[1].uid='A2' }")
    ok('مشترك مكرر (نفس الهوية والاسم): الفحص بيلقاه (أحمر)',pg.evaluate("()=>dataCheck().some(f=>f.lvl==='err'&&/مكرر/.test(f.msg))"))
    pg.evaluate(SETUP); pg.evaluate("()=>{ o('pwsub',{sub:{uid:'A',name:'علي',startRead:0}}); o('pwread',{uid:'A',cur:10,rate:4}); o('pwread',{uid:'A',cur:20,rate:4}); S.pwSubs[0].rd[1].prev=7 }")
    ok('سلسلة قراءات مقطوعة: بيلقاها',pg.evaluate("()=>dataCheck().some(f=>/سلسلة القراءات/.test(f.msg))"))
    pg.evaluate("()=>{ S.pwSubs[0].rd[1].prev=10; S.pwSubs[0].rd[1].amt=1 }"); ok('فاتورة مش = استهلاك × سعر، وفواتير الدفتر مختلفة عن القراءات: بيلقاهم',pg.evaluate("()=>{ const m=dataCheck().map(f=>f.msg).join('|'); return /الاستهلاك × السعر/.test(m)&&/فواتير الدفتر/.test(m) }"))
    pg.evaluate(SETUP); pg.evaluate("()=>{ o('pwsub',{sub:{uid:'A',name:'علي',startRead:0}}); o('pwread',{uid:'A',cur:10,rate:4}); o('pwpay',{uid:'A',amt:5,m:'cash'}); S.pwSubs[0].led.push(Object.assign({},S.pwSubs[0].led.find(e=>e.type==='pay'),{rid:'dup'})) }")
    ok('دفعة مكررة بنفس المبلغ خلال دقيقتين: بيلقاها (برتقالي)',pg.evaluate("()=>dataCheck().some(f=>f.lvl==='warn'&&/دفعتين متطابقتين/.test(f.msg))"))
    pg.evaluate(SETUP); pg.evaluate("()=>{ o('gslist',{list:{uid:'L',name:'ك'}}); o('gsadd',{lu:'L',people:[{puid:'p1',name:'أحمد',idNo:'5',size:12}]}); S.gasLists[0].people.push(Object.assign({},S.gasLists[0].people[0],{uid:'p2'})); S.gasLists[0].people[0].st='got'; S.gasLists[0].people[0].price=0 }")
    ok('غاز: شخص مكرر وجرة مستلمة بدون سعر: بيلقاهم',pg.evaluate("()=>{ const m=dataCheck().map(f=>f.msg).join('|'); return /مكرر/.test(m)&&/بدون سعر/.test(m) }"))
    ok('صندوق الفحص بالرئيسية بيظهر باللون الأحمر',pg.evaluate("()=>{ tab='home'; render(); return !!document.querySelector('[data-act=dcOpen]') && document.querySelector('#view').innerText.includes('فحص البيانات لقى') }"))
    # ===== استرجاع العمليات =====
    pg.evaluate(SETUP)
    r=pg.evaluate("""async()=>{ CL=Object.assign(CL||{},{token:'t',main:devInfo().id,ver:9}); S.mode='owner';
      await idb('readwrite',st=>st.put(JSON.stringify({txt:JSON.stringify(S),ver:9}),SBK)); const baseTxt=JSON.stringify(S);
      o('pwsub',{sub:{uid:'A',name:'علي',idNo:'1',phone:'0599',startRead:100,fee:50,rate:0.5}}); o('pwread',{uid:'A',cur:140,rate:0.5}); o('pwpay',{uid:'A',amt:20,m:'app'}); o('pwsub',{sub:{uid:'B',name:'سعاد',startRead:0}}); o('pwread',{uid:'B',cur:30,rate:4});
      o('gslist',{list:{uid:'L',name:'كشف 1',cat:'8'}}); o('gsadd',{lu:'L',people:[{puid:'p1',name:'أحمد',idNo:'5',phone:'0599',size:12},{puid:'p2',name:'منى',size:6},{puid:'p3',name:'خالد',size:8}]});
      o('gsrecv',{lu:'L',pu:'p1',price:35,paid:10,m:'cash'}); o('gsrecv',{lu:'L',pu:'p2',price:30,paid:30,m:'app'}); o('gsfill',{lu:'L',pus:['p1','p2'],grace:2}); o('gsdone',{lu:'L',pu:'p2',amt:0}); o('gspay',{lu:'L',pu:'p1',amt:5,m:'cash'});
      save(); const snap=()=>JSON.stringify([S.pwSubs,S.gasLists,pwIncome(0),gsIncome(0)].map(x=>JSON.parse(JSON.stringify(x))),(k,v)=>k==='created'||k==='ts'?undefined:v);
      const want=snap(), rec=await recoverOps(); if(!rec) return {err:'no rec'};
      const keep=S; S=norm(JSON.parse(baseTxt)); const ops=rec.ops.filter(x=>/^(pw|gs)/.test(x.t||'')); ops.slice().sort((a,b)=>a.ts-b.ts).forEach(x=>applyOp(JSON.parse(JSON.stringify(x)))); const got=snap();
      ops.slice().sort((a,b)=>a.ts-b.ts).forEach(x=>applyOp(JSON.parse(JSON.stringify(x)))); const twice=snap(); S=keep;
      return {n:ops.length,types:[...new Set(ops.map(x=>x.t))].sort(),same:got===want,twice:twice===want,other:rec.other} }""")
    ok('استرجاع العمليات: كل بيانات المولد والغاز بترجع نفس الشي بالضبط',r.get('same') is True,{k:v for k,v in r.items() if k!='same'})
    ok('وإعادة تطبيق العمليات مرة ثانية: ما بتتكرر',r.get('twice') is True)
    ok('وما في «إشي ما بينسترجع» بالحالة العادية',not any(('مولد' in x or 'غاز' in x or 'كشف' in x) for x in (r.get('other') or [])),r.get('other'))
    r=pg.evaluate("""async()=>{ await idb('readwrite',st=>st.put(JSON.stringify({txt:JSON.stringify(S),ver:9}),SBK)); S.pwSubs[0].led.find(e=>e.type==='pay').void=1; const rec=await recoverOps(); return rec&&rec.other }""")
    ok('إلغاء دفعة (مش قابل للاسترجاع التلقائي): بيحكي عنه بدل ما يضيّعه بصمت',r and any('إلغاء دفعة' in x for x in r),r)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
