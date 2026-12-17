import {spawnSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
export const read=name=>readFileSync(new URL(name,import.meta.url),'utf8').trim();
export const original=read('release.js'), reference=read('reference.js');
const runner=fileURLToPath(new URL('runner.mjs',import.meta.url));
export function run(code,cases){
  const p=spawnSync(process.execPath,['--permission','--allow-fs-read='+runner,'--max-old-space-size=48',runner],
    {input:JSON.stringify({code,cases}),encoding:'utf8',timeout:3000,maxBuffer:16384,env:{},windowsHide:true});
  if(p.status!==0) throw Error(p.error?.message||p.stderr.split('\n').find(x=>x.includes('Error:'))||'Execution failed');
  return JSON.parse(p.stdout);
}
export const suite=[
  ['Тесты упали', ['passed','failed','passed'],false],
  ['Всё прошло', ['passed','passed','passed'],true],
  ['В процессе', ['passed','running','passed'],false],
  ['Нет проверок', [],false],
  ['Одна проверка', ['passed'],true],
  ['Сборка упала', ['failed','passed','passed'],false],
  ['Пропуск', ['passed','skipped','passed'],false],
  ['Полный сбой', ['failed','failed','failed'],false]
];
export function check(code){
  let result;
  try{result=run(code,suite.map(t=>t[1]))}
  catch(e){return suite.map(([label,inputs,expected])=>({label,inputs,expected,ok:false,error:e.message.slice(0,160)}))}
  return suite.map(([label,inputs,expected],i)=>{
    const got=result[i],ok=got===expected;
    return {label,inputs,expected,got,ok,error:ok?'':'canRelease('+JSON.stringify(inputs)+') expected '+expected+', got '+got};
  });
}
export function extract(s){
  const match=s.match(/function\s+canRelease\s*\(/);
  if(!match) throw Error('Write a JavaScript function declaration named canRelease.');
  const start=match.index;
  let level=0;
  for(let i=start;i<s.length;i++){
    if(s[i]==='{')level++;
    if(s[i]==='}' && --level===0) return s.slice(start,i+1);
  }
  throw Error('Incomplete function, include closing brace.');
}
export const task='Релиз разрешён, только если запущена хотя бы одна проверка и все проверки завершились со статусом passed.';
export async function agent(chat,notify){
  const messages=[{role:'system',content:'You fix a single JavaScript function. Return ONLY the full corrected JavaScript function declaration, no markdown, no explanation.'},
    {role:'user',content:'Issue: '+task+'\nFix this code:\n'+original+'\nKeep function canRelease(statuses). The input is an array of status strings. Return true only for a non-empty array where every element equals "passed". Otherwise return false, including for an empty array. Do not mutate the input.'}];
  for(let attempt=1;attempt<=2;attempt++){
    notify({phase:'Генерация',attempt});
    const answer=await chat(messages,attempt);
    let code='',tests=[],error='';
    try{
      code=extract(answer);
      tests=check(code);
      error=[...new Set(tests.filter(t=>!t.ok).map(t=>t.error))].slice(0,4).join('; ');
    }catch(e){error=e.message}
    notify({phase:'Проверка',attempt,code,tests,error,raw:answer});
    if(!error)return code;
    messages.push({role:'assistant',content:answer},{role:'user',content:'Tests failed: '+error+'\nFix the errors. Return only the complete function canRelease.'});
  }
  return null;
}
