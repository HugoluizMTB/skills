# Pecas prontas: piso, rodape, azulejo, tecido, almofada, papelao, pote, sol de janela, lanterna.
from lib import *
from lib import _v
rd=random.Random(sum(map(ord,sys.argv[1] if len(sys.argv)>1 else 'x')))
def bool_(o,c):m=o.modifiers.new('x','BOOLEAN');m.operation='DIFFERENCE';m.object=c;m.solver='EXACT';c.hide_render=True;c.hide_viewport=True
def rbox(w,d,h,loc,rr,mat=None,rot=(0,0,0),ch=.003,eixo='z'):
    o=caixa(w,d,h,None,loc,rot,r=0);bm=bmesh.new();bm.from_mesh(o.data);k='xyz'.index(eixo);bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co)[k])>.0005],offset=rr,segments=8,profile=.5,affect='EDGES');bm.to_mesh(o.data)
    if mat:o.data.materials.append(mat.m)
    if ch:chanfro(o,ch,3)
    return o
def assoalho(x0,x1,y0,y1,c=('#6b4629','#8e6540','#ab8257'),LT=.115):
    m=madeira('assoalho',*c,0,1.3,(.28,.46),.1,.3,.3);y=y1
    while y>y0:
        x=x0-rd.random()*.9
        while x<x1:w=rd.uniform(.7,1.5);caixa(w-.0012,LT-.0014,.02,m,(x+w/2,y-LT/2,-.01+rd.uniform(-.0003,.0003)),(rd.gauss(0,.0012),0,0),.0016,2);x+=w
        y-=LT
    caixa(x1-x0+2,y1-y0+1,.02,Mat('vao',Base_Color='#0b0705',Roughness=1.),((x0+x1)/2,(y0+y1)/2,-.034),r=0)
def rodape(L,loc=(0,0,0),rot=0,h=.12):
    pi=Mat('pint',Base_Color='#eceae0',Roughness=.42);pi.set(Normal=pi.bump(pi.noi(pi.co((3,60,60)),1,4),.08,.002));M=Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')
    for d,hh,y,z,r in((.016,h,-.008,h/2+.002,.002),(.022,.012,-.011,h+.007,.005),(.012,.014,-.022,.007,.005)):o=caixa(L,d,hh,pi,(0,0,0),r=r,seg=4);o.matrix_world=M@Matrix.Translation((0,y,z))
def azulejo(x0,x1,z0,z1,t=.1,cor=('#dfe3d9','#ebebe2','#d3dcd2','#e6e2d3','#c3d0c6'),chao=False,rug=(.07,.2),junta='#a9aca2',irreg=.011):
    az=Mat('az');r=az.rnd();c=az.co();nz=az.noi(az.n('VectorMath',{0:c,1:az.n('CombineXYZ',{0:az.mat('MULTIPLY',r,50.),1:az.mat('MULTIPLY',r,31.)})},operation='ADD'),16,3)
    az.set(Base_Color=az.mix(az.ramp(nz,[(.35,0.),(.75,.3)]),az.ramp(r,[(i/(len(cor)-1),k) for i,k in enumerate(cor)]),cor[-1]),Roughness=az.n('MapRange',{0:nz,1:.3,2:.7,3:rug[0],4:rug[1]}),Normal=az.bump(nz,.3,.006),Coat_Weight=.4,Coat_Roughness=.04)
    q=caixa(t-.003,.012,t-.003,az,(0,0,-9),r=.003,seg=3);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()));Ms=[];B=Matrix.Rotation(-math.pi/2,4,'X') if chao else Matrix()
    for i in range(int((x1-x0)/t)+1):
        for j in range(int((z1-z0)/t)+1):Ms.append(B@Matrix.Translation((x0+i*t,rd.uniform(-.0006,.0006)+(.006 if chao else 0),(z0+(j+.5)*t)))@Euler([rd.gauss(0,irreg*(.25 if chao else 1)) for _ in'ab']+[0]).to_matrix().to_4x4()) if not chao else Ms.append(Matrix.Translation((x0+i*t,z0+j*t,-.006+rd.uniform(-.0004,.0004)))@Euler((math.pi/2+rd.gauss(0,.002),rd.gauss(0,.002),0)).to_matrix().to_4x4())
    inst(me,None,Ms);j_=parede('junta',junta,.3,3)
    if chao:caixa(x1-x0+1,z1-z0+1,.02,j_,((x0+x1)/2,(z0+z1)/2,-.0125),r=0)
    else:caixa(x1-x0+1,.04,z1-z0+1,j_,((x0+x1)/2,.0235,(z0+z1)/2),r=0)
def poli(n,f,mat,loc=(0,0,0),rot=(0,0,0)):
    return obj('po',malha([f(i/n*math.tau) for i in range(n)],[tuple(range(n))]),mat,loc,rot,smooth=False)
def rasgo(r,mat,loc,rot,sd=1,n=60,irr=.35,sx=1):
    return poli(n,lambda a:(math.cos(a)*r*sx*(1+irr*noise.noise(V((math.cos(a)*1.7,math.sin(a)*1.7,sd)))+irr*.35*noise.noise(V((math.cos(a)*7,math.sin(a)*7,sd)))),math.sin(a)*r*(1+irr*noise.noise(V((math.cos(a)*1.7,math.sin(a)*1.7,sd)))+irr*.35*noise.noise(V((math.cos(a)*7,math.sin(a)*7,sd)))),0),mat,loc,rot)
def tecido(nome,c1,c2,esc=600,bumpf=.5,sheen=.3,kind=3):
    m=Mat(nome);e=esc*.22;a=m.noi(m.co((e,e*.12,e*.12),kind),1,2);b=m.noi(m.co((e*.12,e,e),kind),1,2);h=m.mat('ADD',a,b);v=m.noi(m.co((6,6,6)),1,5)
    m.set(Base_Color=m.mix(m.mat('MULTIPLY',h,.5),c1,m.mix(m.ramp(v,[(.3,0.),(.7,.5)]),c2,c1)),Roughness=.95,Sheen_Weight=sheen,Sheen_Roughness=.4,Normal=m.bump(h,bumpf,.0008,m.bump(v,.4,.006)));return m
def almofada(w,d,h,mat,loc,rot=(0,0,0),pw=.5,ru=.004,n=44,sd=0,uv=1):
    vs=[];fs=[]
    for s in(1,-1):
        for j in range(n+1):
            for i in range(n+1):
                u,v=i/n*2-1,j/n*2-1;e=(max(0,1-abs(u)**3.2)*max(0,1-abs(v)**3.2))**pw;x=u*w/2*(1-.05*(1-abs(v))*abs(u)**6*0);z=s*h/2*e+ru*noise.noise(V((u*3,v*3,s*4+sd)))*e*3+ru*.8*math.sin((u*v)*9+sd)*e*(1-e);vs.append((x,v*d/2,z))
    m=(n+1)**2
    for s in(0,1):
        for j in range(n):
            for i in range(n):a=s*m+j*(n+1)+i;q=(a,a+1,a+n+2,a+n+1);fs.append(q if s==0 else q[::-1])
    me=malha(vs,fs);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);l=me.uv_layers.new()
    for k,lp in enumerate(me.loops):c=me.vertices[lp.vertex_index].co;l.data[k].uv=(c.x*uv,c.y*uv)
    o=obj('alm',me,mat,loc,rot);m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=1;return o
def papelao(nome='pap',c=('#8f6a40','#b08a5a','#c29c6a')):
    m=Mat(nome);k=m.co();f=m.noi(m.co((60,60,900)),1,4);g=m.noi(k,5,6);w=m.n('TexWave',{0:k,1:55.,2:.1},1,bands_direction='X');m.set(Base_Color=m.mix(m.ramp(f,[(.4,.0),(.7,.35)]),m.ramp(g,[(.3,c[0]),(.55,c[1]),(.8,c[2])]),c[0]),Roughness=.9,Normal=m.bump(w,.06,.002,m.bump(g,.2,.006)));return m
def pote(x,y,z,R,H,cheio,mat,forma=None,n=700,tampa=None):
    vd=_v.setdefault('vid',vidro());torno(curvo([(0,0),(R*.92,0),(R,.008),(R,H-.01),(R*.94,H),(R*.94-.003,H),(R-.0035,H-.012),(R-.0035,.01),(R*.9,.005),(0,.005)],5),vd,(x,y,z));torno([(0,.007),(R*.82,.007),(R*.82,cheio*H*.95),(0,cheio*H*.95)],mat,(x,y,z));Ms=[]
    me=forma or _v.setdefault('gr',torno([(.0001,-.0042),(.0018,-.003),(.0023,0),(.0018,.003),(.0001,.0042)],None,(0,0,-9),10).data).copy()
    if not forma:
        for i in range(n):top=rd.random()<.3;a=rd.random()*6.28;q=R*.89*(math.sqrt(rd.random()) if top else 1);h=cheio*H*(.96+.04*rd.random()) if top else .01+rd.random()*(cheio*H-.012);Ms.append(Matrix.Translation((x+math.cos(a)*q,y+math.sin(a)*q,z+h))@Euler([rd.random()*6 for _ in'abc']).to_matrix().to_4x4())
        inst(me,mat,Ms)
    tp=tampa or _v.setdefault('tp',madeira('tampa','#7a532f','#a97b4b','#c79c69',0,3));torno(curvo([(0,H-.012),(R*.88,H-.012),(R*.88,H+.001),(R*1.02,H+.002),(R*1.02,H+.02),(0,H+.02)]),tp,(x,y,z))
def graozin(nome,cs,rug=.5):m=Mat(nome);r=m.rnd();m.set(Base_Color=m.ramp(r,[(i/(len(cs)-1),c) for i,c in enumerate(cs)]),Roughness=rug);return m
def solj(sd,w,C,cor=(1,.82,.6),abre=(-.5,.6,-.45,.62),barras=((-.02,.012,-1,1),(-.5,.6,.16,.19)),folhas=0,ang=.012,dist=2.6):
    # sol recortado por janela + folhagem
    sd=V(sd).normalized();sol(sd,w,cor,ang);b0=Mat('bloq',Base_Color='#777777',Roughness=1.);u=sd.cross(V((0,0,1))).normalized();v=u.cross(sd).normalized();C=V(C)+sd*dist;a,b,c,d=abre
    for q in((-4,a,-4,4),(b,4,-4,4),(a,b,d,4),(a,b,-4,c),*barras):
        o=obj('gb',malha([C+u*i+v*j for i,j in((q[0],q[2]),(q[1],q[2]),(q[1],q[3]),(q[0],q[3]))],[(0,1,2,3)]),b0);o.visible_camera=o.visible_glossy=o.visible_diffuse=False
    if folhas:
        g=[]
        for i in range(folhas):v_,f_=folha(.13,.055,.6);w_=v_@np.array(Euler([rd.random()*6 for _ in'abc']).to_matrix()).T+np.array(C+u*rd.uniform(a,b*.5)+v*rd.uniform(c*.3,d)-sd*rd.uniform(.4,1.1));g.append((w_,f_))
        o=obj('gf',merge(g),b0);o.visible_camera=o.visible_glossy=o.visible_diffuse=False
def lant(L,F,w,r=.04):area(L,F,r,w,(1,.88,.68),'lan','DISK')
car=lambda e=2:madeira('carv%d'%e,'#8a6238','#b0834f','#c9a06b',e,2.4,(.35,.5),.1,.3,.15)
nog=lambda e=2:madeira('nog%d'%e,'#2e1a0f','#54351f','#734c30',e,2.4,(.3,.46),.15,.3,.12)
def pelotas(n,cx,cy,sx,sy,z=0,r=.0022,l=.0062,mat=None):
    m=mat or Mat('pel',Base_Color='#1a110b',Roughness=.55);me=torno([(.0001,-l),(r*.6,-l*.8),(r,-l*.3),(r,l*.3),(r*.5,l*.8),(.0001,l)],None,(0,0,-9),12).data;inst(me,m,[Matrix.Translation((cx+rd.gauss(0,sx),cy+rd.gauss(0,sy),z+r*.9))@Euler((math.pi/2+rd.uniform(-.1,.1),0,rd.random()*6)).to_matrix().to_4x4()@Matrix.Scale(rd.uniform(.75,1.15),4) for _ in range(n)])
__all__=[k for k in globals() if not k.startswith('__')]
