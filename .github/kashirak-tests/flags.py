# مفاتيح المحل (feature flags): بتشتغل صح، بتنحفظ على الجهاز، وممنوع تتحكم بمنطق البيانات.
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
PROTECTED=['stockMove','stockSet','itemApply','receive','opSale','applyOp','opQueue','opSend','rebuild','recoverOps','persist','save','norm','cloudPush','cloudPull','applyRemote',
           'dupFix','ledDupFix','dupRetFix','mainMerge','restoreFromIdb','preUpdateBackup','cloudLostMain']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    r=pg.evaluate("""()=>{ const o={}; localStorage.removeItem('ksr-flags'); flagSet({});
      o.unknown=flag('x'); o.dflt=flag('x',true);
      flagSet({x:true,y:false,z:'1',w:'on',junk:'maybe',n:0,s:'true'}); o.vals=[flag('x'),flag('y'),flag('z'),flag('w'),flag('junk'),flag('n'),flag('s')];
      flagSet(null); o.afterNull=flag('x'); flagSet(['a','b']); o.afterArr=flag('0'); flagSet('oops'); o.afterStr=flag('x');
      const feature=()=>flag('demo')?'new':'old'; flagSet({}); o.off=feature(); flagSet({demo:true}); o.on=feature(); flagSet({demo:false}); o.off2=feature();
      flagSet({persist:true}); return o }""")
    ok('بدون مفتاح: بترجّع الافتراضي (false، أو اللي انحدد)',r['unknown'] is False and r['dflt'] is True,r)
    ok('بس القيم الصريحة (true/1/"1"/"on") بتشغّل المفتاح، والباقي مطفي',r['vals']==[True,False,True,True,False,False,False],r['vals'])
    ok('قيمة تالفة (null، مصفوفة، نص) ما بتكسر وبتطفي كل شي',r['afterNull'] is False and r['afterArr'] is False and r['afterStr'] is False,r)
    ok('ميزة تجريبية: مطفية ثم شغّالة ثم مطفية (الحالتين بيشتغلوا)',[r['off'],r['on'],r['off2']]==['old','new','old'],r)
    pg.reload(); pg.wait_for_timeout(800)
    ok('المفتاح بيضل بعد إعادة فتح التطبيق (محفوظ على الجهاز)',pg.evaluate("()=>flag('persist')") is True)
    pg.evaluate("()=>localStorage.setItem('ksr-flags','{bad json')"); pg.reload(); pg.wait_for_timeout(800)
    ok('ملف مفاتيح تالف ما بيكسر التطبيق، والمفاتيح كلها مطفية',pg.evaluate("()=>[flag('persist'),typeof S]")==[False,'object'])
    # الحارس: ممنوع flag() جوّا أي دالة بتلمس البيانات
    bad=pg.evaluate("(names)=>names.filter(n=>typeof window[n]==='function'&&/\\bflag\\(/.test(window[n].toString()))",PROTECTED)
    ok('ما في flag() جوّا أي دالة بتلمس البيانات (مخزون، دين، فواتير، حفظ، مزامنة)',not bad,bad)
    pg.evaluate("()=>localStorage.removeItem('ksr-flags')")
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
