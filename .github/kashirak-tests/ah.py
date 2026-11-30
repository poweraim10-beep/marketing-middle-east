# كل الأجهزة أساسية: 3 أجهزة منفصلة (كل واحد تخزينه لحاله) + سيرفر وهمي بنفس قواعد السيرفر الحقيقي
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import subprocess,time,json,urllib.parse as up
subprocess.Popen('cd /home/claude/marketing-middle-east && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &',shell=True); time.sleep(1)
now=lambda:int(time.time()*1000)
SV={'ver':0,'data':None,'main':'A','devs':{},'ops':[],'dirty':'','blobs':{},'offline':set(),'mains':[]}
def pub(): return {'mainSeen':SV['devs'].get(SV['main'],{}).get('last',0),'now':now(),'multi':True,'sellers':[],'restored':0,'id':'shop1','acct':1,'owner':'o','phone':'0599','name':'محل','main':SV['main'],'version':SV['ver'],'updated':now(),'size':1,'haspass':True}
def seen(d):
    if d: SV['devs'].setdefault(d,{})['last']=now()
def handler(dev):
    def h(route,req):
        if dev in SV['offline']: return route.abort()
        u=up.urlparse(req.url); path=u.path.split('/kashirak-api/',1)[1] if '/kashirak-api/' in u.path else ''; q=dict(up.parse_qsl(u.query)); m=req.method
        body={}
        try: body=json.loads(req.post_data or '{}')
        except: pass
        def J(o,st=200): return route.fulfill(status=st,content_type='application/json',body=json.dumps(o))
        if path=='state' and m=='GET':
            d=q.get('device',''); seen(d)
            if d==SV['main'] and q.get('dirty') in ('0','1'): SV['dirty']=d if q['dirty']=='1' else ''
            out={'shop':pub()}; have=int(q.get('have','-1'))
            if SV['ver']>have and SV['ver']>0: out['data']=SV['data']
            if SV['ops']: out['ops']=[json.loads(x) for x in SV['ops']]
            return J(out)
        if path=='state' and m=='PUT':
            d=body.get('device')
            if int(body.get('base',-9))!=SV['ver']: return J({'error':'stale','code':'stale','shop':pub()},409)
            if d!=SV['main']: return J({'error':'stale','code':'stale'},409)
            SV['data']=body['data']; SV['ver']+=1
            try:
                import gzip,base64 as B64
                dd=body['data']; t=dd[2:] if dd.startswith('p:') else gzip.decompress(B64.b64decode(dd[2:])).decode()
                o=json.loads(t); print('PUT',d,SV['ver'],'dresses',len(o.get('dresses') or []),'rentals',len(o.get('rentals') or []),'items',len(o.get('items') or []),flush=True)
            except Exception as e: print('PUTERR',e)
            seen(d); SV['dirty']=''
            done=set(body.get('done') or []); SV['ops']=[x for x in SV['ops'] if json.loads(x)['id'] not in done]
            return J({'version':SV['ver'],'updated':now()})
        if path=='ops' and m=='POST':
            have={json.loads(x)['id'] for x in SV['ops']}; sk=[]
            for o in body.get('ops',[]):
                if o.get('k') not in ['sale','pay','exp','item','rent','chg','rec']: sk.append(o['id']); continue
                if o['id'] not in have: SV['ops'].append(json.dumps(o))
            return J({'ok':True,'n':len(body.get('ops',[])),'skipped':sk})
        if path=='main' and m=='POST':
            d=body.get('device'); away=now()-SV['devs'].get(SV['main'],{}).get('last',0); dirty=SV['dirty']==SV['main']
            if SV['main']!=d and not body.get('force'):
                if body.get('auto'):
                    if away<(600000 if dirty else 90000): return J({'error':'here','code':'main_here'},409)
                elif dirty: return J({'error':'dirty','code':'main_dirty'},409)
            SV['main']=d; SV['mains'].append(d); seen(d); return J({'shop':pub()})
        if path=='blobs': return J({'ids':list(SV['blobs'])})
        if path.startswith('blob/'):
            k=up.unquote(path[5:])
            if m=='PUT': SV['blobs'][k]=body.get('data'); return J({'ok':True})
            return J({'data':SV['blobs'][k]}) if k in SV['blobs'] else J({'error':'nf'},404)
        return J({'ok':True})
    return h
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    P={}; errs=[]
    def mkdev(d,ua):
        ctx=b.new_context(user_agent=ua); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(d+': '+str(e))); pg.on('dialog',lambda x:x.accept())
        pg.route('**/kashirak-api/**',handler(d))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED)
        pg.evaluate("([d])=>{ localStorage.setItem('kashirak-api','https://academy.marketingmiddleeast.com/kashirak-api'); localStorage.setItem(DEVKEY,JSON.stringify({id:d,ts:1,seen:1})); localStorage.setItem(CKEY,JSON.stringify({token:'t',main:'A',phone:'0599',multi:true,sellers:[],ver:0})) }",[d])
        pg.reload(); pg.wait_for_timeout(1500); pg.evaluate("()=>{ closeSheet(); LICREADY=false; expMayKeep=()=>true; licCheckStored=async()=>{}; }"); P[d]=pg; return pg
    A=mkdev('A','Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120')
    A.evaluate("async()=>{ "+RENT2+" closeSheet(); S.customers.push({id:S.nextId++,name:'أبو أحمد',phone:'0591',ledger:[{ts:Date.now()-5e6,amt:50,note:'دين قديم'}]}); save(); await cloudPush() }")
    ok('laptop pushed first copy', SV['ver']>=1, SV['ver'])
    Bp=mkdev('B','Mozilla/5.0 (iPhone; CPU iPhone OS 17_0) Mobile'); Cp=mkdev('C','Mozilla/5.0 (Linux; Android 14) Mobile Chrome/120')
    for pg in (Bp,Cp): pg.evaluate("async()=>{ await cloudPull(true); closeSheet(); LICREADY=false }")
    n0=A.evaluate("()=>S.dresses.length")
    ok('phones got the shop', Bp.evaluate("()=>S.dresses.length")==n0==Cp.evaluate("()=>S.dresses.length"), n0)
    # ---- الابتوب بيتسكّر
    SV['offline'].add('A'); SV['devs']['A']['last']=now()-200000
    # ---- الآيفون بيضيف فستان
    r=Bp.evaluate("async()=>{ A.dressEdit({id:0}); document.querySelector('#dfName').value='فستان من الآيفون'; await A.dressSave({id:0}); await opSend(); return OPQ.length }")
    ok('iPhone queued the dress', r>=1, r)
    Bp.evaluate("async()=>{ autoHubMaybe.t=0; await cloudPull(); }"); Bp.wait_for_timeout(5500)
    ok('iPhone took the role by itself (laptop closed)', SV['main']=='B' and Bp.evaluate("()=>isMain()"), SV['main'])
    Bp.evaluate("async()=>{ for(let i=0;i<20&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    Cp.evaluate("async()=>{ await cloudPull(); await cloudPull(); }")
    if 0: print('DBG', SV['ver'], len(SV['ops']), Bp.evaluate("()=>[S.dresses.length, S.dresses.map(d=>d.name).slice(-2), CL.ver, isMain(), CLS.state, CLS.err]"), Cp.evaluate("()=>[S.dresses.length, CL.ver, CL.main, BASE&&JSON.parse(BASE).dresses.length, OPQ.length, SRVOPS.length, CLS.state, CLS.err]"))
    ok('Android sees the iPhone dress without the laptop', Cp.evaluate("()=>S.dresses.some(d=>d.name==='فستان من الآيفون')"))
    # ---- الأندرويد بيعمل حجز، والآيفون (هلأ ماسك الدور) بيضيفه
    r=Cp.evaluate("async()=>{ const pick=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); A.go({tab:'sell'}); A.rpkOpen({}); A.rpkTap({id:pick.id}); document.querySelector('#rfName').value='زبونة الأندرويد'; document.querySelector('#rfPhone').value='0599888777'; document.querySelector('#rfPrice').value='90'; await A.rentSave({id:0}); closeSheet(); await opSend(); return OPQ.length }")
    Bp.evaluate("async()=>{ await cloudPull(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    ok('iPhone (holding role) received the Android booking', Bp.evaluate("()=>S.rentals.some(r=>r.cname==='زبونة الأندرويد')"))
    Cp.evaluate("async()=>{ await cloudPull(); }")
    ok('Android: booking still there after sync, no duplicate', Cp.evaluate("()=>S.rentals.filter(r=>r.cname==='زبونة الأندرويد').length")==1)
    ok('role did not jump to Android (iPhone is active)', SV['main']=='B', SV['mains'])
    # ---- الابتوب كان عليه شغل بدون نت قبل ما يتسكّر، وهلأ رجع
    a0=A.evaluate("""async()=>{ const it=S.items[0], q0=it.qty;
        const l=lineOf(it,it.unit,2), T=r2(l.price*l.count); opSale({id:opId(),k:'sale',ts:Date.now(),who:'المالك',lines:[l],disc:0,promo:0,fee:0,total:T,cost:r2((it.cost||0)*2),pays:{cash:0,app:0,debt:T},dName:'زبون الابتوب',dPhone:'0597'});
        const ab=S.customers.find(x=>x.name==='أبو أحمد'); ab.ledger.push({ts:Date.now(),amt:-20,note:'دفعة نقدية'});
        S.expenses.push({id:S.nextId++,ts:Date.now(),name:'كهربا',amt:15,per:'day'});
        S.items[1].price=S.items[1].price+1; S.items.push({id:S.nextId++,name:'صنف جديد من الابتوب',price:7,cost:5,qty:12,unit:'حبة',barcode:''});
        S.dresses.push({id:S.nextId++,name:'فستان من الابتوب',price:200,ins:0,img:'',code:'',size:'',color:'',note:''});
        save(); closeSheet(); return {q0, q1:it.qty, sales:S.sales.length, p1:S.items[1].price, i0:it.id, i1:S.items[1].id} }""")
    ok('laptop offline sale recorded locally', a0['q1']<a0['q0'], a0)
    SV['offline'].discard('A')
    A.evaluate("async()=>{ await cloudPull(); }"); A.wait_for_timeout(1500)
    ok('no false warning on laptop return (only normal work)', not A.evaluate("()=>!!document.querySelector('#sheet.open')"), A.evaluate("()=>{const t=document.querySelector('#sheet.open'); return t?t.textContent.slice(0,200):''}"))
    ok('laptop became a normal device (not holding role)', not A.evaluate("()=>isMain()"))
    ok('laptop queued its offline work as ops', A.evaluate("()=>OPQ.length")>=4, A.evaluate("()=>OPQ.map(o=>o.k+(o.t?':'+o.t:'')).join(',')"))
    A.evaluate("async()=>{ await opSend() }")
    Bp.evaluate("async()=>{ await cloudPull(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    st=Bp.evaluate("""([a])=>{ const it=S.items.find(x=>x.id===a.i0); const zc=S.customers.find(x=>x.name==='زبون الابتوب'); const ab=S.customers.find(x=>x.name==='أبو أحمد');
       return { qty:it.qty, sale:S.sales.some(s=>s.custId&&zc&&s.custId===zc.id), zdebt:zc?balance(zc):null, abBal:balance(ab), exp:S.expenses.filter(e=>e.name==='كهربا').length,
         price:S.items.find(x=>x.id===a.i1).price, newItem:S.items.filter(x=>x.name==='صنف جديد من الابتوب').map(x=>x.qty), dress:S.dresses.filter(d=>d.name==='فستان من الابتوب').length,
         iph:S.dresses.filter(d=>d.name==='فستان من الآيفون').length, and:S.rentals.filter(r=>r.cname==='زبونة الأندرويد').length, ids:new Set(S.dresses.map(d=>d.id)).size===S.dresses.length } }""",[a0])
    print(st)
    ok('laptop sale arrived, stock deducted once', st['sale'] and st['qty']==a0['q1'], (st['qty'],a0['q1']))
    ok('laptop customer debt + old customer payment', st['zdebt'] and st['zdebt']>0 and st['abBal']==30, (st['zdebt'],st['abBal']))
    ok('laptop expense, price edit, new item (qty 12)', st['exp']==1 and st['price']==a0['p1'] and st['newItem']==[12], st)
    ok('laptop dress + iPhone dress + Android booking all kept once', st['dress']==1 and st['iph']==1 and st['and']==1 and st['ids'])
    A.evaluate("async()=>{ await cloudPull(); await cloudPull() }"); Cp.evaluate("async()=>{ await cloudPull() }")
    same=[pg.evaluate("()=>[S.dresses.length,S.rentals.length,S.sales.length,S.customers.length,S.expenses.length,S.items.length].join('/')") for pg in (A,Bp,Cp)]
    ok('all 3 devices show identical counts', len(set(same))==1, same)
    # ---- الآيفون بيتسكّر، والأندرويد بيكمّل لحاله
    SV['offline'].add('B'); SV['devs']['B']['last']=now()-200000
    Cp.evaluate("async()=>{ A.dressEdit({id:0}); document.querySelector('#dfName').value='فستان أندرويد 2'; await A.dressSave({id:0}); await opSend(); autoHubMaybe.t=0; await cloudPull() }"); Cp.wait_for_timeout(5500)
    ok('an open device (laptop or Android) took the role when iPhone closed', SV['main'] in ('A','C'), SV['mains'])
    Cp.evaluate("async()=>{ for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }"); A.evaluate("async()=>{ await cloudPull() }")
    ok('laptop sees Android dress', A.evaluate("()=>S.dresses.some(d=>d.name==='فستان أندرويد 2')"))
    SV['offline'].discard('B'); Bp.evaluate("async()=>{ await cloudPull(); await cloudPull() }"); Bp.wait_for_timeout(800)
    ok('iPhone back: follows, nothing lost, no dup', Bp.evaluate("()=>[S.dresses.filter(d=>d.name==='فستان أندرويد 2').length, S.dresses.filter(d=>d.name==='فستان من الابتوب').length, isMain()]")==[1,1,False])
    # ---- الجهاز الماسك بيتسكّر وعليه تعديل إعدادات + بيعة
    X={'A':A,'C':Cp}[SV['main']]; xid=SV['main']; Y=Cp if xid=='A' else A
    X.evaluate("()=>{ const it=S.items[2], l=lineOf(it,it.unit,1); opSale({id:opId(),k:'sale',ts:Date.now(),who:'المالك',lines:[l],disc:0,promo:0,fee:0,total:l.price,cost:it.cost||0,pays:{cash:l.price,app:0,debt:0},dName:''}); S.maxDisc=33; save() }")
    SV['offline'].add(xid); SV['devs'][xid]['last']=now()-200000
    nS=Y.evaluate("()=>S.sales.length")
    Y.evaluate("async()=>{ A.dressEdit({id:0}); document.querySelector('#dfName').value='فستان 3'; await A.dressSave({id:0}); await opSend(); autoHubMaybe.t=0; await cloudPull() }"); Y.wait_for_timeout(5500)
    Y.evaluate("async()=>{ for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    SV['offline'].discard(xid); X.evaluate("async()=>{ await cloudPull() }"); X.wait_for_timeout(1500)
    sh=X.evaluate("()=>{ const t=document.querySelector('#sheet.open'); return t?t.textContent:'' }")
    ok('returning device: warns that settings did not move + offers copy', 'إعدادات' in sh and 'تنزيل نسخة' in sh, sh[:120])
    X.evaluate("async()=>{ closeSheet(); await opSend() }"); Y.evaluate("async()=>{ await cloudPull(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    ok('its offline sale still arrived', Y.evaluate("()=>S.sales.length")==nS+1, (nS, Y.evaluate("()=>S.sales.length")))
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) else 'FAIL'); b.close()
