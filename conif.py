import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D=dict(np.load("work/trees2.npz"));rgb=np.load("work/rgb05.npy");chm=np.load("work/chm.npy")
f=rgb.astype("float32")/255;ex=2*f[1]-f[0]-f[2];br=f.mean(0)
r=((1221600-D["y"])/.5).astype(int).clip(6,3993);c=((D["x"]-2685000)/.5).astype(int).clip(6,3993)
core=np.zeros((len(r),4))
for i,(a,b,h,rad) in enumerate(zip(r,c,D["h"],D["r"])):
    k=int(max(1,min(5,rad*.55/.5)));w=np.s_[a-k:a+k+1,b-k:b+k+1];m=chm[w]>.55*h
    e=ex[w][m];q=br[w][m];rr=f[0][w][m];gg=f[1][w][m]
    core[i]=e.mean(),q.mean(),(gg-rr).mean(),q.std()
np.save("work/core.npy",core)
ok=(D["status"]=="keep")&(D["h"]>5)
rng=np.random.default_rng(1)
W=Image.new("RGB",(20*62,14*62))
s=(core[:,2]/np.maximum(core[:,1],.05))   # greenness relative to brightness
o=np.flatnonzero(ok);o=o[np.argsort(s[o])]
for n,i in enumerate(o[np.linspace(0,len(o)-1,280).astype(int)]):
    a,b=r[i],c[i];a=min(max(a,12),3987);b=min(max(b,12),3987)
    im=Image.fromarray(rgb[:,a-12:a+12,b-12:b+12].transpose(1,2,0)).resize((60,60));d=ImageDraw.Draw(im);d.text((1,1),f"{s[i]:.2f}",fill="yellow");d.text((1,48),f"{core[i,1]:.2f}",fill="cyan")
    W.paste(im,((n%20)*62,(n//20)*62))
W.save("work/conif.png");print(np.percentile(s[ok],[5,25,50,75,95]),D["h"][ok].max(),np.sort(D["h"][ok])[-12:])
