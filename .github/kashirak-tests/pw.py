# مولد كهرباء: فاتورة = استهلاك × سعر الكيلو، رصيد سابق، دفعات، متأخرين، إعدادات، وعمليات الجهاز التابع بتنطبق مرة وحدة وبنفس النتيجة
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
SETUP="""(m)=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.pw={on:1,name:'مولد الأمل',rate:4.1,lateDays:3,dueDays:2}; S.pwSubs=[]; save();
  CL={token:'t',main:m==='main'?devInfo().id:'OTHER',multi:true,sellers:m==='main'?[]:[devInfo().id],ver:5,acct:1,phone:'0599',owner:'م'}; BASE=JSON.stringify(S); OPQ=[]; SRVOPS=[];
  api=async(u,o)=>{ if(u==='/ops') return {ok:true,skipped:[]}; if(u.startsWith('/state')) return {data:await gz(BASE),shop:{version:6,updated:Date.now(),main:devInfo().id}}; return {ok:true} }; render() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode); pg.wait_for_timeout(200); return pg
    pg=page('main')
    ok('نوع البرنامج = مولد',pg.evaluate("()=>progOf()")=='power')
    ok('الواجهة: زر القراءة واسم المولد ظاهرين',pg.evaluate("()=>!!document.querySelector('[data-act=pwRead]')&&document.querySelector('#view').innerText.includes('مولد الأمل')"))
    # مشترك جديد برسوم
    pg.evaluate("()=>{ A.pwSubForm({}); $('#pwSN').value='أبو علي'; $('#pwSP').value='0599123456'; $('#pwSM').value='M7'; $('#pwSR').value='100'; $('#pwSF').value='50'; A.pwSubGo() }"); pg.wait_for_timeout(300)
    st=pg.evaluate("()=>{ const s=S.pwSubs[0]; return {n:S.pwSubs.length,bal:pwBal(s),start:s.startRead,led:s.led.length} }")
    ok('مشترك جديد: رسوم الاشتراك 50 على الحساب وقراءة البداية 100',st['n']==1 and st['bal']==50 and st['start']==100,st)
    uid=pg.evaluate("()=>S.pwSubs[0].uid")
    # قراءة: 122.5 - 100 = 22.5 × 4.10 = 92.25
    pg.evaluate("(u)=>{ A.pwRead2({u}); $('#pwRdC').value='122.5'; pwReadPrev(); A.pwReadGo() }",uid); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>{ const s=S.pwSubs[0], r=s.rd[0]; return {use:r.use,amt:r.amt,bal0:r.bal0,total:r.total,bal:pwBal(s),msg:pwBillMsg(s,r)} }")
    ok('الفاتورة: 22.5 × 4.10 = 92.25، الرصيد السابق 50، الإجمالي 142.25',r['use']==22.5 and r['amt']==92.25 and r['bal0']==50 and r['total']==142.25 and r['bal']==142.25,r)
    ok('نص الفاتورة فيه كل الحقول',all(x in r['msg'] for x in ['مولد الأمل','100.00','122.50','22.50','92.25','50.00','142.25','يومين']),r['msg'])
    # قراءة أقل: ممنوعة
    pg.evaluate("(u)=>{ A.pwRead2({u}); $('#pwRdC').value='110'; A.pwReadGo() }",uid); pg.wait_for_timeout(200)
    ok('قراءة أقل من السابقة: ما بتنسجل',pg.evaluate("()=>S.pwSubs[0].rd.length")==1)
    # سعر لهالفاتورة بس
    pg.evaluate("(u)=>{ A.pwRead2({u}); $('#pwRdC').value='132.5'; $('#pwRdR').value='5'; pwReadPrev(); $('#pwRdSc').value='once'; A.pwReadGo() }",uid); pg.wait_for_timeout(200)
    q=pg.evaluate("()=>({rate:S.pw.rate,amt:S.pwSubs[0].rd[1].amt,bal:pwBal(S.pwSubs[0])})")
    ok('سعر مختلف لفاتورة وحدة: 10×5=50 والسعر العام ما تغيّر',q['amt']==50 and q['rate']==4.1 and q['bal']==192.25,q)
    # سعر جديد للكل
    pg.evaluate("(u)=>{ A.pwRead2({u}); $('#pwRdC').value='142.5'; $('#pwRdR').value='4.5'; pwReadPrev(); $('#pwRdSc').value='all'; A.pwReadGo() }",uid); pg.wait_for_timeout(200)
    q=pg.evaluate("()=>({rate:S.pw.rate,amt:S.pwSubs[0].rd[2].amt})")
    ok('«لكل المشتركين» بيحفظ السعر العام الجديد',q['rate']==4.5 and q['amt']==45,q)
    # سعر خاص بالمشترك
    pg.evaluate("()=>{ A.pwSubForm({}); $('#pwSN').value='أم خالد'; $('#pwSR').value='0'; $('#pwSRt').value='0.5'; A.pwSubGo() }"); pg.wait_for_timeout(300)
    u2=pg.evaluate("()=>S.pwSubs.find(x=>x.name==='أم خالد').uid"); ok('مشترك بسعر كيلو خاص (0.5): بيتحفظ',pg.evaluate("(u)=>S.pwSubs.find(x=>x.uid===u).rate",u2)==0.5)
    pg.evaluate("(u)=>{ A.pwRead2({u}) }",u2); ok('شاشة القراءة بتفتح بسعره الخاص مش العام',pg.evaluate("()=>$('#pwRdR').value")=='0.5')
    pg.evaluate("()=>{ $('#pwRdC').value='40'; pwReadPrev(); A.pwReadGo() }"); pg.wait_for_timeout(250)
    q=pg.evaluate("(u)=>{ const s=S.pwSubs.find(x=>x.uid===u); return {amt:s.rd[0].amt,rate:s.rd[0].rate,glob:S.pw.rate} }",u2); ok('فاتورته 40 × 0.5 = 20، والسعر العام ما تغيّر',q['amt']==20 and q['rate']==0.5 and q['glob']==4.5,q)
    pg.evaluate("(u)=>{ A.pwRead2({u}); $('#pwRdC').value='50'; $('#pwRdR').value='0.6'; $('#pwRdSc').value='sub'; A.pwReadGo() }",u2); pg.wait_for_timeout(250)
    q=pg.evaluate("(u)=>({sub:S.pwSubs.find(x=>x.uid===u).rate,glob:S.pw.rate})",u2); ok('«لهالمشترك» بيحفظ سعره الخاص الجديد (0.6) وما بيمس السعر العام',q['sub']==0.6 and q['glob']==4.5,q)
    pg.evaluate("(u)=>{ A.pwSubForm({u}); $('#pwSRt').value=''; A.pwSubGo() }",u2); pg.wait_for_timeout(250)
    ok('مسح السعر الخاص: بيرجع للسعر العام',pg.evaluate("(u)=>pwRate(S.pwSubs.find(x=>x.uid===u))",u2)==4.5)
    # دفعة
    pg.evaluate("(u)=>{ A.pwPay2({u}); $('#pwPyA').value='100'; A.pwPayGo() }",uid); pg.wait_for_timeout(200)
    q=pg.evaluate("()=>{ const s=S.pwSubs[0]; return {bal:pwBal(s),today:pwIncome(sod()),cash:pwCash(0),msg:pwPayMsg(s,s.led.slice(-1)[0])} }")
    ok('دفعة 100: الرصيد 137.25، المحصّل اليوم 100 وبالصندوق',q['bal']==137.25 and q['today']==100 and q['cash']==100,q)
    ok('نص سند القبض',('100.00' in q['msg']) and ('137.25' in q['msg']),q['msg'])
    # المتأخرين
    ok('مشترك بفاتورة اليوم مش متأخر',pg.evaluate("()=>pwLateDays(S.pwSubs[0])")==0)
    pg.evaluate("()=>{ S.pwSubs[0].led.forEach(e=>{ if(e.type!=='pay') e.ts-=5*864e5 }) }")
    ok('بعد 5 أيام (الحد 3) صار متأخر',pg.evaluate("()=>pwLateDays(S.pwSubs[0])")>=5)
    pg.evaluate("()=>{ A.pwNav({v:'late'}) }"); pg.wait_for_timeout(200)
    ok('قائمة المتأخرين فيها المشترك وزر التذكير',pg.evaluate("()=>document.querySelector('#view').innerText.includes('أبو علي')&&!!document.querySelector('[data-act=pwRemind]')"))
    # إعدادات
    pg.evaluate("()=>{ A.pwSettings({}); $('#pwStR').value='5.5'; $('#pwStL').value='4'; $('#pwStB').value='فاتورة {فاتورة} من {مولد}'; A.pwStGo() }"); pg.wait_for_timeout(200)
    q=pg.evaluate("()=>({r:pwCfg().rate,l:pwCfg().lateDays,b:pwCfg().tplBill})"); ok('الإعدادات بتنحفظ (سعر، أيام تأخير، نص)',q['r']==5.5 and q['l']==4 and q['b'].startswith('فاتورة'),q)
    # إلغاء آخر قراءة (بدون دفعة بعدها)
    pg.evaluate("(u)=>{ S.pwSubs[0].led=S.pwSubs[0].led.filter(e=>e.type!=='pay'); A.pwUndoAsk({u}) }",uid); pg.wait_for_timeout(200)
    q=pg.evaluate("()=>({n:S.pwSubs[0].rd.length,last:pwLastRead(S.pwSubs[0])})"); ok('إلغاء آخر قراءة: بترجع القراءة السابقة',q['n']==2 and q['last']==132.5,q)
    pg.close()
    # جهاز تابع: العمليات بتنبعت وبتنطبق مرة وحدة على الأساسي
    pg=page('seller')
    pg.evaluate("()=>{ A.pwSubForm({}); $('#pwSN').value='أم محمد'; $('#pwSR').value='10'; $('#pwSF').value='0'; A.pwSubGo() }"); pg.wait_for_timeout(300)
    uid=pg.evaluate("()=>S.pwSubs[0].uid")
    pg.evaluate("(u)=>{ A.pwRead2({u}); $('#pwRdC').value='20'; A.pwReadGo() }",uid); pg.wait_for_timeout(300)
    pg.evaluate("(u)=>{ A.pwPay2({u}); $('#pwPyA').value='10'; A.pwPayGo() }",uid); pg.wait_for_timeout(300)
    ops=pg.evaluate("()=>OPQ.map(o=>[o.k,o.t])"); loc=pg.evaluate("()=>({bal:pwBal(S.pwSubs[0]),n:S.pwSubs.length})")
    ok('جهاز تابع: 3 عمليات rec، والمعروض محلياً صحيح',ops==[['rec','pwsub'],['rec','pwread'],['rec','pwpay']] and loc['bal']==31 and loc['n']==1,(ops,loc))
    res=pg.evaluate("()=>{ const q=JSON.parse(JSON.stringify(OPQ)); S=norm(JSON.parse(BASE)); S.pw={on:1,rate:4.1}; q.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); q.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); const s=S.pwSubs[0]; return {n:S.pwSubs.length,rd:s.rd.length,led:s.led.length,bal:pwBal(s)} }")
    ok('تطبيق العمليات على الأساسي (مرتين): مرة وحدة بالضبط والرصيد 31',res['n']==1 and res['rd']==1 and res['led']==2 and res['bal']==31,res)
    pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
