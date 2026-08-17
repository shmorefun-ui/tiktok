const { JSDOM } = require('jsdom');
const fs = require('fs');
const html = fs.readFileSync('tiktok-shoppable-feed.html', 'utf8');
const dom = new JSDOM(html, { runScripts: 'dangerously', pretendToBeVisual: true });
const { window } = dom;
const doc = window.document;
let rafBudget = 4000;
window.requestAnimationFrame = (cb)=>{ if(rafBudget-- <= 0) return 0; return setTimeout(()=>cb(Date.now()),0); };
window.cancelAnimationFrame = (id)=>clearTimeout(id);

setTimeout(()=>{
  const errs = [];
  window.onerror = (m)=>errs.push(m);
  const cards = doc.querySelectorAll('.card');
  const story = doc.querySelector('.story-card .story');
  console.log('cards               :', cards.length);
  console.log('story present       :', !!story);
  const imgs = story.querySelectorAll('.st-hero img');
  console.log('hero imgs (5)       :', imgs.length);
  console.log('all PNG transparent :', [...imgs].every(im=>im.getAttribute('src').startsWith('data:image/png')));
  const tags = story.querySelectorAll('.st-hero .st-tag');
  console.log('price tags (5)      :', tags.length);
  const first = tags[0];
  console.log('tag0 name           :', first.querySelector('.tn').textContent);
  console.log('tag0 now/was/off    :', first.querySelector('.now').textContent, '/', first.querySelector('.was').textContent, '/', first.querySelector('.off').textContent);
  const word = story.querySelector('.st-word');
  console.log('word html           :', word.innerHTML);
  // cycle check
  window.storyStep(cards.length-1, 1);
  const onIdx = [...story.querySelectorAll('.st-hero .slot')].findIndex(s=>s.classList.contains('on'));
  console.log('after step +1 onIdx :', onIdx, '(expect 1)');
  try{ window.openSheet(cards.length-1,0); console.log('openSheet           : ok'); }catch(e){ console.log('openSheet ERR:', e.message); }
  console.log('JS errors           :', errs.length?errs:'none');
  process.exit(0);
}, 500);
