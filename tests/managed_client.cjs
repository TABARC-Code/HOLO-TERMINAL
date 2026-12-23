// Execute the shipped managed-client functions with controlled browser boundaries.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8');
const source=html.slice(html.indexOf('let managedSession='),html.indexOf("const embedded=$('embeddedProject')"));
const a='a'.repeat(64), b='b'.repeat(64), c='c'.repeat(64);
const status={textContent:''};
let calls=[], heartbeat={revision:a,configurationWarning:false},project, reject=false, wrapper;
const context=vm.createContext({
 $:()=>status, location:{pathname:'/monitor/nav'}, mctlBridgeAllowed:()=>true,
 document:{body:{classList:{contains:()=>context.kiosk}}},kiosk:true,syncSession:{},projectEpoch:0,
 MAX_PROJECT:48*1024*1024,AbortController,TextDecoder,setTimeout,clearTimeout,
 setInterval:()=>1,clearInterval:()=>{},fetch:async url=>{
   calls.push(url);
   if(wrapper) return wrapper(url);
   return new Response(JSON.stringify(url.includes('/heartbeat/')?heartbeat:project));
 },
 validateSync:(q,list)=>{assert.ok(list.length);if(!q||q.role==='bad')throw Error('Invalid role');return q},
 apply:async(next,guard)=>{if(reject)throw Error('Invalid project');if(!guard())throw Error('Update paused');context.projectEpoch++;context.syncSession=null},
 startSync:q=>{context.syncSession=q},startManaged:m=>{context.live=m.live}
});
vm.runInContext(source,context);
const run=s=>vm.runInContext(s,context);
const check=()=>run('managedCheck()');
function next(revision,live=false){return {screens:[{id:'s1'}],syncLaunch:{role:'compose:s1'},managedLaunch:{id:'nav',revision,live}}}
(async()=>{
 assert.equal(run("managedAllowed({id:'nav',revision:'bad'})"),false);
 run("armManaged({id:'wrong',revision:'"+a+"'})");assert.equal(calls.length,0);
 run("managedSession={id:'nav',revision:'"+a+"',live:false}");
 await check();assert.match(status.textContent,/connected/);
 heartbeat={revision:a,configurationWarning:true};await check();assert.match(status.textContent,/rejected/);
 heartbeat={revision:b,configurationWarning:false};project=next(b,true);
 context.kiosk=false;calls=[];await check();assert.equal(calls.length,1);assert.match(status.textContent,/New configuration/);
 context.kiosk=true;reject=true;await check();assert.equal(run('managedSession.revision'),a);assert.match(status.textContent,/existing display retained/);
 reject=false;await check();assert.equal(run('managedSession.revision'),b);assert.equal(context.live,true);
 heartbeat={revision:c,configurationWarning:false};project=next(c);
 wrapper=async url=>{if(url.includes('/project/'))context.kiosk=false;return new Response(JSON.stringify(url.includes('/heartbeat/')?heartbeat:project))};
 await check();assert.equal(run('managedSession.revision'),b);assert.equal(context.live,true);
 context.kiosk=true;wrapper=async()=>new Response('gone',{status:404});await check();assert.match(status.textContent,/assignment unavailable/);
 wrapper=null;await check();assert.equal(run('managedSession.revision'),c);assert.equal(context.live,false);
 console.log('PASS: managed route guard, heartbeat, edit pause, rejected project, recovery, live flag and assignment disappearance.');
})().catch(e=>{console.error(e);process.exitCode=1});
