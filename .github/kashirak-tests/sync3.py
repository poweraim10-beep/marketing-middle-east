# 3 أجهزة بحساب واحد: كل عملية (بيع، صنف جديد، دين سابق، زبون، مورد) من أي جهاز لازم توصل كاملة وبالضبط مرة وحدة لكل الأجهزة، ومن غير رسالة نجاح كاذبة. سيرفر وهمي بنفس قواعد السيرفر
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import subprocess,time,json,urllib.parse as up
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
CLICK="([a,d])=>{ const b=document.createElement('button'); b.dataset.act=a; Object.entries(d||{}).forEach(([k,v])=>b.dataset[k]=String(v)); b.hidden=true; document.body.appendChild(b); b.click(); b.remove() }"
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
    A.evaluate("async()=>{ closeSheet(); save(); await cloudPush() }")
    Bp=mkdev('B','Mozilla/5.0 (iPhone; CPU iPhone OS 17_0) Mobile'); Cp=mkdev('C','Mozilla/5.0 (Linux; Android 14) Mobile Chrome/120')
    for pg in (Bp,Cp): pg.evaluate("async()=>{ await cloudPull(true); closeSheet(); LICREADY=false }")
    DEV={'A':A,'B':Bp,'C':Cp}
    for k,pg in DEV.items(): pg.evaluate("()=>{ window.__t=[]; const _t=toast; toast=function(x){ window.__t.push(String(x)); return _t.apply(this,arguments) } }")
    def sync(n=3):
        for _ in range(n):
            for k,pg in DEV.items():
                pg.evaluate("async()=>{ try{ if(isSeller2()) await opSend(); await cloudPull(); for(let i=0;i<30&&CLS.busy;i++) await new Promise(r=>setTimeout(r,100)); if(isMain()) await cloudPush() }catch(e){} }")
    SIG="""()=>{ const bal=c=>c.ledger.reduce((a,e)=>a+e.amt,0); return JSON.stringify({sales:S.sales.map(s=>[s.total,s.custId||0]).sort(),items:S.items.map(i=>i.name).sort(),cust:S.customers.map(c=>[c.name,Math.round(bal(c)*100)/100]).sort(),sup:S.suppliers.map(c=>[c.name,Math.round(bal(c)*100)/100]).sort()}) }"""
    def same(label):
        sync(); sg=[DEV[k].evaluate(SIG) for k in 'ABC']
        ok(label+': الأجهزة الثلاثة نفس البيانات بالضبط', len(set(sg))==1, None if len(set(sg))==1 else [x[:200] for x in sg]); return sg[0]
    def count(pg,expr): return pg.evaluate(expr)
    for who in ('B','C','A'):
        pg=DEV[who]; tag=who
        pg.evaluate("()=>{ window.__t=[] }")
        # 1) بيع
        n0=count(A,"()=>S.sales.length")
        pg.evaluate("()=>{ closeSheet(); addToCart(S.items[0].id) }"); pg.evaluate(CLICK,['checkout',{}]); pg.wait_for_timeout(800)
        same('بيع من '+tag); ok('بيع من '+tag+': انضافت فاتورة وحدة بس عند الكل', all(DEV[k].evaluate("()=>S.sales.length")==n0+1 for k in 'ABC'), [DEV[k].evaluate("()=>S.sales.length") for k in 'ABC'])
        # 2) صنف جديد
        pg.evaluate("([t])=>{ closeSheet(); A.editItem({id:0}); setTimeout(()=>{},0) }",[tag]); pg.wait_for_timeout(300)
        pg.evaluate("([t])=>{ const s=(id,v)=>{ const e=document.querySelector('#'+id); if(e) e.value=v }; s('fName','صنف '+t); s('fPrice','9'); s('fCost','5'); s('fQty','4') }",[tag]); pg.evaluate(CLICK,['saveItem',{}]); pg.wait_for_timeout(800)
        same('صنف جديد من '+tag); ok('صنف من '+tag+': موجود مرة وحدة عند الكل', all(DEV[k].evaluate("([t])=>S.items.filter(i=>i.name==='صنف '+t).length",[tag])==1 for k in 'ABC'))
        # 3) زبون جديد + دين سابق
        pg.evaluate("([t])=>{ closeSheet(); A.addParty({kind:'customers'}) }",[tag]); pg.wait_for_timeout(300); pg.evaluate("([t])=>{ document.querySelector('#cName').value='زبون '+t }",[tag]); pg.evaluate(CLICK,['saveParty',{'kind':'customers'}]); pg.wait_for_timeout(2500)
        same('زبون جديد من '+tag); ok('زبون من '+tag+': موجود مرة وحدة عند الكل', all(DEV[k].evaluate("([t])=>S.customers.filter(i=>i.name==='زبون '+t).length",[tag])==1 for k in 'ABC'), [DEV[k].evaluate("([t])=>S.customers.filter(i=>i.name==='زبون '+t).length",[tag]) for k in 'ABC'])
        cid=pg.evaluate("([t])=>{ const c=S.customers.find(i=>i.name==='زبون '+t); return c?c.id:0 }",[tag])
        if cid:
            pg.evaluate("([id])=>{ closeSheet(); A.party({kind:'customers',id}) }",[cid]); pg.wait_for_timeout(300); pg.evaluate("()=>{ document.querySelector('#oldAmt').value='25' }"); pg.evaluate(CLICK,['addOldDebt',{'kind':'customers','id':cid}]); pg.wait_for_timeout(1500)
            same('دين سابق من '+tag); ok('دين سابق من '+tag+': 25 مرة وحدة عند الكل', all(DEV[k].evaluate("([t])=>{ const c=S.customers.find(i=>i.name==='زبون '+t); return c&&c.ledger.reduce((a,e)=>a+e.amt,0) }",[tag])==25 for k in 'ABC'), [DEV[k].evaluate("([t])=>{ const c=S.customers.find(i=>i.name==='زبون '+t); return c&&c.ledger.reduce((a,e)=>a+e.amt,0) }",[tag]) for k in 'ABC'])
        # 4) مورد جديد
        pg.evaluate("([t])=>{ closeSheet(); A.addParty({kind:'suppliers'}) }",[tag]); pg.wait_for_timeout(300); pg.evaluate("([t])=>{ document.querySelector('#cName').value='مورد '+t }",[tag]); pg.evaluate(CLICK,['saveParty',{'kind':'suppliers'}]); pg.wait_for_timeout(2500)
        same('مورد جديد من '+tag); ok('مورد من '+tag+': موجود مرة وحدة عند الكل', all(DEV[k].evaluate("([t])=>S.suppliers.filter(i=>i.name==='مورد '+t).length",[tag])==1 for k in 'ABC'), [DEV[k].evaluate("([t])=>S.suppliers.filter(i=>i.name==='مورد '+t).length",[tag]) for k in 'ABC'])
        print('toasts',who,pg.evaluate("()=>window.__t"))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
