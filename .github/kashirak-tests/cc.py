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
    A.evaluate("async()=>{ "+RENT2+" closeSheet(); save(); await cloudPush() }")
    Bp=mkdev('B','Mozilla/5.0 (iPhone; CPU iPhone OS 17_0) Mobile'); Cp=mkdev('C','Mozilla/5.0 (Linux; Android 14) Mobile Chrome/120')
    for pg in (Bp,Cp): pg.evaluate("async()=>{ await cloudPull(true); closeSheet(); LICREADY=false; A.go({tab:'sell'}) }")
    # الجوالين فاتحين شاشة الحجز بنفس الوقت، كل واحد مع زبونة
    for pg,nm in ((Bp,'زبونة الآيفون'),(Cp,'زبونة الأندرويد')):
        pg.fill('#rfName',nm); pg.fill('#rfPhone','0599'+str(len(nm)*111111))
    print('C form before:', Cp.evaluate("()=>[tab, document.querySelector('#rfName')&&document.querySelector('#rfName').value, !!document.querySelector('#sheet.open')]"))
    # الآيفون بيخلّص أول
    r=Bp.evaluate("async()=>{ const pick=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); A.rpkOpen({}); A.rpkTap({id:pick.id}); document.querySelector('#rfName').value='زبونة الآيفون'; document.querySelector('#rfPrice').value='90'; await A.rentSave({id:0}); closeSheet(); await opSend(); return [OPQ.length, S.rentals.filter(r=>r.cname==='زبونة الآيفون').length] }")
    ok('iPhone saved booking locally + queued', r[1]==1, r)
    A.evaluate("async()=>{ await cloudPull(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    ok('laptop got iPhone booking', A.evaluate("()=>S.rentals.some(r=>r.cname==='زبونة الآيفون')"))
    # الأندرويد لسا بنص الحجز، وبتوصله نسخة جديدة
    Cp.evaluate("async()=>{ await cloudPull() }"); Cp.wait_for_timeout(300)
    st=Cp.evaluate("()=>[tab, document.querySelector('#rfName')&&document.querySelector('#rfName').value, !!document.querySelector('#sheet.open'), document.querySelector('#sheet.open')?document.querySelector('#sheet.open').innerText.slice(0,150):'']")
    print('C form after sync:', st)
    ok('Android: what she typed is still in the form after sync', st[1]=='زبونة الأندرويد', st)
    r=Cp.evaluate("async()=>{ const pick=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); A.rpkOpen({}); A.rpkTap({id:pick.id}); if(!document.querySelector('#rfName').value) document.querySelector('#rfName').value='زبونة الأندرويد'; document.querySelector('#rfPrice').value='80'; await A.rentSave({id:0}); closeSheet(); await opSend(); return S.rentals.filter(r=>r.cname==='زبونة الأندرويد').length }")
    ok('Android saved her booking', r==1, r)
    A.evaluate("async()=>{ await cloudPull(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    for pg in (Bp,Cp): pg.evaluate("async()=>{ await cloudPull() }")
    c=[pg.evaluate("()=>[S.rentals.filter(r=>r.cname==='زبونة الآيفون').length,S.rentals.filter(r=>r.cname==='زبونة الأندرويد').length]") for pg in (A,Bp,Cp)]
    ok('both bookings on all 3 devices, once each', all(x==[1,1] for x in c), c)
    # ---- الابتوب مسكّر: الآيفون ماسك الدور، والجوالين بيحجزوا بنفس الوقت
    SV['offline'].add('A'); SV['devs']['A']['last']=now()-200000
    Bp.evaluate("async()=>{ autoHubMaybe.t=0; A.dressEdit({id:0}); document.querySelector('#dfName').value='فستان تشغيل'; await A.dressSave({id:0}); await opSend(); await cloudPull() }"); Bp.wait_for_timeout(5500)
    Bp.evaluate("async()=>{ for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    ok('iPhone holds the role (laptop closed)', SV['main']=='B', SV['main'])
    Cp.evaluate("async()=>{ await cloudPull() }")
    for pg,nm in ((Bp,'زبونة 2 آيفون'),(Cp,'زبونة 2 أندرويد')):
        pg.evaluate("()=>{ closeSheet(); A.go({tab:'sell'}) }"); pg.fill('#rfName',nm); pg.fill('#rfPhone','0597000'+str(len(nm)))
    r=Cp.evaluate("async()=>{ const pick=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); A.rpkOpen({}); A.rpkTap({id:pick.id}); document.querySelector('#rfPrice').value='70'; await A.rentSave({id:0}); closeSheet(); await opSend(); return S.rentals.filter(r=>r.cname==='زبونة 2 أندرويد').length }")
    ok('Android (2) saved', r==1, r)
    Bp.evaluate("async()=>{ await cloudPull() }"); Bp.wait_for_timeout(300)
    st=Bp.evaluate("()=>[document.querySelector('#rfName')&&document.querySelector('#rfName').value, S.rentals.some(r=>r.cname==='زبونة 2 أندرويد')]")
    ok('iPhone (holding role, typing): got Android booking AND kept its typing', st==['زبونة 2 آيفون',True], st)
    r=Bp.evaluate("async()=>{ const pick=S.dresses.find(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))); A.rpkOpen({}); A.rpkTap({id:pick.id}); document.querySelector('#rfPrice').value='60'; await A.rentSave({id:0}); closeSheet(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush(); return S.rentals.filter(r=>r.cname==='زبونة 2 آيفون').length }")
    ok('iPhone (2) saved', r==1, r)
    Cp.evaluate("async()=>{ await cloudPull() }")
    c=[pg.evaluate("()=>[S.rentals.filter(r=>r.cname==='زبونة 2 آيفون').length,S.rentals.filter(r=>r.cname==='زبونة 2 أندرويد').length]") for pg in (Bp,Cp)]
    ok('both phones show both bookings once', all(x==[1,1] for x in c), c)
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) else 'FAIL'); b.close()
