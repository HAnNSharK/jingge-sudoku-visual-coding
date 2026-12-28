import fs from "node:fs";
import vm from "node:vm";
import path from "node:path";
import {fileURLToPath} from "node:url";
const root=path.join(path.dirname(fileURLToPath(import.meta.url)),"..");
const markup=fs.readFileSync(path.join(root,"solution/index.html"),"utf8");
const data=JSON.parse(fs.readFileSync(path.join(root,"input/puzzles.json")));
let clock=0,focus,tick;
class El {
 constructor(tag){Object.assign(this,{tag,children:[],dataset:{},attrs:{},className:"",events:{},style:{},disabled:false,hidden:false,_text:""});}
 append(e){this.children.push(e);}
 replaceChildren(){this.children=[];this._text="";}
 get textContent(){return this._text+this.children.map(c=>c.textContent).join("");}
 set textContent(v){this.children=[];this._text=String(v);}
 set innerHTML(v){this._text=v.replace(/<.*$/,"");this.children=[];if(v.includes("<small>"))this.append(new El("small"));}
 setAttribute(k,v){this.attrs[k]=String(v);}
 getAttribute(k){return k==="class"?this.className:this.attrs[k]??null;}
 addEventListener(k,f){(this.events[k]??=[]).push(f);}
 click(){if(!this.disabled)(this.events.click??[]).forEach(f=>f({target:this}));}
 focus(){focus=this;}
 querySelector(s){return this.querySelectorAll(s)[0]??null;}
 querySelectorAll(s){let [head,tail]=s.split(" "),res=[];for(const c of this.children){if(testMatch(c,head))res.push(c);res.push(...c.querySelectorAll(head));}return tail?res.flatMap(c=>c.querySelectorAll(tail)):res;}
}
function testMatch(e,s){
 if(s.startsWith("#"))return e.attrs.id===s.slice(1);
 if(s.startsWith("."))return s.slice(1).split(".").every(c=>e.className.split(" ").includes(c));
 if(s.startsWith("[")){let m=s.match(/^\[([^=\]]+)(?:="?([^"\]]+)"?)?\]$/);if(!m)return false;let prop=m[1],v=m[2];let value=prop.startsWith("data-")?e.dataset[prop.slice(5)]:e.attrs[prop];return v===undefined?value!==undefined:String(value)===v;}
 return e.tag===s;
}
const tree=new El("html");
for(const m of markup.matchAll(/<([a-z]+)\b[^>]*\bid="([^"]+)"[^>]*>/gi)){
 let e=new El(m[1]);e.attrs.id=m[2];e.hidden=m[0].includes(" hidden");e.disabled=m[0].includes(" disabled");e.className=m[0].match(/class="([^"]+)"/)?.[1]??"";tree.append(e);
}
let track=new El("div");track.className="track";tree.append(track);
for(const d of ["easy","medium","hard"]){let e=new El("button");e.dataset.difficulty=d;tree.append(e);}
const events={}, document={querySelector:s=>tree.querySelector(s),querySelectorAll:s=>tree.querySelectorAll(s),createElement:t=>new El(t),addEventListener:(k,f)=>events[k]=f};
const ctx={document,fetch:async()=>({ok:true,json:async()=>data}),performance:{now:()=>clock},setInterval:f=>{tick=f;return 1},console};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(path.join(root,"solution/app.js"),"utf8"),ctx);
for(let i=0;i<5;i++)await new Promise(r=>setImmediate(r));
let log=[];function ok(name,condition){log.push({test:name,status:condition?"PASS":"FAIL"});console.log(condition?"PASS":"FAIL",name);if(!condition)throw Error(name);}
const $=s=>document.querySelector(s),all=s=>document.querySelectorAll(s),c=i=>$('[data-index="'+i+'"]'),num=n=>$('[data-digit="'+n+'"]'), key=(key,mods={})=>events.keydown({key,preventDefault(){},...mods}), click=s=>$(s).click(),fill=(i,n)=>{c(i).click();num(n).click()};
const p=data.puzzles[1],g=p.grid,sol=p.solution,empty=g.findIndex(v=>!v),given=g.findIndex(v=>v);
ok("81 cells and 9 rows",all(".cell").length===81&&all(".board-row").length===9);
ok("default medium puzzle",all(".cell.given").length===34&&$('[data-difficulty="medium"]').getAttribute("aria-pressed")==="true");
let orig=c(given).textContent;c(given).click();num(9).click();click("#erase");click("#notes");num(1).click();click("#notes");
ok("fixed input/erase/notes locked and no history",c(given).textContent===orig&&$("#undo").disabled);
click("#hint");ok("given hint no charge",$("#hints-left").textContent==="3");
click("#restart");click("#hint");ok("unselected hint no charge",$("#hints-left").textContent==="3");
const row=g.findIndex((v,i)=>v&&Math.floor(i/9)===Math.floor(empty/9));fill(empty,g[row]);
ok("row conflict",c(empty).className.includes("conflict")&&c(row).className.includes("conflict")&&$("#filled").textContent==="1");
key("z",{ctrlKey:true});ok("keyboard undo clears conflict",!c(empty).textContent&&!all(".cell.conflict").length);
for(const type of ["column","box"]){let pair;for(let i=0;i<81&&!pair;i++)if(!g[i]){let j=g.findIndex((v,j)=>v&&(type==="column"?i%9===j%9:Math.floor(i/27)===Math.floor(j/27)&&Math.floor(i%9/3)===Math.floor(j%9/3)&&i%9!==j%9&&Math.floor(i/9)!==Math.floor(j/9)));if(j>=0)pair=[i,j];}fill(pair[0],g[pair[1]]);ok(type+" conflict independent",c(pair[0]).className.includes("conflict")&&c(pair[1]).className.includes("conflict"));click("#undo");}
c(0).click();key("ArrowUp");key("ArrowLeft");ok("navigation clamps edge",c(0).getAttribute("aria-selected")==="true");
key("ArrowRight");ok("navigation moves focus",c(1).getAttribute("aria-selected")==="true"&&focus===c(1));
c(empty).click();key("n");key("2");key("5");ok("multiple notes uncounted",c(empty).querySelector(".candidate-grid").textContent==="25"&&$("#filled").textContent==="0");
key("2");ok("duplicate note toggled",c(empty).querySelector(".candidate-grid").textContent==="5");
key("z",{metaKey:true});ok("Cmd+Z restores note",c(empty).querySelector(".candidate-grid").textContent==="25");
key("Delete");ok("delete clears notes",!c(empty).textContent);
click("#undo");ok("undo erase restores notes",c(empty).querySelector(".candidate-grid").textContent==="25");
key("n");key(String(sol[empty]));ok("keyboard fill clears notes",c(empty).textContent===String(sol[empty])&&!c(empty).querySelector(".candidate-grid"));
click("#undo");ok("undo number restores notes",c(empty).querySelector(".candidate-grid").textContent==="25");
click("#hint");ok("hint correct plus budget",c(empty).textContent===String(sol[empty])&&c(empty).className.includes("hinted")&&$("#hints-left").textContent==="2");
click("#hint");ok("correct hint no charge",$("#hints-left").textContent==="2");
click("#undo");ok("undo hint restores notes and budget",$("#hints-left").textContent==="3"&&c(empty).querySelector(".candidate-grid").textContent==="25");
fill(empty,sol[empty]%9+1);click("#hint");ok("hint corrects wrong value",c(empty).textContent===String(sol[empty])&&$("#hints-left").textContent==="2");
for(const i of g.map((v,i)=>v?null:i).filter(i=>i!==null).slice(1,3)){c(i).click();click("#hint");}
ok("hint limit 3",$("#hint").disabled&&$("#hints-left").textContent==="0");
clock+=2700;tick();ok("timer increments",$("#timer").textContent==="00:02");
click("#restart");ok("restart clears all",$("#filled").textContent==="0"&&$("#timer").textContent==="00:00"&&$("#undo").disabled&&$("#hints-left").textContent==="3"&&all(".cell.given").length===34);
fill(empty,sol[empty]);key("Backspace");ok("backspace clears answer",!c(empty).textContent);click("#restart");
for(let i=0;i<81;i++)if(!g[i])fill(i,i===empty?sol[i]%9+1:sol[i]);
ok("full invalid grid does not win",$("#progress-text").textContent==="100%"&&$("#win").hidden&&all(".cell.conflict").length>0);
fill(empty,sol[empty]);ok("valid grid wins",!$("#win").hidden&&!all(".cell.conflict").length&&$("#hint").disabled&&num(1).disabled);
let old=$("#timer").textContent;clock+=5000;tick();ok("winning timer frozen",$("#timer").textContent===old);
click("#win-restart");ok("win restart",$("#win").hidden&&$("#filled").textContent==="0");
for(const p of data.puzzles){click('[data-difficulty="'+p.id+'"]');ok("switch "+p.id,all(".cell.given").length===p.clues&&$("#total").textContent===String(81-p.clues)&&p.grid.every((v,i)=>!v||c(i).textContent===String(v)));for(let i=0;i<81;i++)if(!p.grid[i])fill(i,p.solution[i]);ok("finish "+p.id,!$("#win").hidden&&$("#progress-text").textContent==="100%");}
const out={method:"Production JavaScript executed in isolated Node DOM event harness; not browser paint or touch evidence.",total:log.length,passed:log.filter(r=>r.status==="PASS").length,tests:log};
fs.writeFileSync(path.join(root,"evidence/logic-results.json"),JSON.stringify(out,null,2)+"\n");console.log(log.length+"/"+log.length+" PASS");
