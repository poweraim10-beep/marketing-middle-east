# ربط SMS (سيرفر): بدون ويرانجلر، SQLite حقيقي بالذاكرة ومزوّد وهمي (يحتاج node 22+)
import subprocess,os
here=os.path.dirname(os.path.abspath(__file__))
r=subprocess.run(['node','--no-warnings',os.path.join(here,'srvsms.mjs')],capture_output=True,text=True,timeout=120)
print(r.stdout); print(r.stderr[-600:])
