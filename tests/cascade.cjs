const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const src=html.slice(html.indexOf('function engineeringSettings('),html.indexOf('const kinds='));
let labels=[],ops=[];
const ctx=vm.createContext({text:(s,a,b,size)=>{labels.push(s);ops.push([a,b,size])},colour:()=>{},rect:(...a)=>ops.push(a),line:(...a)=>ops.push(a),ring:(...a)=>ops.push(a),x:{fillRect:(...a)=>ops.push(a),beginPath(){},moveTo:(...a)=>ops.push(a),lineTo:(...a)=>ops.push(a),stroke(){}},clamp:(v,a,b)=>Math.max(a,Math.min(v,b)),lettering:'vector'});
vm.runInContext(src,ctx);
const run=s=>vm.runInContext(s,ctx),sample=(t,seed=761,throttle=75,view='overview')=>run('engineeringSample('+JSON.stringify({scenario:'cascade',seed,throttle,view})+','+t+')');
for(let seed of [0,761,999999])for(let throttle of [0,1,65,100])for(let t=0;t<120;t++){
 let s=sample(t,seed,throttle);
 assert.equal(s.delivered,Math.min(s.capacity,s.demand));
 assert.equal(s.loads.reduce((a,l)=>a+l.delivered,0),s.delivered);
 assert.equal(s.reserve,s.capacity-s.delivered);
 assert.ok(s.loads.every(l=>l.delivered>=0&&l.delivered<=l.demand));
 assert.ok(s.actual<=throttle);
 assert.ok(s.zones.every(z=>['integrity','pressure','air'].every(k=>Number.isFinite(z[k])&&z[k]>=0&&z[k]<=100)));
 assert.ok(Object.values(s.life).every(v=>v>=0&&v<=100));
}
for(let [t,stage] of [[0,0],[11.999,0],[12,1],[24,2],[40,3],[60,4],[80,5],[119.999,5],[120,0]])assert.equal(sample(t).incident.stage,stage);
assert.equal(JSON.stringify(sample(65)),JSON.stringify(sample(185)));
assert.ok(sample(12).zones[4].integrity<sample(0).zones[4].integrity);
assert.ok(sample(24).cooling<sample(12).cooling);
assert.ok(sample(40).capacity<sample(24).capacity);
assert.ok(sample(60).life.power<100);
assert.ok(sample(60).life.air<sample(0).life.air);
assert.ok(sample(110).capacity>sample(80).capacity);
assert.ok(sample(110).zones[4].isolated);
assert.equal(sample(110).zones[4].integrity,sample(12).zones[4].integrity);
assert.ok(sample(110).life.power>sample(60).life.power);
assert.equal(JSON.stringify(sample(65,761,75,'life')),JSON.stringify(sample(65,761,75,'structure')));
assert.equal(run('engineeringClock(85,false,true,45)'),40);assert.equal(run('engineeringClock(85,true,true,45)'),85);assert.equal(run('engineeringClock(85,false,false,45)'),85);
let example=JSON.parse(fs.readFileSync(path.join(root,'examples/cascade-reel.json'),'utf8'));
assert.equal(example.sequence.reduce((a,x)=>a+x.seconds,0),120);
for(let screen of example.screens)for(let o of screen.parts){
 labels=[];ops=[];ctx.o=o;run('drawEngineering(o,65,["#fff","#f00"])');
 assert.ok(labels[0].startsWith('SIMULATED'));assert.ok(labels.length>=4);assert.ok(ops.flat().every(Number.isFinite));assert.equal(ctx.lettering,'vector');
}
console.log('PASS: 1440 cascade samples, stage boundaries, essential load shortage, hull damage, isolation, recovery, view equality and finite rendering operations.');
