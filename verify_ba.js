const { JSDOM } = require('jsdom');
const fs = require('fs');

const html = fs.readFileSync('tiktok-shoppable-feed.html', 'utf8');

const dom = new JSDOM(html, {
  runScripts: 'dangerously',
  pretendToBeVisual: true
});
const { window } = dom;
const doc = window.document;

// bound rAF so infinite marquee/nudge loops can't hang the test
let rafBudget = 4000;
window.requestAnimationFrame = (cb)=>{ if(rafBudget-- <= 0) return 0; return setTimeout(()=>cb(Date.now()),0); };
window.cancelAnimationFrame = (id)=>clearTimeout(id);
window.performance = window.performance || { now: ()=>Date.now() };

function run(){
  const errs = [];
  window.onerror = (m)=>errs.push(m);

  // getBoundingClientRect stub so ba/mixer math works
  window.Element.prototype.getBoundingClientRect = function(){
    // give the .ba a 390x844 box at 0,0
    if(this.classList && this.classList.contains('ba')) return {left:0,top:0,width:390,height:844,right:390,bottom:844};
    return {left:0,top:0,width:158,height:200,right:158,bottom:200};
  };

  const cards = doc.querySelectorAll('.card');
  const ba = doc.querySelector('.ba');
  const before = ba && ba.querySelector('.ba-before img');
  const after  = ba && ba.querySelector('.ba-after img');
  const handle = ba && ba.querySelector('.ba-handle');
  const line   = ba && ba.querySelector('.ba-line');
  const hint   = ba && ba.querySelector('.ba-hint');

  console.log('cards rendered      :', cards.length);
  console.log('before/after card   :', !!ba);
  console.log('before img src ok   :', !!before && before.getAttribute('src').startsWith('data:image/jpeg'));
  console.log('after  img src ok   :', !!after  && after.getAttribute('src').startsWith('data:image/jpeg'));
  console.log('handle present      :', !!handle);
  console.log('line present        :', !!line);
  console.log('hint present        :', !!hint);
  console.log('initial --split     :', ba && ba.style.getPropertyValue('--split'));

  // simulate a drag on the handle: mousedown at x=100 then move to x=300
  function fire(el,type,x){
    const ev = new window.MouseEvent(type,{clientX:x,clientY:400,bubbles:true,cancelable:true});
    el.dispatchEvent(ev);
  }
  fire(handle,'mousedown',100);
  console.log('touched class added :', ba.classList.contains('touched'));
  fire(window,'mousemove',300);
  const splitMid = ba.style.getPropertyValue('--split');
  console.log('--split after drag  :', splitMid, '(x=300/390 => ~76.9%)');
  fire(window,'mouseup',300);
  console.log('dragging removed    :', !ba.classList.contains('dragging'));

  // clamp test: drag far left
  fire(handle,'mousedown',5);
  fire(window,'mousemove',-50);
  console.log('--split clamp low   :', ba.style.getPropertyValue('--split'), '(should be >=4%)');
  fire(window,'mouseup',-50);

  console.log('JS runtime errors   :', errs.length ? errs : 'none');
}

// let the inline script + rAF nudge settle, then test
setTimeout(()=>{ run(); process.exit(0); }, 500);
