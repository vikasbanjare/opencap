import * as K from '../../engine/kit.js';import * as T from '../../engine/stage.js';import * as R from '../../engine/rang.js';
const {X,P}=K,{POSE,STAND,walk}=T;Object.assign(K.look,{band:'122,24,48',vig:'90,14,50',v:.25,shutter:3});
const C=[[0,t=>{R.wash(['#ffb347','#ff7e5f','#d94f70']);R.lamp(540,400);R.shine(540,700,800);X.fillStyle='#1f7a74';X.fillRect(-400,1290,1900,900);R.border(1290,90,'#0f5c63','#ffc93c','#ffe9b8',0,'vine');
R.puppet(210,1290,t,{h:640,wear:'saree',hat:'bunflower',main:'#c81d4e',trim:'#ffc93c',pat:'dots',blouse:'#1f8a70',skin:'#b06a3c',ear:'#f4c542',bindi:'#e01b3c',bangle:'#1fa38a',neck:'#e01b3c',face2:'glad',pose:POSE.reach});
R.puppet(540,1290,t,{h:640,wear:'dhoti',hat:'turban',hatc:'#f26b21',main:'#1b6fa8',trim:'#ffc93c',low:'#fff1d0',shawl:'#1b8f6a',skin:'#9c5a34',tash:1,face2:'sly',pose:q=>walk(q*6,.9),vx:3});
R.puppet(860,1290,t,{h:640,face:-1,wear:'coat',hat:'topee',main:'#2f4fa2',trim:'#f2b632',low:'#f4e3c0',skin:'#e6ad86',tash:1,face2:'anger',talk:1,hr:'point',pose:POSE.point})}],
[2,t=>{R.wash(['#23307a','#4a57b8','#e58bb0','#ffd3a8']);R.lamp(540,400);R.shine(540,700,800);X.fillStyle='#5a2a7a';X.fillRect(-400,1290,1900,900);R.border(1290,90,'#7a1f5c','#ff9f43','#ffe9b8',0,'lotus');
R.puppet(230,1290,t,{h:640,wear:'gown',hat:'bonnet',main:'#fff0dc',trim:'#d8304a',pat:'big',dot:'#2f6fb0',skin:'#f0bf9c',hair:'#8a4a2a',face2:'awe',pose:STAND});
R.puppet(560,1290,t,{h:640,wear:'coat',hat:'tricorn',main:'#b5452f',trim:'#f2b632',low:'#e9d3a6',skin:'#ecb58f',face2:'anger',hr:'fist',pose:POSE.raise});
R.puppet(870,1290,t,{h:640,face:-1,wear:'kurta',hat:'pagri',hatc:'#ff5a3c',main:'#ffd166',pat:'flower',trim:'#c2264b',low:'#2a9d8f',skin:'#b06a3c',beard:1,face2:'glad',pose:POSE.namaste})}]];
T.film({dur:4,tempo:1,shots:C.map(([a,f])=>[a,t=>{f(t);R.weave()},{cam:[[0,540,960,1,0],[1,540,960,1,0]]}])},[[['नमूना।',.1,1]]]);
