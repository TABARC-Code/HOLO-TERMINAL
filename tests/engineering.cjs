const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const path=require('node:path'),root=path.join(__dirname,'..');
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const src=html.slice(html.indexOf('function engineeringSettings('),html.indexOf('const kinds='));
let labels=[],ops=[];
const ctx=vm.createContext({text:(s,a,b,size)=>{labels.push(s);ops.push([a,b,size])},colour:()=>{},rect:(...a)=>ops.push(a),line:(...a)=>ops.push(a),ring:(...a)=>ops.push(a),x:{fillRect:(...a)=>ops.push(a),beginPath(){},moveTo:(...a)=>ops.push(a),lineTo:(...a)=>ops.push(a),stroke(){}},clamp:(v,a,b)=>Math.max(a,Math.min(v,b)),lettering:'vector'});
vm.runInContext(src,ctx);const run=s=>vm.runInContext(s,ctx);
assert.equal(run('engineeringSettings(null).view'),'overview');
for(const invalid of ['[]','{seed:-1}','{seed:1.5}','{throttle:101}','{view:"bogus"}','{scenario:"live"}','{throttle:"65"}'])assert.throws(()=>run('engineeringSettings('+invalid+')'));
for(let scenario of ['nominal','overload','cooling','drive'])for(let seed of [0,761,999999])for(let throttle of [0,1,65,100])for(let t of [0,1,55,86401,1e12,NaN]){
 const s=run('engineeringSample('+JSON.stringify({scenario,seed,throttle})+','+t+')');
 assert.equal(s.loads.reduce((a,l)=>a+l.delivered,0),s.delivered);
 assert.equal(s.loads.reduce((a,l)=>a+l.demand,0),s.demand);
 assert.equal(s.delivered,Math.min(s.capacity,s.demand));
 assert.equal(s.reserve,s.capacity-s.delivered);
 assert.ok(s.loads.every(l=>l.delivered>=0&&l.delivered<=l.demand));
 assert.ok(s.actual>=0&&s.actual<=throttle);
 assert.ok(s.temps.every(v=>Number.isFinite(v.value)&&v.value>=0));
 assert.ok(s.cooling>=0&&s.cooling<=100);
}
const sample=(scenario,view='overview')=>run('engineeringSample('+JSON.stringify({scenario,view,seed:761,throttle:75})+',42)');
assert.equal(JSON.stringify(sample('nominal','power')),JSON.stringify(sample('nominal','thermal')));
assert.ok(sample('cooling').capacity<sample('nominal').capacity);
assert.ok(sample('cooling').cooling<sample('nominal').cooling);
assert.ok(sample('cooling').temps[0].value>sample('nominal').temps[0].value);
assert.ok(sample('overload').demand>sample('overload').capacity);
assert.ok(sample('drive').actual<sample('nominal').actual);
const example=JSON.parse(fs.readFileSync(path.join(root,'examples/engineering-reel.json'),'utf8'));
for(let screen of example.screens)for(let o of screen.parts){
 labels=[];ops=[];ctx.o=o;run('drawEngineering(o,42,["#fff","#f00"])');
 assert.ok(labels[0].startsWith('SIMULATED'));
 assert.ok(labels.length>=4&&ops.length>5);
 assert.ok(ops.flat().every(Number.isFinite));
 assert.equal(ctx.lettering,'vector');
}
console.log('PASS: 288 scenarios/seed/throttle/time samples, power balance, deterministic views, linked faults, labels and finite drawing operations.');
