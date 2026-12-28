"use strict";
const $ = s => document.querySelector(s);
const all = s => [...document.querySelectorAll(s)];
const board = $("#board");
let puzzles = [], current, values = [], notes = [], hinted = [], selected = -1, noteMode = false, history = [], hintsLeft = 3, done = false, started = 0, elapsed = 0, timer = null;
const fmt = sec => String(Math.floor(sec / 60)).padStart(2, "0") + ":" + String(sec % 60).padStart(2, "0");
const box = i => Math.floor(i / 27) * 3 + Math.floor(i % 9 / 3);
const peers = (a, b) => a !== b && (Math.floor(a / 9) === Math.floor(b / 9) || a % 9 === b % 9 || box(a) === box(b));
const isGiven = i => current.grid[i] !== 0;
const ready = () => Boolean(current);
const tick = () => {
  if (ready() && !done) elapsed = Math.max(0, Math.floor((performance.now() - started) / 1000));
  $("#timer").textContent = fmt(elapsed);
};
function message(text, type = "") { $("#status").textContent = text; $("#status").className = "status-msg" + (type ? " " + type : ""); }
function snapshot() { history.push({values:[...values],notes:notes.map(n=>[...n]),hinted:[...hinted],hintsLeft,selected}); }
function start(id = "medium") {
  current = puzzles.find(p => p.id === id) || puzzles[0];
  values = [...current.grid]; notes = Array.from({length:81}, () => []); hinted = Array(81).fill(false);
  selected = -1; noteMode = false; history = []; hintsLeft = 3; done = false; elapsed = 0; started = performance.now();
  $("#win").hidden = true;
  all("[data-difficulty]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.difficulty === current.id)));
  $("#puzzle-badge").textContent = current.name + " · " + current.clues + " given";
  $("#total").textContent = String(81-current.clues);
  board.setAttribute("aria-busy","false");
  message("Select an empty cell to start."); render(); tick();
}
function setup() {
  for(let r=0;r<9;r++){
    const row=document.createElement("div");row.className="board-row";row.setAttribute("role","row");
    for(let c=0;c<9;c++){
      const i=r*9+c, cell=document.createElement("button");
      cell.type="button";cell.className="cell";cell.dataset.index=String(i);cell.setAttribute("role","gridcell");cell.setAttribute("aria-rowindex",String(r+1));cell.setAttribute("aria-colindex",String(c+1));cell.tabIndex=i===0?0:-1;
      cell.addEventListener("click",()=>choose(i,true));row.append(cell);
    }
    board.append(row);
  }
  for(let n=1;n<=9;n++) {
    const key=document.createElement("button");key.className="numkey";key.type="button";key.dataset.digit=String(n);key.innerHTML=n+"<small></small>";key.addEventListener("click",()=>enter(n));$("#keypad").append(key);
  }
  all("[data-difficulty]").forEach(b=>b.addEventListener("click",()=>ready()&&start(b.dataset.difficulty!==current.id?b.dataset.difficulty:current.id)));
  $("#notes").addEventListener("click",toggleNotes);$("#undo").addEventListener("click",undo);$("#erase").addEventListener("click",erase);$("#hint").addEventListener("click",hint);
  $("#restart").addEventListener("click",()=>ready()&&start(current.id));$("#win-restart").addEventListener("click",()=>ready()&&start(current.id));
}
function choose(i,focus) {
  if(!ready())return;
  selected=i;
  render();
  if(focus) board.querySelector('[data-index="'+i+'"]').focus({preventScroll:true});
}
function isConflict(i) { return values[i] !== 0 && values.some((n,j)=>n!==0&&n===values[i]&&peers(i,j)); }
function anyConflicts(){return values.some((_,i)=>isConflict(i));}
function render() {
  if(!ready())return;
  const focusIndex = selected >= 0 ? selected : 0;
  all(".cell").forEach((cell,i)=>{
    const v=values[i],given=isGiven(i),hasConflict=isConflict(i),ns=notes[i];
    cell.className=["cell",given?"given":"",selected===i?"selected":"",selected>=0&&peers(selected,i)?"peer":"",selected>=0&&values[selected]&&values[selected]===v?"same":"",hinted[i]?"hinted":"",hasConflict?"conflict":""].filter(Boolean).join(" ");
    cell.tabIndex=i===focusIndex?0:-1;cell.setAttribute("aria-selected",String(i===selected));cell.setAttribute("aria-readonly",String(given||done));
    cell.setAttribute("aria-label","Row "+(Math.floor(i/9)+1)+", column "+(i%9+1)+", "+(v?String(v)+(given?", given":hinted[i]?", hint":""):ns.length?"Notes "+ns.join(", "):"empty")+(hasConflict?", conflict":""));
    cell.replaceChildren();
    if(v) cell.textContent=String(v);
    else if(ns.length){
      const span=document.createElement("span");span.className="candidate-grid";span.setAttribute("aria-hidden","true");
      for(let n=1;n<=9;n++){const slot=document.createElement("span");slot.textContent=ns.includes(n)?n:"";span.append(slot);}cell.append(span);
    }
  });
  const count=values.filter((v,i)=>v&&!isGiven(i)).length;
  const percent=Math.round(100*count/(81-current.clues));
  $("#filled").textContent=String(count);$("#progress-text").textContent=percent+"%";$("#progress-bar").style.width=percent+"%";$(".track").setAttribute("aria-valuenow",String(percent));
  $("#undo").disabled=history.length===0 || done;$("#erase").disabled=done;$("#hint").disabled=hintsLeft===0 || done;$("#notes").disabled=done;
  $("#notes").setAttribute("aria-pressed",String(noteMode));$("#notes-label").textContent=noteMode?"On":"Off";$("#hints-left").textContent=String(hintsLeft);
  all(".numkey").forEach(b=>{const n=Number(b.dataset.digit);b.querySelector("small").textContent=Math.max(0,9-values.filter(v=>v===n).length); b.disabled=done;});
}
function finishCheck() {
  if(values.every(n=>n!==0)&&!anyConflicts()){
    tick();done=true;$("#win-detail").textContent="Time "+fmt(elapsed)+" · "+current.name+" · Hints used: "+(3-hintsLeft);
    $("#win").hidden=false;message("All correct. Puzzle complete!","success");render();return;
  }
  if(anyConflicts())message("Duplicate digits found. Check the highlighted cells.","warning");
  else message("Keep going at your own pace.");
}
function editGuard() {
  if(!ready()||done)return false;
  if(selected<0){message("Select an empty cell first.");return false;}
  if(isGiven(selected)){message("This is a given digit and cannot be changed.");return false;}return true;
}
function enter(n) {
  if(!editGuard())return;
  if(noteMode){
    if(values[selected]){message("Erase your answer before adding notes.");return;}
    snapshot();
    const ns=notes[selected];notes[selected]=ns.includes(n)?ns.filter(v=>v!==n):[...ns,n].sort((a,b)=>a-b);
    message(notes[selected].length?"Note added.":"Note removed.");render();return;
  }
  if(values[selected]===n)return;
  snapshot();values[selected]=n;notes[selected]=[];hinted[selected]=false;
  render();finishCheck();
}
function erase(){
  if(!editGuard())return;
  if(values[selected]===0&&notes[selected].length===0)return;
  snapshot();values[selected]=0;notes[selected]=[];hinted[selected]=false;render();finishCheck();
}
function undo(){
  if(!ready()||done||!history.length)return;
  let state=history.pop();values=state.values;notes=state.notes;hinted=state.hinted;hintsLeft=state.hintsLeft;selected=state.selected;
  render();if(anyConflicts())message("Last move undone. Conflicts remain.","warning");else message("Last move undone.");
}
function toggleNotes(){
  if(!ready()||done)return;
  noteMode=!noteMode;message(noteMode?"Notes on: digits become small candidates.":"Notes off: enter digits as answers.");render();
}
function hint(){
  if(!editGuard()||hintsLeft===0)return;
  if(values[selected]===current.solution[selected]){message("This cell is already correct. Choose another cell.");return;}
  snapshot();values[selected]=current.solution[selected];notes[selected]=[];hinted[selected]=true;hintsLeft--;
  render();finishCheck();if(!done&&!anyConflicts())message("Hint used. "+hintsLeft+" remaining.");
}
document.addEventListener("keydown",e=>{
  if(!ready()||e.altKey)return;
  const key=e.key.toLowerCase();
  if((e.ctrlKey||e.metaKey)&&key==="z"){e.preventDefault();undo();return;}
  if(e.ctrlKey||e.metaKey)return;
  if(/^[1-9]$/.test(key)){e.preventDefault();enter(+key);}
  else if(key==="backspace"||key==="delete"){e.preventDefault();erase();}
  else if(key==="n"){e.preventDefault();toggleNotes();}
  else if(["arrowup","arrowdown","arrowleft","arrowright"].includes(key)){
    e.preventDefault();let i=selected<0?0:selected;let r=Math.floor(i/9), c=i%9;
    if(key==="arrowup")r=Math.max(0,r-1);if(key==="arrowdown")r=Math.min(8,r+1);if(key==="arrowleft")c=Math.max(0,c-1);if(key==="arrowright")c=Math.min(8,c+1);
    choose(r*9+c,true);
  }
});
setup();board.setAttribute("aria-busy","true");
fetch("../input/puzzles.json?v=english-1", {cache:"no-store"}).then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(data=>{
  if(!Array.isArray(data.puzzles)||data.puzzles.length!==3)throw Error("Invalid puzzle data");
  puzzles=data.puzzles;start();timer=setInterval(tick,250);
}).catch(()=>{board.setAttribute("aria-busy","false");message("Puzzle data could not load. See the README for local HTTP setup.","warning");});
