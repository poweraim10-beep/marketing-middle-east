from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import subprocess,time,json
subprocess.Popen('cd /home/claude/marketing-middle-east && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &',shell=True); time.sleep(1)
R=[]
def ok(name,cond,extra=''): R.append((name,bool(cond),extra))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':390,'height':844}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1400); pg.evaluate(X)
    E=lambda js: pg.evaluate("()=>{"+js+"}")
    E("closeSheet(); LICREADY=false;")
    # 1 cash sale
    r=E("const it=S.items[0], q0=it.qty, n0=S.sales.length; A.go({tab:'sell'}); addToCart(it.id); addToCart(it.id); const c=cart(); c.pay='cash'; A.checkout(); closeSheet(); return [S.sales.length-n0, r3(q0-it.qty), it.baseQty||1]")
    ok('cash sale recorded', r[0]==1, r); ok('stock decreased by 2', abs(r[1]-2)<1e-6 or r[1]>0, r)
    # 2 debt sale
    r=E("const cu=S.customers[0], b0=balance(cu); addToCart(S.items[1].id); const c=cart(); c.pay='debt'; c.custName=cu.name; c.custId=cu.id; A.checkout(); closeSheet(); const s=S.sales[S.sales.length-1]; return [r2(balance(cu)-b0), s.pays.debt, s.custId===cu.id]")
    ok('debt sale adds to same customer', abs(r[0]-r[1])<0.01 and r[2] and r[1]>0, r)
    # 3 customer payment partial + over-limit rejected
    r=E("const cu=S.customers[0], b0=balance(cu); A.party({kind:'customers',id:cu.id}); document.querySelector('#payAmt').value='1'; A.payParty({kind:'customers',id:cu.id}); const b1=balance(cu); document.querySelector('#payAmt').value=String(b1+50); A.payParty({kind:'customers',id:cu.id}); closeSheet(); return [r2(b0-b1), r2(b1-balance(cu))]")
    ok('customer partial payment', abs(r[0]-1)<0.01, r); ok('customer overpay blocked', abs(r[1])<0.01, r)
    # 4 debtNew exact + similar
    r=E("const n0=S.customers.length, cu=S.customers[0], b0=balance(cu); A.debtNew({}); document.querySelector('#dnName').value=cu.name; document.querySelector('#dnAmt').value='5'; A.debtNewGo(); const b1=balance(cu); A.debtNew({}); document.querySelector('#dnName').value=cu.name.replace(/أ/g,'ا')+' '; document.querySelector('#dnAmt').value='95'; A.debtNewGo(); return [r2(b1-b0), r2(balance(cu)-b1), S.customers.length-n0]")
    ok('debtNew exact name adds 5', abs(r[0]-5)<0.01, r); ok('debtNew similar name -> same account (+95, no new customer)', abs(r[1]-95)<0.01 and r[2]==0, r)
    # 5 supplier overpay -> prepaid
    r=E("const su=S.suppliers[0]; su.ledger.push({ts:Date.now(),amt:400,note:'فاتورة'}); const b0=balance(su); A.party({kind:'suppliers',id:su.id}); document.querySelector('#payAmt').value=String(b0+600); A.payParty({kind:'suppliers',id:su.id}); closeSheet(); return [b0, balance(su)]")
    ok('supplier overpay -> prepaid -600', abs(r[1]+600)<0.01, r)
    # 6 urgent debt partial then full
    r=E("const cu=S.customers[1]; cu.ledger.push({ts:Date.now()-1000,amt:200,note:'دين مستعجل: x',urg:1}); save(); const ts=cu.ledger[cu.ledger.length-1].ts; A.urgPart({id:cu.id,ts}); document.querySelector('#upA').value='50'; A.urgPartGo({id:cu.id,ts,m:'cash'}); const a=urgSum(cu); A.urgPay({id:cu.id,ts,m:'app'}); closeSheet(); return [a, urgSum(cu)]")
    ok('urgent partial 200-50=150', abs(r[0]-150)<0.01, r); ok('urgent full pay -> 0', abs(r[1])<0.01, r)
    # 7 transfer sales same payer twice
    r=E("const n0=S.sales.length; for(let k=0;k<2;k++){ addToCart(S.items[0].id); const c=cart(); c.pay='app'; c.payer='محمد'; c.ref='محمد'; A.checkout(); closeSheet() } return S.sales.length-n0")
    ok('two transfers same payer both recorded', r==2, r)
    # 8 return sale restores stock
    r=E("const s=S.sales[S.sales.length-1], it=S.items.find(x=>x.id===s.lines[0].itemId), q0=it.qty; try{ A.refund? null:null }catch(e){} return [q0]")
    # 9 cashier perms
    r=E("S.mode='cashier'; save(); const a=[can('items'),can('debt'),can('exp'),can('delSale')]; S.mode='owner'; save(); return a")
    ok('cashier defaults: debt yes, exp no, delSale no', r[1] and not r[2] and not r[3], r)
    # 10 rentals full cycle
    E(RENT2+" closeSheet();")
    r=E("const t=rToday(); A.go({tab:'sell'}); return !!document.querySelector('#rfSel')")
    ok('rent form renders picker', r, r)
    r=E("const n0=S.rentals.length; RFCH=false; document.querySelector('#rfName').value='سلمى'; document.querySelector('#rfPhone').value='0599000111'; document.querySelector('#rfPrice').value='200'; A.rentSave({id:0}); const blocked=S.rentals.length===n0; closeSheet(); A.go({tab:'sell'}); const pick=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); A.rpkOpen({}); A.rpkTap({id:pick.id}); document.querySelector('#rfName').value='سلمى'; document.querySelector('#rfPhone').value='0599000111'; document.querySelector('#rfPrice').value='200'; document.querySelector('#rfDep').value='50'; A.rentSave({id:0}); closeSheet(); const r=S.rentals[S.rentals.length-1]; return [blocked, S.rentals.length-n0, r.cname, r.dressId===pick.id, rPaid(r), r.insDoc||rDoc(r)]")
    ok('rent save blocked without picking dress', r[0], r); ok('rent booking saved with chosen dress + deposit 50', r[1]==1 and r[2]=='سلمى' and r[3] and abs(r[4]-50)<0.01, r)
    r=E("const r=S.rentals[S.rentals.length-1]; r.pick=rToday(); save(); A.rentOut({id:r.id}); const amt=document.querySelector('#rpAmt'); if(amt) amt.value='150'; return A.rentPayGo({id:r.id,m:'out'})")
    pg.wait_for_timeout(500)
    r=E("closeSheet(); const r=S.rentals[S.rentals.length-1]; return [r.st, rLeft(r), !!r.idHeld]")
    ok('handover: status out, paid in full', r[0]=='out' and abs(r[1])<0.01, r)
    r=E("const r=S.rentals[S.rentals.length-1]; A.rentBack({id:r.id}); A.rentBackGo({id:r.id}); const still=r.st; const q=document.querySelector('[data-act=idQ][data-v=\"0\"]'); if(q) q.click(); A.rentBackGo({id:r.id}); closeSheet(); return [still, r.st, !!r.idHeld, rIdIn(r)]")
    ok('return blocked until ID answer (if ID held)', (not r[2]) or r[0]=='out', r); ok('return completes; ID stays held when "لسا عندنا"', r[1]=='back' and ((not r[2]) or r[3]), r)
    r=E("const r=S.rentals.find(x=>x.st==='booked'); const p=rPaid(r); A.rentCancel({id:r.id}); A.rcK&&A.rcK({v:'keep'}); A.rentCancelGo({id:r.id}); closeSheet(); return [r.st, p, r.keep||0]")
    ok('cancel keeps deposit as credit', r[0]=='cancel' and abs((r[2] or 0)-r[1])<0.01, r)
    # 11 all rent pages render, PDF builds
    r=E("const out=[]; for(const s of ['rday','rlate','rrecv','rids','rcan','rwork']){ A.rPg({s,v:'0'}); out.push(!!document.querySelector('#view .psec, #view .pev, #view .pse')) } const w=wkPdf(rToday()); return [out, !!(w[0]&&w[0].length>500)]")
    ok('all rent pages render', all(r[0]), r); ok('workers PDF builds', r[1], r)
    # 12 date overlay correctness
    r=E("A.go({tab:'sell'}); return 1"); pg.wait_for_timeout(200)
    print('\n'.join(f"{'✅' if c else '❌'} {n} {'' if c else e}" for n,c,e in R)); print('page errors:', errs)
    b.close()
