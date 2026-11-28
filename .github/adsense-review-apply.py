from pathlib import Path
import re, html, json, posixpath, collections, subprocess
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
BASE='https://taha20054ta10-prog.github.io/Taha-Android-V2/'
ROOT=Path('.')
LEGAL={'about.html','contact.html','privacy.html'}
ADMIN={'admin.html','study-app-admin/index.html'}
KEEP={'home','school','library','apps'}
VOID=set('area base br col embed hr img input link meta param source track wbr'.split())
PROTECTED=re.compile(r'<script\b[^>]*\b(?:adsbygoogle|googlesyndication)[^>]*>[\s\S]*?</script\s*>|<script\b[^>]*>[^<]*adsbygoogle[^<]*</script\s*>|<meta\b[^>]*google-site-verification[^>]*>',re.I)
HIDE=re.compile(r'Download\s+Plus\s+PRO|Taha\s+Share\s+PRO|Taha\s+Sports\s+PRO|إمبراطورية التمويل|Funding\s+Empire\s+PRO',re.I)
def plain(s):return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',s)).split())
def esc(s):return html.escape(str(s),quote=True)
class N:
 def __init__(self,t,a,p,o,parent):self.t=t;self.a=dict(a);self.p=p;self.o=o;self.c=o;self.e=o;self.parent=parent;self.children=[]
class D(HTMLParser):
 def __init__(self,s):
  super().__init__(convert_charrefs=False);self.s=s;self.lines=[0]+[m.end() for m in re.finditer('\n',s)];self.nodes=[];self.stack=[];self.feed(s);self.close()
 def off(self):
  l,c=self.getpos();return self.lines[l-1]+c
 def handle_starttag(self,t,a):
  p=self.off();n=N(t,a,p,p+len(self.get_starttag_text()),self.stack[-1] if self.stack else None);self.nodes.append(n)
  if n.parent:n.parent.children.append(n)
  if t not in VOID:self.stack.append(n)
 def handle_startendtag(self,t,a):
  self.handle_starttag(t,a)
  if t not in VOID:self.stack.pop()
 def handle_endtag(self,t):
  for i in range(len(self.stack)-1,-1,-1):
   n=self.stack[i]
   if n.t==t:
    n.c=self.off();n.e=self.s.find('>',n.c)+1;del self.stack[i:];break
 def first(self,t):return next((n for n in self.nodes if n.t==t),None)
 def raw(self,n):return self.s[n.p:n.e]
 def inside(self,n):return self.s[n.o:n.c]
def patch(s,ed):
 last=len(s)
 for a,b,v in sorted(ed,key=lambda x:(x[0],x[1]),reverse=True):
  if b>last:raise ValueError('overlapping edits')
  s=s[:a]+v+s[b:];last=a
 return s
def attr(s,k,v):
 p=re.compile(r'\s'+re.escape(k)+r'\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s>]+)',re.I);x=' '+k+'="'+esc(v)+'"'
 return p.sub(lambda m:x,s,count=1) if p.search(s) else re.sub(r'\s*/?>$',lambda m:x+m.group(),s,count=1)
def meta(d,k):return next((n for n in d.nodes if n.t=='meta' and (n.a.get('name') or '').lower()==k),None)
def hide(s):
 d=D(s);ed=[]
 for n in d.nodes:
  if n.t!='article':continue
  h=next((x for x in d.nodes if n.o<=x.p<n.c and x.t=='h3'),None)
  if h and HIDE.search(plain(d.inside(h))):
   tag=attr(s[n.p:n.o],'data-review-hidden','true')
   if 'hidden' not in n.a:tag=tag[:-1]+' hidden>'
   ed.append((n.p,n.o,tag))
 return patch(s,ed)
def split(s):
 d=D(s);m=d.first('main');assert m and m.c>m.o
 home=[];extra=[];moved=set();removed=set();dups=0
 for n in m.children:
  raw=d.raw(n);ident=n.a.get('id','');cls=(n.a.get('class') or '').split()
  if ident=='home' and 'portal-hero' not in cls:continue
  if ident in KEEP:home.append(raw);continue
  if 'portal-more' in cls or ident.startswith('verified-'):
   if ident:removed.add(ident)
   continue
  if 'showcase' in cls:
   extra.append(attr(raw[:n.o-n.p],'data-review-hidden','true')+raw[n.o-n.p:]);continue
  if ident:moved.add(ident)
  moved.update(x.a['id'] for x in d.nodes if n.o<=x.p<n.c and x.a.get('id'))
  if ident=='site-latest-news':
   q=D(raw);seen=set();ed=[]
   for a in q.nodes:
    if a.t!='a':continue
    k=(a.a.get('href'),plain(q.inside(a)))
    if k in seen:ed.append((a.p,a.e,''));dups+=1
    else:seen.add(k)
   raw=patch(raw,ed).replace('class="taha-site-news-moving"','class="taha-review-menu"').replace('style="flex:1;min-width:0;overflow:hidden"','style="flex:1;min-width:0"')
  extra.append(raw)
 assert len(home)==4 and {'bots','videos','study-desk'}<=moved, 'Unexpected homepage structure'
 menu='<section class="container section"><h2>المزيد من طه أندرويد</h2><nav class="taha-review-menu"><a href="site-services.html#study-desk">المدرّس الذكي</a><a href="site-services.html#bots">البوتات</a><a href="site-services.html#videos">الفيديوهات</a><a href="site-services.html#site-latest-news">أخبار الموقع</a><a href="education-news.html">أخبار التربية</a><a href="site-services.html#articles">دليل الاستخدام</a><a href="contact.html">اتصل بنا</a></nav></section>'
 h=s[:m.o]+'\n'+'\n'.join(home)+'\n'+menu+'\n'+s[m.c:]
 v=s[:m.o]+'\n<section class="container section" id="services-home"><h1>خدمات طه أندرويد وأخبار الموقع</h1><p>المدرّس الذكي، أخبار الموقع، البوتات وفيديوهات الاستخدام.</p><a href="index.html">العودة للرئيسية</a></section>\n'+'\n'.join(extra)+'\n'+s[m.c:]
 for selector in ['#social-hub','#study-desk']:
  pat=r"(const\s+(\w+)\s*=\s*document\.querySelector\(['\"]"+re.escape(selector)+r"['\"]\);)"
  h=re.sub(pat,lambda m:m[1]+'\n  if (!'+m[2]+') return;',h)
 v=PROTECTED.sub('',v)
 v=re.sub(r'<script\b[^>]*\bsrc=["\']site\.js(?:\?[^"\']*)?["\'][^>]*>\s*</script>','',v,flags=re.I)
 v=re.sub(r'<title>.*?</title>','<title>خدمات وأخبار طه أندرويد | المدرّس الذكي والفيديوهات</title>',v,flags=re.S|re.I)
 q=D(v);ed=[]
 for n in q.nodes:
  if n.t=='meta' and (n.a.get('name')=='description' or n.a.get('property') in {'og:title','og:description','og:url'}):
   val={'og:title':'خدمات وأخبار طه أندرويد','og:description':'المدرّس الذكي والفيديوهات والبوتات وأخبار الموقع.','og:url':BASE+'site-services.html'}.get(n.a.get('property'),'تعرّف على المدرّس الذكي وفيديوهات الاستخدام والبوتات وأخبار موقع طه أندرويد.')
   ed.append((n.p,n.o,attr(v[n.p:n.o],'content',val)))
  if n.t=='link' and n.a.get('rel')=='canonical':ed.append((n.p,n.o,attr(v[n.p:n.o],'href',BASE+'site-services.html')))
  if n.t=='script' and n.a.get('type')=='application/ld+json':ed.append((n.p,n.e,''))
 v=patch(v,ed)
 h=h.replace('المتوفر وما قيد التطوير','التطبيقات المتاحة').replace('تصفّح التطبيقات المتاحة والمشاريع قيد التطوير.','تصفّح التطبيقات المتاحة للتحميل.')
 h=re.sub(r'<option\b[^>]*value="coming"[^>]*>.*?</option>','',h,flags=re.S)
 return hide(h),hide(v),moved,removed,dups
STYLE='<style id="taha-review-style">[data-review-hidden]{display:none!important}.taha-legal-links,.taha-review-menu{display:flex;flex-wrap:wrap;justify-content:center;gap:.5rem 1rem;padding:.75rem;line-height:1.6}.taha-legal-links a,.taha-review-menu a{display:inline-block;padding:.25rem;text-decoration:underline;overflow-wrap:anywhere}video{max-width:100%;height:auto}img{max-width:100%}@media(max-width:600px){.taha-legal-links a{min-height:44px;display:inline-flex;align-items:center}}</style>'
def local(p,u):
 if u.netloc and not (u.netloc=='taha20054ta10-prog.github.io' and u.path.startswith('/Taha-Android-V2/')):return None
 if u.scheme and u.scheme not in ('http','https'):return None
 if u.path.startswith('/Taha-Android-V2/'):q=u.path[len('/Taha-Android-V2/'):]
 elif u.path.startswith('/'):return None
 elif not u.path:return p
 else:q=posixpath.normpath(posixpath.join(posixpath.dirname(p),u.path))
 q=unquote(q)
 return 'index.html' if q in ('','.') else q
seen_titles=set();seen_desc=set()
def adjust(s,p,moved,removed):
 d=D(s);head=d.first('head');body=d.first('body');ed=[];rel='../'*(len(Path(p).parts)-1)
 if not head or not body:return s
 have=set()
 for n in d.nodes:
  if n.t=='a' and n.a.get('href'):
   try:u=urlsplit(n.a['href']);target=local(p,u)
   except ValueError:continue
   if target in LEGAL:have.add(target)
   if u.fragment and target in {'index.html','site-services.html'}:
    dest='site-services.html' if u.fragment in moved else 'index.html' if u.fragment in KEEP|{'contact'} else None
    if u.fragment in removed:new=rel+'video-all-grades.html'
    elif dest:new=('#' if dest==p else rel+dest+'#')+u.fragment
    else:new=None
    if new and new!=n.a['href']:ed.append((n.p,n.o,attr(s[n.p:n.o],'href',new)))
   if re.fullmatch(r'(?:\./)?media/[^\s<]+\.mp4',plain(d.inside(n)),re.I):ed.append((n.o,n.c,'شاهد الفيديو'))
 if p in ADMIN:return s
 if p not in LEGAL:ed.append((head.c,head.c,STYLE))
 if have!=LEGAL:
  f=d.first('footer');where=f.c if f else body.c
  nav='<nav class="taha-legal-links" aria-label="روابط التعريف والخصوصية">'+' '.join('<a href="'+rel+a+'">'+b+'</a>' for a,b in [('about.html','من نحن'),('contact.html','اتصل بنا'),('privacy.html','سياسة الخصوصية')])+'</nav>'
  ed.append((where,where,'\n'+nav+'\n'))
 t=d.first('title');h=d.first('h1');h1=plain(d.inside(h)) if h else ''
 old=plain(d.inside(t)) if t else '';new=old or (h1 or 'صفحة طه أندرويد')+' | طه أندرويد'
 if new in seen_titles:new=new.split('|')[0].strip()+' – المرجع '+Path(p).stem+' | طه أندرويد'
 seen_titles.add(new)
 if t and new!=old:ed.append((t.o,t.c,esc(new)))
 elif not t:ed.append((head.c,head.c,'<title>'+esc(new)+'</title>'))
 md=meta(d,'description');old=(md.a.get('content') or '').strip() if md else '';des=old or (h1 or new.split('|')[0])+' ضمن موقع طه أندرويد. تصفح محتوى الصفحة وروابطها.'
 if des in seen_desc:des=des.rstrip('… .')+' – '+new.split('|')[0].strip()+'.'
 if des in seen_desc:des+=' المرجع '+Path(p).stem+'.'
 seen_desc.add(des)
 if md and old!=des:ed.append((md.p,md.o,attr(s[md.p:md.o],'content',des)))
 elif not md:ed.append((head.c,head.c,'<meta name="description" content="'+esc(des)+'">'))
 if not meta(d,'viewport'):ed.append((head.c,head.c,'<meta name="viewport" content="width=device-width, initial-scale=1">'))
 for n in d.nodes:
  if n.t=='img' and 'alt' not in n.a:
   src=n.a.get('src') or n.a.get('data-src') or '';label=n.a.get('aria-label') or n.a.get('title') or ''
   if not label and re.search(r'(^|/)(icon|logo)\.',src,re.I):label='شعار طه أندرويد'
   if not label and n.parent and n.parent.t=='a':label=plain(d.inside(n.parent))
   if not label and 'cover' in src.lower():label='غلاف '+(h1 or new.split('|')[0].strip())
   ed.append((n.p,n.o,attr(s[n.p:n.o],'alt',label)))
 return patch(s,ed)
paths=[p for p in ROOT.rglob('*.html') if not any(x.startswith('.') for x in p.parts)]
before={p.as_posix():p.read_text(encoding='utf-8') for p in paths};pages=dict(before)
pages['index.html'],pages['site-services.html'],moved,removed,dups=split(before['index.html'])
for p in sorted(pages,key=lambda x:(x not in LEGAL,x!='index.html',x)):
 pages[p]=adjust(pages[p],p,moved,removed)
for p,s in before.items():
 for code in PROTECTED.findall(s):
  assert code in pages[p], 'Protected code changed: '+p
changes=[]
for p,s in pages.items():
 if before.get(p)!=s:Path(p).write_text(s,encoding='utf-8');changes.append(p)
p=Path('site.js');s=p.read_text();p.write_text(s.replace("const matchesStatus = filter.value === 'all' || item.dataset.status === filter.value;","const matchesStatus = !item.hasAttribute('data-review-hidden') && (filter.value === 'all' || item.dataset.status === filter.value);"),encoding='utf-8')
p=Path('site-paths.js');p.write_text(p.read_text().replace("'./#bots'","'site-services.html#bots'"),encoding='utf-8')
p=Path('sitemap.xml');s=p.read_text();ns='{http://www.sitemaps.org/schemas/sitemap/0.9}';existing={n.text for n in ET.fromstring(s).iter(ns+'loc')};extra=[]
for name in ['about.html','contact.html','privacy.html','site-services.html']:
 if BASE+name not in existing:extra.append('<url><loc>'+BASE+name+'</loc></url>')
if extra:s=s.replace('</urlset>','\n'+'\n'.join(extra)+'\n</urlset>')
ET.fromstring(s);p.write_text(s,encoding='utf-8')
p=Path('robots.txt');s=p.read_text()
if 'Sitemap: '+BASE+'sitemap.xml' not in s:p.write_text(s.rstrip()+'\nSitemap: '+BASE+'sitemap.xml\n')
docs={p:D(s) for p,s in pages.items()};ids={p:{n.a['id'] for n in d.nodes if n.a.get('id')} for p,d in docs.items()};missing=[];fragments=[];empty=[];videos=[];external=0;duplicates=[]
for p,d in docs.items():
 for k,v in collections.Counter(n.a['id'] for n in d.nodes if n.a.get('id')).items():
  if v>1:duplicates.append([p,k,v])
 for n in d.nodes:
  if n.t=='img' and not n.a.get('alt'):empty.append([p,n.a.get('src','')])
  for k in {'a':['href'],'link':['href'],'script':['src'],'img':['src'],'source':['src'],'video':['src','poster'],'iframe':['src']}.get(n.t,[]):
   v=n.a.get(k)
   if not v or v.startswith(('data:','mailto:','tel:','javascript:','blob:')):continue
   try:u=urlsplit(v);dest=local(p,u)
   except ValueError:continue
   if dest is None:external+=1;continue
   if Path(dest).is_dir():dest=posixpath.join(dest,'index.html')
   if not Path(dest).is_file():missing.append([p,v,n.t,k])
   elif u.fragment and n.t=='a' and dest in ids and unquote(u.fragment) not in ids[dest]:fragments.append([p,v])
   if n.t in {'source','video'} and k=='src' and u.path.lower().endswith('.mp4'):videos.append([p,v,Path(dest).exists()])
report={'pages':len(pages),'changed_html':len(changes),'duplicate_news_links_removed':dups,'moved_anchors':sorted(moved),'missing_local':missing,'missing_fragments':fragments,'empty_alt':empty,'duplicate_ids':duplicates,'local_mp4':videos,'external_references_not_tested':external,'changes':subprocess.check_output(['git','status','--short','--untracked-files=all'],text=True).splitlines(),'notes':['Static audit; external sites, JS-created links, browser playback and responsive layouts not live-tested.','No AdSense or verification tags removed from existing pages.','Hidden cards can be restored; direct detail pages remain accessible.','Confirm privacy language, child-directed ad settings and root-domain robots with site owner.']}
Path('ADSENSE-REVIEW-REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k in ('pages','changed_html','duplicate_news_links_removed')},ensure_ascii=False))
print('Missing local:',len(missing),'Missing fragments:',len(fragments),'Empty alt:',len(empty),'Duplicate IDs:',len(duplicates))
