# غاز: كشوفات، لصق أسماء، استلام ودفع، تعبئة، رسائل، مهلة وتأخر، تسليم، دخل وصندوق، جهاز تابع، والأمر مرة وحدة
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
SETUP="""(m)=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.gas={on:1,name:'غاز الأمل',grace:3}; S.gasLists=[]; save();
  CL={token:'t',main:m==='main'?devInfo().id:'OTHER',multi:true,sellers:m==='main'?[]:[devInfo().id],ver:5,acct:1,phone:'0599',owner:'م'}; BASE=JSON.stringify(S); OPQ=[]; SRVOPS=[];
  api=async(u,o)=>{ if(u==='/ops') return {ok:true,skipped:[]}; if(u.startsWith('/state')) return {data:await gz(BASE),shop:{version:6,updated:Date.now(),main:devInfo().id}}; return {ok:true} }; render() }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode); pg.wait_for_timeout(200); return pg
    pg=page('main')
    ok('نوع البرنامج = غاز وواجهته ظاهرة',pg.evaluate("()=>progOf()")=='gas' and pg.evaluate("()=>!!document.querySelector('[data-act=gsFind]')&&document.querySelector('#view').innerText.includes('غاز الأمل')"))
    pg.evaluate("()=>{ A.gsListForm({}); $('#gsLN').value='كشف 1'; A.gsCatSet({v:'8'}); A.gsListGo() }"); pg.wait_for_timeout(300)
    lu=pg.evaluate("()=>S.gasLists[0].uid"); ok('كشف جديد بفئة 8 أنفار',pg.evaluate("()=>S.gasLists.length===1&&S.gasLists[0].cat==='8'&&GSV==='list'"))
    pg.evaluate("(l)=>{ A.gsPaste({l}); $('#gsPT').value='أحمد علي، 123456789، 0599123456، 12\\nسعاد حسن\\t987654321\\t0569111222\\t6\\nخالد سالم، 0598333444، 8'; A.gsPasteGo() }",lu); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>S.gasLists[0].people.map(p=>[p.name,p.idNo,!!p.phone,p.size,p.st])"); ok('لصق 3 أسماء بهوية وجوال وسعة (والترتيب مرن)',len(r)==3 and r[0][1]=='123456789' and r[0][3]==12 and r[1][3]==6 and r[2][2] and r[2][3]==8,r)
    pg.evaluate("(l)=>{ A.gsPaste({l}); $('#gsPT').value='أحمد علي، 123456789، 0599123456، 12'; A.gsPasteGo() }",lu); pg.wait_for_timeout(200)
    ok('لصق نفس الاسم والهوية: ما بيتكرر',pg.evaluate("()=>S.gasLists[0].people.length")==3)
    pus=pg.evaluate("()=>S.gasLists[0].people.map(p=>p.uid)")
    # دعوة التسليم
    pg.evaluate("(l)=>{ A.gsSend({l,k:'call'}) }",lu); pg.wait_for_timeout(200)
    msg=pg.evaluate("(l)=>{ const L=gsListBy(l); return gsMsg('call',L,L.people[0]) }",lu); ok('رسالة الدعوة فيها الاسم والكشف والسعة والموزع',all(x in msg for x in ['أحمد علي','كشف 1','12','غاز الأمل']),msg)
    pg.evaluate("(a)=>{ A.gsMsgOne({l:a[0],u:a[1],via:'sms',k:'call'}) }",[lu,pus[0]]); pg.wait_for_timeout(200)
    ok('الإرسال بيعلّم الشخص «انبعتله»',pg.evaluate("()=>!!S.gasLists[0].people[0].sent.call"))
    # استلام: سعر 35 مدفوع كامل
    pg.evaluate("(a)=>{ A.gsRecvForm({l:a[0],u:a[1]}); $('#gsRPr').value='35'; A.gsRecvGo() }",[lu,pus[0]]); pg.wait_for_timeout(250)
    p0=pg.evaluate("()=>{ const p=S.gasLists[0].people[0]; return {st:p.st,price:p.price,paid:gsPaid(p),due:gsDue(p)} }"); ok('استلام: سعر 35 مدفوع كامل → مستلمة، متبقي 0',p0['st']=='got' and p0['price']==35 and p0['paid']==35 and p0['due']==0,p0)
    pg.evaluate("(a)=>{ A.gsRecvForm({l:a[0],u:a[1]}); $('#gsRPr').value='30'; $('#gsRPd').value='10'; GSM='app'; A.gsRecvGo() }",[lu,pus[1]]); pg.wait_for_timeout(250)
    p1=pg.evaluate("()=>{ const p=S.gasLists[0].people[1]; return {st:p.st,paid:gsPaid(p),due:gsDue(p),m:p.pays[0].m} }"); ok('استلام: سعر 30 مدفوع 10 تحويل → متبقي 20',p1['st']=='got' and p1['paid']==10 and p1['due']==20 and p1['m']=='app',p1)
    pg.evaluate("(a)=>{ A.gsRecvForm({l:a[0],u:a[1]}); $('#gsRPr').value='30'; $('#gsRPd').value='50'; A.gsRecvGo() }",[lu,pus[2]]); pg.wait_for_timeout(150)
    ok('مدفوع أكبر من السعر: بيترفض',pg.evaluate("()=>S.gasLists[0].people[2].st")=='wait')
    ok('محصّل اليوم 45 وبالصندوق 35 كاش',pg.evaluate("()=>[gsIncome(sod()),gsCash(0)]")==[45,35])
    # بحث الاستلام: اللي استلموا ما بيطلعوا
    ok('بحث الاستلام: بيطلع بس اللي بالانتظار',pg.evaluate("()=>gsFindList('').split('data-act=\"gsRecvForm\"').length-1")==1)
    # تعبئة
    pg.evaluate("(l)=>{ A.gsFillAsk({l}); $('#gsFG').value='2'; A.gsFillGo() }",lu); pg.wait_for_timeout(300)
    f=pg.evaluate("()=>S.gasLists[0].people.map(p=>[p.st,p.grace||0])"); ok('تمت التعبئة: الاثنين المستلمين صاروا جاهزين بمهلة يومين، والثالث لسا بالانتظار',f[0]==['filled',2] and f[1]==['filled',2] and f[2][0]=='wait',f)
    rm=pg.evaluate("(l)=>{ const L=gsListBy(l); return gsMsg('ready',L,L.people[1]) }",lu); ok('رسالة «جاهزة»: مهلة يومين والمتبقي 20',('يومين' in rm) and ('20.00' in rm),rm)
    # تأخر
    ok('قبل انتهاء المهلة: مش متأخر',pg.evaluate("()=>gsAllP().filter(x=>gsLateP(x.p)).length")==0)
    pg.evaluate("()=>{ S.gasLists[0].people[1].tFilled-=4*864e5 }"); ok('بعد 4 أيام (المهلة يومين): متأخر واحد',pg.evaluate("()=>gsAllP().filter(x=>gsLateP(x.p)).length")==1)
    lm=pg.evaluate("(l)=>{ const L=gsListBy(l); return gsMsg('late',L,L.people[1]) }",lu); ok('رسالة التأخير',('تأخير' in lm) or ('انتهت مهلة' in lm),lm)
    # تسليم مع قبض المتبقي
    pg.evaluate("(a)=>{ A.gsPerson({l:a[0],u:a[1]}); $('#gsDA').value='20'; A.gsDoneGo({l:a[0],u:a[1]}) }",[lu,pus[1]]); pg.wait_for_timeout(250)
    d=pg.evaluate("()=>{ const p=S.gasLists[0].people[1]; return {st:p.st,due:gsDue(p),inc:gsIncome(sod())} }"); ok('تسليم وقبض المتبقي: مسلّمة، متبقي 0، محصّل 65',d['st']=='done' and d['due']==0 and d['inc']==65,d)
    # رجوع خطوة
    pg.evaluate("(a)=>{ A.gsBackAsk({l:a[0],u:a[1]}) }",[lu,pus[1]]); pg.wait_for_timeout(150); ok('رجوع خطوة (المالك): من مسلّمة لمعبّأة والمبلغ يضل',pg.evaluate("()=>[S.gasLists[0].people[1].st,gsPaid(S.gasLists[0].people[1])]")==['filled',30])
    # إعدادات
    pg.evaluate("()=>{ A.gsSettings({}); $('#gsStG').value='5'; $('#gsStS').value='6، 8، 12، 15'; $('#gsStA').value='دعوة {الاسم}'; A.gsStGo() }"); pg.wait_for_timeout(200)
    q=pg.evaluate("()=>({g:gsCfg().grace,s:gsCfg().sizes,t:gsCfg().tplCall})"); ok('الإعدادات بتنحفظ (مهلة، سعات، نص)',q['g']==5 and q['s']==[6,8,12,15] and q['t']=='دعوة {الاسم}',q)
    # حذف: بس بالانتظار
    pg.evaluate("(a)=>{ A.gsDelAsk({l:a[0],u:a[1]}) }",[lu,pus[0]]); pg.evaluate("(a)=>{ A.gsDelAsk({l:a[0],u:a[1]}) }",[lu,pus[2]]); pg.wait_for_timeout(200)
    ok('حذف: الواحد اللي استلمنا جرته ما بينحذف، والمنتظر بينحذف',pg.evaluate("()=>S.gasLists[0].people.map(p=>p.name).length")==2)
    pg.close()
    # جهاز تابع
    pg=page('seller')
    pg.evaluate("()=>{ A.gsListForm({}); $('#gsLN').value='كشف 2'; A.gsListGo() }"); pg.wait_for_timeout(300); lu=pg.evaluate("()=>S.gasLists[0].uid")
    pg.evaluate("(l)=>{ A.gsPersonForm({l}); $('#gsPN').value='محمد'; $('#gsPS').value='12'; A.gsPersonGo() }",lu); pg.wait_for_timeout(300); pu=pg.evaluate("()=>S.gasLists[0].people[0].uid")
    pg.evaluate("(a)=>{ A.gsRecvForm({l:a[0],u:a[1]}); $('#gsRPr').value='40'; A.gsRecvGo() }",[lu,pu]); pg.wait_for_timeout(300)
    ops=pg.evaluate("()=>OPQ.map(o=>[o.k,o.t])"); ok('جهاز تابع: 3 عمليات rec بدون استلام دور',ops==[['rec','gslist'],['rec','gsadd'],['rec','gsrecv']],ops)
    res=pg.evaluate("()=>{ const q=JSON.parse(JSON.stringify(OPQ)); S=norm(JSON.parse(BASE)); S.gas={on:1}; q.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); q.forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); const p=S.gasLists[0].people; return {l:S.gasLists.length,n:p.length,st:p[0].st,pays:p[0].pays.length,paid:gsPaid(p[0])} }")
    ok('تطبيق العمليات على الأساسي مرتين: مرة وحدة بالضبط',res['l']==1 and res['n']==1 and res['st']=='got' and res['pays']==1 and res['paid']==40,res)
    pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
