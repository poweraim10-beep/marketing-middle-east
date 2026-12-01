# المشتريات: زر الكاميرا موجود بالبحث وبفاتورة المورد، والباركود الممسوح بيختار الصنف
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':390,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1400)
    pg.evaluate("()=>{closeSheet();LICREADY=false;S.items[1].barcode='6251234567890';save();A.openSub({s:'buy'});document.querySelectorAll('.hhint').forEach(e=>e.remove())}"); pg.wait_for_timeout(300)
    ok('زر الكاميرا بالبحث عن الصنف', pg.evaluate("()=>!!document.querySelector('[data-act=scan][data-target=pFind]')"))
    ok('زر الكاميرا بفاتورة المورد', pg.evaluate("()=>!!document.querySelector('[data-act=scan][data-target=bt]')"))
    pg.evaluate("()=>{ scan.target='pFind'; onScan('6251234567890') }"); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>({sel:+($('#pItem')||{}).value, want:S.items[1].id})")
    ok('الباركود بالبحث بيختار الصنف', r['sel']==r['want'], r)
    pg.evaluate("()=>{ scan.target='bt'; onScan('6251234567890') }"); pg.wait_for_timeout(400)
    r=pg.evaluate("()=>({n:BUYT[0].n, want:S.items[1].name})")
    ok('الباركود بفاتورة المورد بيعبّي السطر', r['n']==r['want'], r)
    pg.evaluate("()=>{ scan.target='bt'; onScan('6251234567890') }"); pg.wait_for_timeout(400)
    ok('مسح ثاني بينزل بسطر جديد', pg.evaluate("()=>BUYT.length>=2&&BUYT[1].n===S.items[1].name"), pg.evaluate("()=>BUYT.map(r=>r.n)"))
    pg.evaluate("()=>{ scan.target='bt'; onScan('0000000000000') }"); pg.wait_for_timeout(300)
    ok('باركود مش مسجّل ما بيخرّب الفاتورة', pg.evaluate("()=>BUYT.filter(r=>r.n).length===2"))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
