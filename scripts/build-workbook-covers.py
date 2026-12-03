import json,pathlib,sys
import fitz
from PIL import Image
root=pathlib.Path(sys.argv[1]).resolve()
prefix=set(sys.argv[2:])
for b in json.loads((root/'_workbooks/catalog.json').read_text())['published']:
 g,s=b['grade'],b['slug']
 if prefix and g not in prefix: continue
 pdf=root/'original-notes'/g/(s+'.pdf')
 with fitz.open(pdf) as d:
  page=d[0]; p=page.get_pixmap(matrix=fitz.Matrix(0.75,0.75),alpha=False)
  im=Image.frombytes('RGB',(p.width,p.height),p.samples)
  target=pdf.with_suffix('.webp')
  im.save(target,format='WEBP',quality=82,method=6)
  print(g,s,len(d),pdf.stat().st_size,target.stat().st_size)
  figures=json.loads((root/'_workbooks'/g/(s+'.json')).read_text()).get('figures',[])
  for index,diagram_page in enumerate(d.pages(len(d)-len(figures),len(d)),1) if figures else ():
   boxes=(shape['rect'] for shape in diagram_page.get_drawings())
   box=next(rect for rect in boxes if abs(rect.width-441)<1 and abs(rect.height-355)<1)
   assert box.y1<810, f'Illustration outside safe print area: {g}/{s}'
   drawing=diagram_page.get_pixmap(matrix=fitz.Matrix(2,2),clip=box,alpha=False)
   Image.frombytes('RGB',(drawing.width,drawing.height),drawing.samples).save(
    pdf.with_name(f'{s}-diagram-{index}.webp'),format='WEBP',quality=90)
