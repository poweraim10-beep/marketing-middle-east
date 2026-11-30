import base64
from playwright.sync_api import sync_playwright
src=open('promo.py').read()
exec(src.split("P=[")[0])  # SEED,X,RENT2,PEND
exec("font="+src.split("font=")[1].split("with sync_playwright")[0])
CL="document.querySelectorAll('.hhint,#toast').forEach(e=>e.remove());"
B0=RENT2+" const T0=rToday(); const R=S.rentals; R[2].pick=T0; R[2].event=ymd(ymdT2(T0)+DAY); R[2].ret=ymd(ymdT2(T0)+2*DAY); R[3].pick=ymd(ymdT2(T0)+DAY); R[3].event=ymd(ymdT2(T0)+2*DAY); R[3].alt='تقصير 3 سم'; R[1].ret=ymd(ymdT2(T0)-1*DAY); S.rentCfg=Object.assign({},S.rentCfg,{lateFee:20,wg:'https://chat.whatsapp.com/x'}); S.dresses.forEach(d=>d.pcs=d.cat==='suit'?['طرحة','تاج','كفوف']:['طرحة','تاج','شنطة']); save(); closeSheet(); A.go({tab:'home'});"
P=[
 ('r01','📋','شغل اليوم بضغطة','مين بتستلم اليوم ومين بترجّع، والمتأخرات، وشو لازم يتجهز لبكرة، وكل واحد جنبه زر الشغلة مباشرة.',B0,'.twk',390),
 ('r02','⚡','اختصارات سريعة','دوّر بالهوية، حجوزات اليوم وبكرة، اختار يوم، عند الزبونات، المتأخرة، والهويات اللي عندك.',B0,'.rsc',390),
 ('r03','📦','قطع الحجز وصورة التسليم','الطرحة والتاج والشنطة… أو الجاكيت والقميص والربطة. علّم شو طلع، وصوّر الفستان قبل ما يطلع.',B0+"A.rentOut({id:S.rentals[2].id});",'#sheet .rxc',390),
 ('r04','🔎','فحص الإرجاع وغرامة تلقائية','شو رجع وشو ناقص، وأزرار سريعة للبقع والشقوق، وغرامة التأخير بتنحسب لحالها بعدد الأيام.',B0+"A.rentBack({id:S.rentals[1].id}); setTimeout(()=>{X('#pcsBack .pcc','شنطة').click(); X('.dmgq .pcc','بقعة').click()},200);",'#sheet .rxc',390),
 ('r05','📤','حجوزات اليوم وبكرة للعمال','زر واحد بيرتّب حجوزات اليوم أو بكرة، فساتين السهرة لحال والبدل لحال، وبيبعتها لمجموعة العمال.',B0+"A.wkSend({d:ymd(ymdT2(rToday())+DAY)});",None,390),
 ('r06','🪪','دوّر بالهوية أو الجوال','اكتب رقم الهوية أو الجوال وبتطلع كل حجوزات الزبونة، وإذا هويتها محفوظة عندك.',B0+"A.idFind({}); setTimeout(()=>{const i=document.querySelector('#idq'); i.value='4012'; i.dispatchEvent(new Event('input',{bubbles:true}))},150);",None,390),
 ('r07','👗','اختيار الفستان بشاشة كاملة','كل الفساتين والبدل بصورها، والمحجوز عليه علامة، وبتختار أكتر من فستان لنفس الوصل.',B0+"A.go({tab:'sell'}); setTimeout(()=>A.rpkOpen({}),300);",None,390),
 ('r08','🧾','صفحة حجز مرتبة','المواعيد، والحساب بثلاث أرقام واضحة، والزر الأساسي كبير، والباقي أزرار صغيرة مرتبة.',B0+"A.rentView({id:S.rentals[2].id});",None,390),
]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for key,ico,t,d,setup,focus,W in P:
        pg=b.new_page(viewport={'width':W,'height':844 if W<500 else 760},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1400)
        pg.evaluate("()=>{"+X+"closeSheet();LICREADY=false;"+setup+"}"); pg.wait_for_timeout(1100)
        pg.evaluate("()=>{"+CL+"}")
        if focus: pg.evaluate(f"()=>{{const e=document.querySelector('{focus}'); if(e) e.scrollIntoView({{block:'center'}})}}"); pg.wait_for_timeout(400)
        shot=base64.b64encode(pg.screenshot()).decode(); pg.close()
        q=b.new_page(viewport={'width':540,'height':900},device_scale_factor=2); q.set_content(card(key,ico,t,d,shot,480 if W>500 else 330,0)); q.wait_for_timeout(300)
        q.screenshot(path=f'{key}.png',full_page=True); q.close(); print(key,errs[:1])
    b.close()
