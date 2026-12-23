// Test the shipped clock functions, not a second implementation.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8');
// The declarations are contiguous; don't include the event listeners.
const src=['validMode','sequenceEntry','interruptSettings','playbackAt'].map(n=>html.split('\n').find(l=>l.startsWith('function '+n+'('))).join('\n')+'\n'+html.slice(html.indexOf('function validateSync('),html.indexOf('function refreshSyncRoles('))+'\n'+html.slice(html.indexOf('function syncPlayback('),html.indexOf('function startSync('));
const context=vm.createContext({console});
vm.runInContext(`const layouts=['orbit','signal','terrain'];const screens=[{id:'s1'}];const elements={interrupt:{checked:true},interruptMode:{value:'alert'},interruptEvery:{value:5},interruptDuration:{value:2}};const $=id=>elements[id],clamp=(v,a,b)=>Math.max(a,Math.min(v,b));let sequence=[{mode:'orbit',seconds:4},{mode:'signal',seconds:4},{mode:'terrain',seconds:4}];\n${src}`,context);
const run=s=>vm.runInContext(s,context);
run(`var q=validateSync({epoch:'2026-12-16T12:00:00Z',role:'reel',offset:0}), start=Date.parse(q.epoch);`);
for(const [delta,mode] of [[-1,'orbit'],[4100,'signal'],[5500,'alert'],[7100,'signal'],[10500,'terrain']])assert.equal(run(`syncPlayback(q,start+${delta}).playback.mode`),mode);
assert.equal(run(`syncPlayback({...q,offset:4},start).playback.mode`),'signal');
assert.equal(run(`syncPlayback({...q,offset:4},start+4000).time`),4);
assert.equal(run(`syncPlayback({...q,role:'compose:s1'},start+9000).playback.mode`),'compose:s1');
assert.equal(run(`validateSync({...q,role:'compose:s1',offset:4}).offset`),0);
for(const change of ["epoch:'2026-02-30T00:00:00Z'","role:'compose:s999'","offset:-1","offset:0.5","epoch:'2026-12-16T12:00:00+01:00'"]){assert.throws(()=>run(`validateSync({...q,${change}})`));}
console.log('PASS: actual clock functions, fixed role, shared epoch, phase offset, future start, scheduled interruption, invalid input.');
