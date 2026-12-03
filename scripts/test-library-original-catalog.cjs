#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const root=path.resolve(__dirname,'..');
const read=f=>fs.readFileSync(path.join(root,f),'utf8');
const manifest=JSON.parse(read('_workbooks/catalog.json'));
const browserWindow={};
vm.runInNewContext(read('library-original-catalog.js'),{window:browserWindow});
const records=JSON.parse(JSON.stringify(browserWindow.tahaOriginalLibraryCatalog));
const legacy=JSON.parse(JSON.stringify(browserWindow.tahaOriginalLibraryLegacy));
assert.equal(legacy.length,manifest.legacy.length);
assert.equal(new Set([...records,...legacy].map(e=>e.url)).size,records.length+legacy.length);
for(const record of legacy){assert.equal(record.legacy,true);assert.ok(fs.existsSync(path.join(root,record.url)));}
const gradeIds=['',...Array.from({length:6},(_,i)=>'primary-'+(i+1)),...Array.from({length:3},(_,i)=>'middle-'+(i+1)),...Array.from({length:3},(_,i)=>'prep-'+(i+4)+'-science'),...Array.from({length:3},(_,i)=>'prep-'+(i+4)+'-literary')];
assert.equal(records.length,manifest.published.length,'unique catalog count follows published manifest');
assert.equal(new Set(records.map(row=>row.url)).size,records.length);
assert.deepEqual([...new Set(records.flatMap(row=>row.grades))].sort((a,b)=>a-b),gradeIds.slice(1).map((_,i)=>i+1));
for(const source of manifest.published){
  const file='original-notes/'+source.grade+'/'+source.slug+'.html';
  const row=records.find(e=>e.url===file);
  assert.ok(row,file);
  assert.deepEqual(row.grades,[source.grade,...(source.alsoIn??[])].map(id=>gradeIds.indexOf(id)));
  assert.match(read(row.url),/id="read-workbook"/);
  if(row.cover)assert.ok(fs.existsSync(path.join(root,row.cover)),row.cover);
  assert.ok(row.subject);
  if(source.slug==='rights-and-history')assert.equal(row.subject,'baath');
  if(source.slug==='philosophy-psychology')assert.equal(row.subject,'philosophy');
}
const html=read('library.html');
assert.match(html,/<script src="library-original-catalog\.js" defer><\/script>/);
const script=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].find(x=>x[1].includes('const requestedGrade='))[1];
class Element{
  constructor(tag){this.tagName=tag;this.children=[];this.handlers={};this.style={};this.value='';this.classList={toggle(){}};}
  append(...children){this.children.push(...children);}
  replaceChildren(...children){this.children=children;}
  addEventListener(type,fn){this.handlers[type]=fn;}
  dispatch(type){this.handlers[type]?.({button:0,preventDefault(){}});}
  setAttribute(){}
  scrollIntoView(){}
  focus(){}
}
function library(search,catalog){
  const els=new Map();
  const get=id=>{if(!els.has(id))els.set(id,new Element('element'));return els.get(id);};
  get('type').value='book';
  const document={getElementById:get,createElement:tag=>new Element(tag),querySelectorAll:()=>[]};
  const loc={href:'https://sample.test/Taha-Android-V2/library.html'+search,search};
  const history={replaceState(_,__,url){loc.href=url.href;loc.search=url.search;}};
  const window={addEventListener:(event,cb)=>{if(event==='DOMContentLoaded')cb()},tahaOriginalLibraryCatalog:catalog,tahaOriginalLibraryLegacy:catalog?legacy:undefined};
  const base=[{grade:1,title:'كتاب تجريبي',type:'book',subject:'arabic',format:'pdf',url:'book.pdf'},{grade:1,title:'ملزمة مؤرشفة',type:'notes',subject:'arabic',format:'source',url:'https://archive.test/entry'},{grade:1,title:'ملزمة محجوبة',type:'notes',subject:'arabic',format:'source',url:'hidden',archived:true}];
  vm.runInNewContext(script,{window,document,location:loc,history,URL,URLSearchParams,libraryCatalog:base});
  return {get,loc};
}
for(let grade=1;grade<gradeIds.length;grade++){
  const {get,loc}=library('?grade='+grade+'&format=original',records);
  const cards=get('shelf').children;
  const expected=[...records,...legacy].filter(e=>e.grades.includes(grade));
  assert.deepEqual(cards.map(x=>x.href),expected.map(e=>e.url));
  assert.equal(get('type').value,'notes');
  assert.match(loc.search,/format=original/);
}
const legacyCards=library('?grade=6&type=notes&format=original',records).get('shelf').children.filter(card=>legacy.some(e=>e.url===card.href));
assert.equal(legacyCards.length,legacy.length);assert.ok(legacyCards.every(card=>card.children[2].textContent.includes('إصدار سابق')));
const {get,loc}=library('?grade=1&type=book',records);
assert.equal(get('shelf').children[0].tagName,'button');
get('show-originals').dispatch('click');
assert.equal(get('link-format').value,'original');
assert.ok(get('shelf').children.every(x=>x.tagName==='a'));
get('query').value='الرِّيَـاضِيَّات'; get('query').dispatch('input');
assert.deepEqual(get('shelf').children.map(x=>x.href),records.filter(e=>e.grades.includes(1)&&e.subject==='math').map(x=>x.url));
assert.equal(new URL(loc.href).searchParams.get('q'),'الرِّيَـاضِيَّات');
get('show-originals').dispatch('click');
assert.equal(get('query').value,'');
get('link-format').value='source';get('link-format').dispatch('change');
assert.equal(get('shelf').children.length,1);
assert.equal(get('shelf').children[0].children[1].textContent,'ملزمة مؤرشفة');
assert.ok(library('?grade=6&type=notes&format=original',undefined).get('shelf').children.some(x=>x.href?.endsWith('math6.html')));
console.log(records.length+' distinct original workbooks; all 15 grade routes, cross-listing, covers, reading anchors, deep links, search, fallbacks and normal notes filters verified.');

