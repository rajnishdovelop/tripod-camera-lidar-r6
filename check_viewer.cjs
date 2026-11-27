// Offline JavaScript/control smoke test, NOT a browser/GPU rendering test.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const dir=__dirname,html=fs.readFileSync(path.join(dir,'index.html'),'utf8');
const code=html.match(/<script>([\s\S]*)<\/script>/)[1];
let elements=new Map(),groups=[],angles=['iso','front','side','top'],panels=['design','files','assembly','hardware','verification','sources'];
function element(id,dataset={}){return{id,dataset,style:{},checked:false,value:0,textContent:'',_html:'',classList:{toggle(){}},set innerHTML(v){this._html=v;if(id==='visibility')groups=[...v.matchAll(/data-group="([^"]+)"/g)].map(m=>{let e=element(m[1],{group:m[1]});e.checked=m[1]!=='Cable clearance';return e})},get innerHTML(){return this._html},addEventListener(type,fn){this['event_'+type]=fn},setPointerCapture(){}}}
const gl=new Proxy({COMPILE_STATUS:1,LINK_STATUS:2,createShader:()=>({}),createProgram:()=>({}),createBuffer:()=>({}),getShaderParameter:()=>true,getProgramParameter:()=>true,getAttribLocation:()=>0,getUniformLocation:()=>0,getError:()=>0,uniformMatrix4fv(loc,tr,m){assert(m.every(Number.isFinite),'View matrix must stay finite')}},{get(t,k){return k in t?t[k]:(()=>{})}});
const canvas=element('view');Object.assign(canvas,{clientWidth:1000,clientHeight:590,width:0,height:0,getContext:()=>gl});elements.set('view',canvas);
let angleElements=angles.map(a=>element(a,{angle:a})),tabElements=panels.map(p=>element(p,{panel:p})),panelElements=panels.map(p=>element(p));
let document={getElementById(id){if(!elements.has(id))elements.set(id,element(id));return elements.get(id)},querySelectorAll(sel){return({'[data-group]':groups,'[data-angle]':angleElements,'[data-panel]':tabElements,'.panel':panelElements})[sel]||[]}};
const context={document,window:{addEventListener(){}},devicePixelRatio:1,atob:s=>Buffer.from(s,'base64').toString('binary'),Uint8Array,Uint32Array,Float32Array,Math,console};
vm.runInNewContext(code,context,{filename:'START_HERE.html',timeout:15000});
let state=()=>context.window.viewerState();assert(state().triangleCount>1000);assert.equal(state().explode,0);
elements.get('exploded').onclick();assert.equal(state().explode,1);
elements.get('internals').onclick();assert.equal(state().visible.Hood,false);assert.equal(state().explode,0);
assert.equal(state().visible['Full base'],true,'Removing the single hood must leave the full base installed');
elements.get('assembled').onclick();assert.equal(state().visible.Hood,true);
elements.get('explode').oninput({target:{value:50}});assert.equal(state().explode,.5);
for(const e of angleElements)e.onclick();
elements.get('fov').onchange({target:{checked:true}});
for(const e of groups){e.checked=!e.checked;e.onchange()}
for(const e of tabElements)e.onclick();
canvas.onpointerdown({clientX:100,clientY:100,pointerId:1});canvas.onpointermove({clientX:140,clientY:120,shiftKey:false});canvas.onpointermove({clientX:160,clientY:130,shiftKey:true});canvas.onpointerup();
canvas.event_wheel({preventDefault(){},deltaY:-200});
elements.get('reset').onclick();assert.equal(state().explode,0);assert.equal(state().visible.Hood,true);
let missing=[];for(const m of html.matchAll(/href="([^"]+)"/g)){const href=m[1];if(!/^https?:/.test(href)&&!href.includes('${')&&!fs.existsSync(path.join(dir,href)))missing.push(href)}
assert.deepEqual(missing,[],'Every local download/reference link must exist');
const results={javascript_smoke_test:'PASS',controls_tested:['assembled','exploded','single cover removal preserves full base','explode slider','3D / front / side / top','FOV toggle','visibility toggles','tabs','orbit','pan','zoom','reset'],local_links:'PASS',rendering:'Browser/GPU rendering not tested. Static previews independently rendered from the CAD mesh with a software depth buffer.',triangles:state().triangleCount};
fs.writeFileSync(path.join(dir,'data/viewer_checks.json'),JSON.stringify(results,null,2));console.log(JSON.stringify(results,null,2));
