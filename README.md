import {check,original,reference,task,read} from './core.mjs';
import {writeFileSync} from 'node:fs';
const data={task,original,reference,initial:check(original),refTests:check(reference),log:[],status:'Автономное сравнение · без модели'};
const html=read('index.html').split('/* BOOT */')[0]+
"state="+JSON.stringify(data)+";render();for(const id of ['actions','log','heading','ai'])$(id).style.display='none';</script></html>";
writeFileSync('offline-example.html',html);
