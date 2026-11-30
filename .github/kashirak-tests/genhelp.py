import base64, json, sys
from playwright.sync_api import sync_playwright
O='/home/claude/al/'
OUT='/home/claude/marketing-middle-east/kashirak/help/'
font=base64.b64encode(open('/home/claude/marketing-middle-east/kashirak/fonts/alexandria.woff','rb').read()).decode()
SEED="""()=>{const s=seed(); localStorage.setItem(KEY,JSON.stringify(s)); ['ksr-intro','ksr-land','ksr-biz-ob2','ksr-start-x'].forEach(k=>localStorage.setItem(k,'1')); localStorage.setItem('ksr-tour','done'); localStorage.setItem('ksr-orig2-t',String(Date.now()))}"""
X="window.X=(s,t)=>[...document.querySelectorAll(s)].find(e=>!t||e.textContent.includes(t))||null;"
RENT="""RKIND='dress'; A.rentOnGo({m:'full'}); ['فستان سهرة كحلي','فستان خطوبة وردي','فستان عرس أبيض'].forEach((n,k)=>S.dresses.push({id:S.nextId++,name:n,price:150+k*100,ins:0,img:'',code:String(10+k),size:['38','40','M'][k],color:'',note:''}));
 const D=S.dresses, t=Date.now(), mk=(i,nm,ph,ev,st)=>{ const r={id:S.nextId++,no:S.rentals.length+1,dressId:D[i].id,dname:D[i].name,cname:nm,cphone:ph,cidNo:'401234567',event:ev,pick:ymd(ymdT2(ev)-DAY),ret:ymd(ymdT2(ev)+DAY),price:D[i].price,ins:0,insDoc:'الهوية الأصلية',st,created:t,pays:[{ts:t,amt:100,m:'cash',k:'dep'}]}; if(st!=='booked'){ r.pays.push({ts:t,amt:D[i].price-100,m:'cash',k:'rent'}); r.idHeld=1 } S.rentals.push(r) };
 mk(0,'سارة محمد','0599111111',ymd(t-12*DAY),'back'); mk(0,'منى خالد','0599222222',ymd(t),'out'); mk(0,'هبة','0599333333',ymd(t+6*DAY),'booked'); mk(1,'ريم أحمد','0599444444',ymd(t+1*DAY),'booked'); save();"""
CARTON="const it=S.items[0]; it.name='عصير تفاح 250 مل'; it.price=2; it.cost=1.2; it.cartonSize=24; it.cartonPrice=40; it.qty=773; it.packs=[{n:'كرتونة كبيرة',q:240,p:380,big:1}]; save();"
RENT2=RENT+"""['بدلة زفاف ملكية','بدلة عروس دانتيل'].forEach((n,k)=>S.dresses.push({id:S.nextId++,name:n,cat:'suit',price:800+k*200,ins:0,img:'',code:String(20+k),size:['M','L'][k],color:'',note:''})); RCAT=''; save();"""
SPECS=[
 ('r_date','📅 البحث حسب التاريخ','شو الفاضي وشو المحجوز',RENT2+"A.openSub({s:'rent'}); A.rentTab({v:'date'});",[
  ("X('.rdq .seg')",'يوم أو فترة','دوّر بيوم المناسبة، أو من تاريخ لتاريخ'),
  ("X('.rdq .dq')",'تواريخ سريعة','اليوم، بكرة، وأيام الأسبوع بضغطة وحدة'),
  ("X('.rcat')",'الأقسام','الكل، فساتين السهرة، وبدل الزفاف كل قسم لحاله'),
  ("X('.ravt')",'المتاح والمحجوز','كل واحد بتبويب مع العدد'),
  ("X('.rdc.ok')",'فستان متاح','بصورته وسعره، و«احجزه» بيفتح الحجز على نفس اليوم'),
  ("X('.pdfb')",'ملف PDF','ابعت قائمة المتاح أو الحجوزات كملف')]),
 ('r_cat','👰 فساتين السهرة وبدل الزفاف','كل قسم لحاله',RENT2+"A.openSub({s:'rent'}); A.rentTab({v:'dress'});",[
  ("X('.addtwo')",'زرّين للإضافة','«إضافة فستان سهرة» و«إضافة بدلة زفاف»'),
  ("X('.rdin')",'شو الفاضي؟','اختار يوم المناسبة وبيترتبوا المتاح أول'),
  ("X('.rcat')",'الأقسام','الكل، السهرة، أو بدل الزفاف بس'),
  ("X('#view [data-act=dressRec]')",'الفستان','اضغط عليه: سجله، حجوزاته، وتقويمه')]),
 ('r_book2','⚡ الحجز السريع','تواريخ وشريط ودفع مقسّم',RENT2+"A.go({tab:'sell'}); A.dqSet({id:'rfEvent',v:ymd(Date.now()+3*DAY)});",[
  ("X('#view .dq')",'تاريخ بضغطة','اليوم، بكرة، أو أي يوم بالأسبوع'),
  ("X('[data-act=rfDur]').parentElement",'مدة الإيجار','يوم، يومين، أو أكثر بضغطة'),
  ("X('#rfAL')",'اختار من الشريط','المتاح والمحجوز، والسهرة والزفاف، كل واحد بتبويب'),
  ("X('[data-act=rfxAdd]')",'حجز عائلي','أكثر من فستان بنفس الحجز، لكل واحد سعره'),
  ("X('[data-act=rpM][data-m=split]').parentElement",'دفع مقسّم','جزء كاش وجزء تحويل بنفس السند')]),
 ('r_rcpt','🧾 تعديل سند الحجز','السند زي ما بدك',RENT2+"A.openSub({s:'rent'}); A.rcptEdit();",[
  ("X('[data-act=reStyle]').parentElement",'شكل السند','عصري، أو ورقي زي سند المحلات'),
  ("X('#reEn')",'الاسم بالإنجليزي','بيطلع تحت اسم المحل'),
  ("X('#rePh')",'جوال وواتساب','بيطلعوا بأيقوناتهم بالسند'),
  ("X('#reFb')",'فيسبوك وإنستغرام','صفحاتك بأيقوناتها'),
  ("X('#reClose')",'العبارة الختامية','مثال: دامت دياركم عامرة بالأفراح'),
  ("X('#reTerms')",'الشروط','كل شرط بسطر'),
  ("X('[data-act=rcptPrev]')",'معاينة','شوف السند قبل ما تحفظ')]),
 ('home','🏠 الرئيسية','كل محلك بنظرة وحدة',"A.go({tab:'home'})",[
  ("X('.greet')",'الترحيب والحساب','اسم المحل والمستخدم. اضغط عليه عشان حسابك والاشتراك'),
  ("X('.qgrid')",'أهم 9 اختصارات','بيع، ديون، أصناف، مصروفات، مشتريات، صندوق، تقارير.. بضغطة'),
  ("X('#view > .tiles')",'أرقام اليوم','الديون على الزبائن والمتوقع بالصندوق، اضغط أي رقم بيفتح تفاصيله'),
  ("X('.card','اقتراحات المدير')",'اقتراحات المدير الذكي','نصائح تلقائية: شو تطلب، تقارير جاهزة، ونسخة احتياطية'),
  ("X('.card','بحاجة لانتباهك')",'بحاجة لانتباهك','أصناف قرّبت تخلص أو تنتهي صلاحيتها')]),
 ('sell','🛒 البيع','بيعة كاملة بثواني',"A.go({tab:'sell'}); addToCart(S.items[0].id); addToCart(S.items[1].id); render(); const l=$('#live'); if(l) l.remove();",[
  ("X('#q')",'إضافة صنف','امسح الباركود بالكاميرا فوق، أو اكتب أول حرفين من اسمه'),
  ("X('[data-act=cart]').parentElement",'سلال متعددة','خدّم أكثر من زبون بنفس الوقت، كل زبون بسلة'),
  ("X('[data-act=inc]').parentElement",'العدد','زوّد أو نقّص الكمية، ولو في كرتونة بتختارها جنبه'),
  ("X('[data-act=lpAsk]')",'تعديل السعر','غيّر سعر صنف لهالبيعة بس'),
  ("X('#disc')",'خصم','خصم على الفاتورة كلها بالشيكل'),
  ("X('[data-act=pay]').parentElement",'طريقة الدفع','نقدي، تطبيق أو محفظة، دين على زبون، أو مقسّم'),
  ("X('#rcv')",'المبلغ المستلم','اكتب قديش دفعلك، والتطبيق بيحسب الباقي'),
  ("X('[data-act=checkout]')",'إتمام البيع','بتنحفظ البيعة وبينقص المخزون، وبتطلع الفاتورة')]),
 ('items','📦 الأصناف','بضاعتك كلها بمكان واحد',"A.go({tab:'items'})",[
  ("X('#iq')",'بحث','دوّر على أي صنف بالاسم أو الرقم'),
  ("X('[data-act=editItem]','إضافة صنف')",'إضافة صنف جديد','أهم زر: الاسم والباركود والأسعار والكمية'),
  ("X('[data-act=scan]')",'تعديل بالباركود','امسح أي صنف وبيفتحلك صفحته فورًا'),
  ("X('[data-act=importItems]')",'استيراد','ضيف أصنافك كلها مرة وحدة من ملف إكسل'),
  ("X('#view [data-act=editItem]','اندومي')",'الصنف','اضغط على أي صنف عشان تعدّله أو تشوف مبيعاته'),
  ("X('[data-act=priceWa]').parentElement",'قائمة الأسعار','ابعت أسعارك لزبائنك واتساب أو PDF')]),
 ('item1','🏷️ إضافة صنف: الأساسيات','كل الأسعار هون للحبة الوحدة',CARTON+"A.editItem({id:S.items[0].id})",[
  ("X('#fName')",'اسم الصنف','اسم المنتج زي ما بتعرفه، ومربع الصورة جنبه'),
  ("X('#fBar')",'الباركود','امسحه بـ«📷 مسح»، أو «＋ جديد» إذا ما إله باركود'),
  ("X('#fCost')",'سعر التكلفة','سعر شراء الحبة. منه بينحسب ربحك'),
  ("X('#fPrice')",'سعر البيع','سعر بيع الحبة للزبون'),
  ("X('#fQty')",'الكمية','قديش عندك هلأ، وبتنقص لحالها مع كل بيعة'),
  ("X('#fMin')",'نبّهني عند','لما توصل الكمية لهالرقم بيطلعلك تنبيه')]),
 ('item2','📦 الكرتونة والكبيرة','علّم «البيع بالكرتونة» وعبّي',CARTON+"A.editItem({id:S.items[0].id})",[
  ("X('#fCs')",'حبات الكرتونة','كم حبة بالكرتونة. مثال: 24'),
  ("X('#fCp')",'سعر الكرتونة','سعر بيع الكرتونة كاملة. مثال: 40 ₪'),
  ("X('#fBigN')",'الكبيرة: فيها كم كرتونة','إذا عندك كرتونة كبيرة. مثال: 10'),
  ("X('#fBigP')",'سعر الكبيرة','سعر بيعها كاملة. مثال: 380 ₪'),
  ("X('#fQB')",'كم كرتونة كبيرة','الكبيرة المسكّرة اللي عندك'),
  ("X('#fQC')",'كم كرتونة','الكراتين العادية برّا الكبيرة'),
  ("X('#fQP')",'كم حبة زيادة','الحبات الفرط من كرتونة مفتوحة'),
  ("X('#fQCh')",'المجموع','البرنامج بيحسبه لحاله بالحبة ✅')]),
 ('debts','📒 الديون','دفتر الديون بدون ورق',"A.go({tab:'debts'})",[
  ("X('#view .tile.debt')",'مجموع الديون','كل اللي إلك على الزبائن'),
  ("X('[data-act=debtNew]')",'دين مستعجل','سجّل دين بسرعة: المبلغ والاسم بس'),
  ("X('[data-act=addParty]')",'إضافة زبون','افتح حساب لزبون جديد بجواله'),
  ("X('#dq')",'بحث','دوّر على أي زبون بالاسم'),
  ("X('[data-act=dqF]').parentElement",'فلاتر','الكل، اللي عليهم، أو اللي إلهم رصيد'),
  ("X('[data-act=party]')",'حساب الزبون','اضغط عليه: سجّل دفعة، ضيف دين، أو ابعتله تذكير واتساب'),
  ("X('[data-act=debtList]').parentElement",'كشف الديون','كشف بكل الديون، أو ملف PDF')]),
 ('buy','🚚 المشتريات','استلام البضاعة من المورد',"A.openSub({s:'buy'})",[
  ("X('#view [data-act=addParty]')",'المورد','اختار المورد أو ضيف واحد جديد'),
  ("X('#pFind')",'الصنف','اكتب اسمه أو امسح الباركود'),
  ("X('#pUnit')",'بتشتري بالـ','حبة، كرتونة، كرتونة كبيرة، أو بالوزن'),
  ("X('#pQty')",'العدد','كم حبة أو كرتونة استلمت'),
  ("X('#pCost')",'سعر الوحدة','سعر الحبة أو الكرتونة حسب اختيارك'),
  ("X('[data-act=addBuy]')",'حفظ','بتنضاف الكمية للمخزون وبتتحدّث التكلفة')]),
 ('cash','💵 الصندوق','قديش لازم يكون معك',"A.openSub({s:'cash'})",[
  ("X('#view .tile.hl')",'المتوقع بالصندوق','المبيعات النقدية ناقص المصروفات والسحوبات'),
  ("X('#drAmt')",'سحب أو إيداع','لما تاخد أو تحط فلوس بالصندوق، سجّلها هون'),
  ("X('#cnt')",'العدّ الفعلي','عدّ الفلوس اللي بالصندوق واكتبها'),
  ("X('[data-act=closeDay]')",'إقفال الصندوق','بيسجّل الإقفال والفرق إذا في زيادة أو نقص')]),
 ('r_home','👗 رئيسية التأجير','شغل اليوم بنظرة',RENT+"A.go({tab:'home'})",[
  ("X('.qgrid')",'أهم 3 أزرار','حجز جديد، الحجوزات، الفساتين'),
  ("X('.rhome .rkpi')",'تأجير اليوم','تسليم اليوم، إرجاع اليوم، المتأخرة، والحجوزات الجاية'),
  ("X('.rtiles')",'أرقامك','مؤجّرة هلأ، الديون، ربح اليوم، دخل اليوم، وهويات عندك'),
  ("X('.card','الحجوزات الجاية')",'الحجوزات الجاية','اضغط أي حجز بيفتح تفاصيله')]),
 ('r_sell','📋 حجز جديد','الحجز بثواني',RENT+"A.go({tab:'sell'})",[
  ("X('#rfDress')",'الفستان','المحجوز بالأيام اللي اخترتها عليه ⛔'),
  ("X('#rfEvent')",'يوم المناسبة','الاستلام والإرجاع بيتحطوا لحالهم، واسم اليوم جنب التاريخ'),
  ("X('#rfAvail')",'فحص التوفّر','بيقولك إذا الفستان متاح أو لمين محجوز'),
  ("X('#rfName')",'الزبونة','الاسم الكامل، الجوال، ورقم الهوية'),
  ("X('#rfPrice')",'سعر الإيجار','والعربون جنبه'),
  ("X('.rpay')",'طريقة الدفع','نقدي أو تحويل (بنك فلسطين، جوال باي، بال باي) مع صورة الإشعار'),
  ("X('#rfInsDoc')",'الرهن','الهوية الأصلية وقت الاستلام، وتأمين نقدي إذا بدك'),
  ("X('[data-act=rentSave]')",'تأكيد الحجز','بيطلع سند قبض رسمي تبعته صورة على واتساب')]),
 ('r_items','👗 الفساتين','كل فساتينك وحالتها',RENT+"A.go({tab:'items'})",[
  ("X('.rdsrch')",'البحث بالتاريخ','اختار يوم المناسبة وبيطلعلك المتاح والمحجوز'),
  ("X('#view [data-act=dressEdit]')",'إضافة فستان','الاسم، الصورة، المقاس، اللون، والسعر'),
  ("X('#view [data-act=dressRec]')",'الفستان','اضغط عليه عشان سجله الكامل وتقويمه')]),
 ('r_dress','📅 سجل الفستان','كم مرة انلبس والأيام الفاضية',RENT+"A.go({tab:'items'}); A.dressRec({id:S.dresses[0].id})",[
  ("X('.rstats')",'إحصائياته','مرات اللبس، عدد الأشخاص، الدخل، والحجوزات الجاية'),
  ("X('.rcal .rch')",'الشهر','تنقّل بين الشهور بالأسهم'),
  ("X('.rcg')",'التقويم','أخضر فاضي، أصفر محجوز، أحمر عند الزبونة. اضغط يوم فاضي عشان تحجزه'),
  ("X('[data-act=rentBookOn]')",'احجز هالفستان','حجز جديد للفستان مباشرة')]),
 ('r_rent','🧾 تفاصيل الحجز','من الحجز لحد الإرجاع',RENT+"A.go({tab:'home'}); A.rentView({id:S.rentals[3].id})",[
  ("X('.rsteps')",'الخطوات الثلاث','الحجز والعربون، الاستلام، الإرجاع'),
  ("X('.redit')",'تعديل الحجز','التاريخ، الفستان، السعر، أو التمديد'),
  ("X('.rpc')",'تسجيل دفعة','الباقي ظاهر، وسند قبض لكل دفعة'),
  ("X('[data-act=rentOut]')",'تسليم الفستان','قبل المناسبة بيوم: الباقي + الهوية رهن'),
  ("X('.msgbar')",'تذكير الزبونة','واتساب أو SMS بموعد الاستلام')]),
 ('p_item','💊 صنف بالصيدلية','بيانات الدواء',"S.pharm=1; save(); A.editItem({id:S.items[0].id})",[
  ("X('#fKind')",'النوع','دواء، مستلزمات، تجميل..'),
  ("X('#fSci')",'الاسم العلمي','المادة الفعالة، عشان تلاقي البديل بسرعة'),
  ("X('#fConc')",'التركيز','مثال: 500 ملغ'),
  ("X('#fForm')",'الشكل','حبوب، شراب، كريم، إبر..'),
  ("X('#fShelf')",'الرف','وين محطوط بالصيدلية'),
  ("X('#fExp')",'تاريخ الانتهاء','التطبيق بينبهك قبل ما ينتهي'),
  ("X('#fLot')",'رقم التشغيلة','للتتبع والإرجاع'),
  ("X('#fFridge')",'بالثلاجة','للأدوية اللي بدها تبريد')]),
]
only=set(sys.argv[1:])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for key,title,sub,setup,marks in SPECS:
        if only and key not in only: continue
        pg=b.new_page(viewport={'width':390,'height':2400},device_scale_factor=2); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://localhost:8765/kashirak/index.html'); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1400)
        pg.evaluate("()=>{"+X+"closeSheet();LICREADY=false;"+setup+"}"); pg.wait_for_timeout(700)
        pg.evaluate("()=>{document.querySelectorAll('#toast').forEach(t=>t.classList.remove('show')); const f=document.querySelector('#fbTab'); if(f) f.style.display='none'}"); pg.wait_for_timeout(300)
        boxes=[pg.evaluate("()=>{"+X+"const e="+m[0]+"; if(!e) return null; const r=e.getBoundingClientRect(); return r.width?[r.left,r.top,r.width,r.height]:null}") for m in marks]
        items=[(m[1],m[2],bx) for m,bx in zip(marks,boxes) if bx]
        miss=[m[1] for m,bx in zip(marks,boxes) if not bx]
        ys=[bx[1] for _,_,bx in items]+[bx[1]+bx[3] for _,_,bx in items]
        top=max(0,min(ys)-90); bot=min(2400,max(ys)+50)
        if bot-top<520: bot=min(2400,top+520)
        shot=pg.screenshot(clip={'x':0,'y':top,'width':390,'height':bot-top})
        pg.close()
        im=base64.b64encode(shot).decode()
        mk=''
        for k,(t,d,bb) in enumerate(items):
            x,y,w,h=bb[0],bb[1]-top,bb[2],bb[3]
            small=w<90
            mk+=f'<i class="bx" style="left:{x-3}px;top:{y-3}px;width:{w+6}px;height:{h+6}px"></i><i class="mk" style="left:{(x+w/2-14) if small else (x+w-16)}px;top:{(y-32) if small else (y-14)}px">{k+1}</i>'
        lis=''.join(f'<li><i class="n">{k+1}</i><div><b>{t}</b><span>{d}</span></div></li>' for k,(t,d,_) in enumerate(items))
        H=bot-top
        html=f'''<html dir="rtl"><head><meta charset="utf-8"><style>@font-face{{font-family:A;src:url(data:font/woff;base64,{font})}}
        body{{margin:0;font-family:A,sans-serif;background:linear-gradient(170deg,#0B1B2B,#10263B 60%,#064E3B);width:440px;padding:0}}
        .hd{{padding:18px 22px 6px;color:#fff}}.brand{{font-weight:800;font-size:15px;opacity:.9}}.brand em{{color:#34D399;font-style:normal}}h1{{margin:2px 0 0;font-size:24px;color:#34D399}}.sub{{color:#CBD5E1;font-size:13.5px}}
        .ph{{position:relative;width:390px;height:{H}px;margin:12px auto 0;border-radius:22px;overflow:hidden;border:5px solid #1E3A5F;box-shadow:0 16px 40px rgba(0,0,0,.45)}}.ph img{{width:390px;height:{H}px;display:block}}
        .mk{{position:absolute;width:26px;height:26px;border-radius:50%;background:#EF4444;color:#fff;font-style:normal;font-weight:800;font-size:14px;display:grid;place-items:center;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.4);z-index:2}}
        .bx{{position:absolute;border:3px solid #EF4444;border-radius:12px;z-index:1}}
        ul{{list-style:none;margin:16px 18px 0;padding:0;display:flex;flex-direction:column;gap:8px}}li{{display:flex;gap:10px;background:#fff;border-radius:14px;padding:9px 12px;align-items:flex-start}}
        .n{{flex:none;width:26px;height:26px;border-radius:50%;background:#EF4444;color:#fff;font-style:normal;font-weight:800;display:grid;place-items:center;font-size:14px}}li>div>b{{display:block;font-size:15px;color:#0F172A}}li span{{font-size:13px;color:#334155;line-height:1.55}}
        .ft{{text-align:center;color:#94A3B8;font-size:12px;padding:14px 0 18px}}</style></head>
        <body><div class="hd"><div class="brand">كاشيرك <em>الذكي</em> · شرح بالصور</div><h1>{title}</h1><div class="sub">{sub}</div></div><div class="ph"><img src="data:image/png;base64,{im}">{mk}</div><ul>{lis}</ul><div class="ft">شركة ماركتنج الشرق الأوسط</div></body></html>'''
        pg=b.new_page(viewport={'width':440,'height':800},device_scale_factor=1.6); pg.set_content(html); pg.wait_for_timeout(300)
        png=O+f'h_{key}.png'; pg.screenshot(path=png,full_page=True); pg.close()
        print(key,'ok',len(items),'missing:',miss,errs[:2])
    b.close()
