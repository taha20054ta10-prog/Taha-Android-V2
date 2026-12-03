"""Keep old URLs intact and point their readers to the revised files when present."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]/'original-notes'
subs={'social6':'social','science6':'science','arabic-grammar6':'grammar','english6-practice':'english'}
for old,new in subs.items():
 p=root/(old+'.html'); target=root/'primary-6'/(new+'.html')
 if not target.is_file(): continue
 s=p.read_text()
 s=re.sub(r'<!-- taha-revised -->.*?<!-- /taha-revised -->','',s,flags=re.S)
 banner=f'<!-- taha-revised --><p class="taha-revised-banner" style="margin:12px auto;padding:10px 18px;max-width:60rem;text-align:center;background:#e7f4ef;border:1px solid #bbdacd;border-radius:8px;color:#143c31">هذه النسخة السابقة محفوظة. <a href="primary-6/{new}.html" style="color:#07594e;font-weight:800">افتح الملزمة الموسّعة بتصميمها الجديد</a>.</p><style>@media print{{.taha-revised-banner{{display:none!important}}}}</style><!-- /taha-revised -->'
 i=s.find('<body>')
 if i>=0:i+=len('<body>')
 else:
  mat=re.search(r'<(?:nav|div)\s+class="pdfbar"',s)
  assert mat,old
  i=mat.start()
 p.write_text(s[:i]+banner+s[i:])
