document.querySelectorAll('.pdfbar').forEach(b=>{
const url=b.querySelector('a').href,out=b.querySelector('output'),title=b.dataset.title;
async function copy(){try{await navigator.clipboard.writeText(url);out.textContent='تم نسخ رابط ملف PDF'}catch{prompt('انسخ رابط الملزمة',url)}}
b.querySelector('.copy').onclick=copy;
let file;
b.querySelector('.send').onclick=async()=>{try{
if(!navigator.share)return copy();
if(navigator.canShare&&!file){out.textContent='جارٍ تجهيز الملف…';const r=await fetch(url);if(!r.ok)throw Error();file=new File([await r.blob()],url.split('/').pop(),{type:'application/pdf'})}
if(file&&navigator.canShare({files:[file]})){out.textContent='';try{await navigator.share({files:[file],title})}catch(e){if(e.name==='NotAllowedError'){out.textContent='الملف جاهز، اضغط مشاركة مرة ثانية أو نزّله من زر التنزيل';return}throw e}}
else{out.textContent='المشاركة بالرابط متاحة على هذا الجهاز';await navigator.share({title,url})}
}catch(e){if(e.name!=='AbortError')await copy();else out.textContent=''}}
})