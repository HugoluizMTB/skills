// Luz lida do render, sombras projetadas, fundo e composicao final.
import * as THREE from 'three';
export {THREE};
export const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),clamp=THREE.MathUtils.clamp,lerp=THREE.MathUtils.lerp,damp=THREE.MathUtils.damp;
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const DEC='vec3 dec(vec4 t){return pow(t.rgb,vec3(2.4))*3.;}\n';
// luz do cenário lida do próprio render; U é compartilhado por tudo que é dinâmico na cena
export const uniforms=()=>({A:{value:null},B:{value:null},IA:{value:null},IB:{value:null},VP:{value:new THREE.Matrix4()},L:{value:V()},F:{value:V()},eA:{value:1},eB:{value:0},modo:{value:0},cam:{value:V()},T:{value:0}});
export const LUZ=DEC+`uniform sampler2D IA,IB;uniform mat4 VP;uniform vec3 L,F,cam;uniform float eA,eB;uniform int modo;
float facho(vec3 P){vec3 a=normalize(P-L),b=normalize(F-L);float d=acos(clamp(dot(a,b),-1.,1.))/.145;return exp(-d*d*2.6)*.75+smoothstep(1.12,.9,d)*.42+smoothstep(2.6,.9,d)*.05;}
void luz(vec3 P,out vec3 E,out vec3 Am){vec4 c=VP*vec4(P,1.);vec2 u=clamp(c.xy/c.w*.5+.5,.002,.998);vec3 a=dec(texture2D(IA,u))*2.;
 if(modo==0){E=a*.78*eA;Am=a*.3*eA;}else if(modo==1){E=dec(texture2D(IB,u))*2.*facho(P)*eB;Am=a*eA;}else{vec3 d=P-L;E=vec3(1.,.72,.40)*eB*.075/(dot(d,d)+.006);Am=vec3(.05,.075,.10)*eA;}}
`;
export function material(U,o={}){return new THREE.ShaderMaterial({uniforms:{...U,gloss:{value:o.gloss??.3},duro:{value:o.duro??40},trans:{value:o.trans??0},mapa:{value:o.mapa??null},opac:{value:o.opac??1}},side:o.side??THREE.FrontSide,transparent:!!o.transparent,depthWrite:o.depthWrite??true,defines:{...(o.mapa?{MAPA:1}:{}),...(o.base?{BASE:1}:{}),...(o.defs||{})},vertexColors:!!o.vc,
 vertexShader:`varying vec3 vN,vP,vC,vB;varying vec2 vU;${o.vpars||''}
 void main(){vec3 p=position,n=normal;vU=uv;vC=vec3(1.);
 #ifdef USE_COLOR
 vC*=color;
 #endif
 #ifdef USE_INSTANCING_COLOR
 vC*=instanceColor;
 #endif
 ${o.vert||''}
 vec4 w=vec4(p,1.);
 #ifdef USE_INSTANCING
 w=instanceMatrix*w;n=mat3(instanceMatrix)*n;vB=(modelMatrix*instanceMatrix[3]).xyz;
 #endif
 w=modelMatrix*w;vP=w.xyz;vN=normalize(mat3(modelMatrix)*n);gl_Position=projectionMatrix*viewMatrix*w;}`,
 fragmentShader:LUZ+`varying vec3 vN,vP,vC,vB;varying vec2 vU;uniform float gloss,duro,trans,opac;uniform sampler2D mapa;
 void main(){vec3 N=normalize(vN),W=normalize(cam-vP);if(dot(N,W)<0.)N=-N;vec3 alb=vC;float al=opac;
 #ifdef MAPA
 vec4 t=texture2D(mapa,vU);if(t.a<.4)discard;alb*=pow(t.rgb,vec3(2.2));
 #endif
 vec3 E,Am;
 #ifdef BASE
 luz(vec3(vB.xy,0.),E,Am);
 #else
 luz(vP,E,Am);
 #endif
 vec3 D=normalize(L-vP);float nl=dot(N,D),dif=max(nl,0.)*(1.-trans*.5)+trans*.6*max(-nl,0.)+trans*.15;vec3 H=normalize(D+W);float fr=.04+.96*pow(1.-max(dot(N,W),0.),5.);
 vec3 c=alb*(E*(.12+1.1*dif)+Am*(.55+.45*N.z));c+=gloss*(E*pow(max(dot(N,H),0.),duro)*(.6+duro*.02)*step(0.,nl)+Am*fr*1.5);${o.frag||''}
 gl_FragColor=vec4(c,al);}`})}
// sombra: malha achatada no plano a partir da posição da luz
export function matSombra(U,n,d,corte){return new THREE.ShaderMaterial({uniforms:{L:U.L,pl:{value:new THREE.Vector4(n.x,n.y,n.z,d)}},side:THREE.DoubleSide,vertexShader:`uniform vec3 L;uniform vec4 pl;varying vec3 q;varying float ok;void main(){vec4 w=vec4(position,1.);
 #ifdef USE_INSTANCING
 w=instanceMatrix*w;
 #endif
 w=modelMatrix*w;float hl=dot(pl.xyz,L)+pl.w,hp=dot(pl.xyz,w.xyz)+pl.w;ok=step(0.,hp)*step(hp,hl*.97);vec3 p=L+(w.xyz-L)*hl/max(hl-hp,1e-4);q=p;gl_Position=projectionMatrix*viewMatrix*vec4(p+pl.xyz*.0004,1.);}`,fragmentShader:`varying vec3 q;varying float ok;void main(){if(ok<.99||!(${corte}))discard;gl_FragColor=vec4(1.);}`})}
export const oculto=new THREE.MeshBasicMaterial({colorWrite:false,side:THREE.DoubleSide});
export function tampa(cena,geo,pos,rot){const m=new THREE.Mesh(geo,oculto);m.position.set(...pos);if(rot){m.rotation.order='ZYX';m.rotation.set(...rot)}m.renderOrder=-5;m.userData.tampa=true;cena.add(m);return m}
export const cxg=(w,d,h)=>new THREE.BoxGeometry(w,d,h),cilz=(a,b,h,n=32)=>new THREE.CylinderGeometry(a,b,h,n).rotateX(Math.PI/2);
export const plano=(m,n,d)=>m.ray.ray.intersectPlane(new THREE.Plane(n,d),V());
export function pinta(g,f){const p=g.attributes.position,c=new Float32Array(p.count*3),k=new THREE.Color();for(let i=0;i<p.count;i++){f(k,p.getX(i),p.getY(i),p.getZ(i),i);c.set([k.r,k.g,k.b],i*3)}g.setAttribute('color',new THREE.BufferAttribute(c,3));return g}
export const FUNDO={vs:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
fs:LUZ+`uniform sampler2D A,B,SO;uniform vec4 rec;uniform mat4 IVP;uniform float T,vento,raio;uniform vec2 px;varying vec2 v;
uniform vec4 pls[3];vec3 mundo(vec2 u){vec4 f=IVP*vec4(u*2.-1.,1.,1.);vec3 d=normalize(f.xyz/f.w-cam);float m=9.;for(int i=0;i<3;i++){float q=dot(pls[i].xyz,d),t=-(dot(pls[i].xyz,cam)+pls[i].w)/q;if(q<0.&&t>0.)m=min(m,t);}return cam+d*m;}
void main(){vec2 u=rec.xy+v*rec.zw;
 if(vento>0.){vec3 g=pow(textureLod(A,u,2.5).rgb,vec3(2.4));float w=smoothstep(1.12,1.7,g.g/(max(g.r,g.b*1.25)+.002));u+=w*vento*vec2(sin(u.x*17.+u.y*9.+T*1.3)+.5*sin(u.x*41.-T*2.3+u.y*30.),.35*sin(u.x*23.+T*1.7));}
 float s=texture2D(SO,v).r*.2;for(int i=0;i<12;i++){float a=float(i)*2.4;s+=texture2D(SO,v+vec2(cos(a),sin(a))*sqrt((float(i)+.6)/12.)*raio*px/rec.z).r*.0667;}
 vec3 a=dec(texture2D(A,u)),c;
 if(modo==0)c=a*eA*(1.-s*vec3(.62,.58,.5));else if(modo==1)c=a*eA*(1.-.3*s)+dec(texture2D(B,u))*facho(mundo(u))*eB*(1.-.85*s);else c=a*eA+dec(texture2D(B,u))*eB*(1.-.72*s);
 gl_FragColor=vec4(c,1.);}`};
export const FINAL={vs:FUNDO.vs,fs:`uniform sampler2D C;uniform float T,exp_;uniform vec2 px;varying vec2 v;
void main(){vec3 x=texture2D(C,v).rgb*exp_;vec3 b=vec3(0.);for(int i=0;i<10;i++){float a=float(i)*2.4;b+=max(texture2D(C,v+vec2(cos(a),sin(a))*sqrt(float(i)+.5)*px*7.).rgb-1.2,0.);}x+=min(b*.022,.5);
 vec2 q=v-.5;x*=1.-dot(q,q)*.42;x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);x=pow(clamp(x,0.,1.),vec3(1./2.2));float n=fract(sin(dot(gl_FragCoord.xy+fract(T)*91.,vec2(12.9898,78.233)))*43758.5);gl_FragColor=vec4(x+(n-.5)*.018,1.);}`};
