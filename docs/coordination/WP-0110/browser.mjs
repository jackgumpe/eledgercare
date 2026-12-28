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
  const url=pathToFileURL(resolve('docs/research/WP-0110/explorer.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<100;i++){
    if(await evaluate("document.getElementById('choices')?.childElementCount>1"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  const result=await evaluate(`(()=>{
    let tested=0,readings=0,interactions=0
    for(const stage of ['gate','up','down']){
      $('btn-reg').click()
      $('stage').value=stage
      $('stage').onchange()
      const count=({gate:139,up:136,down:141})[stage]
      if(words.length!==count||$('dots').childElementCount!==count)throw Error("coordinates")
      for(const [i,w] of words.entries()){
        $('dots').children[i].click()
        if(+$('choices').value!==i)throw Error("selection")
        const v=[...$('words').querySelectorAll('code')].map(c=>parseInt(c.textContent,16))
        if(v.join(',')!==[w.native,w.previous_grid,w[stage==='down'?'down':'both'],w.all].join(','))throw Error("word")
        readings+=2
      }
      $('next').click()
      if(+$('choices').value!==0)throw Error("wrap forward")
      $('back').click()
      if(+$('choices').value!==count-1)throw Error("wrap back")
      $('next').click()
    }
    for(const [label,obj] of Object.entries(model.clocks)){
      $('btn-time').click()
      $('population').value=label
      $('population').onchange()
      const ns=obj.times.map(row=>Object.fromEntries(row)), scale=obj.stats.rounds*1000
      for(const [key,d] of Object.entries(obj.stats.decisions)){
        const [a,c]=key.split('_vs_')
        $('test').value=key
        $('test').onchange()
        const bars=Array.from($('passes').querySelectorAll('.val'),el=>+el.textContent)
        if(bars.length!==10||bars.some((v,i)=>Math.abs(v-(ns[i][c]-ns[i][a])/scale)>.000501))throw Error("bars")
        for(const k of ['both','down','all','packed','direct',c]){
          if(!$('medians').textContent.includes(obj.stats.median_us[k].toFixed(3)))throw Error("median")
        }
        if(!$('stats').textContent.includes(d.wins+' / 10'))throw Error("wins")
        tested++
      }
      $('btn-add').click()
      const values=Array.from($('effect-bars').querySelectorAll('.val'),el=>+el.textContent)
      if(values.length!==10||values.some((v,i)=>{
        const t=ns[i]
        return Math.abs(v-(t.down+t.both-t.packed-t.all)/scale)>.000501
      }))throw Error("effect")
      interactions+=10
    }
    if(tested){
      $('population').value='w02-2'
      population()
      $('test').value='all_vs_both'
      renderClock()
    }
    $('btn-memory').click()
    for(const [id,field] of [['alloc','extra_peak'],['res','reserved_peak']]){
      const vals=Array.from($(id).querySelectorAll('.val'),el=>el.textContent)
      const names=['packed','direct','both','down','all']
      if(names.some((key,i)=>vals[i]!== (model.memory[key][field]/1048576).toFixed(3)))throw Error("memory")
    }
    return [readings,tested,interactions]
  })()`)
  assert.equal(result[0],832)
  assert([0,100].includes(result[1]))
  assert.equal(result[2],result[1]?80:0)
  for(const width of [1200,800,390,320]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:1120,deviceScaleFactor:1,mobile:false})
    for(const id of result[1]?['time','add','reg','memory']:['reg','memory']){
      await evaluate('view("'+id+'")')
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
  console.log('Checked 10 memory values, custom words, comparisons, per-pass interaction values',result,'at 1200, 800, 390 and 320 pixels')
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
