const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const scripts = path.join(__dirname, '../scripts');
const runtime = fs.readFileSync(path.join(scripts, 'sprite_review.js'), 'utf8');
const context = vm.createContext({});
vm.runInContext(runtime, context);
const frames = [{ms:180},{ms:60},{ms:140}];
for (const [time, expected] of [[0,0],[179,0],[180,1],[239,1],[240,2],[379,2],[380,2],[900,2]]) {
  assert.equal(context.spriteFrameAt(frames,time,false), expected, 'one-shot at '+time);
}
assert.equal(context.spriteFrameAt(frames,380,true),0);
assert.equal(context.spriteFrameAt(frames,560,true),1);
// Exercise actual inline player with an in-memory DOM; this is not browser visual verification.
const elements = new Map();
const draws = [];
const ctx = {clearRect(){},drawImage(...args){draws.push(args.slice(1));},fillRect(){},beginPath(){},moveTo(){},lineTo(){},stroke(){}};
const get = id => {if(!elements.has(id))elements.set(id,{style:{},value:id==='speed'?'1':'0',checked:false,getContext:()=>ctx});return elements.get(id);};
let tick, visibility;
const payload = {title:'test',canvas:[64,64],pivot:[32,54],loop:false,frames:[
 {rect:[0,0,64,64],ms:180,label:'anticipation'}, {rect:[64,0,64,64],ms:60,label:'strike'},
 {rect:[128,0,64,64],ms:140,label:'recovery'}],total_ms:380,source_name:'test.png',source_size:[192,64],cell_size:[64,64],native_size:true,image:'fixture'};
const html = fs.readFileSync(path.join(scripts, 'sprite_review.html'),'utf8');
const inline = html.split('<script>')[1].split('</script>')[0].replace('/* REVIEW_RUNTIME */',runtime).replace('/* REVIEW_DATA */',JSON.stringify(payload));
vm.runInNewContext(inline,{document:{getElementById:get,addEventListener:(name,fn)=>visibility=fn},Image:class {complete=true;naturalWidth=192;},requestAnimationFrame:fn=>tick=fn});
get('play').onclick();tick(0);tick(180);
assert.equal(get('scrub').value,1);
assert.deepEqual(draws.at(-1),[64,0,64,64,0,0,64,64]);
tick(380);assert.equal(get('scrub').value,2);assert.equal(get('play').textContent,'재생');
get('play').onclick();tick(400);tick(401);assert.equal(get('scrub').value,0);
get('next').onclick();assert.equal(get('scrub').value,1);
get('scrub').value='2';get('scrub').oninput();assert.equal(get('scrub').value,2);
get('reset').onclick();assert.equal(get('scrub').value,0);
get('play').onclick();tick(500);visibility();tick(5000);assert.equal(get('scrub').value,0);
console.log('PASS: unequal exposure boundaries, loop, one-shot, restart, source rectangles, step, scrub, hidden-tab clock');
