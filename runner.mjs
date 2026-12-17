import vm from 'node:vm';
import {readFileSync} from 'node:fs';

// Each execution gets fresh inputs. No Node functions are injected.
const {code,cases}=JSON.parse(readFileSync(0,'utf8'));
const out=cases.map((statuses)=>{
  const input=JSON.stringify(statuses);
  const value=vm.runInNewContext(
    '"use strict";\n'+code+'\n;(()=>{const a='+input+
    ';return canRelease(Object.freeze(a))})()',Object.create(null),
    {timeout:250,contextCodeGeneration:{strings:false,wasm:false},microtaskMode:'afterEvaluate'});
  if(typeof value!=='boolean') throw Error('Return a boolean');
  return value;
});
process.stdout.write(JSON.stringify(out));
