# -*- coding: utf-8 -*-
"""AFS 안 zip 의 DDS 를 라벨 붙인 모음 그림으로. python tools/sheet.py <afs> <출력폴더> [이름조각…]"""
import sys,io,os,zipfile,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import afs; from PIL import Image,ImageDraw
def load(nm,b):
    '''DDS → 바로 선 RGBA. 이름 끝 X8 = 32비트 스위즐(모튼 순서), 모든 그림은 위아래 뒤집혀 저장'''
    import numpy as np
    im=Image.open(io.BytesIO(b)).convert('RGBA')
    if nm[:-4].endswith('X8'):
        a=np.asarray(im).reshape(-1,4); w,h=im.size
        xm=ym=0; bit=1; i=1
        while i<w or i<h:
            if i<w: xm|=bit; bit<<=1
            if i<h: ym|=bit; bit<<=1
            i<<=1
        def dep(n,m):
            o=np.zeros_like(n); k=0
            for j in range(24):
                if m>>j&1: o|=((n>>k)&1)<<j; k+=1
            return o
        im=Image.fromarray(a[dep(np.arange(w),xm)[None,:]+dep(np.arange(h),ym)[:,None]])
    return im.transpose(Image.FLIP_TOP_BOTTOM)
def run(p,out,keys):
    os.makedirs(out,exist_ok=True); d=open(p,'rb').read(); bad=0
    for n,a,s in afs.entries(d):
        x=d[a:a+s]
        if x[:2]!=b'PK' or not n.startswith('pic') or (keys and not any(k in n for k in keys)): continue
        z=zipfile.ZipFile(io.BytesIO(x)); L=[]
        for i in z.namelist():
            try: L.append((i,load(i,z.read(i))))
            except Exception as e: bad+=1; print('못 읽음',n,i,e) if bad<5 else 0
        W=1600; X=Y=H=0; pl=[]
        for nm,im in L:
            w=max(im.width,90)+6
            if X+w>W: X=0;Y+=H;H=0
            pl.append((X,Y,nm,im)); X+=w; H=max(H,im.height+16)
        S=Image.new('RGB',(W,Y+H),(70,70,110)); D=ImageDraw.Draw(S)
        for x0,y0,nm,im in pl: D.text((x0,y0),nm[:-4][-16:],fill=(255,255,0)); S.paste(im,(x0,y0+12),im)
        S.save(os.path.join(out,n[:-4]+'.png')); print(n,len(L),S.size)
    print('못 읽음',bad)
if __name__=='__main__': run(sys.argv[1],sys.argv[2],sys.argv[3:])
