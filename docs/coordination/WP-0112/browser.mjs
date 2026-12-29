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
  const url=pathToFileURL(resolve('docs/research/WP-0112/explorer.html')).toString()
  await send('Page.enable')
  await send('Page.navigate',{url})
  for(let i=0;i<100;i++){
    if(await evaluate("document.getElementById('rows')?.childElementCount>1"))break
    await new Promise(ok=>setTimeout(ok,50))
  }
  const result=await evaluate(`(()=>{
    let pairs=0,paths=0,claims=0,cuts=0;
    for(let a=4;a<=12;a++)for(let b=1;b<=12;b++)for(let h=0;h<=2;h++){
      sample(a,b);
      $('h').value=h;$('h').oninput()
      const real=a+b-Math.min(a,b)
      const time=2+(a-2-h)+b-Math.min(a-2-h,b)
      if(+$('realN').textContent!==real||+$('guessN').textContent!==time)throw Error('rounds')
      pairs++
    }
    $('even').click()
    for(let i=0;i<16;i+=2){
      $('windows').value=i;$('windows').onchange()
      if(!$('counts').textContent.includes(Math.min(groups[i],groups[i+1])+' pairs'))throw Error('population')
    }
    $('windows').value=0;$('windows').onchange()
    if($('replay').textContent!=='4,389 fixed rounds → 3,131 with refill'||$('refill').textContent!=='2,974 pairs + 157 singles')throw Error('refill')
    $('btn-path').click()
    for(let t=-4;t<=4;t+=.5){
      $('t').value=t;$('t').oninput()
      const low=Math.min(1,t/2)
      if(!$('pathResult').textContent.startsWith('Worst margin '+low+' ·'))throw Error('margin')
      if($('routes').children.length!==3||$('pathResult').classList.contains('bad')!==(t<=0))throw Error('paths')
      paths++
    }
    $('t').value=-2;$('t').oninput()
    $('btn-ink').click()
    for(let i=0;i<6;i++){
      $('case').selectedIndex=i;$('case').onchange()
      if($('inkResult').textContent.startsWith('Accept')!==[0,3].includes(i))throw Error('claims')
      claims++
    }
    $('case').selectedIndex=3;$('case').onchange();
    $('btn-wait').click()
    for(let e=0;e<=6;e++)for(let b=7;b<=24;b++){
      $('cost').value=e;$('budget').value=b;$('budget').oninput()
      const selected=$('rows').querySelector('.chosen')
      const wanted=b>=9+e?'1':b>=6+e?'0':null
      if((selected?.cells[0].textContent??null)!==wanted)throw Error('cut')
      for(const [j,row] of [...$('rows').rows].entries()){
        if(+row.cells[1].textContent!==[21,18,18,18][j]+e||+row.cells[2].textContent!==[6,9,13,18][j]+e)throw Error('time')
      }
      cuts++
    }
    $('reset').click()
    return [pairs,paths,claims,cuts]
  })()`)
  assert.deepEqual(result,[324,17,6,126])
  for(const width of [1200,800,390,320]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:1120,deviceScaleFactor:1,mobile:false})
    for(const id of ['pair','path','ink','wait']){
      await evaluate('$("btn-'+id+'").click()')
      const report=await evaluate(`(()=>{
        const issues=[...document.querySelectorAll('.metric, .val, .line, .panel, .formula, .tools, .route, .routes, nav')].filter(el=>el.scrollWidth>el.clientWidth+1)
        return [document.documentElement.scrollWidth,innerWidth,issues.map(x=>x.textContent.slice(0,45))]
      })()`)
      assert.equal(report[0]<=report[1]&&!report[2].length,true,id+' overflow at '+width+' '+JSON.stringify(report))
      if([1200,390].includes(width)){
        const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})
        writeFileSync(join(root,'explorer-'+id+'-'+width+'.png'),Buffer.from(shot.data,'base64'))
      }
    }
  }
  console.log('Checked schedules, margins, claims and timing budgets',result,'at 1200, 800, 390 and 320 pixels')
} finally {
  clearTimeout(timer)
  await cmd('Browser.close').catch(()=>chrome.kill())
}
