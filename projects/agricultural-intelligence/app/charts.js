/* Small SVG charts deliberately use the same numeric rows as the tables. */
'use strict';
window.ChartView = (() => {
  const green = '#08644e', navy = '#24445c', rust = '#a9472c', teal = '#258481';
  const finite = Number.isFinite;
  const escape = value => String(value).replace(/[&<>"']/g, ch =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch]);
  const number = (n, digits=2) => !finite(n) ? '—' : new Intl.NumberFormat('en-US', {
    maximumFractionDigits:digits, minimumFractionDigits:digits
  }).format(n);
  const usd = (n, digits=2) => finite(n) ? (n<0?'−':'')+'$'+number(Math.abs(n),digits) : '—';
  function compact(n) {
    if (!finite(n)) return '—';
    const v = Math.abs(n);
    return (n<0?'−':'')+'$'+(v>=1e6 ? number(v/1e6,2)+'m' : v>=1000 ? number(v/1e3,1)+'k' : number(v,v<10?2:0));
  }
  const pct = (n,digits=1) => finite(n) ? number(n*100,digits)+'%' : '—';
  function month(date, short=false) {
    if (!date || !/^\d{4}-\d{2}/.test(date)) return '—';
    return new Date(date.slice(0,7)+'-01T12:00:00Z').toLocaleDateString('en-US',{
      month:'short',year:short?'2-digit':'numeric', timeZone:'UTC'
    });
  }
  const empty = reason => '<p class="empty">'+escape(reason)+'</p>';
  function scale(values,n=5) {
    const low = Math.min(...values), high = Math.max(...values);
    const raw = (high-low || Math.abs(high) || 1)/n;
    const order = 10**Math.floor(Math.log10(raw));
    const step = [1,2,2.5,5,10].find(x => order*x>=raw) * order;
    const a = Math.floor(low/step) - (low===high ? 1:0);
    const b = Math.ceil(high/step) + (low===high ? 1:0);
    return Array.from({length:b-a+1},(_,i) => (a+i)*step);
  }
  const svg = (w,h,title,content) => '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+
    '" role="img" aria-label="'+escape(title)+'"><title>'+escape(title)+'</title>'+content+'</svg>';
  const txt = (x,y,s,anchor='start',attr='') => '<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" '+attr+'>'+escape(s)+'</text>';
  const stroke = (x,y,x2,y2,attr='') => '<line x1="'+x+'" y1="'+y+'" x2="'+x2+'" y2="'+y2+'" '+attr+'/>';
  const box = (x,y,w,h,fill,title='') => '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'"><title>'+escape(title)+'</title></rect>';
  const dot = (x,y,c,r=3) => '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="#fff" stroke-width="1.6"/>';
  const path = pts => pts.map(row=>row.map(v=>v.toFixed(2)).join(',')).join(' ');
  const sectionName = name => '<span>'+escape(name)+'</span>';
  const swatch = (color,name,region=false) => '<span><i class="'+(region?'band':'')+'" style="background:'+color+'"></i>'+escape(name)+'</span>';
  const small = () => matchMedia('(max-width: 620px)').matches;

  // A missing value breaks a line. Intervals also stop at the first gap.
  function runs(rows,valid) {
    const output=[];
    let current=[];
    rows.forEach((r,i)=>{
      if (valid(r)) current.push([r,i]);
      else if (current.length) { output.push(current); current=[]; }
    });
    if (current.length) output.push(current);
    return output;
  }
  function series(rows, lines, {band, title, format=usd, zero=false, dates=true}={}) {
    const fields = [...lines.map(x=>x.key), ...(band ? [band.low,band.high] : [])];
    const raw = rows.flatMap(row=>fields.map(k=>row[k])).filter(finite);
    if (!raw.length) return empty('No matched observations for this selection.');
    if (zero) raw.push(0);
    const mobile=small(), W=mobile?360:710,H=mobile?250:274,L=mobile?59:68,R=W-16,T=15,B=H-35;
    const ticks=scale(raw), lo=ticks[0],hi=ticks.at(-1);
    const x=i=>L+(R-L)*(rows.length===1 ? .5:i/(rows.length-1));
    const y=v=>B-(B-T)*(v-lo)/(hi-lo);
    let pen=ticks.map(v=>stroke(L,y(v),R,y(v),'class="'+(Math.abs(v)<1e-10?'zero':'gridline')+'"')+
      txt(L-10,y(v)+4,format(v),'end')).join('');
    const n=Math.min(rows.length,mobile?3:6);
    for (let t=0;t<n;t++) {
      const i=n===1?0:Math.round(t*(rows.length-1)/(n-1));
      pen+=txt(x(i),B+24,dates?month(rows[i].date,true):rows[i].date,
        t===0?'start':t===n-1?'end':'middle');
    }
    if (band) {
      const groups = runs(rows,r=>finite(r[band.low])&&finite(r[band.high]));
      for (const subset of groups) {
        const points = subset.map(([r,i])=>[x(i),y(r[band.high])])
          .concat([...subset].reverse().map(([r,i])=>[x(i),y(r[band.low])]));
        if(subset.length>1) pen+='<polygon points="'+path(points)+'" fill="#c8e6db" fill-opacity="0.78"/>';
        else pen+=stroke(...points[0],...points[1],'stroke="#82baa9" stroke-width="6"');
      }
    }
    for (const line of lines) {
      for (const subset of runs(rows,r=>finite(r[line.key]))) {
        const points=subset.map(([r,i])=>[x(i),y(r[line.key])]);
        if (points.length>1) pen+='<polyline points="'+path(points)+'" stroke="'+line.color+'" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-width="2.6" '+(line.dashed?'stroke-dasharray="6 4"':'')+'/>';
        pen+=dot(...points.at(-1),line.color,4);
      }
    }
    const width=(R-L)/Math.max(1,rows.length-1);
    pen+='<g class="points">';
    rows.forEach((r,i)=>{
      const vals=lines.filter(l=>finite(r[l.key])).map(l=>l.name+' '+format(r[l.key]));
      if (band && finite(r[band.low]) && finite(r[band.high])) vals.push(band.name+' '+format(r[band.low])+' to '+format(r[band.high]));
      const desc=[dates?month(r.date):r.date,...vals].join('  ·  ');
      pen+='<g data-tip="'+escape(desc)+'">'+stroke(x(i),T,x(i),B,'class="guide"')+
        lines.filter(l=>finite(r[l.key])).map(l=>dot(x(i),y(r[l.key]),l.color,4)).join('')+
        box(Math.max(L,x(i)-width/2),T,rows.length===1?width:(i===0||i===rows.length-1?width/2:width),B-T,'transparent')+'</g>';
    });
    pen+='</g>';
    return '<div class="series"><div class="legend">'+lines.map(l=>swatch(l.color,l.name)).join('')+
      (band?swatch('#c8e6db',band.name,true):'')+'</div>'+svg(W,H,title,pen)+
      '<div class="scrub"><input type="range" aria-label="Inspect chart by month" value="'+(rows.length-1)+'" min="0" max="'+(rows.length-1)+'"><output></output></div></div>';
  }

  function bindCharts(root) {
    for (const node of root.querySelectorAll('.series')) {
      const slider=node.querySelector('input[type=range]'),out=node.querySelector('output');
      const points=[...node.querySelectorAll('[data-tip]')];
      let last;
      function show(i) {
        if(last) last.classList.remove('active');
        last=points[i];
        if(!last)return;
        last.classList.add('active');
        slider.value=String(i);
        slider.setAttribute('aria-valuetext',last.dataset.tip);
        out.textContent=last.dataset.tip;
      }
      points.forEach((point,i)=>point.addEventListener('pointerenter',()=>show(i)));
      slider.addEventListener('input',()=>show(slider.value));
      show(slider.value);
    }
  }
  // Entries are signed changes. Endpoints share the same baseline and units.
  function waterfall(base,changes,{start='Model baseline',end='Forecast',title,format=usd}={}) {
    if (![base,...changes.map(d=>d.value)].every(finite)) return empty('The bridge needs complete driver data.');
    const rows=[{name:start,from:0,to:base,total:true}];
    for(const c of changes)rows.push({name:c.name,from:rows.at(-1).to,to:rows.at(-1).to+c.value});
    rows.push({name:end,from:0,to:rows.at(-1).to,total:true});
    const mobile=small(),W=mobile?357:660,L=mobile?127:182,R=W-(mobile?84:110),dy=mobile?34:37,H=rows.length*dy+6;
    const a=Math.min(...rows.map(r=>r.to),0),b=Math.max(...rows.map(r=>r.to),0);
    const x=v=>L+(R-L)*(v-a)/(b-a||1);
    let pen=stroke(x(0),3,x(0),H-4,'class="zero"');
    rows.forEach((r,i)=>{
      const delta=r.to-r.from,top=i*dy+6;
      const ink=r.total?navy:delta<0?rust:green;
      const amount=!r.total && delta>0?'+'+format(delta):format(delta);
      const label=r.name.length>(mobile?19:25)?r.name.slice(0,mobile?17:23)+'…':r.name;
      pen+='<g><title>'+escape(r.name+' '+amount)+'</title>'+txt(0,top+15,label,'start')+
        box(Math.min(x(r.from),x(r.to)),top,Math.max(0.7,Math.abs(x(r.to)-x(r.from))),21,ink,r.name+' '+amount)+
        txt(W-1,top+15,amount,'end','style="fill:'+ink+';font-weight:650"')+'</g>';
      if(i<rows.length-1)pen+=stroke(x(r.to),top+21,x(r.to),top+dy,'stroke="#7a918c" stroke-dasharray="2 2"');
    });
    return '<div class="bridge">'+svg(W,H,title,pen)+'</div>';
  }

  function bars(rows,format=usd) {
    const valid=rows.filter(r=>finite(r.value));
    if(!valid.length)return empty('No estimates are available for this comparison.');
    const a=Math.min(0,...valid.map(x=>x.value)),b=Math.max(0,...valid.map(x=>x.value)),span=b-a||1;
    return '<div class="bars">'+valid.map(r=>'<div><span>'+escape(r.name)+'</span><div class="bar-area"><i style="left:'+100*(-a/span)+'%"></i><b style="left:'+100*((Math.min(0,r.value)-a)/span)+'%;width:'+100*(Math.abs(r.value)/span)+'%;background:'+(r.color|| (r.value<0?rust:green))+'"></b></div><strong>'+escape(format(r.value))+'</strong></div>').join('')+'</div>';
  }

  function histogram(values, title, threshold=0) {
    const data=values.filter(finite);
    if(!data.length)return empty('No simulated paths available.');
    const W=small()?350:620,H=214,L=36,R=W-10,B=175,T=18;
    const n=small()?16:24;
    const a=Math.min(...data),b=Math.max(...data);
    if(a===b)return empty('Every simulated draw gives the same monthly operating result of '+usd(a)+'.');
    const lo=a, hi=b;
    const buckets=Array(n).fill(0);
    data.forEach(v=>buckets[Math.min(n-1,Math.floor(n*(v-lo)/(hi-lo)))]++);
    const peak=Math.max(...buckets),dh=(B-T)/peak,w=(R-L)/n;
    let pen=stroke(L,B,R,B,'class="zero"')+stroke(L,T,R,T,'class="gridline"')+
      txt(L-5,T+4,pct(peak/data.length,0),'end')+txt(L-5,B,'0%','end');
    buckets.forEach((count,i)=>{
      const left=lo+(hi-lo)*i/n,right=lo+(hi-lo)*(i+1)/n;
      pen+=box(L+i*w+1,B-count*dh,w-2,count*dh,right<=threshold?rust:left>=threshold?green:'#8c9c85',
        compact(left)+' to '+compact(right)+' · '+pct(count/data.length));
    });
    if (threshold>=lo && threshold<=hi) {
      const x=L+(threshold-lo)*(R-L)/(hi-lo);
      pen+=stroke(x,T,x,B,'stroke="#162f49" stroke-dasharray="3 3"')+txt(x,T-4,compact(threshold),'middle');
    }
    pen+=txt(L,H-14,compact(lo))+txt((R+L)/2,H-14,compact((lo+hi)/2),'middle')+txt(R,H-14,compact(hi),'end');
    return svg(W,H,title,pen);
  }
  return {escape,number,usd,pct,compact,month,series,bars,waterfall,bindCharts,histogram,empty,green,navy,rust,teal};
})();
