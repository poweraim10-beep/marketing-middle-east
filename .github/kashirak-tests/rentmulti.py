# حجز فيه أكثر من فستان: القائمة والتفاصيل بيظهروا اسم وكود ولون ومقاس كل فستان
from playwright.sync_api import sync_playwright
import http.server, functools, os, threading
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
try:
    threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT)).serve_forever,daemon=True).start()
except OSError: pass
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("""()=>{ closeSheet(); LICREADY=false; S.mode='owner'; S.rentKind='dress'; S.rentOn=1; S.rentSide=0; S.dresses=[{id:901,name:'فستان سهرة كحلي',code:'K-12',color:'كحلي',size:'M',price:150},{id:902,name:'فستان خطوبة وردي',code:'P-07',color:'وردي',size:'L',price:200},{id:903,name:'فستان عرس',code:'W-01',color:'أبيض',size:'S',price:300}];
      const t=Date.now(); S.rentals=[{id:801,no:1,dressId:901,dname:'فستان سهرة كحلي + فستان خطوبة وردي',ex:[{id:902,name:'فستان خطوبة وردي',pr:200,who:''}],cname:'زبونة تجريبية',cphone:'0599',pick:t,ret:t+864e5*3,event:t+864e5*2,st:'booked',price:350,dp:150,pays:[],ts:t},
        {id:802,no:2,dressId:903,dname:'فستان عرس',cname:'زبونة ثانية',cphone:'0598',pick:t,ret:t+864e5*3,event:t+864e5*2,st:'booked',price:300,pays:[],ts:t}]; save() }""")
    r=pg.evaluate("()=>{ const h=rentRow(S.rentals[0]); return h.replace(/<[^>]+>/g,' ').replace(/\\s+/g,' ') }")
    ok('قائمة الحجوزات: الفستانين بكودهم ولونهم ومقاسهم',all(x in r for x in ['K-12','P-07','كحلي','وردي','مقاس M','مقاس L']),r[:200])
    r=pg.evaluate("()=>{ const h=rentRow(S.rentals[1]); return h.replace(/<[^>]+>/g,' ').replace(/\\s+/g,' ') }"); ok('حجز بفستان وحد: بيظهر كودو ولونو زي قبل',all(x in r for x in ['W-01','أبيض']),r[:160])
    r=pg.evaluate("()=>{ const h=rentDetail(S.rentals[0]); return h.replace(/<[^>]+>/g,' ').replace(/\\s+/g,' ') }"); ok('تفاصيل الحجز: بطاقة «الفساتين بهالحجز (2)» فيها الاسم والكود واللون والمقاس والسعر لكل فستان',all(x in r for x in ['الفساتين بهالحجز (2)','كود K-12','كود P-07','🎨 كحلي','🎨 وردي','مقاس M','مقاس L','150']),r[:300])
    ok('وبالواجهة الحقيقية (قائمة الحجوزات) ما في أخطاء',pg.evaluate("()=>{ tab='home'; sub=''; RENTV='book'; render(); A.rentView&&1; return true }"))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
