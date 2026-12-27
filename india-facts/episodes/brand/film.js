// Channel art for India Shadow Tales. The marks are vector files from brand/ist/build.py.
import * as K from '/engine/kit.js';import * as S from '/engine/scenes.js';
const {R,cv}=K,INK='#170f2a',img=async u=>{const i=new Image;i.src=u;await i.decode();return i};
const him=await img('/brand/ist/teller.svg'),name=await img('/brand/ist/name.svg'),av=await img('/brand/ist/avatar.svg');await document.fonts.load('800 60px Bal','ह');
window.brand=k=>{if(k=='avatar'){const c=cv(800,800);c.getContext('2d').drawImage(av,0,0,800,800);return c.toDataURL()}
 const w=2560,h=1440,c=cv(w,h),x=c.getContext('2d');x.fillStyle='#0a0714';x.fillRect(0,0,w,h);
 // lit cloth
 x.save();x.beginPath();x.rect(0,360,w,720);x.clip();let g=x.createRadialGradient(1280,700,60,1280,700,1480);[[0,'#fff0cb'],[.4,'#f6cf8a'],[.64,'#d99a62'],[.86,'#84505e'],[1,'#33254a']].forEach(q=>g.addColorStop(...q));x.fillStyle=g;x.fillRect(0,360,w,720);
 K.seed(5);x.globalAlpha=.045;x.strokeStyle='#5a3322';x.lineWidth=1;for(let i=0;i<w;i+=7){x.beginPath();x.moveTo(i,360);x.lineTo(i+R()*3,1080);x.stroke()}for(let i=360;i<1080;i+=7){x.beginPath();x.moveTo(0,i);x.lineTo(w,i+R()*3);x.stroke()}
 // far hills, soft like a shadow held away from the cloth
 x.globalAlpha=.3;x.filter='blur(5px)';x.fillStyle='#8a4a3a';x.beginPath();x.moveTo(0,1080);for(let i=0;i<=w;i+=8)x.lineTo(i,850-55*Math.sin(i*.0042+.4)-26*Math.sin(i*.011));x.lineTo(w,1080);x.fill();x.filter='none';x.globalAlpha=1;
 const ink=()=>{x.fillStyle=x.strokeStyle=INK};ink();
 S.palm(x,60,960,1.15,24);S.palm(x,190,960,.95,-16);ink();K.camel(x,430,926,235,1);K.person(x,585,926,150,1,1,{staff:1});ink();
 // gopuram: stepped tower with punched windows
 const T=2230,B=930;for(let i=0;i<7;i++){const W=150-i*17,y=B-60-i*46;x.beginPath();x.moveTo(T-W,y);x.lineTo(T-W+9,y-40);x.lineTo(T+W-9,y-40);x.lineTo(T+W,y);x.fill();x.fillRect(T-W-6,y-6,2*W+12,12)}x.fillRect(T-160,B-66,320,80);x.beginPath();x.ellipse(T,B-376,46,24,0,Math.PI,0);x.fill();x.fillRect(T-46,B-380,92,14);for(const d of[-28,0,28]){x.beginPath();x.moveTo(T+d-7,B-392);x.lineTo(T+d,B-430);x.lineTo(T+d+7,B-392);x.fill()}
 x.fillStyle='#e9b272';for(let i=0;i<7;i++){const n=5-Math.floor(i/2);for(let j=0;j<n;j++){const a=T+(j-(n-1)/2)*(38-i*1.6),y=B-68-i*46;x.beginPath();x.moveTo(a-6,y);x.lineTo(a-6,y-14);x.arc(a,y-14,6,Math.PI,0);x.lineTo(a+6,y);x.fill()}}x.beginPath();x.moveTo(T-20,B);x.lineTo(T-20,B-30);x.arc(T,B-30,20,Math.PI,0);x.lineTo(T+20,B);x.fill();ink();
 S.palm(x,2010,960,.8,14);S.palm(x,2480,960,1.1,-22);ink();
 x.beginPath();x.moveTo(0,1080);for(let i=0;i<=w;i+=8)x.lineTo(i,918+Math.sin(i*.004+1)*8);x.lineTo(w,1080);x.fill();
 x.drawImage(him,672,548,366,410);x.fillRect(660,925,390,60);x.restore();
 // stage: scalloped hem
 g=x.createLinearGradient(0,0,w,0);['#8d6830','#e8c57c','#fbe9bd','#e8c57c','#8d6830'].forEach((q,i)=>g.addColorStop(i/4,q));ink();for(let i=0;i<16;i++){x.beginPath();x.arc(80+i*160,356,80,0,Math.PI);x.fill();x.strokeStyle=g;x.lineWidth=5;x.stroke()}x.fillStyle=INK;x.fillRect(0,0,w,358);x.fillStyle=g;x.fillRect(0,344,w,8);x.fillRect(0,1078,w,8);
 // the name, inside the 1235x338 area every device shows (x 662-1897, y 551-889)
 const W=846;x.drawImage(name,1036,549,W,W*name.height/name.width);x.fillStyle='#7a2f1c';x.font='800 50px Bal';x.textBaseline='alphabetic';x.fillText('हर राज्य की एक अनसुनी कहानी',1049,866);return c.toDataURL()};
window.ready=1;
