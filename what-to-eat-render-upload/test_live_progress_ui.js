const fs=require('fs'),vm=require('vm'),assert=require('assert');
const source=fs.readFileSync('webapp/static/app.js','utf8');
const snippet=source.slice(source.indexOf('const progressLabels='),source.indexOf('function results(job)'));
const streams=[],state={me:{id:1},view:'personal',personalJob:{id:7,status:'running',created:Date.now()/1000,progress:{stage:'generating'}}};
class MockSource{constructor(url){this.url=url;this.handlers={};this.readyState=1;streams.push(this)}addEventListener(name,fn){this.handlers[name]=fn}close(){this.closed=true}send(name,data){this.handlers[name]({data:JSON.stringify(data)})}}
let ticks=1000;
const context=vm.createContext({state,uiLanguage:'zh-CN',EventSource:MockSource,Date,performance:{now:()=>ticks},Math,JSON,esc:s=>s,document:{querySelector:()=>null},setInterval:()=>{},currentJob:()=>state.personalJob,refreshResults:()=>vm.runInContext('syncProgressStream()',context)});
vm.runInContext(snippet,context);
vm.runInContext('syncProgressStream()',context);assert.equal(streams.length,1);
assert.equal(streams[0].url,'/api/jobs/7/events');
streams[0].send('progress',{id:7,status:'running',progress:{stage:'checking'}});
assert.equal(state.personalJob.progress.stage,'checking');
assert(vm.runInContext('progressView(state.personalJob)',context).includes('正在检查推荐方案'));
streams[0].send('complete',{id:7,status:'done',result:{message:'checked'}});
assert(streams[0].closed);assert.equal(state.personalJob.result.message,'checked');
state.personalJob={id:8,status:'running'};vm.runInContext('syncProgressStream()',context);
assert.equal(streams.length,2);state.me=null;vm.runInContext('syncProgressStream()',context);assert(streams[1].closed);
streams[1].send('progress',{id:8,status:'running',progress:{stage:'repairing'}});
assert.equal(state.personalJob.progress,undefined); // Ignore events from a closed session.
context.uiLanguage='en';assert(vm.runInContext('progressView({progress:{stage:"repairing"}})',context).includes('Revising the recommendations'));
// Client/server wall-clock offsets must never start a new job at 40 seconds.
for(const offset of [-40000,40000]){
 context.clockJob={id:90,status:'running',created:(Date.now()+offset)/1000,elapsed_seconds:0};
 vm.runInContext('clockJob=stampJobClock(clockJob)',context);
 assert.equal(vm.runInContext('jobElapsed(clockJob)',context),0);
 ticks+=2000;assert.equal(vm.runInContext('jobElapsed(clockJob)',context),2);
}
context.clockJob={id:91,status:'running',created:0,elapsed_seconds:42};
vm.runInContext('clockJob=stampJobClock(clockJob)',context);
assert.equal(vm.runInContext('jobElapsed(clockJob)',context),42);
ticks+=3000;assert.equal(vm.runInContext('jobElapsed(clockJob)',context),45);
console.log('Live progress UI lifecycle and bilingual stage labels: PASS');
console.log('Clock offsets +/-40 seconds and restored durations: PASS');
