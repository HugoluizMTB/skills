import {THREE,V,clamp,lerp,damp,uniforms,FUNDO,FINAL,plano} from './core.js';
import {CENAS} from './scenes.js';
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],IMG=window.IMG,CAM=IMG.cam;
const deck=$('#deck'),cards=CENAS.map((c,i)=>{const k=document.createElement('article');k.className='card '+c.id;k.innerHTML=`<div class="arte"><img alt="" src="${IMG[c.id+'_p']||''}"></div><button class="lupa">${window.IC.lupa}</button><div class="txt"><h2>${c.titulo[0]}<em>${c.titulo[1]}</em>${c.titulo[2]}</h2><p>${c.texto}</p></div>`;deck.append(k);
  k.querySelector('.lupa').onclick=()=>{if(i!==at)return vai(i);perto=!perto;rotulo()};k.addEventListener('click',e=>{if(i!==at&&!e.target.closest('button'))vai(i)});return k});
function vai(i,suave=true){const k=cards[i];deck.scrollTo({left:k.offsetLeft-(deck.clientWidth-k.clientWidth)/2,behavior:suave&&!calmo?'smooth':'instant'})}
const par=new URLSearchParams(location.hash.slice(1));if(par.has('limpo'))document.body.classList.add('limpo');
const cv=$('canvas'),nv=$('nav');for(const c of CENAS){const b=document.createElement('button');b.setAttribute('role','tab');b.setAttribute('aria-label',c.titulo.join(''));nv.append(b)}let palco=cv.parentNode;const calmo=matchMedia('(prefers-reduced-motion: reduce)').matches,tatil=matchMedia('(pointer: coarse)').matches;
let R;try{R=new THREE.WebGLRenderer({canvas:cv,antialias:false,powerPreference:'high-performance'})}catch(e){document.body.classList.add('erro')}
R.autoClear=false;
const tl=new THREE.TextureLoader(),tex=(k,mip)=>new Promise((ok,no)=>tl.load(IMG[k],t=>{t.colorSpace=THREE.NoColorSpace;t.generateMipmaps=!!mip;t.minFilter=mip?THREE.LinearMipmapLinearFilter:THREE.LinearFilter;t.wrapS=k==='sky'?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;ok(t)},undefined,no));
const op={type:THREE.HalfFloatType,colorSpace:THREE.NoColorSpace},rA=new THREE.WebGLRenderTarget(4,4,{...op,samples:4}),rB=new THREE.WebGLRenderTarget(4,4,{...op,samples:4}),rS=new THREE.WebGLRenderTarget(4,4,{depthBuffer:true});
const orto=new THREE.Camera(),quad=(fs,vs,u,o={})=>{const s=new THREE.Scene(),m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:u,vertexShader:vs,fragmentShader:fs,depthTest:false,depthWrite:false,...o}));m.frustumCulled=false;s.add(m);return s};
const fimU={C:{value:null},T:{value:0},exp_:{value:1},px:{value:new THREE.Vector2()}},qF=quad(FINAL.fs,FINAL.vs,fimU),copU={C:{value:rA.texture}},qC=quad('uniform sampler2D C;varying vec2 v;void main(){gl_FragColor=texture2D(C,v);}',FUNDO.vs,copU);
const cam=new THREE.PerspectiveCamera(30,1.25,.05,20);cam.matrixAutoUpdate=false;
const m={ndc:new THREE.Vector2(9,9),ray:new THREE.Raycaster(),dentro:false,mexeu:false,zoom:false,toque:tatil},feitas=[];
let at=-1,S=null,perto=false,z=0,t=0,ult=0,qual=Math.min(devicePixelRatio||1,2),lento=0,W=1,Hh=1;const pa=new THREE.Vector2(),ref=new THREE.Vector2(.5,.5),rec=new THREE.Vector4(0,0,1,1);
async function monta(i){const c=CENAS[i],U=uniforms(),im=IMG.cfg[c.id].groups,ks=Object.keys(im).map(g=>c.id+(g&&'_'+g)),tx=await Promise.all([tex(ks[0],1),tex(ks[1]||ks[0]),tex(ks[0]+'_i'),tex((ks[1]||ks[0])+'_i'),IMG.cfg[c.id].sky?tex('sky',1):null]);[U.A.value,U.B.value,U.IA.value,U.IB.value]=tx;
  const C=CAM[c.id],mx=new THREE.Matrix4().set(...C.m.flat()),full=new THREE.PerspectiveCamera(C.fov,1.25,.05,20);full.updateProjectionMatrix();U.VP.value.copy(full.projectionMatrix).multiply(mx.clone().invert());U.cam.value.setFromMatrixPosition(mx);
  const s=c.f(U,{ceu:tx[4]});Object.assign(s,{U,mx,fov:C.fov,fu:{...U,SO:{value:rS.texture},rec:{value:rec},IVP:{value:U.VP.value.clone().invert()},vento:{value:calmo?0:s.vento||0},raio:{value:s.raio},pls:{value:[0,1,2].map(i=>new THREE.Vector4(...(s.pls||[[0,0,1,-.9],[0,-1,0,-.0065]])[i]||[0,0,0,0]))},px:fimU.px}});s.fundo=quad(FUNDO.fs,FUNDO.vs,s.fu);return s}
async function troca(i){if(i===at)return;S?.parar?.();at=i;perto=false;const c=CENAS[i],K=cards[i];cards.forEach((k,n)=>k.classList.toggle('on',n===i));$$('nav button').forEach((b,k)=>b.setAttribute('aria-selected',k===i));$('#dica').textContent=c.dica[+tatil];rotulo();
  cv.style.opacity=0;const s=await(feitas[i]||=monta(i));if(at!==i)return;libera(i);palco=K.querySelector('.arte');palco.append(cv,$('#mira'));S=s;z=0;ref.set(.5,.5);ob.disconnect();ob.observe(palco);tam();requestAnimationFrame(()=>requestAnimationFrame(()=>cv.style.opacity=1))}
// guarda só as 4 cenas mais recentes na memória da placa de vídeo
const uso=[];function libera(i){const k=uso.indexOf(i);if(k>=0)uso.splice(k,1);uso.push(i);while(uso.length>4){const j=uso.shift(),p=feitas[j];feitas[j]=null;p&&p.then(s=>{for(const c of[s.cena,s.agua,s.fundo])c?.traverse(o=>{o.geometry?.dispose();o.dispose?.();const m=o.material;if(m){m.uniforms?.mapa?.value?.dispose();m.dispose()}});for(const n of['A','B','IA','IB'])s.U[n].value?.dispose();s.sombras.forEach(m=>m.dispose())})}}
function rotulo(){cards.forEach((k,n)=>{const b=k.querySelector('.lupa'),p=perto&&n===at;b.setAttribute('aria-pressed',p);b.setAttribute('aria-label',p?'Back to the scene':'Look closer')})}
function tam(){W=palco.clientWidth;Hh=palco.clientHeight;if(!W||!Hh)return;R.setPixelRatio(qual);R.setSize(W,Hh,false);const w=cv.width,h=cv.height;rA.setSize(w,h);rB.setSize(w,h);rS.setSize(w>>1,h>>1);fimU.px.value.set(1/w,1/h)}
const pv=V();function uvDe(p){pv.copy(p).applyMatrix4(S.U.VP.value);return[pv.x*.5+.5,pv.y*.5+.5]}
function sombra(){const c=S.cena;c.traverse(o=>{if(o.userData.sem)o.visible=false});c.children.forEach(o=>{o.userData.v=o.visible;if(!o.userData.tampa)o.visible=false});R.setRenderTarget(rS);R.setClearColor(0,0);R.clear();R.render(c,cam);
  c.children.forEach(o=>{o.visible=o.userData.tampa?false:o.userData.v});for(const x of S.sombras){c.overrideMaterial=x;R.render(c,cam)}c.overrideMaterial=null;c.children.forEach(o=>o.visible=o.userData.v);c.traverse(o=>{if(o.userData.sem)o.visible=true})}
function quadro(agora){requestAnimationFrame(quadro);const real=(agora-ult)/1000;ult=agora;if(!S||real<=0)return;const dt=Math.min(real,.034);t+=dt;
  if(real<.2){lento=real>.026?lento+1:Math.max(0,lento-2);if(lento>60&&qual>1){qual=Math.max(1,qual*.75);lento=0;tam()}}
  z=calmo?+perto:damp(z,+perto,4,dt);m.zoom=perto;pa.x=damp(pa.x,calmo||!m.dentro?0:m.ndc.x,2.5,dt);pa.y=damp(pa.y,calmo||!m.dentro?0:m.ndc.y,2.5,dt);
  const as=W/Hh,e=z*z*(3-2*z),k=lerp(S.k||.965,S.zoom,e),w=as>1.25?k:k*as/1.25,h=as>1.25?k*1.25/as:k,[ux,uy]=uvDe(S.sinal());if(z<.03)ref.set(ux,uy);else{ref.x=damp(ref.x,ux,3,dt);ref.y=damp(ref.y,uy,3,dt)}
  const cx=clamp(lerp(S.cx||.5,ref.x,e)+pa.x*.015,w/2,1-w/2),cy=clamp(lerp(S.cy||lerp(.5,uy,.6),ref.y,e)+pa.y*.015,h/2,1-h/2);rec.set(cx-w/2,cy-h/2,w,h);
  cam.fov=S.fov;cam.aspect=1.25;cam.setViewOffset(1250,1000,rec.x*1250,(1-rec.y-h)*1000,w*1250,h*1000);cam.matrix.copy(S.mx);cam.matrixWorld.copy(S.mx);cam.matrixWorldInverse.copy(S.mx).invert();
  m.ray.setFromCamera(m.ndc,cam);S.passo(dt,t,m);m.mexeu=false;S.U.T.value=t;fimU.T.value=t;
  sombra();R.setRenderTarget(rA);R.clear();R.render(S.fundo,orto);R.render(S.cena,cam);let sai=rA;
  if(S.agua){copU.C.value=rA.texture;S.am.uniforms.C.value=rA.texture;S.am.uniforms.T=S.U.T;S.am.uniforms.k.value=1/w;S.am.uniforms.res.value.set(cv.width,cv.height);R.setRenderTarget(rB);R.clear();R.render(qC,orto);R.render(S.agua,cam);sai=rB}
  fimU.C.value=sai.texture;R.setRenderTarget(null);R.render(qF,orto);
  const mi=$('#mira');mi.style.opacity=e;if(e>.01){const l=S.lado/w*W*.5*(1.35-.35*e)*1.1;mi.style.width=mi.style.height=l*2*.62+'px';mi.style.transform=`translate(${(ux-rec.x)/w*W}px,${(1-(uy-rec.y)/h)*Hh}px) translate(-50%,-50%)`}}
function mira(e){const b=cv.getBoundingClientRect();m.ndc.set((e.clientX-b.left)/b.width*2-1,1-(e.clientY-b.top)/b.height*2);m.dentro=true;m.mexeu=true;m.ray.setFromCamera(m.ndc,cam)}
let ini=null;
cv.addEventListener('pointerdown',e=>{mira(e);ini=[e.clientX,e.clientY,e.timeStamp];cv.setPointerCapture(e.pointerId)});
cv.addEventListener('pointermove',e=>{mira(e)});
const fim=e=>{if(e.type==='pointerup'&&ini&&Math.hypot(e.clientX-ini[0],e.clientY-ini[1])<8&&e.timeStamp-ini[2]<400&&S?.clique)S.clique(m);ini=null;if(e.pointerType==='touch')m.dentro=false};
cv.addEventListener('pointerup',fim);cv.addEventListener('pointercancel',fim);cv.addEventListener('pointerleave',()=>m.dentro=false);
$$('nav button').forEach((b,i)=>b.onclick=()=>vai(i));
addEventListener('keydown',e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(d){e.preventDefault();vai(clamp(at+d,0,CENAS.length-1))}});
const ob=new ResizeObserver(tam);let tm;const perto_=()=>{const x=deck.scrollLeft+deck.clientWidth/2;let b=0,m=1e9;cards.forEach((k,i)=>{const d=Math.abs(k.offsetLeft+k.clientWidth/2-x);if(d<m){m=d;b=i}});troca(b)};
deck.addEventListener('scroll',()=>{clearTimeout(tm);tm=setTimeout(perto_,90)},{passive:true});addEventListener('resize',()=>vai(Math.max(at,0),false));
{const i=clamp((parseInt(par.get('cena'))||1)-1,0,CENAS.length-1);vai(i,false);troca(i)}requestAnimationFrame(quadro);
