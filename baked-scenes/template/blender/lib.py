# Modelagem, materiais, luz, camera e render (bpy + Cycles). Medidas em metros, Z para cima.
import bpy,bmesh,math,random,sys,json,time,os,warnings
import numpy as np
from mathutils import Vector as V, Matrix, Euler, noise
warnings.filterwarnings('ignore')
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
S=bpy.context.scene
def hexa(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return(*[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c],1)
class Mat:
    def __init__(s,name,**k):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED');s.set(**k)
    def set(s,**k):
        for a,v in k.items():s.lig(s.b.inputs[a.replace('_',' ')],v)
        return s
    def lig(s,i,v):
        if isinstance(v,str):v=hexa(v)
        if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,i)
        else:i.default_value=v
    def n(s,t,ins={},out=0,**p):
        n=s.t.nodes.new('ShaderNode'+t)
        for a,v in p.items():setattr(n,a,v)
        for a,v in ins.items():s.lig(n.inputs[a],v)
        return n.outputs[out]
    def co(s,esc=(1,1,1),kind=3,rot=(0,0,0),loc=(0,0,0)):return s.n('Mapping',{0:s.n('TexCoord',out=kind),1:loc,2:rot,3:esc})
    def noi(s,v,sc,d=4,r=.55,dist=0,out=0):return s.n('TexNoise',{0:v,2:sc,3:d,4:r,8:dist},out)
    def ramp(s,f,st):
        n=s.t.nodes.new('ShaderNodeValToRGB');s.lig(n.inputs[0],f);e=n.color_ramp.elements
        while len(e)<len(st):e.new(.5)
        for x,(p,c) in zip(e,st):x.position=p;x.color=hexa(c) if isinstance(c,str) else(c,c,c,1)
        return n.outputs[0]
    def mix(s,f,a,b,mode='MIX'):return s.n('Mix',{0:f,6:a,7:b},2,data_type='RGBA',blend_type=mode)
    def mat(s,op,a,b=0.):return s.n('Math',{0:a,1:b},operation=op)
    def bump(s,h,f=.3,d=.01,nor=None):
        i={0:f,1:d,3:h}
        if nor:i[4]=nor
        return s.n('Bump',i)
    def rnd(s):return s.n('ObjectInfo',out=5)
def obj(name,me,mat=None,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1),smooth=True):
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=sc if hasattr(sc,'__len__') else(sc,)*3
    if mat:
        me.materials.clear();me.materials.append(getattr(mat,'m',mat))
    if smooth and me.polygons:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def malha(vs,fs):
    me=bpy.data.meshes.new('m');me.from_pydata([tuple(v) for v in vs],[],fs);me.update();return me
def chanfro(o,w,seg=3):
    b=o.modifiers.new('b','BEVEL');b.width=w;b.segments=seg;b.limit_method='ANGLE';b.harden_normals=False
    n=o.modifiers.new('w','WEIGHTED_NORMAL');n.keep_sharp=True;return o
def caixa(w,d,h,mat,loc,rot=(0,0,0),r=.003,seg=3):
    x,y,z=w/2,d/2,h/2;me=malha([(a,b,c) for a in(-x,x) for b in(-y,y) for c in(-z,z)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    o=obj('cx',me,mat,loc,rot);return chanfro(o,r,seg) if r else o
def torno(perf,mat,loc=(0,0,0),n=96,rot=(0,0,0),sub=0,sc=1):
    vs=[];fs=[]
    for r,z in perf:
        for i in range(n):a=i/n*math.tau;vs.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(perf)-1):
        for i in range(n):k=(i+1)%n;fs.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    o=obj('tor',malha(vs,fs),mat,loc,rot,sc)
    if sub:m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=sub
    return o
def curvo(p,k=6):
    # suaviza um perfil arredondando os cantos
    o=[]
    for i,q in enumerate(p):
        if i in(0,len(p)-1):o.append(q);continue
        a,b,c=V((*p[i-1],0)),V((*q,0)),V((*p[i+1],0));r=min((a-b).length,(c-b).length)*.4;s=b+(a-b).normalized()*r;e=b+(c-b).normalized()*r
        for t in range(k+1):t/=k;v=s*(1-t)**2+b*2*t*(1-t)+e*t*t;o.append((v.x,v.y))
    return o
def tubo(pts,r,mat,n=16,res=12,fecha=False,raios=None):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=n//4;c.resolution_u=res;c.use_fill_caps=True;s=c.splines.new('NURBS');s.points.add(len(pts)-1);s.order_u=4;s.use_endpoint_u=True;s.use_cyclic_u=fecha
    for i,p in enumerate(pts):s.points[i].co=(*p,1);s.points[i].radius=raios[i] if raios else 1
    o=bpy.data.objects.new('tb',c);S.collection.objects.link(o);c.materials.append(getattr(mat,'m',mat));return o
def inst(me,mat,Ms):
    for M in Ms:o=bpy.data.objects.new('i',me);S.collection.objects.link(o);o.matrix_world=M
    if mat and not me.materials:me.materials.append(getattr(mat,'m',mat))
def merge(geos):
    # junta (verts,faces) numpy numa malha só
    vs=[];fs=[];n=0
    for v,f in geos:vs.append(v);fs.append(f+n);n+=len(v)
    v=np.concatenate(vs);f=np.concatenate(fs);me=bpy.data.meshes.new('mg');me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype('f').ravel());k=f.shape[1];me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype('i').ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i'));me.update(calc_edges=True);return me
def espinha(L,th0,curv,n):
    p=[(0.,0.,th0)];y=z=0.
    for k in range(n):
        th=th0+curv*((k+.5)/n);y+=math.sin(th)*L/n;z+=math.cos(th)*L/n;p.append((y,z,th0+curv*(k+1)/n))
    return p
def folha(L,W,curv=.5,n=14,dobra=.25,forma=lambda t:math.sin(math.pi*min(1,.06+t*.94))**.8,torc=0,th0=.1):
    vs=[];fs=[]
    for k,(y,z,th) in enumerate(espinha(L,th0,curv,n)):
        t=k/n;w=W/2*max(.02,forma(t));tw=torc*t;nr=(math.cos(th),-math.sin(th))
        for s in(-1,-.5,0,.5,1):
            x=s*w*math.cos(tw);h=s*w*math.sin(tw)-abs(s)*w*dobra;vs.append((x,y+nr[0]*h,z+nr[1]*h))
    for k in range(n):
        for j in range(4):a=k*5+j;fs.append((a,a+1,a+6,a+5))
    return np.array(vs),np.array(fs)
def gira(v,a,sc=1,t=(0,0,0)):
    c,s=math.cos(a),math.sin(a);w=v*sc;return np.stack([w[:,0]*c-w[:,1]*s+t[0],w[:,0]*s+w[:,1]*c+t[1],w[:,2]+t[2]],1)
# ---- materiais
def madeira(nome,c1,c2,c3,eixo=0,esc=1,rug=(.32,.5),brilho=0,bumpf=.25,var=.25,poro=1):
    m=Mat(nome);r=m.rnd();e=[9,9,9];e[eixo]=.42;off=m.n('CombineXYZ',{0:m.mat('MULTIPLY',r,37.),1:m.mat('MULTIPLY',r,91.),2:m.mat('MULTIPLY',r,53.)})
    c=m.n('VectorMath',{0:m.co([x*esc for x in e]),1:off},operation='ADD');base=m.noi(c,.55,4,.55,.8);an=m.n('TexWave',{0:c,1:.35,2:14,3:4,4:.5,5:.6},1,wave_type='RINGS',rings_direction='XYZ'[eixo])
    e2=[160,160,160];e2[eixo]=3.;fib=m.noi(m.n('VectorMath',{0:m.co([x*esc for x in e2]),1:off},operation='ADD'),1,5,.7)
    col=m.mix(m.mat('MULTIPLY',an,.22),m.ramp(base,[(.28,c1),(.52,c2),(.75,c3)]),c1);col=m.mix(m.ramp(fib,[(.34,.42),(.5,0.)]),col,c1,'MULTIPLY');hs=m.n('HueSaturation',{0:.5,1:1,2:m.mat('ADD',m.mat('MULTIPLY',r,var*2),1-var),3:1,4:col})
    pf=m.ramp(fib,[(.3,0.),(.5,1.)]);man=m.noi(m.co((3,3,3)),2,4)
    m.set(Base_Color=hs,Roughness=m.n('MapRange',{0:man,1:.3,2:.7,3:rug[0],4:rug[1]}),Normal=m.bump(pf,bumpf*poro,.0012),Coat_Weight=brilho,Coat_Roughness=.12);return m
def metal(nome,cor='#c9ccca',rug=.22,esc=(2,300,2)):
    m=Mat(nome,Metallic=1.,Base_Color=cor);f=m.noi(m.co(esc),1,3);man=m.noi(m.co((8,8,8)),1.5,5);m.set(Roughness=m.mat('ADD',m.mat('MULTIPLY',f,.12),m.mat('ADD',m.mat('MULTIPLY',man,.16),rug-.12)),Normal=m.bump(f,.05,.0004));return m
def parede(nome,cor,b=.12,esc=1):
    m=Mat(nome);c=m.co();n1=m.noi(c,60*esc,6,.65);n2=m.noi(c,2.2,5);m.set(Base_Color=m.mix(m.ramp(n2,[(.3,0.),(.75,.22)]),cor,m.n('HueSaturation',{0:.5,1:1.1,2:.78,3:1,4:cor})),Roughness=.92,Normal=m.bump(n1,b,.004,m.bump(n2,.25,.02)));return m
def barro(nome='barro'):
    m=Mat(nome);c=m.co();a=m.noi(c,9,8,.65);b=m.noi(c,45,5);col=m.ramp(a,[(.3,'#8f4a30'),(.5,'#b5633f'),(.66,'#c57e58'),(.8,'#d9b79c')]);m.set(Base_Color=col,Roughness=.88,Normal=m.bump(b,.25,.0015));return m
def claro(m,k=.9):
    # luz direta e difusa atravessam o vidro (sem cáusticas ele viraria sombra preta)
    t=m.t;lp=t.nodes.new('ShaderNodeLightPath');tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(k,k,k,1);mx=t.nodes.new('ShaderNodeMixShader');out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');t.links.new(m.mat('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']),mx.inputs[0]);t.links.new(m.b.outputs[0],mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0]);return m
def vidro(nome='vidro',cor=(1,1,1,1),rug=.0):return claro(Mat(nome,Base_Color=cor,Roughness=rug,Transmission_Weight=1.,IOR=1.48))
def verde(nome,c1,c2,nerv='#b7cf8e'):
    m=Mat(nome);r=m.rnd();n=m.noi(m.co((6,6,6)),2,4);m.set(Base_Color=m.mix(m.ramp(n,[(.3,0.),(.7,1.)]),c1,c2),Roughness=.38,Subsurface_Weight=.0,Coat_Weight=.15,Coat_Roughness=.3,Normal=m.bump(m.noi(m.co((40,40,40)),2,3),.15,.002))
    # translucidez
    tr=m.t.nodes.new('ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=hexa(c2);mx=m.t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.28;out=next(x for x in m.t.nodes if x.type=='OUTPUT_MATERIAL');m.t.links.new(m.b.outputs[0],mx.inputs[1]);m.t.links.new(tr.outputs[0],mx.inputs[2]);m.t.links.new(mx.outputs[0],out.inputs[0]);return m
def terra():
    m=Mat('terra');c=m.co();a=m.noi(c,70,8,.7);m.set(Base_Color=m.ramp(a,[(.3,'#140d08'),(.6,'#3a281a'),(.8,'#5b4431')]),Roughness=1.,Normal=m.bump(a,1.,.01));return m
_v={}
def vaso(loc,R=.1,H=.19,planta='sans',seed=1,nf=14,L=.45,W=.055,prato=True):
    rd=random.Random(seed);b=_v.setdefault('b',barro());tr=_v.setdefault('t',terra());vd=_v.setdefault('v',[verde('f1','#1d4a26','#4f8a3c'),verde('f2','#2c5f33','#79a64d')]);x,y,z=loc
    if prato:torno(curvo([(0,.004),(0,0),(R*.95,0),(R*1.18,.02),(R*1.13,.022),(R*.92,.008),(0,.008)]),b,(x,y,z));z+=.008
    torno(curvo([(0,0),(R*.72,0),(R*.93,H*.8),(R*1.04,H*.8),(R*1.07,H),(R*.95,H),(R*.88,H*.8),(R*.85,H*.7)]),b,(x,y,z),rot=(0,0,rd.random()*6))
    vs=[(0,0,0)];n=60;pr=torno([(0.0001,H*.86),(R*.3,H*.87),(R*.6,H*.86),(R*.92,H*.855)],tr,(x,y,z),n)
    zz=z+H*.84;gs=[[],[]]
    if planta=='sans':
        for i in range(nf):
            l=L*(.6+rd.random()*.5);v,f=folha(l,W*(.8+rd.random()*.5),rd.random()*.5,18,.3,lambda t:(.6+.5*math.sin(min(1,t/.6)*1.57))*(1 if t<.62 else max(.02,1-((t-.62)/.38)**2)),rd.uniform(-.9,.9),.03+rd.random()*.22);a=rd.random()*6.28;q=R*.5*rd.random();gs[i%2].append((gira(v,a,1,(x+math.cos(a+1.57)*q,y+math.sin(a+1.57)*q,zz)),f))
    if planta=='samb':
        for i in range(nf):
            a=i*2.4+rd.uniform(-.2,.2);l=L*(.6+rd.random()*.5);cv=1.2+rd.random()*1.1;N=34;e=espinha(l,.12+rd.random()*.35,cv,N)
            for k in range(3,N+1):
                t=k/N;y0,z0,th=e[k];T=V((0,math.sin(th),math.cos(th)));Nn=V((0,math.cos(th),-math.sin(th)));ll=l*.21*math.sin(math.pi*min(1,t*.88+.1))**.8
                for s in(-1,1):
                    d=(V((s,0,0))+T*.32).normalized();w=(T-d*T.dot(d)).normalized();pv=[];m=6
                    for q in range(m+1):
                        u=q/m;c=V((0,y0,z0))+d*ll*u-V((0,0,1))*ll*.28*u*u+Nn*ll*.05*u;h=min(ll*.085,l/N*.36)*max(.03,math.sin(math.pi*min(1,.12+u*.88))**.6)
                        for g in(-1,0,1):pv.append(c+w*h*g+Nn*(h*.25*abs(g)))
                    f=[(r*3+j,r*3+j+1,r*3+j+4,r*3+j+3) for r in range(m) for j in(0,1)];gs[(i+k//9)%2].append((gira(np.array(pv),a,1,(x,y,zz)),np.array(f)))
            tubo([(x-math.sin(a)*p[0],y+math.cos(a)*p[0],zz+p[1]) for p in e[::3]],.0016,vd[0],8,4)
    for i in(0,1):
        if gs[i]:obj('fol',merge(gs[i]),vd[i])
# ---- luz, câmera e render
def area(loc,alvo,tam,w,cor=(1,1,1),grupo='',forma='RECTANGLE',tam2=None):
    l=bpy.data.lights.new('l','AREA');l.energy=w;l.color=cor;l.shape=forma;l.size=tam;l.size_y=tam2 or tam;o=bpy.data.objects.new('l',l);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();o.lightgroup=grupo;o.visible_camera=False;return o
def pontual(loc,w,cor,r,grupo=''):
    l=bpy.data.lights.new('p','POINT');l.energy=w;l.color=cor;l.shadow_soft_size=r;o=bpy.data.objects.new('p',l);S.collection.objects.link(o);o.location=loc;o.lightgroup=grupo;return o
def sol(d,w,cor,ang=.01,grupo=''):
    l=bpy.data.lights.new('s','SUN');l.energy=w;l.color=cor;l.angle=ang;o=bpy.data.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(-V(d)).to_track_quat('-Z','Y').to_euler();o.lightgroup=grupo;return o
def mundo(hdr=None,f=1.,rot=0,cor=None,grupo='',sat=.6):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;bg=next(n for n in t.nodes if n.type=='BACKGROUND');bg.inputs[1].default_value=f
    if hdr:
        e=t.nodes.new('ShaderNodeTexEnvironment');p=f'{ROOT}/hdr/{hdr}.exr';e.image=bpy.data.images.load(p);mp=t.nodes.new('ShaderNodeMapping');tc=t.nodes.new('ShaderNodeTexCoord');mp.inputs[2].default_value=(0,0,rot);t.links.new(tc.outputs[0],mp.inputs[0]);t.links.new(mp.outputs[0],e.inputs[0]);hs=t.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=sat;t.links.new(e.outputs[0],hs.inputs['Color']);t.links.new(hs.outputs[0],bg.inputs[0])
    else:bg.inputs[0].default_value=(*cor,1)
    w.lightgroup=grupo
def camera(pos,alvo,mm=50,foco=None,f=2.8):
    c=bpy.data.cameras.new('c');c.lens=mm;c.sensor_width=36;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=pos;o.rotation_euler=(V(alvo)-V(pos)).to_track_quat('-Z','Y').to_euler();S.camera=o;c.clip_start=.01
    if f:c.dof.use_dof=True;c.dof.focus_distance=(V(foco or alvo)-V(pos)).length;c.dof.aperture_fstop=f
    return o
def dispositivo():
    # GPU quando existir (Metal, OptiX, CUDA, HIP); DEVICE=CPU força a CPU
    if os.environ.get('DEVICE')=='CPU':return 'CPU'
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        for t in('METAL','OPTIX','CUDA','HIP'):
            try:p.compute_device_type=t;p.get_devices()
            except Exception:continue
            if any(d.type==t for d in p.devices):
                for d in p.devices:d.use=d.type==t
                return 'GPU'
    except Exception:pass
    return 'CPU'
def render(nome,grupos=(),W=1600,H=1280,spp=96,exp=0,borda=None,irr=True):
    S.render.engine='CYCLES';c=S.cycles;c.device=dispositivo();c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=8;c.diffuse_bounces=4;c.glossy_bounces=4;c.transmission_bounces=8;c.transparent_max_bounces=8;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=6;c.blur_glossy=.5
    S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=int(os.environ.get('PCT',100));c.samples=int(os.environ.get('SPP',spp));S.render.film_transparent=False;S.render.use_persistent_data=True
    if borda:S.render.use_border=S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=borda
    vl=S.view_layers[0]
    if irr:vl.use_pass_diffuse_direct=vl.use_pass_diffuse_indirect=True
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast' if 0 else 'None';S.view_settings.exposure=exp
    i=S.render.image_settings;setattr(i,'media_type','MULTI_LAYER_IMAGE') if hasattr(i,'media_type') else None;i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='16';p=ROOT+'/out/'+nome;S.render.filepath=p+'.exr'
    bpy.context.view_layer.update();cam=S.camera;d=dict(m=[list(r) for r in cam.matrix_world],fov=2*math.degrees(math.atan(18/cam.data.lens*H/W)));json.dump(d,open(p+'.json','w'))
    for g in (grupos or ('',)):
        if os.environ.get('SO') and g!=os.environ['SO']:continue
        for o in S.objects:
            if o.type=='LIGHT':o.hide_render=bool(g) and o.lightgroup!=g
        bg=next(n for n in S.world.node_tree.nodes if n.type=='BACKGROUND');bg['f']=bg.get('f',bg.inputs[1].default_value);bg.inputs[1].default_value=bg['f'] if(not g or S.world.lightgroup==g) else 0
        for m in bpy.data.materials:
            if 'grupo' in m:b=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];m['forca']=m.get('forca',b.default_value);b.default_value=m['forca'] if g==m['grupo'] else 0
        S.render.filepath=p+('_'+g if g else '')+'.exr';t=time.time();bpy.ops.render.render(write_still=True);print(nome,g,'%.0fs'%(time.time()-t),flush=True)
