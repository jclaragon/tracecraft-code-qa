// node compare.mjs PATH_TO_12.4.1_JS PATH_TO_13.0.0_beta.6_JS
import assert from 'node:assert/strict';
import path from 'node:path';
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { labelRange } from './range.mjs';
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const versions=['12.4.1','13.0.0-beta.6'];
const input=fs.readFileSync(new URL('study.mmd',import.meta.url),'utf8').trim();
const d=['2021-01-11','2021-03-08','2021-05-10','2021-06-07','2021-08-16','2021-08-17'];
const ticks=['02','03','04','05','06','07','08'].map(x=>'2021-'+x+'-01');
const explicit=input.split('\n').map((line,i)=>i<2?line:
  line.slice(0,line.indexOf('p'+(i-1)+',')+3)+' '+d[i-2]+', '+d[i-1]).join('\n')
  .replace('gantt\n','gantt\n    dateFormat YYYY-MM-DD\n');
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});
try {
const records=[];
for (const [idx,version] of versions.entries()) {
  for (const width of [1136,640,390]) {
    const ctx=await browser.newContext({viewport:{width,height:820},deviceScaleFactor:1,
      timezoneId:"UTC",locale:"en-US",offline:true,acceptDownloads:false,serviceWorkers:'block'});
    await ctx.route('**/*',r=>r.abort());
    const page=await ctx.newPage();
    await page.setContent('<!DOCTYPE html><meta charset="utf-8"><style>body{margin:0;background:white} svg{display:block}</style><main></main>');
    await page.addScriptTag({path:path.resolve(process.argv[idx+2])});
    await page.addScriptTag({content:labelRange.toString()});
    const res=await page.evaluate(async ({input,explicit,d})=>{
      const m=window.mermaid;
      m.initialize({startOnLoad:false,securityLevel:'strict'});
      const mount=document.querySelector('main');
      async function render(value,id){
        const r=await m.render(id,value);
        mount.innerHTML=typeof r==='string'?r:r.svg;
        return mount.querySelector('svg');
      }
      const positions=s=>[...s.querySelectorAll('rect.task')].map(r=>['x','y','width','height'].map(k=>+r.getAttribute(k)));
      const baseline=positions(await render(explicit,'control'));
      const graph=await render(input,'trial');
      const before=positions(graph);
      const tickLabels=()=>[...graph.querySelectorAll('text')].map(t=>t.textContent.trim()).filter(t=>/^\d{4}-\d{2}-\d{2}$/.test(t));
      const originalTicks=tickLabels();
      let actual=null;
      if(m.mermaidAPI?.getDiagramFromText){
        const model=await m.mermaidAPI.getDiagramFromText(input);
        actual=model.db.getTasks().map(t=>[t.startTime,t.endTime].map(v=>new Date(v).toISOString().slice(0,10)));
      }
      const first=graph.outerHTML;
      const height=graph.viewBox.baseVal.height;
      labelRange(graph,d[0],d.at(-1));
      labelRange(graph,d[0],d.at(-1));
      const captions=[...graph.querySelectorAll('[data-schedule-range] text')];
      const bounds=captions.map(t=>t.getBoundingClientRect());
      const box=graph.getBoundingClientRect();
      const invalid=[['2021-02-29',d[5]],[d[5],d[0]],['2021-01-02T10:00:00',d[5]]].map(pair=>{
        try{labelRange(graph,...pair);return false;}catch(e){return e.name==='RangeError';}
      });
      return {first,after:graph.outerHTML,originalTicks,updatedTicks:tickLabels(),before,baseline,annotated:positions(graph),actual,
        heightAdded:graph.viewBox.baseVal.height-height,labels:captions.map(x=>x.textContent.trim().replace(/\s+/g,' ')),
        separated:bounds[0].right < bounds[1].left && bounds.every(r=>r.width>0&&r.top>=box.top-1&&r.bottom<=box.bottom+1&&r.left>=box.left-1&&r.right<=box.right+1),invalid};
    },{input,explicit,d});
    const {first,after,...measure}=res;
    assert.equal(res.before.length,5);
    assert.deepEqual(res.baseline,res.before);
    assert.deepEqual(res.before,res.annotated);
    assert.deepEqual(res.originalTicks,ticks);
    assert.deepEqual(res.originalTicks,res.updatedTicks);
    assert.deepEqual(res.labels,['Start '+d[0],'End '+d[5]]);
    assert.equal(res.heightAdded,40);assert(res.separated);assert(res.invalid.every(Boolean));
    if(idx===0)assert.deepEqual(res.actual,d.slice(0,-1).map((v,i)=>[v,d[i+1]]));
    if(idx===1 && width===1136 && process.env.CARD==='1'){
      await page.setViewportSize({width:1232,height:818});
      await page.setContent(fs.readFileSync(new URL('compare.html',import.meta.url),'utf8').replace('<!--original-->',first).replace('<!--labelled-->',after));
      await page.evaluate(()=>document.fonts.ready);
      const dims=await page.locator('body').boundingBox();
      assert(dims.height<=820);
      await page.locator('body').screenshot({path:'comparison.png'});
    }
    records.push({version,width,...measure});
    console.log(version,width,res.labels.join(' / '),res.separated);
    await ctx.close();
  }
}
fs.writeFileSync('results.json',JSON.stringify({timezone:'UTC',browser:browser.version(),records},null,2)+'\n');
} finally {await browser.close();}
