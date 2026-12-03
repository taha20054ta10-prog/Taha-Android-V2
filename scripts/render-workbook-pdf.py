import sys, json, html, pathlib
import re
import fitz
src,out=map(pathlib.Path,sys.argv[1:3])
def e(x):
 if isinstance(x,list): x='\n'.join(str(z) for z in x)
 return html.escape(str(x),quote=True).replace('\n','<br>')
d=json.loads(src.read_text())
title=e(d['title']);grade=e(d['grade']); year=e(d.get('year','٢٠٢٦–٢٠٢٧'))
body=f'''<!doctype html><html lang="ar" dir="rtl"><meta charset=utf-8><title>{title} | طه برو</title><style>
@page{{size:A4;margin:16mm 15mm 17mm}}*{{box-sizing:border-box}}body{{margin:0;color:#142643;font:14pt/1.55 "Noto Sans Arabic",sans-serif}}h1,h2,h3,p{{margin:0}}h1{{font-size:39pt}}h2{{font-size:24pt}}h3{{font-size:17pt}}p{{margin:2px 0 5px}}section{{break-after:page}}section:last-child{{break-after:auto}}.cover{{height:258mm;padding:17mm 13mm;position:relative;background:#122541;color:white;border:3mm solid #ceaa60}}.cover h1{{margin:13mm 0 3mm;line-height:1.34}}.cover .brand{{font-weight:bold;color:#f5d78c}}.credit{{position:absolute;bottom:14mm;right:13mm;left:13mm;border-top:.5mm solid #ceaa60;padding-top:5mm}}svg{{display:block;width:82mm;height:61mm;margin:17mm auto 0}}header{{border-bottom:.65mm solid #ceaa60;margin-bottom:5mm;padding-bottom:4mm}}header small{{color:#22595a;font-weight:bold}}article{{break-inside:avoid;border:.3mm solid #ccd8e5;border-right:1mm solid #2d7273;border-radius:3mm;padding:3mm 4mm;margin-bottom:4mm}}.example,.practice{{border-radius:2mm;padding:1mm 3mm}}.example{{background:#edf6f5}}.practice{{background:#faf4e5}}.answers{{break-inside:avoid;margin-bottom:6mm}}li{{margin-bottom:1mm}}.small{{font-size:11pt;color:#405674}}a{{color:#224e69}}
</style><body>
<section class="cover"><div class="brand">المكتبة الدراسية طه برو</div><h1>{title}</h1><p>{grade} | {year}</p><p>شرح مختصر، أمثلة، تمارين وحلول</p>
<svg viewBox="0 0 280 200" aria-hidden="true"><rect x="18" y="20" width="244" height="160" rx="30" fill="#2a5b65"/><path d="M140 148Q85 117 38 138V59Q91 42 140 74Q187 42 242 59V138Q191 117 140 148Z" fill="#f5d78c"/><path d="M140 75V148M63 82Q93 74 116 88M63 104Q93 96 116 110M164 88Q189 74 218 82M164 110Q189 96 218 104" fill="none" stroke="#18324e" stroke-width="6" stroke-linecap="round"/></svg>
<div class="credit">إعداد وإشراف: <strong>طه علي الزرجاوي</strong><br>المنفّذ والناشر: <strong>طه أندرويد</strong></div></section>
<section><header><small>دليل الطالب</small><h2>فهرس الملزمة</h2></header><p>اقرأ الفكرة، تابع المثال، وحاول حل التدريب قبل فتح مفتاح الإجابات.</p><ol>'''
for u in d['units']: body+=f'<li>{e(u["title"])}</li>'
body+=f'</ol><p class=small>{e(d.get("edition_note","ملزمة تعليمية أصلية مساندة، وليست نسخة من الكتاب المدرسي."))}</p><ul>'
for s in (d.get('sources',[]) if d.get('public_sources',True) else []): body+=f'<li><a href="{html.escape(s["url"],quote=True)}">{e(s["title"])}</a></li>'
body+='</ul></section>'
answers=[]
lesson_chunk=2 if d.get('starter_reader') else 3
for i,u in enumerate(d['units'],1):
 ts=u['topics']
 for start in range(0,len(ts),lesson_chunk):
  body+=f'<section><header><small>الفصل / الوحدة {i}'+(' / تابع' if start else '')+f'</small><h2>{e(u["title"])}</h2></header>'
  for j,t in enumerate(ts[start:start+lesson_chunk],start+1):
   body+=f'<article><h3>{j}. {e(t["title"])}</h3><p>{e(t["explain"])}</p><p class=example><b>مثال:</b> {e(t["example"])}</p><p class=practice><b>جرّب:</b> {e(t["practice"])}</p></article>'
  body+='</section>'
 answers.append((u['title'],[t['answer'] for t in ts]))
for start in range(0,len(answers),3):
 body+='<section><header><small>راجع تدريبك</small><h2>مفتاح الإجابات</h2></header>'
 for ut,ans in answers[start:start+3]:
  body+=f'<div class=answers><h3>{e(ut)}</h3><ol>'+''.join(f'<li>{e(x)}</li>' for x in ans)+'</ol></div>'
 body+='</section>'
figures=d.get("figures",[])
figure_sections={}
for figure in figures:
 figure_sections[body.count("<section")]=figure["kind"]
 body+='<section><header><small>المراجعة البصرية</small><h2>'+e(figure['title'])+'</h2></header><p>'+e(figure['intro'])+'</p>'+"".join("<p>"+e(prompt)+"</p>" for prompt in figure['prompts'])+"</section>"
out.parent.mkdir(parents=True,exist_ok=True)
preview=out.with_suffix('.print.html');preview.write_text(body+'</body></html>')
sections=re.findall(r"<section[^>]*>.*?</section>",body,re.S)
size=fitz.paper_rect('a4')
basefont=fitz.Archive('/usr/share/fonts/truetype/noto')
css="""@font-face{font-family:arabic;src:url(NotoSansArabic-Regular.ttf)} @font-face{font-family:arabic;src:url(NotoSansArabic-Bold.ttf);font-weight:bold}
body{font-family:arabic;font-size:13pt;line-height:1.46;color:#142643;direction:rtl;text-align:right;} section,div,h1,h2,h3,p,li,header,article{direction:rtl;text-align:right;} h1{font-size:34pt;} h2{font-size:23pt;} h3{font-size:16pt;margin:0 0 3pt;} p{margin:0 0 5pt;} header{border-bottom:2px solid #ceaa60;margin-bottom:12pt;} article{padding:8pt;background:#f2f7fb;margin-bottom:8pt;} .example{background:#e4f1ee;padding:3pt;} .practice{background:#f6efdf;padding:3pt;} .cover{font-size:16pt;} .brand{color:#866620;font-weight:bold;} .credit{margin-top:145pt;} small,.small{color:#365f63;}"""
tmp=out.with_suffix('.base.pdf')
writer=fitz.DocumentWriter(str(tmp))
page_count=0; visual={}
for idx,sec in enumerate(sections):
 sec=re.sub(r"<svg.*?</svg>","",sec,flags=re.S)
 section_css=css
 if d.get('starter_reader') and '<article>' in sec:
  section_css+=' body{font-size:16pt;line-height:1.58} h3{font-size:19pt}'
 if d.get('compact_answers') and '<div class=answers>' in sec:
  section_css+=' body{font-size:12pt;line-height:1.33} h3{font-size:14pt} ol{margin-top:1pt;margin-bottom:6pt}'
 story=fitz.Story('<html dir="rtl"><body dir="rtl">'+str(sec)+'</body></html>',user_css=section_css,archive=basefont)
 if '<h3>' in sec and ('أشكال مسطحة ومجسمات ومواقع' in sec or 'الأشكال المستوية</h3>' in sec):
  visual[page_count]='shapes'
 if 'أجزاء النبات' in sec and 'جسم الإنسان' in sec:
  visual[page_count]='plant'
 if idx in figure_sections: visual[page_count]=figure_sections[idx]
 more=1
 while more:
  dev=writer.begin_page(size)
  if idx==0:
   # Background for the cover is added on the final pass.
   rect=fitz.Rect(68,145,size.width-68,size.height-70)
  else: rect=fitz.Rect(44,45,size.width-44,size.height-47)
  more,_=story.place(rect)
  story.draw(dev)
  writer.end_page()
  page_count+=1
writer.close()
def draw_review_diagram(pg,box,label):
 teal=(.08,.37,.40);navy=(.10,.16,.28);gold=(.73,.45,.12);muted=(.52,.61,.68)
 pg.draw_rect(box,color=(.77,.85,.85),width=1,fill=(.96,.98,.97))
 def pt(x,y): return fitz.Point(box.x0+x,box.y0+y)
 def line(x,y,u,v,col=navy,w=2,dashes=None):
  pg.draw_line(pt(x,y),pt(u,v),color=col,width=w,dashes=dashes)
 def arrow(x,y,u,v,col=teal):
  import math
  line(x,y,u,v,col,3)
  angle=math.atan2(v-y,u-x)
  for a in (-.55,.55):
   line(u,v,u-13*math.cos(angle+a),v-13*math.sin(angle+a),col,3)
 def mark(x,y,label):
  pg.draw_circle(pt(x,y),12,color=teal,width=1.6,fill=(1,1,1))
  pg.insert_text(pt(x-3,y+4),str(label),fontsize=12,color=navy)
 if label=='coordinate':
  cx,cy,step=220,185,38
  for i in range(-3,4):
   line(cx+i*step,52,cx+i*step,314,(.80,.88,.89),.6)
   line(106,cy+i*step,334,cy+i*step,(.80,.88,.89),.6)
  arrow(85,cy,354,cy,navy);arrow(cx,316,cx,40,navy)
  line(cx-2*step,cy+3*step,cx+1.2*step,cy-3.4*step,teal,3)
  for x,y in [(-1,-1),(0,1),(1,3)]:
   xpos,ypos=cx+x*step,cy-y*step
   pg.draw_circle(pt(xpos,ypos),4,color=gold,fill=gold,width=1)
   pg.insert_text(pt(xpos+8,ypos+14),f'({x}, {y})',fontsize=11,color=navy)
  pg.insert_text(pt(358,cy+4),'x',fontsize=13,color=navy)
  pg.insert_text(pt(cx+10,43),'y',fontsize=13,color=navy)
 elif label=='reflection':
  line(46,250,395,250,navy,4)
  for x in range(55,390,19): line(x,251,x+9,261,muted,1)
  line(220,52,220,250,muted,1.6,'[6 5] 0')
  arrow(93,122,220,250);arrow(220,250,347,122)
  line(220,233,237,233,navy,1);line(237,233,237,250,navy,1)
  mark(184,181,1);mark(257,181,2)
  pg.insert_text(pt(165,302),'i = r',fontsize=25,color=navy)
 elif label=='thin-lens':
  cx,y,f=220,179,75
  line(33,y,407,y,muted,1.5)
  line(cx,51,cx,306,teal,2)
  for yy,sign in ((51,1),(306,-1)):
   line(cx-10,yy+10*sign,cx,yy,teal,2)
   line(cx+10,yy+10*sign,cx,yy,teal,2)
  objx,imgx,oh=70,370,77
  arrow(objx,y,objx,y-oh,navy);arrow(imgx,y,imgx,y+oh,navy)
  arrow(objx,y-oh,cx,y-oh,gold);arrow(cx,y-oh,imgx,y+oh,gold)
  arrow(objx,y-oh,cx,y,teal);arrow(cx,y,imgx,y+oh,teal)
  for x,tag in [(cx-f,'F'),(cx+f,'F'),(objx,'2F'),(imgx,'2F')]:
   line(x,y-3,x,y+4,navy,2)
   pg.insert_text(pt(x+6 if x==imgx else x-5,y+18),tag,fontsize=10,color=navy)
 elif label=='reading-traces':
  for y,kind in [(85,1),(180,2),(275,3)]:
   mark(390,y,kind)
   for yy in (y-25,y+25): line(43,yy,346,yy,muted,1,'[2 4] 0')
   if kind==1:
    line(56,y,332,y,teal,3,'[6 5] 0')
   else:
    import math
    points=[pt(56+i*4,y+(14*math.sin(i/7) if kind==2 else abs(i%16-8)*4-16)) for i in range(70)]
    pg.draw_polyline(points,color=teal,width=2,dashes='[6 5] 0')
 elif label=='parabola-tangent':
  cx,cy,scale=220,263,44
  for i in range(-2,3):
   line(cx+i*scale,53,cx+i*scale,312,(.80,.88,.89),.6)
  for i in range(-1,5):
   line(96,cy-i*scale,344,cy-i*scale,(.80,.88,.89),.6)
  arrow(88,cy,365,cy,navy);arrow(cx,315,cx,37,navy)
  def fx(x,y):return (cx+x*scale,cy-y*scale)
  points=[fx(t/20,(t/20)**2) for t in range(-43,44)]
  for (x,y),(u,v) in zip(points,points[1:]):line(x,y,u,v,teal,2)
  x,y=fx(0,-1);u,v=fx(2.55,4.1);line(x,y,u,v,gold,2.3)
  x,y=fx(1,1);pg.draw_circle(pt(x,y),4,color=navy,fill=navy)
  for xx,yy,tag in [(x+8,y+15,'(1, 1)'),(366,cy+4,'x'),(cx+9,43,'y'),(66,86,'y = x^2'),(336,108,'y = 2x - 1')]:
   pg.insert_text(pt(xx,yy),tag,fontsize=12,color=navy)
 elif label=='vector-components':
  x0,y0,x1,y1=100,264,292,120
  arrow(75,y0,368,y0,navy)
  arrow(x0,280,x0,55,navy)
  arrow(x0,y0,x1,y0,gold)
  arrow(x1,y0,x1,y1,gold)
  arrow(x0,y0,x1,y1,teal)
  for x in (148,196,244,292): line(x,y0-3,x,y0+3,navy,1)
  for y in (216,168,120): line(x0-3,y,x0+3,y,navy,1)
  for x,y,label in [(377,y0+5,'x'),(x0-8,49,'y'),(175,y0+29,'4 m'),(x1+13,205,'3 m'),(174,171,'5 m')]:
   pg.insert_text(pt(x,y),label,fontsize=15,color=navy)
 elif label=='number-line':
  for y,right,closed in [(106,328,False),(251,328,True)]:
   arrow(72,y,382,y,navy)
   for x,n in [(125,'-2'),(175,'-1'),(225,'0'),(275,'1'),(325,'2')]:
    line(x,y-7,x,y+7,navy)
    pg.insert_text(pt(x-4,y+26),n,fontsize=11,color=navy)
   line(125,y,325,y,teal,5)
   pg.draw_circle(pt(125,y),7,color=teal,fill=teal,width=2)
   pg.draw_circle(pt(325,y),7,color=teal,fill=teal if closed else (1,1,1),width=2)
  mark(40,106,1);mark(40,251,2)
 elif label=='resistors':
  def resistor(x,y,u,name):
   line(x,y,x+13,y,navy)
   pg.draw_rect(fitz.Rect(pt(x+13,y-11),pt(u-13,y+11)),color=teal,width=2,fill=(.9,.98,.97))
   line(u-13,y,u,y,navy)
   pg.insert_text(pt(x+23,y+4),name,fontsize=12,color=navy)
  def source(x,y,u):
   c=(x+u)/2
   line(x,y,c-5,y,navy);line(c+5,y,u,y,navy)
   line(c-5,y-13,c-5,y+13,navy);line(c+5,y-7,c+5,y+7,navy)
  mark(47,82,1);mark(47,247,2)
  for x in (100,356): line(x,67,x,128,navy)
  resistor(100,67,228,'R1');resistor(228,67,356,'R2')
  source(100,128,356)
  for x in (100,356): line(x,193,x,309,navy)
  resistor(100,193,356,'R1');resistor(100,249,356,'R2')
  source(100,309,356)
  for x in (100,356):
   pg.draw_circle(pt(x,249),4,color=navy,fill=navy,width=1)
 else:
  arrow(91,63,220,177);arrow(347,62,220,177)
  arrow(220,177,282,290);arrow(282,290,321,318)
  for x,y,n in [(93,110,1),(344,110,2),(188,179,3),(284,252,4)]: mark(x,y,n)

with fitz.open(tmp) as doc:
 cover=doc[0]
 cover.draw_rect(fitz.Rect(25,25,size.width-25,size.height-25),color=(.65,.49,.22),width=2,fill=(.98,.96,.90),overlay=False)
 cover.draw_rect(fitz.Rect(30,30,size.width-30,91),color=None,fill=(.07,.15,.26))
 ink=(.1,.32,.36); gold=(.84,.69,.36); y=max(330,max((b[3] for b in cover.get_text("blocks") if b[3]<420),default=310)+17); x=size.width/2
 cover.draw_rect(fitz.Rect(x-75,y-12,x+75,y+79),color=ink,fill=ink,width=2)
 cover.draw_polyline([(x-54,y+10),(x-26,y+7),(x,y+17),(x+26,y+7),(x+54,y+10),(x+54,y+57),(x+26,y+54),(x,y+64),(x-26,y+54),(x-54,y+57),(x-54,y+10)],color=gold,width=3)
 cover.draw_line((x,y+16),(x,y+63),color=gold,width=2)
 for yy in (22,32,42):
  cover.draw_line((x-45,y+yy),(x-12,y+yy+3),color=gold,width=1)
  cover.draw_line((x+12,y+yy+3),(x+45,y+yy),color=gold,width=1)
 for ix,label in visual.items():
  pg=doc[ix]
  last=max((b[3] for b in pg.get_text('blocks')),default=0)
  if label in ('coordinate','reflection','rivers','resistors','thin-lens','number-line','vector-components','parabola-tangent','reading-traces'):
   box=fitz.Rect(77,max(last+34,285),518,max(last+34,285)+355)
   draw_review_diagram(pg,box,label)
   continue
  if last>655: continue
  y=max(605,last+27); teal=(.09,.36,.38); navy=(.13,.23,.34); gold=(.89,.60,.25)
  pg.draw_rect(fitz.Rect(70,y-20,525,y+105),color=(.77,.85,.85),width=1,fill=(.96,.98,.97))
  if label=='shapes':
   pg.draw_circle((166,y+42),26,color=teal,fill=(.80,.91,.90),width=2)
   pg.draw_rect(fitz.Rect(276,y+16,329,y+69),color=teal,fill=(.80,.91,.90),width=2)
   pg.draw_polyline([(409,y+69),(463,y+69),(436,y+14),(409,y+69)],color=teal,fill=(.80,.91,.90),width=2)
  elif label=='plant':
   x=297
   pg.draw_line((105,y+68),(491,y+68),color=gold,width=3)
   pg.draw_line((x,y+70),(x,y+5),color=teal,width=5)
   pg.draw_oval(fitz.Rect(x-55,y+23,x-2,y+44),color=teal,fill=(.58,.80,.66),width=2)
   pg.draw_oval(fitz.Rect(x+2,y+12,x+55,y+34),color=teal,fill=(.58,.80,.66),width=2)
   for dx in (-30,-13,13,30):
    pg.draw_line((x,y+68),(x+dx,y+94),color=navy,width=1.5)
 for n,pg in enumerate(doc,1):
  pg.insert_text((size.width/2-10,size.height-21),f"{n} / {len(doc)}",fontname='helv',fontsize=9,color=(.27,.37,.47))
 doc.subset_fonts()
 doc.save(out,garbage=4,deflate=True)
tmp.unlink()
with fitz.open(out) as doc:
 assert all(594<q.rect.width<597 and 840<q.rect.height<844 for q in doc)
 assert all(len(q.get_text().strip())>18 for q in doc)
 print(out, len(doc),'A4 pages, no blank pages')
