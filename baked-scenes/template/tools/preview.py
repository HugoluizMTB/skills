# Folha de contato dos renders em out/: python tools/preview.py [cenas] -> preview.jpg
from exr import *
I=[]
for n in sys.argv[1:] or cfg():
    g=sum(rgb(le(n+('_'+s if s else '')),'Combined')*e*(.7 if s=='amb' else 1) for s,e in cfg()[n]['groups'].items());I.append(cv2.resize(tm(g),(660,528)))
k=min(3,len(I))
while len(I)%k:I.append(I[0]*0)
cv2.imwrite(ROOT+'/preview.jpg',np.vstack([np.hstack(I[i:i+k]) for i in range(0,len(I),k)]),[1,90])
