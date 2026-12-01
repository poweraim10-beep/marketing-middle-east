from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for sf,vw in (('light',390),('dark',390),('light',1280)):
        pg=b.new_page(viewport={'width':vw,'height':844},color_scheme=sf); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
        tg=f'{sf}{vw}'
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; S.rentOn=0; if(!S.suppliers.length) S.suppliers.push({id:S.nextId++,name:'مورد تجربة',phone:'',ledger:[],items:[]}); save(); tab='more'; sub='buy'; render() }")
        it=pg.evaluate("()=>{ const i=S.items.find(x=>x.price>0); return [i.name,i.price,i.qty,S.purchases.length] }")
        ok(f'[{tg}] خانة سعر البيع مخفية قبل ما يختار صنف', pg.evaluate("()=>document.querySelector('.btpw').hidden"))
        pg.fill('.bti[data-k="0"]', it[0]); pg.wait_for_timeout(150)
        ok(f'[{tg}] بعد اختيار الصنف: طلعت خانة سعر البيع وفيها السعر الحالي', pg.evaluate("()=>!document.querySelector('.btpw').hidden") and float(pg.input_value('.btp[data-k="0"]'))==it[1])
        pg.fill('.btq[data-k="0"]','5'); pg.fill('.btc[data-k="0"]','1')
        np=round(it[1]+1.5,2); pg.fill('.btp[data-k="0"]',str(np))
        pg.evaluate("()=>document.querySelector('.btc').closest('.card').scrollIntoView({block:'start'})"); pg.screenshot(path=f'/tmp/bp_{tg}.png')
        pg.click('[data-act=btSave]'); pg.wait_for_timeout(250)
        r=pg.evaluate(f"()=>{{ const i=S.items.find(x=>x.name==={it[0]!r}); return [i.price,i.qty,S.purchases.length] }}")
        ok(f'[{tg}] انحفظت الفاتورة، المخزون زاد، وسعر البيع تغيّر', r==[np,it[2]+5,it[3]+1], r)
        # بدون تغيير السعر: ما بيتغيّر إشي
        pg.fill('.bti[data-k="0"]', it[0]); pg.wait_for_timeout(250); pg.fill('.btq[data-k="0"]','1'); pg.fill('.btc[data-k="0"]','1'); pg.click('[data-act=btSave]'); pg.wait_for_timeout(200)
        ok(f'[{tg}] إذا ما غيّر السعر، بيضل زي ما هو', pg.evaluate(f"()=>S.items.find(x=>x.name==={it[0]!r}).price")==np)
        # صفحة المورد: تعديل سعر الصنف عنده
        sid=pg.evaluate("()=>{ const c=S.suppliers[0]; c.items=c.items||[]; if(!c.items.length) c.items.push({itemId:S.items[0].id,price:3}); save(); A.party({kind:'suppliers',id:c.id}); return c.id }"); pg.wait_for_timeout(200)
        ok(f'[{tg}] صفحة المورد: السعر صار خانة بتتعدّل', pg.evaluate("()=>!!document.querySelector('.sipE')"))
        pg.fill('.sipE','4.25'); pg.press('.sipE','Tab'); pg.wait_for_timeout(150)
        ok(f'[{tg}] السعر الجديد عند المورد انحفظ', pg.evaluate(f"()=>S.suppliers.find(c=>c.id==={sid}).items[0].price")==4.25)
        ok(f'[{tg}] زر ✕ وإضافة صنف للمورد لسا موجودين', pg.evaluate("()=>!!document.querySelector('[data-act=supItemDel]')&&!!document.querySelector('[data-act=supItemAdd]')&&!!document.querySelector('[data-act=supBuy]')"))
        pg.evaluate("()=>document.querySelector('.sipE').scrollIntoView({block:'center'})"); pg.screenshot(path=f'/tmp/sp_{tg}.png')
        pg.close()
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
