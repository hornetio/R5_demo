import assert from 'node:assert/strict';
import {original,reference,agent,check,extract,run} from './core.mjs';
assert.equal(check(original).filter(t=>t.ok).length,4);
assert.ok(check(reference).every(t=>t.ok));
assert.equal(extract('Answer:\n'+reference+'\nDone'),reference);
let events=[];
assert.equal(await agent(async(m,i)=>{
  if(i===2)assert.match(m.at(-1).content,/Tests failed/);
  return i===1?original:reference;
},e=>events.push(e)),reference);
assert.equal(events.length,4);
assert.equal(await agent(async()=> 'No code',()=>{}),null);
assert.throws(()=>run('function canRelease(){while(true){}}',[[]]));
console.log('OK: original, reference, retry, invalid output, timeout');
