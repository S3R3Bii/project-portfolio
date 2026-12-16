/* The source snapshot is a read-only, generated input. All controls below work offline. */
'use strict';
(() => {
  const D = window.STUDY;
  const { escape: e, usd, number: num, compact, pct, month, bars, series, bindCharts, waterfall,
    histogram, empty, green, navy, rust, teal } = window.ChartView;
  const $ = id => document.getElementById(id);
  const valid = Number.isFinite;
  const page = $('workspace');
  const titles = {
    overview: ['Executive overview','Overview','M3 3h7v7H3zM14 3h7v4h-7zM3 14h7v7H3zM14 11h7v10h-7z'],
    forecasts: ['Financial forecasting','Forecasts','M3 3v18h18M6 15l5-6 4 3 6-8M16 4h5v5'],
    drivers: ['Model explainability','Drivers','M3 5h12v3H3zM3 11h18v3H3zM3 17h7v3H3z'],
    finance: ['Financial planning & analysis','FP&A','M4 3h16v18H4zM4 9h16M4 15h16M11 9v12'],
    scenarios: ['Scenario laboratory','Scenarios','M3 6h3m5 0h10M3 12h10m5 0h3M3 18h6m5 0h7M6 4h5v4H6zM13 10h5v4h-5zM9 16h5v4H9z'],
    review: ['Analyst review','Analyst review','M9 5H5v16h14V5h-4M9 3h6v4H9zM8 13l3 3 5-6'],
    governance: ['Model governance','Governance','M12 2l8 3v7c0 5-3 8-8 10-5-2-8-5-8-10V5zM8 12l3 3 5-6']
  };
  const modelNames = {
    naive:'Persistence', seasonal:'Seasonal naïve', mean3:'Three-month mean', ets:'Exponential smoothing',
    ridge:'Direct ridge', ml:'Random forest', components:'Component ridge', rule:'Business rule',
    override:'Flagged substitution', ensemble:'Equal blend'
  };
  const featureNames = {
    spread:'Last spread',mean3:'3-month mean',mean12:'12-month mean',change1:'1-month change',
    change3:'3-month change',vol6:'6-month volatility',beans:'Soybean price',meal:'Meal price',
    oil:'Oil price',gas:'Natural gas',crude:'Crude oil',sin:'Season · sine',cos:'Season · cosine'
  };
  const signals = {
    wide:['Wide forecast range','80% band spans more than $2.00/bu. Check the exposure under the lower endpoint.'],
    unstable:['Changing explanation','Moving between forest fits shifts attributions by more than $0.50/bu in total. Compare the same inputs under each fit.'],
    relationship:['Large monthly swing','The latest spread change exceeds two historical standard deviations of changes. Verify the component quotes.'],
    extreme:['Unusual spread','The spread is more than two standard deviations from its training mean. Check for a market or quotation change.'],
    break:['Quotation change','A quote definition changed within six observations. Confirm that the delivery points still match the business exposure.'],
    disagreement:['Models disagree','ML and persistence differ by more than $0.50/bu. Ask which input justifies the departure.'],
    drift:['Recent bias','Average signed error over six matured ML forecasts exceeds $0.50/bu in magnitude. Recheck fit and input timing.']
  };
  const state = { h:1, model:'ml', period:36, inspect:null, drivers:6, queue:'recent',
    reviewTarget:null, case:'Base', assumptions:{}, view:'' };
  const timestamp = v => v ? String(v).slice(0,10) : 'Unavailable';
  const sign = n => !valid(n)?'':n<0?'negative':n>0?'positive':'';
  const signed = (v,format=usd) => (v>0?'+':'')+format(v);
  const bushels = n => valid(n)?num(n,0)+' bu':'—';
  const threshold = 1.40;
  const flagKeys = row => String(row?.flags||'').split('|').map(x=>x.trim()).filter(Boolean);
  const flagLabel = key => signals[key]?.[0] || key;
  const mean = values => {
    const a=values.filter(valid);
    return a.length?a.reduce((s,x)=>s+x,0)/a.length:null;
  };
  function offset(date,k) {
    const t = new Date(date+'-01T12:00:00Z');
    t.setUTCMonth(t.getUTCMonth()+k);
    return t.toISOString().slice(0,7);
  }
  const short = (name) => featureNames[name] || name;
  const workbook = '<a class="button alt" href="../release/Planning.xlsx" download>Excel workbook</a>';
  const pill = (text,kind='') => `<span class="pill ${kind}">${e(text)}</span>`;
  const notice = (body,kind='') => `<div class="notice ${kind}">${body}</div>`;
  const action = (id,label,kind='') => `<button type="button" class="${kind}" data-go="${id}">${e(label)}</button>`;
  const intro = (title,subtitle='') => `<div class="panel-title"><h2>${e(title)}</h2>${subtitle?`<p class="hint">${e(subtitle)}</p>`:''}</div>`;
  const panel = (title,subtitle,body,extra='') => `<section class="panel ${extra}">${intro(title,subtitle)}${body}</section>`;
  const pair = (left,right,mode='') => `<div class="layout ${mode}">${left}${right}</div>`;
  const stack = (...parts) => `<div class="stack">${parts.join('')}</div>`;
  const facts = entries => `<dl class="fact-list">${entries.map(([a,b])=>`<div><dt>${e(a)}</dt><dd>${e(b)}</dd></div>`).join('')}</dl>`;
  function metrics(...entries) {
    return `<div class="metrics" style="--cols:${entries.length}">${entries.map(([label,value,unit,delta])=>`<dl class="metric"><dt>${e(label)}</dt><dd class="${sign(delta)}">${e(value)}</dd><dd class="metric-note">${e(unit)}</dd></dl>`).join('')}</div>`;
  }
  const details=(name,body)=>`<details><summary>${e(name)}</summary>${body}</details>`;
  function table(title,columns,rows,wrap=false) {
    if(!rows.length)return empty('No matching records.');
    return `<div class="scroller" tabindex="0" role="region" aria-label="${e(title)}"><table class="${wrap?'wrap':''}"><thead><tr>${columns.map(c=>`<th scope="col">${e(c)}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr class="${row.selected?'selected':''}">${(row.cells || row).map((v,i)=>i===0?`<th scope="row">${v}</th>`:`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  }
  function select(id,title,entries,value) {
    return `<label class="field" for="${id}">${e(title)}<select id="${id}">${entries.map(([key,label])=>`<option value="${e(key)}" ${String(key)===String(value)?'selected':''}>${e(label)}</option>`).join('')}</select></label>`;
  }
  const filters = (...children) => `<div class="filter-row">${children.join('')}</div>`;
  function download(name,content,type='text/plain') {
    const blob = new Blob([content],{type:type+';charset=utf-8'});
    const a=document.createElement('a');
    a.href=URL.createObjectURL(blob); a.download=name;
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1500);
  }
  const csvButton=(key,label)=>`<button type="button" class="alt" data-csv="${key}">${e(label)}</button>`;
  const exportRows={};
  function exportCsv(key) {
    const rows=exportRows[key];
    if(!rows?.length)return;
    const keys=Object.keys(rows[0]);
    const field=value=>{
      let s=String(value??'');
      if(typeof value==='string'&&/^\s*[=+@-]/.test(s))s="'"+s;
      return '"'+s.replaceAll('"','""')+'"';
    };
    download('soy-'+key+'-'+state.h+'m.csv',[keys,...rows.map(r=>keys.map(k=>r[k]))].map(row=>row.map(field).join(',')).join('\r\n'),'text/csv');
  }
  const getRows=(key,h=state.h)=>D[key].filter(r=>+r.h===+h);
  const seriesFor=(model,h=state.h)=>getRows('forecasts',h).filter(r=>r.model===model).sort((a,b)=>a.target.localeCompare(b.target));
  const last=(model,h=state.h)=>seriesFor(model,h).at(-1);
  const scores=(model,h=state.h)=>getRows('metrics',h).find(r=>r.model===model);
  const comparison=(model,h=state.h)=>getRows('comparison',h).find(r=>r.model===model);
  const monitor=target=>getRows('monitor').find(r=>r.target===target);
  const observed=rows=>rows.filter(r=>valid(r.actual));
  const currentPrice=()=>D.prices.at(-1);
  function policy(v) {
    const volume=v>threshold?800000:600000;
    return {volume,contribution:volume*(v-1.25)-Math.max(volume-600000,0)*.15};
  }
  function operating(v,volume) {
    if(!valid(v)||!valid(volume))return null;
    return volume*(v-1.25)-Math.max(volume-600000,0)*.15-D.finance.defaults.fixed;
  }
  function assessment() {
    const primary=comparison('ml',1);
    return primary && valid(primary.upper)&&valid(primary.r_upper)&&primary.upper<0&&primary.r_upper<0;
  }
  function context(target,model='Random forest') {
    const f=last('ml');
    return `<div class="context tools"><p><b>${e(month(f.origin))} plan</b> · Target ${e(month(target || f.target))} · Market data through ${month(D.metadata.last)}</p>${pill(model)}</div>`;
  }
  function curve(rows,span) {
    const prices=D.prices.slice(-span);
    const first=prices[0]?.month;
    const lastTarget=rows.at(-1).target;
    const line=[],byTarget=new Map(rows.map(r=>[r.target,r]));
    const actual=new Map(prices.map(r=>[r.month,r.spread]));
    for(let date=first;date<=lastTarget;date=offset(date,1)){
      const r=byTarget.get(date);
      line.push({date,actual:actual.get(date),pred:r?.pred,lo:r?.lo,hi:r?.hi});
    }
    return line;
  }
  const compareChart=(rows,model,span)=>series(curve(rows,span),
    [{name:'Observed proxy',key:'actual',color:navy},{name:model,key:'pred',color:green,dashed:true}],
    {title:'Observed and forecast gross processing spread in dollars per bushel',band:{name:'80% interval',low:'lo',high:'hi'}});
  const interval=(lo,hi,formatter=usd)=>valid(lo)&&valid(hi)?formatter(lo)+' to '+formatter(hi):'Unavailable';
  function topDrivers(target) {
    return getRows('shap').filter(s=>s.target===target && valid(s.phi)).sort((a,b)=>Math.abs(b.phi)-Math.abs(a.phi));
  }
  function signalList(record) {
    const list=flagKeys(record);
    return list.length ? `<ul>${list.map(x=>`<li><strong>${e(flagLabel(x))}.</strong> ${e(signals[x]?.[1] || 'Inspect this signal before changing the plan.')}</li>`).join('')}</ul>`:
      '<p>No predefined review trigger fired. Confirm local basis, energy terms and operating constraints before committing volume.</p>';
  }

  function overview() {
    const f=last('ml'),n=last('naive'),price=currentPrice();
    const choice=assessment()?'ml':'naive';
    const operational=last(choice), q=operational.action;
    const diff=comparison('ml',1),best=scores('naive',1),forest=scores('ml',1);
    const phase=state.h===1?'Primary test':'Primary test · 1 month';
    const headline=assessment()?'The forest cleared both one-month decision tests.':'Keep last month’s spread as the planning baseline.';
    const subtitle=`The random forest missed by ${usd(forest.mae)}/bu on average versus ${usd(best.mae)}/bu for the last spread. Choosing the wrong volume cost a modeled ${usd(forest.regret,0)} versus ${usd(best.regret,0)} per month on average. The forest’s 80% interval covered ${pct(forest.coverage,0)} of outcomes. ${assessment()?'Check coverage before any rollout.':'Test the simple business rule alongside the plan.'}`;
    const fl=flagKeys(f),oper=operating(f.pred,q);
    const drivers=topDrivers(f.target).slice(0,4);
    const status=fl.length ? pill(fl.length+' review '+(fl.length===1?'signal':'signals'),'warn'):pill('No trigger','ok');
    return `<div class="decision"><div><p class="caps">${phase} · ${forest.n} matched months</p><h2>${headline}</h2><p>${subtitle}</p></div>${action('forecasts','Compare forecasts')}</div>`+
      context(f.target,'Selected horizon · '+state.h+' month'+(state.h===1?'':'s'))+
      metrics(
        ['Last gross spread',usd(price.spread),'Per bushel · '+month(price.month)],
        ['ML gross spread',usd(f.pred),'80% band '+interval(f.lo,f.hi)],
        ['ML operating result',compact(oper),'At '+bushels(q)+' · simulated',oper],
        ['ML vs flat budget',compact(oper-operating(price.spread,q)),'Budget '+compact(operating(price.spread,q))+' · same volume',oper-operating(price.spread,q)]
      )+
      pair(
        panel('Gross processing spread','USD per bushel · fixed-horizon forecasts by target month',compareChart(seriesFor('ml'),'Random forest',24)+
          `<p class="hint">The spread subtracts bean cost from meal and oil revenue before plant expenses. The nominal 80% interval covered ${pct(scores('ml').coverage)} of test outcomes. Empty periods have no saved forecast. Quotation locations differ.</p>`),
        panel('Production decision',modelNames[choice]+' applied to this horizon',
          `<div class="tools"><h2>${bushels(q)}</h2>${status}</div>`+
          facts([['Planning spread',usd(operational.pred)+'/bu'],['Extra-volume threshold','$1.40/bu'],['ML volume signal',bushels(f.action)],['ML result at lower bound',compact(operating(f.lo,q))]])+
          '<p class="hint">Assume $150,000 fixed cost, $1.25/bu variable cost and $0.15/bu extra above 600,000 bushels.</p>'+
          `<p class="explain">${f.lo<=threshold&&f.hi>threshold?'The ML range crosses the threshold. Verify the local crush spread before committing the extra 200,000 bushels.':q===800000?'The selected planning spread covers the extra block’s variable and overtime costs. Check available capacity.':'The selected planning spread does not cover the extra block. Keep the base commitment.'}</p>`+
          `<div class="actions">${action('review','Review forecast')}${action('scenarios','Stress test','alt')}</div>`),'wide')+
      pair(
        panel('What moves the ML estimate?','Largest SHAP contributions from the forest baseline · USD/bu',
          bars(drivers.map(x=>({name:short(x.feature),value:x.phi})),x=>signed(x,v=>usd(v,3)))+
          '<p class="hint">Attribution explains the fitted model, not changes in physical yield or market causation.</p>'+
          action('drivers','Inspect every driver','link')),
        panel('Planning risks','Current alerts and the one-month replacement test',
          signalList(f)+`<div class="explain">95% paired intervals for ML minus persistence<br>Absolute error ${interval(diff.lower,diff.upper,x=>usd(x,3))}/bu<br>Regret ${interval(diff.r_lower,diff.r_upper,x=>usd(x,0))} per month</div>`+
          action('governance','Review the evidence','link'))
      )+summaryPanel();
  }
  function summaryPanel() {
    const summary=D.report?.find?.(r=>+r.h===state.h)?.summary;
    return typeof summary==='string'&&summary.length ? panel('Planning note','Generated from the saved model results',`<p>${e(summary)}</p><div class="actions"><button type="button" class="alt" id="save-note">Download note</button></div>`):'';
  }

  function forecasts() {
    const rows=seriesFor(state.model),f=rows.at(-1);
    const results=observed(rows),info=scores(f.model);
    const candidate=getRows('metrics').map(r=>({...r,next:last(r.model)}));
    const detailCols=['Month','Forecast','Actual','Error','80% low','80% high','Plan','Regret','Market'];
    exportRows.forecasts=rows;
    exportRows.scores=getRows('metrics');
    const scope=state.period===0?results.length:state.period;
    const residual=results.slice(-scope).map(r=>({date:r.target,error:r.error}));
    const actualByRegime=['normal','high'].map(risk=>{
      const list=results.filter(r=>String(r.volatility).toLowerCase()===risk);
      return [risk==='normal'?'Normal':'High',num(list.length,0),usd(mean(list.map(r=>Math.abs(r.error))),3),
        usd(mean(list.map(r=>r.regret)),0),pct(mean(list.map(r=>+(r.lo<=r.actual&&r.actual<=r.hi))))];
    });
    const tableRows=candidate.map(({next,...row})=>({
      selected:row.model===state.model,
      cells:[`<button type="button" data-model="${e(row.model)}" class="link">${e(modelNames[row.model])}</button>`,
        usd(next.pred),usd(row.mae,3),usd(row.rmse,3),signed(row.bias,x=>usd(x,3)),num(row.mase,2),
        pct(row.direction),pct(row.coverage),usd(row.pinball,3),usd(row.weighted,0),usd(row.regret,0),usd(row.contribution,0)]
    }));
    return context(f.target,modelNames[f.model])+
      metrics(['Gross spread',usd(f.pred),'Per bushel · '+month(f.target)],['80% interval',usd(f.lo)+' – '+usd(f.hi),'Empirical error quantiles'],
        ['Mean absolute error',usd(info.mae,3),'Per bushel · '+info.n+' test months'],
        ['Mean decision regret',compact(info.regret),'Monthly · simulated'])+
      panel('Forecast history','USD/bu · forecasts made at the selected lead time',
        filters(select('model','Forecast method',Object.entries(modelNames),state.model),
          select('period','History',[[12,'Last 12 months'],[36,'Last 36 months'],[0,'Full test period']],state.period))+
        compareChart(rows,modelNames[f.model],scope)+
        '<p class="hint">Each estimate uses quotes through the month before its planning date. The rightmost estimate is a separate planning run. Empty periods are unscored.</p>')+
      panel('Which method would you trust?','Same target months across methods. Select a method to inspect its forecast and errors.',
        table('Performance and modeled financial outcomes',['Method','Next $/bu','MAE','RMSE','Bias','MASE','Direction','Coverage','Pinball','Weighted $','Regret $','Contribution $'],tableRows)+
        `<div class="actions">${csvButton('scores','Export model scores')}</div>`+
        details('How to read the comparison',`<p>MAE averages absolute errors. RMSE gives more weight to large misses. Bias is forecast minus observed. All three are USD/bu. MASE scales error to seasonal training errors. Direction measures the share of moves called correctly. Coverage counts observations inside an 80% interval. Pinball loss scores forecast quantiles.</p>
        <p>Weighted error applies volume to the absolute error. Regret compares the chosen volume to the best feasible volume at the eventual spread. Contribution deducts variable costs and overtime before fixed costs. All three summarize simulated dollars per month.</p>
        <p>The business rule splits weight between persistence and a trailing year. The equal blend combines the forest, persistence and direct ridge. Flagged substitution replaces ML with persistence whenever a guardrail fires. These rules simulate intervention, without human judgments.</p>`))+
      pair(panel('Forecast errors','Above zero means the forecast was too high · USD/bu',
          series(residual,[{name:modelNames[f.model],key:'error',color:teal}],{title:'Forecast minus observation',zero:true})),
        panel('Performance in volatile markets','All matched test months at the selected horizon',
          table('Errors and decision regret by volatility',['Volatility','Months','MAE','Regret','Coverage'],actualByRegime)+
          `<p class="hint">High volatility means the recent six-month spread deviation exceeded the training 75th percentile. Coverage is the share of observations inside the 80% interval.</p>`+
          facts([['Average contribution',compact(info.contribution)],['Monthly weighted error',compact(info.weighted)]])))+
      panel('Monthly forecast ledger','Most recent target first. Unresolved outcomes are marked with a dash.',
        csvButton('forecasts','Export all months')+
        details('Inspect saved rows',table('Monthly forecasts',detailCols,[...rows].reverse().map(r=>[
          month(r.target),usd(r.pred,3),usd(r.actual,3),usd(r.error,3),usd(r.lo),usd(r.hi),bushels(r.action),usd(r.regret,0),e(r.volatility)
        ]))));
  }
  function featureValue(row) {
    if (['cos','sin'].includes(row.feature)) return num(row.value,3);
    return usd(row.value)+'/'+(['beans','meal','oil'].includes(row.feature)?'t':row.feature==='gas'?'MMBtu':row.feature==='crude'?'bbl':'bu');
  }
  const caseChoices = rows=>[...rows].reverse().map(r=>[r.target,month(r.target)+(valid(r.actual)?'':' · Pending')]);
  function explain() {
    const all=seriesFor('ml');
    const f=all.find(r=>r.target===state.inspect)||all.at(-1);
    const mon=monitor(f.target),naive=seriesFor('naive').find(r=>r.target===f.target);
    const ranked=topDrivers(f.target);
    if(!ranked.length)return empty('The selected forest forecast has no matching explanation.');
    const base=ranked[0].base,top=ranked[0],limit=state.drivers;
    const list=ranked.slice(0,limit).map(r=>({name:short(r.feature),value:r.phi}));
    if(ranked.length>limit)list.push({name:'Other inputs',value:ranked.slice(limit).reduce((x,r)=>x+r.phi,0)});
    if(Math.abs(base+list.reduce((x,r)=>x+r.value,0)-f.pred)>.0001)throw Error('Driver totals do not reconcile. Refresh the local snapshot.');
    const drivers=getRows('drivers').sort((a,b)=>b.importance-a.importance);
    const history=getRows('monitor').sort((a,b)=>a.target.localeCompare(b.target));
    const byModel=getRows('forecasts').filter(r=>r.target===f.target);
    const cases=history.filter(r=>valid(r.instability)).map(r=>({...r,fc:all.find(a=>a.target===r.target)}));
    const accurate=cases.filter(r=>valid(r.fc?.error)&&Math.abs(r.fc.error)<scores('ml').mae).sort((a,b)=>b.instability-a.instability)[0];
    const volBoxes=['normal','high'].map(risk=>{
      const records=cases.filter(r=>valid(r.fc.actual)&&String(r.fc.volatility).toLowerCase()===risk);
      return [risk==='normal'?'Normal':'High',num(records.length,0),usd(mean(records.map(r=>r.instability)),3),
        pct(mean(records.map(r=>+(r.instability>.5))))];
    });
    exportRows.attributions=ranked;
    exportRows.drivers=drivers;
    return panel('Why did the forest predict this spread?','Tree SHAP adds the fitted contribution of each input to a model baseline.',
      filters(select('inspect','Forecast target',caseChoices(all),f.target),
        select('driver-limit','Visible contributions',[[4,'Top four + remaining'],[6,'Top six + remaining'],[99,'All inputs']],limit))+
        `<p class="hint">Issued ${month(f.origin)} using observations through ${month(offset(f.origin,-1))}. Values are in USD per bushel unless noted.</p>`)+
      metrics(['Forest estimate',usd(f.pred,3),'For '+month(f.target)],['Last known spread',usd(naive.pred,3),'Persistence at issue'],
        ['Attribution movement',usd(mon?.instability,3),'Same inputs, previous fit'],['Observed proxy',usd(f.actual,3),valid(f.actual)?'Forecast error '+signed(f.error):'Outcome pending'])+
      pair(
        panel('From baseline to forecast','Green raises the estimate. Rust lowers it.',
          waterfall(base,list,{title:'Tree SHAP contributions',format:v=>usd(v,3)})+
          `<p class="explain">${e(short(top.feature))} ${top.phi>=0?'raised':'lowered'} the forecast by ${usd(Math.abs(top.phi),3)}/bu from the model baseline. At ${bushels(f.action)}, that equals ${compact(Math.abs(top.phi)*f.action)} of attributed spread value. It is not a realized price effect.</p>`+
          details('Inspect the inputs',table('Local SHAP values',['Input','Known value','Attribution','At volume'],ranked.map(r=>[
            e(short(r.feature)),e(featureValue(r)),signed(r.phi,x=>usd(x,4)),signed(r.phi*f.action,x=>usd(x,0))
          ]))+csvButton('attributions','Export explanation'))),
        panel('How far apart are the forecasts?','Same origin, target and cost assumptions',
          bars(byModel.map(r=>({name:modelNames[r.model],value:r.pred,color:r.model==='ml'?green:navy})))+
          `<p class="explain">The forest is ${usd(Math.abs(f.pred-naive.pred))}/bu ${f.pred>=naive.pred?'above':'below'} persistence. ${f.action===naive.action?'Both choose the same processing volume.':'The two rules disagree about the optional 200,000 bushels.'}</p>`+
          `<div class="actions"><button type="button" data-review="${e(f.target)}">Review this estimate</button></div>`),'wide')+
      pair(panel('Retraining stability','Absolute SHAP movement across successive fits for identical inputs',
        table('Attribution stability across volatility groups',['Volatility','Cases','Mean $/bu','Above $0.50'],volBoxes)+
        (accurate?`<p class="explain">In ${month(accurate.target)}, the absolute error was ${usd(Math.abs(accurate.fc.error),3)}/bu. Explanations moved by ${usd(accurate.instability,3)}/bu, the largest movement among months with below-average error.</p><button class="link" data-inspect="${accurate.target}">Inspect ${month(accurate.target)}</button>`:'')),
        panel('What deserves a challenge?',month(f.target)+' · saved warning signals',
          signalList(f)+
          '<p class="hint">Prices also enter the spread, its averages and changes. Correlated inputs can share credit or substitute for each other. A large SHAP value alone does not identify a cause or a tradable opportunity.</p>'))+
      panel('Global driver ranking','Held-out cases at this horizon. The first three measures are in USD per bushel.',
        table('Feature importance and robustness',['Input','Mean |SHAP|','Permutation ΔMAE','Removal ΔMAE','Sign agreement'],drivers.map(r=>[
          e(short(r.feature)),usd(r.importance,4),signed(r.permutation,x=>usd(x,4)),signed(r.ablation,x=>usd(x,4)),pct(r.stability)
        ]))+
        `<p class="hint">Positive error changes mean forecasts worsened when that input was shuffled or dropped and the model refitted. Sign agreement compares each contribution across successive fits. A substitute feature can mask an input’s value when removed.</p><div class="actions">${csvButton('drivers','Export rankings')}</div>`);
  }

  function financing() {
    const f=D.finance,b=f.budget,a=f.actual,plan=f.forecast[state.h], effects=f.bridge.slice(1,-1);
    const total=effects.reduce((acc,c)=>acc+c.usd,b.operating_profit);
    if(Math.abs(total-a.operating_profit)>.02)throw Error('Budget bridge does not balance.');
    const strongest=[...effects].sort((l,r)=>Math.abs(r.usd)-Math.abs(l.usd))[0];
    const fields=[
      ['volume','Bushels',v=>num(v,0)],['beans','Beans · $/t',usd],['meal','Meal · $/t',usd],
      ['oil','Oil · $/t',usd],['spread','Gross spread · $/bu',usd],
      ['revenue','Product revenue'],['procurement_cost','Bean purchases'],['processing_cost','Direct processing'],
      ['gross_profit','Gross profit'],['variable_cost','Total variable cost¹'],['contribution','Contribution'],
      ['fixed','Fixed expenses'],['operating_profit','Operating result']
    ];
    const amounts=fields.map(([k,label,fmt])=>{
      const format=fmt||(v=>usd(v,0));
      return {selected:k==='operating_profit',cells:[label,format(b[k]),format(a[k]),signed(a[k]-b[k],format),format(plan[k])]};
    });
    const revisions=D.components.filter(r=>r.target===b.month).sort((a,b)=>a.origin.localeCompare(b.origin));
    exportRows.statements=[{type:'Budget',...b},{type:'Simulated close',...a},{type:'Component forecast',...plan}];
    const varD=a.operating_profit-b.operating_profit;
    const forward=Object.entries(f.forecast).map(([h,r])=>[
      month(r.month),h+' mo',usd(r.spread,3),compact(r.revenue),compact(r.procurement_cost),compact(r.variable_cost),compact(r.operating_profit)
    ]);
    return context(plan.month,'Component forecasts · 80% use')+
      metrics(['Budget result',compact(b.operating_profit),month(b.month)+' · 3-month plan'],
        ['Simulated close',compact(a.operating_profit),month(a.month)+' · quoted prices'],
        ['Budget variance',signed(varD,compact),'Operating result · close less plan',varD],
        ['Forward result',compact(plan.operating_profit),month(plan.month)+' · component model',plan.operating_profit])+
      pair(
        panel('Operating result bridge',month(a.month)+' · monthly USD · positive values improve plan',
          waterfall(b.operating_profit,effects.map(r=>({name:r.driver,value:r.usd})),{
            title:'Budget to simulated close',start:'Budget',end:'Simulated close',format:compact
          })+`<p class="explain">${e(strongest.driver)} made the largest absolute contribution, ${signed(strongest.usd,v=>usd(v,0))}. Price changes use budget volume. The volume effect includes interactions with realized prices and the change in overtime.</p>`),
        panel('What changed at close?','Observed price changes applied to a hypothetical facility',
          facts([['Budget volume',bushels(b.volume)],['Close volume',bushels(a.volume)],['Base variable cost',usd(b.variable_per_bu)+'/bu'],
            ['Close variable cost',usd(a.variable_per_bu)+'/bu'],['Fixed-cost change',signed(a.fixed-b.fixed,v=>usd(v,0))]])+
          '<p class="hint">The simulated close assumes 75% utilization, $0.40/bu freight and $160,000 fixed expense. This is an accounting exercise, not an observed plant result.</p>'+
          `<div class="actions">${workbook}${action('scenarios','Change inputs','alt')}</div>`),'wide')+
      panel('Planning statement','All amounts in USD except where marked. Cost rows show positive expenses.',
        table('Budget, simulated close and component forecast',['Line item','Budget','Close','Difference',month(plan.month)],amounts)+
        `<p class="hint">¹ Variable costs include direct processing, freight and carrying cost. Subtract the total once from product revenue less bean purchases to get contribution. Prices per t use a metric tonne.</p><div class="actions">${csvButton('statements','Export statements')}</div>`)+
      panel('Forecast revisions for '+month(b.month),'One target, three planning dates. The three-month component forecast was the budget.',
        table('Price forecast revisions',['Issued','Lead','Beans $/t','Meal $/t','Oil $/t','Spread $/bu','Error $/bu'],revisions.map(r=>({
          selected:+r.h===3,cells:[month(r.origin),r.h+' mo',usd(r.beans),usd(r.meal),usd(r.oil),usd(r.spread,3),signed(r.spread-a.spread,v=>usd(v,3))]
        }))))+
      panel('Rolling outlook','Separate price forecasts allow a full income statement. Each target uses 800,000 bushels.',
        table('Financial outlook',['Target','Lead','Spread $/bu','Revenue','Beans','Variable','Operating'],forward)+
        '<p class="hint">The forest predicts the spread directly. It cannot uniquely determine each product price. These revenue and cost lines therefore use separate ridge estimates, which can produce a different total.</p>');
  }

  // Independent browser implementation, compared with the exported Python plant model.
  function statement(prices,c) {
    const [bean,meal,oil]=prices;
    const k=.00045359237, market=(1+c.fx*c.exposure)*(1+c.export_demand*c.exposure);
    const beanCost=k*60*bean*(1+c.bean_shock);
    const mealRevenue=k*44*meal*(1+c.meal_shock)*(1+c.meal_demand)*market;
    const oilRevenue=k*11*oil*(1+c.oil_shock)*(1+c.oil_demand)*market;
    const spread=mealRevenue+oilRevenue-beanCost;
    const direct=c.kwh*c.electric+c.therms*c.fuel+c.labor+c.other;
    const variable=direct+c.freight+c.inventory_basis*c.annual_rate*c.days/360;
    const available=c.cap*(1-c.disruption),volume=available*c.utilization;
    const overtime=c.premium*Math.max(0,volume-c.threshold),contribution=volume*(spread-variable)-overtime;
    const unit=spread-variable;
    const breakeven=c.fixed===0?0:unit<=0?null:unit*c.threshold>=c.fixed?c.fixed/unit:
      unit<=c.premium?null:c.threshold+(c.fixed-c.threshold*unit)/(unit-c.premium);
    return {spread,volume,variable_per_bu:variable,variable_cost:volume*variable+overtime,
      gross_profit:volume*(spread-direct)-overtime,revenue:volume*(mealRevenue+oilRevenue),
      procurement_cost:volume*beanCost,processing_cost:volume*direct+overtime,contribution,
      operating_profit:contribution-c.fixed,breakeven_bu:breakeven,
      breakeven_spread:volume?variable+(c.fixed+overtime)/volume:null,
      breakeven_feasible:breakeven!==null&&breakeven<=available,
      overtime,fixed:c.fixed};
  }
  const triple=r=>[r.beans,r.meal,r.oil];
  const plantFields=[
    ['Commodity shocks',[
      ['bean_shock','Bean cost Δ %',-80,100,.5,100],['meal_shock','Meal price Δ %',-80,100,.5,100],
      ['oil_shock','Oil price Δ %',-80,100,.5,100],['disruption','Capacity lost %',0,100,1,100]]],
    ['Demand & currency',[
      ['meal_demand','Meal demand Δ %',-80,100,.5,100],['oil_demand','Oil demand Δ %',-80,100,.5,100],
      ['export_demand','Export demand Δ %',-80,100,.5,100],['fx','FX benefit Δ %',-80,100,.5,100],
      ['exposure','Exposure %',0,100,1,100]]],
    ['Facility & operating costs',[
      ['cap','Capacity · bu',10000,10000000,1000],['utilization','Utilization %',0,100,1,100],
      ['fixed','Fixed cost · $',0,10000000,1000],['threshold','OT starts · bu',0,10000000,1000],
      ['premium','OT cost · $/bu',0,10,.01],['labor','Labor · $/bu',0,10,.01],
      ['freight','Freight · $/bu',0,10,.01],['other','Other · $/bu',0,10,.01]]],
    ['Energy & inventory',[
      ['kwh','Power · kWh/bu',0,50,.1],['electric','Power · $/kWh',0,5,.001],
      ['therms','Gas · therms/bu',0,10,.01],['fuel','Gas · $/therm',0,25,.001],
      ['inventory_basis','Inventory · $/bu',0,100,.1],['annual_rate','Carry rate %/yr',0,100,.5,100],
      ['days','Holding days',0,365,1]]]
  ];
  const parameters=plantFields.flatMap(g=>g[1]);
  function changePreset(name) {
    state.case=name;
    state.assumptions={...D.finance.defaults,...D.finance.scenarios[name]};
  }
  function input([field,label,min,max,step,scale=1]){
    return `<label class="field" for="input-${field}">${e(label)}<input id="input-${field}" type="number" data-plant="${field}" step="${step}" min="${min}" max="${max}" value="${Number((state.assumptions[field]*scale).toFixed(6))}"></label>`;
  }
  function quantileSorted(xs,p) {
    const idx=p*(xs.length-1),i=Math.floor(idx);
    return xs[i]+(xs[Math.min(i+1,xs.length-1)]-xs[i])*(idx-i);
  }
  function scenarioOutputs() {
    const c=state.assumptions,fin=D.finance;
    const prices=triple(fin.forecast[state.h]),center=statement(prices,c);
    const all=fin.paths[state.h].map(path=>statement(path,c));
    const profits=all.map(r=>r.operating_profit).sort((a,b)=>a-b);
    const p5=quantileSorted(profits,.05),p95=quantileSorted(profits,.95);
    const tail=mean(profits.filter(p=>p<=p5));
    const loss=profits.filter(p=>p<0).length/profits.length;
    const ref=fin.reference.operating_profit;
    const below=profits.filter(p=>p<ref).length/profits.length;
    const avg=mean(profits);
    const shortfall=mean(profits.map(p=>Math.max(ref-p,0)));
    const sensitivities=[
      ['bean_shock','Beans +1 pt',.01],['meal_shock','Meal +1 pt',.01],['oil_shock','Oil +1 pt',.01],
      ['freight','Freight +$0.10',.1],['electric','Power +$0.01',.01],['labor','Labor +$0.10',.1],
      ['fuel','Gas +$0.10',.1],['days','Carry +10 days',10],['utilization','Utilization +1 pt',.01]
    ].filter(([k])=>k!=='utilization'||c.utilization<=.99).map(([k,name,step])=>({name,
      value:statement(prices,{...c,[k]:c[k]+step}).operating_profit-center.operating_profit}));
    const shifts=[-.10,-.05,0,.05,.10];
    const heat=shifts.map(bean=>shifts.map(oil=>statement(prices,{...c,bean_shock:c.bean_shock+bean,oil_shock:c.oil_shock+oil}).operating_profit));
    const max=Math.max(...heat.flat().map(Math.abs),1);
    const spreadNegative=all.filter(r=>r.spread<0).length/all.length;
    exportRows.scenario=[{target:fin.forecast[state.h].month,h:state.h,...c,...center,p_loss:loss,p_negative_spread:spreadNegative,
      mean_profit:avg,p05_profit:p5,p95_profit:p95,lower_tail_mean:tail,worst_draw:profits[0],flat_plan:ref,p_below_flat:below,expected_shortfall:shortfall}];
    exportRows.paths=all.map((r,i)=>({target:fin.forecast[state.h].month,draw:i+1,...r}));
    return metrics(['Mean spread',usd(mean(all.map(r=>r.spread))),'USD/bu · '+num(all.length,0)+' draws'],
      ['Mean operating result',compact(avg),'Monthly · simulated',avg],
      ['Loss probability',pct(loss),'After fixed costs'],
      ['Below flat plan',pct(below),'Reference '+compact(ref)])+
      panel('Monthly operating result','Share of joint price draws · USD per simulated month',
        histogram(profits,'Simulated operating profit distribution')+
        `<div class="legend"><span><i style="background:${rust}"></i>Loss</span><span><i style="background:${green}"></i>Profit</span><span><i style="background:#8c9c85"></i>Crosses zero</span></div>`+
        facts([['Central 90% of draws',interval(p5,p95,compact)],['Bottom 5% mean',compact(tail)],['Worst simulated draw',compact(profits[0])],
          ['Probability of negative spread',pct(spreadNegative)],['Mean shortfall vs flat plan',compact(shortfall)]])+
        `<p class="hint">The flat plan holds last observed quotes and base plant settings fixed. Shortfall counts unfavorable differences only. The worst draw is a sample minimum, not a bound.</p><div class="actions">${csvButton('scenario','Export scenario')}${csvButton('paths','Export draws')}</div>`)+
      panel('Unit economics','Component price forecasts under the selected assumptions',
        facts([['Throughput',bushels(center.volume)],['Break-even spread',valid(center.breakeven_spread)?usd(center.breakeven_spread)+'/bu':'No production'],
          ['Break-even volume',center.breakeven_bu===null?'Unattainable':bushels(center.breakeven_bu)+(center.breakeven_feasible?'':' · above capacity')],
          ['Variable cost per bushel before overtime',usd(center.variable_per_bu)],['Overtime',compact(center.overtime)],
          ['Revenue',compact(center.revenue)],['Bean purchases',compact(center.procurement_cost)],['Processing expense',compact(center.processing_cost)],
          ['Gross profit',compact(center.gross_profit)],['Contribution',compact(center.contribution)],['Operating result',compact(center.operating_profit)]]))+
      panel('Bean and oil price sensitivity','Monthly operating result. Rows shift beans and columns shift oil by additional percentage points.',
        `<div class="scroller" tabindex="0" role="region" aria-label="Scenario sensitivity heatmap">
          <table class="heat"><thead><tr><th>Beans / oil</th>${shifts.map(x=>`<th scope="col">${signed(x,v=>pct(v,0))}</th>`).join('')}</tr></thead>
          <tbody>${heat.map((row,i)=>`<tr><th scope="row">${signed(shifts[i],v=>pct(v,0))}</th>${row.map((v,j)=>`<td title="${usd(v,0)}" class="${i===2&&j===2?'current':''}" style="background:rgba(${v<0?'183,68,34':'4,121,79'},${.07+.23*Math.abs(v)/max})">${compact(v)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
          <p class="hint">The outline marks the selected case. Negative results appear in rust, positive results in green.</p>`)+
      panel('One change at a time','Change in monthly operating result, USD. Price shocks move in percentage points.',
        bars(sensitivities,compact))+
      panel('Historical price stress','Observed quotes applied to the current hypothetical plant and shock settings.',
        table('Historical price scenarios',['Quote month','Spread $/bu','Contribution','Operating result'],fin.history.map(r=>{
          const x=statement(triple(r),c);
          return [month(r.month),usd(x.spread),compact(x.contribution),compact(x.operating_profit)];
        }))+'<p class="hint">The quoted markets differ across eras. No plant activity or causal effect is observed.</p>');
  }
  function scenarios() {
    if(!Object.keys(state.assumptions).length)changePreset('Base');
    const fin=D.finance,n=fin.eligible_blocks?.[state.h];
    const tools=plantFields.map(([label,fields],i)=>{
      const controls=`<div class="field-set">${fields.map(input).join('')}</div>`;
      return i===0?controls:details(label,controls);
    }).join('');
    const settings=panel('Plant assumptions','Enter percentages as points. Change one value or start from a preset.',
      filters(select('case','Scenario',Object.keys(fin.scenarios).map(k=>[k,k]).concat(state.case==='Custom'?[['Custom','Custom inputs']]:[]),state.case),
        '<button type="button" class="alt" id="reset-case">Reset</button>')+
      tools+
      details('How these assumptions work','<p>Meal and oil demand shifts scale their respective realized prices one for one. Exchange rates and export demand each affect the exposed revenue share. Positive FX increases revenue in dollars.</p><p>Capacity loss reduces available bushels before utilization. Inventory uses a 360-day year. Overtime applies only above the configured volume.</p><p>All operating values and pass-through rules are hypothetical. Extreme shocks can fall outside the historical sample.</p>'));
    return context(fin.forecast[state.h].month,'Simulation · component model')+
      notice(`The model resamples ${valid(n)?num(n,0)+' eligible ':''}historical ${state.h+1}-month moves in beans, meal and oil together. It excludes blocks crossing quote breaks and rescales each price to its forecast mean. These are scenario probabilities, not calibrated forecasts.`)+
      pair(settings,`<section class="stack" id="scenario-output" aria-label="Simulated outcomes">${scenarioOutputs()}</section>`,'left');
  }

  // One key per local event makes corrections additive and avoids rewriting prior reviews.
  const reviewPrefix='agricultural-intelligence/soybean/reviews/1/';
  function journal() {
    const rows=[];
    let skipped=0;
    try {
      const keys=Object.keys(localStorage).filter(key=>key.startsWith(reviewPrefix));
      for(const key of keys) {
        try {
          const r=JSON.parse(localStorage.getItem(key));
          if(!r || r.id!==key.slice(reviewPrefix.length) || !valid(r.original) ||
             !['Accept','Adjust','Reject'].includes(r.decision) || typeof r.reason!=='string' ||
             typeof r.created!=='string' || !valid(r.h) || !/^\d{4}-\d{2}$/.test(r.target) ||
             (r.decision!=='Reject'&&!valid(r.proposal))) throw Error('Unreadable review');
          const actual=D.prices.find(p=>p.month===r.target)?.spread ?? null;
          const originalError=valid(actual)?Math.abs(r.original-actual):null;
          const revisedError=valid(actual)&&valid(r.proposal)?Math.abs(r.proposal-actual):null;
          rows.push({...r,actual,originalError,revisedError,changeInAbsoluteError:valid(revisedError)?revisedError-originalError:null,
            outcomeSnapshot:valid(actual)?D.metadata.sha256:null});
        } catch { skipped++; }
      }
      return {rows:rows.sort((a,b)=>b.created.localeCompare(a.created)),skipped};
    } catch { return {rows,unavailable:true,skipped}; }
  }
  function writeReview(event) {
    event.preventDefault();
    const form=event.target;
    const record=seriesFor('ml').find(r=>r.target===state.reviewTarget);
    const r=new FormData(form),decision=r.get('decision'),reason=String(r.get('reason')||'').trim();
    if(!record || !['Adjust','Accept','Reject'].includes(decision) || !reason){
      notify('Choose an action and give a reason.');return;
    }
    const proposal=decision==='Adjust'?form.elements.proposal.valueAsNumber:decision==='Accept'?record.pred:null;
    if(decision==='Adjust' && (!valid(proposal)||proposal===record.pred)) {
      notify('Enter a different numeric spread, or accept the original forecast.');return;
    }
    const item={
      id:crypto.randomUUID(),created:new Date().toISOString(),model:'ml',version:D.metadata.version,
      sourceHash:D.metadata.sha256,origin:record.origin,target:record.target,h:state.h,
      mode:valid(record.actual)?'Retrospective practice':'Unresolved at snapshot',original:record.pred,
      lower:record.lo,upper:record.hi,flags:record.flags || '',decision,proposal,reason,
      originalVolume:record.action,proposedVolume:valid(proposal)?policy(proposal).volume:null,
      outcomeAtEntry:valid(record.actual)?record.actual:null
    };
    try {
      const key=reviewPrefix+item.id;
      if(localStorage.getItem(key))throw Error('Key conflict');
      const payload=JSON.stringify(item);
      localStorage.setItem(key,payload);
      if(localStorage.getItem(key)!==payload)throw Error('Storage not confirmed');
    } catch {
      notify('Could not save. Check browser storage permissions. The form is unchanged.');return;
    }
    render(false);
    $('history-title').focus();
    notify('Review saved locally. Your decision does not replace the research forecast.');
  }
  function recordList(store) {
    if(store.unavailable)return notice('This browser blocks local storage. Use the local server and allow storage to save reviews.','danger');
    const warning=store.skipped?notice(num(store.skipped,0)+' unreadable entries were excluded.','danger'):'';
    if(!store.rows.length)return warning+empty('No local review decisions saved in this browser.');
    return warning+
      `<div class="tools"><span class="hint">${num(store.rows.length,0)} saved · all horizons · most recent first</span><button type="button" class="alt" id="export-review">Export history · JSON</button></div>`+
      store.rows.map(r=>details(
        e(r.created.slice(0,19).replace('T',' ')+' UTC · '+month(r.target)+' · '+r.decision+' · '+usd(r.original,3)+(valid(r.proposal)?' to '+usd(r.proposal,3):' · no replacement')),
        `<p>${e(r.reason)}</p>`+facts([
          ['Origin / target',month(r.origin)+' / '+month(r.target)],['Review type',r.mode],
          ['Horizon',r.h+' month'+(r.h===1?'':'s')],['Volume under action',bushels(r.proposedVolume)],
          ['Outcome at entry',valid(r.outcomeAtEntry)?usd(r.outcomeAtEntry,3):'Pending'],
          ['Current observed proxy',valid(r.actual)?usd(r.actual,3):'Pending'],
          ['Absolute error before / after',usd(r.originalError,3)+' / '+usd(r.revisedError,3)],
          ['Change in absolute error',signed(r.changeInAbsoluteError,v=>usd(v,3))],
          ['Model version',String(r.version)],['Current snapshot',r.sourceHash===D.metadata.sha256?'Same source':'Updated source']
        ])+`<small>Event ID</small><code class="hash">${e(r.id)}</code>`)).join('');
  }
  // Replay only the held-out cases and keep this exercise separate from local decisions.
  function interventionPanel(cases) {
    const previous=new Map(seriesFor('naive').map(r=>[r.target,r.pred]));
    const definitions=[
      ['no review','Forest alone',r=>r.pred],
      ['all flags','All alerts',(r,flat)=>r.review?flat:r.pred],
      ['without SHAP','Omit SHAP alert',(r,flat)=>flagKeys(r).some(k=>k!=='unstable')?flat:r.pred],
      ['reverse signal','Double the gap',(r,flat)=>r.review?2*r.pred-flat:r.pred]
    ];
    const policies=definitions.map(([policyName,label,predict])=>{
      const results=cases.map(r=>{
        const x=predict(r,previous.get(r.target));
        const error=Math.abs(x-r.actual);
        // Wrong volume forgoes the entire incremental margin on the 200,000-bu block.
        const regret=Math.abs(policy(x).volume-policy(r.actual).volume)*Math.abs(r.actual-threshold);
        return {error,regret,diff:error-Math.abs(r.error),cost:regret-r.regret};
      });
      return {h:state.h,policy:policyName,label,mae:mean(results.map(r=>r.error)),
        regret:mean(results.map(r=>r.regret)),improved:results.filter(r=>r.diff<-1e-7).length,
        worse:results.filter(r=>r.diff>1e-7).length,worse_decision:results.filter(r=>r.cost>.01).length};
    });
    exportRows.policies=policies;
    const raised=cases.filter(r=>flagKeys(r).includes('unstable'));
    const unique=raised.filter(r=>flagKeys(r).length===1).length;
    const note=unique?`The SHAP warning acted alone in ${unique} months. Compare the two alert policies to isolate its effect.`:
      `The SHAP warning never triggered a substitution on its own. Removing it left the same decisions. Explanations may help a reviewer understand a forecast, but this replay shows no extra decision value from that alert.`;
    return panel('Did explanation warnings add value?',`All ${cases.length} test months · ${state.h}-month horizon · simulated rules`,
      table('Simulated forecast review policies',['Rule','MAE $/bu','Monthly regret','Smaller errors','Larger errors','Worse decisions'],
        policies.map(r=>[r.label,usd(r.mae,3),usd(r.regret,0),r.improved,r.worse,r.worse_decision]))+
      `<p class="explain">${note}</p>
       <p class="hint">Counts compare each rule with the forest alone. Worse decisions mean higher regret. All alerts substitute the last spread when any flag fires. Omitting the SHAP alert removes only the warning for unstable attribution. Doubling the gap moves the forest estimate as far again from the last spread on flagged months, a deliberately adverse policy.</p>
       <div class="actions">${csvButton('policies','Export review policies')}</div>`);
  }
  function review() {
    const all=seriesFor('ml'), store=journal();
    const queue=all.filter(r=>state.queue==='flagged'?+r.review===1:state.queue==='open'?!valid(r.actual):true);
    const f=queue.find(r=>r.target===state.reviewTarget)||queue.at(-1);
    if(!f)return filters(select('queue','Show cases',[['recent','All cases'],['flagged','Flagged only'],['open','Pending outcomes']],state.queue))+empty('No cases match this selection.');
    state.reviewTarget=f.target;
    const naive=seriesFor('naive').find(r=>r.target===f.target);
    const flagged=observed(all).filter(r=>+r.review===1);
    const ruleRows=observed(seriesFor('override'));
    const simulated=flagged.map(r=>{
      const revised=ruleRows.find(v=>v.target===r.target);
      return {target:r.target,before:r.pred,after:revised.pred,actual:r.actual,
        delta:Math.abs(revised.error)-Math.abs(r.error),cost:revised.regret-r.regret};
    });
    const better=simulated.filter(r=>r.delta<0).length,worse=simulated.filter(r=>r.delta>0).length;
    const oldest=simulated.slice().sort((a,b)=>b.delta-a.delta).slice(0,4);
    const current=store.rows.filter(r=>r.target===f.target&&r.h===state.h).length;
    return panel('Review queue','Choose a forecast. Historical cases are retrospective exercises.',
      filters(select('queue','Filter',[['recent','All cases'],['flagged','Flagged only'],['open','Pending outcomes']],state.queue),
        select('review-target','Target month',caseChoices(queue),f.target))+
      `<div class="tools"><span class="hint">${queue.length} cases · ${current} saved decisions on this case</span>${valid(f.actual)?pill('Historical replay','warn'):pill('Outcome pending')}</div>`)+
      pair(
        panel('Challenge the estimate','Planned '+month(f.origin)+' · '+state.h+'-month horizon',
          facts([['Forest spread',usd(f.pred,4)+'/bu'],['80% interval',interval(f.lo,f.hi)],
            ['Persistence',usd(naive.pred,4)+'/bu'],['Forest volume',bushels(f.action)],['Review policy',f.review?'Use persistence':'Keep forest']])+
          signalList(f)+`<button class="link" type="button" data-inspect="${f.target}">Examine SHAP contributions</button>`),
        panel('Record a decision','A new entry preserves the original estimate and any earlier decisions.',
          `<form id="review-form"><fieldset><legend>Analyst action</legend><div class="row">
           ${['Accept','Adjust','Reject'].map(name=>`<label class="radio"><input type="radio" name="decision" value="${name}" required>${name}</label>`).join('')}</div></fieldset>
           <label class="field" id="custom-value" hidden>Adjusted spread · USD/bu<input name="proposal" type="number" step="any" disabled></label>
           <p class="explain" id="review-effect">Accept keeps the estimate. Adjust records another spread. Reject sends the case back without a replacement.</p>
           <label class="field" for="reason">Reason for this decision<textarea id="reason" name="reason" required maxlength="800" placeholder="Which quote, cost or operating constraint supports your decision?"></textarea></label>
           <div class="actions"><button ${store.unavailable?'disabled':''} type="submit">Save review locally</button></div>
           <p class="hint">Changes stay in this browser and origin. Export your log for retention. Local storage can be cleared or edited. Do not enter confidential information.</p></form>`))+
      panel('Did automatic substitution help?','Flagged holdout months only. The rule replaces the forest with persistence. These are simulated actions.',
        metrics(['Flagged months',String(flagged.length),'Of '+observed(all).length+' outcomes'],['Error improved',String(better),'Lower absolute error'],
          ['Error worsened',String(worse),'Higher absolute error'],['Regret change',signed(mean(simulated.map(r=>r.cost)),compact),'Monthly, after less before'])+
        (worse?`<p><strong>Where substitutions hurt accuracy</strong></p>`+
          table('Largest adverse substitutions',['Target','Forest','Substitute','Observed','Δ absolute error','Δ regret'],oldest.filter(r=>r.delta>0).map(r=>[
            `<button class="link" data-review="${r.target}">${month(r.target)}</button>`,usd(r.before),usd(r.after),usd(r.actual),signed(r.delta,x=>usd(x,3)),signed(r.cost,x=>usd(x,0))
          ])):'')+
        '<p class="hint">A larger absolute error can leave the volume decision unchanged. These results do not measure analyst skill.</p>')+
      interventionPanel(observed(all))+
      `<section class="panel"><div class="panel-title"><h2 id="history-title" tabindex="-1">Local audit history</h2>
        <p class="hint">Outcomes match the target month against the currently loaded source after a rebuild. The original forecast, time and outcome at entry remain unchanged.</p></div>${recordList(store)}</section>`;
  }

  function sourceCheck() {
    const missing=D.prices.filter(p=>!['beans','meal','oil','gas','crude'].every(k=>valid(p[k])&&p[k]>0)).length;
    const breaks=D.prices.filter((p,i)=>i>0&&p.month!==offset(D.prices[i-1].month,1)).length;
    const duplicate=D.prices.length-new Set(D.prices.map(r=>r.month)).size;
    const calculation=D.prices.filter(p=>!valid(p.spread)||Math.abs(p.spread-.00045359237*(44*p.meal+11*p.oil-60*p.beans))>1e-6).length;
    const origin=last('ml')?.origin;
    const fresh=currentPrice()?.month===D.metadata.last&&D.metadata.last===offset(origin,-D.metadata.lag);
    return {missing,breaks,duplicate,calculation,fresh};
  }
  function governance() {
    const f=last('ml'),mon=monitor(f.target),q=sourceCheck();
    const tests=[1,3,6].map(h=>{
      const a=scores('ml',h),b=comparison('ml',h);
      return {selected:h===state.h,cells:[h+' mo',a.n,usd(a.mae,3),pct(a.coverage),signed(b.delta_mae,v=>usd(v,3)),
        interval(b.lower,b.upper,x=>usd(x,3)),signed(b.delta_regret,v=>usd(v,0)),interval(b.r_lower,b.r_upper,v=>usd(v,0))]};
    });
    const cfg=D.metadata.settings[state.h];
    const timeline=getRows('monitor').slice().sort((a,b)=>b.origin.localeCompare(a.origin));
    const versions=[...new Map(timeline.filter(x=>x.fit).map(x=>[x.fit,x])).values()];
    const links=[['Protocol','../PROTOCOL.md'],['Model card','../docs/model-card.md'],['Plant assumptions','../docs/finance.md'],['Data dictionary','../docs/data.md'],['CFO briefing','https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/release/CFO.pdf'],['Executive slides','https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/release/Briefing.pdf'],['Source manifest','../data/manifest.json'],['Monthly panel','../data/prices.csv']];
    const coverage=scores('ml').coverage;
    const source=D.metadata.url;
    const sourceLink=/^https:\/\/thedocs\.worldbank\.org\//.test(source)?`<a href="${e(source)}" target="_blank" rel="noreferrer">World Bank Pink Sheet</a>`:'World Bank Pink Sheet';
    exportRows.monitor=timeline;
    return context(f.target,'Model version '+D.metadata.version)+
      notice(`<strong>${assessment()?'Evaluate the challenger in a monitored pilot.':'Keep persistence as the default.'}</strong> ${coverage<.80?`Only ${pct(coverage)} of the forest’s realized targets fell inside the nominal 80% interval at this horizon. Treat the range as a diagnostic. Recalibrate and check coverage before operational use.`:'The band is a historical error range and cannot guarantee future coverage.'}`,'caution')+
      pair(
        panel('Snapshot checks','Validated for the saved planning origin. The application does not fetch live prices.',
          facts([['Source months',D.prices.length+' · '+month(D.prices[0].month)+' – '+month(currentPrice().month)],
            ['Invalid price rows',q.missing],['Monthly gaps or order breaks',q.breaks],['Duplicate months',q.duplicate],
            ['Spread mismatches',q.calculation],['Data age at issue',q.fresh?D.metadata.lag+' month':'Stale'],
            ['Downloaded · UTC',timestamp(D.metadata.downloaded)]])+
          `<p class="hint">${sourceLink} · monthly prices in nominal USD per metric tonne. The workbook can be revised. Historical availability assumes a one-month lag, not archived release vintages.</p>`+
          details('Inspect snapshot identity',`<p class="hint">Workbook modified ${e(D.metadata.modified||'unknown')}</p><code class="hash">${e(D.metadata.sha256)}</code>`)),
        panel('Current monitoring signals','Forest · '+month(f.origin)+' origin',
          facts([['6-month spread volatility',usd(mon.vol,3)+'/bu'],['High-volatility threshold',usd(mon.threshold,3)+'/bu'],
            ['Recent bias · 6 matured errors',usd(mon.recent_bias,3)+'/bu'],
            ['ML vs persistence',usd(mon.disagreement,3)+'/bu'],['SHAP movement',usd(mon.instability,3)+'/bu']])+
          signalList(f)+
          `<div class="actions">${action('review','Open the review queue')}</div>`))+
      panel('Replacement test','Paired forest minus persistence differences. Negative values favor the forest.',
        table('Dependent error intervals',['Lead','Months','MAE','Coverage','ΔMAE','95% interval · $/bu','Δ regret','95% interval · monthly $'],tests)+
        '<p class="hint">Both one-month upper endpoints must be below zero. The other horizons are exploratory. Intervals resample 12-month circular blocks 2,000 times to retain time dependence.</p>')+
      pair(panel('Training and refits','Selected on expanding annual validation origins in 2013–2018',
        facts([['Model family','Random forest'],['Trees',cfg.trees],['Maximum depth',cfg.depth],['Minimum leaf size',cfg.leaf],['Ridge penalty',cfg.alpha],
          ['Latest fit',month(mon.fit)],['Latest training label',month(mon.train_end)]])+
        '<p class="hint">The 2019 gap separates tuning from test outcomes. Models refit at first origin and quarterly, then once at the planning origin. Refresh with newly available labels and compare challengers on subsequent months before changing the rule.</p>'+
        details('Inspect model history',table('Fitted versions',['Fit','Latest training target','Calibration rows'],versions.map(v=>[month(v.fit),month(v.train_end),v.calibration_n]))+
          csvButton('monitor','Export monitoring log'))),
        panel('Scope and sources','Independent study · James N. Jean IV',
          `<p>44 lb of meal and 11 lb of oil less 60 lb of beans, each at the relevant price per pound. The resulting proxy excludes basis adjustments, transaction terms and plant costs.</p>
          <p>The quoted delivery points and historical definitions change. Directly comparing spreads across eras can confuse basis with profitability. Attribution is descriptive. None of the planning rules was tested with actual analysts.</p>
          <div class="actions">${links.map(([label,url])=>`<a href="${url}" target="_blank" rel="noreferrer">${label}</a>`).join('')}</div>`));
  }

  const pages={overview,forecasts,drivers:explain,finance:financing,scenarios,review,governance};
  function notify(message) {
    $('announcement').textContent=message;
    clearTimeout(notify.timer);
    notify.timer=setTimeout(()=>{ $('announcement').textContent=''; },5500);
  }
  function blocked(message) {
    $('heading').textContent='Planning paused';
    $('controls').replaceChildren();
    page.innerHTML=notice(`<strong>Snapshot check failed.</strong> ${e(message)} Rebuild the project from the verified source files before making a decision.`,'danger');
  }
  function render(top=true,focusId='') {
    const view=location.hash.slice(1);
    state.view=Object.hasOwn(pages,view)?view:'overview';
    document.title=titles[state.view][0]+' · Agricultural Intelligence';
    $('heading').textContent=titles[state.view][0];
    $('nav').innerHTML=Object.entries(titles).map(([key,[long,label,path]])=>
      `<a href="#${key}" ${state.view===key?'aria-current="page"':''} aria-label="${e(long)}">
        <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${path}"/></svg>${e(label)}</a>`).join('');
    $('controls').innerHTML=`<span class="label">Horizon</span><div class="seg" role="group" aria-label="Forecast horizon">${[1,3,6].map(h=>`<button type="button" id="h-${h}" data-h="${h}" aria-pressed="${state.h===h}">${h} mo</button>`).join('')}</div>${workbook}`;
    try {
      page.innerHTML=pages[state.view]();
      bindCharts(page);
      if(top){window.scrollTo({top:0});page.focus({preventScroll:true});}
      else if(focusId)$(focusId)?.focus({preventScroll:true});
    } catch(err) {
      console.error(err);blocked('The selected evidence could not be reconciled.');
    }
  }
  function navigate(key) {
    if(location.hash==='#'+key)render();
    else location.hash=key;
  }
  function applyScenario() {
    let params={};
    for(const [key,,,,,scale=1] of parameters){
      const field=$('input-'+key);
      if(!field.validity.valid || !valid(field.valueAsNumber)) {
        $('scenario-output').innerHTML=notice('Correct the highlighted assumptions to resume. Percentages use points, and inventory days must be whole numbers.','danger');
        return;
      }
      params[key]=field.valueAsNumber/scale;
    }
    if(!$('case').querySelector('[value="Custom"]'))$('case').add(new Option('Custom inputs','Custom'));
    $('case').value='Custom';
    state.case='Custom';
    state.assumptions=params;
    $('scenario-output').innerHTML=scenarioOutputs();
  }
  function reviewEffect() {
    const decision=new FormData($('review-form')).get('decision');
    const field=$('review-form').elements.proposal;
    const f=seriesFor('ml').find(r=>r.target===state.reviewTarget);
    $('custom-value').hidden=decision!=='Adjust';
    field.disabled=decision!=='Adjust';
    field.required=decision==='Adjust';
    const delta=field.valueAsNumber-f.pred;
    $('review-effect').textContent=decision==='Reject'?'Send for follow-up. No volume is assigned by this action.':
      decision==='Accept'?'Keep '+usd(f.pred,4)+'/bu, corresponding to '+bushels(f.action)+'.':
      !valid(field.valueAsNumber)?'Enter an alternative gross spread, including its sign.':
      `Change ${signed(delta,x=>usd(x,4))}/bu. Implied change ${signed(delta*f.action,compact)} at the original volume. Proposed plan ${bushels(policy(field.valueAsNumber).volume)}.`;
  }
  function validate() {
    if(!D?.finance || !D.prices?.length || !D.metadata?.sha256 || !D.forecasts?.length)throw Error('Required data is missing.');
    const qa=sourceCheck();
    if(!qa.fresh || qa.breaks || qa.missing || qa.duplicate || qa.calculation || D.prices.length!==D.metadata.n)
      throw Error('Monthly inputs are missing, stale, duplicated or inconsistent.');
    for (const h of [1,3,6]) {
      const f=last('ml',h),rows=seriesFor('ml',h), cfg=D.finance.forecast[h];
      if(!valid(f.pred)||!cfg||!valid(f.lo)||!valid(f.hi)||f.lo>f.hi ||f.origin!==D.finance.origin||
         rows.some(r=>offset(r.origin,h)!==r.target)||cfg.month!==f.target)
        throw Error('Forecast alignment failed.');
      const calc=statement(triple(cfg),D.finance.defaults);
      if(!valid(calc.operating_profit)||Math.abs(calc.operating_profit-cfg.operating_profit)>.02)
        throw Error('The component forecast does not reconcile to the plant statement.');
    }
  }
  try { validate(); }
  catch(err){blocked(err.message);return;}
  $('coverage').textContent=`World Bank Pink Sheet · ${D.prices.length} monthly observations through ${month(D.metadata.last)} · Downloaded ${timestamp(D.metadata.downloaded)} UTC · Snapshot v${D.metadata.version}`;
  document.addEventListener('click',event=>{
    const el=event.target.closest('button');
    if(!el||el.type==='submit')return;
    const {go,h,model,csv,review,inspect}=el.dataset;
    if(go){
      if(go==='review'){state.reviewTarget=null;state.queue='recent';}
      if(go==='drivers')state.inspect=null;
      navigate(go);
    } else if(h) {
      if(state.h===+h)return;
      state.h=+h;state.inspect=null;state.reviewTarget=null;
      render(false,'h-'+h);
    } else if(model){state.model=model;render();}
    else if(review){state.queue='recent';state.reviewTarget=review;navigate('review');}
    else if(inspect){state.inspect=inspect;navigate('drivers');}
    else if(csv)exportCsv(csv);
    else if(el.id==='save-note'){
      const r=D.report.find(row=>+row.h===state.h);
      download('planning-note-'+state.h+'m.txt',r.summary+'\n\nSource snapshot '+D.metadata.sha256+'\nEvidence '+(r.sources||[]).join(', '));
    }else if(el.id==='export-review'){
      download('review-export-'+new Date().toISOString().slice(0,10)+'.json',JSON.stringify(journal().rows,null,2),'application/json');
    }else if(el.id==='reset-case'){changePreset('Base');render(false,'reset-case');}
  });
  page.addEventListener('change',event=>{
    const {id,value}=event.target;
    if(event.target.name==='decision'){reviewEffect();return;}
    if(event.target.tagName!=='SELECT')return;
    switch(id){
      case 'period':state.period=+value;break;
      case 'model':state.model=value;break;
      case 'inspect':state.inspect=value;break;
      case 'driver-limit':state.drivers=+value;break;
      case 'queue':state.queue=value;state.reviewTarget=null;break;
      case 'review-target':state.reviewTarget=value;break;
      case 'case':if(value!=='Custom')changePreset(value);break;
      default:return;
    }
    render(false,id);
  });
  page.addEventListener('input',event=>{
    if(event.target.dataset.plant)applyScenario();
    if(event.target.name==='proposal')reviewEffect();
  });
  page.addEventListener('submit',writeReview);
  window.addEventListener('hashchange',()=>{if(location.hash!=='#workspace')render();});
  render(false);
})();
