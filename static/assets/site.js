(function(){
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine=matchMedia('(pointer:fine)').matches;
  const flash=document.getElementById('flash');
  function hex(cx,cy,r,rot){let p=[];for(let i=0;i<6;i++){const a=rot+i*Math.PI/3;p.push((cx+r*Math.cos(a)).toFixed(1)+'px '+(cy+r*Math.sin(a)).toFixed(1)+'px');}return p.join(',');}
  function shutter(){ if(reduce||!flash)return; flash.animate([{opacity:.7},{opacity:0}],{duration:420,easing:'ease-out'}); }
  function openIris(el,{dur=1200,cx,cy,done}={}){
    const W=innerWidth,H=innerHeight; cx=cx??W/2; cy=cy??H/2;
    const R=Math.hypot(Math.max(cx,W-cx),Math.max(cy,H-cy))*1.25,t0=performance.now();
    (function f(t){let k=Math.min(1,(t-t0)/dur);k=1-Math.pow(1-k,3);const h=hex(cx,cy,R*k,(1-k)*1.6);
      el.style.clipPath=`polygon(evenodd,0 0,100% 0,100% 100%,0 100%,0 0,${h},${h.split(',')[0]})`;
      if(k<1)requestAnimationFrame(f);else done&&done();})(t0);
  }
  function reveal(img,dur=800){
    if(reduce){img.style.clipPath='none';return;}
    const r=img.getBoundingClientRect(),R=Math.hypot(r.width,r.height)*.62,t0=performance.now();
    (function f(t){let k=Math.min(1,(t-t0)/dur);k=1-Math.pow(1-k,3);
      img.style.clipPath=`polygon(${hex(r.width/2,r.height/2,Math.max(1,R*k),(1-k)*1.6)})`;
      if(k<1)requestAnimationFrame(f);else img.style.clipPath='none';})(t0);
  }

  // Intro aperture (once per session, home only)
  const iris=document.getElementById('iris');
  if(iris){
    let seen=false; try{seen=sessionStorage.getItem('slb-iris')==='1';sessionStorage.setItem('slb-iris','1');}catch(e){}
    if(reduce||seen) iris.remove(); else setTimeout(()=>{shutter();openIris(iris,{done:()=>iris.remove()});},200);
  }

  // Header
  const hdr=document.querySelector('header.site'), hero=document.querySelector('.hero,.pj-hero');
  const overMode=hdr&&hdr.dataset.over==='1';
  function onScroll(){
    const y=scrollY;
    if(hero){const h=hero.offsetHeight; if(!reduce) hero.style.setProperty('--sp',Math.min(1,y/h).toFixed(3));
      if(overMode) hdr.classList.toggle('over',y<h-90&&!hdr.classList.contains('open'));}
  }
  addEventListener('scroll',onScroll,{passive:true}); onScroll();
  const burger=document.querySelector('.burger');
  if(burger){burger.addEventListener('click',()=>{const o=burger.getAttribute('aria-expanded')!=='true';burger.setAttribute('aria-expanded',o);hdr.classList.toggle('open',o);onScroll();});
    hdr.querySelector('nav').addEventListener('click',e=>{if(e.target.closest('a')){burger.setAttribute('aria-expanded','false');hdr.classList.remove('open');onScroll();}});}

  // Focus-pull reveal
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}}),{threshold:.15,rootMargin:'0px 0px -5% 0px'});
  document.querySelectorAll('.fp').forEach(el=>reduce?el.classList.add('in'):io.observe(el));

  // Viewfinder cursor
  const vf=document.getElementById('vf');
  if(vf&&fine&&!reduce){
    let vx=0,vy=0,tx=0,ty=0,on=false;
    addEventListener('pointermove',e=>{tx=e.clientX;ty=e.clientY;const s=!!e.target.closest('.vf');
      if(s!==on){on=s;vf.classList.toggle('on',s);document.body.classList.toggle('vf-on',s);if(s){vf.classList.remove('focus');setTimeout(()=>vf.classList.add('focus'),120);}}});
    (function loop(){vx+=(tx-vx)*.25;vy+=(ty-vy)*.25;vf.style.transform=`translate(${vx}px,${vy}px)`;requestAnimationFrame(loop);})();
  }

  // Hero slideshow (aperture) — home and projects
  const slides=[...document.querySelectorAll('.hero .L')], now=document.getElementById('now');
  if(slides.length>1&&!reduce){
    let cur=0;
    setInterval(()=>{ if(scrollY>innerHeight*.5||document.hidden)return;
      const other=slides[cur]; cur=(cur+1)%slides.length; const top=slides[cur];
      other.style.zIndex=0; top.style.zIndex=1; top.classList.add('on'); shutter();
      if(now&&top.dataset.title){now.href=top.dataset.href;now.querySelector('b').textContent=top.dataset.title;}
      const r=top.getBoundingClientRect(),R=Math.hypot(r.width,r.height)*.6,t0=performance.now();
      (function f(t){let k=Math.min(1,(t-t0)/900);k=1-Math.pow(1-k,3);top.style.clipPath=`polygon(${hex(r.width/2,r.height/2,Math.max(1,R*k),(1-k)*1.6)})`;
        if(k<1)requestAnimationFrame(f);else{top.style.clipPath='none';other.classList.remove('on');}})(t0);
    },6000);
  }

  // Lightbox (project galleries)
  const lb=document.getElementById('lb');
  if(lb){
    const items=[...document.querySelectorAll('.gallery button')]; let idx=0;
    const im=lb.querySelector('img'), ct=lb.querySelector('.ct');
    function show(i,anim){idx=(i+items.length)%items.length;const b=items[idx];im.src=b.dataset.full;im.alt=b.querySelector('img').alt;ct.textContent=(idx+1)+' / '+items.length;
      if(anim){im.style.clipPath='polygon(0 0,0 0,0 0)';(im.complete?requestAnimationFrame:f=>im.onload=f)(()=>{im.onload=null;reveal(im);});}}
    items.forEach((b,i)=>b.addEventListener('click',()=>{show(i,true);lb.showModal();shutter();}));
    lb.querySelector('.x').addEventListener('click',()=>lb.close());
    lb.querySelector('.pv').addEventListener('click',()=>show(idx-1));
    lb.querySelector('.nx').addEventListener('click',()=>show(idx+1));
    lb.addEventListener('click',e=>{if(e.target.classList.contains('stage'))lb.close();});
    lb.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')show(idx-1);if(e.key==='ArrowRight')show(idx+1);});
    let sx=null;lb.addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true});
    lb.addEventListener('touchend',e=>{if(sx==null)return;const d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>50)show(idx+(d<0?1:-1));sx=null;});
  }

  // Projects filters
  const pf=document.querySelector('.filters');
  if(pf){
    const cards=[...document.querySelectorAll('.pcard')], count=document.getElementById('count');
    const q=new URLSearchParams(location.search); let fu=q.get('univers')||'all', ft=q.get('type')||'all';
    function apply(){
            document.querySelectorAll('.filters [data-t]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===ft));
      document.querySelectorAll('.filters [data-u]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.u===fu));
      let n=0,ph=0; cards.forEach(c=>{const ok=(fu==='all'||c.dataset.u===fu)&&(ft==='all'||c.dataset.t===ft);c.hidden=!ok;if(ok){n++;ph+=+c.dataset.n;}});
      count.textContent=n+(n>1?' projets':' projet')+' · '+ph+' photos';
      const u=new URL(location);fu==='all'?u.searchParams.delete('univers'):u.searchParams.set('univers',fu);ft==='all'?u.searchParams.delete('type'):u.searchParams.set('type',ft);history.replaceState(null,'',u);
    }
    document.querySelectorAll('.filters').forEach(g=>g.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.u)fu=b.dataset.u;if(b.dataset.t)ft=b.dataset.t;apply();}));
    apply();
  }

  // Contact
  const form=document.getElementById('form'), toast=document.getElementById('toast');
  const copy=document.getElementById('copy');
  if(copy)copy.addEventListener('click',async()=>{try{await navigator.clipboard.writeText('contact@studiolabrune.com');toast.textContent='Adresse copiée.';}catch(e){toast.textContent='contact@studiolabrune.com';}});
  if(form)form.addEventListener('submit',e=>{
    e.preventDefault();const f=e.target;
    if(!f.nom.value.trim()||!f.email.checkValidity()){toast.textContent='Indiquez votre nom et une adresse email valide.';return;}
    const types=[...f.querySelectorAll('[name=type]:checked')].map(i=>i.value).join(', ')||'Non précisé';
    const body=`Nom : ${f.nom.value}\nEmail : ${f.email.value}\nBesoin : ${types}\n\n${f.msg.value}`;
    location.href='mailto:contact@studiolabrune.com?subject='+encodeURIComponent('Projet photo · '+f.nom.value)+'&body='+encodeURIComponent(body);
    toast.textContent='Votre messagerie s’ouvre avec la demande pré-remplie.';
  });
})();
