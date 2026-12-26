"""Offline viewer for a fixed evaluation island. No external assets or live simulation."""
import json


def capture(frames, tick, world, actions, marks):
    inhabitants = [[i, int(row), int(col), int(world.energy[0,i]), int(actions[0,i]),
                    int(marks[0,i]), int(world.inbox[0,i])]
                   for i, (row,col) in enumerate(world.pos[0]) if world.energy[0,i]]
    frames.append([inhabitants, (world.ready[0] <= tick).astype(int).tolist()])


def render(out, seed, sites, records):
    data = json.dumps(dict(seed=seed, sites=sites, records=records), separators=(',', ':'))
    (out/'replay.html').write_text(PAGE.replace('__DATA__', data), encoding='utf8')


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>The Garden · First island</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:24px;max-width:1020px;background:#faf9f4;color:#183744;font:16px/1.5 system-ui}
h1{font:normal 38px Georgia,serif;margin:0}header{font-size:12px;letter-spacing:.17em;font-weight:bold;color:#12655e}
nav{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:18px 0}
input{accent-color:#146864;min-width:120px;flex:1}button,select{border:1px solid #acbbb5;border-radius:5px;padding:9px;font:inherit;background:white;color:inherit}
button{background:#165a58;color:white;cursor:pointer;min-width:74px}
main{display:grid;grid-template-columns:3fr 2fr;gap:22px}canvas{width:100%;border-radius:5px}
table{font:14px/1.6 monospace;width:100%;text-align:right;border-collapse:collapse}
td,th{padding:2px 4px;border-bottom:1px solid #d6dfda}small{display:block;margin:10px 0}
@media(max-width:720px){main{display:block}body{padding:12px}input{flex-basis:90%}}
</style>
<header>THE GARDEN &nbsp; / &nbsp; G002 &nbsp; · &nbsp; PILOT</header>
<h1>The first island</h1>
<div id="info"></div>
<nav><select id="arm" aria-label="Population"></select><button id="play">Play</button>
<input type="range" id="tick" aria-label="Tick" min="0" max="512" value="0"><output id="clock"></output></nav>
<main><section><canvas id="map" width="768" height="768" aria-label="Island positions"></canvas>
<small>Numbered circles are inhabitants. Orange rings indicate a broadcast. Gold squares are food. Hollow squares are regrowing sites.</small>
</section><section><strong id="summary"></strong>
<table><thead><tr><th>ID</th><th>Energy</th><th>Action</th><th>Send</th><th>Heard</th></tr></thead><tbody id="people"></tbody></table>
<small>Each frame shows the start of the tick. Heard is the last delivery. Send is the intended mark before scrambling. Tick 512 shows the final state.</small>
<small>All arms begin on the same terrain. Their paths can diverge after the first action. This is one preselected island, not the study average.</small>
</section></main>
<script>
const data=__DATA__;
const el=id=>document.getElementById(id), arm=el('arm'), slider=el('tick'), play=el('play');
const ctx=el('map').getContext('2d');
for(const name of Object.keys(data.records))arm.add(new Option(name,name));
el('info').textContent='Seed '+data.seed+' · Evaluation island 0';
function draw(){
 const t=Number(slider.value), [people,ready]=data.records[arm.value][t]||[[],data.sites.map(()=>0)];
 el('clock').textContent=t+' / 512';
 ctx.fillStyle='#143b3e';ctx.fillRect(0,0,768,768);
 ctx.fillStyle='#1b4748';
 for(let i=0;i<32;i++)for(let j=0;j<32;j++)ctx.fillRect(i*24,j*24,23,23);
 if(people.length)data.sites.forEach(([r,c],i)=>{
 ctx.strokeStyle=ctx.fillStyle='#f9d475';
 if(ready[i])ctx.fillRect(c*24+2,r*24+2,20,20);
 else ctx.strokeRect(c*24+4,r*24+4,16,16)});
 el('people').replaceChildren();
 for(const [id,r,c,energy,a,send,heard] of people){
 const x=c*24+12,y=r*24+12;
 ctx.beginPath();ctx.arc(x,y,9,0,2*Math.PI);ctx.fillStyle='#d8eee7';ctx.fill();
 if(send){ctx.strokeStyle='#ff8656';ctx.lineWidth=3;ctx.stroke();ctx.lineWidth=1}
 ctx.font='bold 12px monospace';ctx.textAlign='center';ctx.fillStyle='#122f31';ctx.fillText(id,x,y+4);
 const tr=el('people').insertRow();
 for(const v of [id,energy,['wait','north','south','west','east','eat'][a]||'–',send||'–',heard||'–'])tr.insertCell().textContent=v;
 }
 if(!people.length){ctx.fillStyle='#fff';ctx.textAlign='center';ctx.font='28px system-ui';ctx.fillText('No survivors',384,384)}
 el('summary').textContent=people.length+' alive · '+people.filter(p=>p[5]).length+' sending';
}
let timer=null;
function stop(){clearInterval(timer);timer=null;play.textContent='Play'}
play.onclick=()=>{if(timer){stop();return}if(+slider.value===512)slider.value=0;
 play.textContent='Pause';timer=setInterval(()=>{slider.value=+slider.value+1;draw();if(+slider.value===512)stop()},120)};
slider.oninput=arm.onchange=draw;draw();
</script></html>"""
