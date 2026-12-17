<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Release Lab • Локальный агент</title>
<style>
*{box-sizing:border-box}body{background:#121416;color:#f7f5ef;font:16px/1.55 system-ui;margin:0}main{max-width:1190px;width:92%;margin:auto;padding:30px 0}
header,nav,.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}header,article{border-bottom:1px solid #42464b;padding:0 0 22px;margin-bottom:22px}b,small{color:#ffa36e}small{font:15px monospace}h1{font-size:clamp(36px,5vw,64px);line-height:1.15;letter-spacing:-.045em;margin:30px 0 12px}h2{font-size:21px;margin:8px 0}p{color:#c7c8cb}button,select{background:#262b31;color:inherit;border-radius:9px;border:1px solid #474b50;font:inherit;cursor:pointer;padding:10px 15px}button:hover{border-color:#ffa36e}button:disabled{opacity:.45;cursor:default}.hot{background:#ff995c;color:#151618;font-weight:650;border:0}
section{display:grid;grid-template-columns:1fr 1fr;gap:36px;margin-top:28px}article{min-width:0}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:16px/1.7 Consolas,monospace;background:#202429;padding:18px;border-radius:10px}nav{justify-content:flex-start}.good{color:#89e6be}.bad{color:#ff9288}#result{font-size:28px;margin:15px 0;font-weight:700}.row{border-bottom:1px solid #35393f;padding:8px 0}summary{cursor:pointer}#status{overflow-wrap:anywhere;max-width:70ch}#cases{margin:18px 0}#cases button{padding:5px 9px;font-size:14px;margin:3px}#cases .active{border-color:#ff995c;background:#453227}#log{color:#c7c8cb}#log details{margin-bottom:14px}#total{font-weight:bold} @media(max-width:820px){section{grid-template-columns:1fr;gap:0}}
</style>
<main><header><small>RELEASE LAB　/　CI</small><span id="status">Подключение…</span></header>
<h1>Можно выпускать релиз?</h1>
<p id="task"></p>
<nav id="actions"><button class="hot" id="go" disabled>Запустить агента</button><button id="reset">Сбросить</button><button hidden id="retry">Повторить загрузку</button><small id="model"></small></nav>
<section>
<article><div class="row"><h2>Проверки CI</h2><small>v1.2.0</small></div>
<div id="jobs"></div><div id="result"></div><div id="expected"></div>
<div id="cases"></div><small>Симуляция без публикации кода</small></article>
<article><div class="row"><h2>release.js</h2><select id="version" aria-label="Версия"><option value="original">Исходная версия</option><option id="ai" disabled value="model">Ответ модели</option><option value="reference">Ручной эталон</option></select></div>
<pre id="code"></pre><div id="total"></div><p id="hint"></p><button hidden id="save">Скачать release.js</button></article>
</section>
<h2 id="heading">Журнал агента</h2><div id="log"></div>
</main>
<script>
const $=id=>document.getElementById(id);
let state,idx=0,key='';
function node(tag,text,cls=''){const n=document.createElement(tag);n.textContent=text;n.className=cls;return n}
function show(){
 const v=$('version').value;
 const tests=v==='original'?state.initial:v==='model'?state.log.at(-1).tests:state.refTests;
 $('code').textContent=v==='model'?state.solution:state[v];
 $('save').hidden=v!=='model';
 const t=tests[idx];
 $('jobs').replaceChildren();
 if(!t.inputs.length)$('jobs').append(node('p','Список проверок пуст.'));
 t.inputs.forEach((x,i)=>{
   const row=node('div','','row');
   row.append(node('span',['Сборка','Тесты','Проверка стиля'][i]),node('strong',x,x==='passed'?'good':'bad'));
   $('jobs').append(row)
 });
 $('result').textContent=t.got===undefined?'Ошибка выполнения':t.got?'Релиз разрешён':'Релиз заблокирован';
 $('result').className=t.ok?'good':'bad';
 $('expected').textContent=(t.ok?'✓ Верно. ':'× Ошибка. ')+(t.expected?'Ожидается разрешение.':'Ожидается блокировка.');
 $('total').textContent='Пройдено проверок: '+tests.filter(t=>t.ok).length+' / '+tests.length;
 $('hint').textContent=v==='reference'?'Ручная реализация для сравнения. В запрос модели не входит.':v==='model'?'Модель прошла все восемь тестов. Посмотрите код перед использованием.':'Проверьте, что произойдёт, если пройдёт только часть проверок.';
 $('cases').replaceChildren(...tests.map((t,k)=>{let b=node('button',(t.ok?'✓ ':'× ')+t.label,k===idx?'active':'');b.onclick=()=>{idx=k;show()};return b}))
}
function render(){
 $('model').textContent=state.model;$('task').textContent=state.task;$('status').textContent=state.status;
 $('go').disabled=!state.ready||state.busy;$('retry').hidden=state.ready||state.booting;$('reset').disabled=state.busy;
 $('ai').disabled=!state.solution;
 if(state.solution&&key!==state.solution)$('version').value='model';
 if(!state.solution&&$('version').value==='model')$('version').value='original';
 key=state.solution||'';show();
 const log=$('log');log.replaceChildren();
 if(!state.log.length)log.textContent='Агент прочитает release.js и проверит предложенную правку. При ошибке модель получит результаты тестов и попробует ещё раз.';
 for(const e of state.log){
  if(e.phase==='Генерация'){log.append(node('b','Попытка '+e.attempt+' · локальная генерация'));continue}
  let d=node('details','');d.open=!!e.error;d.append(node('summary','Пройдено '+e.tests.filter(t=>t.ok).length+' / 8 · ответ модели'),node('pre',e.raw+'\n'+e.error));log.append(d)
 }
}
$('version').onchange=show;
$('save').onclick=()=>{
 const url=URL.createObjectURL(new Blob([state.solution+'\n'],{type:'text/javascript'}));
 const a=document.createElement('a');a.href=url;a.download='release.js';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000)
};
async function update(action){
 try{
  if(action){const a=await fetch('/'+action,{method:'POST',headers:{'X-Demo':'1'}});if(!a.ok)throw Error('Операция недоступна')}
  const r=await fetch('/state',{cache:'no-store'}),next=await r.json();
  if(action||JSON.stringify(state)!==JSON.stringify(next)){state=next;render()}else $('status').textContent=state.status
 }catch(e){$('status').textContent=e.message}
}
$('go').onclick=()=>{key='';$('version').value='original';$('go').disabled=true;update('run')};
$('reset').onclick=()=>{idx=0;$('version').value='original';update('reset')};
$('retry').onclick=()=>update('retry');
state={"task":"Релиз разрешён, только если запущена хотя бы одна проверка и все проверки завершились со статусом passed.","original":"function canRelease(statuses) {\r\n  return statuses.includes(\"passed\");\r\n}","reference":"function canRelease(statuses) {\r\n  return statuses.length > 0 &&\r\n    statuses.every(status => status === \"passed\");\r\n}","initial":[{"label":"Тесты упали","inputs":["passed","failed","passed"],"expected":false,"got":true,"ok":false,"error":"canRelease([\"passed\",\"failed\",\"passed\"]) expected false, got true"},{"label":"Всё прошло","inputs":["passed","passed","passed"],"expected":true,"got":true,"ok":true,"error":""},{"label":"В процессе","inputs":["passed","running","passed"],"expected":false,"got":true,"ok":false,"error":"canRelease([\"passed\",\"running\",\"passed\"]) expected false, got true"},{"label":"Нет проверок","inputs":[],"expected":false,"got":false,"ok":true,"error":""},{"label":"Одна проверка","inputs":["passed"],"expected":true,"got":true,"ok":true,"error":""},{"label":"Сборка упала","inputs":["failed","passed","passed"],"expected":false,"got":true,"ok":false,"error":"canRelease([\"failed\",\"passed\",\"passed\"]) expected false, got true"},{"label":"Пропуск","inputs":["passed","skipped","passed"],"expected":false,"got":true,"ok":false,"error":"canRelease([\"passed\",\"skipped\",\"passed\"]) expected false, got true"},{"label":"Полный сбой","inputs":["failed","failed","failed"],"expected":false,"got":false,"ok":true,"error":""}],"refTests":[{"label":"Тесты упали","inputs":["passed","failed","passed"],"expected":false,"got":false,"ok":true,"error":""},{"label":"Всё прошло","inputs":["passed","passed","passed"],"expected":true,"got":true,"ok":true,"error":""},{"label":"В процессе","inputs":["passed","running","passed"],"expected":false,"got":false,"ok":true,"error":""},{"label":"Нет проверок","inputs":[],"expected":false,"got":false,"ok":true,"error":""},{"label":"Одна проверка","inputs":["passed"],"expected":true,"got":true,"ok":true,"error":""},{"label":"Сборка упала","inputs":["failed","passed","passed"],"expected":false,"got":false,"ok":true,"error":""},{"label":"Пропуск","inputs":["passed","skipped","passed"],"expected":false,"got":false,"ok":true,"error":""},{"label":"Полный сбой","inputs":["failed","failed","failed"],"expected":false,"got":false,"ok":true,"error":""}],"log":[],"status":"Автономное сравнение · без модели"};render();for(const id of ['actions','log','heading','ai'])$(id).style.display='none';</script></html>