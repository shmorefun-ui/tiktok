#!/usr/bin/env python3
from PIL import Image, ImageFilter
from collections import deque
import base64, os

def remove_bg(path_in, path_out, thresh=238, feather=1):
    im = Image.open(path_in).convert('RGBA')
    w, h = im.size
    px = im.load()
    # mask: True = keep (foreground). Start all keep, flood bg from edges.
    bg = bytearray(w*h)  # 1 = background
    def is_whiteish(x,y):
        r,g,b,a = px[x,y]
        return r>=thresh and g>=thresh and b>=thresh
    dq = deque()
    for x in range(w):
        for y in (0, h-1):
            if not bg[y*w+x] and is_whiteish(x,y):
                bg[y*w+x]=1; dq.append((x,y))
    for y in range(h):
        for x in (0, w-1):
            if not bg[y*w+x] and is_whiteish(x,y):
                bg[y*w+x]=1; dq.append((x,y))
    while dq:
        x,y = dq.popleft()
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny = x+dx, y+dy
            if 0<=nx<w and 0<=ny<h and not bg[ny*w+nx] and is_whiteish(nx,ny):
                bg[ny*w+nx]=1; dq.append((nx,ny))
    # build alpha
    alpha = Image.new('L',(w,h),255)
    ap = alpha.load()
    for y in range(h):
        row=y*w
        for x in range(w):
            if bg[row+x]:
                ap[x,y]=0
    # feather edges slightly to reduce hard jaggies
    if feather:
        alpha = alpha.filter(ImageFilter.GaussianBlur(feather))
    im.putalpha(alpha)
    # crop to content bbox with small padding
    bbox = im.getbbox()
    if bbox:
        pad=12
        l,t,r,b = bbox
        l=max(0,l-pad); t=max(0,t-pad); r=min(w,r+pad); b=min(h,b+pad)
        im = im.crop((l,t,r,b))
    im.save(path_out)
    return im.size

for i in range(1,6):
    sz = remove_bg(f'h{i}.webp', f't{i}.png')
    with open(f't{i}.png','rb') as f:
        b64 = base64.b64encode(f.read()).decode()
    with open(f'b64_t{i}.txt','w') as f:
        f.write(b64)
    print(f't{i}.png', sz, 'b64 len', len(b64))
print('done')
