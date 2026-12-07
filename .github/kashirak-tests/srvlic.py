# شهادات ترخيص كاشيرك (سيرفر الأكاديمية): بدون ويرانجلر، SQLite حقيقي بالذاكرة (يحتاج node 22+)
import subprocess,os
here=os.path.dirname(os.path.abspath(__file__))
r=subprocess.run(['node','--no-warnings',os.path.join(here,'srvlic.mjs')],capture_output=True,text=True,timeout=120)
print(r.stdout); print(r.stderr[-600:])
