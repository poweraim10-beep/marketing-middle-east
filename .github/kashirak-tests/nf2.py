from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import subprocess,time
subprocess.Popen('cd /home/claude/marketing-middle-east && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &',shell=True); time.sleep(1)
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for dark in (0,1):
        sf='dark' if dark else 'light'
        pg=b.new_page(viewport={'width':390,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("()=>{closeSheet(); LICREADY=false; "+RENT2+" closeSheet(); expMayKeep=()=>true; S.items.push({id:S.nextId++,name:'فستان خطوبة أبيض',price:350,cost:200,qty:2,cat:'rd_sale',min:1}); save(); A.go({tab:'home'}) }")
        r=pg.evaluate("""()=>{ const g=document.querySelector('.qg5'); const t=[...g.querySelectorAll('.qk')].map(b=>[b.querySelector('b').textContent,b.dataset.act,b.dataset.s||'',b.dataset.v||'']);
          const sc=[...document.querySelectorAll('.rsc .rsb')].map(b=>b.textContent.trim()); return [t,sc] }""")
        print(r)
        ok(f'[{sf}] main tiles: today, tomorrow, sale, pick day, workers', [x[0] for x in r[0]]==['حجوزات اليوم','حجوزات بكرة','بيع الفساتين','اختار يوم','العمال'], r[0])
        ok(f'[{sf}] shortcuts: late kept, others stay, nothing duplicated', any('المتأخرة' in x for x in r[1]) and any('الهويات' in x for x in r[1]) and any('الملغية' in x for x in r[1]) and any('شغل اليوم' in x for x in r[1]) and any('الاستلام' in x for x in r[1]) and not any('اختار يوم' in x or 'للعمال' in x or 'للبيع' in x for x in r[1]), r[1])
        pg.screenshot(path=f'/tmp/h_{sf}.png')
        # كل زر بيفتح شغله
        r=pg.evaluate("""async()=>{ const out={}; const click=q=>{ document.querySelector(q).click() };
          A.go({tab:'home'}); click('.qg5 .qk:nth-child(3)'); await new Promise(r=>setTimeout(r,100)); out.sale=[tab, DSALE, !!document.querySelector('[data-act=dSell]'), document.querySelectorAll('.addthree .addbig').length, !!document.querySelector('[data-act=dSaleTab][aria-pressed=true]')];
          document.querySelector('#rsQ') && (()=>{ const i=document.querySelector('#rsQ'); i.value='خطوبه'; i.dispatchEvent(new Event('input',{bubbles:true})) })(); out.ss=document.querySelectorAll('[data-act=dSell]').length;
          document.querySelector('[data-act=rcatSet][data-v=dress]').click(); out.back=[DSALE, document.querySelectorAll('[data-act=dressRec]').length>0];
          A.go({tab:'home'}); click('.qg5 .qk:nth-child(4)'); await new Promise(r=>setTimeout(r,150)); out.pick=[sub, !!document.querySelector('#rpgIn')];
          A.go({tab:'home'}); click('.qg5 .qk:nth-child(5)'); out.work=[sub==='rwk', !!document.querySelector('#view [data-act=wkSend]'), (S.staff.length?!!document.querySelector('#view [data-act=wkMsgGo]'):true), !!document.querySelector('#wkN')];
          A.go({tab:'home'}); [...document.querySelectorAll('.rsb')].find(b=>b.textContent.includes('المتأخرة')).click(); out.late=sub;
          A.go({tab:'home'}); click('.qg5 .qk:nth-child(1)'); out.today=sub;
          // شاشة اختيار فستان للحجز ما فيها تبويب للبيع
          A.go({tab:'home'}); A.rpkOpen({}); out.pkSale=!!document.querySelector('#rpk [data-act=dSaleTab]'); A.rpkClose(); closeSheet();
          return out }""")
        print(r)
        ok(f'[{sf}] sale tile → dresses section on «للبيع» tab with 3 add buttons, search works', r['sale'][0]=='items' and r['sale'][1]==1 and r['sale'][2] and r['sale'][3]==3 and r['sale'][4] and r['ss']==1, r['sale'])
        ok(f'[{sf}] switching back to evening dresses', r['back'][0]==0 and r['back'][1], r['back'])
        ok(f'[{sf}] pick-day, workers (PDF+SMS+staff), late, today all open', r['pick'][0]=='rday' and all(r['work']) and r['late']=='rlate' and r['today']=='rday', r)
        ok(f'[{sf}] booking picker has no «for sale» tab', not r['pkSale'])
        pg.evaluate("()=>{ document.querySelectorAll('#rpk').forEach(x=>x.remove&&0); A.go({tab:'home'}); DSALE=1; A.go({tab:'items'}) }"); pg.wait_for_timeout(200); pg.screenshot(path=f'/tmp/d_{sf}.png')
        pg.evaluate("()=>{ A.go({tab:'home'}); A.openSub({s:'rent'}); A.rentTab({v:'book'}) }"); pg.wait_for_timeout(200); pg.screenshot(path=f'/tmp/b_{sf}.png')
        pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
