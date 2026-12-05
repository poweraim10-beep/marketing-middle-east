# حارس المخزون: كمية الصنف ممنوع تتغير إلا من stockMove / stockSet / itemApply. أي كتابة مباشرة جديدة = فشل البوابة.
import re
src=open('../../kashirak/index.html',encoding='utf8').read().split('\n')
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
ALLOW=("e.qty=r3(e.qty+l.baseQty)","e.qty=r3(e.qty-l.baseQty)","data.qty=it.qty")   # تقارير ونسخ بيانات، مش مخزون
INSIDE=("function stockMove(","function stockSet(","function itemApply(")                                 # الأماكن الوحيدة المسموح فيها
bad=[]; assign=[]
for i,l in enumerate(src,1):
    if l.startswith(INSIDE): continue
    for m in re.finditer(r'\.qty\s*(?:[-+*/]?=(?!=)|\+\+|--)',l):
        if not any(a in l for a in ALLOW): bad.append((i,l.strip()[max(0,m.start()-30):m.end()+30]))
    if 'Object.assign(it,' in l: assign.append((i,l.strip()[:80]))
ok('ما في كتابة مباشرة لكمية صنف خارج stockMove/stockSet',not bad,bad[:5])
ok('ما في Object.assign(it,...) (لازم itemApply)',not assign,assign[:5])
ok('الدوال الثلاث موجودة',all(any(l.startswith('function '+f+'(') for l in src) for f in ('stockMove','stockSet','itemApply')))
print('PASS' if all(c for _,c,_ in R) else 'FAIL')
