# لوحة المالك: كل محل بيظهر بنوع برنامجه (مولد، غاز، مطعم...) وعدّاداته، وفلتر حسب البرنامج وملخص بالرئيسية
from playwright.sync_api import sync_playwright
import http.server, functools, os, threading
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
try:
    SRV=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)); threading.Thread(target=SRV.serve_forever,daemon=True).start()
except OSError: pass
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SH="""()=>{ const now=Date.now(), mk=(i,name,biz)=>({kind:'shop',id:'s'+i,acct:100+i,name,phone:'059000000'+i,owner:'م',created:now-86400e3,updated:now,lastSeen:now,devices:[],sales:5,items:3,biz,trialEnds:now+4*86400e3,lic:null,haspass:true,fp:'',dup:[]});
 D={shops:[mk(1,'مولد النور',{pg:'power',ps:12,pr:30,t:[]}),mk(2,'غاز الأمل',{pg:'gas',gl:2,gp:40,t:[]}),mk(3,'مطعم الأصيل',{pg:'rest',rt:3,t:[]}),mk(4,'بقالة',{pg:'market',t:[]}),mk(5,'محل قديم',null),mk(6,'ملابس',{pg:'cloth',t:[]}),mk(7,'فساتين',{pg:'rent',r:1,t:[]}),mk(8,'شحن',{pg:'charge',g:'charge',c:5,cc:2,t:[]})],codes:[],devices:[],visitors:[]};
 tab='shops'; progF='all'; shopFilter='all'; render(); return true }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/api/**', lambda r: r.fulfill(status=401, content_type='application/json', body='{}')); pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=401, content_type='application/json', body='{}'))
    pg.goto('http://localhost:8765/academy/public/kashirak-admin/index.html'); pg.wait_for_timeout(800)
    try: pg.evaluate(SH)
    except Exception as e: ok('تحضير بيانات اللوحة',False,str(e)[:200])
    t=pg.evaluate("()=>document.querySelector('#app').innerText")
    ok('كل برنامج بيظهر بتسميته',all(x in t for x in ['مولد كهرباء','موزع غاز','مطعم / كافيه','ملابس']),t[:200])
    ok('المحل القديم (بدون بيانات) بيظهر «لسا مش معروف»',('المجال لسا مش معروف' in t) or ('ما اختار' in t))
    ok('عدّادات المولد (المشتركين 12 والقراءات 30)',pg.evaluate("()=>shopCounts({sales:5,items:3,biz:{pg:'power',ps:12,pr:30}})").count('12')>=1 and '30' in pg.evaluate("()=>shopCounts({sales:5,items:3,biz:{pg:'power',ps:12,pr:30}})"))
    ok('عدّادات الغاز (كشوفات وأشخاص)',all(x in pg.evaluate("()=>shopCounts({sales:0,items:0,biz:{pg:'gas',gl:2,gp:40}})") for x in ['الكشوفات','الأشخاص']))
    pg.evaluate("()=>{ A_progF=1 }")
    pg.evaluate("()=>{ progF='power'; render() }"); n=pg.evaluate("()=>document.querySelectorAll('#shopList .li').length"); ok('فلتر «مولد»: محل واحد',n==1,n)
    pg.evaluate("()=>{ progF='none'; render() }"); n=pg.evaluate("()=>document.querySelectorAll('#shopList .li').length"); ok('فلتر «ما اختار»: المحل القديم بس',n==1,n)
    pg.evaluate("()=>{ progF='market'; render() }"); n=pg.evaluate("()=>document.querySelectorAll('#shopList .li').length"); ok('فلتر سوبر ماركت: واحد',n==1,n)
    ok('«الكل» ما فيه «فتحوا وما سجّلوا»',pg.evaluate("()=>inFilter({k:'visit'},'all')===false&&inFilter({k:'visit'},'visit')===true&&inFilter({k:'trial'},'all')===true"))
    pg.evaluate("()=>{ progF='all'; tab='home'; render() }"); t=pg.evaluate("()=>document.querySelector('#app').innerText"); ok('الرئيسية: ملخص «المحلات حسب البرنامج»',('المحلات حسب البرنامج' in t) and ('مولد كهرباء' in t))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
