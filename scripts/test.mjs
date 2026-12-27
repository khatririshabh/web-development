import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import service from '../worker/index.js';
const {example}=JSON.parse(readFileSync(new URL('../python/backend/schema.json',import.meta.url)));
const app={...example,first_interaction:'Mobile App',time_spent_on_website:70,profile_completed:'Medium',last_activity:'Email Activity'};
async function send(row,status){
 const req=new Request('https://localhost/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(row)});
 const res=await service.fetch(req);assert.equal(res.status,status);
 return res.json();
}
assert.deepEqual(await send(example,200),{status:1,score:0.978163,outside_training_range:[]});
assert.deepEqual(await send(app,200),{status:0,score:0.005732,outside_training_range:[]});
for(const bad of [{...example,age:-1},{...example,age:'31'},{...example,website_visits:0},{...example,referral:'Other'},{...app,status:1},{...app,age:undefined}]) await send(bad,400);
assert.deepEqual((await send({...example,age:85},200)).outside_training_range,['age']);
const form=await service.fetch(new Request('https://localhost/'));
assert.equal(form.status,200);
const source=await form.text();
new Function(source.split('<script>')[1].split('</script>')[0]);
assert.equal((await (await service.fetch(new Request('https://localhost/health'))).json()).trees,120);
console.log('Both sample scores, validation, out-of-range handling, page script and model readiness passed.');
assert(!source.includes('id="reset"') && source.includes('id="reset-sample"'));
