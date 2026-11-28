import re, subprocess, pathlib, json
patt=re.compile(r'Funding[\s_-]*Empire|[إأا]مبراطوري[هة]\s*التمويل|dNO878uz0oQ|7708712618323791112',re.I)
extensions={'.html','.htm','.js','.mjs','.cjs','.css','.xml','.txt','.json','.md','.svg','.webmanifest','.yaml','.yml','.ts','.csv','.py','.sql'}
paths=[pathlib.Path(x) for x in subprocess.check_output(['git','ls-files','-z']).decode().split('\0') if x and not x.startswith(('.github/','tests/')) and pathlib.Path(x).suffix.lower() in extensions]
hits={}
for p in paths:
 s=p.read_text(encoding='utf-8')
 if patt.search(s):hits[str(p)]=len(patt.findall(s))
print('BEFORE_PUBLIC_SCAN',json.dumps(hits,ensure_ascii=False),flush=True)
assert set(hits)<= {'index.html','site-services.html','youtube.html'},'Unexpected references: '+str(hits)
protected=re.compile(r'<script\b[^>]*googlesyndication[^>]*>[\s\S]*?</script\s*>|<meta\b[^>]*google-site-verification[^>]*>',re.I)
article=re.compile(r'<article\b[^>]*>[\s\S]*?</article>',re.I)
for name in ['index.html','site-services.html','youtube.html']:
 p=pathlib.Path(name);old=p.read_text(encoding='utf-8');s=old
 if name in ['index.html','site-services.html']:
  s,n=re.subn(r",\n[ \t]*\{id:'(?:dNO878uz0oQ|7708712618323791112)', title:'[^']*'\}",'',s);assert n==2,(name,n)
 if name=='site-services.html':
  s,n=article.subn(lambda m:'' if patt.search(m[0]) else m[0],s)
  assert len(article.findall(old))-len(article.findall(s))==2
  s,n=re.subn(r'<button\b[^>]*\bdata-slide="8"[^>]*></button>','',s);assert n==1
  s,n=re.subn(r'(<span class="slide-count">[0-9]{2} / )09(</span>)',r'\g<1>08\2',s);assert n==8
 if name=='youtube.html':
  s=article.sub(lambda m:'' if patt.search(m[0]) else m[0],s)
  assert len(article.findall(old))-len(article.findall(s))==1
  s=s.replace(' وإمبراطورية التمويل.','.')
 assert not patt.search(s),(name,'residual')
 assert protected.findall(old)==protected.findall(s),(name,'protected')
 for bot in ['TahaAppsPlusPRO_bot','TahaHeartPRO_bot']:
  assert old.count(bot)==s.count(bot),(name,bot)
 if name=='site-services.html':
  for m in article.findall(old):
   if 'card service' in m and ('TahaAppsPlusPRO_bot' in m or 'TahaHeartPRO_bot' in m):assert m in s
 p.write_bytes(s.encode('utf-8'))
assert not any(patt.search(p.read_text(encoding='utf-8')) for p in paths)
assert pathlib.Path('assets/app-logos/funding-empire.webp').is_file()
print('AFTER_PUBLIC_SCAN',len(paths),'tracked text files; zero matches; image retained',flush=True)
