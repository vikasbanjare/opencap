import {film3d} from '../../engine/film3d.js';
const K='#1d4f8a',W={c:'#bfe6ff',c2:'#4aa0d8'},R={c:'#ff9a78',c2:'#dc3f2a'};
// the colour belongs to the shadow: little glow, few titles, none on a face or on a puppet
await film3d({ep:'puducherry-01-kaudi',dur:99.8,tempo:1.17,grade:'saturate(1.16) contrast(1.09) brightness(.865)',fx:{cool:'#1a6fb0',warm:'#ffa640',tone:.16,glow:.08,near:{c:'255,236,200',n:10,a:.09}},band:'34,18,10',tags:[[2.75,7.6,'py@79.83@11.93','पुदुचेरी','',300]],titles:[
['1768',250,150,14.7,18.8,{tag:1,c:K}],
['दिसंबर 1768?',250,150,20.4,22.4,{tag:1,c:K}],
['1 · 7 · 9 · 9',1010,130,31.2,32.6],
['धरती की परछाईं',330,130,61.05,62.38,W],
['ल जाँती के मुताबिक़',250,150,67.1,71.2,{tag:1,c:K}],
['23 दिसंबर 1768',500,150,71.7,75.2,{tag:1,c:K}],
['5 मिनट से कम',520,110,78.6,79.95],
['20 मिनट से ज़्यादा',960,105,81.2,83.1,R]]});
