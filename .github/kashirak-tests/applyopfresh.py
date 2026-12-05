# وحدة applyOp الخاصة بالسيرفر (academy/functions/kashirak-api/_applyop.mjs) بتتولّد من kashirak/index.html. لازم تكون مطابقة له بالضبط، وإلا السيرفر بيطبّق نسخة قديمة من القواعد
import subprocess, tempfile, os, filecmp
d=tempfile.mkdtemp(); out=d+'/fresh.mjs'
r=subprocess.run(['node','buildapplyop.js','../../kashirak/index.html',out],capture_output=True,text=True)
same=r.returncode==0 and os.path.exists(out) and filecmp.cmp(out,'../../academy/functions/kashirak-api/_applyop.mjs',shallow=False)
print('✅' if same else '❌','وحدة السيرفر مطابقة لكود التطبيق الحالي',r.stderr[:200])
if not same: print('جدّدها: node .github/kashirak-tests/buildapplyop.js kashirak/index.html academy/functions/kashirak-api/_applyop.mjs')
print('PASS' if same else 'FAIL')
