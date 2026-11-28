const {chromium}=require('/tmp/funding-check/node_modules/playwright');
const fs=require('fs'),crypto=require('crypto');
const base='https://taha20054ta10-prog.github.io/Taha-Android-V2/';
const files=['index.html','site-services.html','youtube.html'];
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
(async()=>{
const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
const context=await browser.newContext({extraHTTPHeaders:{'Cache-Control':'no-cache, no-store, max-age=0','Pragma':'no-cache'},serviceWorkers:'block'});
await context.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
const expected=Object.fromEntries(files.map(f=>[f,hash(fs.readFileSync('/tmp/funding-site/'+f))]));
let success=false;
for(let attempt=0;attempt<18;attempt++){
 const checks=[];
 for(const file of ['',...files]){
 const p=await context.newPage();
 try{
 const response=await p.goto(base+file+'?verify='+process.env.COMMIT+'-'+attempt,{waitUntil:'domcontentloaded',timeout:15000});
 const body=await response.body(), actual=hash(body), match=actual===expected[file||'index.html'];
 const dom=await p.evaluate(()=>({funding:/Funding\s*Empire|FundingEmpire|إمبراطورية التمويل|dNO878uz0oQ|7708712618323791112/i.test(document.documentElement.outerHTML),contactFooter:!!document.querySelector('footer a[href="contact.html"]'),news:[...document.querySelectorAll('#site-latest-news a')].map(a=>a.textContent.trim()),bot1:!!document.querySelector('a[href="https://t.me/TahaAppsPlusPRO_bot"]'),bot2:!!document.querySelector('a[href="https://t.me/TahaHeartPRO_bot"]'),homeSections:['home','school','library','apps'].every(i=>document.getElementById(i)),fundingLinks:document.querySelectorAll('a[href*="FundingEmpirePRO_bot"]').length}));
 checks.push({file:file||'/',status:response.status(),match,actual,dom});
 }catch(e){checks.push({file,error:String(e)})}finally{await p.close()}
 }
 console.log('LIVE_BROWSER_CHECK',JSON.stringify(checks));
 if(checks.every(x=>x.status===200&&x.match&&!x.dom.funding&&x.dom.contactFooter)&&checks[0].dom.homeSections&&checks[0].dom.news.length===0&&checks[2].dom.news.length===5&&new Set(checks[2].dom.news).size===5&&checks[2].dom.bot1&&checks[2].dom.bot2){success=true;break}
 await new Promise(r=>setTimeout(r,10000));
}
await browser.close();if(!success)process.exit(1)
})().catch(e=>{console.error(e);process.exit(1)});
