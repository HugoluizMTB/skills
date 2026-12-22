// Interacao e texto de cada cena. O id e o mesmo de blender/scenes.py e scenes.json.
import {THREE,V,clamp,rng,material,matSombra,tampa,cxg,cilz} from './core.js';
import {chao,dobra,insetos,graos,asaGeo,voadores,asa,lanterna} from './behaviors.js';
import bucket from './water.js';
const S=()=>new THREE.Scene(),dia=(U,x,y,z)=>U.L.value.set(x,y,z).normalize().multiplyScalar(40),som=(U,z,c='true')=>matSombra(U,V(0,0,1),-z,c);
const ants=U=>{const cena=S();dia(U,-.75,-.9,.95);tampa(cena,cilz(.066,.055,.1),[.235,-.17,.95]);tampa(cena,cilz(.05,.035,.09),[-.235,-.1,.945]);tampa(cena,cxg(.3,.2,.022),[.33,-.38,.911],[0,0,-.35]);
  const f=insetos(cena,U,{tipo:'formiga',n:92,esc:.0088,sup:dobra(.9005,-.0065),trilha:[[-.115,.25],[-.095,.14],[-.07,.05],[-.055,-.03],[-.03,-.1],[.005,-.155],[.055,-.195],[.105,-.232],[.15,-.262]],larg:.007,vel:.034,medo:.045,foge:.16,evita:(u,v)=>v<-.0065&&(Math.hypot(u-.235,v+.17)<.07||Math.hypot(u+.235,v+.1)<.055)});
  return{cena,sombras:[som(U,.9,'q.y<-.0065'),matSombra(U,V(0,-1,0),-.0065,'q.z>.9')],raio:.9,vento:.0004,sinal:()=>V(.01,-.16,.9),lado:.3,zoom:.45,passo:(d,t,m)=>f.passo(d,t,m)}};
const PC=[[0,0,1,0],[0,-1,0,0],[-1,0,0,.4]];
const baseboard=U=>{const cena=S(),l=lanterna(U,{L:[-.62,-1.35,.95],pls:PC,sinal:[.13,-.17,0],anda:[.2,.1,.02]});return{cena,sombras:[],raio:1,pls:PC,vento:.0004,sinal:()=>V(.13,-.17,0),lado:.3,zoom:.5,passo:(d,t,m)=>l.passo(d,t,m)}};

// titulo: [antes, destaque, depois]; dica: [mouse, toque]
export const CENAS=[
 {id:'ants',f:ants,titulo:['A ','trail of ants',' on the counter'],texto:'They come down the wall to the sugar. Scatter them and they return to the same path.',dica:['Move the cursor over the trail','Drag a finger over the trail']},
 {id:'baseboard',f:baseboard,titulo:['Look ','along the baseboard',''],texto:'The room is dark. The marks only show where the light lands.',dica:['Move the cursor to aim the light','Drag a finger to aim the light']},
 {id:'bucket',f:bucket,titulo:['Something moves ','in the water',''],texto:'Touch the surface: it ripples, and the larvae dive and rise again.',dica:['Move the cursor over the water','Drag a finger over the water']}];
