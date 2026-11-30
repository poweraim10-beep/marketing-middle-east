from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import subprocess,time
subprocess.Popen('cd /home/claude/marketing-middle-east && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &',shell=True); time.sleep(1)
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for dark in (0,1):
      pg=b.new_page(color_scheme='dark' if dark else 'light'); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
      pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
      pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X)
      pg.evaluate("()=>{closeSheet(); LICREADY=false; "+RENT2+" closeSheet(); expMayKeep=()=>true; S.dresses.push({id:S.nextId++,name:'فستان سهرة أحمر',code:'R77',size:'40',color:'أحمر',price:150,img:''}); save(); }")
      if dark: pg.evaluate("()=>{ S.dark=1; document.documentElement.classList.add('dark'); }")
      # 1) بحث الفساتين
      r=pg.evaluate("""async()=>{ A.openSub({s:'rent'}); A.rentTab({v:'dress'}); 
        const before=document.querySelectorAll('[data-act=dressRec]').length; const i=document.querySelector('#rdQ'); if(!i) return ['no input',before];
        i.focus(); i.value='R77'; i.dispatchEvent(new Event('input',{bubbles:true})); await new Promise(r=>setTimeout(r,50));
        const a=document.querySelectorAll('[data-act=dressRec]').length, foc=document.activeElement&&document.activeElement.id;
        const j=document.querySelector('#rdQ'); j.value='احمر'; j.dispatchEvent(new Event('input',{bubbles:true})); const c=document.querySelectorAll('[data-act=dressRec]').length;
        let k=document.querySelector('#rdQ'); k.value='zzzz'; k.dispatchEvent(new Event('input',{bubbles:true})); const e=document.body.innerText.includes('ما في فستان بهالاسم');
        k=document.querySelector('#rdQ'); k.value=''; k.dispatchEvent(new Event('input',{bubbles:true})); const z=document.querySelectorAll('[data-act=dressRec]').length;
        return [before,a,foc,c,e,z] }""")
      ok(f'[{"dark" if dark else "light"}] dress search: by code, Arabic without hamza, empty msg, clear', isinstance(r[0],int) and r[1]==1 and r[2]=='rdQ' and r[3]>=1 and r[4] and r[5]==r[0], r)
      # 2) فساتين للبيع
      r=pg.evaluate("""async()=>{ A.rPg({s:'rsale'}); const t1=document.body.innerText.includes('فساتين للبيع');
        A.editItem({id:0,cat:'rd_sale'}); const cs=document.querySelector('#fCat').value; document.querySelector('#fName').value='فستان خطوبة للبيع'; document.querySelector('#fPrice').value='300'; const c=document.querySelector('#fCost'); if(c) c.value='200'; document.querySelector('#fQty').value='3';
        await A.saveItem(); closeSheet(); render(); const it=S.items.find(i=>i.name==='فستان خطوبة للبيع');
        A.rPg({s:'rsale'}); const listed=!!document.querySelector(`[data-act=dSell][data-id="${it&&it.id}"]`);
        const q=document.querySelector('#rsQ'); q.value='خطوبه'; q.dispatchEvent(new Event('input',{bubbles:true})); const found=!!document.querySelector(`[data-act=dSell][data-id="${it.id}"]`);
        A.rSaleSell({id:it.id}); const inCart=cart().lines.some(l=>l.itemId===it.id); const n0=S.sales.length;
        return [t1,cs,!!it,it&&it.cat,listed,found,inCart,tab,n0,it.id] }""")
      ok(f'[{"dark" if dark else "light"}] dresses for sale: add w/ category, listed, search, sell → cart', r[0] and r[1]=='rd_sale' and r[2] and r[3]=='rd_sale' and r[4] and r[5] and r[6] and r[7]=='sell', r)
      iid=r[9]
      r2=pg.evaluate("""async([iid])=>{ const n0=S.sales.length, q0=itemById(iid).qty; try{ await A.checkout({m:'cash'}) }catch(e){ return ['err',String(e)] } closeSheet(); return [S.sales.length-n0, q0-itemById(iid).qty, S.sales.at(-1).total] }""",[iid])
      ok(f'[{"dark" if dark else "light"}] selling it records a normal sale, stock −1', r2[0]==1 and r2[1]==1, r2)
      # 3) رقم العامل + SMS
      r=pg.evaluate("""async()=>{ smsOpen=(n,t)=>{ window.__sms=(window.__sms||[]).concat([[n,t]]) };
        A.go({tab:'staff'}); A.staffNew(); document.querySelector('#stfN').value='أحمد سالم'; document.querySelector('#stfM').value='0599 123 456';
        const mob=stfMob(); S.staff.push({id:S.nextId++,name:'سامر',pin:'',wage:0}); save(); closeSheet();
        // نضيف أحمد بالطريقة اللي بتصير بعد الصورة
        S.staff.push({id:S.nextId++,name:'أحمد سالم',pin:'',wage:0,phone:mob}); save();
        const sm=S.staff.find(x=>x.name==='سامر'); await A.staffView({id:sm.id}); document.querySelector('#stPh').value='0598765432'; A.staffPhone({id:sm.id});
        render(); const btn=!!document.querySelector('[data-act=smsStaff]');
        A.smsStaff({}); const boxes=document.querySelectorAll('.smsC').length;
        A.smsFill({v:rToday()}); const filled=document.querySelector('#smsT').value;
        document.querySelector('#smsT').value='بكرة الدوام الساعة 9'; A.smsSend(); const g=window.__sms.at(-1);
        A.smsMode({v:'one'}); A.smsSend(); const ones=document.querySelectorAll('[data-act=smsOneGo]').length; A.smsOneGo({id:sm.id}); const o=window.__sms.at(-1);
        closeSheet(); return [mob, sm.phone, btn, boxes, filled.slice(0,40), g, ones, o] }""")
      print(r)
      ok(f'[{"dark" if dark else "light"}] staff phone saved (add form + staff page)', r[0]=='0599123456' and r[1]=='0598765432', r[:2])
      ok(f'[{"dark" if dark else "light"}] SMS: group to both, bookings text, personal starts with name', r[2] and r[3]>=2 and len(r[5][0])>=2 and r[5][1]=='بكرة الدوام الساعة 9' and r[6]>=2 and r[7][0]==['0598765432'] and r[7][1].startswith('سامر،'), r[3:])
      pg.close()
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
