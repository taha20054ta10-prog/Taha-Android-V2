'use strict';
const huaweiRoute='/v1/admin/huawei-sponsors';
const huaweiForm=$('huawei-sponsor-form');
const intervals={day:1,week:7,month:0};
const huaweiTiers={standard:'عادي',bronze:'برونزي',gold:'ذهبي'};
const huaweiPeriods={day:'يومي',week:'أسبوعي',month:'شهري'};
let imagePreview='', huaweiFormEpoch=0;
const byHuawei=name=>field(huaweiForm,name);
function setHuaweiPreview(blob){
 if(imagePreview)URL.revokeObjectURL(imagePreview);
 const image=$('huawei-ad-preview');
 imagePreview=blob?URL.createObjectURL(blob):'';
 image.hidden=!imagePreview;
 if(imagePreview)image.src=imagePreview;else image.removeAttribute('src');
}
function resetHuaweiSponsor(){huaweiFormEpoch++;huaweiForm.reset();setHuaweiPreview(null);}
function huaweiTime(local){
 if(!/^\d{4}-\d\d-\d\dT\d\d:\d\d$/.test(local))throw Error('اختر وقت البداية والنهاية.');
 const t=new Date(local+':00+03:00');
 if(!Number.isFinite(t.getTime()))throw Error('وقت الحملة غير صالح.');
 return t;
}
function huaweiEnd(start,period){
 const t=huaweiTime(start);
 // Work in Baghdad wall time instead of the device's local time zone.
 const local=new Date(t.getTime()+3*3600000);
 const days=intervals[period];
 if(days){local.setUTCDate(local.getUTCDate()+days);}
 else {
  if(period!=='month')throw Error('المدة غير صالحة.');
  const day=local.getUTCDate();
  local.setUTCDate(1);
  local.setUTCMonth(local.getUTCMonth()+1);
  const lastDay=new Date(Date.UTC(local.getUTCFullYear(),local.getUTCMonth()+1,0)).getUTCDate();
  local.setUTCDate(Math.min(day,lastDay));
 }
 return local.toISOString().slice(0,16);
}
async function canvasPng(file){
 if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>8*1024*1024)throw Error('اختر JPEG أو PNG أو WebP بحجم لا يتجاوز ٨ ميغابايت.');
 const image=await createImageBitmap(file);
 try {
  if(!image.width||!image.height||image.width*image.height>24e6)throw Error('أبعاد الصورة كبيرة جداً.');
  const scale=Math.min(1,960/image.width,540/image.height);
  const canvas=document.createElement('canvas');
  canvas.width=Math.max(1,Math.round(image.width*scale));canvas.height=Math.max(1,Math.round(image.height*scale));
  const context=canvas.getContext('2d',{alpha:false});
  context.fillStyle='#ffffff';context.fillRect(0,0,canvas.width,canvas.height);
  context.drawImage(image,0,0,canvas.width,canvas.height);
  const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
  if(!blob||blob.size>2*1024*1024)throw Error('حجم الصورة بعد التجهيز كبير جداً.');
  return blob;
 } finally {image.close();}
}
async function base64Image(blob){
 const url=await new Promise((resolve,reject)=>{
  const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=reject;reader.readAsDataURL(blob);
 });
 return url.slice(url.indexOf(',')+1);
}
async function editHuaweiSponsor(c){
 resetHuaweiSponsor();
 const epoch=huaweiFormEpoch;
 for(const key of ['id','revision','institution','title','body','tier','period'])byHuawei(key).value=c[key];
 for(const key of ['starts_at','ends_at'])byHuawei(key).value=localDate(c[key]);
 byHuawei('enabled').checked=c.enabled===true;byHuawei('reviewed').checked=false;
 huaweiForm.scrollIntoView({behavior:'smooth'});
 const preview=await fetch(API+huaweiRoute+'/image?id='+encodeURIComponent(c.id),{
  headers:{Authorization:'Bearer '+token},cache:'no-store',signal:AbortSignal.timeout(15000)
 });
 if(preview.ok&&epoch===huaweiFormEpoch&&!byHuawei('image').files.length){
  const blob=await preview.blob();if(epoch===huaweiFormEpoch&&!byHuawei('image').files.length)setHuaweiPreview(blob);
 }
}
async function refreshHuaweiSponsors(){
 if(role!=='owner'){notice('تعديل إعلانات هواوي متاح للمالك فقط.');return;}
 const session=generation;
 const result=await request(huaweiRoute);if(session!==generation)return;
 const enabled=$('huawei-sponsors-enabled');enabled.checked=result.settings?.enabled===true;
 const now=Date.now();
 $('huawei-sponsor-list').replaceChildren(...result.campaigns.map(c=>{
  const div=text('div');div.className='row-item';
  const state=Date.parse(c.ends_at)<=now?'منتهية':!c.enabled?'موقوفة / مسودة':Date.parse(c.starts_at)>now?'مجدولة':enabled.checked?'نشطة':'الإعلانات متوقفة';
  div.append(text('h3',c.institution+' — '+c.title),text('p',state+' · '+huaweiTiers[c.tier]+' · '+huaweiPeriods[c.period]),
   action('تعديل الحملة',()=>safe(()=>editHuaweiSponsor(c))));
  return div;
 }));
}
byHuawei('image').onchange=()=>safe(async()=>{
 const file=byHuawei('image').files[0], epoch=++huaweiFormEpoch;
 setHuaweiPreview(null);
 if(file){const blob=await canvasPng(file);if(epoch===huaweiFormEpoch)setHuaweiPreview(blob);}
});
$('huawei-set-end').onclick=()=>safe(async()=>{byHuawei('ends_at').value=huaweiEnd(byHuawei('starts_at').value,byHuawei('period').value);});
$('huawei-sponsor-new').onclick=resetHuaweiSponsor;
huaweiForm.onsubmit=e=>{
 e.preventDefault();safe(async()=>{
  const submit=huaweiForm.querySelector('button[type="submit"],button:not([type])');
  submit.disabled=true;
  try {
   const epoch=huaweiFormEpoch, session=generation;
   const d={};
   for(const key of ['institution','title','body','tier','period'])d[key]=byHuawei(key).value;
   for(const key of ['starts_at','ends_at'])d[key]=huaweiTime(byHuawei(key).value).toISOString();
   d.enabled=byHuawei('enabled').checked;d.reviewed=byHuawei('reviewed').checked;
   if(d.enabled&&!d.reviewed)throw Error('اعتمد ملاءمة الصورة والنص قبل تفعيل الحملة.');
   if(byHuawei('id').value){d.id=byHuawei('id').value;d.revision=Number(byHuawei('revision').value);}
   const file=byHuawei('image').files[0];
   if(!d.id&&!file)throw Error('اختر صورة للحملة الجديدة.');
   if(!confirm('تأكيد حفظ حملة هواوي بهذه البيانات؟'))return;
   if(file)d.image=await base64Image(await canvasPng(file));
   if(epoch!==huaweiFormEpoch||session!==generation)return;
   await request(huaweiRoute,d);
   if(session!==generation)return;
   resetHuaweiSponsor();await refreshHuaweiSponsors();notice('تم حفظ حملة هواوي.');
  } finally {submit.disabled=role!=='owner'||!token;}
 });
};
$('huawei-sponsors-enabled').onchange=e=>safe(async()=>{
 const control=e.target, newState=control.checked, session=generation;control.checked=!newState;
 if(!confirm(newState?'السماح بعرض الحملات المعتمدة على هواوي؟':'إيقاف كل إعلانات هواوي؟'))return;
 control.disabled=true;
 try{
  await request(huaweiRoute+'/settings',{enabled:newState});
  if(session!==generation)return;
  await refreshHuaweiSponsors();notice(newState?'تم تفعيل عرض الإعلانات المعتمدة.':'تم إيقاف كل إعلانات هواوي.');
 }finally{control.disabled=role!=='owner'||!token;}
});
