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
  const url=pathToFileURL(resolve('docs/research/WP-0115/explorer.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<100;i++){
    if(await evaluate("document.getElementById('meter')?.childElementCount===34"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  for(const width of [1200,800,390,320]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:980,deviceScaleFactor:1,mobile:false})
    const checks=await evaluate(`(()=>{
      let rejected=[]
      for(const mode of ["stock","candidate"]){
        document.getElementById(mode).click()
        for(let i=0;i<8;i++){
          document.getElementById("order"+i).click()
          const row=cases[i],v=row[mode]
          if(document.querySelectorAll(".mismatch").length!==34-v.matched)throw Error("mismatch")
          if(document.querySelectorAll("#meter span").length!==34)throw Error("strip")
          if(document.getElementById("header").textContent!==v.header)throw Error("header")
          if(document.getElementById("order"+i).getAttribute("aria-pressed")!=="true")throw Error("selection")
          if(document.getElementById("out").classList.contains("bad"))rejected.push(mode+" "+row.order)
          if(document.documentElement.scrollWidth>innerWidth)throw Error("overflow")
        }
      }
      return rejected
    })()`)
    assert.deepEqual(checks,["stock 432","stock 553","stock 677","candidate 701"])
    if(width===1200||width===390){
      const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})
      writeFileSync(join(root,'pair-'+width+'.png'),Buffer.from(shot.data,'base64'))
    }
  }
  console.log('Checked 8 pairs in both histories at 1200, 800, 390 and 320 px. All 64 states passed.')
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
