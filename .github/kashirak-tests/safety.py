# أمان البيانات بالواجهات الجديدة (مولد/غاز/مطعم): حذف وتعديل وإلغاء بقواعد صارمة، بدون تكرار، وبالمالك بس، وبدون ضياع (سلة محذوفات/شطب بدل المسح)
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
SETUP="""()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.pw={on:1,name:'م',rate:4,lateDays:3,dueDays:2}; S.pwSubs=[]; S.gas={on:1,name:'غ',grace:3}; S.gasLists=[]; S.trash=[]; S.held=[]; DOSIG={}; save();
 window.o=(t,x)=>{ const op=Object.assign({t,k:'rec',id:'o'+Math.random(),ts:Date.now(),who:'x'},x); applyOp(op); return op }; window.owner=true }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP)
    # ===== المولد =====
    pg.evaluate("()=>{ o('pwsub',{sub:{uid:'A',name:'علي',idNo:'111',startRead:0}}); o('pwsub',{sub:{uid:'B',name:'سعاد',idNo:'222',startRead:0,fee:50}}) }")
    ok('مشترك بنفس الاسم والهوية بعملية: ما بينضاف',pg.evaluate("()=>{ o('pwsub',{sub:{uid:'A2',name:'علي',idNo:'111'}}); return S.pwSubs.length }")==2)
    pg.evaluate("()=>{ o('pwread',{uid:'A',cur:10,rate:4}); o('pwpay',{uid:'A',amt:40,m:'cash'}) }")
    ok('حذف مشترك رصيده صفر: بينحذف للسلة',pg.evaluate("()=>{ o('pwdelsub',{uid:'A'}); return [S.pwSubs.length,S.trash.filter(t=>t.k==='pwsub').length] }")==[1,1])
    ok('استرجاعه من السلة بيرجّع كل بياناته (قراءة ودفعة)',pg.evaluate("()=>{ const x=S.trash.find(t=>t.k==='pwsub'); const m=trashRestore(x); const s=S.pwSubs.find(y=>y.uid==='A'); return m==='' && s && s.rd.length===1 && s.led.length===2 }"))
    ok('حذف مشترك عليه رصيد: ما بينحذف (حتى بالعملية المباشرة)',pg.evaluate("()=>{ o('pwdelsub',{uid:'B'}); return S.pwSubs.some(s=>s.uid==='B') }"))
    pg.evaluate("()=>{ o('pwread',{uid:'B',cur:10,rate:4}); o('pwpay',{uid:'B',amt:30,m:'cash'}) }"); rid=pg.evaluate("()=>S.pwSubs.find(s=>s.uid==='B').led.find(e=>e.type==='pay').rid")
    r=pg.evaluate("(r)=>{ const before=pwBal(S.pwSubs.find(s=>s.uid==='B')), inc=pwIncome(0); o('pwvoid',{uid:'B',rid:r}); const s=S.pwSubs.find(s=>s.uid==='B'); const after=pwBal(s), inc2=pwIncome(0); o('pwvoid',{uid:'B',rid:r}); return {before,after,inc,inc2,kept:s.led.filter(e=>e.type==='pay').length,voided:s.led.filter(e=>e.void).length,again:pwBal(s)} }",rid)
    ok('إلغاء دفعة: الرصيد بيرجع، الدخل بينقص، والدفعة بتضل مشطوبة بالسجل، والتكرار ما بيأثر',r['after']==r['before']+30 and r['inc2']==r['inc']-30 and r['kept']==1 and r['voided']==1 and r['again']==r['after'],r)
    ok('إلغاء قراءة/دفعة ما بيمسح: السجل كامل',pg.evaluate("()=>S.audit.some(a=>/إلغاء دفعة/.test(a.what))"))
    # تعديل آخر قراءة
    pg.evaluate("()=>{ o('pwsub',{sub:{uid:'C',name:'خالد',startRead:100}}); o('pwread',{uid:'C',cur:120,rate:4}) }"); rr=pg.evaluate("()=>S.pwSubs.find(s=>s.uid==='C').rd[0].rid")
    r=pg.evaluate("(r)=>{ o('pwreadedit',{uid:'C',rid:r,cur:130,rate:5}); const s=S.pwSubs.find(s=>s.uid==='C'); return {cur:s.rd[0].cur,amt:s.rd[0].amt,bal:pwBal(s),n:s.rd.length} }",rr); ok('تعديل آخر قراءة: 130 × 5 = 150 والرصيد بيتحدّث',r['cur']==130 and r['amt']==150 and r['bal']==150 and r['n']==1,r)
    ok('تعديل لقراءة أقل من السابقة: ما بيتطبق',pg.evaluate("(r)=>{ o('pwreadedit',{uid:'C',rid:r,cur:90}); return S.pwSubs.find(s=>s.uid==='C').rd[0].cur }",rr)==130)
    pg.evaluate("()=>{ o('pwpay',{uid:'C',amt:10,m:'cash'}) }")
    ok('تعديل/إلغاء قراءة بعدها دفعة: ما بيتطبق',pg.evaluate("(r)=>{ o('pwreadedit',{uid:'C',rid:r,cur:140}); o('pwundo',{uid:'C',rid:r}); const s=S.pwSubs.find(s=>s.uid==='C'); return [s.rd[0].cur,s.rd.length] }",rr)==[130,1])
    # ضغطتين متتاليتين
    n=pg.evaluate("()=>{ DOSIG={}; const s=S.pwSubs.find(s=>s.uid==='C'); const a=pwDo({t:'pwpay',uid:'C',amt:7,m:'cash'}); const b=pwDo({t:'pwpay',uid:'C',amt:7,m:'cash'}); return [a!==false,b===false,s.led.filter(e=>e.type==='pay'&&-e.amt===7).length] }"); ok('ضغطتين متتاليتين على نفس الدفعة: تتسجّل مرة وحدة',n==[True,True,1],n)
    # ===== الغاز =====
    pg.evaluate("()=>{ o('gslist',{list:{uid:'L1',name:'كشف 1',cat:'8'}}); o('gsadd',{lu:'L1',people:[{puid:'p1',name:'أحمد',idNo:'1',size:12},{puid:'p2',name:'منى',idNo:'2',size:6}]}) }")
    ok('كشف فيه منتظرين بس: بينحذف للسلة وبينرجّع',pg.evaluate("()=>{ o('gslistdel',{lu:'L1'}); const gone=S.gasLists.length===0&&S.trash.some(t=>t.k==='gaslist'); const m=trashRestore(S.trash.find(t=>t.k==='gaslist')); return gone&&m===''&&S.gasLists[0].people.length===2 }"))
    pg.evaluate("()=>{ o('gsrecv',{lu:'L1',pu:'p1',price:35,paid:35,m:'cash'}) }")
    ok('كشف فيه جرة مستلمة: ما بينحذف',pg.evaluate("()=>{ o('gslistdel',{lu:'L1'}); return S.gasLists.length }")==1)
    ok('تعديل سعر أقل من المدفوع: ما بيتطبق، وأعلى بيتطبق',pg.evaluate("()=>{ o('gsrecvedit',{lu:'L1',pu:'p1',price:20}); const a=S.gasLists[0].people[0].price; o('gsrecvedit',{lu:'L1',pu:'p1',price:40}); return [a,S.gasLists[0].people[0].price] }")==[35,40])
    ok('إلغاء استلام بوجود دفعة: ما بيتطبق',pg.evaluate("()=>{ o('gsback',{lu:'L1',pu:'p1'}); return S.gasLists[0].people[0].st }")=='got')
    r=pg.evaluate("()=>{ const p=()=>S.gasLists[0].people[0]; const rid=p().pays[0].rid; o('gspayvoid',{lu:'L1',pu:'p1',rid}); o('gspayvoid',{lu:'L1',pu:'p1',rid}); const out={paid:gsPaid(p()),inc:gsIncome(0),kept:p().pays.length,due:gsDue(p())}; o('gsback',{lu:'L1',pu:'p1'}); out.st=p().st; return out }")
    ok('إلغاء دفعة غاز: المدفوع صفر والدخل صفر والدفعة بتضل مشطوبة، وبعدها بيرجع الاستلام للانتظار',r['paid']==0 and r['inc']==0 and r['kept']==1 and r['due']==40 and r['st']=='wait',r)
    # ===== المطعم =====
    pg.evaluate("()=>{ S.rest={on:1,tables:6}; S.held=[]; carts[ci]=newCart(); RSC={name:'🍽️ طاولة 2',sc:S.sales.length}; carts[ci].lines.push({itemId:S.items[0].id,unit:'piece',count:2,p:null}); A.restHold(); RSC={name:'🍽️ طاولة 2',sc:S.sales.length}; carts[ci].lines.push({itemId:S.items[0].id,unit:'piece',count:1,p:null},{itemId:S.items[1].id,unit:'piece',count:1,p:null}); A.restHold() }")
    r=pg.evaluate("()=>({n:S.held.length,lines:S.held[0].cart.lines.map(l=>[l.itemId===S.items[0].id?'a':'b',l.count])})"); ok('حفظ ثاني على نفس الطاولة: بيندمج مش بيمسح (طلب واحد، 3 + 1)',r['n']==1 and r['lines']==[['a',3],['b',1]],r)
    ok('حذف طلب مفتوح: بينحذف وبيتسجّل بالتدقيق',pg.evaluate("()=>{ A.restDrop({id:S.held[0].id}); return [S.held.length,S.audit.some(a=>/حذف طلب مفتوح/.test(a.what))] }")==[0,True])
    # ===== المالك بس =====
    pg.evaluate("()=>{ S.mode='cashier'; render() }")
    ok('الكاشير: أزرار الحذف والإلغاء مش ظاهرة',pg.evaluate("()=>{ A.pwSub({u:'C'}); return !document.querySelector('[data-act=pwDelAsk],[data-act=pwVoidAsk],[data-act=pwReadEdit]') }"))
    ok('الكاشير: الأفعال محجوبة حتى لو انضغطت برمجياً',pg.evaluate("()=>['pwVoidAsk','pwDelAsk','pwReadEdit','gsPayVoidAsk','gsPriceEdit','gsListDelAsk','restDrop'].every(a=>OWNER_ONLY.has(a))"))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
