"""Style the library's established long workbooks without changing their PDF bytes."""
from pathlib import Path
from html import escape
import re,json
import fitz
from PIL import Image

OUT=Path(__file__).resolve().parents[1]/'original-notes'
BASE='https://taha20054ta10-prog.github.io/Taha-Android-V2/original-notes/'
BOOKS={
 'math6':('ملزمة الرياضيات','تسعة فصول مع أمثلة وتمارين واختبارات محلولة.',75,[
   ('جمع الأعداد الصحيحة','إذا كانت الإشارتان متشابهتين نجمع القيم المطلقة ونبقي الإشارة. مثال: سالب ٣ زائد سالب ٤ يساوي سالب ٧.','p5'),
   ('طرح عدد سالب','نضيف معكوس العدد المطروح. مثال: ٤ ناقص سالب ٢ يساوي ٦.','p6'),
   ('معادلة الجمع','نطرح القيمة نفسها من الطرفين. مثال: إذا كان س + ٣ = ٩، فإن س = ٦.','p15'),
   ('قسمة الكسور الاعتيادية','نضرب الكسر الأول في مقلوب المقسوم عليه غير الصفري. مثال: نصف ÷ ربع = ٢.','p22'),
   ('تحويل كسر إلى نسبة مئوية','نضرب قيمة الكسر في ١٠٠ ونكتب علامة %. مثال: الربع = ٢٥%.','p37')]),
 'islamic6-book':('ملزمة القرآن الكريم والتربية الإسلامية','شرح أحكام التلاوة ودروس الوحدات الخمس، مع تطبيقات واختبارات محلولة.',50,[
   ('اللام الشمسية والقمرية','تُكتب اللام في الحالتين، فننطقها في القمر ولا ننطقها قبل الحرف الشمسي في الشَّمس.','p4'),
   ('بداية السنة الهجرية','تبدأ السنة الهجرية بشهر محرّم.','p8'),
   ('حسن الجوار','أمتنع عن إزعاج الجار، وأبادره بالسلام وأساعده عند الحاجة بما أقدر عليه.','p12'),
   ('آداب المسجد','أدخل بهدوء، وأحافظ على نظافة المكان، ولا أزعج المصلين.','p15'),
   ('وجوب الحج','الحج واجب على المسلم المستطيع مرة في العمر.','p35')]),
}
num=lambda x:str(x).translate(str.maketrans('0123456789.','٠١٢٣٤٥٦٧٨٩٫'))
for slug,(title,scope,pages,questions) in BOOKS.items():
 p=OUT/(slug+'.html');pdf=p.with_suffix('.pdf');webp=p.with_suffix('.webp');s=p.read_text()
 for marker in ('assets','lead','tail'):
  s=re.sub(fr'<!-- taha-legacy-{marker} -->.*?<!-- /taha-legacy-{marker} -->','',s,flags=re.S)
 with fitz.open(pdf) as doc:
  assert len(doc)==pages
  im=doc[0].get_pixmap(matrix=fitz.Matrix(.75,.75),alpha=False)
  Image.frombytes('RGB',(im.width,im.height),im.samples).save(webp,format='WEBP',quality=82,method=6)
 if slug=='islamic6-book':
  s=s.replace('<a href="https://lialis.co/educational_website/download.php?id=111">كتاب وزارة التربية العراقية، الطبعة السابعة ٢٠٢٣</a>. مطابقة طبعة ٢٠٢٦–٢٠٢٧ والحذوفات قيد المراجعة.', 'كتاب وزارة التربية العراقية. طوبق فهرس الموضوعات مع الطبعة التاسعة المطبوعة سنة ٢٠٢٥. راجع دليل الحفظ المرفق للتمييز بين القراءة والحفظ.')
  s=s.replace('الآيات ١٣–١٩ كما في كتاب الطالب','الآيات ١٢–١٩ للقراءة؛ الآيات ١٧–١٩ للحفظ وفق الطبعة التاسعة المطبوعة سنة ٢٠٢٥')
  s=s.replace('<tr><td>الإنسان</td><td>١–٩</td>', '<tr><td>الإنسان</td><td>١–٩ للقراءة؛ ٥–٩ للحفظ</td>')
  s=s.replace('المقطع في مطلع السورة ص ٢٥','الآيات ١–١٨ للحفظ')
  s=s.replace('<tr><td>لقمان</td><td>١٣–١٩</td>', '<tr><td>لقمان</td><td>١٢–١٩ للقراءة؛ ١٧–١٩ للحفظ</td>')
 supplement_name='math-charts' if slug=='math6' else 'islamic-guide'
 supplement_path=OUT.parent/'_workbooks/supplements/primary-6'/(supplement_name+'.json')
 supplement_pdf=OUT/'primary-6'/(supplement_name+'.pdf')
 supplement_nav,supplement='',''
 if supplement_path.is_file() and supplement_pdf.is_file():
  scanned=json.loads(supplement_path.read_text())
  supplement_nav=f'<p><a href="#taha-legacy-supplement">{escape(scanned["title"])} ↓</a></p>'
  topics=[n for unit in scanned['units'] for n in unit['topics']]
  parts=[]
  for t in topics:
   parts.append(f'<h3>{escape(t["title"])}</h3><p>{escape(t["explain"])}</p><p><b>مثال:</b> {escape(t["example"])}</p><p><b>جرّب:</b> {escape(t["practice"])}</p><p><b>الحل:</b> {escape(t["answer"])}</p>')
  supplement=f'<div class="taha-sheet" id="taha-legacy-supplement"><h2>{escape(scanned["title"])}</h2><p><a href="primary-6/{supplement_pdf.name}" download>تنزيل الملحق PDF</a></p>'+''.join(parts)+'</div>'
 s=s.replace('<!-- taha-legacy-options --><details class="taha-legacy-options"><summary>خيارات النسخة السابقة</summary>','').replace('</details><!-- /taha-legacy-options -->','')
 bar=re.search(r'<(div|nav)\s+class="pdfbar"[^>]*>.*?</\1>',s,re.S)
 assert bar,slug
 start=s.find('<script defer src="pdf-share.js');assert start>-1
 assets=f'''<!-- taha-legacy-assets --><link rel="canonical" href="{BASE}{p.name}"><meta property="og:image" content="{BASE}{webp.name}"><link rel="stylesheet" href="series.css"><link rel="stylesheet" href="legacy-workbook-layout.css"><link rel="stylesheet" href="../resource-ratings.css"><script defer src="../metrics-config.js"></script><script defer src="../resource-ratings.js"></script><script defer src="series.js"></script><!-- /taha-legacy-assets -->'''
 s=s[:start]+assets+s[start:]
 lead=f'''<!-- taha-legacy-lead --><div class="taha-workbook taha-legacy-top"><nav aria-label="ملازم الصف"><a href="by-grade.html">كل الصفوف</a> / <a href="grade-primary-6.html">السادس الابتدائي</a></nav><div class="taha-detail"><p class="taha-detail-brand">المكتبة الدراسية طه برو · السادس الابتدائي</p><h1>{escape(title)}</h1><p class="taha-detail-credit"><span>إعداد وإشراف: <strong>طه علي الزرجاوي</strong></span><span>تنفيذ ونشر: <strong>طه أندرويد</strong></span></p><div class="taha-detail-download taha-detail-has-cover"><div class="taha-detail-art"><img src="{webp.name}" alt="غلاف {escape(title)} للسادس الابتدائي" width="{im.width}" height="{im.height}" decoding="async" fetchpriority="high"></div><div class="taha-detail-file"><div class="taha-actions taha-detail-actions" data-workbook-actions><a href="{pdf.name}" download>تنزيل PDF مجانًا</a><a href="#p2" class="taha-read-action">اقرأ داخل الموقع</a><a href="{pdf.name}" target="_blank" rel="noopener">افتح PDF للطباعة</a><button type="button" data-action="share">مشاركة الرابط</button><button type="button" data-action="copy">نسخ الرابط</button><output aria-live="polite"></output></div><dl class="taha-file-info" aria-label="معلومات الملف"><div><dt>عدد الصفحات</dt><dd>{num(pages)} صفحة</dd></div><div><dt>حجم الملف</dt><dd>{num(round(pdf.stat().st_size/1024,1))} كيلوبايت</dd></div><div><dt>الصيغة</dt><dd><bdi>PDF · A4</bdi></dd></div><div><dt>الإصدار</dt><dd>النسخة الموسّعة الحالية</dd></div></dl></div></div><div class="taha-detail-description"><p>{escape(scope)} ملف الملزمة الأصلي نفسه، بلا تغيير أو اختصار.</p>{supplement_nav}</div></div></div><!-- /taha-legacy-lead -->'''
 i=s.find('<body>')
 i=i+len('<body>') if i>=0 else s.find('<nav class="pdfbar"')
 assert i>-1
 s=s[:i]+lead+s[i:]
 bar=re.search(r'<(div|nav)\s+class="pdfbar"[^>]*>.*?</\1>',s,re.S)
 begin,end=bar.span()
 s=s[:begin]+'<!-- taha-legacy-options --><details class="taha-legacy-options"><summary>خيارات النسخة السابقة</summary>'+s[begin:end]+'</details><!-- /taha-legacy-options -->'+s[end:]
 qa=''
 for question,answer,part in questions:
  assert re.search(fr'\bid=(?:"{part}"|{part})(?=[\s>])',s)
  qa+=f'<details data-workbook-qa data-ref="#{part}"><summary>{escape(question)}</summary><p>{escape(answer)}</p></details>'
 tail=f'''<!-- taha-legacy-tail --><div class="taha-workbook taha-legacy-tail">{supplement}<div class="taha-sheet" data-ask-workbook><h2>اسأل الملزمة</h2><p>بحث محلي مجاني في أسئلة هذه الملزمة.</p><form hidden><label>سؤالك <input type="search" maxlength="180" required></label> <button type="submit">ابحث عن جواب</button></form><output aria-live="polite"></output><a data-ask-source href="#p2" hidden>راجع الدرس</a><h3>أسئلة جاهزة</h3>{qa}</div><div class="taha-sheet" aria-label="تقييم الملزمة"><p>اكتب رأيك بالملزمة فقط، بدون اسمك أو رقم هاتفك أو اسم مدرستك.</p><div data-registered-rating="{p.name}"></div></div></div><!-- /taha-legacy-tail -->'''
 end=s.rfind('</body>')
 if end<0:end=s.rfind('</html>')
 assert end>-1
 p.write_text(s[:end]+tail+s[end:])
 print(slug,pages,pdf.stat().st_size,webp.stat().st_size)
