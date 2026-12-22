# Uma funcao por cena: modela, ilumina e chama camera(). Devolve os grupos de luz:
#   ()             um render so
#   ('amb','lan')  um render por grupo (luzes criadas com grupo='amb' / 'lan'), misturados ao vivo
from kit import *

def ants():
    azulejo(-1,1,.9,1.7,.075,irreg=.008);caixa(3,.64,.04,car(0),(0,-.31,.88),r=.004)
    ac=graozin('acu',['#f4f1e8','#ffffff','#ece6d6'],.35);R=.062;x,y=.235,-.17
    torno(curvo([(0,0),(.05,0),(.064,.02),(.068,.06),(.06,.1),(.055,.102),(.056,.095),(.062,.06),(.058,.022),(.046,.008),(0,.008)]),Mat('cer',Base_Color='#1f5a50',Roughness=.16,Coat_Weight=.5),(x,y,.9));torno([(.0001,.088),(.04,.083),(.058,.078)],ac,(x,y,.9))
    cube=caixa(.0011,.0011,.0011,ac,(0,0,-9),r=0).data;inst(cube,None,[Matrix.Translation((x-.085+rd.gauss(0,.028)-abs(rd.gauss(0,.02)),y-.085+rd.gauss(0,.017),.9006+max(0,.004-.09*rd.random()*.05)))@Euler([rd.random()*6 for _ in'abc']).to_matrix().to_4x4() for _ in range(2600)])
    rbox(.3,.2,.022,(.33,-.38,.911),.03,nog(0),(0,0,-.35),.003);pao=Mat('pao');c=pao.co();a=pao.noi(c,14,6);z=pao.n('SeparateXYZ',{0:c},2);pao.set(Base_Color=pao.mix(pao.ramp(a,[(.35,0.),(.65,1.)]),'#8a4a1c','#c98a48'),Roughness=.6,Normal=pao.bump(a,.5,.006));almofada(.19,.11,.1,pao,(.345,-.37,.962),(0,0,-.5),.42,.003,sd=3)
    pote(-.33,-.13,.9,.05,.19,.7,graozin('arr',['#e9e0c8','#f3ecd8']));vaso((-.235,-.1,.9),.045,.085,'sans',4,10,.17,.026)
    mundo('apartment',.55,.4);solj((-.75,-.9,.95),6,(.02,-.2,.95),folhas=26);area((1,-1.8,2.2),(0,-.1,.95),1.4,9,(.9,.95,1));camera((-.02,-.83,1.3),(0,-.2,.95),52,(.02,-.3,.9),5)
    return ()

def baseboard():
    assoalho(-2.2,1.6,-1.8,0,('#5f3f26','#80593a','#9c7550'));wa=parede('par','#cfd6c8',.1)
    caixa(4,.1,2.6,wa,(-1.2,.05,1.3),r=0);caixa(.1,3,2.6,wa,(.45,-1.4,1.3),r=0);rodape(4,(-1.55,0,0));rodape(3,(.4,-1.5,0),-math.pi/2)
    vaso((-.42,-.24,0),.1,.18,'sans',3,14,.42,.05);pelotas(34,.14,-.17,.075,.055);pelotas(12,-.05,-.12,.1,.03);pelotas(8,.32,-.35,.02,.08)
    ti=Mat('tom',Base_Color='#e6e4da',Roughness=.35);rbox(.12,.012,.075,(-.1,-.004,.28),.008,ti,(0,0,0),.002,'y');[torno([(0,0),(.0028,0),(.0028,.002),(0,.002)],Mat('fur',Base_Color='#0c0c0c',Roughness=.8),(-.1+a,-.0105,.28+b),16,(math.pi/2,0,0)) for a,b in((-.03,0),(-.02,.006),(-.01,0),(.01,0),(.02,.006),(.03,0))]
    mundo(cor=(.1,.2,.24),f=.10,grupo='amb');area((-1.8,-1.6,1.9),(0,-.1,.1),.9,9,(.42,.72,.95),'amb');area((-.2,-2.2,2.2),(0,0,.2),1.6,2.6,(.5,.8,.75),'amb');lant((-.62,-1.35,.95),(.12,-.17,0),30);camera((-.17,-1.02,.62),(.06,-.13,.085),46,(.12,-.18,0),5)
    return ('amb','lan')

def bucket():
    rd=random.Random(6)
    # chão de terra ondulado
    te=terra();n=160;vs=[];
    for j in range(n+1):
        for i in range(n+1):x=(i/n-.5)*5;y=(j/n-.3)*5;vs.append((x,y,.018*noise.noise(V((x*2,y*2,0)))+.006*noise.noise(V((x*9,y*9,3)))))
    obj('chao',malha(vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]),te)
    RB,HB=.172,.30
    # grama em touceiras instanciadas
    def lam(nome,a,b,c):
        m=Mat(nome);r=m.rnd();z=m.n('SeparateXYZ',{0:m.n('TexCoord',out=3)},2);t=m.n('MapRange',{0:z,1:0.,2:.085});col=m.mix(t,a,m.mix(r,b,c));m.set(Base_Color=col,Roughness=.42,Specular_IOR_Level=.35);tr=m.t.nodes.new('ShaderNodeBsdfTranslucent');m.lig(tr.inputs[0],m.mix(r,b,c));mx=m.t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.38;out=next(x for x in m.t.nodes if x.type=='OUTPUT_MATERIAL');m.t.links.new(m.b.outputs[0],mx.inputs[1]);m.t.links.new(tr.outputs[0],mx.inputs[2]);m.t.links.new(mx.outputs[0],out.inputs[0]);return m
    mv=[lam('g1','#1c3312','#4d7a27','#6f9a38'),lam('g2','#20380f','#5d8b2c','#8aa947'),lam('g3','#3a3318','#a8965a','#8f9a4e')]
    tf=[]
    for k in range(12):
        gs=[]
        for b in range(46 if k<10 else 16):
            L=rd.uniform(.035,.10)*(1.15 if k%3==0 else .9);v,f=folha(L,rd.uniform(.0022,.0042),rd.uniform(.3,1.9),7,.35,lambda t:(1-t)**.55,rd.uniform(-1,1),rd.uniform(.05,.55));a=rd.random()*6.28;q=abs(rd.gauss(0,.017));gs.append((gira(v,a,1,(rd.gauss(0,.017),rd.gauss(0,.017),-.004)),f))
        me=merge(gs);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(mv[0 if k<6 else 1 if k<10 else 2].m);tf.append(me)
    cnt=0
    while cnt<9000:
        x,y=rd.uniform(-1.15,1.15),rd.uniform(-.95,2.2)
        if math.hypot(x,y)<RB+.004 or(y>1.15 and rd.random()<.3):continue
        if x>.36+.03*math.sin(y*9) and y<.62 and x<.74+.02*math.sin(y*7) and rd.random()<.985:continue
        k=rd.randrange(12) if rd.random()<.55 else rd.randrange(10);o=bpy.data.objects.new('g',tf[k]);S.collection.objects.link(o);o.location=(x,y,.018*noise.noise(V((x*2,y*2,0))));s=rd.uniform(.75,1.25)*(1+.3*noise.noise(V((x*3,y*3,5))));o.scale=(s,s,s);o.rotation_euler=(rd.gauss(0,.1),rd.gauss(0,.1),rd.random()*6.28);cnt+=1
    # pedras do caminho
    pe=Mat('pedra');c=pe.co();a=pe.noi(c,7,9,.7);pe.set(Base_Color=pe.mix(pe.ramp(pe.noi(c,5,6),[(.55,0.),(.7,.6)]),pe.ramp(a,[(.3,'#46443e'),(.6,'#6d6a61'),(.8,'#8d897d')]),'#5c6a45'),Roughness=.9,Normal=pe.bump(a,.8,.012))
    for y,w,h in((-.42,.33,.36),(.03,.31,.40),(.45,.34,.34)):
        m=40;vs=[(0,0,.022)];
        for r_,z in((.35,.023),(.7,.022),(.92,.018),(1,.006),(1.01,-.03)):
            for i in range(m):t=i/m*6.283;q=(abs(math.cos(t))**4+abs(math.sin(t))**4)**-.25*(1+.06*noise.noise(V((math.cos(t)*2,math.sin(t)*2,y*9))));vs.append((math.cos(t)*w/2*r_*q,math.sin(t)*h/2*r_*q,z+.004*noise.noise(V((math.cos(t)*r_*3,math.sin(t)*r_*3,y*5)))))
        fs=[(0,1+i,1+(i+1)%m) for i in range(m)]+[(1+k*m+i,1+(k+1)*m+i,1+(k+1)*m+(i+1)%m,1+k*m+(i+1)%m) for k in range(4) for i in range(m)];o=obj('ps',malha(vs,fs),pe,(.55,y,0),(0,0,rd.uniform(-.15,.15)));u=o.modifiers.new('s','SUBSURF');u.render_levels=3
    # folhas secas
    fs_=[Mat('s%d'%i,Base_Color=c,Roughness=.75) for i,c in enumerate(['#8a5a2a','#a5792f','#6e4323'])]
    for i in range(34):
        v,f=folha(rd.uniform(.03,.055),rd.uniform(.016,.028),rd.uniform(.8,2),8,.3);x,y=rd.uniform(-.7,.8),rd.uniform(-.6,1.2)
        if math.hypot(x,y)<.24:continue
        obj('sc',merge([(v,f)]),fs_[i%3],(x,y,.05 if x<.38 or x>.7 else .028),(rd.uniform(1.2,1.9),rd.uniform(-.4,.4),rd.random()*6))
    # balde plástico
    pl=Mat('plast');c=pl.co();ri=pl.noi(pl.co((40,40,2)),2,6,.7);su=pl.noi(c,5,8,.7);pl.set(Base_Color=pl.mix(pl.ramp(su,[(.5,0.),(.75,.45)]),'#0a7468','#5e8f80'),Roughness=pl.n('MapRange',{0:ri,1:.3,2:.7,3:.28,4:.5}),Normal=pl.bump(ri,.08,.001),Subsurface_Weight=.06)
    r0=RB*.8
    B=lambda z:r0+(RB-r0)*z/HB
    torno(curvo([(0,.012),(r0-.02,.012),(r0-.016,0),(r0,0),(B(.05),.05),(B(.05)+.004,.053),(B(.06)+.004,.06),(B(.063),.063),(B(.215),.215),(B(.215)+.0055,.218),(B(.228)+.0055,.228),(B(.231),.231),(B(HB-.01),HB-.01),(RB+.009,HB-.012),(RB+.0115,HB-.004),(RB+.008,HB+.002),(RB+.001,HB+.002),(RB-.003,HB-.004),(B(.02)-.0035,.022),(r0-.012,.016),(0,.016)],4),pl,(0,0,.004),160);torno([(0.0001,.1),(B(.1)-.03,.1),(B(.112)-.004,.112)],pl,(0,0,.004),96)
    az=metal('arame','#aeb3b0',.25,(40,40,40));al=[];an=.75
    for i in range(25):a=i/24*math.pi;px=math.cos(a)*(RB+.012);py=-math.sin(a)*(RB+.022);al.append((px,py*math.cos(.0),HB-.03-math.sin(a)*.085))
    M=Matrix.Rotation(an,4,'Z');al=[tuple(M@V(p)) for p in al];tubo(al,.0022,az,12,8);tubo(al[10:15],.0085,Mat('cabo',Base_Color='#d8d3c2',Roughness=.5),16,8)
    for s in(-1,1):p=M@V((s*(RB+.006),0,HB-.03));torno(curvo([(0,0),(.014,0),(.014,.006),(.008,.01),(0,.01)]),pl,p,32,(0,math.pi/2*s,an))
    # vasos, cerca e folhagem de fundo
    vaso((-.52,.55,.01),.12,.2,'samb',3,22,.46);vaso((-.1,.92,.01),.13,.23,'sans',7,17,.5,.06);vaso((.33,.98,.01),.09,.16,'samb',12,15,.36)
    ce=madeira('cerca','#6d6a5c','#a5a08c','#c9c4ae',2,1.5,(.6,.85),0,.6,.25)
    for i in range(-9,14):caixa(.115,.02,1.5,ce,(i*.122,1.55+rd.gauss(0,.004),.75+rd.uniform(-.02,.02)),(0,rd.gauss(0,.006),rd.gauss(0,.02)),.003)
    mundo('forest',.75,.6);sd=V((-.62,-.10,1.05)).normalized();sol(sd,6.2,(1,.88,.68),.010)
    g=verde('gb','#335522','#557733');gs=[];C=V((.1,.1,.2))+sd*3;u=sd.cross(V((0,1,0))).normalized();v=u.cross(sd).normalized()
    for i in range(420):
        a,b=rd.uniform(-1.6,1.6),rd.uniform(-1.6,1.6)
        if noise.noise(V((a*1.7,b*1.7,2)))<.06 or math.hypot(a,b)<.2:continue
        v_,f_=folha(rd.uniform(.1,.18),rd.uniform(.05,.08),.6);gs.append((v_@np.array(Euler([rd.random()*6 for _ in'abc']).to_matrix()).T+np.array(C+u*a+v*b-sd*rd.uniform(0,.8)),f_))
    o=obj('gob',merge(gs),g);o.visible_camera=o.visible_glossy=o.visible_diffuse=False
    camera((.10,-.92,1.12),(.035,.045,.215),58,(0,-.02,.27),5.6)
    return ()
