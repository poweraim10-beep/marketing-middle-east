from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import hashlib
res={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for page in ['old_cmp.html','index.html']:
        pg=b.new_page(); pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/'+page); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1500); pg.evaluate(X)
        out=pg.evaluate("async()=>{ closeSheet(); LICREADY=false; "+RENT2+" closeSheet(); const o=[]; for(const st of ['', 'paper']){ S.rentCfg=Object.assign(S.rentCfg||{}, {style:st}); for(const r of S.rentals.filter(r=>(r.pays||[]).length).slice(0,3)){ const ts=r.pays[0].ts; const cv=await rRcptCanvas(r,ts); o.push([st,r.id,cv.width,cv.height,cv.toDataURL('image/png').length, cv.toDataURL('image/png').slice(-200)]) } } return o }")
        res[page]=out; pg.close()
    b.close()
same=all(a==c for a,c in zip(res['old_cmp.html'],res['index.html'])) and len(res['index.html'])==len(res['old_cmp.html'])
for a,c in zip(res['old_cmp.html'],res['index.html']): print(a[:5], '==' if a==c else '!=', c[:5])
print('IDENTICAL' if same else 'DIFF', len(res['index.html']))
