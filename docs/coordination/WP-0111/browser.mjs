// Verify the self-contained report on an isolated headless Chrome profile, no server.
import {spawn} from 'node:child_process'
import {mkdtempSync,writeFileSync,readFileSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const root = process.argv[2]
const profile = mkdtempSync(join(root,'chrome-'))
const chrome = spawn('/usr/bin/google-chrome',[
  '--headless','--disable-gpu','--disable-background-networking','--disable-extensions',
  '--disable-sync','--no-first-run','--no-default-browser-check','--no-pings',
  '--host-resolver-rules=MAP * ~NOTFOUND','--remote-debugging-pipe','--user-data-dir='+profile,
  '--disk-cache-size=1024','about:blank'
],{stdio:['ignore','ignore','ignore','pipe','pipe'],env:{...process.env,HOME:profile,CUDA_VISIBLE_DEVICES:''}})
const timer=setTimeout(()=>{chrome.kill();process.exit(2)},45000)
const tasks=new Map()
let serial=1, body=''
chrome.stdio[4].setEncoding('utf8')
chrome.stdio[4].on('data',chunk=>{
  body+=chunk
  while(body.includes('\0')){
    const end=body.indexOf('\0')
    const msg=JSON.parse(body.slice(0,end))
    body=body.slice(end+1)
    if(tasks.has(msg.id)){
      const resolve=tasks.get(msg.id);tasks.delete(msg.id);resolve(msg)
    }
  }
})
async function cmd(method,params={},sessionId){
  const id=serial++
  const reply=new Promise(ok=>tasks.set(id,ok))
  chrome.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0')
  const packet=await reply
  if(packet.error)throw Error(JSON.stringify(packet.error))
  return packet.result
}
try{
  const page=(await cmd('Target.createTarget',{url:'about:blank'})).targetId
  const sid=(await cmd('Target.attachToTarget',{targetId:page,flatten:true})).sessionId
  const send=(op,args)=>cmd(op,args,sid)
  const evaluate=async expression=>{
    const r=await send('Runtime.evaluate',{expression,returnByValue:true})
    if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails))
    return r.result.value
  }
  const url=pathToFileURL(resolve('docs/research/WP-0111/explorer.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<100;i++){
    if(await evaluate("document.getElementById('pages')?.childElementCount>1"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  const result=await evaluate(`(()=>{
    let decisions=0, windows=0, snapshots=0, layers=0;
    for(const c of $('contrast').options){
      for(const u of $('unit').options){
        $('contrast').value=c.value;
        $('unit').value=u.value;
        $('contrast').onchange();
        const expected=model.clocks.comparisons[c.value][u.value];
        const text=$('timeResult').textContent;
        if(!text.includes(expected.outcome)||!text.includes(expected.reduction_pct.toFixed(2)+'%'))throw Error('decision')
        for(const ns of expected.delta_ns)if(!text.includes((ns/1e9).toFixed(3)))throw Error("difference")
        decisions++;
      }
    }
    $('contrast').selectedIndex=0;$('unit').selectedIndex=0;$('unit').onchange();
    $('btn-windows').click()
    for(const [j,button] of [...$('pages').children].entries()){
      button.click();
      const vals=[...$('preview').querySelectorAll('.val')].map(x=>parseFloat(x.textContent))
      for(const [i,a] of engines.entries()){
        if(vals[i]!==+model.clocks.arms[a][model.keys[j]].mean_s.toFixed(3))throw Error("window")
      }
      windows++;
    }
    group(1);
    $('btn-memory').click();
    for(let i=0;i<3;i++){
      $('resident').selectedIndex=i;$('resident').onchange()
      const rows=[...$('memResult').querySelectorAll('tbody tr')]
      for(const [j,k] of ['before','packed','ready','last','after'].entries()){
        const a=model.residence[i][k];
        if(rows[j].cells[1].textContent!==(a.allocated/1048576).toFixed(1)||
           rows[j].cells[2].textContent!==(a.reserved/1048576).toFixed(1)) throw Error('memory')
        snapshots++
      }
    }
    $('btn-proof').click()
    for(const [j,button] of [...$('dots').children].entries()){
      button.click()
      const got=[...$('layerResult').querySelectorAll('.val')].map(el=>+el.textContent.replaceAll(',',''))
      if(JSON.stringify(got)!==JSON.stringify(model.coverage[j]))throw Error("histogram")
      layers++;
    }
    return [decisions,windows,snapshots,layers]
  })()`)
  assert.deepEqual(result,[9,16,15,11])
  for(const width of [1200,800,390,320]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:1120,deviceScaleFactor:1,mobile:false})
    for(const id of ['time','windows','memory','proof']){
      await evaluate('$("btn-'+id+'").click()')
      const report=await evaluate(`(()=>{
        const issues=[...document.querySelectorAll('.metric, .val, .word, .item, .formula, .tools, nav')].filter(el=>el.scrollWidth>el.clientWidth+1)
        return [document.documentElement.scrollWidth,innerWidth,issues.map(x=>x.textContent.slice(0,45))]
      })()`)
      assert.equal(report[0]<=report[1]&&!report[2].length,true,id+' overflow at '+width+' '+JSON.stringify(report))
      if([1200,390].includes(width)){
        const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})
        writeFileSync(join(root,'explorer-'+id+'-'+width+'.png'),Buffer.from(shot.data,'base64'))
      }
    }
  }
  console.log('Checked comparisons, page groups, memory snapshots and layer histograms',result,'at 1200, 800, 390 and 320 pixels')
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
