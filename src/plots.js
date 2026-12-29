"use strict";
function nice(value){
 const base=10**Math.floor(Math.log10(Math.max(value,1e-8)));
 return [1,2,2.5,5,10].find(n=>base*n>=value-1e-10)*base;
}
function ticks(values,n=5,symmetric=false){
 let a=Math.min(...values), b=Math.max(...values);
 if(symmetric){b=Math.max(Math.abs(a),Math.abs(b),1);a=-b}
 if(a===b){a-=1;b+=1}
 const step=nice((b-a)/n),lo=Math.floor(a/step)*step,hi=Math.ceil(b/step)*step;
 return {lo,hi,values:Array.from({length:Math.round((hi-lo)/step)+1},(_,i)=>Number((lo+i*step).toFixed(6)))};
}
const normal=t=>t.normalize("NFKD").replace(/\p{M}/gu,"").toLowerCase().trim().replace(/\s+/g," ");
function hist(xs,mark,unit,zoom=false){
 const stress=unit==="bp";
 const left=stress?Math.min(0,100*Math.floor(Math.min(...xs)/100)):0;
 const step=stress?100:zoom?2:s.metric==="CET1"?25:.5;
 const values=xs.filter(x=>!zoom||x<=40),extra=xs.length-values.length;
 const tail=zoom?`<div class="tail"><b>${values.length} / ${xs.length}</b> in 0–40% · ${extra} above 40% · <button class="link" data-prop="zoom" data-v="Full range">View full range</button></div>`:"";
 if(!values.length)return tail+note(xs.length?"No eligible ratios in this window. Select Full range to see the tail.":"No eligible observations in this selection.");
 const count=zoom?20:Math.max(1,Math.ceil((Math.max(...values)-left)/step));
 const bins=Array(count).fill(0),idx=x=>Math.min(count-1,Math.floor((x-left)/step));
 for(const x of values)bins[idx(x)]++;
 const w=small()?(zoom?388:340):620,h=246,base=202,x0=34,dx=(w-x0-22)/count,top=Math.max(...bins);
 const stride=zoom?4:Math.ceil(count/(stress?5:small()?5:9)),selected=mark!=null&&(!zoom||mark<=40)?idx(mark):-1;
 const scale=nice(top/3),lim=scale*Math.ceil(top/scale),y=v=>base-169*v/lim;
 let g="",rows=[];
 for(let n=0;n<=lim;n+=scale)g+=rule(x0,y(n),w-16,y(n))+xy(x0-7,y(n)+4,n,"end");
 for(let i=0;i<count;i++){
  const n=bins[i],mid=x0+(i+.5)*dx,a=left+i*step;
  const label=`[${a}, ${a+step}${i===count-1?"]":")"} ${unit}`;
  rows.push([label,n]);
  if(n){
   g+=`<rect class="${selected===i?"hit":"bar"}" x="${mid-.39*dx}" y="${y(n)}" width="${.78*dx}" height="${base-y(n)}"><title>${label} · ${n} institutions</title></rect>`;
   if(base-y(n)<3)g+=`<circle cx="${mid}" cy="${y(n)}" r="2" fill="#102540"/>`;
   g+=xy(mid,y(n)-6,n,"middle","value");
  }
  if(i%stride===0&&count-i>=stride*.74)g+=xy(x0+i*dx,base+31,a);
 }
 g+=xy(x0+count*dx,base+31,left+step*count);
 return tail+svg(w,h,"Distribution by "+unit+" · vertical axis in institutions",g)+
 `<small>Band width ${step} ${unit==="%"?"pp":"bp"} · lower boundary included, last band closed. Numbers show counts. A dot marks very small bars.</small><details><summary>Band counts · ${values.length} observations</summary>${table(["Band ("+unit+")","Groups"],rows,"Band counts")}</details>`;
}
function pathChart(a){
 const w=small()?340:610,x=i=>45+(w-75)*i/4;
 const z=ticks(a,5),y=v=>213-177*(v-z.lo)/(z.hi-z.lo);
 let p="";
 for(const n of z.values)p+=rule(38,y(n),w-14,y(n))+xy(31,y(n)+4,n,"end");
 p+=rule((x(0)+x(1))/2,23,(x(0)+x(1))/2,218);
 for(let j=0;j<2;j++){
  const vals=[a[1],...a.slice(2+3*j,5+3*j)],colour=j?"#974807":"#245aa0";
  p+=`<polyline points="${vals.map((v,i)=>x(i+1)+","+y(v)).join(" ")}" fill="none" stroke="${colour}" stroke-width="2.7" stroke-dasharray="${j?"7 4":"none"}"/>`;
  vals.slice(1).forEach((v,i)=>p+=`<circle cx="${x(i+2)}" cy="${y(v)}" fill="${colour}" r="4"><title>${2025+i} ${j?"adverse":"baseline"} · ${pct(v)}</title></circle>`);
 }
 p+=`<circle cx="${x(0)}" cy="${y(a[0])}" r="5" fill="#102540"/><path d="M${x(1)} ${y(a[1])-6}l6 6 -6 6 -6 -6z" fill="#006d65"/>`;
 ["Actual","Opening","2025","2026","2027"].forEach((t,i)=>p+=xy(x(i),238,t));
 return svg(w,255,"CET1 (%). Actual, restated, baseline 2025 to 2027, adverse 2025 to 2027. "+a.map(pct).join(", "),p);
}
function bridge(r){
 const w=small()?340:492,x=i=>w*(i+.5)/3,vert=[0,r.c,-r.d],ys=ticks(vert,4),y=t=>161-(t-ys.lo)/(ys.hi-ys.lo)*128;
 let g=rule(8,y(0),w-8,y(0),"axis")+xy(10,18,"Signed change · bp","start","value");
 const rows=[["Capital",0,r.c],["TREA",r.c,-r.d],["Change",0,-r.d]];
 for(let i=0;i<3;i++){
  const [title,a,b]=rows[i],u=x(i),bar=w/6;
  g+=`<rect x="${u-bar/2}" y="${Math.min(y(a),y(b))}" width="${bar}" height="${Math.abs(y(b)-y(a))}" fill="${["#245aa0","#087369","#102540"][i]}"><title>${title} · ${bp(b-a)}</title></rect>`;
  if(i<2)g+=rule(u+bar/2,y(b),x(i+1)-bar/2,y(b),"axis");
  if(Math.abs(y(a)-y(b))<2)g+=rule(u-bar/2,y(b),u+bar/2,y(b),"axis");
  g+=xy(u,186,title)+xy(u,205,bp([r.c,r.t,-r.d][i]),"middle","value");
 }
 return `<div class="bridge">${svg(w,220,rows.map(([t,a,b])=>t+" "+bp(b-a)).join(", "),g)}</div>`+
 table(["Capital","TREA","Change"],[[bp(r.c),bp(r.t),bp(-r.d)]],"Bridge contributions, bp");
}
function cloud(keys,paired){
 const initialKey=paired?s.target:s.bank;
 const data=keys.map(k=>{
  const row=paired?peer[s.metric][k]:st[k],a=paired?row.Q4.g:row.d,b=paired?row.K15.g:row.g;
  return {k,a,b,flip:paired&&a*b<0};
 });
 const xdata=data.map(o=>o.a),ydata=data.map(o=>o.b);
 const zoomed=paired&&s.scale==="Detail",cutoff=s.metric==="CET1"?1000:200;
 const X=zoomed?ticks([-cutoff,cutoff],5,true):ticks(paired?xdata.concat(ydata):[0,...xdata],paired?6:4,paired),Y=paired?X:ticks([0,...ydata],5);
 const size=small()?260:344,l=56,t=16,base=size+t;
 const x=a=>l+size*(a-X.lo)/(X.hi-X.lo), y=a=>base-size*(a-Y.lo)/(Y.hi-Y.lo);
 let draw="";
 for(const v of X.values)draw+=rule(x(v),t,x(v),base,v?"tick":"zero")+xy(x(v),base+34,v);
 for(const v of Y.values)draw+=rule(l,y(v),l+size,y(v),v?"tick":"zero")+xy(l-9,y(v)+4,v,"end");
 if(paired) draw+=rule(l,base,l+size,t,"equal");
 let pin="",visible=0;
 const tag=o=>`${safe(o.k)} · ${paired?"Q4":"D"} ${bp(o.a)} · ${paired?"K15":"G"} ${bp(o.b)}${paired?` · Q4 n=${peer[s.metric][o.k].Q4.n} · K15 n=${peer[s.metric][o.k].K15.n}`:""}`;
 for(const o of data){
  if(zoomed&&Math.max(Math.abs(o.a),Math.abs(o.b))>cutoff)continue;
  visible++;
  let xx=x(o.a),yy=y(o.b);
  draw+=`<g data-point="${safe(o.k)}"><title>${tag(o)}</title>${o.flip?`<path d="M${xx} ${yy-5.8}l5.8 5.8 -5.8 5.8 -5.8 -5.8z" fill="#007167"/>`:`<circle cx="${xx}" cy="${yy}" r="3.7" fill="#43649a"/>`}</g>`;
  if(o.k===initialKey)pin=`<circle cx="${xx}" cy="${yy}" r="8" fill="none" stroke="#102540" stroke-width="2.3" pointer-events="none"/>`;
 }
 const current=data.find(o=>o.k===initialKey);
 const axes=paired?["Q4 gap","K15 gap"]:["Depletion","Scenario gap"];
 const legend=paired?`<div class="leg"><span>● Same side or tie</span><strong>◆ Sign reversal</strong><span>Dashed diagonal · equal gaps</span></div>`:"";
 const opts=keys.map(k=>`<option ${k===initialKey?"selected":""}>${safe(k)}</option>`).join("");
 return (paired?seg("scale",["Full extent","Detail"],"Common axis range"):"")+legend+(zoomed?`<small>Detail ±${cutoff} bp · ${visible}/${keys.length} visible · ${keys.length-visible} outside. Full extent shows all groups.</small>`:"")+`<div class="point-panel"><p class="y-axis">↑ ${axes[1]} (bp)</p><div id="plot" tabindex="0" role="group" aria-label="Select institution using arrow keys, Home or End. Tab for the list.">${svg(size+l+29,size+68,axes.join(" versus ")+" in basis points",draw+pin)}</div><p class="x-axis">${axes[0]} (bp) →</p></div>
 <div class="pin" aria-live="polite">${current?tag(current)+(!pin?" · Outside detail window":"")+(current.flip?" · Sign reversal":""):safe(initialKey)+" · Comparison unavailable"}</div>
 <label class="picker">${paired?"Select an institution on common support":"Select a participant in view"}<select id="pointList">${current?"":'<option value="">Choose a point</option>'}${opts}</select></label>
 <details><summary>All comparable observations (${keys.length})</summary>${table(["Institution",...axes],data.map(o=>[`<button data-from-list="${safe(o.k)}" class="link">${safe(o.k)}</button>`,bp(o.a),bp(o.b)]),"Scatter values in basis points")}</details>`;
}
function selectionBox(){
 const u=study,delta=u.excluded_bp-u.included_bp;
 const bar=(n,label,v)=>`<div class="comparebar"><span>${label} · ${n}/64</span><svg width="100%" height="13" viewBox="0 0 600 13" preserveAspectRatio="none" aria-hidden="true"><rect width="600" height="13" fill="#e1e9ee"/><rect width="${v}" height="13" fill="${n===47?"#007167":"#245aa0"}"/></svg><b>${num(v)} bp</b></div>`;
 return card("Selection matters in retrospective inference",
 bar(u.included,"Included",u.included_bp)+bar(u.excluded,"Excluded",u.excluded_bp)+
 `<small>Mean adverse depletion · common scale from 0 to 600 bp</small><p>Excluded banks have <b>${bp(delta)}</b> higher mean depletion. The contrast is observable. It cannot establish the direction of any coefficient bias.</p><small>Source: both 2025 EBA exercises · author calculations. <a href="../research/EBRM_Working_Paper.pdf#page=12">Read the sample analysis ↗</a></small>`,
 "Full roster · 2027 endpoint · unaffected by domicile or horizon");
}
