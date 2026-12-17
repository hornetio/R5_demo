import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read=f=>readFileSync(''+f,'utf8');
let requests=0,pulls=0;
const mock=createServer(async(req,res)=>{
 let raw='';for await(const part of req)raw+=part;
 if(req.url==='/api/tags')return res.end('{"models":[]}');
 if(req.url==='/api/pull'){pulls++;return res.end('{"status":"pulling","completed":1,"total":3}\n{"status":"success"}\n')}
 if(req.url==='/api/chat'){
 const msg=JSON.parse(raw).messages;requests++;
 if(requests===2)assert.match(msg.at(-1).content,/Tests failed/);
 return res.end(JSON.stringify({message:{content:read(requests===1?'release.js':'reference.js')}}))}
 res.writeHead(404);res.end();
});
await new Promise(r=>mock.listen(0,'127.0.0.1',r));
const child=spawn(process.execPath,['server.mjs'],{cwd:'.',env:{...process.env,OLLAMA_URL:'http://127.0.0.1:'+mock.address().port},stdio:'inherit'});
const api=async(path,body)=>{const r=await fetch('http://127.0.0.1:8787/'+path,body?{method:'POST',headers:{'x-demo':'1'},body:JSON.stringify(body)}:{});assert.ok(r.ok);return r.json()};
async function waitFor(test){
 for(let i=0;i<80;i++){await new Promise(r=>setTimeout(r,120));try{let s=await api('state');if(test(s))return s}catch{}}
 throw Error('Timed out');
}
try{
 const s=await waitFor(s=>s.ready);assert.equal(pulls,1);
 assert.equal(s.initial.filter(x=>x.ok).length,4);
 await api('run',{});const t=await waitFor(s=>!s.busy);assert.ok(t.solution);assert.equal(requests,2);
 assert.equal(t.log.at(-1).tests.filter(x=>x.ok).length,8);
 assert.equal(t.initial[0].got,true);
 assert.equal(t.refTests[0].got,false);
 assert.equal(t.refTests[1].got,true);
 assert.equal(t.refTests[3].got,false);
 await api('reset',{});assert.equal((await api('state')).solution,null);
 console.log('OK: tags, streamed pull, failed attempt, repair, CI cases, reset');
}finally{child.kill();mock.close()}
