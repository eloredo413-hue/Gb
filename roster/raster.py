import math, numpy as np
from PIL import Image
def rot(rx=0, ry=0):
    cx, sx, cy, sy = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry)
    return np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]) @ np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
def render(v, tris, attr, W, H, scale, center, bg, sample=None, uv=None, tex=None):
    """attr: per-vertex RGB (shading/colour). If tex given, colour = tex(uv)*attr."""
    sx = W/2 + (v[:,0]-center[0])*scale; sy = H/2 - (v[:,1]-center[1])*scale; z = v[:,2]
    img = np.array(bg, float).copy(); zb = np.full((H, W), -1e9); idb = np.full((H, W), -1)
    for k, (a, b, c) in enumerate(tris):
        x0,x1,x2 = sx[[a,b,c]]; y0,y1,y2 = sy[[a,b,c]]
        area = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(area) < 1e-9: continue
        mnx, mxx = max(0,int(math.floor(min(x0,x1,x2)))), min(W-1,int(math.ceil(max(x0,x1,x2))))
        mny, mxy = max(0,int(math.floor(min(y0,y1,y2)))), min(H-1,int(math.ceil(max(y0,y1,y2))))
        if mnx > mxx or mny > mxy: continue
        px, py = np.meshgrid(np.arange(mnx,mxx+1)+.5, np.arange(mny,mxy+1)+.5)
        w0 = ((x1-px)*(y2-py)-(x2-px)*(y1-py))/area; w1 = ((x2-px)*(y0-py)-(x0-px)*(y2-py))/area; w2 = 1-w0-w1
        m = (w0>=0)&(w1>=0)&(w2>=0)
        if not m.any(): continue
        zz = w0*z[a]+w1*z[b]+w2*z[c]; sub = zb[mny:mxy+1, mnx:mxx+1]; m &= zz > sub
        if not m.any(): continue
        sub[m] = zz[m]; idb[mny:mxy+1, mnx:mxx+1][m] = k
        col = w0[...,None]*attr[a]+w1[...,None]*attr[b]+w2[...,None]*attr[c]
        if tex is not None:
            u = w0*uv[a,0]+w1*uv[b,0]+w2*uv[c,0]; t = w0*uv[a,1]+w1*uv[b,1]+w2*uv[c,1]
            col = col * sample(tex, u, t)
        img[mny:mxy+1, mnx:mxx+1][m] = col[m]
    return img, zb, idb
def nearest(tex, u, v):
    h, w = tex.shape[:2]
    return tex[np.clip((v*h).astype(int),0,h-1), np.clip((u*w).astype(int),0,w-1), :3]
def grad_bg(W, H, top, bot):
    y = np.linspace(0,1,H)[:,None,None]; return np.ones((H,W,3))*(np.array(top)*(1-y)+np.array(bot)*y)
