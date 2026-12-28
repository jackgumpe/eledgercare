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
  const url=pathToFileURL(resolve('docs/research/WP-0108/explorer.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<100;i++){
    if(await evaluate("document.getElementById('choices')?.childElementCount>1"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  const result=await evaluate(`(()=>{
    let tested=0,different=0
    for(const [i,t] of model.triples.entries()){
      let match=false
      for(let k=0;k<3;k++){
        const a=order(t,k,false),b=order(t,k,true)
        const [ref,arm,old]=t.slice(3+3*k,6+3*k)
        if(a.value!==scalar(ref)||b.value!==scalar(old)) throw Error("computed order "+i)
        if(ref!==old)match=true
        if(i%64===0){
          renderProbe(i,k)
          const values=Array.from($('outputs').querySelectorAll('.num'),c=>c.textContent)
          if(values.join(',')!==[ref,arm,old].map(scalar).join(','))throw Error('rendered result')
        }
        tested++
      }
      if(match)different++
    }
    if(different!==model.probes.old_triples)throw Error('distinction')
    for(const [i,[key,w]] of words.entries()){
      renderWord(i)
      const values=Array.from($('bits').querySelectorAll('.num'),c=>c.textContent)
      if(values.join(',')!==[w.native,w.gate,w.previous_grid].map(hex).join(','))throw Error(key)
    }
    renderWord(0)
    let tests=0
    for(const key of Object.keys(model.clocks)){
      for(const control of ['packed','direct']){
        $('population').value=key
        $('control').value=control
        renderClock()
        const m=model.clocks[key]
        const bars=Array.from($('passes').querySelectorAll('.right'),c=>Number(c.textContent))
        const ns=m.times.map(row=>Object.fromEntries(row))
        if(bars.length!==12||bars.some((x,i)=>Math.abs(x-(ns[i][control]-ns[i].gate)/m.stats.rounds/1000)>.005001))throw Error('bars')
        for(const name of ['gate','packed','direct']){
          if(!$('numbers').textContent.includes(m.stats.median_us[name].toFixed(3)))throw Error('time')
        }
        tests++
      }
    }
    $('population').value='w02-2';$('control').value='packed';renderClock()
    ix=4095;findDifference()
    const start=ix
    $('next').click();$('back').click()
    if(ix!==start)throw Error("probe nav")
    $('pick').value='0';$('pick').onchange();if(ix!==start)throw Error("bounds")
    return [tested,different,words.length,tests]
  })()`)
  assert.equal(result[0],12288)
  assert.equal(result[1],2678)
  assert.equal(result[2],139)
  assert([0,8].includes(result[3]))
  for(const width of [1200,800,390,320]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:1080,deviceScaleFactor:1,mobile:false})
    for(const id of ['probe','reg','time']){
      await evaluate('view("'+id+'")')
      assert.equal(await evaluate('document.documentElement.scrollWidth<=innerWidth'),true,id+' overflow at '+width)
      if([1200,390].includes(width)){
        const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})
        writeFileSync(join(root,'explorer-'+id+'-'+width+'.png'),Buffer.from(shot.data,'base64'))
      }
    }
  }
  console.log('Verified placements, distinguishing triples, saved coordinates, timing comparisons',result,'on four viewport widths')
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
