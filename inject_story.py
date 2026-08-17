#!/usr/bin/env python3
import sys

HTML = 'tiktok-shoppable-feed.html'
with open(HTML, 'r', encoding='utf-8') as f:
    html = f.read()

def b64(i):
    with open(f'ysl/b64_h{i}.txt') as fh:
        return fh.read().strip()

IMGS = ["data:image/jpeg;base64," + b64(i) for i in range(1, 6)]

# ---------------------------------------------------------------
# 1) Inject YSL image constants right after the imgTag anchor.
# ---------------------------------------------------------------
anchor = "const imgTag = (u,cls)=>`<img class=\"${cls||''}\" src=\"${u}\" alt=\"\">`;"
assert anchor in html, "imgTag anchor not found"
consts = "".join(f'const YSL_{k+1} = "{IMGS[k]}";\n' for k in range(5)) + anchor
html = html.replace(anchor, consts, 1)

# ---------------------------------------------------------------
# 2) Append a new POST (story:true) before closing "];" of POSTS.
#    Anchor on the L'Oreal mascara block close + array close.
# ---------------------------------------------------------------
posts_close = """        gallery:[galMasc(0),galMasc(1),galMasc(2)]}
    ]
  }
];"""
assert posts_close in html, "POSTS close anchor not found"

new_post = """        gallery:[galMasc(0),galMasc(1),galMasc(2)]}
    ]
  },
  {
    brand:"YSL Beauty", handle:"@yslbeauty", followers:"6.8M Followers", rating:"4.9",
    logoBg:"#000", logo:`<svg viewBox="0 0 40 40"><rect width="40" height="40" fill="#000"/><text x="20" y="26" font-size="15" font-family="Georgia,serif" font-weight="700" fill="#d4af37" text-anchor="middle">YSL</text></svg>`,
    caption:"",
    cta:"Shop now", accent:"#7a1230",
    likes:"", comments:"", saves:"",
    rotate:false,
    story:true,
    storyAvatar:`<svg viewBox="0 0 40 40"><rect width="40" height="40" rx="8" fill="#000"/><text x="20" y="26" font-size="14" font-family="Georgia,serif" font-weight="700" fill="#d4af37" text-anchor="middle">YSL</text></svg>`,
    storyName:"yslbeauty",
    storyDeal:"30% Off",
    storyWord:"Sitewide",
    storyCode:"CODE:\\nYSL30",
    storyReviews:"50K+ REVIEWS",
    storyFollowed:"vogueparis",
    hotspots:[],
    products:[
      {th:YSL_1, hero:YSL_1, name:"Loveshine Nude Lip Blush", price:"$39.00", was:"$42.00", off:"30% OFF", rating:"4.8", sold:"22K sold",
        swatches:[["Nude Blush","#c98f78"],["Rosewood","#a86b5c"],["Peach","#d99a7a"],["Berry","#8c4a55"]], sizes:["Full Size"],
        desc:"A sheer, buildable lip blush that melts into a natural your-lips-but-better flush. Enriched with squalane for a comfortable, non-sticky glow.",
        gallery:[YSL_1]},
      {th:YSL_2, hero:YSL_2, name:"Loveshine Plumping Lipstick", price:"$42.00", was:"$45.00", off:"30% OFF", rating:"4.9", sold:"48K sold",
        swatches:[["Rose Nude","#c07a72"],["Coral","#e08a6a"],["Red","#b0142f"],["Mauve","#9a5f6e"]], sizes:["Full Size"],
        desc:"High-shine plumping colour infused with jojoba and cherry oils. Cushiony wear that leaves lips visibly fuller and mirror-glazed.",
        gallery:[YSL_2]},
      {th:YSL_3, hero:YSL_3, name:"Candy Glaze Lip Gloss Stick", price:"$36.00", was:"$40.00", off:"30% OFF", rating:"4.8", sold:"31K sold",
        swatches:[["Clear Glaze","#e9c9c2"],["Pink Candy","#e79ab0"],["Nude Glaze","#cf9d8c"]], sizes:["Full Size"],
        desc:"A glass-glaze gloss-balm hybrid in a cushiony stick. Delivers 11-hour hydration with a plumping, high-gloss candy finish.",
        gallery:[YSL_3]},
      {th:YSL_4, hero:YSL_4, name:"Rouge Pur Couture Lipstick", price:"$44.00", was:"$48.00", off:"30% OFF", rating:"4.9", sold:"90K sold",
        swatches:[["Le Rose","#e79ab0"],["Le Rouge","#b0142f"],["Le Nu","#c98f78"],["Le Fuchsia","#c0397a"]], sizes:["Full Size","Refill"],
        desc:"The iconic satin-radiant lipstick in the couture gold case. Nourishing colour with hyaluronic acid for full-coverage, comfortable wear.",
        gallery:[YSL_4]},
      {th:YSL_5, hero:YSL_5, name:"Rouge Pur Couture The Slim", price:"$44.00", was:"$48.00", off:"30% OFF", rating:"4.9", sold:"115K sold",
        swatches:[["Rouge Muse","#7a1230"],["Nude Statement","#b07a5c"],["Orange Provoc","#d2542f"],["Rosewood","#9a4a55"]], sizes:["Full Size"],
        desc:"A slim, precise matte bullet delivering bold, powdery-matte colour in one stroke. Ultra-light feel with high-impact, long-wear pigment.",
        gallery:[YSL_5]}
    ]
  }
];"""
html = html.replace(posts_close, new_post, 1)

# ---------------------------------------------------------------
# 3) CSS — insert after the BA block (.ba.touched .ba-hint line).
# ---------------------------------------------------------------
css_anchor = "  .ba.touched .ba-hint{opacity:0;}\n"
assert css_anchor in html, "ba-hint css anchor not found"
story_css = css_anchor + """
  /* ============ INSTAGRAM-STORY SHOPPABLE AD ============ */
  .card.story-card{background:linear-gradient(178deg,#efe9e6 0%,#e7dcd8 46%,#d9ccca 100%);}
  .story{position:absolute;inset:0;overflow:hidden;font-family:-apple-system,'Segoe UI',Roboto,sans-serif;color:#141018;user-select:none;}
  /* progress segments */
  .story .st-prog{position:absolute;top:9px;left:10px;right:10px;z-index:6;display:flex;gap:4px;}
  .story .st-prog i{flex:1;height:2.5px;border-radius:2px;background:rgba(20,16,24,.22);overflow:hidden;}
  .story .st-prog i .fill{display:block;height:100%;width:0;background:#141018;border-radius:2px;}
  .story .st-prog i.done .fill{width:100%;}
  /* header */
  .story .st-head{position:absolute;top:24px;left:14px;right:12px;z-index:6;display:flex;align-items:center;gap:9px;}
  .story .st-ava{width:32px;height:32px;border-radius:9px;overflow:hidden;flex:none;box-shadow:0 0 0 2px #fff,0 0 0 3.6px #d4af37;}
  .story .st-ava svg{width:100%;height:100%;display:block;}
  .story .st-name{font-size:14px;font-weight:600;color:#141018;}
  .story .st-check{width:14px;height:14px;flex:none;}
  .story .st-dots{margin-left:auto;font-size:20px;font-weight:700;letter-spacing:1px;color:#141018;line-height:.5;padding-bottom:6px;}
  .story .st-x{font-size:22px;font-weight:300;color:#141018;line-height:1;cursor:pointer;}
  /* review row */
  .story .st-rev{position:absolute;top:88px;left:0;right:0;z-index:5;text-align:center;font-size:12px;font-weight:800;letter-spacing:1.6px;color:#2a2028;}
  .story .st-rev .stars{letter-spacing:2px;margin-right:6px;color:#141018;}
  /* deal headline (top serif) */
  .story .st-deal{position:absolute;top:104px;left:0;right:0;z-index:4;text-align:center;font-family:Georgia,'Times New Roman',serif;font-weight:700;font-size:76px;line-height:1;color:#141018;letter-spacing:-1px;pointer-events:none;}
  /* hero cycler */
  .story .st-hero{position:absolute;top:150px;bottom:262px;left:0;right:0;z-index:3;}
  .story .st-hero .slot{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;opacity:0;transition:opacity .6s ease;}
  .story .st-hero .slot.on{opacity:1;}
  .story .st-hero img{max-width:74%;max-height:100%;object-fit:contain;filter:drop-shadow(0 24px 26px rgba(70,40,50,.28));-webkit-user-drag:none;}
  /* code badge */
  .story .st-code{position:absolute;right:26px;bottom:300px;z-index:5;width:92px;height:92px;border-radius:50%;background:#7a1230;color:#fff;display:flex;align-items:center;justify-content:center;text-align:center;font-size:14px;font-weight:800;line-height:1.15;white-space:pre-line;box-shadow:0 8px 20px rgba(122,18,48,.4);letter-spacing:.4px;}
  /* word (bottom serif) */
  .story .st-word{position:absolute;bottom:250px;left:0;right:0;z-index:4;text-align:center;font-family:Georgia,'Times New Roman',serif;font-weight:700;font-size:72px;line-height:1;color:#141018;letter-spacing:-1px;pointer-events:none;}
  /* CTA */
  .story .st-cta{position:absolute;bottom:150px;left:50%;transform:translateX(-50%);z-index:6;display:flex;align-items:center;gap:12px;background:#fff;border:none;padding:15px 30px;border-radius:30px;font-size:19px;font-weight:600;color:#141018;box-shadow:0 6px 20px rgba(0,0,0,.16);cursor:pointer;}
  .story .st-cta .lk{width:22px;height:22px;stroke:#7a1230;}
  .story .st-cta:active{transform:translateX(-50%) scale(.97);}
  /* followed + fine print */
  .story .st-foot{position:absolute;bottom:104px;left:0;right:0;z-index:5;text-align:center;}
  .story .st-foot .fol{font-size:12.5px;color:#3a3038;}
  .story .st-foot .fol b{font-weight:700;color:#141018;}
  .story .st-foot .fine{font-size:9px;color:#7a7078;margin-top:3px;letter-spacing:.2px;}
  /* bottom bar */
  .story .st-bar{position:absolute;left:0;right:0;bottom:0;z-index:6;height:88px;background:#0d0b10;display:flex;align-items:center;gap:14px;padding:0 16px;padding-bottom:20px;}
  .story .st-bar .msg{flex:1;height:44px;border-radius:24px;border:1.4px solid rgba(255,255,255,.4);color:rgba(255,255,255,.72);font-size:14px;display:flex;align-items:center;padding:0 18px;}
  .story .st-bar .bi{width:26px;height:26px;stroke:#fff;fill:none;flex:none;}
  .story .st-bar .ad{color:rgba(255,255,255,.85);font-size:13px;font-weight:600;flex:none;}
  /* tap zones to advance hero */
  .story .st-tap{position:absolute;top:0;bottom:262px;width:40%;z-index:2;}
  .story .st-tap.l{left:0;} .story .st-tap.r{right:0;}
"""
html = html.replace(css_anchor, story_css, 1)

# ---------------------------------------------------------------
# 4) Render: early story branch at top of the POSTS.forEach loop.
#    Inject right after "card.dataset.idx = idx;".
# ---------------------------------------------------------------
render_anchor = "  card.dataset.idx = idx;\n"
assert render_anchor in html, "card.dataset.idx anchor not found"
story_render = render_anchor + """
  if(p.story){
    card.classList.add('story-card');
    const segs = p.products.map((_,i)=>`<i id="seg-${idx}-${i}"><span class="fill"></span></i>`).join('');
    const slots = p.products.map((pr,i)=>`<div class="slot ${i===0?'on':''}" id="slot-${idx}-${i}"><img src="${pr.hero}" alt="${pr.name}"></div>`).join('');
    card.innerHTML = `
      <div class="story">
        <div class="st-prog">${segs}</div>
        <div class="st-head">
          <div class="st-ava">${p.storyAvatar}</div>
          <span class="st-name">${p.storyName}</span>
          <svg class="st-check" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="#3897f0"/><path d="M7 12.5l3.2 3.2L17 9" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          <span class="st-dots">&#8230;</span>
          <span class="st-x" onclick="toast('Ad dismissed')">&#10005;</span>
        </div>
        <div class="st-rev"><span class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</span>${p.storyReviews}</div>
        <div class="st-deal">${p.storyDeal}</div>
        <div class="st-tap l" onclick="storyStep(${idx},-1)"></div>
        <div class="st-tap r" onclick="storyStep(${idx},1)"></div>
        <div class="st-hero" id="hero-${idx}">${slots}</div>
        <div class="st-code">${p.storyCode}</div>
        <div class="st-word">${p.storyWord}</div>
        <button class="st-cta" onclick="openSheet(${idx}, (storyState[${idx}]&&storyState[${idx}].i)||0)">
          <svg class="lk" viewBox="0 0 24 24" fill="none" stroke-width="2"><path d="M14 4h6v6"/><path d="M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>
          ${p.cta}
        </button>
        <div class="st-foot">
          <div class="fol">Followed by <b>${p.storyFollowed}</b> and <b>415K others</b></div>
          <div class="fine">*Offer available for first-time customers only</div>
        </div>
        <div class="st-bar">
          <div class="msg">Send message&#8230;</div>
          <svg class="bi" viewBox="0 0 24 24"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.6l-1-1a5.5 5.5 0 0 0-7.8 7.8l1 1L12 21l7.8-7.6 1-1a5.5 5.5 0 0 0 0-7.8z"/></svg>
          <svg class="bi" viewBox="0 0 24 24"><path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 9 9 0 0 1-3.8-.8L3 20.5l1.4-4.2A8.4 8.4 0 1 1 21 11.5z"/></svg>
          <span class="ad">Ad</span>
        </div>
      </div>`;
    feed.appendChild(card);
    return;
  }

"""
html = html.replace(render_anchor, story_render, 1)

# ---------------------------------------------------------------
# 5) Init: add storyState + initStory + storyStep, and call in loop.
# ---------------------------------------------------------------
init_anchor = "POSTS.forEach((p,idx)=>{ if(p.mixer) initMixer(idx); if(p.beforeAfter) initBA(idx); });"
assert init_anchor in html, "init loop anchor not found"
init_new = """const storyState = {};
function storyShow(idx, i){
  const p = POSTS[idx]; const n = p.products.length;
  i = ((i % n) + n) % n;
  const st = storyState[idx]; st.i = i;
  p.products.forEach((_,k)=>{
    const slot = document.getElementById(`slot-${idx}-${k}`);
    if(slot) slot.classList.toggle('on', k===i);
    const seg = document.getElementById(`seg-${idx}-${k}`);
    if(seg){ seg.classList.toggle('done', k<i);
      const f = seg.querySelector('.fill'); if(f) f.style.width = (k<i?'100%':(k===i?'0':'0')); }
  });
  // animate current segment fill over the dwell time
  const cur = document.getElementById(`seg-${idx}-${i}`);
  if(cur){ const f=cur.querySelector('.fill'); if(f){ f.style.transition='none'; f.style.width='0';
    requestAnimationFrame(()=>{ f.style.transition=`width ${st.dwell}ms linear`; f.style.width='100%'; }); } }
}
function storyAdvance(idx){
  const st = storyState[idx]; if(!st) return;
  storyShow(idx, st.i + 1);
}
function storyStep(idx, dir){
  const st = storyState[idx]; if(!st) return;
  clearInterval(st.timer);
  storyShow(idx, st.i + dir);
  st.timer = setInterval(()=>storyAdvance(idx), st.dwell);
}
function initStory(idx){
  const st = { i:0, dwell:1600, timer:null };
  storyState[idx] = st;
  storyShow(idx, 0);
  st.timer = setInterval(()=>storyAdvance(idx), st.dwell);
}
POSTS.forEach((p,idx)=>{ if(p.mixer) initMixer(idx); if(p.beforeAfter) initBA(idx); if(p.story) initStory(idx); });"""
html = html.replace(init_anchor, init_new, 1)

with open(HTML, 'w', encoding='utf-8') as f:
    f.write(html)

print("OK — story card injected. new size:", len(html))
