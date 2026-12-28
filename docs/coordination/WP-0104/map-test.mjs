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
  const url=pathToFileURL(resolve('docs/research/WP-0104/map.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<80;i++){
    if(await evaluate("document.getElementById('winner')?.textContent==='Min 6 IDs'"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  assert.equal(await evaluate("document.querySelectorAll('#choices button').length"),6)
  const data=readFileSync('docs/coordination/WP-0104/checks.txt','utf8').split('\n')
    .filter(row=>/^[2-8] \d+ \d+ /.test(row)).map(row=>row.split(' ').slice(0,3).map(Number))
  assert.equal(data.length,14)
  for(const [n,scene] of ['short','dense'].entries()){
    const ref=data.slice(n*7,n*7+7)
    const results=await evaluate(`(()=>{$('${scene}').click();return Array.from({length:101},(_,i)=>{
      $('ratio').value=String(i);$('ratio').dispatchEvent(new Event('input'))
      return [$('winner').textContent,[...document.querySelectorAll('.barrow strong')].map(b=>Number(b.textContent))]})})()`)
    for(let i=0;i<=100;i++){
      const expected=[...ref.map(([k,b,h])=>100*h-i*b),0]
      assert.deepEqual(results[i][1],expected.map(v=>v/100))
      assert.equal(results[i][0],expected.flatMap((v,j)=>v!==Math.max(...expected)?[]:j===7?['Stay serial']:['Min '+(j+2)+' IDs']).join(' or '))
    }
  }
  await evaluate("$('ratio').value=80;update()")
  for(const width of [1220,390]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:width>600?1530:2350,deviceScaleFactor:1,mobile:false})
    for(const i of [1,2,3,4,5,0]){
      const state=await evaluate(`(()=>{$('choices').children[${i}].click();return [document.documentElement.scrollWidth<=innerWidth,$('detail').innerText.includes('Branch 0${i+1}'.toUpperCase()),$('choices').children[${i}].getAttribute('aria-pressed')]})()`)
      assert.deepEqual(state,[true,true,'true'])
    }
    const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})
    writeFileSync(join(root,'map-'+width+'.png'),Buffer.from(shot.data,'base64'))
  }
  console.log('6 branches at desktop and mobile widths, 202 policy scenarios against the CPU replay, all bars and winners passed')
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
