"use strict";
const el = id => document.getElementById(id);
const data = JSON.parse(el("data").textContent);
const names = {
  A:"AI edits", C:"Optimizer", G:"Starter", P:"PICT · prioritized", D:"AI drafts",
  R:"Reversed edits", "claude.edit":"Claude edits", "codex.edit":"Codex edits",
  "claude.draft":"Claude drafts", "codex.draft":"Codex drafts",
  relation:"Relation heuristic", c12:"Optimizer · 12", c16:"Optimizer · 16",
  c24:"Optimizer · 24", c32:"Optimizer · 32", full:"PICT · full"
};
const groups = {both:"Both", a:"First only", b:"Second only", neither:"Neither"};
const methods = {A:"AI edits", C:"Optimizer", G:"Starter", P:"PICT · prioritized", D:"AI drafts"};
const num = n => n.toLocaleString("en-US");
const subset = p => el("subset").value === "all" ||
  (el("subset").value === "high" ? p.impact === "high" : p.strict);
const items = (p, key) => key.startsWith("c") && /^c\d+$/.test(key)
  ? p.pairLists.extended.slice(0, Number(key.slice(1))) : p.pairLists[key];
function changed(p, i) { return p.points[i][1] !== p.points[i][2]; }
function hits(p, key) { return items(p, key).filter(i => changed(p, i)).length; }
function part(first, second) { return first ? (second ? "both" : "a") : (second ? "b" : "neither"); }
function node(tag, text, cls) {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
function choices(id, options, key) {
  const select = el(id);
  for (const [value, label] of Object.entries(options)) select.add(new Option(label, value));
  select.value = key;
}
function button(cls, handler) {
  const b = node("button", undefined, cls);
  b.type = "button";
  b.addEventListener("click", handler);
  return b;
}
function render() {
  const left = el("left").value, right = el("right").value;
  const rows = data.projects.filter(subset);
  const total = rows.length;
  const count = {both:0,a:0,b:0,neither:0};
  const tiles = el("tiles");
  tiles.replaceChildren();
  let firstSize=0, secondSize=0;
  for (const p of rows) {
    const first = hits(p,left), second = hits(p,right);
    const g = part(first, second);
    count[g]++;
    firstSize += items(p,left).length;
    secondSize += items(p,right).length;
    if (el("only").checked && (g === "both" || g === "neither")) continue;
    const tile = button("tile " + g, () => inspect(p, left, right));
    tile.id = "tile-" + p.id;
    tile.append(node("span",p.id + "  /  " + (p.impact==="high"?"Higher":"Standard"),"meta"),
      node("strong",p.project), node("span",groups[g] + "  ↗","outcome"));
    tile.setAttribute("aria-haspopup","dialog");
    tile.setAttribute("aria-description","Inspect tests for this project.");
    tiles.append(tile);
  }
  const diff = count.a - count.b;
  const primary = left === "A" && right === "C" && el("subset").value === "all";
  const display = tiles.childElementCount;
  el("status").textContent = names[left] + " " + (count.a+count.both) + "/" + total + "  ·  " +
    names[right] + " " + (count.b+count.both) + "/" + total + "  ·  Net " + (diff>0?"+":"") + diff +
    ". Showing " + display + " of " + total + " projects.";
  el("caveat").textContent = (primary ? "Registered primary comparison. " : "Descriptive comparison. ") +
    num(firstSize) + " checks vs " + num(secondSize) + ". " +
    (firstSize !== secondSize ? "Unequal test counts. " : "") +
    "The totals include ties even when hidden.";
  el("key").replaceChildren();
  for (const [code, title] of Object.entries(groups)) {
    const key = node("li");
    key.append(node("i",undefined,code), node("span",title + " " + count[code]));
    el("key").append(key);
  }
  if (!display) {
    const none = node("p","No differences in the selected group. Clear the checkbox to see every project.");
    none.style.gridColumn="1/-1";
    tiles.append(none);
  }
}
function choose(right) {
  el("left").value="A";
  el("right").value=right;
  el("subset").value="all";
  el("only").checked=false;
  render();
}
function volume() {
  for (const [key,title] of [["C","8"],["c12","12"],["c16","16"],["c24","24"],["c32","32"],["full","PICT*"]]) {
    const n = data.projects.filter(p=>hits(p,key)).length;
    const total = data.projects.length;
    const b = button("bar",()=>{
      choose(key);
      el("right").focus();
    });
    const bar = node("span",undefined,"track"), fill = node("i");
    fill.style.inlineSize = (n/total*100)+"%";
    bar.append(fill);
    b.id="bar-"+key;
    b.setAttribute("aria-description","Compare AI edits to " + names[key] + " which caught " + n + " of " + total);
    b.append(node("span",title),bar,node("span",n+"/"+total));
    el("bars").append(b);
  }
  el("bars").append(node("p","* Full PICT varied from 18 to 38 checks per project.","small"));
}
function table(block, title, headers, rows) {
  const holder=node("div",undefined,"scroller");
  holder.setAttribute("role","region");
  holder.setAttribute("aria-label",title);
  holder.tabIndex=0;
  const sheet=node("table");
  const head=sheet.createTHead().insertRow();
  sheet.createCaption().textContent=title;
  for (const label of headers) {
    const th=node("th",label);
    th.scope="col";
    head.append(th);
  }
  const body=sheet.createTBody();
  for (const {cells,cls} of rows) {
    const row=body.insertRow();
    if (cls) row.className=cls;
    cells.forEach((item,i)=>{
      const c=node(i?"td":"th");
      if (!i) c.scope="row";
      if (item instanceof Node) c.append(item);
      else c.textContent=item;
      row.append(c);
    });
  }
  holder.append(sheet);
  block.append(holder);
}
function values(p,x) {
  return x.map((index,j)=>p.fields[j].name+"="+JSON.stringify(p.fields[j].values[index])).join(", ");
}
function displayLabel(p, key) {
  return names[key] + (["A","D","R"].includes(key) ? " · " + (p.primary==="claude"?"Claude":"Codex") : "");
}
function inspect(p, left, right) {
  el("case-id").textContent=p.id+"  /  "+(p.impact==="high"?"Higher":"Standard")+" impact";
  el("name").textContent=p.project;
  el("task").textContent=p.title;
  el("rule").textContent=p.rule;
  const loss=p.id==="t02" && left==="A" && right==="C";
  el("meaning").textContent = (loss
    ? "Slot 8 is the lost check. With CS booked, cancelling A and then C leaves the staff hold. The new input has a correct expectation but both versions agree on it. " : "") +
    p.reason + " The fix changes " + p.changed + " of " + num(p.count) + " allowed inputs.";
  el("lost-pair").replaceChildren();
  if (loss) {
    for (const [method,title] of [["C","Original · hit"],["A","Replacement · miss"]]) {
      const [vector,oldValue,newValue]=p.points[items(p,method)[7]];
      const box=node("div");
      box.append(node("strong",title),node("code",values(p,vector)),
        node("span","Old → fixed   "+oldValue+" → "+newValue));
      el("lost-pair").append(box);
    }
  }
  const [input,old,now]=p.points[p.witness];
  el("witness").replaceChildren(node("strong","One verified example. "),
    node("code",values(p,input)), " gave ",node("code",JSON.stringify(old)),
    " before and ",node("code",JSON.stringify(now))," after the fix.");
  const block=el("suites");
  block.replaceChildren();
  block.append(node("p","Every displayed expectation matched the repaired version. Quotation marks preserve spaces. Each hit exposed the old defect in three runs."));
  for (const [side,key] of [["First",left],["Second",right]]) {
    const list=items(p,key);
    const count=hits(p,key);
    const title=side+" · "+displayLabel(p,key)+" · "+count+" of "+list.length+" checks hit";
    const rows=list.map((i,j)=>{
      const [x,before,after]=p.points[i];
      const hit=changed(p,i);
      return {cls:hit?"hit":"",cells:[j+1,node("span",hit?"Hit":"Same",hit?"changed":""),
        node("code",values(p,x)),node("code",JSON.stringify(before)),node("code",JSON.stringify(after))]};
    });
    table(block,title,["Slot","Result","Input","Before","Expected & fixed"],rows);
  }
  const links=el("sources");
  links.replaceChildren();
  const root=data.repo+"/blob/main/study/";
  for (const [url,label] of [
    ["https://github.com/"+p.repo+"/commit/"+p.fix,"Upstream fix"],
    [root+"cases/"+p.id+"/history.md","Source history"],
    [root+"packets/edit-"+p.id+".txt","Edit prompt"],
    [root+"submissions/"+p.primary+"-edit-"+p.id+".txt","Designated edit"],
    [root+"replay/"+p.id+".json","Full replay"]
  ]) {
    const link=node("a",label+" ↗");
    link.href=url; link.target="_blank"; link.rel="noopener noreferrer";
    links.append(link);
  }
  const panel=el("detail");
  panel.showModal();
  panel.scrollTop=0;
}
function duration(metric) {
  if (metric?.timing && metric.timing.n!==metric.jobs)
    return metric.timing.n+"/"+metric.jobs+" timed";
  const seconds=metric?.timing?.seconds;
  if (seconds==null) return "Untimed";
  if (seconds<.001) return (seconds*1e6).toFixed(1)+" µs";
  if (seconds<1) return (seconds*1e3).toFixed(2)+" ms";
  return seconds.toFixed(2)+" s";
}
function workload() {
  const output=el("tasks");
  output.replaceChildren();
  if (!data.burden) {
    output.textContent="Local preview. Results pending the evidence lock.";
    return;
  }
  const key=el("work").value, group=data.burden[key];
  el("work-status").textContent=names[key]+" · the model accepted "+group.review.machine.accepted+
    " of "+group.review.machine.jobs+" correct suites in direct review. The calibration group stays fixed.";
  const jobs=["review","recompute"];
  const method=k=>k==="review"?"Direct":"Recompute";
  const rows=[];
  for (const k of jobs) {
    for (const source of ["machine","control"]) {
      const r=group[k][source];
      rows.push({cells:[(source==="machine"?"Model":"Rule")+" · "+method(k),
        r.accepted+"/"+r.jobs,r.false_reject,r.unnecessary,r.invalid,duration(r)]});
    }
  }
  table(output,names[key]+" · review of correct suites",
    ["Reviewer","Accepted","Rejected","Good rows flagged","Invalid","Time"],rows);
  table(output,"Calibration · same 18 faulty starters for all groups",
    ["Model task","Wrong rows found","Exact reviews","Good rows flagged","Invalid","Time"],
    jobs.map(k=>{
      const r=data.burden.sentinel[k].machine;
      return {cells:[method(k),r.found+"/"+r.wrong,r.exact+"/"+r.jobs,r.unnecessary,r.invalid,duration(r)]};
    }));
  const changes=[];
  for (const [k,what] of [["M1","Schema"],["M2","Behavior"]]) {
    for (const [source,label] of [["machine","Model"],["control","Script"],["noop","No change"]]) {
      const r=group[k][source];
      changes.push({cells:[what+" · "+label,r.faithful_suite+"/"+r.jobs,r.caught_after+"/"+r.caught_before,
        r.stale,r.lost,r.no_trigger,duration(r)]});
    }
  }
  table(output,names[key]+" · maintenance of the original tests",
    ["Change","Faithful suites","Bugs retained","Stale checks","Lost slots","Unaffected suites","Time"],changes);
}
choices("left",names,"A");
choices("right",names,"C");
choices("work",methods,"A");
for (const id of ["left","right","subset","only"]) el(id).addEventListener("change",render);
el("loss").addEventListener("click",()=>inspect(data.projects.find(p=>p.id==="t02"),"A","C"));
el("reset").addEventListener("click",()=>choose("C"));
el("work").addEventListener("change",workload);
el("anchor").textContent=data.anchor || "preview";
render();
volume();
workload();
