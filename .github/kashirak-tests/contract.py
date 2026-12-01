# فحص العقد: كل زر بالواجهة لازم يكون إله دالة، وقوائم الصلاحيات ما تشاور على إجراء مش موجود.
# السبب: معالج الضغط بكاشيرك بيتجاهل بصمت أي زر ما إله دالة (if(!A[act]) return)، يعني الميزة بتروح بدون أي خطأ.
# المشاكل القديمة المعروفة بـ contract-baseline.json (بتتصلّح وبتنشال منه)، وأي مشكلة جديدة بتفشل.
import re, json
from playwright.sync_api import sync_playwright
html=open('../../kashirak/index.html',encoding='utf8').read()
used=set(re.findall(r'data-act=["\']?([A-Za-z0-9_]+)["\']?',html))|set(re.findall(r"dataset\.act\s*=\s*['\"]([A-Za-z0-9_]+)['\"]",html))   # data-act-change بيشتغل بمستمع منفصل، ما بنفحصه
base=json.load(open('contract-baseline.json',encoding='utf8'))
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.wait_for_timeout(1500)
    info=pg.evaluate("""()=>{ const g=n=>{ try{ return eval(n) }catch(e){ return null } }, setOf=x=>x?Array.from(x instanceof Set?x:Object.keys(x)):[];
      return { handlers:Object.keys(A).filter(k=>typeof A[k]==='function'&&!k.startsWith('_')), lists:{VIEW_OK:setOf(g('VIEW_OK')),EXP_OK:setOf(g('EXP_OK')),SELLER_NO:setOf(g('SELLER_NO')),OWNER_ONLY:setOf(g('OWNER_ONLY')),PERM_ACT:setOf(g('PERM_ACT'))} } }""")
    b.close()
handlers=set(info['handlers'])
dead=sorted(a for a in used if a not in handlers); newdead=[a for a in dead if a not in base.get('buttonWithoutHandler',[])]
stale={k:sorted(a for a in v if a not in handlers) for k,v in info['lists'].items()}; newstale=[k+':'+a for k,v in stale.items() for a in v if a not in base.get('staleInLists',{}).get(k,[])]
ok('الصفحة بتفتح بدون أخطاء',not errs,errs[:2])
ok('كل زر إله دالة (ما في زر ميت جديد)',not newdead,newdead[:8])
ok('قوائم الصلاحيات ما بتشاور على إجراء مش موجود',not newstale,newstale[:8])
print('معلومة: %d دالة، %d زر بالنص، %d زر ميت قديم معروف'%(len(handlers),len(used),len(dead)))
print('PASS' if all(c for _,c,_ in R) else 'FAIL')
