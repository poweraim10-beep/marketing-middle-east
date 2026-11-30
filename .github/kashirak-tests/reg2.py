from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import subprocess,time
subprocess.Popen('cd /home/claude/marketing-middle-east && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &',shell=True); time.sleep(1)
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); ctx=b.new_context(viewport={'width':390,'height':844}); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1400)
    E=lambda js: pg.evaluate("()=>{"+js+"}")
    E("closeSheet(); LICREADY=false;")
    # ops from a second phone applied on the main device
    r=E("const cu=S.customers[0]; cu.ledger.push({ts:Date.now()-5000,amt:300,note:'دين مستعجل: y',urg:1}); const ts=cu.ledger[cu.ledger.length-1].ts; const b0=balance(cu); applyOp({id:'t1',k:'pay',ts:Date.now(),cid:cu.id,cname:cu.name,amt:100,urgp:ts,nc:1}); const a=urgSum(cu); applyOp({id:'t2',k:'pay',ts:Date.now(),cid:cu.id,cname:cu.name,amt:200,urg:ts}); applyOp({id:'t2',k:'pay',ts:Date.now(),cid:cu.id,cname:cu.name,amt:200,urg:ts}); return [a, urgSum(cu), r2(b0-balance(cu))]")
    ok('2nd phone partial urgent pay', abs(r[0]-200)<0.01, r); ok('2nd phone full urgent pay + duplicate op ignored', abs(r[1])<0.01 and abs(r[2]-300)<0.01, r)
    r=E("const n0=S.sales.length, it=S.items[0]; applyOp({id:'t3',k:'sale',ts:Date.now(),s2:1,dev:'X',who:'الكاشير',lines:[{itemId:it.id,name:it.name,count:1,baseQty:1,price:it.price,cost:it.cost||0}],disc:0,fee:0,total:it.price,cost:it.cost||0,pays:{cash:0,app:0,debt:it.price},dName:S.customers[0].name,dPhone:''}); const s=S.sales[S.sales.length-1]; return [S.sales.length-n0, s.custId===S.customers[0].id]")
    ok('2nd phone debt sale applied to same customer', r[0]==1 and r[1], r)
    print('\n'.join(f"{'✅' if c else '❌'} {n} {'' if c else e}" for n,c,e in R)); print('page errors:', errs); b.close()
