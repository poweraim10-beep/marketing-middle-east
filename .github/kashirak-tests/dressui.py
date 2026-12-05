# واجهة الحجز: جوالين وعنوان بالتفصيل بدل رقم الهوية (الهوية القديمة بتضل محفوظة)، والبحث بالجوال الثاني، وبحث «يوم» بيطلع حجوزات هاليوم بس، وصف الحجز فيه صورة ولون وكود الفستان
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
    pg.evaluate("()=>{ closeSheet(); LICREADY=false; "+RENT2+" closeSheet(); S.mode='owner'; save() }")
    # الشكل: جوالين + عنوان، بدون رقم هوية
    pg.evaluate("()=>{ A.rentNew({}) }"); pg.wait_for_timeout(400)
    f=pg.evaluate("()=>({p1:!!$('#rfPhone'),p2:!!$('#rfPhone2'),addr:!!$('#rfAddr'),id:!!$('#rfId'),idimg:!!$('#rfIdImg')})")
    ok('استمارة الحجز: جوال أول + جوال ثاني + عنوان بالتفصيل، وما في خانة رقم هوية (وصورة الهوية لسا موجودة)',f['p1'] and f['p2'] and f['addr'] and not f['id'] and f['idimg'],f)
    pg.evaluate("()=>closeSheet()")
    # حجز جديد بالقيم الجديدة
    pick=pg.evaluate("()=>{ const d=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); d.color='أحمر'; d.code='77'; d.img='data:image/gif;base64,R0lGODlhAQABAAAAACw='; save(); return d.id }")
    base=pg.evaluate("()=>Date.now()")
    r=pg.evaluate("""async(id)=>{ A.go({tab:'sell'}); A.rpkOpen({}); A.rpkTap({id}); $('#rfName').value='زبونة تجريبية'; $('#rfPhone').value='0591111111'; $('#rfPhone2').value='0592222222'; $('#rfAddr').value='غزة، الرمال، شارع الوحدة، بجانب المسجد'; $('#rfPrice').value='100';
      const ev=ymd(Date.now()+20*DAY+12*36e5); $('#rfEvent').value=ev; $('#rfPick').value=ymd(Date.now()+18*DAY+12*36e5); $('#rfRet').value=ymd(Date.now()+22*DAY+12*36e5); await A.rentSave({id:0}); closeSheet();
      const x=S.rentals.find(r=>r.cname==='زبونة تجريبية'); return x?{id:x.id,p2:x.cphone2,addr:x.caddr,idno:x.cidNo,event:x.event,pick:x.pick,ret:x.ret}:null }""",pick)
    ok('الحجز انحفظ بالجوال الثاني والعنوان، ورقم الهوية فاضي',r and r['p2']=='0592222222' and r['addr'].startswith('غزة') and r['idno']=='',r)
    # التفاصيل + البحث بالجوال الثاني
    pg.evaluate("(id)=>{ A.rentView({id}) }",r['id']); pg.wait_for_timeout(300)
    t=pg.evaluate("()=>document.querySelector('#sheetBox')?document.querySelector('#sheetBox').innerText:document.body.innerText")
    ok('صفحة الحجز بتبيّن الجوال الثاني والعنوان',('0592222222' in t) and ('الرمال' in t),t[:60])
    ok('البحث بالجوال الثاني بيلاقي الحجز',pg.evaluate("(id)=>{ const x=S.rentals.find(r=>r.id===id); return rMatch(x,'0592222222') }",r['id']))
    # هوية قديمة محفوظة عند التعديل
    pg.evaluate("(id)=>{ S.rentals.find(r=>r.id===id).cidNo='123456789'; save() }",r['id'])
    pg.evaluate("(id)=>{ closeSheet(); A.rentEdit({id}) }",r['id']); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ window.__t=[]; const _t=toast; toast=function(x){ window.__t.push(String(x)); return _t.apply(this,arguments) } }")
    keep=pg.evaluate("""async(id)=>{ const f=!!$('#rfAddr'); $('#rfAddr').value='عنوان جديد'; await A.rentSave({id}); const x=S.rentals.find(r=>r.id===id); return [x.cidNo,x.caddr,x.cphone2,f,window.__t.slice(-2)] }""",r['id'])
    keep=keep[:3]
    ok('تعديل حجز فيه رقم هوية قديم: الهوية ما بتنمسح، والعنوان بينعدّل',keep==['123456789','عنوان جديد','0592222222'],keep)
    # بحث اليوم: بس يوم المناسبة
    res=pg.evaluate("([ev,pk,rt])=>({onEvent:rDayList(ev).length,onPick:rDayList(pk).length,onRet:rDayList(rt).length,mid:rDayList(ymd(ymdT2(pk)+86400000)).length})",[r['event'],r['pick'],r['ret']])
    ok('بحث «حجوزات يوم»: بيطلع بيوم المناسبة بس، مش بأيام الاستلام والإرجاع ولا بين الأيام',res['onEvent']==1 and res['onPick']==0 and res['onRet']==0 and res['mid']==0,res)
    # صف الحجز: صورة + لون + كود
    row=pg.evaluate("(id)=>rentRow(S.rentals.find(r=>r.id===id))",r['id'])
    ok('صف الحجز: صورة الفستان + اللون + الكود',('<img' in row) and ('أحمر' in row) and ('كود 77' in row),row[:120])
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
