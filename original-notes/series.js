(() => {
  'use strict';
  const say=(n,t)=>{if(n)n.textContent=t};
  document.querySelectorAll('[data-workbook-actions]').forEach(root=>{
    const url=document.querySelector('link[rel=canonical]').href;
    const out=root.querySelector('output');
    async function copy(){
      try {await navigator.clipboard.writeText(url);say(out,'تم نسخ رابط الملزمة.');}
      catch {
        let field=root.querySelector('input[readonly]');
        if(!field){field=document.createElement('input');field.type='url';field.readOnly=true;field.setAttribute('aria-label','رابط الملزمة للنسخ');field.value=url;root.append(field);}
        field.focus();field.select();say(out,'انسخ الرابط المحدد يدوياً.');
      }
    }
    root.addEventListener('click', async e=>{
      const action=e.target.closest('button')?.dataset.action;
      if(action==='copy')return copy();
      if(action==='share'){
        if(!navigator.share)return copy();
        try {await navigator.share({title:document.title,url});}
        catch(error){if(error.name!=='AbortError')await copy();}
      }
    });
  });
  const clean=str=>str.normalize('NFKC').toLowerCase()
    .replace(/[\u064B-\u065F\u0670ـ]/g,'').replace(/[أإآٱ]/g,'ا')
    .replace(/ى/g,'ي').replace(/ة/g,'ه')
    .replace(/[٠-٩]/g,c=>String('٠١٢٣٤٥٦٧٨٩'.indexOf(c)))
    .replace(/[^\p{L}\p{N}+=×÷-]+/gu,' ').trim();
  const stop=new Set(['شنو','شني','شنهي','ما','هي','هو','هل','عن','من','في','كيف','شلون','عرف','اشرح','وضح','اريد','هذا','هذه','the','what','is','how']);
  const terms=s=>[...new Set(clean(s).split(/\s+/).filter(w=>w&&!stop.has(w)).map(w=>w.startsWith('ال')&&w.length>4?w.slice(2):w))];
  document.querySelectorAll('[data-ask-workbook]').forEach(root=>{
    const form=root.querySelector('form'),input=root.querySelector('input'),out=root.querySelector('output'),source=root.querySelector('a[data-ask-source]');
    const entries=[...root.querySelectorAll('[data-workbook-qa]')].map(el=>({
      key:clean(el.querySelector('summary').textContent),
      tokens:terms([el.querySelector('summary').textContent,el.dataset.keywords||''].join(' ')),
      answer:el.querySelector('p').textContent, ref:el.dataset.ref||'',
    }));
    if(!entries.length)return;
    form.hidden=false;
    form.addEventListener('submit',e=>{
      e.preventDefault();source.hidden=true;
      const q=clean(input.value),words=terms(input.value);
      if(!q||!words.length){say(out,'اكتب سؤالاً أو كلمةً من الدرس.');return;}
      const ranked=entries.map(row=>({...row,score:row.key===q?2:words.filter(w=>row.tokens.includes(w)).length/words.length})).sort((a,b)=>b.score-a.score);
      const match=ranked[0];
      if(match.score<(words.length<3?1:0.8)||ranked[1]?.score===match.score){
        say(out,'ما لقيت جواباً واضحاً داخل هذه الملزمة. جرّب اسم الدرس أو اختَر سؤالاً من القائمة.');
        return;
      }
      say(out,match.answer);
      if(/^#[A-Za-z0-9-]+$/.test(match.ref)&&document.getElementById(match.ref.slice(1))){
        source.href=match.ref;source.hidden=false;
      }
    });
  });
  document.querySelectorAll('[data-registered-rating]').forEach(root=>{
    if(window.TahaResourceRatings&&typeof TAHA_METRICS!=='undefined'){
      window.TahaResourceRatings.mount(root,['taha-original-workbook-v1','notes',root.dataset.registeredRating]);
    }
  });
})();