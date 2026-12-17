import http from 'node:http';
import {read,check,original,reference,task,agent} from './core.mjs';
const model=process.env.MODEL||'qwen2.5-coder:1.5b';
const base=process.env.OLLAMA_URL||'http://127.0.0.1:11434';
const state={model,task,original,reference,initial:check(original),refTests:check(reference),
  ready:false,busy:false,status:'Подключаемся к Ollama',log:[],solution:null};
const page=read('index.html');
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function api(path,body,ms=180000){
  const r=await fetch(base+'/api/'+path,{signal:AbortSignal.timeout(ms),...body&&{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}});
  if(!r.ok) throw Error((await r.text()).slice(0,320));
  return r;
}
let booting=false;
async function boot(){
  if(booting||state.busy)return;
  booting=true;state.ready=false;
  try{
    let tags;
    for(let i=0;i<45;i++){
      try{tags=await (await api('tags',null,3000)).json();break}
      catch{state.status='Ожидание Ollama · '+(i+1);await sleep(1000)}
    }
    if(!tags)throw Error('Ollama недоступна. Проверьте docker compose logs ollama');
    if(!tags.models.some(m=>m.name===model)){
      state.status='Загрузка модели';
      const res=await api('pull',{model,stream:true},3600000);
      let buf='',done=false;
      for await(const part of res.body.pipeThrough(new TextDecoderStream())){
        buf+=part;
        let lines=buf.split('\n');buf=lines.pop();
        for(const l of lines){
          if(!l.trim())continue;
          const row=JSON.parse(l);
          if(row.error)throw Error(row.error);
          if(row.status==='success')done=true;
          state.status=row.total?'Загрузка · '+Math.floor(100*(row.completed||0)/row.total)+'%':row.status;
        }
      }
      if(!done && !JSON.parse(buf||'{}').status?.includes('success'))throw Error('Загрузка прервана');
    }
    state.ready=true;state.status='Модель готова';
  }catch(e){state.status='Не удалось загрузить модель. '+e.message}
  finally{booting=false}
}
async function start(){
  state.busy=true;state.solution=null;state.log=[];
  try{
    state.solution=await agent(async(messages,i)=>{
      const res=await (await api('chat',{model,messages,stream:false,options:{num_ctx:2048,num_predict:320,temperature:i===1?0:0.2,seed:17+i}},240000)).json();
      if(!res.message?.content)throw Error(res.error||'Пустой ответ Ollama');
      return res.message.content;
    },entry=>{state.status=entry.phase+' · попытка '+entry.attempt;state.log.push(entry)});
    state.status=state.solution?'Все проверки пройдены':'Две попытки исчерпаны. Изучите ошибки.';
  }catch(e){state.status='Ошибка генерации. '+e.message}
  finally{state.busy=false}
}
const server=http.createServer((req,res)=>{
  const send=(v,status=200)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});res.end(JSON.stringify(v))};
  if(req.method==='GET' && req.url==='/'){
    res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Content-Security-Policy':"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'"});return res.end(page);
  }
  if(req.method==='GET' && req.url==='/state')return send({...state,booting});
  if(req.method!=='POST'||req.headers['x-demo']!=='1')return send({},403);
  if(req.url==='/run' && state.ready && !state.busy){void start();return send({ok:true})}
  if(req.url==='/retry' && !state.busy){void boot();return send({ok:true})}
  if(req.url==='/reset' && !state.busy){state.log=[];state.solution=null;if(state.ready)state.status='Модель готова';return send({ok:true})}
  send({error:'Операция недоступна'},409);
});
server.listen(8787,process.env.BIND||'127.0.0.1',()=>{console.log('http://localhost:8787');void boot()});
