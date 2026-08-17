const { JSDOM } = require('jsdom');
const fs = require('fs');

const html = fs.readFileSync('tiktok-shoppable-feed.html', 'utf8');
const dom = new JSDOM(html, { runScripts: 'dangerously', pretendToBeVisual: true });
const { window } = dom;
const doc = window.document;

let rafBudget = 4000;
window.requestAnimationFrame = (cb)=>{ if(rafBudget-- <= 0) return 0; return setTimeout(()=>cb(Date.now()),0); };
window.cancelAnimationFrame = (id)=>clearTimeout(id);

function run(){
  const errs = [];
  window.onerror = (m)=>errs.push(m);

  const cards = doc.querySelectorAll('.card');
  const story = doc.querySelector('.story-card .story');
  console.log('cards rendered      :', cards.length);
  console.log('story card present  :', !!story);

  if(story){
    const segs  = story.querySelectorAll('.st-prog i');
    const slots = story.querySelectorAll('.st-hero .slot');
    const imgs  = story.querySelectorAll('.st-hero img');
    const cta   = story.querySelector('.st-cta');
    const deal  = story.querySelector('.st-deal');
    const word  = story.querySelector('.st-word');
    const code  = story.querySelector('.st-code');
    console.log('progress segments   :', segs.length);
    console.log('hero slots          :', slots.length);
    console.log('hero imgs base64 ok :', imgs.length===5 && [...imgs].every(im=>im.getAttribute('src').startsWith('data:image/jpeg')));
    console.log('deal text           :', deal && deal.textContent.trim());
    console.log('word text           :', word && word.textContent.trim());
    console.log('code text           :', code && JSON.stringify(code.textContent.trim()));
    console.log('cta text            :', cta && cta.textContent.trim());
    console.log('slot0 on initially  :', slots[0] && slots[0].classList.contains('on'));

    // advance via storyStep
    window.storyStep(cards.length-1, 1);
    const onNow = [...slots].findIndex(s=>s.classList.contains('on'));
    console.log('after step +1 on idx:', onNow, '(expect 1)');
    window.storyStep(cards.length-1, 1);
    const on2 = [...slots].findIndex(s=>s.classList.contains('on'));
    console.log('after step +1 on idx:', on2, '(expect 2)');
    // continue stepping to test wrap-around (currently at 2 -> 3 -> 4 -> 0)
    window.storyStep(cards.length-1, 1);
    window.storyStep(cards.length-1, 1);
    window.storyStep(cards.length-1, 1);
    const onWrap = [...slots].findIndex(s=>s.classList.contains('on'));
    console.log('wrap +3 from 2 on idx:', onWrap, '(expect 0)');

    // openSheet from story CTA
    try{ window.openSheet(cards.length-1, 0); console.log('openSheet(story,0)  : ok'); }
    catch(e){ console.log('openSheet ERROR     :', e.message); }
  }
  console.log('JS runtime errors   :', errs.length ? errs : 'none');
}
setTimeout(()=>{ run(); process.exit(0); }, 500);
