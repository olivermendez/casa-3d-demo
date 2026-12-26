# Denoise + codificación de lightmaps, atributos por vértice, cielos
import numpy as np, cv2, json, os, sys
from PIL import Image
os.makedirs('web/lm',exist_ok=True); os.makedirs('web/sky',exist_ok=True); out={}
import pyoidn as P
D=P.Device(P.OIDN_DEVICE_TYPE_CPU); D.commit()
def dn(a):
    a=np.ascontiguousarray(a,np.float32); o=np.zeros_like(a); f=P.Filter(D,P.OIDN_FILTER_TYPE_RT_LIGHTMAP)
    f.set_image(P.OIDN_IMAGE_COLOR,a,P.OIDN_FORMAT_FLOAT3); f.set_image(P.OIDN_IMAGE_OUTPUT,o,P.OIDN_FORMAT_FLOAT3); f.commit(); f.execute()
    e=D.get_error(); f.release()
    if e: raise RuntimeError(e)
    return o
SC={'day':2.2,'dusk':2.0,'night':2.0}
for s,sc in SC.items():
    for k in('L1','L2','ROOF','SITE'):
        p=f'bake/{s}_{k}.npy'
        if not os.path.exists(p):continue
        a=np.load(p).astype(np.float32); m=(a[...,3]>.5)|(a[...,:3].sum(-1)>0); c=np.nan_to_num(a[...,:3])
        n=(~m).astype(np.uint8)
        # relleno de huecos para no sangrar negro
        z=c.copy(); w=m.astype(np.float32)
        for r in(9,33,129):
            b=cv2.blur(z*w[...,None],(r,r)); q=cv2.blur(w,(r,r)); f=(w<.5)&(q>1e-3); z[f]=(b[f]/q[f][:,None]); w[f]=1
        z=dn(np.minimum(z,30)); print(s,k,'p50',np.percentile(z[m],50).round(3),'p99',np.percentile(z[m],99).round(2))
        e=np.clip(np.clip(z,0,None)/sc,0,1)**(1/3)*255; e=e+np.random.rand(*e.shape[:2],1)-.5
        Image.fromarray(np.clip(e,0,255).round().astype(np.uint8)[::-1]).save(f'web/lm/{s}_{k}.webp',quality=88,method=6)
for s,h,dim in(('day','kloofendal_48d_partly_cloudy_puresky',1),('dusk','belfast_sunset_puresky',1),('night','qwantani_night_puresky',1)):
    Image.open(f'assets/h/{h}.jpg').convert('RGB').resize((3072,1536),3).save(f'web/sky/{s}.webp',quality=82)
