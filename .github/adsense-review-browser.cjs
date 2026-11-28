const { chromium } = require('/tmp/taha-review-node/node_modules/playwright');
const fs=require('fs'), path=require('path');
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const report=[];
 for (const viewport of [{width:360,height:800},{width:390,height:844},{width:1280,height:800}]){
  for(const file of ['index.html','contact.html','about.html','privacy.html','site-services.html','grade-six.html','library.html','books/01-arabic-078.html']){
   const page=await browser.newPage({viewport});
   // Do not request AdSense, analytics, or any outside service during testing.
   await page.route('**/*',route=>route.request().url().startsWith('http://127.0.0.1:8765/')?route.continue():route.abort());
   const errs=[];page.on('pageerror',e=>errs.push(String(e)));
   const res=await page.goto('http://127.0.0.1:8765/Taha-Android-V2/'+file,{waitUntil:'domcontentloaded',timeout:30000});
   await page.waitForTimeout(200);
   const detail=await page.evaluate(()=>({width:document.documentElement.clientWidth,scrollWidth:document.documentElement.scrollWidth,h1:document.querySelector('h1')?.textContent?.trim()||'',hiddenVisible:[...document.querySelectorAll('[data-review-hidden]')].filter(e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length)).length,legal:['about.html','contact.html','privacy.html'].every(f=>[...document.querySelectorAll('a[href]')].some(a=>a.href.endsWith('/'+f)&&!!(a.offsetWidth||a.offsetHeight||a.getClientRects().length)))}));
   let media=[];
   if(file==='site-services.html'&&viewport.width===390){
    media=await page.locator('video').evaluateAll(async vs=>Promise.all(vs.map(v=>new Promise(resolve=>{let done=false;const finish=()=>{if(done)return;done=true;resolve({src:v.querySelector('source')?.getAttribute('src')||v.getAttribute('src'),ready:v.readyState,duration:Number.isFinite(v.duration)?v.duration:null,error:v.error?.message||null})};v.addEventListener('loadedmetadata',finish,{once:true});v.addEventListener('error',finish,{once:true});v.preload='metadata';v.load();setTimeout(finish,4000)}))));
   }
   if(file==='index.html'){await page.locator('#app-search').fill('download');const hidden=await page.locator('[data-review-hidden]').evaluateAll(es=>es.every(e=>getComputedStyle(e).display==='none'));detail.hiddenAfterSearch=hidden;}
   report.push({file,viewport,status:res.status(),...detail,pageErrors:errs,media});await page.close();
  }
 }
 await browser.close();
 const r=JSON.parse(fs.readFileSync('ADSENSE-REVIEW-REPORT.json','utf8'));r.browser_test={external_requests_blocked:true,cases:report};
 fs.writeFileSync('ADSENSE-REVIEW-REPORT.json',JSON.stringify(r,null,2)+'\n');
 console.log(JSON.stringify(report.map(x=>({file:x.file,width:x.viewport.width,scrollWidth:x.scrollWidth,status:x.status,hiddenVisible:x.hiddenVisible,legal:x.legal,pageErrors:x.pageErrors,media:x.media}))));
})().catch(e=>{console.error(e);process.exit(1)});
