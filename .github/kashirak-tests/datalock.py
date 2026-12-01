# قفل المنطقة المحمية (البيانات): بصمة لكل موقع بيلمس المخزون أو الدين أو الفواتير أو بيانات الناس أو قاعدة السيرفر، وللدوال الحرجة (حفظ، مزامنة، تصليح).
# أي تغيير عليهم بيفشل البوابة، إلا لو حدا حدّث datalock.json عن قصد بنفس الـ commit (يعني قرار واضح ومراجعة). قاعدة المشروع: CLAUDE.md
import re, json, hashlib, sys, os
from playwright.sync_api import sync_playwright
HTML='../../kashirak/index.html'; SRV='../../academy/functions/kashirak-api/[[path]].js'; LOCK='datalock.json'
CLIENT={
 'stock':   r'\.qty\s*(?:[-+*/]?=(?!=)|\+\+|--)|\b(stockMove|stockSet|itemApply)\(',
 'ledger':  r'ledger\.push\(|\.ledger\s*=(?!=)|ledger\.splice\(',
 'sales':   r'S\.sales\.push\(|S\.sales\s*=(?!=)|S\.sales\.splice\(',
 'returns': r'S\.returns\.(?:push|splice)\(|S\.returns\s*=(?!=)',
 'records': r'S\.(?:customers|suppliers|items|staff|rentals|dresses|charges|chCards)\.(?:push|splice)\(|S\.(?:customers|suppliers|items|staff|rentals|dresses|charges|chCards)\s*=(?!=)',
}
SRVRX=r'\b(?:INSERT INTO|UPDATE|DELETE FROM|REPLACE INTO|DROP TABLE|ALTER TABLE|CREATE TABLE)\s+\w+'
FUNCS=['persist','save','norm','cloudPush','cloudPull','applyRemote','applyOp','rebuild','recoverOps','restoreFromIdb','preUpdateBackup','dupFix','ledDupFix',
       'opSale','opQueue','opSend','mainMerge','receive','cloudLostMain','stockMove','stockSet','itemApply']
n=lambda s: re.sub(r'\s+',' ',s).strip()
h=lambda s: hashlib.sha1(s.encode('utf8')).hexdigest()[:12]
def counted(lines):
    d={}
    for t in lines:
        k=h(t); d[k]=[t[:90],(d.get(k) or [0,0])[1]+1]
    return d
def scan():
    out={}; html=open(HTML,encoding='utf8').read().split('\n'); srv=open(SRV,encoding='utf8').read().split('\n')
    for cat,rx in CLIENT.items():
        r=re.compile(rx); out['client:'+cat]=counted([n(l) for l in html if r.search(l)])
    r=re.compile(SRVRX); out['server:sql']=counted([n(' '.join(srv[i:i+3])) for i,l in enumerate(srv) if r.search(l)])
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page()
        pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.wait_for_timeout(1000)
        src=pg.evaluate("(names)=>Object.fromEntries(names.filter(k=>typeof window[k]==='function').map(k=>[k,window[k].toString()]))",FUNCS); b.close()
    out['client:functions']={k:[k,1,h(v)] for k,v in sorted(src.items())}
    return out
cur=scan()
if '--update' in sys.argv:
    json.dump(cur,open(LOCK,'w',encoding='utf8'),ensure_ascii=False,indent=1,sort_keys=True); print('تم حفظ القفل:',{k:sum(v[1] for v in d.values()) for k,d in cur.items()}); sys.exit(0)
lock=json.load(open(LOCK,encoding='utf8')); R=[]
for cat in sorted(set(cur)|set(lock)):
    a,b=cur.get(cat,{}),lock.get(cat,{}); added=[(k,a[k][0]) for k in a if k not in b or a[k][1]>b[k][1] or a[k][2:]!=b[k][2:]]; gone=[(k,b[k][0]) for k in b if k not in a or a[k][1]<b[k][1]]
    ok=not added and not gone; R.append(ok)
    print('✅' if ok else '❌',cat,sum(v[1] for v in a.values()),'موقع' if ok else '')
    for k,t in added[:6]: print('    + جديد/مغيّر:',t)
    for k,t in gone[:6]:  print('    - انشال/تغيّر:',t)
if not all(R):
    print('\nهاد تعديل على المنطقة المحمية (بيانات). إذا مقصود وصاحب المشروع موافق عليه بنص صريح: python3 datalock.py --update وارفع datalock.json بنفس الـ commit.')
print('PASS' if all(R) else 'FAIL')
