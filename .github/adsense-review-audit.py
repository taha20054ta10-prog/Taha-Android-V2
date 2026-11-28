from pathlib import Path
import collections, json, re, subprocess, posixpath
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
# Reuse the same source-preserving HTML parser, without running the updater.
src=Path('.github/adsense-review-apply.py').read_text()
exec(src.split('paths=[p for p in ROOT.rglob')[0])
base='eb788b5fffc2632e56d14a7d68b0c6cdbb55cbd7'
pages={p.as_posix():p.read_text(encoding='utf-8') for p in Path('.').rglob('*.html') if not any(x.startswith('.') for x in p.parts)}
docs={p:D(s) for p,s in pages.items()}
ids={p:{n.a['id'] for n in d.nodes if n.a.get('id')} for p,d in docs.items()}
missing=[];fragments=[];alt=[];empty=[];dupid=[];titles=collections.defaultdict(list);descs=collections.defaultdict(list);legal_missing=[];missing_meta=[];protected=[];video=[];extern=0
for p,d in docs.items():
 if p not in ADMIN:
  t=d.first('title');desc=meta(d,'description')
  if not t or not plain(d.inside(t)) or not desc or not desc.a.get('content') or not meta(d,'viewport'):missing_meta.append(p)
  if t:titles[plain(d.inside(t))].append(p)
  if desc:descs[desc.a.get('content')].append(p)
  have=set()
  for n in d.nodes:
   if n.t=='a' and n.a.get('href'):
    try:have.add(local(p,urlsplit(n.a['href'])))
    except ValueError:pass
  if LEGAL-have:legal_missing.append([p,sorted(LEGAL-have)])
 for k,v in collections.Counter(n.a['id'] for n in d.nodes if n.a.get('id')).items():
  if v>1:dupid.append([p,k,v])
 for n in d.nodes:
  if n.t=='img':
   if 'alt' not in n.a:alt.append([p,n.a.get('src')])
   elif not n.a.get('alt'):empty.append([p,n.a.get('src')])
  for k in {'a':['href'],'link':['href'],'script':['src'],'img':['src'],'source':['src'],'video':['src','poster'],'iframe':['src']}.get(n.t,[]):
   v=n.a.get(k)
   if not v or v.startswith(('data:','mailto:','tel:','javascript:','blob:')):continue
   try:u=urlsplit(v);dest=local(p,u)
   except ValueError:continue
   if dest is None:extern+=1;continue
   if Path(dest).is_dir():dest=posixpath.join(dest,'index.html')
   if not Path(dest).is_file():missing.append([p,v,n.t,k])
   elif u.fragment and n.t=='a' and dest in ids and unquote(u.fragment) not in ids[dest]:fragments.append([p,v])
   if n.t in {'video','source'} and k=='src' and u.path.lower().endswith('.mp4'):video.append([p,v,Path(dest).exists()])
 old=subprocess.run(['git','show',base+':'+p],capture_output=True,text=True,encoding='utf-8')
 if old.returncode==0:
  a=PROTECTED.findall(old.stdout);b=PROTECTED.findall(pages[p])
  if a!=b:protected.append(p)
 elif PROTECTED.findall(pages[p]):protected.append(p)
ns='{http://www.sitemaps.org/schemas/sitemap/0.9}';sx=ET.parse('sitemap.xml');locs=[x.text for x in sx.iter(ns+'loc')]
bad_sitemap=[v for v in locs if not v or not v.startswith(BASE) or not Path(unquote(v[len(BASE):]) or 'index.html').is_file()]
dup_sitemap=[v for v,n in collections.Counter(locs).items() if n>1]
r=json.loads(Path('ADSENSE-REVIEW-REPORT.json').read_text())
r.update({'final_static_audit':{'html_total':len(pages),'public_content_html':len(pages)-len(ADMIN),'missing_local':missing,'missing_fragments':fragments,'missing_alt':alt,'empty_alt':empty,'duplicate_ids':dupid,'missing_meta':missing_meta,'duplicate_titles':{k:v for k,v in titles.items() if len(v)>1},'duplicate_descriptions':{k:v for k,v in descs.items() if len(v)>1},'legal_missing':legal_missing,'protected_code_differences':protected,'sitemap_url_count':len(locs),'sitemap_missing_or_invalid':bad_sitemap,'sitemap_duplicate_urls':dup_sitemap,'local_mp4':video,'external_references_not_tested':extern}})
r['notes']=[n for n in r.get('notes',[]) if 'pending separately' not in n]
Path('ADSENSE-REVIEW-REPORT.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:len(v) if isinstance(v,(list,dict)) else v for k,v in r['final_static_audit'].items()},ensure_ascii=False))
