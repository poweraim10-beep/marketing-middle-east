// تشغيل كود applyOp الحقيقي من index.html خارج المتصفح (Node) بدون أي نسخة ثانية منه. يقرأ: ملف التطبيق، وملف فيه {base, ops}، ويطلّع بصمة البيانات
const fs=require('fs'), vm=require('vm');
const html=fs.readFileSync(process.argv[2],'utf8'), inp=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const m=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]);
const mk=()=>{ const f=function(){}; const p=new Proxy(f,{get:(t,k)=>k===Symbol.toPrimitive?()=>'':k==='length'?0:k==='then'?undefined:p, apply:()=>p, construct:()=>p, set:()=>true, has:()=>true}); return p };
const store={}, ls={getItem:k=>k in store?store[k]:null,setItem:(k,v)=>{store[k]=String(v)},removeItem:k=>{delete store[k]},clear:()=>{}};
const ctx={console,setTimeout:()=>0,clearTimeout(){},setInterval:()=>0,clearInterval(){},localStorage:ls,sessionStorage:ls,document:mk(),navigator:{userAgent:'node',onLine:false,language:'ar'},location:{hash:'',href:'http://x/',search:'',origin:'http://x'},history:{replaceState(){},pushState(){}},addEventListener(){},removeEventListener(){},matchMedia:()=>({matches:false,addEventListener(){},addListener(){}}),fetch:()=>Promise.reject(new Error('no net')),requestAnimationFrame:()=>0,performance:{now:()=>0},screen:{},innerWidth:390,innerHeight:844,devicePixelRatio:1,Image:function(){},Audio:function(){return mk()},Blob:function(){},URL:{createObjectURL:()=>''},TextEncoder,TextDecoder,atob:s=>Buffer.from(s,'base64').toString('binary'),btoa:s=>Buffer.from(s,'binary').toString('base64'),Intl,crypto:require('crypto').webcrypto};
ctx.window=ctx; ctx.self=ctx; ctx.globalThis=ctx; vm.createContext(ctx);
for(const code of m){ try{ vm.runInContext(code,ctx) }catch(e){} }   // أخطاء الواجهة (DOM) متوقعة وما بتهم
ctx.__base=inp.base; ctx.__ops=inp.ops;
const out=vm.runInContext(`(()=>{ S=norm(JSON.parse(__base)); __ops.slice().sort((a,b)=>a.ts-b.ts).forEach(o=>applyOp(JSON.parse(JSON.stringify(o))));
 const f=x=>JSON.stringify(x); return f({items:S.items.map(i=>[i.id,i.name,i.qty]).sort(),cust:S.customers.map(c=>[c.id,c.name,c.ledger.map(e=>[e.ts,e.amt,e.note])]).sort(),sup:(S.suppliers||[]).map(c=>[c.id,c.name,c.ledger.map(e=>[e.ts,e.amt,e.note])]).sort(),sales:S.sales.map(s=>[s.ts,s.total]).sort(),exp:(S.expenses||[]).map(e=>[e.ts,e.amt]).sort(),closes:S.closes.map(c=>[c.ts,c.counted]),trash:(S.trash||[]).map(t=>[t.k,t.t]).sort(),audit:S.audit.length}) })()`,ctx);
process.stdout.write(out);
