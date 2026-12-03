#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const ROOT = path.resolve(process.argv[2] || '.');
const base = 'https://taha20054ta10-prog.github.io/Taha-Android-V2';
const publication = 'original-notes';
const owner = 'طه علي الزرجاوي';
const brand = 'طه أندرويد';
const series = 'المكتبة الدراسية طه برو';
const esc = v=>String(v??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
const fail = msg=>{throw Error(msg)};
const name = s=>typeof s==='string'&&/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(s);
const need = (x,msg)=>x||fail(msg);
const exists = f=>fs.existsSync(path.join(ROOT,f));
const read = f=>fs.readFileSync(path.join(ROOT,f),'utf8');
const json = f=>JSON.parse(read(f));
const gradePath=id=>'grade-'+id+'.html';
const getPath=(id,slug)=>id+'/'+slug+'.html';
const canonical=file=>base+'/'+publication+'/'+file;
const arNumber=new Intl.NumberFormat('ar-IQ');
function fileSize(bytes){
  const nf=new Intl.NumberFormat('ar-IQ',{maximumFractionDigits:1});
  return bytes>=1024*1024?nf.format(bytes/(1024*1024))+' ميغابايت':bytes>=1024?nf.format(bytes/1024)+' كيلوبايت':nf.format(bytes)+' بايت';
}
function workbookDate(value){
  if(typeof value!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(value))return '';
  const date=new Date(value+'T00:00:00Z');
  if(Number.isNaN(date.valueOf())||date.toISOString().slice(0,10)!==value)return '';
  return new Intl.DateTimeFormat('ar-IQ',{calendar:'gregory',dateStyle:'long',timeZone:'UTC'}).format(date);
}
const grades=[
  ['الابتدائية', [['primary-1','الأول الابتدائي'],['primary-2','الثاني الابتدائي'],['primary-3','الثالث الابتدائي'],['primary-4','الرابع الابتدائي'],['primary-5','الخامس الابتدائي'],['primary-6','السادس الابتدائي']]],
  ['المتوسطة', [['middle-1','الأول المتوسط'],['middle-2','الثاني المتوسط'],['middle-3','الثالث المتوسط']]],
  ['الإعدادية', [['prep-4-science','الرابع الإعدادي العلمي'],['prep-4-literary','الرابع الإعدادي الأدبي'],['prep-5-science','الخامس الإعدادي العلمي'],['prep-5-literary','الخامس الإعدادي الأدبي'],['prep-6-science','السادس الإعدادي العلمي'],['prep-6-literary','السادس الإعدادي الأدبي']]],
];
const labels=new Map(grades.flatMap(g=>g[1]));
// The library's permanent public ?grade= IDs are ordered differently from the directory.
const libraryGradeCodes=new Map([
  ...Array.from({length:6},(_,i)=>['primary-'+(i+1),i+1]),
  ...Array.from({length:3},(_,i)=>['middle-'+(i+1),i+7]),
  ...Array.from({length:3},(_,i)=>['prep-'+(i+4)+'-science',i+10]),
  ...Array.from({length:3},(_,i)=>['prep-'+(i+4)+'-literary',i+13]),
]);
need(libraryGradeCodes.size===labels.size&&[...labels.keys()].every(id=>libraryGradeCodes.has(id)),'Missing library grade code');
const subjectAliases={grammar:'arabic',reading:'arabic','math-unit-1':'math','islamic-education':'islamic','rights-and-history':'baath','philosophy-psychology':'philosophy'};

const manifest=json('_workbooks/catalog.json');
const output=new Map();
const indexable=new Set();
const filesByGrade=new Map([...labels].map(([id])=>[id,[]]));
const unique=new Set();
function add(file,data,toIndex=true){
  need(!output.has(file),'Duplicate output: '+file);
  output.set(file,data);
  if(toIndex) indexable.add(file);
}
function pdf(file){
  const handle=fs.openSync(path.join(ROOT,publication,file),'r'), first=Buffer.alloc(5);
  try{fs.readSync(handle,first,0,5,0);}finally{fs.closeSync(handle);}
  need(first.toString()==='%PDF-','Not a PDF: '+file);
}
for(const row of manifest.legacy??[]){
  need(labels.has(row.grade)&&name(row.slug)&&row.title&&row.description,'Invalid legacy workbook');
  need(/^[a-z0-9][a-z0-9-]*\.html$/.test(row.file),'Unsafe legacy path: '+row.file);
  need(exists(publication+'/'+row.file),'Missing legacy content '+row.file);
  need(!unique.has(row.grade+'/'+row.slug),'Duplicate workbook '+row.slug);
  unique.add(row.grade+'/'+row.slug);
  filesByGrade.get(row.grade).push({...row,legacy:true});
}
for(const row of manifest.published??[]){
  need(labels.has(row.grade)&&name(row.slug),'Invalid grade or slug');
  need(!unique.has(row.grade+'/'+row.slug),'Duplicate workbook '+row.slug);
  unique.add(row.grade+'/'+row.slug);
  const data=json('_workbooks/'+row.grade+'/'+row.slug+'.json');
  need(typeof data.title==='string'&&data.title&&typeof data.description==='string'&&data.description&&typeof data.edition==='string'&&data.edition,'Missing manuscript title, description or edition');
  need(Array.isArray(data.units)&&data.units.length>0,'Missing units');
  need(Number.isInteger(row.pages)&&row.pages>0,'Record verified PDF page count');
  const file=getPath(row.grade,row.slug);
  const pdfFile=file.replace(/\.html$/,'.pdf');
  pdf(pdfFile);
  const webpFile=file.replace(/\.html$/,'.webp');
  const coverFile=exists(publication+'/'+webpFile)?webpFile:null;
  const bytes=fs.statSync(path.join(ROOT,publication,pdfFile)).size;
  const entry={...row,...data,file,pdfFile,coverFile,bytes,verifiedVersion:row.verifiedVersion,verifiedDate:row.verifiedDate};
  filesByGrade.get(row.grade).push(entry);
  need(Array.isArray(row.alsoIn??[]),'Invalid cross-listed grades');
  for(const sharedGrade of row.alsoIn??[]){
    const key=sharedGrade+'/'+row.slug;
    need(labels.has(sharedGrade)&&!unique.has(key),'Duplicate or unknown cross-list: '+key);
    unique.add(key);
    filesByGrade.get(sharedGrade).push(entry);
  }
}
const cover=(eyebrow,title,body,credit=false)=>'<header class="taha-cover"><div class="eyebrow">'+esc(eyebrow)+'</div><h1>'+esc(title)+'</h1>'+body+(credit?'<p>إعداد وإشراف: <strong>'+owner+'</strong><br>تنفيذ ونشر: <strong>'+brand+'</strong></p>':'')+'</header>';
function layout(file,title,desc,navigation,content,level=0){
  const prefix=level?'../':'';
  return '<!doctype html>\n<html lang="ar-IQ" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+esc(title)+' | طه برو</title><link rel="canonical" href="'+esc(canonical(file))+'"><meta name="description" content="'+esc(desc)+'"><meta property="og:title" content="'+esc(title)+'"><meta property="og:url" content="'+esc(canonical(file))+'"><meta property="og:description" content="'+esc(desc)+'"><meta name="author" content="'+owner+'"><link rel="stylesheet" href="'+prefix+'series.css"></head><body class="taha-workbook"><div class="taha-wrap"><nav class="taha-nav taha-web-only" aria-label="تنقل">'+navigation+'</nav><main>'+content+'</main><footer class="taha-web-only"><a href="'+prefix+'by-grade.html">ملازم طه برو حسب الصف</a> · <a href="'+prefix+'../privacy.html">الخصوصية</a></footer></div><script defer src="'+prefix+'series.js"></script></body></html>\n';
}
const gallery=grades.map(([stage,rows])=>'<section class="taha-sheet"><h2>'+esc(stage)+'</h2><div class="taha-grid">'+rows.map(([id,label])=>{
  const books=filesByGrade.get(id);
  return '<article class="taha-card"><h3>'+(books.length?'<a href="'+gradePath(id)+'">'+esc(label)+'</a>':esc(label))+'</h3><p class="taha-dim">'+(books.length?'الملازم المنشورة: '+new Intl.NumberFormat('ar-IQ').format(books.length):'لم تُنشر ملازم أصلية لهذا الصف بعد.')+'</p></article>';
}).join('')+'</div></section>').join('');
add('by-grade.html',layout('by-grade.html','ملازم طه برو حسب الصف','الملازم الدراسية الأصلية حسب الصف والمادة، مع ملفات PDF وصفحات للقراءة.', '<a href="../library.html">المكتبة الدراسية</a> / <a href="index.html">الملازم الأصلية</a>',cover(series,'ملازم طه برو حسب الصف','<p>اختر الصف وشاهد الملازم المنشورة لكل مادة، من الأول الابتدائي حتى السادس الإعدادي بفرعيه.</p>',true)+gallery));
for(const [id,books] of filesByGrade){
  if(!books.length)continue;
  const grade=labels.get(id);
  const listing='<section class="taha-sheet"><h2>المواد المنشورة</h2><div class="taha-grid">'+books.map(b=>'<article class="taha-card"><h3><a href="'+esc(b.file)+'">'+esc(b.title)+'</a></h3><p>'+esc(b.description)+'</p>'+(b.legacy?'<span class="taha-tag">إصدار سابق</span>':'<span class="taha-tag">PDF A4 · '+new Intl.NumberFormat('ar-IQ').format(b.pages)+' صفحة</span>')+'</article>').join('')+'</div></section>';
  const scopeNote=typeof manifest.gradeNotes?.[id]==='string' ? '<p>'+esc(manifest.gradeNotes[id])+'</p>' : '';
  add(gradePath(id),layout(gradePath(id),'ملازم '+grade,'الملازم الأصلية المنشورة لمواد '+grade+'.','<a href="by-grade.html">كل الصفوف</a>',cover(series,grade,'<p>نتائج النشر المؤكدة لهذا الصف. لا تُعرض روابط لملفات غير متاحة.</p>'+scopeNote,true)+listing));
  for(const b of books.filter(b=>!b.legacy&&b.grade===id)){
    const gradeDisplay=b.alsoIn?.length?[grade,...b.alsoIn.map(g=>labels.get(g))].join(' / '):grade;
    const ids=new Set();
    const units=b.units.map((unit,i)=>{
      const uid='unit-'+(i+1);ids.add(uid);
      need(typeof unit.title==='string'&&unit.title&&Array.isArray(unit.paragraphs)&&unit.paragraphs.length,'Incomplete unit: '+uid);
      const paragraphs=unit.paragraphs.map(p=>'<p>'+esc(p)+'</p>').join('');
      const exercises=(unit.exercises??[]).map(e=>{
        need(typeof e.q==='string'&&e.q&&typeof e.a==='string'&&e.a,'Incomplete exercise in '+uid);
        return '<li><strong>'+esc(e.q)+'</strong><br><span>الحل: '+esc(e.a)+'</span></li>';
      });
      return '<article class="taha-sheet" id="'+uid+'"><h2>'+esc(unit.title)+'</h2>'+paragraphs+(exercises.length?'<h3>أسئلة محلولة</h3><ol>'+exercises.join('')+'</ol>':'')+'</article>';
    }).join('');
    const qa=(b.qa??[]).map(entry=>{
      need(entry.q&&entry.a&&ids.has('unit-'+entry.unit),'Invalid curated Q&A');
      return '<details data-workbook-qa data-ref="#unit-'+entry.unit+'" data-keywords="'+esc((entry.keywords??[]).join(' '))+'"><summary>'+esc(entry.q)+'</summary><p>'+esc(entry.a)+'</p></details>';
    }).join('');
    const ask=qa?'<section class="taha-sheet taha-web-only" data-ask-workbook><h2>اسأل الملزمة</h2><p>بحث محلي في الأسئلة المحلولة لهذه الملزمة فقط. لا يرسل سؤالَك إلى أي خدمة.</p><form hidden><label>سؤالك <input type="search" maxlength="180" required></label> <button type="submit">ابحث عن جواب</button></form><output aria-live="polite"></output><a data-ask-source href="#unit-1" hidden>راجع فصل الجواب</a><h3>أسئلة جاهزة</h3>'+qa+'</section>':'';
    const references=(b.sources??[]).filter(s=>typeof s.url==='string'&&/^https:\/\//.test(s.url)).map(s=>'<li><a href="'+esc(s.url)+'" rel="noopener" target="_blank">'+esc(s.title)+'</a></li>').join('');
    const sources=references?'<section class="taha-sheet"><h2>المراجع</h2><ul>'+references+'</ul></section>':'';
    const filename=path.posix.basename(b.pdfFile);
    const figure=b.coverFile?'<figure class="taha-detail-art"><img src="'+esc(path.posix.basename(b.coverFile))+'" alt="غلاف '+esc(b.title)+'، '+esc(gradeDisplay)+'" width="447" height="632" decoding="async" fetchpriority="high"></figure>':'';
    const actions='<div class="taha-actions taha-detail-actions" data-workbook-actions aria-label="الملف والمشاركة"><a href="'+esc(filename)+'" download>تنزيل PDF مجانًا</a><a href="#read-workbook" class="taha-read-action">اقرأ داخل الموقع</a><a href="'+esc(filename)+'" target="_blank" rel="noopener">افتح PDF للطباعة</a><button type="button" data-action="share">مشاركة الرابط</button><button type="button" data-action="copy">نسخ الرابط</button><output aria-live="polite"></output></div>';
    const verifiedVersion=typeof b.verifiedVersion==='string'?b.verifiedVersion.trim():'';
    const verifiedDate=workbookDate(b.verifiedDate);
    const info='<dl class="taha-file-info" aria-label="معلومات الملف"><div><dt>عدد الصفحات</dt><dd>'+arNumber.format(b.pages)+' صفحة</dd></div><div><dt>حجم الملف</dt><dd title="'+arNumber.format(b.bytes)+' بايت">'+fileSize(b.bytes)+'</dd></div><div><dt>الصيغة</dt><dd><bdi>PDF · A4</bdi></dd></div>'+(verifiedVersion?'<div><dt>الإصدار</dt><dd>'+esc(verifiedVersion)+'</dd></div>':'')+(verifiedDate?'<div><dt>تاريخ الإصدار</dt><dd><time datetime="'+esc(b.verifiedDate)+'">'+esc(verifiedDate)+'</time></dd></div>':'')+'</dl>';
    const detail='<header class="taha-detail"><p class="taha-detail-brand">'+series+' · '+esc(gradeDisplay)+'</p><h1>'+esc(b.title)+'</h1><p class="taha-detail-credit">إعداد وإشراف: <strong>'+owner+'</strong><span>تنفيذ ونشر: <strong>'+brand+'</strong></span></p><div class="taha-detail-download taha-web-only'+(figure?' taha-detail-has-cover':'')+'">'+figure+'<div class="taha-detail-file">'+actions+info+'</div></div><div class="taha-detail-description"><p>'+esc(b.description)+'</p><p>نطاق المراجعة: '+esc(b.edition)+'</p></div></header>';
    const siblings=books.filter(other=>other.slug!==b.slug).slice(0,5);
    const contents='<nav class="taha-reading-toc taha-web-only" aria-label="فهرس الدروس"><details><summary>فهرس الدروس</summary><ol>'+b.units.map((u,i)=>'<li><a href="#unit-'+(i+1)+'">'+esc(u.title)+'</a></li>').join('')+'</ol></details></nav>';
    const visuals=(b.figures??[]).map((v,i)=>{
      const picture=b.slug+'-diagram-'+(i+1)+'.webp';
      need(typeof v.title==='string'&&v.title&&typeof v.intro==='string'&&v.intro&&Array.isArray(v.prompts)&&v.prompts.every(p=>typeof p==='string')&&exists(publication+'/'+id+'/'+picture),'Invalid workbook illustration');
      return '<article class="taha-sheet"><h2>'+esc(v.title)+'</h2><p>'+esc(v.intro)+'</p><figure><img style="display:block;max-width:100%;height:auto" src="'+esc(picture)+'" alt="'+esc(v.title)+'" width="882" height="710" loading="lazy"></figure>'+v.prompts.map(p=>'<p>'+esc(p)+'</p>').join('')+'</article>';
    }).join('');
    const reader='<section id="read-workbook" class="taha-reading" aria-label="قراءة الملزمة داخل الموقع" tabindex="-1"><header class="taha-reading-head taha-web-only"><h2>اقرأ الملزمة داخل الموقع</h2><p>الشرح والتمارين المحلولة موجودة هنا في الصفحة. لا تحتاج إلى تنزيل الملف للقراءة.</p>'+contents+'</header>'+units+visuals+'</section>';
    const related=siblings.length?'<section class="taha-sheet taha-web-only" aria-label="ملازم من الصف نفسه"><h2>ملازم ثانية من نفس الصف</h2><ul class="taha-related">'+siblings.map(other=>'<li><a href="'+esc(path.posix.relative(id,other.file))+'">'+esc(other.title)+'</a></li>').join('')+'</ul><a href="../'+gradePath(id)+'">عرض كل ملازم '+esc(grade)+'</a></section>':'';
    const rating=b.ratingRegistered===true?'<aside class="taha-sheet taha-web-only" aria-label="تقييم الملزمة"><p>اكتب رأيك بالملزمة فقط، بدون اسمك أو رقم هاتفك أو اسم مدرستك.</p><div data-registered-rating="'+esc(b.file)+'"></div></aside>':'';
    const branchLinks=[id,...(b.alsoIn??[])].map(g=>'<a href="../'+gradePath(g)+'">'+esc(labels.get(g))+'</a>').join(' / ');
    const ratingAssets=b.ratingRegistered===true?'<link rel="stylesheet" href="../../resource-ratings.css"><script defer src="../../metrics-config.js"></script><script defer src="../../resource-ratings.js"></script>':'';
    const socialCover=b.coverFile?'<meta property="og:image" content="'+esc(canonical(b.coverFile))+'">':'';
    add(b.file,layout(b.file,b.title+' | '+gradeDisplay,b.description,'<a href="../by-grade.html">كل الصفوف</a> / '+branchLinks,detail+reader+sources+ask+rating+related,1).replace('</head>',socialCover+ratingAssets+'</head>'));
  }
}
const indexPath=publication+'/index.html';
const index=read(indexPath);
const nav='<nav class="taha-grade-directory" aria-label="الملازم حسب الصف"><a href="by-grade.html">تصفّح ملازم طه برو حسب الصف والمادة</a></nav>';
const tag='<!-- taha-workbook-grade-directory -->', close='<!-- /taha-workbook-grade-directory -->';
const fixIndex=index.includes(tag)?
  index.slice(0,index.indexOf(tag))+tag+nav+close+index.slice(index.indexOf(close)+close.length):
  index.replace('</header>',tag+nav+close+'</header>');
need(fixIndex.includes(tag)&&fixIndex.includes(close),'Could not link the existing catalogue safely');
const sitemapPath='sitemap-library.xml';
const xml=read(sitemapPath);
const sm='<!-- taha-workbook-generated -->', em='<!-- /taha-workbook-generated -->';
const existing=xml.includes(sm)?xml.slice(0,xml.indexOf(sm))+xml.slice(xml.indexOf(em)+em.length):xml;
const registered=new Set([...existing.matchAll(/<loc>([^<]+)<\/loc>/g)].map(x=>x[1]));
need(existing.includes('</urlset>'),'Expected sitemap-library urlset');
const generatedUrls=[...indexable].map(canonical).filter(u=>!registered.has(u)).map(u=>'  <url><loc>'+esc(u)+'</loc></url>').join('\n');
const nextXml=existing.replace(/\s*<\/urlset>/,'\n'+sm+'\n'+generatedUrls+'\n'+em+'\n</urlset>');
function write(file,data){
  const f=path.join(ROOT,file);
  fs.mkdirSync(path.dirname(f),{recursive:true});
  fs.writeFileSync(f,data);
}
for (const [file,data] of output) write(publication+'/'+file,data);

// Write each canonical first-party title once; the library expands its grade membership.
const libraryOriginals=[...filesByGrade.entries()].flatMap(([grade,books])=>books
  .filter(b=>!b.legacy&&b.grade===grade).map(b=>({
    title:b.title,
    grades:[grade,...(b.alsoIn??[])].map(g=>libraryGradeCodes.get(g)),
    subject:b.slug.startsWith('math-')?'math':(subjectAliases[b.slug]??b.slug),
    url:publication+'/'+b.file,
    ...(b.coverFile?{cover:publication+'/'+b.coverFile}:{}),
  })));
need(libraryOriginals.length===(manifest.published??[]).length,'Library catalog lost a core workbook');
const libraryLegacy=(manifest.legacy??[]).map(b=>({
  title:b.title, grades:[libraryGradeCodes.get(b.grade)],
  subject:subjectAliases[b.slug]??b.slug, url:publication+'/'+b.file, legacy:true,
}));
write('library-original-catalog.js','// Generated by scripts/build-original-workbooks.cjs; do not edit.\nwindow.tahaOriginalLibraryCatalog='+JSON.stringify(libraryOriginals)+';\nwindow.tahaOriginalLibraryLegacy='+JSON.stringify(libraryLegacy)+';\n');
write(indexPath,fixIndex);
write(sitemapPath,nextXml);
console.log('Built '+output.size+' canonical HTML pages and updated sitemap-library.xml.');
