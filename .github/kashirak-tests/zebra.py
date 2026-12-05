# طباعة بلوتوث على طابعة زيبرا (ZQ320): تحويل الإيصال لـ ZPL مضغوط، ونزوله بشكل صحيح (فك الضغط = الصورة الأصلية بالضبط)، وإرساله لخدمة زيبرا بالبلوتوث بقطع صغيرة، وزر جديد بدون ما يتأثر زر البلوتوث القديم
from playwright.sync_api import sync_playwright
exec(open('genhelp.py').read().split("SPECS=[")[0].split("only=")[0])
import random,re
R=[]
def ok(n,c,e=''): R.append((n,bool(c),e)); print(('✅' if c else '❌'),n,e,flush=True)
def zdecode(body,bw):
    """فك ضغط ZPL (مستقل عن التطبيق): G-Y = 1..19، g-z = 20..400، ',' = باقي السطر أصفار، '!' = باقي السطر F، ':' = نفس السطر السابق"""
    rows=[]; cur=''; cnt=0; i=0; W=bw*2
    while i<len(body):
        ch=body[i]; i+=1
        if ch==':': rows.append(rows[-1]); cur=''; cnt=0; continue
        if 'G'<=ch<='Y': cnt+=ord(ch)-70; continue
        if 'g'<=ch<='z': cnt+=(ord(ch)-102)*20; continue
        if ch==',': cur+='0'*(W-len(cur)); rows.append(cur); cur=''; cnt=0; continue
        if ch=='!': cur+='F'*(W-len(cur)); rows.append(cur); cur=''; cnt=0; continue
        n=cnt or 1; cnt=0; cur+=ch*n
        if len(cur)>=W: rows.append(cur[:W]); cur=''
    return rows
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); errs=[]
    pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.route('**/kashirak-api/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
    pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200); pg.evaluate(X); pg.evaluate("()=>{ closeSheet(); LICREADY=false }")
    # 1) ضغط/فك ضغط: سطور عشوائية فيها تكرارات طويلة
    rnd=random.Random(7); rows=[]
    for _ in range(300):
        kind=rnd.choice(['zero','ones','mix','long0','longF','runs','tail0'])
        bw=72; W=bw*2
        if kind=='zero': r='0'*W
        elif kind=='ones': r='F'*W
        elif kind=='mix': r=''.join(rnd.choice('0123456789ABCDEF') for _ in range(W))
        elif kind=='long0': r='0'*rnd.randint(1,100)+'A'+'0'*rnd.randint(0,40); r=(r+'0'*W)[:W]
        elif kind=='longF': r='F'*rnd.randint(1,130)+'3'+'F'*rnd.randint(0,20); r=(r+'F'*W)[:W]
        elif kind=='runs': r=''.join(rnd.choice('08F')*rnd.randint(1,45) for _ in range(12)); r=(r+'0'*W)[:W]
        else: r=''.join(rnd.choice('1248F') for _ in range(rnd.randint(1,60))); r=(r+'0'*W)[:W]
        rows.append(r)
    enc=pg.evaluate("(rows)=>rows.map(r=>zplCompressRow(r))",rows)
    bad=[i for i,(r,e) in enumerate(zip(rows,enc)) if zdecode(e,72)!=[r]]
    ok('ضغط ZPL: 300 سطر عشوائي (أصفار، F، تكرارات طويلة، خليط) فك الضغط = السطر الأصلي بالضبط',not bad,(bad[:3],[enc[i] for i in bad[:2]]))
    ok('الضغط فعلاً بيصغّر (سطر أبيض = حرف وحد)',pg.evaluate("()=>zplCompressRow('0'.repeat(144))")==',')
    # 2) إيصال حقيقي: الصورة المضغوطة = الصورة الأصلية
    sid=pg.evaluate("()=>{ const it=S.items[0]; opSale({id:'ZB1',k:'sale',ts:Date.now(),lines:[lineOf(it,'piece',2),lineOf(S.items[1],'piece',1)],disc:0,fee:0,total:it.price*2+S.items[1].price,cost:it.cost*2+S.items[1].cost,pays:{cash:it.price*2+S.items[1].price,app:0,debt:0}}); return S.sales[S.sales.length-1].id }")
    r=pg.evaluate("""(id)=>{ const s=S.sales.find(x=>x.id===id), cv=receiptCanvas(s,1.5); const w=cv.width,h=cv.height,bw=Math.ceil(w/8),px=cv.getContext('2d').getImageData(0,0,w,h).data,rows=[];
      for(let y=0;y<h;y++){ let hex=''; for(let xb=0;xb<bw;xb++){ let b=0; for(let k=0;k<8;k++){ const x=xb*8+k; if(x<w){ const i=(y*w+x)*4; if(px[i]*.3+px[i+1]*.59+px[i+2]*.11<150) b|=0x80>>k } } hex+=(b<16?'0':'')+b.toString(16).toUpperCase() } rows.push(hex) }
      const z=zplRaster(cv); return {w,h,bw,rows,z:new TextDecoder().decode(z),n:z.length} }""",sid)
    z=r['z']; m=re.match(r'^\^XA\^MNN\^PW(\d+)\^LL(\d+)\^LH0,0\^FO0,0\^GFA,(\d+),(\d+),(\d+),(.*)\^FS\^PQ1\^XZ\r\n$',z,re.S)
    ok('ZPL: الشكل صح (^XA ... ^GFA ... ^XZ)، العرض 576، وارتفاع الورقة',bool(m) and m.group(1)=='576' and int(m.group(2))==r['h']+20,(r['w'],r['h'],z[:80]))
    dec=zdecode(m.group(6),int(m.group(5))) if m else []
    ok('الإيصال الحقيقي: فك ضغط ZPL = صورة الإيصال الأصلية بالضبط (كل سطر)',dec==r['rows'],(len(dec),len(r['rows'])))
    ok('^GFA: عدد البايتات = العرض × الارتفاع',m and int(m.group(3))==r['bw']*r['h'] and int(m.group(4))==r['bw']*r['h'] and int(m.group(5))==r['bw'],(m and m.groups()[:5]))
    ok('الحجم صغير (أقل من 25 كيلو، مقابل ~%d كيلو بدون ضغط)'%((r['bw']*r['h'])//1000),r['n']<25000,r['n'])
    # 3) بلوتوث وهمي بنفس بنية زيبرا
    MOCK="""()=>{ window.__w=[]; window.__req=null; const mk=(uuid,withZ)=>{ const ch={properties:{writeWithoutResponse:true,write:true},writeValueWithoutResponse:async(b)=>{ window.__w.push(Array.from(b)) },writeValue:async(b)=>{ window.__w.push(Array.from(b)) }}; const svc={uuid,getCharacteristic:async(u)=>{ if(!withZ||u!=='38eb4a82-c570-11e3-9507-0002a5d5c51b') throw new Error('nf'); ch.service=svc; return ch },getCharacteristics:async()=>{ ch.service=svc; return [ch] }}; return svc };
      window.__mode='zebra'; Object.defineProperty(navigator,'bluetooth',{configurable:true,value:{requestDevice:async(o)=>{ window.__req=o; const z=mk('38eb4a80-c570-11e3-9507-0002a5d5c51b',true), g=mk('0000ffe0-0000-1000-8000-00805f9b34fb',false);
        const gatt={connected:true,connect:async()=>({getPrimaryService:async(u)=>{ if(window.__mode==='zebra'&&u==='38eb4a80-c570-11e3-9507-0002a5d5c51b') return z; throw new Error('no') },getPrimaryServices:async()=>window.__mode==='zebra'?[z]:[g]})}; const dev={gatt}; return dev }}}); BT.ch=null }"""
    pg.evaluate(MOCK); pg.evaluate("(id)=>A.btPrintZ({id})",sid); pg.wait_for_timeout(2500)
    w=pg.evaluate("()=>window.__w"); req=pg.evaluate("()=>window.__req"); data=bytes(sum(w,[]))
    ok('طلب الاقتران بيشمل خدمة زيبرا (38eb4a80...)',req and any(str(x).lower().startswith('38eb4a80') for x in req.get('optionalServices',[])),req)
    ok('بعت ZPL كامل: يبدأ ^XA وينتهي ^XZ',data.startswith(b'^XA') and data.rstrip().endswith(b'^XZ') and len(data)>200,(data[:12],len(data)))
    ok('القطع صغيرة (≤100 بايت) عشان ما تفشل على ذاكرة الطابعة',w and max(len(x) for x in w)<=100,max(len(x) for x in w) if w else None)
    ok('البيانات المرسلة = نفس ZPL اللي طلع من التطبيق',data.decode('latin1')==z.encode('utf8').decode('latin1') or data==z.encode('utf8'),(len(data),len(z)))
    # 3ب) ضبط الطابعة على ZPL (لو كانت مضبوطة على طباعة نصوص)
    pg.evaluate("()=>{ window.__mode='zebra'; window.__w=[]; BT.ch=null }"); pg.evaluate("()=>A.btZebraSetup()"); pg.wait_for_timeout(1500); setup=bytes(sum(pg.evaluate("()=>window.__w"),[]))
    ok('ضبط الطابعة: بيبعت أمر إعداد زيبرا العادي (device.languages = zpl)',setup==b'! U1 setvar "device.languages" "zpl"\r\n',setup)
    # 3ج) شاشة التشخيص: كل اختبار بيبعت الشكل الصحيح
    def run(k,extra=''):
        pg.evaluate("()=>{ window.__mode='zebra'; window.__w=[]; BT.ch=null }"); pg.evaluate("([k,id])=>A.zebraTest({k,id})",[k,sid]); pg.wait_for_timeout(2500); return bytes(sum(pg.evaluate("()=>window.__w"),[]))
    zt=run('zt'); ok('اختبار 1: نص ZPL بسيط',zt.startswith(b'^XA') and b'^FDTEST ZPL^FS' in zt and zt.rstrip().endswith(b'^XZ'),zt[:40])
    zg=run('zg'); m2=re.match(rb'^\^XA\^MNN\^PW576\^LL80\^LH0,0\^FO0,20\^GFA,2880,2880,72,(.*)\^FS\^XZ\r\n$',zg,re.S)
    ok('اختبار 2: مستطيل أسود مضغوط (40 سطر × 72 بايت، كلها F)',bool(m2) and zdecode(m2.group(1).decode(),72)==['F'*144]*40,zg[:60])
    zh=run('zh'); m3=re.match(rb'^\^XA\^MNN\^PW576\^LL80\^LH0,0\^FO0,20\^GFA,2880,2880,72,(.*)\^FS\^XZ\r\n$',zh,re.S)
    ok('اختبار 3: نفس المستطيل بدون ضغط (hex كامل 5760 حرف)',bool(m3) and m3.group(1)==b'FF'*(72*40),len(zh))
    cp=run('cp'); ok('اختبار 4: CPCL (! 0 200 200 ... PRINT)',cp.startswith(b'! 0 200 200') and cp.rstrip().endswith(b'PRINT') and b'TEST CPCL' in cp,cp[:40])
    pg.evaluate("()=>{ window.__mode='zebra'; window.__w=[]; BT.ch=null }"); pg.evaluate("([k,id])=>A.zebraTest({k,id})",['rs',sid]); pg.wait_for_timeout(9000); wr=pg.evaluate("()=>window.__w"); rs=bytes(sum(wr,[]))
    m5=re.match(rb'^\^XA\^MNN\^PW576\^LL(\d+)\^LH0,0\^FO0,0\^GFA,(\d+),(\d+),72,([0-9A-F]+)\^FS\^XZ\r\n$',rs,re.S)
    ok('اختبار 5: الإيصال بدون ضغط، بقطع ≤80 بايت',bool(m5) and len(m5.group(4))==2*int(m5.group(2)) and max(len(x) for x in wr)<=80,(len(rs),max(len(x) for x in wr) if wr else None))
    # 4) الزر القديم (ESC/POS) ما انتأثر: بيبعت بدون ^XA
    pg.evaluate("()=>{ window.__mode='generic'; window.__w=[]; BT.ch=null }"); pg.evaluate("(id)=>A.btPrint({id})",sid); pg.wait_for_timeout(2500); data2=bytes(sum(pg.evaluate("()=>window.__w"),[]))
    ok('زر «طابعة بلوتوث» القديم: لسا بيبعت ESC/POS (ESC @ ... GS v 0)، مش ZPL',data2[:2]==b'\x1b@' and b'^XA' not in data2[:20],data2[:10])
    # 5) بدون دعم بلوتوث: رسالة واضحة
    pg.evaluate("()=>{ Object.defineProperty(navigator,'bluetooth',{configurable:true,value:undefined}); window.__t=[]; const _t=toast; toast=function(x){ window.__t.push(String(x)); return _t.apply(this,arguments) } }"); pg.evaluate("(id)=>A.btPrintZ({id})",sid); pg.wait_for_timeout(500)
    ok('متصفح بدون بلوتوث (مثل سفاري): رسالة واضحة',any('البلوتوث غير مدعوم' in t for t in pg.evaluate("()=>window.__t")),pg.evaluate("()=>window.__t"))
    # 6) الزر موجود بشاشة الفاتورة
    pg.evaluate("(id)=>{ closeSheet(); A.sale({id}) }",sid); pg.wait_for_timeout(300)
    ok('أزرار زيبرا (طباعة + ضبط) موجودة بشاشة الفاتورة جنب القديم',pg.evaluate("()=>!!document.querySelector('[data-act=btPrintZ]')&&!!document.querySelector('[data-act=btZebraSetup]')&&!!document.querySelector('[data-act=btPrint]')"))
    print('errors',errs); print('PASS' if all(c for _,c,_ in R) and not errs else 'FAIL'); b.close()
