// Early progressive enhancement: arm before the browser parses the project headings.
(()=>{'use strict';
const pref=matchMedia('(prefers-reduced-motion: reduce)'),root=document.documentElement;
if(pref.matches||!('IntersectionObserver' in window))return;
root.classList.add('particle-titles-armed');
let initialized=false,observer;
const fallback=setTimeout(()=>{if(!initialized)root.classList.remove('particle-titles-armed')},2400);
const active=new Map(),clamp=t=>Math.max(0,Math.min(1,t)),ease=t=>t*t*(3-2*t);
const modes={'faro':'left','manu-os':'right','underyard':'bottom','ya-en-orden':'orbit'};
let titles=[];
function finish(h){
 observer?.unobserve(h);
 const a=active.get(h);
 if(a){cancelAnimationFrame(a.raf);a.canvas.remove();active.delete(h)}
 h.style.removeProperty('--particle-text-opacity');
 h.dataset.particleState='done';
}
function start(h){
 observer.unobserve(h);
 if(pref.matches||document.hidden||h.closest('a')?.contains(document.activeElement)){finish(h);return}
 try{
  const r=h.getBoundingClientRect(),s=getComputedStyle(h),color=s.getPropertyValue('--ink').trim()||getComputedStyle(h.parentElement).color,node=h.firstChild;
  if(!r.width||!r.height||node?.nodeType!==Node.TEXT_NODE){finish(h);return}
  const pad=18,ratio=Math.min(devicePixelRatio||1,2),w=Math.ceil(r.width+2*pad),height=Math.ceil(r.height+2*pad);
  const canvas=document.createElement('canvas');canvas.className='particle-title-canvas';canvas.setAttribute('aria-hidden','true');
  canvas.width=Math.ceil(w*ratio);canvas.height=Math.ceil(height*ratio);
  const g=canvas.getContext('2d',{willReadFrequently:true});if(!g){finish(h);return}
  g.scale(ratio,ratio);g.font=[s.fontStyle,s.fontWeight,s.fontSize,s.fontFamily].join(' ');
  g.fillStyle=color;g.textBaseline='alphabetic';
  const metrics=g.measureText('Mg'),size=parseFloat(s.fontSize),ascent=metrics.fontBoundingBoxAscent??size*.8,descent=metrics.fontBoundingBoxDescent??size*.2;
  const range=document.createRange();
  for(let i=0;i<node.length;i++){
   range.setStart(node,i);range.setEnd(node,i+1);const a=range.getBoundingClientRect();
   if(!a.width||!node.data[i].trim())continue;
   g.fillText(node.data[i],a.left-r.left+pad,a.top-r.top+pad+(a.height-ascent-descent)/2+ascent);
  }
  const pixels=g.getImageData(0,0,canvas.width,canvas.height).data,points=[];
  const step=Math.max(2,Math.ceil(Math.sqrt(w*height/14000)));
  for(let y=0;y<height;y+=step)for(let x=0;x<w;x+=step){
   const xx=Math.min(canvas.width-1,Math.floor((x+.35)*ratio)),yy=Math.min(canvas.height-1,Math.floor((y+.35)*ratio));
   if(pixels[(yy*canvas.width+xx)*4+3]>=115)points.push({x,y,r:.5+Math.random()*.48});
  }
  if(points.length<20){finish(h);return}
  const mode=modes[h.closest('.project').id]||'orbit';
  const xs=points.map(a=>a.x),ys=points.map(a=>a.y);
  const left=Math.min(...xs),right=Math.max(...xs),top=Math.min(...ys),bottom=Math.max(...ys),span=right-left||1;
  const bound=(x,n)=>Math.max(2,Math.min(n-2,x));
  for(const a of points){
   const rnd=Math.random(),angle=Math.random()*Math.PI*2;
   let ox,oy,delay;
   if(mode==='left'||mode==='right'){
    const dir=mode==='left'?-1:1;
    const distance=22+Math.random()*Math.min(105,span*.52);
    ox=a.x+dir*distance;oy=top-9+Math.random()*(bottom-top+18);
    delay=.15*(mode==='left'?(a.x-left)/span:(right-a.x)/span)+rnd*.19;
   }else if(mode==='bottom'){
    ox=a.x+(Math.random()-.5)*65;oy=bottom+5+Math.random()*19;
    delay=.17*(bottom-a.y)/Math.max(1,bottom-top)+rnd*.18;
   }else{
    const dist=18+Math.random()*52;ox=a.x+Math.cos(angle)*dist;oy=a.y+Math.sin(angle)*dist;
    delay=rnd*.30;
   }
   Object.assign(a,{ox:bound(ox,w),oy:bound(oy,height),bend:(Math.random()-.5)*24,delay,phase:angle,appear:Math.random()*.16});
  }
  g.clearRect(0,0,w,height);
  h.append(canvas);h.dataset.particleState='running';h.dataset.particleMode=mode;h.dataset.particleCount=String(points.length);
  h.dataset.particleOrigin=JSON.stringify([points.reduce((n,a)=>n+a.ox-a.x,0)/points.length,points.reduce((n,a)=>n+a.oy-a.y,0)/points.length]);
  const state={canvas,raf:0,start:null};active.set(h,state);
  const duration=innerWidth<=720?930:1100;
  function draw(now){
   if(!active.has(h))return;
   if(pref.matches||document.hidden){finish(h);return}
   if(state.start===null)state.start=now;
   const t=clamp((now-state.start)/duration);
   g.clearRect(0,0,w,height);g.fillStyle=color;
   const solid=ease(clamp((t-.80)/.20));
   // Initially fade in the cloud, not the title; the solid text appears only at the end.
   g.globalAlpha=ease(clamp(t/.16))*(1-solid);
   g.beginPath();
   for(const a of points){
    const f=ease(clamp((t-a.delay)/(1-a.delay))),u=1-f;
    const curl=Math.sin(f*Math.PI)*a.bend;
    const x=a.x*f+a.ox*u+Math.cos(a.phase)*curl,y=a.y*f+a.oy*u+Math.sin(a.phase)*curl;
    const radius=a.r*(.72+.28*f);
    g.moveTo(x+radius,y);g.arc(x,y,radius,0,Math.PI*2);
   }
   g.fill();
   h.style.setProperty('--particle-text-opacity',String(solid));
   h.dataset.particleProgress=t.toFixed(3);
   if(t<1)state.raf=requestAnimationFrame(draw);else finish(h);
  }
  draw(performance.now());
 }catch{finish(h)}
}
function init(){
 if(initialized||!root.classList.contains('particle-titles-armed'))return;
 try{
  titles=[...document.querySelectorAll('#proyectos .project-caption h3')];
  observer=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting)start(e.target)},{threshold:0,rootMargin:'0px 0px 0px 0px'});
  for(const h of titles){h.dataset.particleState='pending';observer.observe(h)}
  initialized=true;clearTimeout(fallback);
 }catch{root.classList.remove('particle-titles-armed')}
}
function ready(){
 // Font readiness is bounded so the enhancement never permanently conceals a heading.
 Promise.race([document.fonts?.ready||Promise.resolve(),new Promise(r=>setTimeout(r,1000))]).then(init,init);
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ready,{once:true});else ready();
pref.addEventListener('change',()=>{if(pref.matches){root.classList.remove('particle-titles-armed');for(const h of titles)finish(h)}});
document.addEventListener('visibilitychange',()=>{if(document.hidden)for(const h of active.keys())finish(h)});
addEventListener('resize',()=>{for(const h of active.keys())finish(h)},{passive:true});
document.addEventListener('focusin',e=>{for(const h of titles)if(h.closest('a')?.contains(e.target))finish(h)});
addEventListener('pagehide',()=>{for(const h of active.keys())finish(h)});
})();
