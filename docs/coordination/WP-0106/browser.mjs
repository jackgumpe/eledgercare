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
  const url=pathToFileURL(resolve('docs/research/WP-0106/map.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<80;i++){
    if(await evaluate("document.getElementById('codes')?.children.length===11"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  const ref=readFileSync('docs/coordination/WP-0106/checks.txt','utf8').trim().split('\n').slice(0,11)
      .map(line=>{const [k,...c]=line.split(/\s+/);return [k,c.join('')]})
  assert.deepEqual(await evaluate("signatures"),ref)
  assert.equal(await evaluate("document.querySelectorAll('.node').length"),13)
  for(const n of [1280,896]){
    const result=await evaluate(`(()=>{
      $('in${n}').click()
      const states=[]
      const pick=(s,v)=>{s.value=v;s.dispatchEvent(new Event('change'))}
      const left=()=>[...document.querySelectorAll('#codes .fit')].map(row=>row.children[0].textContent)
      for(const [name,c] of signatures){
        $('clear').click()
        if(left().length!==11)throw Error('reset')
        pick($('demo'),name)
        if(left().join()!==name||!$('mode').innerText.includes('Simulated'))throw Error('simulation')
        for(let i=0;i<12;i++){
          pick(options[i],c[i]==='0'?'1':'0')
          if(left().length!==0)throw Error('bit change')
          pick(options[i],c[i])
        }
        $('clear').click()
        for(const i of [0,4,5,7,8])pick(options[i],c[i])
        states.push(left().join())
        pick(options[2],'×')
        if(left().length!==0)throw Error('unexpected raw word')
      }
      $('clear').click()
      return states
    })()`)
    assert.deepEqual(result,ref.map(r=>r[0]))
  }
  await evaluate("document.getElementById('in1280').click();$('demo').value='S128';$('demo').dispatchEvent(new Event('change'));$('in896').click()")
  assert.equal(await evaluate("document.querySelectorAll('#codes .fit').length"),11)
  await evaluate("$('in1280').click()")
  assert.equal(await evaluate("document.querySelector('#codes .fit b').textContent"),'S128')
  await evaluate("$('clear').click()")
  for(const width of [1220,780,390,320]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:width>1000?950:1000,deviceScaleFactor:1,mobile:false})
    const clicks=await evaluate(`(()=>[...document.querySelectorAll('.node')].reverse().map(el=>{
        el.click()
        return [document.documentElement.scrollWidth<=innerWidth,$('detail').querySelector('h2').innerText===el.innerText,
                el.getAttribute('aria-pressed'),document.querySelectorAll('.node[aria-pressed=true]').length]
    }))()`)
    for(const state of clicks)assert.deepEqual(state,[true,true,'true',1])
    await evaluate("window.scrollTo(0,0)")
    if(width===1220||width===390){
      const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})
      writeFileSync(join(root,'map-'+width+'.png'),Buffer.from(shot.data,'base64'))
    }
  }
  console.log('13 choices × 4 widths, 11 matching signatures × 2 shapes, 264 bit flips, 22 other words, 22 reduced signatures and independent shape states passed')
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
