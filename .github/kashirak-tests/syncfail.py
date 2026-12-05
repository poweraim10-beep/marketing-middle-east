# لما يفشل التسجيل: الجهاز ما بيقول «تم» كذب. بدون نت بيبين «بانتظار الرفع» وبعدين بيوصل مرة وحدة، والأساسي لو رفض تحويل الدور ما بينعمل شي ولا بتطلع رسالة نجاح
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
            if d==SV['main'] and q.get('dirty') in ('0','1') and not SV.get('pin'): SV['dirty']=d if q['dirty']=='1' else ''  # pin: الاختبار بيثبّت حالة «عنده شغل» عشان تقرير الجهاز الدوري ما يمسحها بنص الاختبار (سباق توقيت على البوابة)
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
            seen(d)
            if not SV.get('pin'): SV['dirty']=''  # pin: رفع الأساسي الدوري ما بيمسح حالة «عنده شغل» اللي ثبّتها الاختبار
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
    # 1) جهاز بدون نت: بيع ودين سابق بيتحفظوا على الجهاز، والمؤشر بيقول «بدون نت»، وما بيوصلوا للباقي، وبعدين بيوصلوا مرة وحدة
    SV['offline'].add('B'); Bp.evaluate("()=>{ Object.defineProperty(navigator,'onLine',{get:()=>false,configurable:true}); closeSheet(); addToCart(S.items[1].id) }"); Bp.evaluate(CLICK,['checkout',{}]); Bp.wait_for_timeout(800)
    cid=Bp.evaluate("()=>{ closeSheet(); const c=S.customers[0]; return c.id }")
    Bp.evaluate("([id])=>{ A.party({kind:'customers',id}) }",[cid]); Bp.wait_for_timeout(300); Bp.evaluate("()=>{ document.querySelector('#oldAmt').value='13' }"); Bp.evaluate(CLICK,['addOldDebt',{'kind':'customers','id':cid}]); Bp.wait_for_timeout(1000)
    st=Bp.evaluate("()=>({ind:document.querySelector('#cloudBtn')&&document.querySelector('#cloudBtn').dataset.st,pend:OPQ.filter(o=>!o.sent).length,sales:S.sales.length})")
    ok('بدون نت: المؤشر بيقول «بدون نت» والعمليات محفوظة بالطابور (مش ضايعة)', st['ind']=='off' and st['pend']>=2, st)
    sA=A.evaluate("()=>S.sales.length"); sync(2); ok('بدون نت: الأجهزة الثانية ما شافت العمليات (ما انكذب عليها)', A.evaluate("()=>S.sales.length")==sA and Cp.evaluate("()=>S.sales.length")==sA)
    SV['offline'].discard('B'); Bp.evaluate("()=>{ Object.defineProperty(navigator,'onLine',{get:()=>true,configurable:true}) }")
    same('رجع النت'); sg=[DEV[k].evaluate("([id])=>{ const c=S.customers.find(x=>x.id===id); return [S.sales.length, c.ledger.filter(e=>e.note==='دين سابق').reduce((a,e)=>a+e.amt,0)] }",[cid]) for k in 'ABC']
    ok('رجع النت: وصلت مرة وحدة للكل (فاتورة + دين 13)', len({json.dumps(x) for x in sg})==1 and sg[0][0]==sA+1 and sg[0][1]==13, sg)
    ok('رجع النت: ما ضل شي بالطابور', Bp.evaluate("()=>OPQ.filter(o=>!o.sent).length")==0)
    # 2) الأساسي (A) عنده شغل غير مرفوع ونشط، والجوال بيضيف زبون ويرفض يحوّل الدور بالقوة
    for pg in (A,Bp,Cp): pg.remove_listener('dialog',pg.listeners('dialog')[0]) if hasattr(pg,'listeners') else None
    Bp.on('dialog',lambda d:d.dismiss())
    sync(); mainNow=SV['main']; DEV_main=DEV[mainNow]; other=[k for k in 'ABC' if k!=mainNow][0]
    SV['pin']=True; SV['dirty']=mainNow; SV['devs'].setdefault(mainNow,{})['last']=now()
    po=DEV[other]; po.evaluate("()=>{ window.confirm=()=>false }")  # الجهاز اللي بيجرّب بيرفض سؤال «كمّل بالقوة» (مهما كان ترتيب الأجهزة)
    n0=po.evaluate("()=>S.suppliers.length"); po.evaluate("()=>{ window.__t=[]; closeSheet(); A.addParty({kind:'suppliers',from:'buy'}) }"); po.wait_for_timeout(300); po.evaluate("()=>{ document.querySelector('#cName').value='مورد ممنوع' }"); po.evaluate(CLICK,['saveParty',{'kind':'suppliers','from':'buy'}]); po.wait_for_timeout(5000)
    r=po.evaluate("()=>({has:S.suppliers.some(c=>c.name==='مورد ممنوع'),toasts:window.__t})")
    ok('تحويل الدور مرفوض: ما انحفظ المورد وما طلعت رسالة «تم/انضاف/انحفظ»', not r['has'] and not any(('تم' in x or 'انضاف' in x or 'انحفظ' in x) for x in r['toasts']), r)
    ok('تحويل الدور مرفوض: الجهاز ما صار أساسي', SV['main']==mainNow, SV['main'])
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
