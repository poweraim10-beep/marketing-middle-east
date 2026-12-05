// يبني وحدة (module) فيها كود التطبيق الحقيقي من index.html بدون أي تعديل عليه، عشان تشتغل على السيرفر (Cloudflare Workers ما بتسمح بـ eval)
const fs=require('fs'); const html=fs.readFileSync(process.argv[2],'utf8');
const code=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]).join('\n;\n');
const out=`// مولَّد آلياً من kashirak/index.html، لا تعدّله يدوياً
const mk=()=>{ const f=function(){}; const p=new Proxy(f,{get:(t,k)=>k===Symbol.toPrimitive?()=>'':k==='length'?0:k==='then'?undefined:p, apply:()=>p, construct:()=>p, set:()=>true, has:()=>true}); return p };
export function makeApp(){
  const store={}, ls={getItem:k=>k in store?store[k]:null,setItem:(k,v)=>{store[k]=String(v)},removeItem:k=>{delete store[k]},clear:()=>{}};
  const window={}, document=mk(), localStorage=ls, sessionStorage=ls, navigator={userAgent:'worker',onLine:false,language:'ar'}, location={hash:'',href:'http://x/',search:'',origin:'http://x'}, history={replaceState(){},pushState(){}}, MutationObserver=function(){return mk()}, IntersectionObserver=MutationObserver, ResizeObserver=MutationObserver, Image=function(){}, Audio=function(){return mk()}, Notification=undefined, matchMedia=()=>({matches:false,addEventListener(){},addListener(){}}), requestAnimationFrame=()=>0, screen={}, innerWidth=390, innerHeight=844, devicePixelRatio=1, addEventListener=()=>{}, removeEventListener=()=>{}, indexedDB=undefined;
  const setTimeout=()=>0, clearTimeout=()=>{}, setInterval=()=>0, clearInterval=()=>{}, fetch=()=>Promise.reject(new Error('no net'));
  window.addEventListener=addEventListener; window.matchMedia=matchMedia; window.document=document; window.localStorage=ls; window.navigator=navigator;
${code}
  return { run(baseJson, ops){ S=norm(JSON.parse(baseJson)); ops.slice().sort((a,b)=>a.ts-b.ts).forEach(o=>applyOp(JSON.parse(JSON.stringify(o)))); return S } };
}
`;
fs.writeFileSync(process.argv[3],out);
