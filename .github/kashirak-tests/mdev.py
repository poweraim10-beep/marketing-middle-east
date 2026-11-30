from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import subprocess,time
subprocess.Popen('cd /home/claude/marketing-middle-east && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &',shell=True); time.sleep(1)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200)
    r=pg.evaluate("""()=>{ closeSheet(); LICREADY=false; S.dresses=[]; S.rentals=[]; S.nextId=1000;
      // main adds 4 dresses locally (ids 1000-1003)
      for(let i=0;i<4;i++) S.dresses.push({id:S.nextId++,name:'MAIN '+i});
      const base=1000;  // devices B and C started from the same old copy -> same ids
      const mk=(dev,n,tag)=>Array.from({length:n},(_,i)=>({id:base+i,name:tag+' '+i,_on:null}));
      let seq=0; const op=(dev,o)=>Object.assign({id:'op'+(seq++),k:'rent',ts:Date.now()+seq,dev},o);
      const ops=[ op('B',{dresses:mk('B',3,'B')}), op('C',{dresses:mk('C',5,'C')}),
        op('B',{dresses:[{id:1001,name:'B 1 EDITED',_on:1}]}),                      // edit of B's own dress 1001
        op('C',{rentals:[{id:2000,created:111,dressId:1004,ex:[{id:1002,name:'C 2'}],cname:'زبونة C',st:'booked',pick:'2026-12-01',ret:'2026-12-02',price:100,pays:[]}]}),
        op('C',{rentals:[{id:2000,created:111,dressId:1004,ex:[{id:1002,name:'C 2'}],cname:'زبونة C (معدّلة)',st:'booked',pick:'2026-12-01',ret:'2026-12-03',price:120,pays:[]}]}),
        op('B',{rentals:[{id:2000,created:222,dressId:1000,cname:'زبونة B',st:'booked',pick:'2026-12-05',ret:'2026-12-06',price:80,pays:[]}]}) ];
      ops.forEach(applyOp); const dup=ops[0]; applyOp(dup);  // same op twice -> ignored
      const D=n=>S.dresses.find(d=>d.name===n), byId=id=>(S.dresses.find(d=>d.id===id)||{}).name;
      const rc=S.rentals.find(r=>r.created===111), rb=S.rentals.find(r=>r.created===222);
      return { total:S.dresses.length, uniqIds:new Set(S.dresses.map(d=>d.id)).size, mainKept:[0,1,2,3].every(i=>D('MAIN '+i)),
        bEdit:!!D('B 1 EDITED')&&!D('B 1'), rentals:S.rentals.length, cName:rc&&rc.cname, cDress:rc&&byId(rc.dressId), cEx:rc&&byId(rc.ex[0].id), bDress:rb&&byId(rb.dressId) } }""")
    for k,v in r.items(): print(k, v)
    print('errors', errs); b.close()
