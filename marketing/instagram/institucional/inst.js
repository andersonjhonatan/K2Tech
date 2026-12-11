// T = {items:[{scene,text,start,end}], dur}; scenes in DOM .sc with data-i=scene index
(function(){
const OFF=0.3, TAIL=2.6;
const T=window.TM, items=T.items;
const nS=Math.max(...items.map(i=>i.scene))+1;
const st=[...Array(nS)].map((_,k)=>Math.min(...items.filter(i=>i.scene==k).map(i=>i.start))+OFF-0.15);
st[0]=0;
const TOTAL=T.dur+OFF+TAIL;
const en=st.map((s,k)=>k<nS-1?st[k+1]:TOTAL+1);
const SUB=[];items.forEach(l=>{const tx=l.text.replace(/Três K/g,'TresK');const w=tx.split(' ');const n=Math.max(1,Math.ceil(w.length/6)),per=Math.ceil(w.length/n);const d=l.end-l.start;let acc=0;
 for(let k=0;k<n;k++){const p=w.slice(k*per,(k+1)*per).join(' ');const s=l.start+d*acc/tx.length;acc+=p.length+1;SUB.push([s+OFF,l.start+d*Math.min(1,acc/tx.length)+OFF+.2,p]);}});
const ease=x=>x<=0?0:x>=1?1:1-Math.pow(1-x,3);
const back=x=>{if(x<=0)return 0;if(x>=1)return 1;const c=1.6;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const S=[...document.querySelectorAll('.sc')];
// tempo absoluto de uma frase (para data-at="frase:k" = início da k-ésima frase da cena)
function sentStart(sc,k){const f=items.filter(i=>i.scene==sc);return (f[Math.min(k,f.length-1)].start)+OFF;}
function render(t){
 const g=document.getElementById('glow');g.style.transform=`translate(${Math.sin(t*.35)*50}px,${Math.cos(t*.28)*40}px)`;
 document.getElementById('grid').style.transform=`translateY(${(t*12)%90}px)`;
 S.forEach((e,k)=>{const a=st[k],b=en[k];
  if(t<a||t>=b){e.style.opacity=0;return;}
  const L=t-a,D=b-a,p=Math.min(1,L/D);
  e.style.opacity=Math.min(ease(L/.35),k==S.length-1?1:1-ease((L-(D-.3))/.3));
  e.style.transform=`scale(${1.03-0.03*ease(L/.5)})`;
  e.querySelectorAll('[data-in]').forEach((c,j)=>{
    let s0=c.dataset.at!==undefined?(c.dataset.at.startsWith('f')?sentStart(k,+c.dataset.at.slice(1))-a:+c.dataset.at):j*.18;
    const q=back((L-s0)/.55);c.style.opacity=ease((L-s0)/.35);
    const base=c.dataset.rot?` rotate(${c.dataset.rot}deg)`:'';
    c.style.transform=`translateY(${(1-q)*70}px) scale(${.94+.06*q})`+base;});
  e.querySelectorAll('[data-zoom]').forEach(z=>{const [z0,z1]=z.dataset.zoom.split(',').map(Number);z.style.scale=z0+(z1-z0)*p;});
  e.querySelectorAll('[data-pan]').forEach(im=>{const [p0,p1]=im.dataset.pan.split(',').map(Number);const L0=im.dataset.from?(sentStart(k,+im.dataset.from)-a):0;const pp=ease((L-L0)/Math.max(1,(D-L0)));im.style.transform=`translateY(${-(im.offsetHeight-im.parentNode.offsetHeight)*(p0+(p1-p0)*pp)}px)`;});
  e.querySelectorAll('[data-show]').forEach(im=>{const [f0,f1]=im.dataset.show.split(',').map(Number);const s0=sentStart(k,f0)-a, s1=f1>=0?sentStart(k,f1)-a:1e9;im.style.opacity=Math.min(ease((L-s0)/.4),1-ease((L-s1)/.4));});
  e.querySelectorAll('[data-bar]').forEach(b_=>{b_.style.width=(8+92*ease(p*1.1))+'%';});
  e.querySelectorAll('[data-float]').forEach((f,j)=>{f.style.translate=`0 ${Math.sin(L*1.6+j)*14}px`;});
  e.querySelectorAll('[data-spin]').forEach(f=>{f.style.rotate=`${L*20}deg`;});
  e.querySelectorAll('[data-pulse]').forEach(f=>{f.style.scale=1+.05*Math.sin(L*4);});
 });
 const s=SUB.find(x=>t>=x[0]&&t<x[1]);const el=document.getElementById('subt');el.textContent=s?s[2]:'';el.parentNode.style.opacity=s?1:0;
}
window.render=render;window.TOTAL=TOTAL;render(0);
})();
