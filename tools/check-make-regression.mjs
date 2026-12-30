// SPDX-License-Identifier: Apache-2.0
// Actual make.html functions, extracted as in check-make.mjs. No browser or release fixture required.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { readZip, writeZip, crc32, inflate } from '../docs/zip.js';
import { patchName } from '../docs/apkmix.js';

const html = fs.readFileSync(new URL('../docs/make.html', import.meta.url), 'utf8');
function section(a, b) {
  const start=html.indexOf(a), end=html.indexOf(b,start+1);
  assert(start>=0 && end>start, a); return html.slice(start,end);
}
const pick = {bubble:'bubble-old',bg:'bg-old',send:null,recv:null};
const code=section('function idOf(', '// --- 미리보기');
const { mix } = new Function('pick','readZip','writeZip','crc32','inflate','BG_NAMES','find',
  code+'\nreturn {mix};')(pick,readZip,writeZip,crc32,inflate,[],()=>null);
const enc=new TextEncoder(), dec=new TextDecoder();
const css=enc.encode("Theme {\n  -kakaotalk-theme-name: '원래';\n  -kakaotalk-theme-id: 'old';\n}");
const bub=new Map([['KakaoTalkTheme.css',{method:0,crc:crc32(css),csize:css.length,usize:css.length,data:css}]]);
for(const name of ['A$&B','Price $1','Rock & Roll','한글 🌟']) {
  const frozen={...pick};
  const pending=mix(bub,new Map(),name,frozen);
  pick.bubble='bubble-new'; // id must use snapshot even after awaiting inflate
  const ret=await pending;
  const back=dec.decode(await inflate(readZip(ret.buffer).get('KakaoTalkTheme.css')));
  assert(back.includes("-kakaotalk-theme-name: '"+name+"';"),back);
  assert(back.includes("custom_"+frozen.bubble.replace(/-/g,'_')+"__bg_old"),back);
  pick.bubble='bubble-old';
}
const funcs=section('function cleanName(', '// --- 고르는 시트');
const names = (android,value) => new Function('$','android','autoName',funcs+'\nreturn {name:nameOf(),file:fileName()};')(
  ()=>({value}),android,()=> '자동 이름');
assert.equal(names(false,"O'Brien / \\ :*? \"<>|").name,'OBrien');
assert.equal(names(false,'A$&B').file,'A$&B (custom).ktheme');
assert.equal(names(false,' ').name,'자동 이름');
const long=names(true,'가'.repeat(21)+'🌟');
assert(enc.encode(long.name).length<=64);
assert(!long.name.includes('\uFFFD'));
assert.equal(long.file,long.name+' (custom).apk');
const filler='~'.repeat(64);
const arsc=new Uint8Array(67);arsc.set(enc.encode(filler),2);
patchName(arsc,filler,'🌟테마');
const text=dec.decode(arsc.slice(2,66));
assert.equal(arsc[0],text.length,'UTF-16 length field must include surrogate pair');
assert.equal(arsc[1],64);
assert(text.startsWith('🌟테마'));

// Controlled asynchronous refresh and input debounce. A slow obsolete render may not publish or repack.
const state={ bg:'bg-old',bubble:'bubble-old',send:null,recv:null };
const nodes = {go:{disabled:false},msg:{},load:{style:{}},name:{value:'처음',addEventListener(_,fn){this.input=fn;}}};
const jobs=[], renders=[], builds=[];
const deferred=()=>{let resolve;const promise=new Promise(r=>resolve=r);return{resolve,promise};};
let scheduled=null;
const f=section('var file = null;', '// 고른 것에서 이름을 짓는다.');
const listener=section("  $('name').addEventListener('input'", "  $('go').addEventListener");
const harness = new Function('pick','$','DB','load','render','mix','nameOf','fileName','setTimeout','clearTimeout',
  'paintPicks','paintName','inApp','android','buildApk','canShare','File',
  "var token=0,autoNaming=false;\n"+f+listener+"\nreturn {refresh, file:()=>file, token:()=>token};")(
    state,(id)=>nodes[id],[1],slug=>{const d=deferred();jobs.push({slug,...d});return d.promise;},
    (b,g,s,my)=>{const d=deferred();renders.push({b,g,s,my,...d});return d.promise;},
    (b,g,name,s)=>{builds.push({b,g,name,s});return Promise.resolve(new Uint8Array([1]));},
    ()=>nodes.name.value,name=>name+' (custom).ktheme',fn=>{scheduled=fn;return 1;},
    ()=>{scheduled=null;},()=>{},()=>{},false,false,()=>{},false,File);
const tick=()=>new Promise(r=>setImmediate(r));
harness.refresh();jobs[0].resolve('B-old');jobs[1].resolve('G-old');await tick();
assert.equal(renders.length,1);
state.bubble='bubble-new';nodes.name.value='새 테마';nodes.name.input.call(nodes.name);
assert.equal(nodes.go.disabled,true);assert.equal(harness.file(),null);
const next=scheduled;assert(next);next();
jobs[2].resolve('B-new');jobs[3].resolve('G-new');await tick();
renders[1].resolve(true);await tick();
assert.equal(harness.file().name,'새 테마 (custom).ktheme');assert.equal(nodes.go.disabled,false);
renders[0].resolve(true);await tick();
assert.equal(builds.length,1);assert.equal(builds[0].s.bubble,'bubble-new');assert.equal(harness.file().name,'새 테마 (custom).ktheme');
nodes.name.value='바뀜';nodes.name.input.call(nodes.name);
assert.equal(harness.file(),null);assert.equal(nodes.go.disabled,true);

// Actual render() rejects stale token before touching DOM and releases orphan background URL.
const renderCode=section('function render(bub, bg, selection, my)', 'var _scale = 1');
let revoked=null, touched=false;
const render = new Function('inflate','png','URL','$','token',renderCode+'\nreturn render;')(
  ()=>Promise.resolve(enc.encode('')),()=>Promise.resolve({src:'blob:stale'}),
  {revokeObjectURL(u){revoked=u;}},()=>{touched=true;throw new Error('stale DOM write');},2);
assert.equal(await render(bub,new Map(),pick,1),false);assert.equal(revoked,'blob:stale');assert.equal(touched,false);
console.log('이름·비동기 갱신·UTF-16 회귀 검사 통과');
