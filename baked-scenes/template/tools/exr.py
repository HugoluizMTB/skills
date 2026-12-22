# Leitura dos EXR do Cycles e tonemap de previa.
import OpenEXR,sys,os,json,cv2,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg=lambda:json.load(open(ROOT+'/scenes.json'))
def le(n):
    f=OpenEXR.File(f'{ROOT}/out/{n}.exr',separate_channels=True)
    ch={}
    for p in f.parts:
        for k,c in p.channels.items():ch[k]=np.array(c.pixels,dtype='f')
    return ch
def rgb(ch,suf):
    k=[next(x for x in ch if x.endswith(suf+'.'+c)) for c in 'RGB'];return np.dstack([ch[x] for x in k])
def tm(x,e=1):
    x=np.maximum(x*e,0);x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);return (np.clip(x,0,1)**(1/2.2)*255).astype('u1')[...,::-1]
