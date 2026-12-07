# SMS تلقائي (واجهة): ربط الخدمة، مجموعات الغاز والمولد، تأكيد قبل الإرسال، مرة وحدة لكل شخص، فشل بشريط أحمر وإعادة محاولة، وللمالك بس
from playwright.sync_api import sync_playwright
import http.server, functools, os, threading, json
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
try:
    threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)).serve_forever,daemon=True).start()
except OSError: pass
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
ST={'cfg':None,'sent':{},'calls':[],'fail':set(),'saved':[]}
def smsroute(route,req):
    path=req.url.split('/kashirak-api',1)[1]; body=json.loads(req.post_data or '{}') if req.post_data else {}
    def out(d,status=200): route.fulfill(status=status,content_type='application/json',body=json.dumps(d))
    if path=='/sms/config' and req.method=='GET': return out({'set':True,'url':'https://api.p.com/s','type':'json','tpl':'{"to":"{to}","message":"{text}"}','sender':'X','hdrName':'Authorization','keyHint':'••••1234','okRe':'','max':200,'used':len(ST['sent'])} if ST['cfg'] is not False else {'set':False})
    if path=='/sms/config' and req.method=='POST': ST['saved'].append(body); ST['cfg']=True; return out({'ok':True,'set':True})
    if path=='/sms/send':
        res=[]
        for it in body['items']:
            ST['calls'].append(it)
            if it['id'] in ST['sent']: res.append({'id':it['id'],'status':'sent','dup':True}); continue
            if it['id'] in ST['fail'] and not it.get('retry'): res.append({'id':it['id'],'status':'failed','err':'رد المزوّد 500: no balance'}); continue
            ST['sent'][it['id']]=it['to']; res.append({'id':it['id'],'status':'sent','err':''})
        return out({'results':res,'max':200,'used':len(ST['sent'])})
    return route.fulfill(status=200,content_type='application/json',body='{"ok":true}')
SETUP="""(m)=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.pw={on:0}; S.gas={on:0}; S.pwSubs=[]; S.gasLists=[]; S.alerts=[]; DOSIG={}; SMSC={loaded:0,set:false};
  CL={token:'t',main:devInfo().id,multi:true,sellers:[],ver:5,acct:1,phone:'0599',owner:'م'}; window.o=(t,x)=>{ const op=Object.assign({t,k:'rec',id:'o'+Math.random(),ts:Date.now(),who:'x'},x); applyOp(op); return op }; tab='home'; sub=''; save() }"""
GAS="""()=>{ S.gas={on:1,name:'غاز الأمل',grace:3}; o('gslist',{list:{uid:'L',name:'كشف 1'}}); o('gsadd',{lu:'L',people:[{puid:'p1',name:'أحمد',phone:'0599111111',size:12},{puid:'p2',name:'منى',phone:'0569222222',size:6},{puid:'p3',name:'بدون جوال',size:8},{puid:'p4',name:'خالد',phone:'022345678',size:8}]}); GSV='home'; tab='home'; render() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept('0599000000'))
    pg.route('**/kashirak-api/**', smsroute)
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,'main')
    ST['cfg']=False; pg.evaluate(GAS); pg.wait_for_timeout(700)
    ok('بدون ربط: الرئيسية فيها «ربط خدمة SMS» وبدون أزرار إرسال',pg.evaluate("()=>!!document.querySelector('[data-act=smsCfg]')&&!document.querySelector('[data-act=gsSmsAuto]')"))
    pg.evaluate("()=>{ A.smsCfg() }"); pg.wait_for_timeout(500)
    ok('شاشة الربط: رابط، قالب، مرسل، مفتاح (مخفي)، حد يومي، واختبار',pg.evaluate("()=>['smU','smT','smS','smHn','smHv','smOk','smMax'].every(i=>document.getElementById(i))&&document.getElementById('smHv').type==='password'&&!!document.querySelector('[data-act=smsTest]')"))
    pg.evaluate("()=>{ $('#smU').value='https://api.provider.ps/v1/send'; $('#smS').value='AlAmal'; $('#smHv').value='Bearer ABC123'; $('#smMax').value='50'; A.smsSave() }"); pg.wait_for_timeout(600)
    sv=ST['saved'][-1]; ok('الحفظ: بينبعت الرابط والقالب والمفتاح والحد للسيرفر',sv['url']=='https://api.provider.ps/v1/send' and sv['hdrValue']=='Bearer ABC123' and sv['max']==50 and sv['type']=='json' and '{to}' in sv['tpl'],str(sv)[:140])
    ok('بعد الحفظ: المفتاح ما بيرجع للشاشة (مخفي) والحقل فاضي',pg.evaluate("()=>document.getElementById('smHv').value===''&&document.getElementById('smHv').placeholder.includes('1234')"))
    pg.evaluate("()=>{ closeSheet(); SMSC.loaded=0; SMSC.loading=0; render() }"); pg.wait_for_timeout(700)
    ok('بعد الربط: أزرار الدعوة والجاهزة والتأخير ظاهرة',pg.evaluate("()=>!!document.querySelector('[data-act=gsSmsAuto][data-k=call]')&&!!document.querySelector('[data-act=gsSmsAuto][data-k=ready]')&&!!document.querySelector('[data-act=gsSmsAuto][data-k=late]')"))
    pg.evaluate("()=>{ A.smsTest() }"); pg.wait_for_timeout(500); ok('رسالة تجريبية: انبعتت لرقم الاختبار',any(c['id'].startswith('test|') and c['to']=='0599000000' for c in ST['calls']))
    ST['calls'].clear(); pg.evaluate("()=>{ A.gsSmsAuto({k:'call'}) }"); pg.wait_for_timeout(500)
    t=pg.evaluate("()=>document.querySelector('#sheetBox').innerText"); ok('تأكيد الدعوة: 2 رح تنبعت، 2 بدون جوال صالح (بدون جوال + أرضي)، ومعاينة النص',('رح تنبعت' in t) and pg.evaluate("()=>SMSJOB.items.length")==2 and ('أحمد' in t) and ('خالد' not in pg.evaluate("()=>SMSJOB.items.map(x=>x.who).join(',')")),t[:120].replace('\n',' '))
    ok('قبل الضغط: ما انبعت شي',len(ST['calls'])==0)
    pg.evaluate("()=>{ A.smsGo() }"); pg.wait_for_timeout(900)
    ok('بعد «أرسل»: انبعتت رسالتين برقم 970 مباشر ونص فيه الاسم',len(ST['calls'])==2 and ST['calls'][0]['to']=='970599111111' and ST['calls'][1]['to']=='970569222222' and 'أحمد' in ST['calls'][0]['text'],str([c['to'] for c in ST['calls']]))
    ok('اتعلّموا «انبعتلهم» بالكشف',pg.evaluate("()=>S.gasLists[0].people.filter(p=>p.sent&&p.sent.sms_call).length")==2)
    ST['calls'].clear(); pg.evaluate("()=>{ closeSheet(); A.gsSmsAuto({k:'call'}) }"); pg.wait_for_timeout(500)
    ok('ضغطة ثانية على نفس الدعوة: 0 رح تنبعت (انبعتت من قبل)، وما انبعت شي',pg.evaluate("()=>SMSJOB.items.length")==0 and len(ST['calls'])==0)
    # فشل + إعادة محاولة
    pg.evaluate("()=>{ closeSheet(); S.gasLists[0].people.forEach(p=>{ if(p.name==='أحمد'||p.name==='منى'){ o('gsrecv',{lu:'L',pu:p.uid,price:30,paid:30,m:'cash'}) } }); o('gsfill',{lu:'L',pus:['p1','p2'],grace:2}) }")
    ST['fail'].add('gs|ready|L|p2|'+str(pg.evaluate("()=>S.gasLists[0].people[1].tFilled"))); ST['calls'].clear()
    pg.evaluate("()=>{ A.gsSmsAuto({k:'ready'}) }"); pg.wait_for_timeout(500); pg.evaluate("()=>{ A.smsGo() }"); pg.wait_for_timeout(900)
    r=pg.evaluate("()=>({al:S.alerts.filter(a=>a.lvl==='red'&&a.msg.includes('SMS')).length,bar:!!document.querySelector('#alertBar')&&!document.querySelector('#alertBar').hidden,list:document.querySelector('#sheetBox').innerText.includes('no balance'),retry:!!document.querySelector('[data-act=smsRetry]'),marked:S.gasLists[0].people.filter(p=>p.sent&&p.sent.sms_ready).length})")
    ok('فشل شخص: إشارة حمرا + شريط + السبب بالقائمة + زر إعادة محاولة، والناجح بس اتعلّم',r['al']==1 and r['bar'] and r['list'] and r['retry'] and r['marked']==1,r)
    ST['fail'].clear(); ST['calls'].clear(); pg.evaluate("()=>{ A.smsRetry() }"); pg.wait_for_timeout(900)
    ok('إعادة المحاولة: بتنبعت للفاشل بس (retry=true)، والأول ما بيتكرر',len(ST['calls'])==1 and ST['calls'][0].get('retry') is True and ST['calls'][0]['to']=='970569222222')
    ok('وبعدها الاثنين معلّمين',pg.evaluate("()=>S.gasLists[0].people.filter(p=>p.sent&&p.sent.sms_ready).length")==2)
    # المولد
    pg.evaluate(SETUP,'main'); ST['sent'].clear(); ST['calls'].clear()
    pg.evaluate("()=>{ S.pw={on:1,name:'مولد النور',rate:4,lateDays:3,dueDays:2}; o('pwsub',{sub:{uid:'A',name:'علي',phone:'0599111111',startRead:0}}); o('pwsub',{sub:{uid:'B',name:'سعاد',startRead:0}}); o('pwread',{uid:'A',cur:10,rate:4}); o('pwread',{uid:'B',cur:5,rate:4}); PWV='home'; tab='home'; SMSC.loaded=0; SMSC.loading=0; render() }"); pg.wait_for_timeout(700)
    ok('المولد: أزرار «فواتير آخر قراءة» و«تذكير المتأخرين»',pg.evaluate("()=>!!document.querySelector('[data-act=pwSmsAuto][data-k=bill]')&&!!document.querySelector('[data-act=pwSmsAuto][data-k=late]')"))
    pg.evaluate("()=>{ A.pwSmsAuto({k:'bill'}) }"); pg.wait_for_timeout(500); ok('فواتير: مشترك واحد رح ينبعتله (سعاد بدون جوال)',pg.evaluate("()=>SMSJOB.items.length")==1)
    pg.evaluate("()=>{ A.smsGo() }"); pg.wait_for_timeout(900)
    ok('الرسالة: فاتورة علي (40 ₪) بنص الفاتورة الجاهز واسم المولد',len(ST['calls'])==1 and 'مولد النور' in ST['calls'][0]['text'] and '40.00' in ST['calls'][0]['text'],ST['calls'][0]['text'][:80] if ST['calls'] else '')
    ok('اتعلّم بـ pwmark',pg.evaluate("()=>!!(S.pwSubs[0].sentK&&S.pwSubs[0].sentK.bill===S.pwSubs[0].rd[0].rid)"))
    pg.evaluate("()=>{ closeSheet(); A.pwSmsAuto({k:'bill'}) }"); pg.wait_for_timeout(500); ok('ضغطة ثانية على نفس الفواتير: 0 رح تنبعت',pg.evaluate("()=>SMSJOB.items.length")==0)
    ok('قراءة جديدة بتعمل فاتورة جديدة بمعرّف جديد (بتنبعت مرة وحدة بالقراءة)',pg.evaluate("()=>{ o('pwread',{uid:'A',cur:20,rate:4}); const r=smsRecipients('pw','bill'); return r.L.filter(x=>!x.done).length }")==1)
    # للمالك بس
    pg.evaluate("()=>{ S.mode='cashier'; closeSheet(); SMSC.loaded=1; SMSC.set=true; render() }"); ok('الكاشير: ما بيشوف أزرار الإرسال والإعدادات',pg.evaluate("()=>!document.querySelector('[data-act=pwSmsAuto]')&&!document.querySelector('[data-act=smsCfg]')"))
    ok('وكل أفعال SMS محجوبة عن الكاشير',pg.evaluate("()=>['smsCfg','smsSave','smsClear','smsTest','gsSmsAuto','pwSmsAuto','smsGo','smsRetry'].every(a=>OWNER_ONLY.has(a))"))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
