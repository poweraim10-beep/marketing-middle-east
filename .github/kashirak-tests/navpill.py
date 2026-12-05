# القائمة السفلية بشكل حبة عائمة: أيقونات، التبويب الحالي بخلفية، والعناوين ما بتتقطع ولا بتتداخل، وكل التبويبات بتشتغل
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
CHK="""()=>{ const n=document.querySelector('#nav'), bs=[...n.querySelectorAll('button:not(.fab)')]; const cs=getComputedStyle(n), r=n.getBoundingClientRect();
  const clip=bs.filter(b=>{ const t=[...b.childNodes].find(x=>x.nodeType===3&&x.textContent.trim()); if(!t) return false; const rg=document.createRange(); rg.selectNodeContents(t); const w=rg.getBoundingClientRect().width; return w>b.getBoundingClientRect().width-2 }).map(b=>b.innerText.trim());
  return {radius:parseFloat(cs.borderTopLeftRadius),shadow:cs.boxShadow!=='none',left:r.left,right:innerWidth-r.right,n:bs.length,svg:bs.filter(b=>b.querySelector('img.i3,svg.ni')).length,cur:bs.filter(b=>b.getAttribute('aria-current')==='page').length,curBg:(()=>{ const c=bs.find(b=>b.getAttribute('aria-current')==='page'); if(!c) return ''; const g=getComputedStyle(c); return g.backgroundImage!=='none'?'img':g.backgroundColor })(),overflow:document.documentElement.scrollWidth>innerWidth,clip} }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    for sch in ('light','dark'):
      for w in (360,390,430):
        ctx=b.new_context(viewport={'width':w,'height':800},color_scheme=sch); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1000); pg.evaluate(X)
        pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; tab='items'; render() }"); pg.wait_for_timeout(250); r=pg.evaluate(CHK)
        ok(f'[{sch} {w}] حبة عائمة: مدوّرة، بظل، وبهامش من الأطراف',r['radius']>=20 and r['shadow'] and r['left']>=4 and r['right']>=4,r)
        ok(f'[{sch} {w}] أيقونات (3D الأصلية) بكل التبويبات، وتبويب وحيد حالي بخلفية',r['svg']==r['n'] and r['cur']==1 and r['curBg'] not in ('rgba(0, 0, 0, 0)','transparent'),r)
        ok(f'[{sch} {w}] ما في تمرير أفقي ولا عنوان متقطع',not r['overflow'] and not r['clip'],r['clip'])
        if sch=='light' and w==390:
            for t in ('home','items','debts','more'):
                pg.evaluate("(t)=>document.querySelector('#nav [data-tab=\"'+t+'\"]').click()",t); pg.wait_for_timeout(120)
                ok(f'زر التبويب {t} بيشتغل',pg.evaluate("(t)=>tab===t",t))
            pg.evaluate("()=>{ S.rentOn=1; tab='home'; render() }"); pg.wait_for_timeout(200); r2=pg.evaluate(CHK); ok('وضع الفساتين: نفس الشكل بدون تقطيع',r2['n']>=4 and not r2['overflow'] and not r2['clip'] and r2['radius']>=20,r2)
            pg.evaluate("()=>{ S.rentOn=0; S.chg={...(S.chg||{}),on:1}; tab='home'; render() }"); pg.wait_for_timeout(200); r3=pg.evaluate(CHK); ok('وضع نقطة الشحن: نفس الشكل بدون تقطيع',r3['n']>=4 and not r3['overflow'] and not r3['clip'] and r3['radius']>=20,r3)
        ctx.close()
    ctx=b.new_context(viewport={'width':1280,'height':800}); pg=ctx.new_page(); pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1000); pg.evaluate(X); pg.evaluate("()=>{ closeSheet(); LICREADY=false; S.mode='owner'; render() }")
    d=pg.evaluate("()=>{ const c=getComputedStyle(document.querySelector('#nav')); return [parseFloat(c.borderTopLeftRadius),c.flexDirection] }"); ok('اللابتوب: القائمة الجانبية زي ما هي (مش حبة)',d[0]<20 and d[1]=='column',d)
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
