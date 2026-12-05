// فحص «العقد»: كل زر بالواجهة لازم يكون إله دالة، وكل دالة لازم يكون إلها زر، وقوائم الصلاحيات ما تشاور على شي مش موجود.
// السبب: معالج الضغط بكاشيرك بيتجاهل بصمت أي زر ما إله دالة (if(!A[act]) return) — يعني الميزة بتروح بدون أي خطأ.
// التشغيل:  node contract.js            (بيطبع التقرير ويرجع 1 إذا في مشكلة جديدة)
//           node contract.js --update   (بيحفظ الوضع الحالي كخط أساس: المشاكل القديمة المعروفة)
const fs = require('fs'), path = require('path'), http = require('http');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..');
const APP = path.join(ROOT, 'kashirak', 'index.html');
const BASE = path.join(__dirname, 'contract-baseline.json');
const UPDATE = process.argv.includes('--update');

const html = fs.readFileSync(APP, 'utf8');

// 1) كل الإجراءات المذكورة بالكود كأزرار (ثابتة بالنص)
const used = new Set();
for (const m of html.matchAll(/data-act=["']?([A-Za-z0-9_]+)["']?/g)) used.add(m[1]);
for (const m of html.matchAll(/dataset\.act\s*=\s*['"]([A-Za-z0-9_]+)['"]/g)) used.add(m[1]);
// ملاحظة: data-act-change بيشتغل عن طريق مستمع «change» منفصل (مش الكائن A)، فما بنفحصه هون
// إجراءات بتتولد ديناميكيًا (data-act="${...}") ما بنقدر نتحقق منها بالنص، بنعدّها بس
const dynamic = (html.match(/data-act=["']?\$\{/g) || []).length;

function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const f = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
      if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { rsp.statusCode = 404; return rsp.end(); }
      rsp.end(fs.readFileSync(f));
    }).listen(0, '127.0.0.1', () => res(srv));
  });
}

(async () => {
  const srv = await serve();
  const url = `http://127.0.0.1:${srv.address().port}/kashirak/index.html`;
  const b = await chromium.launch({ args: ['--no-sandbox'] });
  const pg = await b.newPage();
  const errs = [];
  pg.on('pageerror', e => errs.push(String(e)));
  await pg.route('**/kashirak-api/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true}' }));
  await pg.route(u => !u.href.startsWith('http://127.0.0.1'), r => r.abort());
  await pg.goto(url); await pg.waitForTimeout(1500);
  const info = await pg.evaluate(() => {
    const g = n => { try { return eval(n) } catch (e) { return null } };
    const setOf = x => x ? Array.from(x instanceof Set ? x : Object.keys(x)) : [];
    return {
      handlers: Object.keys(A).filter(k => typeof A[k] === 'function' && !k.startsWith('_')),
      lists: { VIEW_OK: setOf(g('VIEW_OK')), EXP_OK: setOf(g('EXP_OK')), SELLER_NO: setOf(g('SELLER_NO')), OWNER_ONLY: setOf(g('OWNER_ONLY')), PERM_ACT: setOf(g('PERM_ACT')) },
    };
  });
  await b.close(); srv.close();

  const handlers = new Set(info.handlers);
  const issues = {
    // زر بالواجهة بدون دالة: ما بيعمل شي بصمت
    buttonWithoutHandler: [...used].filter(a => !handlers.has(a)).sort(),
    // دالة ما حدا بيناديها بالنص (ممكن تكون مستعملة ديناميكيًا، فهاي للمراجعة مش للفشل)
    handlerWithoutButton: [...handlers].filter(a => !used.has(a)).sort(),
    // قوائم الصلاحيات بتشاور على إجراء مش موجود
    staleInLists: {},
  };
  for (const [k, arr] of Object.entries(info.lists)) {
    const bad = arr.filter(a => !handlers.has(a)).sort();
    if (bad.length) issues.staleInLists[k] = bad;
  }
  const hard = { buttonWithoutHandler: issues.buttonWithoutHandler, staleInLists: issues.staleInLists };

  console.log(`إجراءات (دوال): ${handlers.size} · أزرار مذكورة بالنص: ${used.size} · أزرار ديناميكية ما تتفحص بالنص: ${dynamic}`);
  console.log(`أخطاء صفحة وقت التحميل: ${errs.length}`); errs.slice(0, 3).forEach(e => console.log('  ', e.slice(0, 200)));
  console.log(`\n❶ أزرار بدون دالة (بتنضغط وما بتعمل شي): ${issues.buttonWithoutHandler.length}`);
  issues.buttonWithoutHandler.forEach(a => console.log('   -', a));
  console.log(`\n❷ قوائم صلاحيات بتشاور على إجراء مش موجود: ${Object.values(issues.staleInLists).flat().length}`);
  for (const [k, v] of Object.entries(issues.staleInLists)) console.log('   ', k + ':', v.join(', '));
  console.log(`\n❸ دوال ما لقينا إلها زر بالنص (للمراجعة بس): ${issues.handlerWithoutButton.length}`);

  if (UPDATE) { fs.writeFileSync(BASE, JSON.stringify(hard, null, 1)); console.log('\nتم حفظ خط الأساس:', BASE); return process.exit(0); }
  let base = { buttonWithoutHandler: [], staleInLists: {} };
  try { base = JSON.parse(fs.readFileSync(BASE, 'utf8')) } catch (e) {}
  const newBtn = hard.buttonWithoutHandler.filter(a => !base.buttonWithoutHandler.includes(a));
  const newStale = Object.entries(hard.staleInLists).flatMap(([k, v]) => v.filter(a => !(base.staleInLists[k] || []).includes(a)).map(a => k + ':' + a));
  if (newBtn.length || newStale.length || errs.length) {
    console.log('\n❌ مشاكل جديدة:'); newBtn.forEach(a => console.log('   زر بدون دالة:', a)); newStale.forEach(a => console.log('   قائمة قديمة:', a)); errs.forEach(e => console.log('   خطأ صفحة:', e.slice(0, 200)));
    return process.exit(1);
  }
  console.log('\n✅ ما في مشاكل جديدة عن خط الأساس');
})().catch(e => { console.error('Error:', e); process.exit(2) });
