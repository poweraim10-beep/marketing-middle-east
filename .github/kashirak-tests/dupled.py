# تصليح قيود الدفتر المكررة (دين سابق انطبق أكثر من مرة): بس بالمحل اللي وافق، الأصلي بيضل، وباقي القيود والمحلات ما بتنلمس
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
MK="""(shop)=>{ closeSheet(); LICREADY=false; CL=Object.assign(CL||{},{token:'t',main:devInfo().id,shopId:shop,ver:3}); CLS.busy=true;
  const t=Date.now()-3600e3, mk=(name,led)=>{ const c={id:S.nextId++,name,phone:'',ledger:led}; S.customers.push(c); return c };
  const dup=mk('زبون مكرر',[1,2,3,4].map(()=>({ts:t,amt:100,note:'دين سابق'})));
  const norm=mk('زبون عادي',[{ts:t,amt:50,note:'دين سابق'},{ts:t+7,amt:50,note:'دين سابق'}]);          /* نفس المبلغ بوقت مختلف: مش مكرر */
  const withSid=mk('زبون بفواتير',[{ts:t,amt:20,note:'فاتورة رقم 1',sid:1},{ts:t,amt:20,note:'فاتورة رقم 1',sid:1}]); /* مربوط بفاتورة: ما بنلمسه */
  save(); return {dup:dup.id, norm:norm.id, sid:withSid.id, bal:balance(dup)} }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for shop,allowed in (('0f3d7b8c2b38d61cce8a',True),('otherShop123',False)):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        a=pg.evaluate(MK, shop)
        r=pg.evaluate(f"""()=>{{ const before=ledDupCount(); const n=ledDupFix(); const g=id=>S.customers.find(x=>x.id===id);
          return {{before, n, after:ledDupCount(), dupLed:g({a['dup']}).ledger.length, dupBal:balance(g({a['dup']})), normLed:g({a['norm']}).ledger.length, sidLed:g({a['sid']}).ledger.length,
            meta:cloudMeta().ledDup, fixed:S._dupLedFixed||0, audit:(S.audit[S.audit.length-1]||{{}}).what||'' }} }}""")
        if allowed:
            ok('الرائد: لقى 4 قيود مكررة (3 عادية + نسخة مطابقة تماماً مربوطة بفاتورة، مش القيود المختلفة)', r["before"]==4, r)
            ok('الرائد: شال النسخ المكررة وخلّى الأصلي', r['n']==4 and r['dupLed']==1 and r['after']==0, r)
            ok('الرائد: الرصيد صار 100 بدل 400', abs(r['dupBal']-100)<1e-9 and abs(a['bal']-400)<1e-9, (a,r))
            ok('الرائد: القيود العادية المختلفة ما انلمست، والمربوطة بفاتورة بقي منها الأصلي بس', r['normLed']==2 and r['sidLed']==1, r)
            ok('الرائد: انكتب بسجل العمليات والعدّاد', 'تصليح قيود دفتر مكررة' in r['audit'] and r['fixed']==4, r)
            ok('الرائد: انحفظت نسخة كاملة قبل التصليح', pg.evaluate("async()=>!!(S._dupLedBk&&await idb('readonly',st=>st.get(S._dupLedBk)))"))
            ok('الرائد: التشغيل مرة ثانية ما بيغيّر إشي', pg.evaluate("()=>ledDupFix()")==0)
        else:
            ok('محل ثاني (ما وافق): ما انلمس إشي', r['n']==0 and r['dupLed']==4 and r['normLed']==2 and r['sidLed']==2, r)
            ok('محل ثاني: العدد بيوصل للوحة بس', r['meta']==4, r)
        pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
