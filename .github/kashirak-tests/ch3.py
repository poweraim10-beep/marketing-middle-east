from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for dark in (0,1):
        sf='dark' if dark else 'light'
        pg=b.new_page(viewport={'width':390,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        pg.evaluate("""()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; const y=sod()-DAY+10*36e5, y2=sod()-2*DAY+9*36e5;
          S.chg={on:1,slots:300,fee:2,cardN:10,cardP:15,seq:5,cseq:0,slotsSet:1}; S.chCards=[];
          S.charges=[{id:9901,no:1,slot:1,name:'أمس1',phone:'0591',ts:y,fee:2,paid:1,pm:'cash',pts:y,out:y+36e5},{id:9902,no:2,slot:2,name:'أمس2',phone:'0592',ts:y+1e6,fee:3,paid:0,out:0,kind:'بطارية'},{id:9903,no:3,slot:3,name:'قبل أمس',phone:'0593',ts:y2,fee:2,paid:1,pm:'app',pts:y2,out:y2+5e6}];
          save(); tab='more'; sub='chg'; CHV='rooms'; render() }""")
        pg.click('[data-act=chTab][data-v=day]'); pg.wait_for_timeout(150)
        r=pg.evaluate("()=>{ const t=document.querySelector('#view').innerText; return [t.includes('اليوم ·'), t.includes('ما استلمنا إشي'), document.querySelectorAll('[data-act=chDay][data-v=\"1\"][disabled]').length] }")
        ok(f'[{sf}] السجل اليومي: صفحة اليوم فاضية (يوم جديد)، و«بعد» مسكّر', r==[True,True,1], r)
        pg.click('[data-act=chDay][data-v="-1"]'); pg.wait_for_timeout(150)
        r=pg.evaluate("()=>{ const t=document.querySelector('#view').innerText; return [t.includes('أمس1'),t.includes('أمس2'),t.includes('قبل أمس'),t.includes('🔋 1'),t.includes('📱 1')] }")
        ok(f'[{sf}] أمس: صفحته لحاله (أمس1 وأمس2، مش قبل أمس)، والأنواع 📱1 🔋1', r==[True,True,False,True,True], r)
        r=pg.evaluate("()=>{ const v=[...document.querySelectorAll('.tile .val')].map(x=>x.innerText); return v.slice(0,3) }")
        ok(f'[{sf}] دخل أمس 2 ₪، استلمنا 2، سلّمنا 1', '2.00' in r[0] and r[1]=='2' and r[2]=='1', r)
        pg.screenshot(path=f'/tmp/d1_{sf}.png')
        pg.click('[data-act=chDay][data-v="-1"]'); pg.wait_for_timeout(150)
        ok(f'[{sf}] قبل أمس: بس اللي إله', pg.evaluate("()=>{ const t=document.querySelector('#view').innerText; return t.includes('قبل أمس')&&!t.includes('أمس1') }"))
        pg.evaluate("()=>{ const d=new Date(sod()-DAY); const i=document.querySelector('#chDd'); i.value=`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`; i.dispatchEvent(new Event('input',{bubbles:true})) }"); pg.wait_for_timeout(150)
        ok(f'[{sf}] اختيار التاريخ من الخانة', pg.evaluate("()=>document.querySelector('#view').innerText.includes('أمس1')"))
        pg.evaluate("()=>{ window.__wa=''; window.open=(u)=>{window.__wa=u} }"); pg.click('[data-act=chDaySum]')
        ok(f'[{sf}] ملخص هاليوم على واتساب', 'بطارية' in pg.evaluate("()=>decodeURIComponent(window.__wa)"))
        pg.click('[data-act=chDay][data-v="0"]'); pg.wait_for_timeout(100)
        ok(f'[{sf}] رجوع لليوم', pg.evaluate("()=>document.querySelector('#view').innerText.includes('اليوم ·')"))
        # سعر لكل نوع
        pg.click('[data-act=chTab][data-v=set]'); pg.wait_for_timeout(500)
        pg.fill('.chKf[data-k="بطارية"]','5'); pg.fill('.chKf[data-k="لابتوب"]','8'); pg.click('[data-act=chCfgSave]'); pg.wait_for_timeout(600)
        ok(f'[{sf}] أسعار الأنواع انحفظت', pg.evaluate("()=>JSON.stringify(S.chg.kfee)")=='{"بطارية":5,"لابتوب":8}')
        pg.click('[data-act=chTab][data-v=rooms]'); pg.click('.chqb[data-act=chNew]'); pg.wait_for_timeout(150)
        a=pg.evaluate("()=>$('#chF').value"); pg.click('[data-act=chKind][data-v="بطارية"]'); b2=pg.evaluate("()=>$('#chF').value"); pg.click('[data-act=chKind][data-v="جوال"]'); c2=pg.evaluate("()=>$('#chF').value")
        ok(f'[{sf}] السعر بيتعبّى حسب النوع (جوال 2، بطارية 5)', [a,b2,c2]==['2','5','2'], [a,b2,c2])
        pg.evaluate("()=>closeSheet()"); pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
