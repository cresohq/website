{
  const label=appearance.querySelector('summary');
  const choices=Array.from(appearance.querySelectorAll('button'));
  const cards=all('[data-apply]');
  const systemLight=matchMedia('(prefers-color-scheme: light)');
  const picker=one('.picker');
  const slides=Array.from(all('.deck a'));
  const dots=all('.colors button');
  let current=0;
  function drawPicker(folder){
    current=slides.findIndex(a=>a.dataset.value===(folder==='linen'?'light':folder));
    if(current<0)current=0;
    const count=slides.length;
    slides.forEach((slide,i)=>{
      let step=i-current;
      if(step>count/2)step-=count;
      if(step< -count/2)step+=count;
      slide.dataset.step=Math.max(-3,Math.min(3,step));
      slide.tabIndex=step===0?0:-1;
      slide.setAttribute('aria-hidden',step!==0);
      const img=slide.firstElementChild;
      if(Math.abs(step)<=2&&!img.src)img.src=img.dataset.src;
      dots[i].setAttribute('aria-pressed',step===0);
      dots[i].tabIndex=step===0?0:-1;
    });
    one('.picker-controls strong').textContent=slides[current].dataset.name;
    one('.picker-controls span').textContent=(current+1)+' / '+count;
  }
  const screens=all('img[src^="/captures/espresso/"]:not(.swatch img)');
  const video=one('.screen video');
  const demo=one('#delegation video');
  if(demo){
    if(matchMedia('(max-width: 600px)').matches)demo.poster='/media/delegation/portrait.webp';
    one('.paths a[href="#delegation"]').onclick=()=>demo.play().catch(()=>{});
  }
  const control=one('.play');
  let auto=!matchMedia('(prefers-reduced-motion: reduce)').matches;
  function play(){
    if(!video.src)video.src=video.dataset.tour;
    video.play().catch(()=>{});
  }
  function updateMedia(){
    const mode=root.dataset.theme||(systemLight.matches?'light':'dark');
    const folder=mode==='light'?'linen':mode==='dark'?'espresso':mode;
    const icon='/media/icons/'+(themeIcons[folder]||themeIcons.sand);
    const logoPath=icon.replace(/\.png$/,'.webp');
    const favicon=one('link[rel="icon"]');
    if(favicon.getAttribute('href')!==icon){
      const next=favicon.cloneNode();
      next.href=icon;
      favicon.replaceWith(next);
    }
    for(const logo of all('.brand img'))if(logo.getAttribute('src')!==logoPath)logo.src=logoPath;
    const base='/captures/'+folder+'/';
    if(picker)drawPicker(folder);
    for(const image of screens){
      const path=new URL(image.src).pathname.replace(/^\/captures\/[^/]+\//,base);
      if(image.getAttribute('src')===path)continue;
      const link=image.closest('a');
      image.onerror=()=>{
        const fallback=path.replace(/^\/captures\/[^/]+\//,'/captures/espresso/');
        if(image.getAttribute('src')===fallback){image.onerror=null;return;}
        image.src=fallback;
        if(link)link.href=fallback;
      };
      image.src=path;
      if(link)link.href=path;
    }
    if(!video||video.getAttribute('poster')===base+'poster.webp')return;
    const playing=!video.paused;
    video.poster=base+'poster.webp';
    video.dataset.tour=base+(video.canPlayType('video/webm; codecs="av01.0.08M.08"')?'tour.webm':'tour.mp4');
    if(video.src){
      video.removeAttribute('src');
      video.load();
      if(playing)play();
    }
  }
  systemLight.addEventListener('change',updateMedia);
  function showTheme(value){
    const choice=choices.find(button=>button.value===value)||choices[0];
    label.textContent=choice.textContent;
    label.setAttribute('aria-label','Appearance, '+choice.textContent);
    for(const button of choices)button.setAttribute('aria-pressed',button===choice);
    for(const button of cards){
      const active=button.dataset.apply===choice.value;
      button.setAttribute('aria-pressed',active);
      if(button.dataset.apply)button.textContent=active?'✓ In use':'Use on website';
    }
    updateMedia();
  }
  function applyTheme(value){
    const url=new URL(location.href);
    if(themeNames.includes(url.searchParams.get('theme'))){
      url.searchParams.delete('theme');
      history.replaceState(history.state,'',url);
    }
    root.dataset.theme=value;
    showTheme(value);
    try {if(value)localStorage.appearance=value;else localStorage.removeItem('appearance')} catch {}
  }
  showTheme(root.dataset.theme);
  if(video){
    control.hidden=false;
    video.onplay=video.onpause=()=>{
      control.dataset.playing=!video.paused;
      control.setAttribute('aria-label',video.paused?'Play tour':'Pause tour');
    };
    video.onpause();
    control.onclick=()=>{auto=video.paused;if(auto)play();else video.pause()};
    new IntersectionObserver(([entry])=>{
      if(!entry.isIntersecting)video.pause();else if(auto)play();
    }).observe(video);
  }
  appearance.hidden=false;
  for(const button of choices)button.onclick=()=>{
    applyTheme(button.value);
    appearance.open=false;
    label.focus();
  };
  for(const button of cards){
    button.hidden=false;
    button.onclick=()=>applyTheme(button.dataset.apply);
  }
  if(picker){
    const deck=one('.deck');
    const choose=i=>applyTheme(slides[(i+slides.length)%slides.length].dataset.value);
    const [prev,next]=all('.picker-controls button');
    prev.onclick=()=>choose(current-1);
    next.onclick=()=>choose(current+1);
    dots.forEach((dot,i)=>dot.onclick=()=>choose(i));
    picker.onkeydown=e=>{
      if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;
      e.preventDefault();
      choose(e.key==='Home'?0:e.key==='End'?slides.length-1:current+(e.key==='ArrowRight'?1:-1));
      if(e.target.closest('.colors'))dots[current].focus({preventScroll:true});
      if(e.target.closest('.deck'))slides[current].focus({preventScroll:true});
    };
    let start,dragged=false;
    deck.ondragstart=e=>e.preventDefault();
    deck.onpointerdown=e=>{
      if(!e.isPrimary||e.button!==0)return;
      start=e.clientX;
      dragged=false;
      e.target.setPointerCapture(e.pointerId);
    };
    deck.onpointermove=e=>{
      if(start===undefined||!e.isPrimary)return;
      const dx=e.clientX-start;
      if(Math.abs(dx)>8)dragged=true;
      if(dragged)deck.style.setProperty('--drag',Math.max(-90,Math.min(90,dx*.55))+'px');
    };
    deck.onpointerup=deck.onpointercancel=e=>{
      if(start===undefined||!e.isPrimary)return;
      const dx=e.clientX-start;
      start=undefined;
      deck.style.removeProperty('--drag');
      if(e.type==='pointerup'&&Math.abs(dx)>35)choose(current+(dx<0?1:-1));
    };
    deck.addEventListener('click',e=>{
      const i=slides.indexOf(e.target.closest('a'));
      const swipe=dragged&&e.detail>0;
      if(i<0||(!swipe&&i===current))return;
      e.preventDefault();
      e.stopPropagation();
      if(!swipe)choose(i);
    },true);
    picker.hidden=false;
  }
}
