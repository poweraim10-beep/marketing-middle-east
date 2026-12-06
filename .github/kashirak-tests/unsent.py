# تحذير واضح لما في عمليات (بيع، دين) على جوال تابع ما وصلت للسيرفر، أو الجوال مفصول: شريط أحمر + إرسال الآن + تنزيل نسخة
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
SETUP=open('olddebtop.py',encoding='utf8').read().split('SETUP="""')[1].split('"""')[0]
BAR="()=>{ const b=document.querySelector('#cloudBar'); return {hidden:b.hidden,warn:b.classList.contains('warn'),t:b.innerText.slice(0,160)} }"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    def page(mode):
        pg=b.new_page(viewport={'width':390,'height':844},accept_downloads=True); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate(SETUP,mode)
        pg.evaluate("()=>{ api=async(u,o)=>{ window.__api.push(u); if(u==='/ops'&&window.__fail) throw Object.assign(new Error('x'),{status:500}); return {ok:true,skipped:[]} } }"); return pg
    OP="(age)=>{ const ts=Date.now()-age; OPQ.push({id:'T'+ts,k:'pay',ts,cid:1,cname:'x',amt:5,s2:1,dev:devInfo().id}); setCloudUI() }"
    pg=page('seller'); pg.evaluate("()=>{ window.__fail=1 }")
    pg.evaluate(OP,20000); r=pg.evaluate(BAR); ok('عملية قبل 20 ثانية: ما في تحذير (ممكن لسا عم ترفع)',r['hidden'] or not r['warn'],r)
    pg.evaluate("()=>{ OPQ.length=0 }"); pg.evaluate(OP,5*60e3); r=pg.evaluate(BAR); ok('عملية ما وصلت من 5 دقايق: شريط أحمر فيه العدد والتحذير',(not r['hidden']) and r['warn'] and '1' in r['t'] and 'ما وصلت للسيرفر' in r['t'] and 'لا تمسح' in r['t'],r)
    pg.evaluate("()=>{ OPQ.forEach(o=>o.sent=1); setCloudUI() }"); r=pg.evaluate(BAR); ok('بعد ما توصل: الشريط بيختفي',r['hidden'] or not r['warn'],r)
    pg.evaluate("()=>{ OPQ.length=0 }"); pg.evaluate(OP,10*60e3); pg.evaluate(OP,9*60e3); r=pg.evaluate(BAR); ok('عمليتين: بيعرض 2',('2' in r['t']) and r['warn'],r['t'])
    with pg.expect_download() as dl: pg.evaluate("()=>A.opDump()")
    name=dl.value.suggested_filename; import json; data=json.load(open(dl.value.path(),encoding='utf8')); ok('«تنزيل نسخة»: ملف فيه العمليات والحالة',data['kind']=='ksr-unsent' and len(data['ops'])==2 and 'state' in data,name)
    pg.evaluate("()=>{ window.__fail=0; window.__api=[]; A.opRetry() }"); pg.wait_for_timeout(600)
    ok('«إرسال الآن»: بيبعت للسيرفر وبينجح (الشريط بيختفي)',pg.evaluate("()=>window.__api.includes('/ops')") and pg.evaluate("()=>OPQ.every(o=>o.sent)"),pg.evaluate("()=>[window.__api,OPQ.map(o=>!!o.sent)]")); pg.evaluate("()=>setCloudUI()"); r=pg.evaluate(BAR); ok('وبعدها بيختفي',r['hidden'] or not r['warn'],r)
    pg.evaluate("()=>{ CL.lost='unsynced-1'; setCloudUI() }"); r=pg.evaluate(BAR); ok('جوال مفصول عن الحساب: شريط «مفصول» + زر تنزيل نسخة',(not r['hidden']) and r['warn'] and 'مفصول' in r['t'],r); pg.close()
    pg=page('main'); pg.evaluate(OP,10*60e3); r=pg.evaluate(BAR); ok('الجهاز الأساسي: ما في شريط (عملياته مش عالقة)',r['hidden'] or not r['warn'],r); pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
