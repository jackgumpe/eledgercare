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
  const url=pathToFileURL(resolve('docs/research/WP-0114/explorer.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<100;i++){
    if(await evaluate("document.getElementById('rows')?.childElementCount>=2"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  for(const width of [1200,800,390,320]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:980,deviceScaleFactor:1,mobile:false})
    const scores=await evaluate(`(()=>{
      const cases=[]
      for(let i=0;i<4;i++){
        document.getElementById("choices").children[i].click()
        const row=[]
        for(const mode of ["pageOnly","both"]){
          document.getElementById(mode).click()
          const winner=document.querySelector(".win .label").textContent
          const excluded=document.querySelectorAll(".out").length
          if(excluded!==(mode==="both"?1:0))throw Error("excluded")
          if(document.documentElement.scrollWidth>innerWidth)throw Error("overflow")
          row.push(winner)
        }
        cases.push(row)
      }
      document.getElementById("choices").children[1].click()
      return cases
    })()`)
    assert.deepEqual(scores,[["“271”","“271”"],["Space","Comma"],["Space","“poly”"],["Space","“poly”"]])
    if(width===1200||width===390){
      const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})
      writeFileSync(join(root,'guard-'+width+'.png'),Buffer.from(shot.data,'base64'))
    }
  }
  console.log('Compared four cases in both modes at 1200, 800, 390 and 320 px. All 32 states verified.')
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
