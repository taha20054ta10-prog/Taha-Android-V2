document.querySelectorAll('.pdfbar').forEach(bar=>{
 const pdf=bar.querySelector('a[download]');if(!pdf)return
 const url=pdf.href,title=bar.dataset.title||document.title,out=bar.querySelector('output')
 let file
 const say=t=>out.textContent=t
 async function copy(value,msg){
  try{await navigator.clipboard.writeText(value);say(msg)}
  catch{let box=bar.querySelector('textarea')||document.createElement('textarea');box.value=value;box.readOnly=true;box.setAttribute('aria-label','النص المراد نسخه');bar.append(box);box.focus();box.select();say('حدّد النص واختر نسخ')}
 }
 async function textOnly(){
  const path=url.replace(/\.pdf(?:\?.*)?$/,'.html')
  let doc=document
  if(new URL(path).pathname!==location.pathname){let r=await fetch(path);if(!r.ok)throw Error();doc=new DOMParser().parseFromString(await r.text(),'text/html')}
  let root=doc.body.cloneNode(true)
  root.querySelectorAll('script,style,nav,.pdfbar,button,footer,output,.source,.booknav').forEach(e=>e.remove())
  root.querySelectorAll('td,th').forEach(e=>e.append('  '))
  root.querySelectorAll('br,p,li,h1,h2,h3,h4,section,article,div,tr,aside,summary,header,label').forEach(e=>{e.before('\n');e.after('\n')})
  return root.textContent.replace(/\n\s*\n/g,'\n\n').trim()
 }
 bar.addEventListener('click',async e=>{
  let b=e.target.closest('button');if(!b)return
  bar.querySelector('textarea')?.remove();say('')
  try{
   if(b.classList.contains('copy'))return copy(url,'تم نسخ رابط PDF')
   if(b.classList.contains('textcopy'))return copy(await textOnly(),'تم نسخ نص الملزمة من دون الصور')
   if(!navigator.share)return copy(url,'المشاركة غير متاحة هنا. نُسخ رابط الملزمة')
   if(b.classList.contains('linkshare'))return await navigator.share({title,url})
   if(!file&&navigator.canShare){say('جارٍ تجهيز الملف…');let r=await fetch(url);if(!r.ok)throw Error();file=new File([await r.blob()],url.split('/').pop(),{type:'application/pdf'})}
   say('')
   if(file&&navigator.canShare?.({files:[file]}))await navigator.share({title,files:[file]})
   else{say('هذا الجهاز يدعم مشاركة الرابط. لإرسال الملف نزّله أولاً.');await navigator.share({title,url})}
  }catch(err){say(err.name==='AbortError'?'':err.name==='NotAllowedError'?'اضغط مرة أخرى أو استخدم تنزيل PDF':'تعذّرت العملية. جرّب نسخ الرابط أو تنزيل الملف.')}
 })
})