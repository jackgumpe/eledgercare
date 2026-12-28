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
  const url=pathToFileURL(resolve('docs/research/WP-0107/explorer.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<100;i++){
    if(await evaluate("document.getElementById('grid')?.childElementCount>1"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  const result=await evaluate(`(()=>{
    let probes=0
    for(const k of ['1280','896']){
      $('width').value=k
      $('width').onchange()
      for(const row of data.examples[k]){
        if(inputs.map(el=>el.valueAsNumber).join()!==row.slice(0,3).join())throw Error('probe columns')
        if(!$('note').textContent.includes('GPU observation'))throw Error('observation')
        for(const [i,arm] of ['native','grid'].entries()){
          const text=$(arm).querySelector('.detail').textContent
          if(!text.includes(row[3+i]?'0x3f80':'0x0000'))throw Error('word')
        }
        probes++
        $('example').click()
      }
      for(const value of [k,'',1.25,-1,inputs[0].value]){
        inputs[2].value=value
        render()
        if($('grid').children.length)throw Error('did not reject invalid')
      }
      $('reset').click()
      if(!$('grid').children.length)throw Error('reset')
    }
    for(const key of Object.keys(data.times)){
      $('clock').value=key
      $('clock').onchange()
      for(const name of ['packed','direct','gather']){
        if(!$('bars').textContent.includes(data.times[key].median_us[name].toFixed(1)))throw Error('time')
      }
    }
    $('width').value='1280'
    $('width').onchange()
    return [probes,$('clock').children.length]
  })()`)
  assert.deepEqual(result,[20,4])
  for(const width of [1200,800,390,320]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:1030,deviceScaleFactor:1,mobile:false})
    assert.equal(await evaluate('document.documentElement.scrollWidth<=innerWidth'),true)
    if([1200,390].includes(width)){
      const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})
      writeFileSync(join(root,'explorer-'+width+'.png'),Buffer.from(shot.data,'base64'))
    }
  }
  console.log('20 GPU triples matched, ten invalid states rejected, four clock populations verified at four viewport widths')
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
