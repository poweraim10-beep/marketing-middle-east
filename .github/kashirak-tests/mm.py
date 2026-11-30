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
    for pg in (Bp,Cp): pg.evaluate("async()=>{ await cloudPull(true); closeSheet(); LICREADY=false }")
    sync=lambda: (A.evaluate("async()=>{ await cloudPull(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }"), [pg.evaluate("async()=>{ await cloudPull() }") for pg in (Bp,Cp)])
    # 1) بنفس اللحظة: الجوال بيضيف فستان، واللابتوب بيضيف فستان (نفس الرقم)
    Bp.evaluate("async()=>{ A.dressEdit({id:0}); $('#dfName').value='فستان من الجوال'; await A.dressSave({id:0}); await opSend() }")
    A.evaluate("async()=>{ A.dressEdit({id:0}); $('#dfName').value='فستان من اللابتوب'; await A.dressSave({id:0}) }")
    sync(); sync()
    ids=A.evaluate("()=>[S.dresses.find(d=>d.name==='فستان من اللابتوب').id, S.dresses.find(d=>d.name==='فستان من الجوال').id]")
    print('ids laptop/phone dress:', ids, 'map', A.evaluate("()=>JSON.stringify(S._idm)"))
    # 2) الجوال بيحجز «فستان من اللابتوب»
    book=lambda pg,dn,cn: pg.evaluate("async([dn,cn])=>{ const d=S.dresses.find(x=>x.name===dn); A.go({tab:'sell'}); A.rpkOpen({}); A.rpkTap({id:d.id}); $('#rfName').value=cn; $('#rfPhone').value='0599111222'; $('#rfPrice').value='100'; const t=ymd(Date.now()+40*DAY+12*36e5); $('#rfPick').value=t; $('#rfRet').value=ymd(Date.now()+41*DAY+12*36e5); await A.rentSave({id:0}); closeSheet(); await opSend(); const r=S.rentals.find(r=>r.cname===cn); return r?rDlist(r).map(x=>x.name):null }",[dn,cn])
    loc=book(Bp,'فستان من اللابتوب','زبونة الحجز')
    sync(); sync()
    res=[pg.evaluate("()=>{ const r=S.rentals.find(r=>r.cname==='زبونة الحجز'); return r?rDlist(r).map(x=>x.name):null }") for pg in (A,Bp,Cp)]
    ok('phone booked «فستان من اللابتوب» → every device shows the same dress', loc==['فستان من اللابتوب'] and all(x==['فستان من اللابتوب'] for x in res), (loc,res))
    # 3) اللابتوب صار جهاز عادي (الجوال ماسك الدور) وبيحجز فستانين بنفس الوصل
    SV['offline'].add('A'); SV['devs']['A']['last']=now()-200000
    Bp.evaluate("async()=>{ A.dressEdit({id:0}); $('#dfName').value='تشغيل'; await A.dressSave({id:0}); await opSend(); autoHubMaybe.t=0; await cloudPull() }"); Bp.wait_for_timeout(5500)
    Bp.evaluate("async()=>{ for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    SV['offline'].discard('A'); A.evaluate("async()=>{ await cloudPull(); await cloudPull() }"); A.wait_for_timeout(800)
    ok('phone holds the role, laptop follows', SV['main']=='B' and not A.evaluate("()=>isMain()"), SV['main'])
    two=A.evaluate("()=>S.dresses.filter(d=>!S.rentals.some(r=>r.st!=='cancel'&&rHas(r,d.id))).slice(0,2).map(d=>d.name)")
    r=A.evaluate("""async([n1,n2])=>{ const d1=S.dresses.find(x=>x.name===n1), d2=S.dresses.find(x=>x.name===n2); const r={id:S.nextId++,no:777,dressId:d1.id,ex:[{id:d2.id,name:d2.name,who:'',price:0}],dname:d1.name+' + '+d2.name,cname:'حجز فستانين',cphone:'0597',event:ymd(Date.now()+50*DAY+12*36e5),pick:ymd(Date.now()+49*DAY+12*36e5),ret:ymd(Date.now()+51*DAY+12*36e5),price:300,ins:0,pays:[],st:'booked',created:Date.now()};
       const b4r=new Map(S.rentals.map(x=>[x.id,JSON.stringify(x)])); S.rentals.push(r); opQueue({id:opId(),k:'rent',ts:Date.now(),rentals:[JSON.parse(JSON.stringify(r))],dresses:[]}); await opSend(); return rDlist(r).map(x=>x.name) }""",two)
    Bp.evaluate("async()=>{ await cloudPull(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); await cloudPush() }")
    for pg in (A,Cp): pg.evaluate("async()=>{ await cloudPull() }")
    res=[pg.evaluate("()=>{ const r=S.rentals.find(r=>r.cname==='حجز فستانين'); return r?rDlist(r).map(x=>x.name):null }") for pg in (A,Bp,Cp)]
    ok('laptop 2-dress booking: same two dresses on all devices', all(x==two for x in res), (two,res))
    # 4) ما في حجز بيتغيّر لحاله: كل الحجوزات نفس الفساتين على الأجهزة الثلاثة
    sig=[pg.evaluate("()=>JSON.stringify(S.rentals.filter(r=>r.st!=='cancel').map(r=>[r.cname,rDlist(r).map(x=>x.name)]).sort())") for pg in (A,Bp,Cp)]
    ok('all bookings identical on all 3 devices', len(set(sig))==1, [len(x) for x in sig])
    print('errors', errs); print('PASS' if all(c for _,c,_ in R) else 'FAIL'); b.close()
