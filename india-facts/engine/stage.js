// Stage: season 3 engine. Jointed actors, cloth with lag, rim light, fog, rays, parallax camera, dissolves, place tags.
import * as K from './kit.js';import * as S from './scenes.js';
const {W,H,X,P,cl,lerp,out,io,sm,glow}=K;
export let G=X;const mk=()=>{const c=K.cv();return c.getContext('2d')},T1=mk(),T2=mk(),T3=mk();
export const hash=i=>{const v=Math.sin(i*127.1+11.7)*43758.5453;return v-Math.floor(v)};
export const ease={io,out,in:k=>k*k*k,back:k=>{const c=1.6;return 1+(c+1)*(k-1)**3+c*(k-1)**2},settle:k=>k<=0?0:k>=1?1:1-Math.exp(-5.2*k)*Math.cos(k*9)};
/* ---------- light and air ---------- */
/** draw() goes to a buffer, then gets a rim of light on the side facing the lamp. dx,dy point away from the light, in px */
export function lit(draw,{rim='255,214,150',a=.9,dx=4,dy=3,soft=0,c='#0a0509'}={}){const m=X.getTransform();for(const t of[T1,T2]){t.setTransform(1,0,0,1,0,0);t.globalCompositeOperation='source-over';t.globalAlpha=1;t.clearRect(0,0,W,H)}T1.setTransform(m);const o=G;G=T1;T1.fillStyle=T1.strokeStyle=c;T1.lineCap=T1.lineJoin='round';draw(T1);G=o;T2.drawImage(T1.canvas,0,0);T2.globalCompositeOperation='destination-out';T2.drawImage(T1.canvas,dx,dy);T2.globalCompositeOperation='source-in';T2.fillStyle=`rgb(${rim})`;T2.fillRect(0,0,W,H);T2.globalCompositeOperation='source-over';for(const r of[[0,0,W,9],[0,H-9,W,9],[0,0,9,H],[W-9,0,9,H]])T2.clearRect(...r);X.save();const ga=X.globalAlpha;X.setTransform(1,0,0,1,0,0);X.drawImage(T1.canvas,0,0);X.globalAlpha=ga*a;if(soft)X.filter=`blur(${soft}px)`;X.drawImage(T2.canvas,0,0);X.restore()}
const FOG=(()=>{const c=K.cv(1600,520),x=c.getContext('2d');for(let i=0;i<150;i++){const a=hash(i)*1600,b=130+hash(i+300)*260,r=60+hash(i+600)*170;for(const o of[-1600,0,1600]){const g=x.createRadialGradient(a+o,b,0,a+o,b,r);g.addColorStop(0,'rgba(255,255,255,.075)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(a+o-r,b-r,2*r,2*r)}}return c})(),FC={};
const fogT=rgb=>FC[rgb]||(FC[rgb]=(()=>{const c=K.cv(1600,520),x=c.getContext('2d');x.drawImage(FOG,0,0);x.globalCompositeOperation='source-in';x.fillStyle=`rgb(${rgb})`;x.fillRect(0,0,1600,520);return c})());
export function fog(t,y,h,rgb,a=1,v=30){const o=((t*v)%1600+1600)%1600;X.save();X.globalAlpha*=a;const c=fogT(rgb);c.p??=X.createPattern(c,'repeat-x');X.translate(-o-200,y);X.scale(1,h/520);X.fillStyle=c.p;X.fillRect(-1700,0,6600,520);X.restore()}
export function rays(x,y,t,{rgb='255,226,170',a=.3,n=9,len=1700,ang=Math.PI/2,spread=1.1}={}){X.save();X.globalCompositeOperation='screen';for(let i=0;i<n;i++){const q=ang+((i+.5)/n-.5)*spread+Math.sin(t*.25+i*1.9)*.03,w=.018+hash(i+5)*.04,al=a*(.35+.65*Math.sin(t*.6+i*2.4)**2);const g=X.createRadialGradient(x,y,0,x,y,len);g.addColorStop(0,`rgba(${rgb},${al})`);g.addColorStop(1,`rgba(${rgb},0)`);X.fillStyle=g;X.beginPath();X.moveTo(x,y);X.lineTo(x+Math.cos(q-w)*len,y+Math.sin(q-w)*len);X.lineTo(x+Math.cos(q+w)*len,y+Math.sin(q+w)*len);X.fill()}X.restore()}
export function snow(t,a=1,n=150,wind=.35,big=1){X.fillStyle='#eef4fa';for(let i=0;i<n;i++){const d=.35+hash(i)*.9,sp=130*d,y=(hash(i+99)*2100+t*sp*1.7)%2100-80,x=((hash(i+50)*1300+t*sp*wind*4+Math.sin(t*1.3+i)*26)%1300+1300)%1300-110;X.globalAlpha=a*(.25+.6*d);X.beginPath();X.arc(x,y,(1.6+d*4.2)*big,0,7);X.fill()}X.globalAlpha=1}
export function embers(t,x,y,w,a=1,n=26,rgb='255,180,96'){X.save();X.globalCompositeOperation='screen';for(let i=0;i<n;i++){const u=(t*(.16+hash(i)*.2)+hash(i+7))%1;glow(x+(hash(i+3)-.5)*w+Math.sin(t*1.4+i*2)*24,y-u*620,5+hash(i+9)*7,rgb,a*Math.sin(u*3.14))}X.restore()}
export function lampPool(x,y,t,r=620,a=.8,rgb='255,176,92'){const f=1+.05*Math.sin(t*9)+.035*Math.sin(t*23+1);glow(x,y,r*f,rgb,a*.55*f);glow(x,y,r*.38*f,'255,214,150',a*.6)}
export function diya(x,y,s,t,lit=1){fl('#120a0c');G.beginPath();G.moveTo(x-34*s,y-16*s);G.quadraticCurveTo(x,y+22*s,x+38*s,y-20*s);G.quadraticCurveTo(x,y-8*s,x-34*s,y-16*s);G.fill();if(lit>0){const f=Math.sin(t*11)*3*s,h=46*s*lit*(1+.07*Math.sin(t*17));fl('#ffd690');G.beginPath();G.moveTo(x+18*s,y-16*s);G.quadraticCurveTo(x+4*s,y-24*s-h*.3,x+22*s+f,y-18*s-h);G.quadraticCurveTo(x+40*s,y-24*s-h*.3,x+26*s,y-16*s);G.fill()}}
/* ---------- camera ---------- */
let C=[540,960,1,0];
/** depth 0 = sky (fixed), 1 = the actors' plane, >1 = foreground */
export function layer(d,f){const[x,y,z,r]=C,zz=1+(z-1)*(d<1?d*.8+.2*d*d:d);X.save();X.translate(540,960);X.rotate(r*d);X.scale(zz,zz);X.translate(-540-(x-540)*d,-960-(y-960)*d);f();X.restore()}
const keyed=(ks,t,e=io)=>{if(t<=ks[0][0])return ks[0].slice(1);for(let i=1;i<ks.length;i++)if(t<ks[i][0]){const[a,...A]=ks[i-1],[b,...B]=ks[i],k=e((t-a)/(b-a));return A.map((v,j)=>lerp(v,B[j]??v,k))}return ks[ks.length-1].slice(1)};
export {keyed};
export const fl=c=>{G.fillStyle=G.strokeStyle=c};
export const poly=(...p)=>{G.beginPath();for(let i=0;i<p.length;i+=2)G.lineTo(p[i],p[i+1]);G.closePath();G.fill()};
export const ell=(x,y,a,b=a,r=0)=>{G.beginPath();G.ellipse(x,y,a,b,r,0,7);G.fill()};
export const line=(w,...p)=>{G.lineWidth=w;G.lineCap=G.lineJoin='round';G.beginPath();for(let i=0;i<p.length;i+=2)G.lineTo(p[i],p[i+1]);G.stroke()};
export const path=(f,s)=>{G.beginPath();f(G);s?G.stroke():G.fill()};
export const grad=(y0,y1,...c)=>{const g=X.createLinearGradient(0,y0,0,y1);c.forEach((v,i)=>g.addColorStop(i/(c.length-1),v));return g};
/* ---------- actors ---------- */
const ik=(a,b,l1,l2,s)=>{let dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1;const m=(l1+l2)*.998;if(d>m){dx*=m/d;dy*=m/d;d=m}d=Math.max(d,Math.abs(l1-l2)+1);const A=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1)),q=Math.atan2(dy,dx)+A*s;return[[a[0]+Math.cos(q)*l1,a[1]+Math.sin(q)*l1],[a[0]+dx,a[1]+dy]]};
const limb=(a,b,r1,r2)=>{const q=Math.atan2(b[1]-a[1],b[0]-a[0]),s=Math.sin(q),c=Math.cos(q);G.beginPath();G.moveTo(a[0]+s*r1,a[1]-c*r1);G.lineTo(b[0]+s*r2,b[1]-c*r2);G.arc(b[0],b[1],r2,q-1.571,q+1.571);G.lineTo(a[0]-s*r1,a[1]+c*r1);G.arc(a[0],a[1],r1,q+1.571,q+4.713);G.fill()};
export const STAND={lean:0,drop:0,hd:0,aR:[12,58],aL:[-8,58],fR:[9,0],fL:[-9,0],x:0};
export const POSE={stand:STAND,
 reach:{...STAND,lean:.12,hd:-.08,aR:[60,-6],aL:[-6,56],fR:[18,0],fL:[-16,0]},
 point:{...STAND,lean:.03,hd:.05,aR:[62,4],aL:[-6,56]},
 carry:{...STAND,lean:-.05,hd:.16,aR:[34,30],aL:[30,36]},
 raise:{...STAND,lean:-.12,hd:-.2,aR:[22,-60],aL:[8,-58],fR:[20,0],fL:[-18,0]},
 strike:{...STAND,lean:.42,drop:14,hd:.1,aR:[52,34],aL:[44,26],fR:[34,0],fL:[-22,0]},
 bow:{...STAND,lean:.75,drop:8,hd:.3,aR:[30,54],aL:[24,54],fR:[12,0],fL:[-12,0]},
 kneel:{...STAND,lean:.2,drop:48,hd:.24,aR:[38,34],aL:[30,40],fR:[34,0],fL:[-44,-4]},
 crouch:{...STAND,lean:.5,drop:44,hd:.12,aR:[40,46],aL:[28,50],fR:[22,0],fL:[-20,0]},
 weep:{...STAND,lean:.34,drop:50,hd:.62,aR:[17,-7],aL:[13,-5],fR:[30,0],fL:[-42,-4]},
 sit:{...STAND,lean:.06,drop:52,hd:.06,aR:[34,42],aL:[24,46],fR:[52,0],fL:[44,-2]},
 salute:{...STAND,lean:-.04,hd:-.04,aR:[19,-19],aL:[-4,58]},
 listen:{...STAND,lean:.2,hd:.12,aR:[34,-8],aL:[-4,54],fR:[22,0],fL:[-14,0]},
 namaste:{...STAND,lean:.1,hd:.22,aR:[23,18],aL:[23,20]},
 lookup:{...STAND,lean:-.1,hd:-.42}};
export const mix=(a,b,k)=>{const o={};for(const i in STAND){const u=a[i]??STAND[i],v=b[i]??STAND[i];o[i]=Array.isArray(u)?[lerp(u[0],v[0],k),lerp(u[1],v[1],k)]:lerp(u,v,k)}return o};
/** walk cycle, ph in radians */
export const walk=(ph,s=1,b=STAND)=>{const f=p=>{const c=Math.cos(p),n=Math.sin(p);return[c*27*s,Math.min(0,-n*15*s)]};return{...b,lean:b.lean+.05*s,drop:(b.drop||0)+2+Math.abs(Math.cos(ph))*3*s,fR:f(ph),fL:f(ph+Math.PI),aR:b.carry?b.aR:[4-Math.cos(ph)*22*s,55],aL:b.carry?b.aL:[4+Math.cos(ph)*22*s,55]}};
/** pose track: [[time,pose,(seconds to get there)]...]; each change starts with a small counter-move and ends with a settle */
export const act=(...k)=>t=>{let p=typeof k[0][1]=='function'?k[0][1](t):k[0][1];for(let i=1;i<k.length;i++){const[a,q,d=.55]=k[i];if(t<a)break;const Qp=typeof q=='function'?q(t):q,u=(t-a)/d,e=u<.22?-.09*Math.sin(u/.22*Math.PI):u<1?(v=>1+2.1*(v-1)**3+1.1*(v-1)**2)((u-.22)/.78):1+.03*Math.exp(-(u-1)*5)*Math.sin((u-1)*16);p=mix(p,Qp,e)}return p};
const headShape=(q,o)=>{const s=o.hs||1;G.save();G.translate(q[0],q[1]);G.rotate(q[2]);G.scale(s,s);path(g=>{g.moveTo(-9,3);g.bezierCurveTo(-19,-6,-19,-29,-2,-33);g.bezierCurveTo(9,-35,15,-28,15,-20);g.quadraticCurveTo(15,-17,17,-14);g.lineTo(21,-7.5);g.quadraticCurveTo(21,-5.6,16.6,-5.4);g.quadraticCurveTo(19,-3.4,17,-1.8);g.quadraticCurveTo(18.6,0,16,1.6);g.quadraticCurveTo(17,6,11.5,7.6);g.quadraticCurveTo(5,8.4,3,6);g.lineTo(4,14);g.lineTo(-9,14);g.closePath()});
 const c=o.hat;if(o.beard)path(g=>{g.moveTo(-2,-8);g.quadraticCurveTo(8,-6,18,-2);g.quadraticCurveTo(21,10,10,o.beard*22);g.quadraticCurveTo(-2,16,-6,2);g.closePath()});if(o.tash)path(g=>{g.moveTo(14,-4);g.quadraticCurveTo(24,-5,25,-10);g.quadraticCurveTo(26,0,14,0);g.closePath()});
 if(c=='bun'){ell(-17,-14,9,8.5);path(g=>{g.moveTo(-17,-6);g.bezierCurveTo(-22,-34,8,-42,16,-22);g.quadraticCurveTo(4,-28,-4,-14);g.closePath()})}
 if(c=='turban'||c=='pagri'||c=='sikh'){path(g=>{g.moveTo(-20,-14);g.bezierCurveTo(-27,-34,-16,-49,2,c=='sikh'?-56:-49);g.bezierCurveTo(20,-48,25,-32,18,-20);g.quadraticCurveTo(0,-29,-20,-14)});G.save();G.globalCompositeOperation='destination-out';G.strokeStyle='rgba(0,0,0,.55)';G.lineWidth=1.6;path(g=>{for(let i=0;i<3;i++){g.moveTo(-20+i*3,-19-i*8);g.quadraticCurveTo(0,-36-i*5,19-i*3,-24-i*8)}},1);G.restore();if(c=='pagri'){path(g=>{g.moveTo(-14,-24);g.quadraticCurveTo(-32,-6,-26,26);g.lineTo(-17,24);g.quadraticCurveTo(-20,2,-10,-18);g.closePath()});if(o.plume)path(g=>{g.moveTo(8,-46);g.quadraticCurveTo(4,-70,16,-78);g.quadraticCurveTo(14,-62,14,-46);g.closePath()})}}
 if(c=='cap')path(g=>{g.moveTo(-21,-20);g.lineTo(-17,-47);g.quadraticCurveTo(2,-53,17,-45);g.lineTo(20,-23);g.quadraticCurveTo(0,-30,-21,-20)});
 if(c=='topee'){path(g=>{g.moveTo(-15,-21);g.quadraticCurveTo(-14,-46,3,-47);g.quadraticCurveTo(18,-45,18,-23);g.closePath()});ell(2,-21,28,5,.06)}
 if(c=='helmet'){path(g=>{g.moveTo(-19,-19);g.quadraticCurveTo(-19,-46,1,-46);g.quadraticCurveTo(20,-45,20,-21);g.closePath()});ell(1,-20,29,4.6,.04)}
 if(c=='fur'){path(g=>g.roundRect(-23,-48,44,24,9));path(g=>g.roundRect(-20,-30,19,32,8));path(g=>g.roundRect(-26,-34,50,13,6))}
 if(c=='hair'||c=='boy')path(g=>{g.moveTo(-16,-4);g.bezierCurveTo(-23,-34,-4,-42,8,-38);g.quadraticCurveTo(19,-34,17,-21);g.quadraticCurveTo(2,-28,-5,-12);g.closePath()});
 if(c=='plaits'){path(g=>{g.moveTo(-16,-4);g.bezierCurveTo(-23,-34,-4,-42,8,-38);g.quadraticCurveTo(19,-34,17,-21);g.quadraticCurveTo(2,-28,-5,-12);g.closePath()});line(6,-13,-6,-17,14,-14,30)}
 if(c=='conical')path(g=>{g.moveTo(-34,-14);g.lineTo(2,-48);g.lineTo(36,-16);g.quadraticCurveTo(0,-26,-34,-14)});
 if(c=='horn'){path(g=>{g.moveTo(-18,-14);g.quadraticCurveTo(-20,-40,2,-43);g.quadraticCurveTo(20,-41,18,-20);g.closePath()});for(let i=0;i<5;i++){const a=-2.35+i*.27,x=-4+Math.cos(a)*30,y=-34+Math.sin(a)*42;g=>g;path(g=>{g.moveTo(-8+i*2.4,-38);g.quadraticCurveTo(x-6,y+4,x,y-6);g.quadraticCurveTo(x+7,y+6,-3+i*2.6,-38);g.closePath()})}path(g=>g.roundRect(-20,-30,39,7,3))}
 G.restore()};
/** a person. o: h height px, face 1|-1, wear, hat, beard, tash, hs head scale, pose fn or object, lag seconds, wind, hold(fn drawn at right hand) */
export function actor(x,y,t,o={}){const pf=typeof o.pose=='function'?o.pose:()=>o.pose||STAND,p={...STAND,...pf(t)},lagp=d=>({...STAND,...pf(t-d)}),h=o.h||300,w=o.wear||'kurta',wind=o.wind??.4;const br=Math.sin(t*1.9+(o.seed||0))*.9;
 const J=q=>{const hip=[q.x||0,-97+q.drop],nk=[hip[0]+Math.sin(q.lean)*57,hip[1]-Math.cos(q.lean)*57];return{hip,nk,sh:[nk[0]+1,nk[1]+7]}},j=J(p),j1=J(lagp(.1)),j2=J(lagp(.22));
 G.save();G.translate(x,y);G.scale(h/200*(o.face||1),h/200);G.lineCap=G.lineJoin='round';const base=G.fillStyle;
 const arm=(tg,r)=>{const a=[j.sh[0],j.sh[1]+br*.3],[e,b]=ik(a,[a[0]+tg[0],a[1]+tg[1]],32,31,1);limb(a,e,r?8.6:8,6.2);limb(e,b,6.2,4.4);ell(b[0]+Math.sign(b[0]-e[0])*1.5,b[1]+1.5,5,4.4);return b};
 const leg=(f,r)=>{const[e,b]=ik([j.hip[0]+(r?2:-2),j.hip[1]],[f[0],f[1]-5],47,46.5,-1);const fat=w=='pyjama'||w=='uniform'||w=='coat'||w=='parka';limb(j.hip,e,fat?11:9.5,fat?8:7);limb(e,b,fat?8:6.4,fat?5.6:4.4);path(g=>{g.moveTo(b[0]-6,b[1]-4);g.lineTo(b[0]+5,b[1]-4);g.quadraticCurveTo(b[0]+(o.boots?17:15),b[1]+1,b[0]+(o.boots?17:15),b[1]+5);g.lineTo(b[0]-7,b[1]+5);g.closePath()})};
 const long=w=='saree'||w=='ghagra';arm(p.aL);if(!long){leg(p.fL);leg(p.fR,1)}
 const N=j.nk,Hh=j.hip,s=Math.sin(p.lean),c=Math.cos(p.lean),R=(u,v)=>[Hh[0]+c*u+s*v,Hh[1]+s*u-c*v];
 const vx=(j2.hip[0]-j.hip[0])*1.6+(o.vx||0)*-1,fw=Math.sin(t*2.1+(o.seed||0))*2.4*wind;
 path(g=>{const wd=w=='coat'||w=='parka'?3:0;g.moveTo(...R(-11-wd,-3));g.quadraticCurveTo(...R(-14-wd,30),...R(-15-wd,52));g.quadraticCurveTo(...R(-8,62),...R(2,61));g.quadraticCurveTo(...R(13,60),...R(14+wd,48));g.quadraticCurveTo(...R(15+wd,26),...R(11+wd,-3));g.closePath()});
 const flare=(len,wide,back=0)=>path(g=>{const yb=Math.min(-1,Hh[1]+len),hx=(p.fR[0]+p.fL[0])/2*.7,k=Math.max(0,p.drop)*.32,sp=Math.abs(p.fR[0]-p.fL[0])*.2;g.moveTo(...R(-11,2));g.bezierCurveTo(Hh[0]-wide*.55,Hh[1]+len*.3,hx-wide*.9-k+vx*.5,yb-len*.3,hx-wide-k-sp+vx+fw-back,yb);g.quadraticCurveTo(hx+vx*.4,yb+(yb>-6?1:5)+fw*.6,hx+wide+k*.8+sp+vx*.4+fw,yb);g.bezierCurveTo(hx+wide*.8+k*.6,yb-len*.35,Hh[0]+wide*.5,Hh[1]+len*.26,...R(11,2));g.closePath()});
 if(w=='saree')flare(97,25);if(w=='ghagra')flare(97,38);if(w=='kurta')flare(44,18);if(w=='angrakha')flare(56,30);if(w=='coat')flare(40,17);if(w=='uniform')flare(20,15);if(w=='parka')flare(28,18);if(w=='shawl')flare(52,21);if(w=='wrap')flare(30,16);
 const a0=N[0]-2,hq=[N[0]+2+s*8,N[1]-13+br*.25,p.lean*.45+p.hd];
 headShape(hq,o);
 if(o.veil){const L=o.veil,h1=[j1.nk[0]-j.nk[0],j1.nk[1]-j.nk[1]],h2=[j2.nk[0]-j.nk[0],j2.nk[1]-j.nk[1]];G.save();G.translate(hq[0],hq[1]);G.rotate(hq[2]);path(g=>{g.moveTo(14,-27);g.bezierCurveTo(6,-42,-20,-40,-22,-14);g.lineTo(-20,16);g.lineTo(2,18);g.quadraticCurveTo(-6,-10,14,-27)});G.restore();path(g=>{g.moveTo(hq[0]-20,hq[1]-6);g.bezierCurveTo(N[0]-24+h1[0],N[1]+20,Hh[0]-26+h2[0]*1.3-wind*6+fw,Hh[1]-10*L,Hh[0]-30+h2[0]*2-wind*14+fw*2,Hh[1]+30*L);g.lineTo(Hh[0]-13+h2[0]*1.4+fw,Hh[1]+24*L);g.quadraticCurveTo(...R(-6,34),N[0]+9,N[1]+7);g.closePath()})}
 if(w=='shawl')path(g=>{g.moveTo(...R(-17,56));g.quadraticCurveTo(N[0],N[1]-3,...R(16,54));g.lineTo(...R(21,14));g.quadraticCurveTo(...R(2,6),...R(-22,4));g.closePath()});
 if(w=='uniform'){}
 if(o.pack)path(g=>{const[a,b]=R(-22,30);g.roundRect(a-11,b-19,22,40,6)});
 const hand=arm(p.aR,1);if(o.hold){G.save();G.translate(hand[0],hand[1]);o.hold(G,t,p);G.restore()}
 G.restore();return{hand:[x+hand[0]*h/200*(o.face||1),y+hand[1]*h/200],head:[x+hq[0]*h/200*(o.face||1),y+(hq[1]-14)*h/200]}}
/* ---------- place tag: a small India with the state lit, beside the story, never instead of it ---------- */
export function tag(t,a,b,id,place,state,y=250){if(t<a||t>b||window.noTitle)return;const k=out(P(t,a,a+.45))*(1-P(t,b-.25,b));X.save();X.globalAlpha=k;X.translate((1-k)*-40,0);X.save();X.translate(120,y-86);X.scale(.27,.27);const[sid,lon,lat]=String(id).split('@');for(const[i,,p]of S.STATES){const on=i==sid&&!lon;X.fillStyle=on?'#f0cd86':'rgba(24,16,30,.62)';if(on){X.shadowColor='rgba(255,196,110,.9)';X.shadowBlur=26}X.fill(p);X.shadowBlur=0;X.strokeStyle='rgba(255,236,204,.3)';X.lineWidth=1.6;X.stroke(p)}if(lon){const[x,y]=S.pinAt(+lon,+lat-.35);glow(x,y,90,'255,205,120',1);X.fillStyle='#ffe2a0';X.beginPath();X.arc(x,y,17+3*Math.sin(t*5),0,7);X.fill()}X.restore();X.textAlign='left';X.textBaseline='middle';X.shadowColor='rgba(6,3,12,.9)';X.shadowBlur=22;X.fillStyle='#f3d795';X.font='76px Roz';X.fillText(place,300,y-22);const w1=X.measureText(place).width;X.fillStyle='#fbf3e0';X.font='800 50px Bal';X.fillText(state,302,y+46);K.boxes.push({k:'title',s:place,x0:120,x1:300+w1,y0:y-70,y1:y+80});X.restore()}
/* ---------- film runner ---------- */
/** shots: [start,(t,k)=>draw,{cam:[[k,x,y,zoom,rot]...],tr:'dissolve'|'iris'|'flash'|'dip',d:.4,sh:shake(t)}] */
export function film({dur,tempo=1.05,shots,titles=[],tags=[],shade=[],over},chunks){const one=(i,t)=>{const[a,f,o={}]=shots[i],b=i<shots.length-1?shots[i+1][0]:dur,k=P(t,a,b);const c=keyed(o.cam||[[0,540,960,1.02,0],[1,540,950,1.09,0]],k,o.lin?q=>q:q=>lerp(q,io(q),.55));const hh=o.hand??1,sh=o.sh?o.sh(t):0;C=[c[0]+Math.sin(t*.9+i)*5*hh+Math.sin(t*61)*sh*13,c[1]+Math.sin(t*.7+i*2)*6*hh+Math.cos(t*53)*sh*11,c[2]||1,(c[3]||0)+Math.sin(t*.5+i)*.0022*hh];G=X;X.save();f(t,k,b-a);X.restore();X.globalAlpha=1;X.globalCompositeOperation='source-over';X.filter='none'};
 const draw=t=>{let i=0;while(i<shots.length-1&&t>=shots[i+1][0])i++;const o=shots[i][2]||{},d=o.d||.4,q=P(t,shots[i][0],shots[i][0]+d);if(o.tr=='dissolve'&&q<1&&i>0){one(i-1,t);T3.setTransform(1,0,0,1,0,0);T3.globalCompositeOperation='copy';T3.drawImage(X.canvas,0,0);one(i,t);X.save();X.setTransform(1,0,0,1,0,0);X.globalAlpha=1-sm(q);X.drawImage(T3.canvas,0,0);X.restore()}else one(i,t);
  if(o.tr=='dip'&&q<1){X.fillStyle=`rgba(4,3,8,${1-sm(q)})`;X.fillRect(0,0,W,H)}if(o.tr=='iris'&&q<1){X.save();X.fillStyle='#050309';X.beginPath();X.rect(0,0,W,H);X.arc(o.cx||540,o.cy||860,lerp(20,1350,sm(q)),0,7,true);X.fill();X.restore()}
  /* shade: [from,to,strength,'all'?] darkens bright grounds behind the caption, or the whole frame */
  for(const[a,b,s,all]of shade)if(t>=a&&t<b){if(all)X.fillStyle=`rgba(8,5,16,${s})`;else{const g=X.createLinearGradient(0,1190,0,1680);g.addColorStop(0,'rgba(8,5,16,0)');g.addColorStop(.3,`rgba(8,5,16,${s})`);g.addColorStop(.7,`rgba(8,5,16,${s})`);g.addColorStop(1,'rgba(8,5,16,0)');X.fillStyle=g}X.fillRect(0,0,W,H)}
  if(over)over(t);for(const g of tags)tag(t,...g);for(const[s,y,z,a,b,r]of titles)K.title(s,Math.max(y,202+z*.6),z,a,b,t,r)};
 S.episode({dur,tempo,chunks,scene:draw})}

/** Mughal arch; add=true appends to the current path (for cut-outs with 'evenodd') */
export const arch=(x,y,w,h,add)=>{if(!add)X.beginPath();X.moveTo(x,y+h);X.lineTo(x,y+h*.36);X.bezierCurveTo(x,y+h*.2,x+w*.12,y+h*.17,x+w*.2,y+h*.15);X.bezierCurveTo(x+w*.3,y+h*.1,x+w*.42,y+h*.08,x+w*.5,y);X.bezierCurveTo(x+w*.58,y+h*.08,x+w*.7,y+h*.1,x+w*.8,y+h*.15);X.bezierCurveTo(x+w*.88,y+h*.17,x+w,y+h*.2,x+w,y+h*.36);X.lineTo(x+w,y+h);X.closePath()};
export const hillLine=(y0,f,c)=>{X.fillStyle=c;X.beginPath();X.moveTo(-500,2600);for(let x=-500;x<=1600;x+=18)X.lineTo(x,y0+f(x));X.lineTo(1600,2600);X.fill()};
export const sky=(...c)=>layer(.05,()=>{X.fillStyle=grad(-100,1400,...c);X.fillRect(-500,-500,2100,3400)});
export const puff=(x,y,r,rgb,a)=>{if(a<=0||r<=0)return;const g=X.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${rgb},${a})`);g.addColorStop(.5,`rgba(${rgb},${a*.55})`);g.addColorStop(1,`rgba(${rgb},0)`);X.fillStyle=g;X.fillRect(x-r,y-r,2*r,2*r)};

/** paper cut-out: draw() becomes a halftone print with a white scissor edge and a shadow (documentary collage look) */
const DOT=(()=>{const c=K.cv(10,10),x=c.getContext('2d');x.fillStyle='rgba(250,244,228,.5)';for(const[a,b]of[[2.5,2.5],[7.5,7.5]]){x.beginPath();x.arc(a,b,1.55,0,7);x.fill()}return c})();
export function cutout(draw,{edge=11,c='#2b2a30',hi=.45,lx=700,ly=500,shadow=1}={}){const m=X.getTransform();for(const t of[T1,T2]){t.setTransform(1,0,0,1,0,0);t.globalCompositeOperation='source-over';t.globalAlpha=1;t.clearRect(0,0,W,H)}T1.setTransform(m);const o=G;G=T1;T1.fillStyle=T1.strokeStyle=c;T1.lineCap=T1.lineJoin='round';draw(T1);G=o;T1.setTransform(1,0,0,1,0,0);for(let i=0;i<20;i++)T2.drawImage(T1.canvas,Math.cos(i*.314)*edge,Math.sin(i*.314)*edge);T2.globalCompositeOperation='source-in';T2.fillStyle='#f5efdf';T2.fillRect(0,0,W,H);T2.globalCompositeOperation='source-over';T1.globalCompositeOperation='source-atop';const g=T1.createRadialGradient(lx,ly,40,lx,ly,1100);g.addColorStop(0,`rgba(255,246,224,${hi})`);g.addColorStop(1,'rgba(255,246,224,0)');T1.fillStyle=g;T1.fillRect(0,0,W,H);T1.fillStyle=T1.createPattern(DOT,'repeat');T1.fillRect(0,0,W,H);T1.globalCompositeOperation='source-over';X.save();X.setTransform(1,0,0,1,0,0);if(shadow){X.shadowColor='rgba(30,18,8,.55)';X.shadowBlur=26;X.shadowOffsetX=9;X.shadowOffsetY=15}X.drawImage(T2.canvas,0,0);X.shadowColor='transparent';X.drawImage(T1.canvas,0,0);X.restore()}

/** run stage drawing (actor, line, path) on any 2D context, e.g. a texture for a 3D scene */
export function paint(ctx,draw,c='#000'){const o=G;G=ctx;ctx.fillStyle=ctx.strokeStyle=c;ctx.lineCap=ctx.lineJoin='round';draw(ctx);G=o}
