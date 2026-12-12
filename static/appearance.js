{
  const label=appearance.querySelector('summary');
  const choices=Array.from(appearance.querySelectorAll('button'));
  const cards=all('[data-apply]');
  const systemLight=matchMedia('(prefers-color-scheme: light)');
  const screens=all('img[src^="/captures/espresso/"]:not(.swatch img)');
  const video=one('.screen video');
  const control=one('.play');
  let auto=!matchMedia('(prefers-reduced-motion: reduce)').matches;
  function play(){
    if(!video.src)video.src=video.dataset.tour;
    video.play().catch(()=>{});
  }
  function updateMedia(){
    const mode=root.dataset.theme||(systemLight.matches?'light':'dark');
    const folder=mode==='light'?'sand':mode==='dark'?'espresso':mode;
    const base='/captures/'+folder+'/';
    for(const image of screens){
      const path=new URL(image.src).pathname.replace(/^\/captures\/[^/]+\//,base);
      if(image.getAttribute('src')===path)continue;
      image.src=path;
      const link=image.closest('a');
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
  if(one('.theme-help'))one('.theme-help').hidden=false;
}
