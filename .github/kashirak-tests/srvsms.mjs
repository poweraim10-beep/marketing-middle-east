// ربط SMS (سيرفر): إعدادات آمنة، كل رسالة مرة وحدة، سجل، حد يومي، حماية من العناوين الداخلية، وعزل المحلات. بدون ويرانجلر: SQLite حقيقي بالذاكرة ومزوّد وهمي
import { DatabaseSync } from 'node:sqlite';
import { smsRoute, smsResetReady, checkCfg, normPhone, buildReq } from '../../academy/functions/kashirak-api/_sms.mjs';
const R=[]; const ok=(n,c,e='')=>{ R.push(!!c); console.log(c?'✅':'❌',n,e) };
function mkEnv(){ const db=new DatabaseSync(':memory:'); db.exec('CREATE TABLE ksr_kv (k TEXT PRIMARY KEY, v TEXT NOT NULL)');
  const stmt=(sql,args=[])=>({ bind:(...a)=>stmt(sql,a), run:async()=>{ const r=db.prepare(sql).run(...args); return {meta:{changes:r.changes}} }, first:async()=>db.prepare(sql).get(...args)||null, all:async()=>({results:db.prepare(sql).all(...args)}) });
  return { DB:{ prepare:(sql)=>stmt(sql), batch:async(list)=>{ const out=[]; for(const s of list) out.push(await s.run()); return out } }, raw:db } }
const json=(d,status=200)=>({status,data:d}), err=(m,status=400,x={})=>json({error:m,...x},status);
const mkReq=(path,method,body)=>({ url:'https://app.example.com/kashirak-api/sms/'+path, method, json:async()=>body });
const shopA={id:'A'}, shopB={id:'B'};
let calls=[], mode='ok', delay=0, clock=Date.UTC(2026,11,7,10,0,0);
const fetchFn=async(url,init)=>{ calls.push({url,init}); if(delay) await new Promise((r,j)=>{ const t=setTimeout(r,delay); init.signal&&init.signal.addEventListener('abort',()=>{ clearTimeout(t); j(Object.assign(new Error('aborted'),{name:'AbortError'})) }) });
  if(mode==='throw') throw new Error('net'); if(mode==='500') return {status:500,text:async()=>'server error'}; if(mode==='302') return {status:302,text:async()=>''}; if(mode==='errbody') return {status:200,text:async()=>'ERROR: no balance'}; return {status:200,text:async()=>'OK {"id":1}'} };
const H=(o={})=>({json,err,body:async(r)=>r.json(),nowMs:()=>clock,fetchFn,...o});
const call=async(env,shop,path,method,body,h)=>{ const r=await smsRoute(env,mkReq(path,method,body),shop,path.split('?')[0],method,H(h)); return r.data };
const CFG={url:'https://api.sms-provider.ps/v1/send',type:'json',tpl:'{"to":"{to}","message":"{text}","from":"{sender}"}',sender:'MyShop',hdrName:'Authorization',hdrValue:'Bearer SECRET-KEY-12345678',max:200};
// ---- فحص الإعدادات ----
ok('رابط http مرفوض',checkCfg({...CFG,url:'http://x.com/a'},'')!=='');
ok('عنوان IP مرفوض',checkCfg({...CFG,url:'https://10.0.0.5/a'},'')!==''&&checkCfg({...CFG,url:'https://127.0.0.1/a'},'')!=='');
ok('localhost وأسماء داخلية مرفوضة',checkCfg({...CFG,url:'https://localhost/a'},'')!==''&&checkCfg({...CFG,url:'https://db.internal/a'},'')!==''&&checkCfg({...CFG,url:'https://printer.local/a'},'')!=='');
ok('منفذ غير عادي واسم مستخدم داخل الرابط: مرفوض',checkCfg({...CFG,url:'https://x.com:8443/a'},'')!==''&&checkCfg({...CFG,url:'https://u:p@x.com/a'},'')!=='');
ok('عنوان نظامنا نفسه مرفوض',checkCfg({...CFG,url:'https://app.example.com/x'},'app.example.com')!=='');
ok('قالب بدون {to} أو {text}: مرفوض. JSON غلط: مرفوض',checkCfg({...CFG,tpl:'{"a":"{text}"}'},'')!==''&&checkCfg({...CFG,tpl:'{bad {to} {text}'},'')!=='');
ok('هيدر ممنوع (Host/Cookie): مرفوض',checkCfg({...CFG,hdrName:'Host'},'')!==''&&checkCfg({...CFG,hdrName:'Cookie'},'')!=='');
ok('إعداد سليم: مقبول',checkCfg(CFG,'app.example.com')==='');
ok('أرقام: 059 و٠٥٩ بالعربي و599 و+970 بتتحول لـ970، والأرضي مرفوض',normPhone('0599123456')==='970599123456'&&normPhone('٠٥٩٩١٢٣٤٥٦')==='970599123456'&&normPhone('599123456')==='970599123456'&&normPhone('+970 599-123-456')==='970599123456'&&normPhone('022345678')==='');
const b1=buildReq(CFG,'970599123456','مرحبا "أحمد"\nسطر 2').init; ok('JSON: علامات الاقتباس والسطر الجديد بتنهرب والقالب بيضل JSON صحيح',JSON.parse(b1.body).message==='مرحبا "أحمد"\nسطر 2'&&JSON.parse(b1.body).to==='970599123456'&&b1.headers.Authorization==='Bearer SECRET-KEY-12345678');
const bf=buildReq({...CFG,type:'form',tpl:'to={to}&text={text}'},'970599123456','a&b=c d').init; ok('Form: القيم بتتشفّر (a&b=c d)',bf.body==='to=970599123456&text=a%26b%3Dc%20d');
// ---- الإعدادات بالسيرفر ----
let env=mkEnv(); smsResetReady();
let r=await call(env,shopA,'config','GET'); ok('بدون ربط: set=false',r.set===false);
r=await call(env,shopA,'config','POST',{...CFG,url:'http://bad.com'}); ok('حفظ إعداد غلط: بيرجع خطأ',!!r.error);
r=await call(env,shopA,'config','POST',CFG); ok('حفظ إعداد سليم',r.ok===true);
r=await call(env,shopA,'config','GET'); ok('قراءة الإعدادات: المفتاح مخفي (آخر 4 بس) والمفتاح الكامل ما بيرجع أبداً',r.set&&r.keyHint==='••••5678'&&!JSON.stringify(r).includes('SECRET-KEY'),JSON.stringify(r).slice(0,120));
r=await call(env,shopA,'config','POST',{...CFG,hdrValue:'',max:50}); r=await call(env,shopA,'config','GET'); ok('تعديل بدون إعادة كتابة المفتاح: المفتاح القديم بيضل',r.keyHint==='••••5678'&&r.max===50);
await call(env,shopA,'config','POST',{...CFG,max:200});
// ---- الإرسال ----
r=await call(env,shopA,'send','POST',{items:[{id:'m1',to:'0599123456',text:'مرحبا'}]}); ok('إرسال ناجح: sent ومزوّد انتصل مرة وحدة',r.results[0].status==='sent'&&calls.length===1,JSON.stringify(r.results));
ok('جسم الطلب للمزوّد فيه الرقم 970 والنص والمرسل والمفتاح بالهيدر',(()=>{ const c=calls[0]; const b=JSON.parse(c.init.body); return b.to==='970599123456'&&b.message==='مرحبا'&&b.from==='MyShop'&&c.init.headers.Authorization==='Bearer SECRET-KEY-12345678'&&c.init.redirect==='manual' })());
calls=[]; r=await call(env,shopA,'send','POST',{items:[{id:'m1',to:'0599123456',text:'مرحبا'}]}); ok('نفس المعرّف مرة ثانية: ما بينبعت (dup) والمزوّد ما بينتصل',r.results[0].status==='sent'&&r.results[0].dup&&calls.length===0);
calls=[]; await Promise.all([call(env,shopA,'send','POST',{items:[{id:'c1',to:'0599123456',text:'x'}]}),call(env,shopA,'send','POST',{items:[{id:'c1',to:'0599123456',text:'x'}]})]); ok('طلبين بنفس الوقت لنفس المعرّف: المزوّد بينتصل مرة وحدة',calls.length===1,calls.length);
calls=[]; mode='500'; r=await call(env,shopA,'send','POST',{items:[{id:'f1',to:'0599123456',text:'x'}]}); ok('المزوّد رجّع 500: failed مع السبب',r.results[0].status==='failed'&&r.results[0].err.includes('500'));
calls=[]; r=await call(env,shopA,'send','POST',{items:[{id:'f1',to:'0599123456',text:'x'}]}); ok('الفاشلة: ما بتنعاد تلقائياً بدون «إعادة محاولة»',calls.length===0&&r.results[0].status==='failed');
mode='ok'; calls=[]; r=await call(env,shopA,'send','POST',{items:[{id:'f1',to:'0599123456',text:'x',retry:true}]}); ok('إعادة محاولة صريحة: بتنبعت وبتصير sent',calls.length===1&&r.results[0].status==='sent');
mode='errbody'; await call(env,shopA,'config','POST',{...CFG,okRe:'^OK'}); r=await call(env,shopA,'send','POST',{items:[{id:'e1',to:'0599123456',text:'x'}]}); ok('رد 200 بس بدون «OK»: failed (تعبير النجاح)',r.results[0].status==='failed'); mode='ok'; await call(env,shopA,'config','POST',{...CFG,okRe:''});
mode='302'; r=await call(env,shopA,'send','POST',{items:[{id:'r1',to:'0599123456',text:'x'}]}); ok('تحويل (302): ما بنتبعه، failed',r.results[0].status==='failed'); mode='ok';
mode='throw'; r=await call(env,shopA,'send','POST',{items:[{id:'t1',to:'0599123456',text:'x'}]}); ok('المزوّد مش واصل: failed',r.results[0].status==='failed'); mode='ok';
delay=300; calls=[]; r=await call(env,shopA,'send','POST',{items:[{id:'to1',to:'0599123456',text:'x'}]},{timeoutMs:50}); ok('انتهت المهلة: unknown (مش مؤكد)، وما بنكرر الإرسال لحاله',r.results[0].status==='unknown'&&calls.length===1); delay=0;
calls=[]; r=await call(env,shopA,'send','POST',{items:[{id:'to1',to:'0599123456',text:'x'}]}); ok('المش مؤكدة: ما بتنبعت مرة ثانية بدون force',calls.length===0&&r.results[0].status==='unknown');
calls=[]; r=await call(env,shopA,'send','POST',{items:[{id:'bad1',to:'022345678',text:'x'},{id:'bad2',to:'0599123456',text:''},{id:'',to:'0599123456',text:'x'}]}); ok('رقم أرضي ونص فاضي وبدون معرّف: failed بدون ما نكلّم المزوّد',calls.length===0&&r.results.every(x=>x.status==='failed'));
// الحد اليومي
env=mkEnv(); smsResetReady(); await call(env,shopA,'config','POST',{...CFG,max:2}); calls=[];
r=await call(env,shopA,'send','POST',{items:[1,2,3,4].map(i=>({id:'d'+i,to:'0599123456',text:'x'}))}); ok('الحد اليومي 2: انبعتت 2 والباقي limit',r.results.filter(x=>x.status==='sent').length===2&&r.results.filter(x=>x.status==='limit').length===2&&calls.length===2,JSON.stringify(r.results.map(x=>x.status)));
clock+=DAY_MS_FIX(); calls=[]; r=await call(env,shopA,'send','POST',{items:[{id:'d3',to:'0599123456',text:'x'}]}); ok('اليوم الثاني: بيتجدد الحد وبتنبعت اللي كانت limit',r.results[0].status==='sent');
function DAY_MS_FIX(){ return 864e5 }
// حد 10 رسائل بالطلب
env=mkEnv(); smsResetReady(); await call(env,shopA,'config','POST',CFG); calls=[]; r=await call(env,shopA,'send','POST',{items:Array.from({length:15},(_,i)=>({id:'k'+i,to:'0599123456',text:'x'}))}); ok('أكثر من 10 رسائل بالطلب: بينقبل أول 10 بس',r.results.length===10&&calls.length===10);
// السجل وعزل المحلات
r=await call(env,shopA,'log','GET'); ok('السجل: فيه الرسائل وحالتها',r.rows.length===10&&r.rows.every(x=>x.status==='sent'));
r=await call(env,shopB,'config','GET'); ok('محل ثاني: ما بيشوف إعدادات المحل الأول',r.set===false);
r=await call(env,shopB,'send','POST',{items:[{id:'k0',to:'0599123456',text:'x'}]}); ok('محل ثاني بدون ربط: بيرجع خطأ ما في ربط',r.code==='nocfg');
await call(env,shopB,'config','POST',{...CFG,hdrValue:'Bearer OTHER-9999'}); calls=[]; r=await call(env,shopB,'send','POST',{items:[{id:'k0',to:'0599123456',text:'x'}]}); ok('نفس المعرّف عند محل ثاني: مستقل، وبينبعت بمفتاح المحل الثاني',r.results[0].status==='sent'&&calls[0].init.headers.Authorization==='Bearer OTHER-9999');
r=await call(env,shopA,'config','POST',{...CFG,url:'https://evil.example.org/x'},{isMain:false}); ok('جهاز مش أساسي: ما بيقدر يعدّل الربط (403)',!!r.error&&r.error.includes('الأساسي'));
r=await call(env,shopA,'config','GET'); ok('وإعدادات المحل ما تغيّرت',r.url==='https://api.sms-provider.ps/v1/send');
calls=[]; r=await call(env,shopA,'send','POST',{items:[{id:'nm1',to:'0599123456',text:'x'}]},{isMain:false}); ok('بس الإرسال مسموح من الأجهزة المفعّلة',r.results[0].status==='sent');
r=await call(env,shopA,'config','POST',{clear:1}); r=await call(env,shopA,'config','GET'); ok('إلغاء الربط: بيمسح الإعدادات والمفتاح',r.set===false);
console.log(R.every(Boolean)?'PASS':'FAIL', R.filter(Boolean).length+'/'+R.length);
