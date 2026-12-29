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
  const url=pathToFileURL(resolve('docs/research/WP-0113/explorer.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<100;i++){
    if(await evaluate("document.getElementById('map')?.childElementCount>1"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  const result=await evaluate(`(()=>{
    let rejected=[],guard=[],total=0
    if(el("map").children.length!==64||el("map").querySelectorAll(".fail").length!==3||
       el("map").querySelectorAll(".good").length!==1)throw Error("map")
    for(const [k,e] of [...el("map").children].entries()){
      e.click()
      total+=data.w[k].tokens
      for(let i=0;i<3;i++){
        el("picker").children[i].click()
        const n=3*k+i+1, row=data.p[n-1]
        if(page!==n||el("raw").textContent!==row.raw||el("original").textContent!==row.lines.join("\\n")||
           el("runs").children.length!==4||el("number").valueAsNumber!==n)throw Error("page "+n)
        if(row.failed){
          rejected.push(n)
          if(!el("raw").querySelector("mark"))throw Error("mark")
        }
        if(row.guard){
          guard.push(n)
          if(document.querySelectorAll("#samples .repeated").length!==4)throw Error("repetition")
        }
      }
    }
    el("number").value=0;el("go").click()
    if(page!==192||!el("next").disabled)throw Error("range")
    el("number").value=2;el("go").click();el("prev").click()
    if(page!==1||!el("prev").disabled)throw Error("first")
    el("next").click()
    if(page!==2)throw Error("step")
    return {rejected,guard,total}
  })()`)
  assert.deepEqual(result,{rejected:[67,124,184],guard:[4,67,124,184],total:24565})
  for(const width of [1200,800,390,320]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:920,deviceScaleFactor:1,mobile:false})
    for(const id of [1,4,67,124,184,192]){
      const report=await evaluate(`(()=>{
        show(${id})
        const issues=[...document.querySelectorAll('section,pre,nav,.tools,.run,#map,button')].filter(el=>el.scrollWidth>el.clientWidth+1)
        const m=el("raw").querySelector("mark"),box=el("raw").getBoundingClientRect()
        if(m&&(m.getBoundingClientRect().top<box.top||m.getBoundingClientRect().top>box.bottom))throw Error('mark invisible')
        return [document.documentElement.scrollWidth,innerWidth,issues.map(x=>x.textContent.slice(0,45))]
      })()`)
      assert.equal(report[0]<=report[1]&&!report[2].length,true,id+' overflow at '+width+' '+JSON.stringify(report))
      if([1200,390].includes(width)&&id===67){
        const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})
        writeFileSync(join(root,'explorer-'+id+'-'+width+'.png'),Buffer.from(shot.data,'base64'))
      }
    }
  }
  console.log('All 192 pages and 64 windows verified. Navigation, highlights and layout at 1200, 800, 390 and 320 pixels',result)
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
