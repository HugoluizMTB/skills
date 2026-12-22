// Agua com ondas, refracao e larvas dentro de um balde (raio R, nivel NIV, fundo FUN).
import {THREE,V,clamp,lerp,damp,rng,material,matSombra,tampa,plano,pinta,LUZ} from './core.js';
const NIV=.255,FUN=.106,R=.1615;
export default function(U,tx){const cena=new THREE.Scene(),agua=new THREE.Scene(),r=rng(33);const sd=V(-.62,-.10,1.05).normalize();U.L.value.copy(sd).multiplyScalar(40);
  const borda=new THREE.LatheGeometry([[.1645,NIV-.004],[.1695,.300],[.173,.306],[.181,.306],[.1835,.299],[.181,.292],[.176,.292],[.165,.22]].map(p=>new THREE.Vector2(...p)),96).rotateX(Math.PI/2);tampa(agua,borda,[0,0,0]);tampa(cena,new THREE.LatheGeometry([[.139,.004],[.1485,.05],[.166,.215],[.176,.292],[.1835,.299],[.173,.306],[.1705,.3]].map(p=>new THREE.Vector2(...p)),96).rotateX(Math.PI/2),[0,0,0]);
  const NL=30,v2=a=>a.map(p=>new THREE.Vector2(...p));
  // larva: cabeça, tórax, abdome segmentado e sifão
  const pf=[[0,-.5]];for(let i=0;i<=60;i++){const t=i/60;let w=t<.13?.062*Math.sqrt(Math.max(0,1-((t-.065)/.068)**2)):t<.17?.03:t<.33?.03+.062*Math.sin((t-.17)/.16*Math.PI):t<.86?(.05-.026*(t-.33)/.53)*(1-.2*Math.pow(Math.abs(Math.sin((t-.33)/.53*Math.PI*8+1.57)),6)):.017-.007*(t-.86)/.14;pf.push([Math.max(w,.004),t-.5])}pf.push([0,.5]);
  const lg=pinta(new THREE.LatheGeometry(v2(pf),12),(k,x,y)=>{const t=y+.5;k.set(t<.14?'#3b2616':t<.34?'#4a3722':'#6b573c');if(t>.34)k.multiplyScalar(.75+.35*Math.abs(Math.sin((t-.33)/.53*Math.PI*8)));if(Math.abs(x)<.02&&t>.2)k.multiplyScalar(.5)}),fa=new THREE.InstancedBufferAttribute(new Float32Array(NL*2),2);lg.setAttribute('aF',fa);
  const BEND='float bp=p.y+.5;p.x+=sin(p.y*5.5+aF.x)*aF.y*(.3+abs(p.y)*1.3);';
  const L=new THREE.InstancedMesh(lg,material(U,{vc:true,gloss:.25,duro:30,trans:.7,vpars:'attribute vec2 aF;',vert:BEND}),NL);L.frustumCulled=false;cena.add(L);
  // cerdas laterais
  const cp=[],cl=[];for(let i=0;i<26;i++){const y=i<8?-.3+i*.02:-.12+(i-8)*.026,s=i%2?1:-1,l=i<8?.13:.075;cp.push(s*.03,y,0,s*(.03+l),y+(r()-.5)*.05,(r()-.5)*.1,s*.03,y+.006,0)}for(let i=0;i<8;i++)cp.push((r()-.5)*.01,-.49,0,(i/7-.5)*.11,-.55,(r()-.5)*.04,(r()-.5)*.01+.006,-.49,0);
  const cg=new THREE.BufferGeometry();cg.setAttribute('position',new THREE.Float32BufferAttribute(cp,3));cg.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(cp.length/3*2),2));cg.computeVertexNormals();cg.setAttribute('aF',fa);const Ce=new THREE.InstancedMesh(cg,material(U,{side:THREE.DoubleSide,gloss:0,transparent:true,opac:.6,vpars:'attribute vec2 aF;',vert:BEND+'vC=vec3(.16,.10,.05);'}),NL);Ce.frustumCulled=false;Ce.instanceMatrix=L.instanceMatrix;Ce.userData.sem=true;cena.add(Ce);
  const ls=[];for(let i=0;i<NL;i++){const a=r()*6.28,d=Math.sqrt(r())*.142;ls.push({x:Math.cos(a)*d,y:Math.sin(a)*d,z:-.007,vx:0,vy:0,a:r()*6.28,f:r()*9,am:.03,e:0,t:r()*6,s:.015+r()*.009,inc:.95+r()*.4})}
  // onda
  const K=110,LL=2*(R+.004),cs=LL/K,W=K+1,h0=new Float32Array(W*W),h1=new Float32Array(W*W),mk=new Uint8Array(W*W),pos=new Float32Array(W*W*3),nh=new Float32Array(W*W*3),ix=[];
  for(let j=0;j<W;j++)for(let i=0;i<W;i++){const k=j*W+i,x=-LL/2+i*cs,y=-LL/2+j*cs;pos[k*3]=x;pos[k*3+1]=y;pos[k*3+2]=NIV;mk[k]=Math.hypot(x,y)<R?1:0}
  for(let j=0;j<K;j++)for(let i=0;i<K;i++)if(Math.hypot(-LL/2+(i+.5)*cs,-LL/2+(j+.5)*cs)<R+cs){const a=j*W+i;ix.push(a,a+1,a+W,a+1,a+W+1,a+W)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('nh',new THREE.BufferAttribute(nh,3));g.setIndex(ix);
  const am=new THREE.ShaderMaterial({uniforms:{...U,C:{value:null},ceu:{value:tx.ceu},res:{value:new THREE.Vector2()},sd:{value:sd},k:{value:1}},vertexShader:'attribute vec3 nh;varying vec3 vP,vH;void main(){vP=position;vH=nh;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
   fragmentShader:LUZ+`uniform sampler2D C,ceu;uniform vec2 res;uniform vec3 sd;uniform float k,T;varying vec3 vP,vH;
   void main(){float R=length(vP.xy);if(R>${R+.0012})discard;vec2 mi=sin(vP.xy*vec2(95.,70.)+T*vec2(1.1,.8))*.004+sin(vP.yx*vec2(210.,170.)+T*vec2(1.9,1.4))*.0022;vec3 N=normalize(vec3(-vH.xy-mi+vP.xy/R*smoothstep(${R-.004},${R},R)*-.9,1.));
   vec2 u=gl_FragCoord.xy/res;vec2 of=N.xy*vec2(.055,.04)*k;vec3 c=texture2D(C,u+of).rgb;c.r=texture2D(C,u+of*1.05).r;c.b=texture2D(C,u+of*.95).b;
   c*=mix(vec3(1.),vec3(.62,.86,.74),.75);c*=1.+clamp(-vH.z,-.55,1.6);
   vec3 W=normalize(cam-vP),Rf=reflect(-W,N);float f=.02+.98*pow(1.-max(dot(N,W),0.),5.);vec2 eu=vec2(fract(atan(Rf.y,Rf.x)/6.2832+.5+.0955),clamp(asin(clamp(Rf.z,-1.,1.))/3.1416+.5,0.,1.));
   vec3 E,Am;luz(vec3(vP.xy,.3),E,Am);c+=dec(texture2D(ceu,eu))*f*5.;c+=vec3(1.,.9,.72)*pow(max(dot(Rf,sd),0.),900.)*9.*smoothstep(.12,.6,E.g);
   c*=1.-.28*smoothstep(${R-.006},${R+.001},R);gl_FragColor=vec4(c,1.);}`});
  const ma=new THREE.Mesh(g,am);ma.frustumCulled=false;agua.add(ma);
  const gota=(x,y,f,ra)=>{const a=Math.round((x+LL/2)/cs),b=Math.round((y+LL/2)/cs),k=Math.ceil(ra/cs);for(let j=-k;j<=k;j++)for(let i=-k;i<=k;i++){const u=a+i,w=b+j;if(u<1||w<1||u>=K||w>=K||!mk[w*W+u])continue;h1[w*W+u]-=f*Math.exp(-(i*i+j*j)*cs*cs/(ra*ra*.35))}};
  const local=m=>{const h=plano(m,V(0,0,1),-NIV);return h&&Math.hypot(h.x,h.y)<R-.004?h:null},assusta=(x,y,ra)=>{for(const l of ls){const d=Math.hypot(l.x-x,l.y-y);if(d<ra){l.e=1;l.t=2.5+r()*3;const k=.11*(1-d/ra)+.03;l.vx+=(l.x-x)/(d+.01)*k;l.vy+=(l.y-y)/(d+.01)*k}}};
  const m4=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler(),p=V(),s=V();let ult=null,ac=0,prox=1;
  return{cena,agua,am,sombras:[matSombra(U,V(0,0,1),-FUN,'length(q.xy)<.15')],raio:3.2,vento:.0011,sinal:()=>V(0,0,NIV),lado:.3,zoom:.56,cy:.475,k:.99,
  clique(m){const l=local(m);if(l){gota(l.x,l.y,.0085,.02);assusta(l.x,l.y,.12)}},
  passo(dt,t,m){const l=m.dentro?local(m):null;if(l&&ult&&m.mexeu){const d=l.distanceTo(ult),k=Math.min(10,Math.ceil(d/.006));for(let i=1;i<=k;i++)gota(lerp(ult.x,l.x,i/k),lerp(ult.y,l.y,i/k),.0007,.013);if(d>.0015)assusta(l.x,l.y,.05)}ult=l;
    prox-=dt;if(prox<0){prox=.8+r()*1.6;const z=ls[r()*NL|0];if(!z.e)gota(z.x,z.y,.0006,.007)}
    ac=Math.min(ac+dt,.05);while(ac>1/100){ac-=1/100;for(let j=1;j<K;j++)for(let i=1;i<K;i++){const k=j*W+i;if(!mk[k])continue;const c=h1[k],a=mk[k-1]?h1[k-1]:c,b=mk[k+1]?h1[k+1]:c,d=mk[k-W]?h1[k-W]:c,f=mk[k+W]?h1[k+W]:c;h0[k]=(c+(c-h0[k])*.985+(a+b+d+f-4*c)*.2)*.9985}for(let k=0;k<h1.length;k++){const v=h1[k];h1[k]=h0[k];h0[k]=v}}
    for(let j=1;j<K;j++)for(let i=1;i<K;i++){const k=j*W+i;if(!mk[k])continue;const c=h1[k],a=mk[k-1]?h1[k-1]:c,b=mk[k+1]?h1[k+1]:c,d=mk[k-W]?h1[k-W]:c,f=mk[k+W]?h1[k+W]:c;pos[k*3+2]=NIV+clamp(c,-.012,.012);nh[k*3]=(b-a)/(2*cs);nh[k*3+1]=(f-d)/(2*cs);nh[k*3+2]=(a+b+d+f-4*c)/(cs*cs)*.012}
    g.attributes.position.needsUpdate=g.attributes.nh.needsUpdate=true;
    for(let i=0;i<NL;i++){const l=ls[i];l.t-=dt;if(l.e&&l.t<0){l.e=0;l.t=4+r()*7}else if(!l.e&&l.t<0){l.t=4+r()*8;if(r()<.35){l.e=1;l.t=1.5+r()*2}}
      const sub=!l.e&&l.z<-.014;l.z=damp(l.z,l.e?-.06-.07*((i*.37)%1):-.007,l.e?2.2:.7,dt);l.am=damp(l.am,l.e?.42:sub?.3:.05,5,dt);l.f+=dt*(l.e?19:sub?13:2.2);const im=(l.e||sub)?.05:.002;l.vx+=Math.sin(l.a)*im*dt*2+(r()-.5)*im*dt*7;l.vy+=Math.cos(l.a)*im*dt*2+(r()-.5)*im*dt*7;l.a+=(r()-.5)*dt*90*im;const k=Math.exp(-2.4*dt);l.vx*=k;l.vy*=k;l.x+=l.vx*dt;l.y+=l.vy*dt;const d=Math.hypot(l.x,l.y),mx=.147+l.z*.13;if(d>mx){l.x*=mx/d;l.y*=mx/d;l.a+=2.2;l.vx*=-.3;l.vy*=-.3}
      e.set(l.inc,0,l.a,'ZYX');L.setMatrixAt(i,m4.compose(p.set(l.x,l.y,NIV+l.z),q.setFromEuler(e),s.setScalar(l.s)));fa.setXY(i,l.f,l.am)}
    L.instanceMatrix.needsUpdate=fa.needsUpdate=true}}}
