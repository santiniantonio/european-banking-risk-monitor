"use strict";
const $=q=>document.querySelector(q), main=$("#main"), nav=$("#nav");
const sources={TE:"https://www.eba.europa.eu/risk-and-data-analysis/risk-analysis/eu-wide-transparency-exercise",ST:"https://www.eba.europa.eu/eu-wide-stress-test-2025"};
const cite=id=>`<a href="${sources[id]}" target="_blank" rel="noopener noreferrer">EBA · ${id==="TE"?"2025 Transparency Exercise":"2025 EU-wide Stress Test"} ↗</a>`;
const pages={overview:"Overview",peers:"Peers",stress:"Stress test",methods:"Methods"};
const init={page:"overview",metric:"CET1",home:"All",text:"",offset:0,scale:"Detail",zoom:"Zoom 0–40%",target:"BNP Paribas",method:"Q4",host:"All",bank:"Erste Group Bank AG",second:"None",third:"None",horizon:"2027",focus:"All paths"};
let s={...init},study,d,te,st,peer,names,group;
const safe=x=>String(x).replaceAll("&","&amp;").replaceAll('"',"&quot;").replaceAll("<","&lt;").replaceAll(">","&gt;");
const num=(x,n=2)=>Number.isFinite(x)?x.toFixed(n):"—";
const pct=x=>x==null?"—":num(x)+"%";
const bp=x=>x==null?"—":(x>0?"+":x<0?"−":"")+(x!==0&&Math.abs(x)<.005?"<0.005":num(Math.abs(x)))+" bp";
const pp=x=>x==null?"—":num(x)+" pp";
function quant(a,p=.5){
 if(!a.length)return null;
 const v=[...a].sort((a,b)=>a-b),i=(a.length-1)*p,j=Math.floor(i);
 return v[j]+(i-j)*(v[Math.ceil(i)]-v[j]);
}
const cut=(v,n)=>v.length>n?v.slice(0,n-1)+"…":v;
const small=()=>innerWidth<=760;
const header=(tag,title,sub,reset=true)=>`<div class="lead"><div><div class="kicker">${tag}</div><h1>${title}</h1><p>${sub}</p></div>${reset?'<button id="reset">Reset view</button>':""}</div>`;
const card=(title,body,sub="",more="")=>`<article class="card ${more}"><h2>${title}</h2>${sub?`<p>${sub}</p>`:""}${body}</article>`;
const stats=items=>`<div class="stats">${items.map(([a,b,c])=>`<div class="stat"><div class="label">${a}</div><div class="num">${b}</div><small>${c}</small></div>`).join("")}</div>`;
const note=t=>`<div class="note">${t}</div>`;
const line=(a,b)=>`<div class="line"><span>${a}</span><b>${b}</b></div>`;
const select=(field,label,opts,grow=false)=>`<label class="${grow?"grow":""}">${label}<select id="${field}">${opts.map(v=>`<option value="${safe(v)}" ${s[field]===v?"selected":""}>${safe(v)}</option>`).join("")}</select></label>`;
const seg=(key,values,label)=>`<div role="group" aria-label="${label}" class="group">${values.map(v=>`<button data-prop="${key}" data-v="${v}" aria-pressed="${v===s[key]}">${v}</button>`).join("")}</div>`;
const metric=()=>seg("metric",["CET1","NPL"],"Indicator");
const methods=["ALL","Q4","K15"], ty=()=>s.metric==="CET1"?"Transitional CET1 ratio":"NPL share";
const countries=(map)=>["All",...new Set(Object.values(map).map(r=>r.country).sort())];
const table=(col,rows,tag,on=-1)=>`<div class="scroll" tabindex="0" role="region" aria-label="${tag}"><table aria-label="${tag}"><thead><tr>${col.map(x=>`<th scope="col">${x}</th>`).join("")}</tr></thead><tbody>${rows.map((r,i)=>`<tr class="${i===on?"chosen":""}">${r.map(x=>`<td>${x}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
const source=(t,id="TE")=>`<details><summary>Source &amp; definitions · ${id==="TE"?"June 2025":"December 2024 to 2027"}</summary><p>${t}</p><p>${cite(id)} · Published ${id==="TE"?"4 December 2025":"1 August 2025"}. Author calculations · Antonio Gabriele Santini.</p></details>`;
const xy=(x,y,t,anchor="middle",cl="")=>`<text x="${x}" y="${y}" text-anchor="${anchor}" class="${cl}">${safe(t)}</text>`;
const rule=(x,y,u,v,cl="tick")=>`<line class="${cl}" x1="${x}" y1="${y}" x2="${u}" y2="${v}"/>`;
const svg=(w,h,alt,body)=>`<svg role="img" class="chart" viewBox="0 0 ${w} ${h}" aria-label="${safe(alt)}">${body}</svg>`;
const legend=(a,b)=>`<div class="leg"><span><i></i>${a}</span><span><i class="t"></i>${b}</span></div>`;
function overview(){
 const m=s.metric,r=te[s.target],v=r[m],all=names.filter(k=>te[k][m]!=null).length;
 const chosen=names.filter(k=>(s.home==="All"||s.home===te[k].country)&&normal(k).includes(normal(s.text)));
 const ys=chosen.map(k=>te[k][m]).filter(x=>x!=null),pin=chosen.includes(s.target),n=ys.length,rows=chosen.slice(s.offset,s.offset+8);
 const title=ty(),z=m==="CET1"&&s.zoom!=="Full range";
 const m1=quant(ys),avg=n?ys.reduce((a,b)=>a+b,0)/n:null;
 return header("Transparency Exercise   /   30 Jun 2025","Banking overview","Explore the distribution across 119 groups. Each eligible institution has equal weight.")+
 `<div class="tools">${metric()}${select("home","Group domicile",countries(te))}<label class="grow">Search institutions<input id="search" type="search" autocomplete="off" placeholder="Type a bank name" value="${safe(s.text)}"></label></div>`+
 stats([["Eligible in view",n+" / "+chosen.length,`${all}/119 in the full exercise`],["Median",pct(m1),title],["Simple mean",pct(avg),"Eligible groups in view"],["Middle 50%",n?num(quant(ys,.25))+"–"+pct(quant(ys,.75)):"—","25th to 75th percentile"]])+
 (m==="NPL"?note("Full exercise · 107/119 eligible, 12 outside the reporting scope. One reported zero. No imputation."):"")+
 (!chosen.length?note("No matching institutions. Clear the search or reset this view."):
 `<div class="grid wide"><article class="card"><div class="flex"><h2>${title} distribution</h2>${m==="CET1"?seg("zoom",["Zoom 0–40%","Full range"],"Chart domain"):""}</div>
 ${legend("Institutions per band",pin&&v!=null&&(!z||v<=40)?"Selected band":"No target in plot")}${hist(ys,pin?v:null,"%",z)}
 ${m==="CET1"&&n===119?`<p>Mean ${pct(avg)} · ${pct((avg*n-Math.max(...ys))/(n-1))} excluding Kommuninvest in a sensitivity check. The median is ${pct(m1)}. All groups remain in the primary sample.</p><small>Ratio of sums ${pct(study.pooled_cet1_pct)} · separate aggregate from reported capital and TREA amounts.</small>`:""}</article>
 <article class="card spot"><div class="kicker">Institution detail · ${safe(r.country)}</div><h2>${safe(s.target)}</h2>
 <div><div class="num">${v==null?"Unavailable":pct(v)}</div><small>${title} · ${pin?"In view":"Pinned outside filter"}</small></div>
 ${line("CET1",pct(r.CET1))}${line("NPL share",r.NPL==null?"Outside scope":pct(r.NPL))}
 <small>${v==null?"No imputation.":m==="NPL"&&v===0?"Observed zero on the published loan perimeter.":"Select a name below to change this profile."}</small><button data-go="peers">Compare with peers →</button></article></div>`+
 card("Institution directory",table(["Institution","Domicile","CET1","NPL share","NPL reporting"],rows.map(k=>[`<button class="link" data-name="${safe(k)}">${safe(k)}</button>`,te[k].country,pct(te[k].CET1),pct(te[k].NPL),te[k].NPL==null?"Outside scope":te[k].NPL===0?"Reported zero":"Eligible"]),"Filtered institutions",rows.indexOf(s.target))+
 `<div class="pager"><button data-move="-8" ${!s.offset?"disabled":""}>Previous</button><small>${s.offset+1}–${s.offset+rows.length} of ${chosen.length}</small><button data-move="8" ${s.offset+8>=chosen.length?"disabled":""}>Next</button></div>`,"Alphabetical · all summary statistics cover the full filtered selection."))+
 source("Capital uses transitional common equity Tier 1 divided by total risk exposure amount (TREA). NPL share divides gross non-performing loans and advances by corresponding gross loans and advances on the eligible accounting perimeter. Both are percentages. These ratios and summary statistics are author calculations. Reporting coverage describes availability. The pooled CET1 ratio uses separate full-sample monetary totals and stays hidden under filters.");
}
function peerChart(values){
 const w=small()?315:560,l=50,end=w-79,lo=Math.min(...values,0),hi=Math.max(...values,0),x=v=>l+(v-lo)*(end-l)/(hi-lo||1);
 let a=rule(x(0),12,x(0),143,"axis")+xy(x(0),157,"0 bp");
 values.forEach((v,i)=>{const y=i*44+32;a+=xy(1,y+4,methods[i],"start","value")+xy(w-2,y+4,v==null?"—":num(v),"end","value");
  if(v!=null)a+=`<rect x="${Math.min(x(v),x(0))}" width="${Math.abs(x(v)-x(0))}" y="${y-9}" height="18" rx="2" class="${s.method===methods[i]?"hit":"bar"}"><title>${methods[i]} · ${bp(v)}</title></rect>`;});
 return svg(w,168,values.map((v,i)=>methods[i]+" "+bp(v)).join(", "),a);
}
function peers(){
 const m=s.metric,v=te[s.target][m],y=peer[m][s.target]||{},selected=y[s.method];
 const dif=y.K15?y.K15.g-y.Q4.g:null;
 const match=names.filter(k=>peer[m][k]?.K15),inv=match.filter(k=>peer[m][k].K15.g*peer[m][k].Q4.g<0);
 const methodText={ALL:"All eligible peers",Q4:"Same size quartile",K15:"Nearest size peers (up to 15)"};
 return header("Transparency Exercise   /   30 Jun 2025","Peer benchmarking","Hold the institution and ratio fixed. Only the reference population changes.")+
 `<div class="tools">${select("target","Target institution",names,true)}${metric()}${seg("method",methods,"Highlight reference")}<button class="solid" data-name="${safe(inv[(inv.indexOf(s.target)+1)%inv.length])}">Next sign reversal</button></div>`+
 stats([["Target "+m,pct(v),te[s.target].country+" · "+ty()],[s.method+" median",pct(selected?.median),"Target excluded"],["Signed difference",bp(selected?.g),"Target less median"],["Eligible peers",selected?.n??"—","Minimum of eight"]])+
 (!selected?note(v==null?"Comparison unavailable. This target is outside the NPL reporting scope.":"Comparison unavailable. K15 did not reach eight eligible peers within its size constraint. No replacement was made."):"")+
 `<div class="grid">${card("Reference sensitivity",peerChart(methods.map(h=>y[h]?.g??null))+legend("Alternative method","Selected reference"),"Signed differences in basis points · zero is the peer median")}
 ${card("Moving from Q4 to K15",`<div class="num">${bp(dif)}</div><p>${dif==null?"Both comparisons are required.":inv.includes(s.target)?"The target changes sides relative to its peers.":"The difference changes with the median."}</p>`+note(`${inv.length} of ${match.length} comparable groups switch sides across the two references. This is a sensitivity measure. It carries no supervisory judgement.`),safe(s.target))}</div>`+
 `<div class="grid trio">${methods.map(k=>card(k,line("Eligible peers",y[k]?.n??"—")+line("Median",pct(y[k]?.median))+line("Gap",bp(y[k]?.g))+(y[k]?"":"<small>Comparison unavailable</small>"),methodText[k],k===s.method?"selected":"")).join("")}</div>`+
 `<div class="grid">${card("Peer sensitivity across institutions",cloud(match,true),m+" · full common support · "+match.length+" groups")}
 ${card("How to read the comparison",`<div class="num">${inv.length} / ${match.length}</div><p>Groups on opposite sides of the two medians. A change of sign requires strictly opposite, unrounded gaps.</p>
 ${line("Median absolute move",bp(quant(match.map(k=>Math.abs(peer[m][k].K15.g-peer[m][k].Q4.g)))))}
 <p>Q4 is a method with four size bands. K15 retains up to 15 neighbours before eligibility checks. Both exclude the target. Filters never redefine the benchmark.</p>
 <p>Select a point, use arrow keys on the plot or choose an institution from the list. The outlined point and profile refer to the same group.</p>
 ${note("These gaps measure relative position. They carry no risk rating.")}`,"Each point uses both benchmarks for the same institution.")}</div>`+
 source("Signed gap = 100 × (target − median) bp when levels are in percent. Q4 uses type 7 linear quartiles of positive TREA at (n−1)p. Ties stay in the lower band. K15 orders absolute log TREA ratios, breaking ties by the published key. Select within one third to three times the target size before testing indicator eligibility. No backfill. The saved medians, peer counts and differences are calculated by the author. Selection in Overview cannot change them.");
}
function stress(){
 const ks=group.filter(k=>s.host==="All"||st[k].country===s.host),r=st[s.bank],a=r.path,j=Number(s.horizon)-2024;
 const shown=[s.bank,s.second,s.third].filter(k=>k!=="None"),q=ks.map(k=>st[k].d);
 return header("EU-wide stress test   /   1 Aug 2025","Capital resilience","64 participants · Historical 2025 exercise. Paths are conditional projections. Horizon changes the KPI panel only.")+
 `<div class="tools">${select("host","Domicile",countries(st))}${select("bank","Participant",ks,true)}${seg("horizon",["2025","2026","2027"],"Endpoint")}</div>`+
 stats([["Actual · Dec 2024",pct(a[0]),"Historical basis"],["Opening · Dec 2024",pct(a[1]),"Restated basis"],["Baseline · "+s.horizon,pct(a[1+j]),"Scenario"],["Adverse · "+s.horizon,pct(a[4+j]),"Scenario"]])+
 `<div class="grid wide">${card("Transitional CET1 path",`<div class="leg"><span><i></i>Baseline · solid</span><span class="adverse"><i></i>Adverse · dashed</span></div>`+pathChart(a)+"<small>● Actual and ◆ restated CRR3 opening are distinct December 2024 values.</small>",safe(s.bank)+" · %")}
 <article class="card spot"><div class="kicker">December ${s.horizon} · basis points</div><h2>Adverse depletion</h2><div class="num">${bp(100*(a[1]-a[4+j]))}</div>${line("Scenario gap",bp(100*(a[1+j]-a[4+j])))}${line("Baseline build-up",bp(100*(a[1+j]-a[1])))}<p>Depletion = opening less adverse. The scenario gap adds baseline growth to depletion. A negative depletion indicates a rise from opening.</p></article></div>`+
 card("Compare participants",`<div class="tools">${select("second","Second participant",["None",...ks.filter(k=>k!==s.bank&&k!==s.third)],true)}${select("third","Third participant",["None",...ks.filter(k=>k!==s.bank&&k!==s.second)],true)}</div>`+
 table(["Participant","Actual","Opening","Base 25","Base 26","Base 27","Adv 25","Adv 26","Adv 27","D · 27","G · 27"],shown.map(k=>[safe(k),...st[k].path.map(pct),bp(st[k].d),bp(st[k].g)]),"Scenario comparison",0),
 "Up to three in the chosen domicile. The table keeps the full horizon. D and G use 2027.")+
 `<div class="grid">${card("Capital and TREA bridge",bridge(r)+`<small>Signed change = −depletion. Rising TREA lowers the ratio for fixed capital. Averaging both update orders splits the interaction equally. This bridge describes accounting changes, without assigning economic causes.</small>`,safe(s.bank)+" · opening to adverse 2027 · bp")}
 ${card("Depletion distribution",legend("Institutions","Selected band")+hist(q,r.d,"bp")+`<p>Median ${bp(quant(q))} · ${q.filter(t=>t<0).length} negative · ${q.length} in view</p>`,"Opening to adverse 2027 · bp")}</div>`+
 `<div class="grid">${card("Gap and depletion",cloud(ks,false),"December 2027 · select a point or use Participant above")}
 ${card("Reading the terminal result",line("Opening less adverse",bp(r.d))+line("Baseline less adverse",bp(r.g))+line("Baseline less opening",bp(r.g-r.d))+line("Restated less actual",bp(100*(a[1]-a[0])))+note("The opening convention changes measured depletion one for one. The gap holds the terminal year fixed."),safe(s.bank))}</div>`+
 selectionBox()+source("Transitional CET1 levels reproduce the exercise ratios through matched capital and TREA components. Actual is scenario 1 and restated is 11. Baseline is 2 and adverse is 3. All horizons end in December. The selected horizon changes the four levels and the horizon summary. The bridge and distributions always use 2027. No supervisory threshold is imposed.","ST");
}
function guide(){
 return header("Data & methodology   /   2025 edition","Sources and interpretation","Two disclosure exercises, two separate populations. This snapshot does not update.",false)+
 `<div class="grid">${card("Transparency Exercise",`<p>${cite("TE")}</p><p>119 groups at 30 June 2025. Capital items 2520102 and 2520138 give transitional CET1 and TREA. Item 2520140 supplies the ratio check. Figures are author-derived percentages.</p><p>The loan share uses NPE item 2520603, amount under status 2 divided by the total under status code 0. 107 observations are in scope. Twelve groups are outside the eligible reporting perimeter. No zero imputation.</p><p>The EBA discontinued this series at the June 2025 reference date. For later disclosures it directs readers to the Pillar 3 Data Hub. This historical snapshot uses the 4 December 2025 release.</p>`,"Published 4 December 2025")}
 ${card("EU-wide stress test",`<p>${cite("ST")}</p><p>64 participants. Capital items 2531006, 2531007 and 2531008 supply capital, TREA and the ratio check. Actual and restated are separate. The conditional paths cover 2025–27. D, G and the accounting bridge are author calculations.</p><p>There is no combined series across the exercises. Matching keys cannot establish equal scope. Nine December 2024 differences exceed 1 bp and remain unresolved. See <a href="../research/EBRM_Working_Paper.pdf#page=5">the reconciliation case</a>.</p>`,"Published 1 August 2025")}
 ${card("Comparability",`<p>ALL excludes the target. Q4 means membership in the same TREA quartile, with boundary ties in the lower band. K15 keeps up to fifteen other groups within a factor of three by absolute log size distance, before testing ratio eligibility. No replacement. At least eight eligible peers are needed.</p><p>Available comparisons (ALL / Q4 / K15) are 119 / 119 / 116 for CET1 and 107 / 107 / 104 for NPL. The target's own TREA enters its capital ratio. Size matching cannot control for business mix.</p>`)}
 ${card("Attribution and limits",`<p>Source: European Banking Authority (EBA), 2025 exercises. Selected factual inputs, calculated indicators, peer statistics and scenario comparisons by Antonio Gabriele Santini. Implementation, checks and documentation were AI-assisted.</p><p>The analysis has not undergone independent validation. It provides no supervisory assessment. The EBA source disclaimer and exceptions apply. <a href="https://eba.europa.eu/find-out-about-us/legal-notice" target="_blank" rel="noopener noreferrer">EBA legal notice ↗</a></p><p>1 percentage point = 100 basis points. Blank values remain unavailable. Calculations precede display rounding.</p>`)}</div>`;
}
const views={overview,peers,stress,methods:guide};
function error(){
 nav.replaceChildren();main.innerHTML='<p role="alert">Data unavailable. The verified selection could not be displayed. Reopen an intact copy.</p>';
}
function render(focus,top=false){
 try{
  nav.innerHTML=Object.entries(pages).map(([k,v])=>`<button data-go="${k}" ${s.page===k?'aria-current="page"':""}>${v}</button>`).join("");
  const prev=$("#plot")?.getBoundingClientRect().top,y=scrollY,keep=focus==="#plot"||focus==="#pointList"||focus?.includes('prop="scale"');
  main.innerHTML=views[s.page]();
  if(!top)window.scrollTo(0,keep&&Number.isFinite(prev)&&$("#plot")?y+$("#plot").getBoundingClientRect().top-prev:y);
  if(top){window.scrollTo(0,0);main.focus({preventScroll:true})}else if(focus)$(focus)?.focus({preventScroll:true});
 }catch{error()}
}
async function start(){
 try{
  const node=$("#data"),bytes=new TextEncoder().encode(node.textContent);
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),v=>v.toString(16).padStart(2,"0")).join("");
  if(node.dataset.sum!==digest)throw Error();
  d=JSON.parse(node.textContent);
  const agg=$("#study");
  const agHash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(agg.textContent))),v=>v.toString(16).padStart(2,"0")).join("");
  if(agHash!==agg.dataset.sum)throw Error();
  study=JSON.parse(agg.textContent);
  if(Object.keys(study).sort().join()!=="excluded,excluded_bp,included,included_bp,pooled_cet1_pct"||
     study.included!==47||study.excluded!==17||!Object.values(study).every(Number.isFinite)||
     !(study.pooled_cet1_pct>0)||[study.included_bp,study.excluded_bp].some(v=>v<0||v>600))throw Error();
  if(Object.keys(d).join(",")!=="TE1,TE6,PEER1,PEER6,PATH,DROP"||Object.values(d).map(v=>v.length).join(",")!=="119,107,354,318,512,64")throw Error();
  te=Object.fromEntries(d.TE1.map(([name,country,CET1])=>[name,{country,CET1,NPL:null}]));
  for(const [name,value] of d.TE6)te[name].NPL=value;
  peer={CET1:{},NPL:{}};
  for(const [id,m] of [["PEER1","CET1"],["PEER6","NPL"]])for(const [k,h,n,median,g] of d[id]){
   if(n<8||Math.abs(100*(te[k][m]-median)-g)>1e-8)throw Error();
   (peer[m][k]??={})[h]={n,median,g};
  }
  st=Object.fromEntries(d.DROP.map(([key,d,g,c,t])=>[key,{d,g,c,t,path:Array(8).fill(null)}]));
  for(const [k,c,p,q,v] of d.PATH){
   st[k].country=c;st[k].path[q===1?0:q===11?1:Math.floor(p/100)-2024+(q===2?1:4)]=v;
  }
  for(const r of Object.values(st)){
   if(r.path.includes(null)||Math.abs(r.d+r.c+r.t)>1e-8||Math.abs(100*(r.path[1]-r.path[7])-r.d)>1e-8||Math.abs(100*(r.path[4]-r.path[7])-r.g)>1e-8)throw Error();
  }
  names=Object.keys(te).sort((a,b)=>a.localeCompare(b,"en"));group=Object.keys(st).sort((a,b)=>a.localeCompare(b,"en"));
  const route=()=>{
   const hash=location.hash.slice(1);
   s.page=Object.hasOwn(pages,hash)?hash:"overview";
   render(null,true);
  };
  if("scrollRestoration" in history)history.scrollRestoration="manual";
  window.addEventListener("hashchange",route);
  if(location.hash)route();else render();
  function point(name,focus="#plot"){
   if(s.page==="peers")s.target=name;
   else{
    s.bank=name;
    for(const k of ["second","third"])if(s[k]===name)s[k]="None";
   }
   render(focus);
  }
  document.addEventListener("keydown",ev=>{
   if(ev.target.id!=="plot")return;
   const keys=Array.from($("#pointList").options,o=>o.value).filter(Boolean);
   const i=keys.indexOf($("#pointList").value);
   const map={Home:0,End:keys.length-1,ArrowRight:(i+1)%keys.length,ArrowLeft:(i+keys.length-1)%keys.length,ArrowDown:(i+1)%keys.length,ArrowUp:(i+keys.length-1)%keys.length};
   if(Object.hasOwn(map,ev.key)){ev.preventDefault();point(keys[map[ev.key]])}
   if(["Enter"," "].includes(ev.key)){ev.preventDefault();$("#pointList").focus({preventScroll:true})}
  });
  document.addEventListener("click",ev=>{
   const b=ev.target.closest("button,[data-point]");if(!b)return;
   const a=b.dataset;
   if(a.go){if(location.hash==="#"+a.go)route();else location.hash=a.go}
   else if(b.id==="reset"){s={...init,page:s.page};render("#reset")}
   else if(a.prop){s[a.prop]=a.v;render(`.group [data-prop="${a.prop}"][data-v="${a.v}"]`)}
   else if(a.name){s.target=a.name;render(b.classList.contains("solid")?".solid":`[data-name="${CSS.escape(s.target)}"]`)}
   else if(a.move){s.offset+=Number(a.move);render(`[data-move="${a.move}"]:not(:disabled)`);if(document.activeElement===document.body)$(".pager button:enabled")?.focus({preventScroll:true})}
   else if(a.point||a.fromList)point(a.point||a.fromList)
  });
  document.addEventListener("change",ev=>{
   const k=ev.target.id;if(ev.target.tagName!=="SELECT")return;
   if(k==="pointList"){if(ev.target.value)point(ev.target.value,"#pointList");return}
   s[k]=ev.target.value;
   if(k==="home")s.offset=0;
   if(k==="host"&&s.host!=="All"&&st[s.bank].country!==s.host)s.bank=group.find(b=>st[b].country===s.host);
   if(k==="bank"||k==="host")s.second=s.third="None";
   render("#"+k);
  });
  document.addEventListener("input",ev=>{
   if(ev.target.id!=="search")return;
   const at=ev.target.selectionStart;s.text=ev.target.value;s.offset=0;render("#search");$("#search").setSelectionRange(at,at);
  });
  matchMedia("(max-width:760px)").addEventListener("change",()=>render());
 }catch{error()}
}
start();
