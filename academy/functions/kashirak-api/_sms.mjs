// «كاشيرك الذكي»: ربط SMS بحساب المزوّد الخاص بكل محل (المحل بيدفع رصيده عند مزوّده، إحنا بس بنربط).
// القواعد: كل رسالة بتنبعت مرة وحدة (معرّف ثابت)، سجل لكل رسالة، حد يومي، والمفتاح السري ما بيرجع للتطبيق أبداً.
// ما بتنبعت لعناوين داخلية، وما بنتبع التحويلات (redirect). الملف هذا مش مسار (بيبدأ بـ _) وبينستدعى من [[path]].js

const DAY_MS = 864e5, TZ_MS = 2 * 3600e3;
const dig = (s) => String(s ?? '').replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x660)).replace(/[۰-۹]/g, (d) => String(d.charCodeAt(0) - 0x6F0));
const clean = (s, max = 200) => String(s ?? '').trim().slice(0, max);
let ready = false;

export async function smsEnsure(env) {
  if (ready) return;
  await env.DB.batch([
    env.DB.prepare('CREATE TABLE IF NOT EXISTS ksr_sms (shop TEXT NOT NULL, id TEXT NOT NULL, to_ TEXT NOT NULL, t INTEGER NOT NULL, status TEXT NOT NULL, err TEXT, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (shop, id))'),
    env.DB.prepare('CREATE INDEX IF NOT EXISTS ksr_sms_t ON ksr_sms (shop, status, t)'),
  ]);
  ready = true;
}
export const smsResetReady = () => { ready = false; };

export function normPhone(p) {
  let d = dig(p).replace(/\D/g, '').replace(/^00/, '');
  if (/^05\d{8}$/.test(d)) d = (/^05[69]/.test(d) ? '970' : '972') + d.slice(1);
  else if (/^5\d{8}$/.test(d)) d = (/^5[69]/.test(d) ? '970' : '972') + d;
  return /^(970|972)5\d{8}$/.test(d) || /^\d{11,14}$/.test(d) ? d : '';
}

export function checkCfg(q, selfHost) {
  let u; try { u = new URL(String(q.url || '').trim()); } catch { return 'رابط الخدمة مش صحيح'; }
  const h = u.hostname.toLowerCase();
  if (u.protocol !== 'https:') return 'الرابط لازم يبدأ بـ https://';
  if (u.username || u.password) return 'ما بنقبل اسم مستخدم أو كلمة سر داخل الرابط';
  if (u.port && u.port !== '443') return 'ما بنقبل منفذ غير عادي';
  if (!h.includes('.') || /^\d+\.\d+\.\d+\.\d+$/.test(h) || h.includes(':') || h === 'localhost' || /\.(local|internal|lan|home|corp)$/.test(h)) return 'عنوان الخدمة مش مسموح (لازم اسم موقع عادي)';
  if (selfHost && (h === selfHost || h.endsWith('.' + selfHost))) return 'ما بنقبل عنوان من نظامنا نفسه';
  if (!['json', 'form'].includes(q.type)) return 'نوع الإرسال: json أو form';
  const tpl = String(q.tpl || '');
  if (!tpl || tpl.length > 1500 || !tpl.includes('{to}') || !tpl.includes('{text}')) return 'قالب الطلب لازم يحتوي {to} و{text}';
  if (q.type === 'json') { try { JSON.parse(tpl.replace(/\{(to|text|sender)\}/g, 'x')); } catch { return 'قالب JSON مش صحيح'; } }
  const hn = String(q.hdrName || '');
  if (hn && (!/^[A-Za-z][A-Za-z0-9-]{0,40}$/.test(hn) || /^(host|content-length|content-type|connection|transfer-encoding|cookie)$/i.test(hn))) return 'اسم الهيدر مش مسموح';
  if (q.okRe) { try { new RegExp(String(q.okRe)); } catch { return 'تعبير نجاح الرد مش صحيح'; } if (String(q.okRe).length > 100) return 'تعبير نجاح الرد طويل'; }
  return '';
}

const esc = (type, v) => (type === 'json' ? JSON.stringify(String(v)).slice(1, -1) : encodeURIComponent(String(v)));
export function buildReq(cfg, to, text) {
  const fill = (s) => s.replace(/\{(to|text|sender)\}/g, (m, k) => esc(cfg.type, k === 'to' ? to : k === 'text' ? text : cfg.sender || ''));
  const headers = { 'content-type': cfg.type === 'json' ? 'application/json' : 'application/x-www-form-urlencoded' };
  if (cfg.hdrName && cfg.hdrValue) headers[cfg.hdrName] = cfg.hdrValue;
  return { url: cfg.url, init: { method: 'POST', headers, body: fill(cfg.tpl), redirect: 'manual' } };
}

const cfgKey = (shop) => 'smscfg:' + shop.id;
export async function loadCfg(env, shop) { const r = await env.DB.prepare('SELECT v FROM ksr_kv WHERE k = ?').bind(cfgKey(shop)).first(); try { return r ? JSON.parse(r.v) : null; } catch { return null; } }
const dayStart = (now) => Math.floor((now + TZ_MS) / DAY_MS) * DAY_MS - TZ_MS;

export async function smsRoute(env, req, shop, sub, m, h) {
  // h = { json, err, body, nowMs, fetchFn }
  const { json, err, body, nowMs } = h, doFetch = h.fetchFn || fetch, selfHost = new URL(req.url).hostname.toLowerCase();
  await smsEnsure(env);
  if (sub === 'config') {
    if (m === 'GET') {
      const c = await loadCfg(env, shop); if (!c) return json({ set: false });
      const used = await env.DB.prepare("SELECT count(*) AS n FROM ksr_sms WHERE shop = ? AND status = 'sent' AND t >= ?").bind(shop.id, dayStart(nowMs())).first();
      return json({ set: true, url: c.url, type: c.type, tpl: c.tpl, sender: c.sender || '', hdrName: c.hdrName || '', keyHint: c.hdrValue ? '••••' + String(c.hdrValue).slice(-4) : '', okRe: c.okRe || '', max: c.max, used: (used && used.n) || 0 });
    }
    if (m === 'POST') {
      if (h.isMain === false) return err('تعديل ربط SMS من الجهاز الأساسي بس', 403);
      const q = await body(req);
      if (q.clear) { await env.DB.prepare('DELETE FROM ksr_kv WHERE k = ?').bind(cfgKey(shop)).run(); return json({ ok: true, set: false }); }
      const old = await loadCfg(env, shop) || {};
      const cfg = { url: clean(q.url, 300), type: q.type, tpl: String(q.tpl || '').slice(0, 1500), sender: clean(q.sender, 40), hdrName: clean(q.hdrName, 41), hdrValue: q.hdrValue ? clean(q.hdrValue, 300) : (old.hdrValue || ''), okRe: clean(q.okRe, 100), max: Math.max(1, Math.min(2000, Math.round(+q.max || 200))), t: nowMs() };
      const bad = checkCfg(cfg, selfHost); if (bad) return err(bad, 400);
      await env.DB.prepare('INSERT INTO ksr_kv (k, v) VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v').bind(cfgKey(shop), JSON.stringify(cfg)).run();
      return json({ ok: true, set: true });
    }
  }
  if (sub === 'log' && m === 'GET') {
    const r = await env.DB.prepare('SELECT id, to_, t, status, err, n FROM ksr_sms WHERE shop = ? ORDER BY t DESC LIMIT 60').bind(shop.id).all();
    return json({ rows: (r.results || []).map((x) => ({ id: x.id, to: x.to_, t: x.t, status: x.status, err: x.err || '', n: x.n })) });
  }
  if (sub === 'send' && m === 'POST') {
    const q = await body(req), cfg = await loadCfg(env, shop);
    if (!cfg) return err('ما في ربط SMS. اربط خدمتك أول من الإعدادات', 400, { code: 'nocfg' });
    const items = Array.isArray(q.items) ? q.items.slice(0, 10) : []; if (!items.length) return err('ما في رسائل', 400);
    const now = nowMs(), used0 = ((await env.DB.prepare("SELECT count(*) AS n FROM ksr_sms WHERE shop = ? AND status = 'sent' AND t >= ?").bind(shop.id, dayStart(now)).first()) || {}).n || 0;
    const out = [], todo = [];
    for (const it of items) {
      const id = clean(it.id, 120), to = normPhone(it.to), text = clean(it.text, 700);
      if (!id) { out.push({ id: '', status: 'failed', err: 'بدون معرّف' }); continue; }
      if (!to) { out.push({ id, status: 'failed', err: 'رقم الجوال مش صالح' }); continue; }
      if (!text) { out.push({ id, status: 'failed', err: 'نص فاضي' }); continue; }
      todo.push({ id, to, text, retry: !!it.retry, force: !!it.force });
    }
    if (todo.length) {
      await env.DB.batch(todo.map((x) => env.DB.prepare("INSERT OR IGNORE INTO ksr_sms (shop, id, to_, t, status, n) VALUES (?, ?, ?, ?, 'pending', 0)").bind(shop.id, x.id, x.to, now)));
      const rows = (await env.DB.prepare('SELECT id, status, t FROM ksr_sms WHERE shop = ? AND id IN (' + todo.map(() => '?').join(',') + ')').bind(shop.id, ...todo.map((x) => x.id)).all()).results || [];
      const st = Object.fromEntries(rows.map((r) => [r.id, r]));
      let left = Math.max(0, cfg.max - used0); const mine = [];
      for (const x of todo) {
        const r = st[x.id] || { status: 'pending', t: now }; let want = null;
        if (r.status === 'sent') { out.push({ id: x.id, status: 'sent', dup: true }); continue; }
        if (r.status === 'failed') want = x.retry ? 'failed' : null;
        else if (r.status === 'pending') want = 'pending';
        else if (r.status === 'sending') want = (now - r.t > 120e3 && x.force) ? 'sending' : null;
        if (!want) { out.push({ id: x.id, status: r.status === 'failed' ? 'failed' : 'unknown', err: r.status === 'failed' ? 'فشلت من قبل. اعمل إعادة محاولة' : 'مش مؤكد إذا انبعتت. تأكد عند مزوّدك قبل ما تعيد' }); continue; }
        if (left <= 0) { out.push({ id: x.id, status: 'limit', err: 'وصلت الحد اليومي (' + cfg.max + ')' }); continue; }
        const c = await env.DB.prepare("UPDATE ksr_sms SET status = 'sending', t = ?, n = n + 1 WHERE shop = ? AND id = ? AND status = ?").bind(now, shop.id, x.id, want).run();
        if (!c.meta || c.meta.changes !== 1) { out.push({ id: x.id, status: 'unknown', err: 'قيد الإرسال من طلب ثاني' }); continue; }
        left--; mine.push(x);
      }
      const res = await Promise.all(mine.map(async (x) => {
        const { url, init } = buildReq(cfg, x.to, x.text);
        const ac = new AbortController(), tm = setTimeout(() => ac.abort(), h.timeoutMs || 8000);
        try {
          const r = await doFetch(url, { ...init, signal: ac.signal }); const txt = (await r.text()).slice(0, 300);
          const ok = r.status >= 200 && r.status < 300 && (!cfg.okRe || new RegExp(cfg.okRe).test(txt));
          return { id: x.id, status: ok ? 'sent' : 'failed', err: ok ? '' : ('رد المزوّد ' + r.status + ': ' + txt.replace(/\s+/g, ' ').slice(0, 120)) };
        } catch (e) { return { id: x.id, status: ac.signal.aborted ? 'unknown' : 'failed', err: ac.signal.aborted ? 'انتهت المهلة، مش مؤكد إذا انبعتت' : 'ما قدرنا نوصل للمزوّد' }; }
        finally { clearTimeout(tm); }
      }));
      if (res.length) await env.DB.batch(res.map((r) => env.DB.prepare('UPDATE ksr_sms SET status = ?, err = ?, t = ? WHERE shop = ? AND id = ?').bind(r.status === 'unknown' ? 'sending' : r.status, r.err || null, nowMs(), shop.id, r.id)));
      out.push(...res);
    }
    await env.DB.prepare('DELETE FROM ksr_sms WHERE shop = ? AND t < ?').bind(shop.id, now - 90 * DAY_MS).run();
    return json({ results: out, max: cfg.max, used: used0 + out.filter((r) => r.status === 'sent' && !r.dup).length });
  }
  return err('مسار غير معروف', 404);
}
