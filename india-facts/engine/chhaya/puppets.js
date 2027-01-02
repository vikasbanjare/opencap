// Living shadow: coloured leather puppets (after the tholu bommalata idea) drawn as light that passes through painted hide.
// White = full light, black = leather edge. The page is used as a coloured shadow inside the 3D scene.
const INK='#1a0d0a',C={red:'#d3172c',gold:'#f6ac12',leaf:'#2f9a45',blue:'#1e56b8',skin:'#e39a5b',plum:'#8a2466',sea:'#12a3a0',hole:'#ffffff'};
const TAU=Math.PI*2,lerp=(a,b,t)=>a+(b-a)*t,cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(x,a,b)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t)};
let g;const use=c=>g=c;
function shape(fn,fill,lw=.016){g.beginPath();fn(g);if(fill){g.fillStyle=fill;g.fill()}if(lw){g.lineWidth=lw;g.strokeStyle=INK;g.lineJoin=g.lineCap='round';g.stroke()}}
function dots(pts,r=.007,c=C.hole){g.fillStyle=c;for(const[x,y]of pts){g.beginPath();g.arc(x,y,r,0,TAU);g.fill()}}
const rowd=(x0,y0,x1,y1,n)=>Array.from({length:n},(_,i)=>[lerp(x0,x1,(i+.5)/n),lerp(y0,y1,(i+.5)/n)]);
function flower(x,y,r,a=C.gold,b=C.red,n=8,rot=0){for(let i=0;i<n;i++){const q=rot+i*TAU/n;g.save();g.translate(x,y);g.rotate(q);shape(k=>k.ellipse(r*.62,0,r*.4,r*.2,0,0,TAU),a,r*.09);g.restore()}shape(k=>k.arc(x,y,r*.32,0,TAU),b,r*.09);dots([[x,y]],r*.1)}
// one jointed limb part along +y, length L
function part(L,w0,w1,fill,deco){shape(k=>{k.moveTo(-w0,0);k.quadraticCurveTo(-w0*1.12,L*.45,-w1,L);k.arc(0,L,w1,Math.PI,0,true);k.quadraticCurveTo(w0*1.12,L*.45,w0,0);k.arc(0,0,w0,0,Math.PI,true)},fill,.014);deco&&deco()}
const pin=(x=0,y=0,r=.013)=>{shape(k=>k.arc(x,y,r,0,TAU),C.gold,.008);dots([[x,y]],r*.35)};
function limb(a,b,L1,L2,w,c1,c2,end){g.save();g.rotate(a);part(L1,w,w*.8,c1,()=>dots(rowd(0,L1*.2,0,L1*.8,4),.006));g.translate(0,L1);g.rotate(b);part(L2,w*.78,w*.55,c2,()=>{shape(k=>{k.rect(-w*.62,L2*.80,w*1.24,.02)},C.gold,.008)});g.translate(0,L2);end&&end();g.restore()}
const hand=()=>{shape(k=>{k.moveTo(-.024,0);k.lineTo(-.028,.05);k.quadraticCurveTo(-.01,.095,.006,.085);k.lineTo(.026,.045);k.lineTo(.046,.03);k.lineTo(.024,0);k.closePath()},C.skin,.011);dots([[0,.04]],.006)};
const foot=()=>{shape(k=>{k.moveTo(-.034,-.01);k.lineTo(-.036,.028);k.lineTo(.085,.030);k.quadraticCurveTo(.098,.012,.06,.004);k.lineTo(.030,-.014);k.closePath()},C.skin,.011)};
// person facing right, feet at y=0, height 1, y up is negative
function puppet(o){const{x,y,s,ph=0,walk=1,robe=C.red,trim=C.gold,under=C.blue,hat=C.gold,woman=0,flip=1,arm=null,bob=1,load=0}=o;g.save();g.translate(x,y);g.scale(s*flip,s);
 const q=Math.sin(ph),q2=Math.cos(ph),hip=-.475+Math.abs(q)*.018*walk*bob;g.translate(0,hip);
 const leg=(k,c)=>{const t=Math.sin(ph+(k?Math.PI:0)),b=Math.max(0,Math.cos(ph+(k?Math.PI:0)));limb(-t*.42*walk,(b*.75)*walk,.225,.205,.046,c,C.skin,()=>{g.rotate(t*.42*walk-b*.75*walk*.8);foot()})};
 const ar=(k)=>{const t=Math.sin(ph+(k?0:Math.PI));g.save();g.translate(k?-.02:.03,-.325);const a=arm?arm[k]:[-t*.5*walk-.15,-.5-.25*t];limb(a[0],a[1],.155,.150,.036,robe,C.skin,hand);pin();g.restore()};
 ar(1);if(!woman){leg(1,under);leg(0,under)}else{leg(1,C.skin);leg(0,C.skin)}
 // skirt
 const hem=woman?.34:.15,sw=.10+.03*walk*Math.abs(q)+(woman?.045:0);shape(k=>{k.moveTo(-.085,-.06);k.quadraticCurveTo(-.10,hem*.5,-sw-.03*q*walk,hem);k.lineTo(sw+.02-.03*q*walk,hem);k.quadraticCurveTo(.10,hem*.4,.085,-.06);k.closePath()},robe,.016);
 g.save();g.beginPath();g.moveTo(-.085,-.06);g.quadraticCurveTo(-.10,hem*.5,-sw-.03*q*walk,hem);g.lineTo(sw+.02-.03*q*walk,hem);g.quadraticCurveTo(.10,hem*.4,.085,-.06);g.closePath();g.clip();
 g.strokeStyle=INK;g.lineWidth=.007;for(let i=-3;i<=3;i++){g.beginPath();g.moveTo(i*.024,-.06);g.quadraticCurveTo(i*.03,hem*.5,i*.046-.03*q*walk,hem);g.stroke()}
 g.fillStyle=trim;g.fillRect(-.3,hem-.048,.6,.05);g.strokeStyle=INK;g.lineWidth=.009;g.beginPath();g.moveTo(-.3,hem-.05);g.lineTo(.3,hem-.05);g.stroke();dots(rowd(-.2,hem-.024,.2,hem-.024,15),.0075);g.restore();
 // chest
 const ch=k=>{k.moveTo(-.078,-.05);k.quadraticCurveTo(-.095,-.20,-.108,-.335);k.quadraticCurveTo(-.05,-.385,-.012,-.392);k.lineTo(.040,-.392);k.quadraticCurveTo(.112,-.36,.118,-.315);k.quadraticCurveTo(.108,-.18,.080,-.05);k.closePath()};shape(ch,robe,.017);
 g.save();g.beginPath();ch(g);g.clip();g.strokeStyle=INK;g.lineWidth=.006;for(let i=0;i<5;i++){const yy=-.30+i*.05;dots(rowd(-.10,yy,.11,yy,8),.006);g.beginPath();g.moveTo(-.12,yy+.025);g.lineTo(.13,yy+.025);g.stroke()}g.restore();
 shape(k=>k.rect(-.092,-.085,.184,.05),trim,.012);dots(rowd(-.085,-.06,.085,-.06,8),.008);
 for(let i=0;i<7;i++){const a=.35+i*.33;shape(k=>k.arc(.014-Math.cos(a)*.068,-.375+Math.sin(a)*.078,.0115,0,TAU),i%2?C.gold:C.sea,.006)}
 if(load){shape(k=>{k.moveTo(-.10,-.36);k.quadraticCurveTo(-.25,-.34,-.245,-.15);k.lineTo(-.215,-.05);k.lineTo(-.105,-.06);k.closePath()},C.gold,.014);g.strokeStyle=INK;g.lineWidth=.007;for(let i=0;i<4;i++){g.beginPath();g.moveTo(-.24,-.10-i*.06);g.lineTo(-.10,-.12-i*.06);g.stroke()}for(let i=0;i<4;i++){g.beginPath();g.moveTo(-.135-i*.028,-.34);g.lineTo(-.125-i*.026,-.06);g.stroke()}}
 // head in profile
 g.save();g.translate(.018,-.392);g.rotate(.03*q2*walk);shape(k=>k.rect(-.032,-.035,.058,.05),C.skin,.012);
 const hd=k=>{k.moveTo(-.055,-.03);k.quadraticCurveTo(-.085,-.10,-.055,-.155);k.lineTo(.058,-.150);k.quadraticCurveTo(.066,-.118,.070,-.108);k.quadraticCurveTo(.098,-.082,.100,-.070);k.quadraticCurveTo(.090,-.060,.074,-.061);k.lineTo(.086,-.047);k.lineTo(.073,-.040);k.lineTo(.082,-.029);k.quadraticCurveTo(.070,-.018,.066,-.006);k.quadraticCurveTo(.045,.006,.006,-.012);k.closePath()};shape(hd,C.skin,.015);
 shape(k=>{k.moveTo(-.06,-.155);k.quadraticCurveTo(-.09,-.09,-.055,-.02);k.lineTo(-.030,-.035);k.quadraticCurveTo(-.022,-.09,.0,-.125);k.lineTo(.055,-.155);k.closePath()},INK,.006);if(woman)shape(k=>k.arc(-.088,-.075,.040,0,TAU),INK,.006),flower(-.088,-.075,.030,C.gold,C.red,7);
 shape(k=>{k.moveTo(.004,-.088);k.quadraticCurveTo(.034,-.122,.072,-.094);k.quadraticCurveTo(.038,-.066,.004,-.088)},C.hole,.010);shape(k=>k.arc(.045,-.093,.0115,0,TAU),INK,0);g.strokeStyle=INK;g.lineWidth=.010;g.beginPath();g.moveTo(.006,-.120);g.quadraticCurveTo(.036,-.142,.068,-.122);g.stroke();shape(k=>{k.moveTo(.068,-.046);k.lineTo(.086,-.047);k.lineTo(.073,-.040);k.lineTo(.082,-.030);k.lineTo(.064,-.034);k.closePath()},C.red,.005);
 shape(k=>k.arc(-.028,-.062,.020,0,TAU),C.gold,.008);dots([[-.028,-.062]],.008);shape(k=>k.arc(-.026,-.026,.014,0,TAU),C.red,.007);
 if(hat){shape(k=>{k.moveTo(-.086,-.142);k.quadraticCurveTo(-.075,-.235,.0,-.245);k.quadraticCurveTo(.075,-.235,.084,-.142);k.closePath()},hat,.015);g.strokeStyle=INK;g.lineWidth=.006;for(let i=0;i<3;i++){g.beginPath();g.moveTo(-.082+i*.012,-.165-i*.022);g.quadraticCurveTo(0,-.178-i*.022,.082-i*.012,-.165-i*.022);g.stroke()}dots(rowd(-.07,-.156,.07,-.156,9),.006);shape(k=>{k.moveTo(-.035,-.24);k.quadraticCurveTo(-.10,-.30,-.085,-.36);k.quadraticCurveTo(-.03,-.33,-.012,-.245);k.closePath()},C.leaf,.010)}
 g.restore();ar(0);g.restore()}
// patterned water band
function water(y,w,h,t,c1=C.sea,c2=C.blue,rows=3,x0=0){for(let r=0;r<rows;r++){const yy=y+r*h/rows,R=h*.30;const sh=((t*(r%2?-.18:.22))%1+1)%1*R*2;for(let i=-2;i<w/(R*2)+2;i++){const x=x0+i*R*2+sh;shape(k=>{k.moveTo(x-R,yy+R);k.arc(x,yy+R,R,Math.PI,0);k.lineTo(x+R,yy+h/rows+R);k.lineTo(x-R,yy+h/rows+R);k.closePath()},r%2?c2:c1,R*.10);shape(k=>k.arc(x,yy+R,R*.58,Math.PI,0),r%2?c1:c2,R*.07);dots([[x,yy+R*.74]],R*.11)}}}
function fish(x,y,s,c,ph){g.save();g.translate(x,y);g.scale(s,s);g.rotate(Math.sin(ph)*.12);shape(k=>{k.moveTo(-.9,0);k.lineTo(-1.45,-.42-.1*Math.sin(ph*3));k.lineTo(-1.25,0);k.lineTo(-1.45,.42);k.closePath()},C.red,.07);shape(k=>{k.moveTo(1,0);k.quadraticCurveTo(.3,-.75,-.95,0);k.quadraticCurveTo(.3,.75,1,0)},c,.08);for(let i=0;i<4;i++){g.beginPath();g.arc(-.5+i*.28,0,.24,-1.2,1.2);g.lineWidth=.05;g.strokeStyle=INK;g.stroke()}shape(k=>k.arc(.66,-.08,.10,0,TAU),C.hole,.05);dots([[.68,-.08]],.045,INK);g.restore()}
function sun(x,y,r,t){for(let i=0;i<16;i++){g.save();g.translate(x,y);g.rotate(i*TAU/16+t*.12);shape(k=>{k.moveTo(r*.98,-r*.17);k.quadraticCurveTo(r*1.3,-r*.06,r*(i%2?1.42:1.62),0);k.quadraticCurveTo(r*1.3,r*.06,r*.98,r*.17);k.closePath()},i%2?C.gold:C.red,r*.045);g.restore()}shape(k=>k.arc(x,y,r,0,TAU),C.gold,r*.07);shape(k=>k.arc(x,y,r*.74,0,TAU),C.red,r*.05);flower(x,y,r*.62,C.gold,C.red,10,-t*.2);for(let i=0;i<24;i++){const a=i*TAU/24;dots([[x+Math.cos(a)*r*.87,y+Math.sin(a)*r*.87]],r*.035)}}
