/* Space for the active table and a visible hint only when scrolling is needed. */
function tableHints(){
 document.querySelectorAll('main .scroll').forEach(el=>{
  if(el.scrollWidth>el.clientWidth+1) el.dataset.hint="Swipe or scroll to see more columns →";
  else delete el.dataset.hint;
 });
}
new MutationObserver(tableHints).observe(document.querySelector('main'),{childList:true});
addEventListener('resize',tableHints);
document.fonts.ready.then(tableHints);

"use strict";
const $=s=>document.querySelector(s), main=$("#main"), nav=$("#nav");
const icons={
 data:"M3 5a9 3 0 1 0 18 0 9 3 0 1 0-18 0M3 5v14a9 3 0 0 0 18 0V5M3 12c0 4 18 4 18 0",
 indicators:"M4 20V10h3v10zM11 20V4h3v16zM18 20v-7h3v7z",
 peers:"M4 6h16M4 12h16M4 18h16M8 3v6M16 9v6M10 15v6",
 stress:"M3 3v18h18M6 16l5-7 4 4 6-9M6 16l5-1 4 3 6-3",
 ols:"M4 3v18h17M7 17L21 5M8 9h1M13 14h1M18 12h1M12 5h1",
 ml:"M12 2l9 5v10l-9 5-9-5V7zM3 7l9 5 9-5M12 12v10M7.5 4.5l9 5",
 guide:"M12 6C9 3 5 3 2 4v15c4-1 7-1 10 2 3-3 6-3 10-2V4c-4-1-7-1-10 2v15",
 reset:"M4 10a8 8 0 1 1 1 7M4 4v6h6",
 arrow:"M4 12h16m-6-6 6 6-6 6",info:"M12 11v6M12 7v.5M22 12a10 10 0 1 0-20 0 10 10 0 0 0 20 0"
};
const icon=k=>`<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="${icons[k]}"/></svg>`;
const screens={
 data:["Data quality","Data quality","Inspect reporting coverage and trace a figure back to its synthetic source."],
 indicators:["Indicators","Prudential indicators","Compare reported levels across the fictional balance sheets at year 0."],
 peers:["Peer benchmarks","Peer benchmarking","Hold the institution fixed and change its reference population."],
 stress:["Stress paths","Capital resilience","Compare two conditional paths against the same restated opening."],
 ols:["Econometrics","Depletion and selection","Inspect a fixed synthetic regression with heteroskedasticity-robust uncertainty."],
 ml:["Anomaly & XAI","Statistical atypicality","Explore held-out profiles and the sensitivity of explanations."],
 guide:["Methods & limits","Methods & limitations","A field guide to the calculations and the limits of this teaching model."]
};
const methods=["ALL","Q4","K15"], metrics=["CET1","Leverage","NPL"];
const paths=["Actual","Restated","Base 1","Base 2","Base 3","Adverse 1","Adverse 2","Adverse 3"];
const definition={CET1:"CET1 capital / total risk exposure amount (TREA)",Leverage:"Tier 1 capital / leverage exposure",NPL:"Gross non-performing loans / total gross loans"};
const initial={page:"indicators",key:"SIM-024",metric:"CET1",zone:"All zones",text:"",offset:0,method:"Q4",year:"3",design:"RAW-3",model:"M0",budget:"10",};
let s={...initial},d,keys;
const fmt=(x,n=2)=>Number.isFinite(x)?x.toFixed(n):"—";
const pct=x=>x==null?"—":fmt(x)+"%";
const sign=(x,p=2)=>x==null?"—":(x>0?"+":"")+fmt(x,p);
const bp=x=>x==null?"—":sign(x)+" bp";
const sum=a=>a.reduce((x,v)=>x+v,0);
const sorted=a=>[...a].sort((a,b)=>a-b);
const med=v=>{let a=sorted(v);return a.length?(a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2:null};
const esc=v=>String(v).replaceAll("&","&amp;").replaceAll('"',"&quot;").replaceAll("<","&lt;").replaceAll(">","&gt;");
const select=(prop,label,values,display=v=>v)=>`<label>${label}<select id="${prop}" data-field="${prop}">${values.map(v=>`<option value="${v}" ${s[prop]===v?"selected":""}>${display(v)}</option>`).join("")}</select></label>`;
const seg=(prop,arr,label)=>`<div role="group" aria-label="${label}" class="segment">${arr.map(x=>`<button data-prop="${prop}" data-value="${x}" aria-pressed="${x===s[prop]}">${x}${prop==="budget"?"%":""}</button>`).join("")}</div>`;
const bank=()=>d.banks[s.key], name=k=>d.banks[k].name, choose=()=>select("key","Institution",keys,name);
const indicator=()=>seg("metric",metrics,"Indicator");
const card=(title,body,sub="")=>`<article class="card"><h2>${title}</h2>${sub?`<p>${sub}</p>`:""}${body}</article>`;
const note=body=>`<div class="note">${icon("info")}<div>${body}</div></div>`;
const stats=items=>`<div class="stats">${items.map(([t,v,a])=>`<div class="stat"><div class="label">${t}</div><div class="big">${v}</div><small>${a}</small></div>`).join("")}</div>`;
const tools=body=>`<div class="tools">${body}</div>`;
const table=(cols,rows,caption)=>`<div class="scroll" tabindex="0" role="region" aria-label="${caption}"><table aria-label="${caption}"><thead><tr>${cols.map(t=>`<th scope="col">${t}</th>`).join("")}</tr></thead><tbody>${rows.map(a=>`<tr class="${a.includes(s.key)?"chosen":""}">${a.map(v=>`<td>${v}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
const go=(page,title)=>`<button class="action" data-go="${page}">${title}${icon("arrow")}</button>`;
const source=(t,text)=>`<details><summary>${t}</summary><p>${text}</p><small>Generated teaching ledger · toy-v1 · MU = millions of fictional currency units. Percentages use unrounded inputs.</small></details>`;
const pick=k=>`<button class="link" data-target="${k}">${name(k)}</button>`;
const legend=(a,b)=>`<div class="legend"><span><i class="blue"></i>${a}</span><span><i class="teal"></i>${b}</span></div>`;
const small=()=>window.innerWidth<650;
const txt=(x,y,v,anchor="middle",cls="")=>`<text x="${x}" y="${y}" class="${cls}" text-anchor="${anchor}">${v}</text>`;
const line=(x,y,u,v,cls="grid")=>`<line class="${cls}" x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="#8ba2b6"/>`;
const svg=(w,h,alt,body)=>`<svg class="chart" role="img" aria-label="${alt}" viewBox="0 0 ${w} ${h}">${body}</svg>`;
function histogram(values,target,unit){
 if(!values.length)return note("No eligible observations in this selection.");
 const w=small()?340:580,l=29,h=186,n=small()?7:12,step=(w-l-15)/n;
 const low=Math.floor(Math.min(...values)), width=Math.max(1,Math.ceil((Math.max(...values)-low)/n));
 const index=x=>Math.min(n-1,Math.floor((x-low)/width));
 const bin=Array(n).fill(0);values.forEach(x=>bin[index(x)]++);
 const top=4*Math.ceil(Math.max(...bin)/4),y=a=>h-155*a/top;
 let art="";
 for(let i=0;i<5;i++){const a=i*top/4;art+=line(l,y(a),w-8,y(a))+txt(l-7,y(a)+4,a,"end")}
 bin.forEach((v,i)=>{
  let x=l+i*step, focus=target!=null&&i===index(target);
  let title=`${low+i*width} to ${low+(i+1)*width} ${unit} · ${v} groups`;
  art+=`<rect rx="3" x="${x+3}" y="${y(v)}" width="${step-6}" height="${h-y(v)}" fill="${focus?"#008477":"#396daf"}"><title>${title}</title></rect>`;
  if(v)art+=txt(x+step/2,y(v)-7,v,"middle","value");
  if(i%2===0)art+=txt(x,h+31,low+i*width);
 });
 if(n%2===0)art+=txt(w-13,h+31,low+n*width,"end");
 return svg(w,237,`Counts by ${width} ${unit} band, from ${low}. ${bin.join(", ")}`,art)+
 `<small>Equal bands of ${width} ${unit==="%"?"pp":unit} · Lower edge included · Last edge included</small>`;
}
function bars(values,labels,units,precision=2,intervals=null){
 const w=small()?345:545, l=small()?72:107,r=w-65, y=i=>i*44+22;
 const all=values.concat(intervals?intervals.flat():[]).filter(Number.isFinite);
 const lo=Math.min(0,...all),hi=Math.max(0,...all), fx=x=>l+(x-lo)*(r-l)/(hi-lo||1);
 let a=line(fx(0),1,fx(0),values.length*44-6,"axis");
 values.forEach((v,i)=>{
  a+=txt(0,y(i)+4,labels[i],"start","value")+txt(w-1,y(i)+4,sign(v,precision),"end","value");
  if(v==null)return;
  if(intervals){
   const [u,t]=intervals[i];
   a+=`<path d="M${fx(u)} ${y(i)} H${fx(t)} M${fx(u)} ${y(i)-6}v12 M${fx(t)} ${y(i)-6}v12" fill="none" stroke="#396daf" stroke-width="2"/><circle cx="${fx(v)}" cy="${y(i)}" r="5" fill="#007569"/>`;
  }else a+=`<rect x="${Math.min(fx(0),fx(v))}" y="${y(i)-9}" width="${Math.max(Math.abs(fx(v)-fx(0)),1)}" height="18" rx="3" fill="${i===0?"#396daf":"#008477"}"><title>${labels[i]} · ${sign(v,precision)} ${units}</title></rect>`;
 });
 a+=txt(fx(0),values.length*44+13,0);
 return svg(w,values.length*44+21,labels.map((v,i)=>v+" "+sign(values[i],precision)+" "+units).join(". "),a);
}
function indicators(){
 const m=s.metric,v=k=>d.banks[k].measures[m],k=s.key;
 const shown=keys.filter(i=>(s.zone==="All zones"||s.zone===d.banks[i].zone)&&
  (name(i)+" "+i).toLowerCase().includes(s.text.trim().toLowerCase()));
 const valid=shown.map(v).filter(r=>r.value!=null),ys=valid.map(r=>r.value), n=ys.length;
 const pool=n?100*sum(valid.map(r=>r.numerator))/sum(valid.map(r=>r.denominator)):null;
 const focus=shown.includes(k),obs=v(k);
 const rows=shown.slice(s.offset,s.offset+8).map(i=>[pick(i),i,d.banks[i].zone,pct(v(i).value),v(i).status]);
 return tools(indicator()+select("zone","Zone",["All zones","Amber","Cobalt","Jade","Violet"])+
 `<label class="grow">Find an institution<input id="search" type="search" autocomplete="off" placeholder="Search by name or ID" value="${esc(s.text)}"></label>`)+
 stats([["Eligible",n+" / "+shown.length,`${d.totals[m].n} of ${keys.length} in full universe`],["Median",pct(med(ys)),"Middle observation"],["Mean",pct(n?sum(ys)/n:null),"Equal bank weights"],["Pooled ratio",pct(pool),"Ratio of eligible sums"]])+
 (!shown.length?note("No matching institutions. Clear the search or reset this view."):
 `<div class="split">${card(m+" distribution",legend("Institution count",focus&&obs.value!=null?"Selected band":"No target in view")+histogram(ys,focus?obs.value:null,"%"),`${n} eligible · Year 0 · ${esc(s.zone)}`)}
 <section class="card spot"><div class="eyebrow">Institution detail</div><h2>${name(k)}</h2><small>${k} · ${bank().zone} zone</small>
 <div><div class="big">${pct(obs.value)}</div><small>${m} · ${obs.status}${focus?"":" · Outside filter"}</small></div>
 <div class="row"><span>Numerator</span><strong>${fmt(obs.numerator)} MU</strong></div>
 <div class="row"><span>Denominator</span><strong>${fmt(obs.denominator)} MU</strong></div>
 <small>${definition[m]}</small>${go("peers","Compare with peers")}</section></div>`+
 card("Institution directory",table(["Institution","Identifier","Zone",m,"Reporting state"],rows,"Indicator directory")+
 `<div class="pager"><button data-move="-8" ${s.offset===0?"disabled":""}>Previous</button><small>${s.offset+1}–${Math.min(s.offset+8,shown.length)} of ${shown.length}</small><button data-move="8" ${s.offset+8>=shown.length?"disabled":""}>Next</button></div>`,
 "Select a name to inspect its components. The detail remains pinned when filters change."))+
 source("Source & definitions",`TOY-B, book basis. ${definition[m]}, multiplied by 100. Filtered summaries use eligible rows on screen across pages. Pooled ratios weight each ratio by its denominator. Reporting coverage describes availability only.`);
}
function quality(){
 const counts={}, issues=[];
 keys.forEach(k=>{const r=d.banks[k].measures.NPL; counts[r.status]=(counts[r.status]||0)+1;
 if(r.status!=="Observed"||k in d.checks.mismatch)issues.push(k)});
 const r=bank().measures[s.metric],diff=d.checks.mismatch[s.key];
 return tools(choose()+indicator())+stats(["Reported zero","Missing input","Outside scope","Zero denominator"].map(k=>[k,counts[k]||0,"NPL · 100 records"]))+
 `<div class="two">${card("Cell trace",`<div class="facts">${[["Institution",name(s.key)],...r.lineage.map((t,i)=>[t,fmt(i?r.denominator:r.numerator,6)+" MU"]),[s.metric,pct(r.value)],["Reporting state",r.status]].map(a=>`<div class="row"><span>${a[0]}</span><strong>${a[1]}</strong></div>`).join("")}</div>`,definition[s.metric])}
 ${card("Balance vs scenario actual",`<div class="big">${bp(diff||0)}</div><p>Actual less book CET1 · year 0</p>`+note(diff?"The artificial sources differ. Retain the exception and omit it from the regression.":"This pair agrees at source precision. A match alone cannot establish equal reporting scope.")+go("stress","Open scenario path"),`${bank().measures.CET1.lineage[0].split(".")[0]} and ${d.paths[s.key].rows[0]} · ${s.key}`)}</div>`+
 card("Records to inspect",table(["Institution","ID","Loan state","NPL","CET1 difference"],issues.map(k=>[pick(k),k,d.banks[k].measures.NPL.status,pct(d.banks[k].measures.NPL.value),bp(d.checks.mismatch[k]||0)]),"Teaching exceptions"),"Zero is observed. Blank ratios retain a reason. The injected mismatch stays unresolved.")+
 source("Lineage & grain","Each TOY-B row describes one institution. TOY-S rows add a year and context. Physical row IDs locate the synthetic cell. Balances use a common book basis. Generated totals exclude breakdowns.");
}
function peers(){
 const m=s.metric,x=bank().measures[m],rr=d.peers.results[s.key][m],r=rr[s.method],flips=d.peers.inversions[m];
 const delta=rr.K15.gap==null||rr.Q4.gap==null?null:rr.K15.gap-rr.Q4.gap;
 return tools(choose()+indicator()+seg("method",methods,"Reference")+`<button class="primary" data-target="${flips[(flips.indexOf(s.key)+1)%flips.length]}">Next sign reversal</button>`)+
 stats([["Target "+m,pct(x.value),name(s.key)],[s.method+" median",pct(r.median),"Target excluded"],["Signed gap",bp(r.gap),"Target less median"],["Eligible peers",r.n+" / "+r.slots,"Eligible / structural"]])+
 (r.gap==null?note("Comparison unavailable · "+r.status+". No missing comparison is set to zero."):"")+
 `<div class="two">${card("Reference sensitivity",bars(methods.map(h=>rr[h].gap),methods,"bp")+`<small>Signed gap in bp · Zero marks each reference median.</small>`,name(s.key)+" · "+m+" · Year 0")}
 ${card("Changing the reference",`<div class="big">${bp(delta)}</div><p>K15 gap less Q4 gap</p>`+note(delta==null?"One or both comparisons are unavailable.":flips.includes(s.key)?"The bank changes sides. Only the peer median moved.":"The position stays on the same side or touches a median.")+
 `<p>${flips.length} reversals across ${keys.filter(k=>methods.slice(1).every(t=>d.peers.results[k][m][t].gap!=null)).length} comparable targets. No change in the underlying balance.</p>`)}</div>`+
 card("Frozen references",table(["Method","Eligible / slots","Median","Gap","Midrank","Robust z","Scale","Status"],methods.map(t=>{
  const a=rr[t];return [t,a.n+" / "+a.slots,pct(a.median),bp(a.gap),pct(a.percentile),fmt(a.z),a.scale||"—",a.status]}),"Peer statistics"),
 "ALL uses other eligible groups. Q4 uses the same exposure quartile. K15 retains up to 15 structural neighbours.")+
 source("Reference rules & limits","TOY-B · exposure quartile boundaries at "+d.peers.cuts.map(z=>fmt(z)).join(", ")+" MU. Ties stay in the lower band. K15 uses absolute log exposure distances within a factor of three. Missing ranks stay empty. Eight eligible peers are required. The midrank counts half of ties. Robust z uses scaled MAD, with an IQR fallback. Size matching alone cannot align business models.");
}
function trajectory(v){
 const w=small()?345:540,x=i=>46+i*(w-80)/4;
 const min=Math.floor(Math.min(...v))-1,max=Math.ceil(Math.max(...v))+1;
 const y=a=>180-(a-min)*156/(max-min);
 let a="";
 for(let j=0;j<=4;j++){const h=min+(max-min)*j/4;a+=line(32,y(h),w-24,y(h))+txt(28,y(h)+4,fmt(h,1),"end")}
 a+=line((x(0)+x(1))/2,16,(x(0)+x(1))/2,184);
 for(let j=0;j<2;j++){
  const color=j?"#974807":"#245aa0",series=[v[1],...v.slice(2+3*j,5+3*j)];
  a+=`<polyline points="${series.map((p,i)=>x(i+1)+","+y(p)).join(" ")}" fill="none" stroke="${color}" stroke-width="3" stroke-dasharray="${j?"6 4":"none"}"/>`;
  series.forEach((p,i)=>{a+=`<circle cx="${x(i+1)}" cy="${y(p)}" r="4" fill="${i===0?"#152f50":color}"><title>${pct(p)}</title></circle>`});
 }
 a+=`<path d="M${x(1)} ${y(v[1])-6}l6 6 -6 6 -6 -6z" fill="#007167"/><circle cx="${x(0)}" cy="${y(v[0])}" r="5" fill="#152f50"/>`;
 ["Actual","Open","Y1","Y2","Y3"].forEach((label,i)=>a+=txt(x(i),204,label));
 return svg(w,212,paths.map((z,i)=>z+" "+pct(v[i])).join(", "),a);
}
function stress(){
 const r=d.paths[s.key],v=r.path,j=Number(s.year),a=v[j+4],b=v[j+1];
 return tools(choose()+select("year","Inspect horizon",["1","2","3"],x=>"Year "+x))+
 stats([["Book actual",pct(v[0]),"Year 0 · separate"],["Restated opening",pct(v[1]),"Year 0 · scenario basis"],["Baseline · Y"+j,pct(b),"Conditional path"],["Adverse · Y"+j,pct(a),"Conditional path"]])+
 `<div class="split">${card("CET1 paths",`<div class="legend"><span><i class="blue"></i>Baseline · solid</span><span class="adverse"><i></i>Adverse · dashed</span></div>`+trajectory(v)+`<small>Open = restated opening. Both starting markers refer to year 0.</small>`,name(s.key)+" · CET1 (%)")}
 <div class="card spot"><span class="eyebrow">Horizon · Year ${j}</span><div><div class="big">${bp(100*(v[1]-a))}</div><small>Adverse depletion · D</small></div>
 <div class="row">Scenario gap · G<strong>${bp(100*(b-a))}</strong></div><div class="row">Baseline build-up · B<strong>${bp(100*(b-v[1]))}</strong></div>
 <p>G = B + D. A negative D means the adverse level is above the opening.</p></div></div>`+
 `<div class="two">${card("Capital and exposure",bars([r.capital,r.exposure,-r.D],["Capital","TREA","Change"],"bp")+`<p>Symmetric allocation · Signed change = −D. These are accounting contributions.</p>`,"Terminal year 3 · bp")}
 ${card("Depletion distribution",histogram(keys.map(k=>d.paths[k].D),r.D,"bp"),`Terminal year 3 · 100 paths · ${keys.filter(k=>d.paths[k].D<0).length} negative`)}</div>`+
 card("Check the opening",table(paths,[v.map(pct)],"CET1 levels for the selected institution"),`Using actual would give ${bp(r.actualD)} in year 3. Restated gives ${bp(r.D)}.`)+
 source("Scenario definitions",`TOY-S · ${r.rows[0]} through ${r.rows[7]}. D is opening less adverse, G is baseline less adverse and B is baseline less opening. One percentage point equals 100 bp. These conditional scenarios have no assigned probability.`);
}
function ols(){
 const o=d.ols, terms=["Intercept","Log TREA","NPL · pp"],a=o.coef;
 return stats([["Included",o.n+" / 100","DF "+o.df+" · Rank "+o.rank],["R²",fmt(o.r2,4),"Adjusted "+fmt(o.adjusted,4)],["Included mean",fmt(o.includedMean)+" bp","Adverse depletion"],["Excluded mean",fmt(o.excludedMean)+" bp",o.excluded.length+" omitted"]])+
 `<div class="two">${card("Estimated contrasts",bars([o.doubling,a[2].beta],["TREA ×2","NPL +1"],"bp",2,[[a[1].low*Math.LN2,a[1].high*Math.LN2],[a[2].low,a[2].high]])+`<p>Doubling opening exposure changes the fitted value by ${bp(o.doubling)}. Both comparisons hold the other covariate fixed.</p>`,"Change in D · bp · 95% HC3 intervals")}
 ${card("Who enters the sample?",`<div class="facts">${o.flow.map((x,i)=>`<div class="row"><span>${["Complete scenarios","Eligible loan ratio","Consistent opening sources"][i]}</span><strong>${x}</strong></div>`).join("")}</div>`+note("Excluded less included mean = "+bp(o.excludedMean-o.includedMean)+". A difference alone cannot establish slope bias."))}</div>`+
 card("Coefficient estimates",table(["Term","Estimate","HC3 SE","t","p","95% interval","Delete-one range"],a.map((r,i)=>[terms[i],sign(r.beta,3),fmt(r.se,3),fmt(r.t,3),fmt(r.p,4),fmt(r.low)+" to "+fmt(r.high),fmt(r.omit_min)+" to "+fmt(r.omit_max)]),"OLS results"),
 "Fixed OLS · Year 3 depletion in bp on log opening TREA in MU and book NPL in percentage points.")+
 note(`Using actual instead of restated would give ${fmt(o.actualMean)} bp of mean depletion for the included sample. The outcome is conditional. HC3 addresses heterogeneous variance, leaving selection, endogeneity and dependence open.`)+
 source("Method & diagnostics",`The standard error uses a leverage-adjusted covariance and a t reference with ${o.df} degrees of freedom. Largest leverage ${fmt(Math.max(...o.leverage),3)}. Largest Cook distance ${fmt(Math.max(...o.cook),3)}. Condition number ${fmt(o.cond,1)}. The coefficients describe this artificial design only.`);
}
function ml(){
 const f=d.ml,z=f.examples[s.key]?.[s.design],u=z?.models[s.model],p=u?.panels,labels=metrics.slice(0,Number(s.design.at(-1)));
 const summary=f.summary[s.budget],models=["M0","M1","M2","M3"];
 const modelNames={"M0":"Root mean square","M1":"Financial KNN","M2":"Isolation Forest","M3":"Local Outlier Factor"};
 return tools(choose()+select("design","Representation",["RAW-2","RAW-3","Q4-2","Q4-3"])+select("model","Score",models,k=>k+" · "+modelNames[k]))+
 (f.warnings.length||f.withheld.length?note("Calculation warnings or withheld scores. Review the synthetic output before interpretation."):"")+
 (!u?note("Profile unavailable for this feature set. Check the loan reporting state or use two indicators."):
 stats([["Held-out score",fmt(u.score,4),s.model+" · Fold "+z.fold],["Panel A baseline",fmt(p[0].base,4),"Five reference donors"],["Panel B baseline",fmt(p[1].base,4),"Five different donors"],["Attribution games",f.games,"Across all held queries"]])+
 `<div class="two">${card("Feature contributions",bars(p[0].phi,labels,"score units",3)+`<small>Panel A · Contribution to the selected score. Zero means no net allocation.</small>`,name(s.key)+" · "+modelNames[s.model])}
 ${card("Background sensitivity",table(["Feature","Panel A","Panel B"],labels.map((n,i)=>[n,sign(p[0].phi[i],4),sign(p[1].phi[i],4)]),"Shapley allocations")+`<p>Baseline + contributions = ${fmt(p[0].base+sum(p[0].phi),4)} in A and ${fmt(p[1].base+sum(p[1].phi),4)} in B.</p>`,`Repeat 1 · Fold ${z.fold} · Exact marginal Shapley`)}</div>`)+
 note(`Higher means more unusual within a scoring function. Across ${f.games} matched games the leading feature set changes ${f.changes} times with the donor panel. Attribution does not establish cause.`)+
 card("Review list overlap",tools(seg("budget",["5","10","15"],"Review budget"))+
 table(["Change","Pairs","Common n","Lower quartile","Median J","Upper quartile","Unavailable"],Object.entries(summary).map(([label,r])=>[label,r.pairs,r.support?.join("–")||"—",fmt(r.q1,3),fmt(r.median,3),fmt(r.q3,3),r.missing]),"Common support Jaccard"),
 "Five folds × three repeats · Each pair is re-ranked on its intersection. Select a share of profiles including boundary ties.")+
 source("Models & support","RAW uses reference medians and interquartile ranges. Q4 uses robust deviations within exposure quartiles. Two features are CET1 and leverage. Three add eligible NPL. M0 is RMS, M1 uses ten financial neighbours, M2 uses 200 isolation trees and M3 uses 15-neighbour novelty. Compare overlap within the selected budget. Jaccard divides intersection by union. Repeated folds reuse institutions. There is no default label or out-of-time test.");
}
function guide(){
 const items=[
 ["01","Data lineage","The teaching ledger has 100 fictional institutions in four invented zones. TOY-B holds opening balances. TOY-S has one actual, one restated and six hypothetical scenario rows per institution. Source IDs lead to the generator in the software package."],
 ["02","Denominators","CET1 and leverage have distinct numerators and exposures. NPL uses gross impaired loans over gross loans in scope. A reported zero remains zero. Missing values, scope exclusions and zero denominators have separate states."],
 ["03","Reference choices","ALL excludes the target. Q4 matches a TREA quartile. K15 matches nearby exposure scale. A change in sign need only reflect a change in comparator. The data cannot establish capital adequacy."],
 ["04","Conditional paths","Restated is the starting basis. The baseline and adverse paths illustrate a teaching scenario over three years. The capital and exposure contributions split their interaction equally."],
 ["05","Uncertainty","The fixed regression is an association in synthetic balances. The anomaly functions measure unusualness relative to their inputs. Reproducibility does not establish predictive accuracy or independent validation."],
 ["06","Use boundary","Independent student research with AI-assisted implementation and checks. No external data or live connections. No institutional affiliation or endorsement. No decisions, investment advice or predictions about real institutions."]];
 return `<div class="two">${items.map(([i,t,b])=>`<article class="card prose"><div class="eyebrow">${i}</div><h2>${t}</h2><p>${b}</p></article>`).join("")}</div>`+note("All inputs and results were generated for this example. The synthetic choices are teaching conventions. No empirical research material is embedded.");
}
const views={indicators,data:quality,peers,stress,ols,ml,guide};
function render(){
 nav.innerHTML=Object.entries(screens).map(([k,a],i)=>`${i===0?"<small>Explore</small>":i===4?"<small>Research</small>":i===6?"<small>Reference</small>":""}<button data-go="${k}" ${s.page===k?'aria-current="page"':""}>${icon(k)}${a[0]}</button>`).join("");
 nav.insertAdjacentHTML("beforeend",select("page","Section",Object.keys(screens),k=>screens[k][0]));
 const [_,heading,subtitle]=screens[s.page];
 main.innerHTML=`<div class="lead"><div><span class="eyebrow">Synthetic lab   /   ${s.page==="guide"?"Reference":"Year 0 cohort"}</span><h1>${heading}</h1><p>${subtitle}</p></div>${s.page!=="guide"?`<button class="action" id="reset">${icon("reset")}Reset view</button>`:""}</div>`+views[s.page]()+`<footer class="foot">Synthetic data · Independent educational research · No institutional endorsement</footer>`;
}
function fail(){
 nav.replaceChildren();
 main.innerHTML='<div class="err" role="alert">Demo unavailable. The local payload could not be verified or displayed. Check the packaged files and reopen the original build.</div>';
}
function redraw(selector,top=false){
 try{
  const prior=scrollY;render();if(!top)window.scrollTo(0,prior);
  if(top){window.scrollTo(0,0);main.focus({preventScroll:true})}
  else if(selector)$(selector)?.focus({preventScroll:true});
 }catch{fail()}
}
async function start(){
 try{
  const node=$("#data"),bytes=new TextEncoder().encode(node.textContent);
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),n=>n.toString(16).padStart(2,"0")).join("");
  if(node.dataset.sum!==digest)throw Error();
  d=JSON.parse(node.textContent);
  keys=Object.keys(d.banks);
  if(keys.length!==100||d.version!=="toy-v1"||!keys.every((k,i)=>k==="SIM-"+String(i+1).padStart(3,"0")&&name(k)==="Demo Bank "+k.slice(4)))throw Error();
  const urlKey=k=>({ml:"anomaly",ols:"econometrics",guide:"methods"})[k]||k;
  function route(){
   const hash=location.hash.slice(1);
   s.page=Object.keys(screens).find(k=>urlKey(k)===hash||hash===k)||"indicators";
   redraw(null,true);
  }
  if("scrollRestoration" in history)history.scrollRestoration="manual";
  window.addEventListener("hashchange",route);
  if(location.hash)route();else render();
  document.addEventListener("click",ev=>{
   const b=ev.target.closest("button");if(!b)return;
   const a=b.dataset;
   if(a.go){if(location.hash==="#"+urlKey(a.go))route();else location.hash=urlKey(a.go)}
   else if(b.id==="reset"){s={...initial,page:s.page};redraw("#reset")}
   else if(a.prop){s[a.prop]=a.value;s.offset=0;redraw(`[data-prop="${a.prop}"][data-value="${a.value}"]`)}
   else if(a.target){s.key=a.target;redraw(`[data-target="${CSS.escape(a.target)}"]`)}
   else if(a.move){s.offset+=Number(a.move);redraw(`[data-move="${a.move}"]:not(:disabled)`)}
  });
  document.addEventListener("change",ev=>{
   const el=ev.target;if(!el.dataset.field)return;
   if(el.id==="page"){location.hash=urlKey(el.value);return}
   s[el.dataset.field]=el.value;s.offset=0;redraw("#"+el.id,el.id==="page");
  });
  document.addEventListener("input",ev=>{
   if(ev.target.id!=="search")return;
   const pos=ev.target.selectionStart;s.text=ev.target.value;s.offset=0;redraw("#search");
   $("#search").setSelectionRange(pos,pos);
  });
  window.matchMedia("(max-width:649px)").addEventListener("change",()=>redraw(null));
 }catch{fail()}
}
start();
