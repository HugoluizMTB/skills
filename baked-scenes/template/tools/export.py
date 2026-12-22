# EXR linear -> webp (raiz 2.4, teto 3.0) + mapa de luz difusa que ilumina os objetos ao vivo.
from exr import *
MAX=3.;enc=lambda x:(np.clip(x/MAX,0,1)**(1/2.4)*255).round().astype('u1')[...,::-1]
def irr(ch):
    d=sum(rgb(ch,s) for s in('Diffuse Direct','Diffuse Indirect'));d=np.clip(d,0,12);ok=(d.sum(2)>1e-4).astype('f')
    w,h=320,256;a=cv2.resize(d*ok[...,None],(w,h),interpolation=cv2.INTER_AREA);b=cv2.resize(ok,(w,h),interpolation=cv2.INTER_AREA)
    s1=cv2.GaussianBlur(a,(0,0),1.6);b1=cv2.GaussianBlur(b,(0,0),1.6);s2=cv2.GaussianBlur(a,(0,0),16);b2=cv2.GaussianBlur(b,(0,0),16);k=np.clip(b1*4,0,1)[...,None]
    return s1/np.maximum(b1,1e-3)[...,None]*k+s2/np.maximum(b2,1e-3)[...,None]*(1-k)
os.makedirs(ROOT+'/img',exist_ok=True);js={}
for n,c in cfg().items():
    for s,e in c['groups'].items():
        k=n+('_'+s if s else '')
        if not os.path.exists(f'{ROOT}/out/{k}.exr'):print('falta render:',k);continue
        ch=le(k);cv2.imwrite(f'{ROOT}/img/{k}.webp',enc(rgb(ch,'Combined')*e),[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite(f'{ROOT}/img/{k}_i.webp',enc(irr(ch)*e*.5),[cv2.IMWRITE_WEBP_QUALITY,92]);js[n]=json.load(open(f'{ROOT}/out/{n}.json'))
    if c.get('sky'):
        ch=OpenEXR.File(f"{ROOT}/hdr/{c['sky']}.exr",separate_channels=True).channels();a=np.dstack([np.array(ch[x].pixels,'f') for x in'RGB']);cv2.imwrite(ROOT+'/img/sky.webp',enc(cv2.GaussianBlur(cv2.resize(np.clip(a,0,8),(512,256),interpolation=cv2.INTER_AREA),(0,0),1)*.75),[cv2.IMWRITE_WEBP_QUALITY,85])
json.dump(js,open(ROOT+'/img/cam.json','w'))
