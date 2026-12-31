import assert from 'node:assert/strict';
import {bijRuit,zelfdeVak,lokaalGewicht} from '../web/volledig/plaatselijk.js';
import {lichtverschil,lichtstand} from '../web/volledig/reflecties.js';
import {Spiegel} from '../web/volledig/spiegel.js';
import {Waterpeil} from '../web/volledig/waterpeil.js';
import {keer,kijk,perspectief} from '../web/volledig/wiskunde.js';
// Twee even grote vlakken achter elkaar. De ruit dichtbij moet winnen,
// ook wanneer de achterste bij de vorige meting voorrang kreeg.
const f={punt:[-.4,1.8,26.576],pixels:5e4,sleutel:'voor',vlak:[0,0,-1,-26.576],uitMidden:0,diepte:1.5};
const achter={...f,sleutel:'achter',diepte:2.5};
const oog=[-.4,1.9,25];
const vak=bijRuit([achter,f],oog,580,achter);
assert.equal(vak.sleutel,'voor');
assert.ok(vak.hart[2]<26.58);
assert.ok(zelfdeVak(vak,{...vak,hart:[-.3,1.5,26.3]}));
assert.ok(!zelfdeVak(vak,{...vak,hart:[-4,1.5,26.3]}));
for(const wijziging of [{pixels:15},{diepte:16},{punt:[0,1.6,-4]},{vlak:[0,1,0,1]}]){
  assert.equal(bijRuit([{...f,...wijziging}],oog,580),undefined);
}
assert.equal(bijRuit([f],[-.4,1.8,27.8],580),undefined);
const s={...vak,op:1000,helder:true};
assert.equal(lokaalGewicht(s,oog,0,1000),0);
assert.equal(lokaalGewicht(s,oog,0,1600),1);
assert.equal(lokaalGewicht(s,[-.4,1.8,27.8],0,1600),0);
assert.equal(lokaalGewicht(s,oog,.6,1600),0);
const L={zon:[0,1,0],hemelDeel:[1,1,1],zonKleur:[1,1,1],zonDeel:.005};
const a=lichtstand(L),b=lichtstand({...L,zonDeel:.010});
assert.ok(lichtverschil(a,b)>.5 && lichtverschil(a,b,.25)<.12);
const sp=Object.assign(new Spiegel(),{w:256,h:128,device:{queue:{writeBuffer(){}}}});
const neem=(nr,klein=true,yaw=0)=>sp.opname({oog,vloer:{klein},yaw,pitch:0,fov:55,belichting:1},0,2,[0,0],nr,2,a);
const vast=neem(1);
assert.equal(neem(2),vast);
assert.equal(neem(3),vast);
assert.equal(neem(4).nr,4);
assert.equal(neem(5,false).nr,5);
assert.equal(neem(6).nr,6);
assert.equal(neem(7,true,.5).nr,7);
const p=new Waterpeil();
const vp=keer(perspectief(58,1,.08),kijk([0,5,0],0,-Math.PI/2));
function kleine(n){
 const d=Array.from({length:400},(_,i)=>i < n ? .016 : 0);
 p.meet({diep:d,water:d,vp,maat:[1200,1200]},[20,20]);
 return p.klein;
}
assert.ok(kleine(10)&&kleine(15)&&!kleine(20)&&!kleine(15));
console.log('Goed bij twee glasvlakken, beide zijden, lichtwissel, peilbudget en camerahergebruik.');
