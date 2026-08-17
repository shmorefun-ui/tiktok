#!/usr/bin/env python3
import io, sys, re

HTML = 'tiktok-shoppable-feed.html'
with open(HTML, 'r', encoding='utf-8') as f:
    html = f.read()

with open('b64_before.txt') as f: b64_before = f.read().strip()
with open('b64_after.txt')  as f: b64_after  = f.read().strip()

BA_BEFORE = "data:image/jpeg;base64," + b64_before
BA_AFTER  = "data:image/jpeg;base64," + b64_after

# ---------------------------------------------------------------
# 1) Inject BA image constants right after the IMG = {...}; block.
#    The line "const imgTag = ..." follows the IMG object.
# ---------------------------------------------------------------
anchor = "const imgTag = (u,cls)=>`<img class=\"${cls||''}\" src=\"${u}\" alt=\"\">`;"
assert anchor in html, "imgTag anchor not found"
ba_consts = (
    'const BA_BEFORE = "%s";\n'
    'const BA_AFTER  = "%s";\n'
    % (BA_BEFORE, BA_AFTER)
) + anchor
html = html.replace(anchor, ba_consts, 1)

# ---------------------------------------------------------------
# 2) Insert a new POST entry (beauty before/after) before the
#    closing "];" of the POSTS array. That "];" is right after the
#    Maybelline products block. We anchor on the Maybelline mascara
#    gallery close + array close.
# ---------------------------------------------------------------
posts_close = "        gallery:[galMasc(0),galMasc(1),galMasc(2)]}\n    ]\n  }\n];"
assert posts_close in html, "POSTS close anchor not found"

new_post = '''        gallery:[galMasc(0),galMasc(1),galMasc(2)]}
    ]
  },
  {
    brand:"L'Or\\u00e9al Paris", handle:"@lorealparis", followers:"1.2M+ Followers", rating:"4.9",
    logoBg:"#000", logo:`<svg viewBox="0 0 40 40"><rect width="40" height="40" fill="#000"/><text x="20" y="17" font-size="6" font-family="Georgia,serif" font-weight="700" fill="#fff" text-anchor="middle">L'OR\\u00c9AL</text><text x="20" y="28" font-size="5.5" font-family="Georgia,serif" fill="#fff" text-anchor="middle">PARIS</text></svg>`,
    caption:`Full-glam in one swipe \\u2014 <b>drag</b> to reveal the before / after \\ud83d\\udc84 <span class="tag">#GlowUp</span> <span class="tag">#LOrealParis</span>`,
    cta:"Explore on store", accent:"#b0142f",
    likes:"304.9K", comments:"7,218", saves:"58.6K",
    rotate:false,
    beforeAfter:true,
    baBefore:BA_BEFORE, baAfter:BA_AFTER,
    baTitle:"THE GLOW-UP",
    hotspots:[
      {x:"50%", y:"70%", label:"Color Riche Matte \\u00b7 Red", right:false, prod:0},
      {x:"66%", y:"40%", label:"Voluminous Lash Paradise", right:true, prod:1}
    ],
    products:[
      {th:galLip(0), name:"Color Riche Matte Lipstick", price:"$12.99", was:"$14.99", off:"13% OFF", rating:"4.8", sold:"37K sold",
        swatches:[["True Red","#b0142f"],["Rouge","#8c0f2a"],["Berry","#7a1240"],["Nude","#c98f78"]], sizes:["Full Size","Mini"],
        desc:"Intense, saturated colour in a velvety matte finish enriched with argan oil for a comfortable, non-drying wear. One swipe delivers the bold statement lip.",
        gallery:[galLip(0),galLip(1),galLip(2)]},
      {th:galMasc(0), name:"Voluminous Lash Paradise Mascara", price:"$11.99", was:"", off:"", rating:"4.9", sold:"120K sold",
        swatches:[["Blackest Black","#111"],["Brown Black","#3a281a"]], sizes:["Full Size","Waterproof"],
        desc:"Soft-wavy brush and intensely-pigmented formula for voluptuous volume and length. Builds a full-fan, feathery-soft lash with no clumping.",
        gallery:[galMasc(0),galMasc(1),galMasc(2)]}
    ]
  }
];'''
html = html.replace(posts_close, new_post, 1)

# ---------------------------------------------------------------
# 3) CSS for the before/after slider. Insert right after the
#    ".look-pill{display:none;}" line (end of mixer block).
# ---------------------------------------------------------------
css_anchor = "  .look-pill{display:none;}\n"
assert css_anchor in html, "look-pill css anchor not found"
ba_css = css_anchor + '''
  /* ============ BEFORE / AFTER WIPE SLIDER ============ */
  .ba{position:absolute;inset:0;overflow:hidden;background:#0c0c0e;--split:58%;touch-action:pan-y;user-select:none;}
  .ba .ba-layer{position:absolute;inset:0;}
  .ba .ba-layer img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;pointer-events:none;-webkit-user-drag:none;user-select:none;}
  .ba .ba-before{z-index:1;}
  .ba .ba-after{z-index:2;clip-path:inset(0 calc(100% - var(--split)) 0 0);will-change:clip-path;}
  .ba.dragging .ba-after{will-change:clip-path;}
  .ba:not(.dragging) .ba-after,
  .ba:not(.dragging) .ba-line,
  .ba:not(.dragging) .ba-handle{transition:clip-path .22s ease,left .22s ease;}
  /* corner labels */
  .ba .ba-tag{position:absolute;top:120px;z-index:4;font-size:10.5px;font-weight:800;letter-spacing:1.2px;color:#fff;background:rgba(15,15,20,.55);backdrop-filter:blur(4px);padding:5px 11px;border-radius:20px;box-shadow:0 2px 8px rgba(0,0,0,.3);}
  .ba .ba-tag.bt-before{left:14px;}
  .ba .ba-tag.bt-after{right:14px;background:rgba(176,20,47,.72);}
  /* headline pulled from reference template */
  .ba .ba-headline{position:absolute;top:150px;left:20px;z-index:4;max-width:70%;color:#fff;pointer-events:none;text-shadow:0 2px 10px rgba(0,0,0,.5);}
  .ba .ba-headline .kick{font-size:10.5px;font-weight:700;letter-spacing:2.4px;opacity:.85;}
  .ba .ba-headline b{display:block;font-family:Georgia,serif;font-weight:700;font-size:30px;line-height:1.08;margin-top:5px;letter-spacing:.3px;}
  /* divider line */
  .ba .ba-line{position:absolute;top:0;bottom:0;left:var(--split);width:2px;transform:translateX(-1px);z-index:3;background:rgba(255,255,255,.92);box-shadow:0 0 10px rgba(0,0,0,.35);pointer-events:none;}
  /* draggable circular handle */
  .ba .ba-handle{position:absolute;top:50%;left:var(--split);transform:translate(-50%,-50%);z-index:5;width:46px;height:46px;border-radius:50%;background:rgba(255,255,255,.16);backdrop-filter:blur(6px);border:2.5px solid #fff;display:flex;align-items:center;justify-content:center;gap:3px;cursor:ew-resize;touch-action:none;box-shadow:0 4px 14px rgba(0,0,0,.4);}
  .ba .ba-handle .chevrons{display:flex;align-items:center;gap:2px;color:#fff;font-size:15px;font-weight:700;line-height:1;letter-spacing:-2px;}
  .ba.dragging .ba-handle{background:rgba(255,255,255,.28);}
  .ba .ba-hint{position:absolute;left:50%;bottom:212px;transform:translateX(-50%);z-index:4;font-size:11px;font-weight:600;color:#fff;background:rgba(15,15,20,.5);backdrop-filter:blur(4px);padding:6px 13px;border-radius:20px;pointer-events:none;transition:opacity .3s;}
  .ba.touched .ba-hint{opacity:0;}
'''
html = html.replace(css_anchor, ba_css, 1)

# ---------------------------------------------------------------
# 4) Card render: add a beforeAfter branch to sceneHTML.
#    We hook the existing "} else {" that precedes the plain scene.
# ---------------------------------------------------------------
render_anchor = """  } else {
    sceneHTML = `<div class="scene">${p.scene}</div>`;
  }"""
assert render_anchor in html, "render sceneHTML else anchor not found"
render_new = """  } else if(p.beforeAfter){
    sceneHTML = `
      <div class="ba" id="ba-${idx}">
        <div class="ba-layer ba-before"><img src="${p.baBefore}" alt="before"></div>
        <div class="ba-layer ba-after"><img src="${p.baAfter}" alt="after"></div>
        <div class="ba-headline"><span class="kick">${p.baTitle||'BEFORE / AFTER'}</span><b>Bare skin<br>to full glam</b></div>
        <div class="ba-tag bt-before">BEFORE</div>
        <div class="ba-tag bt-after">AFTER</div>
        <div class="ba-line"></div>
        <div class="ba-handle"><span class="chevrons">\\u2039\\u203a</span></div>
        <div class="ba-hint">\\u2190 drag to reveal \\u2192</div>
      </div>`;
  } else {
    sceneHTML = `<div class="scene">${p.scene}</div>`;
  }"""
html = html.replace(render_anchor, render_new, 1)

# ---------------------------------------------------------------
# 5) Init logic: add initBA + call it in the post-render loop.
# ---------------------------------------------------------------
init_anchor = "POSTS.forEach((p,idx)=>{ if(p.mixer) initMixer(idx); });"
assert init_anchor in html, "init loop anchor not found"
init_new = '''function initBA(idx){
  const ba = document.getElementById(`ba-${idx}`);
  if(!ba) return;
  const handle = ba.querySelector('.ba-handle');
  const line   = ba.querySelector('.ba-line');
  let drag=false;
  const setSplit=(pct)=>{ const v=Math.max(4,Math.min(96,pct)); ba.style.setProperty('--split',v+'%'); };
  const pct=(clientX)=>{ const r=ba.getBoundingClientRect(); return (clientX-r.left)/r.width*100; };
  const down=(e)=>{ drag=true; ba.classList.add('dragging','touched'); const cx=e.touches?e.touches[0].clientX:e.clientX; setSplit(pct(cx)); e.preventDefault&&e.preventDefault(); };
  const move=(e)=>{ if(!drag)return; const cx=e.touches?e.touches[0].clientX:e.clientX; setSplit(pct(cx)); e.preventDefault&&e.preventDefault(); };
  const up=()=>{ if(!drag)return; drag=false; ba.classList.remove('dragging'); };
  [handle,line].forEach(el=>{
    el.addEventListener('mousedown',down);
    el.addEventListener('touchstart',down,{passive:false});
  });
  window.addEventListener('mousemove',move);
  window.addEventListener('mouseup',up);
  window.addEventListener('touchmove',move,{passive:false});
  window.addEventListener('touchend',up);
  // gentle intro nudge so users notice it's draggable
  let t0=null;
  const nudge=(ts)=>{ if(t0===null)t0=ts; const e=ts-t0; if(e>1600)return;
    const p=Math.sin(e/1600*Math.PI); setSplit(58 - p*14); requestAnimationFrame(nudge); };
  requestAnimationFrame(nudge);
}
POSTS.forEach((p,idx)=>{ if(p.mixer) initMixer(idx); if(p.beforeAfter) initBA(idx); });'''
html = html.replace(init_anchor, init_new, 1)

with open(HTML, 'w', encoding='utf-8') as f:
    f.write(html)

print("OK — injected. new size:", len(html))
