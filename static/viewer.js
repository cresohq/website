// Keep direct image links and touch scrolling usable without the dialog.
const shots=document.querySelectorAll('.prose img,.visual img,.deck img,.swatch a img,.icon-grid img');
if(shots.length){
  const dialog=document.createElement('dialog');
  dialog.className='viewer';
  dialog.setAttribute('aria-label','Screenshot');
  const close=document.createElement('button');
  close.setAttribute('aria-label','Close screenshot');
  close.title='Close';
  close.onclick=()=>dialog.close();
  const full=document.createElement('img');
  const viewport=document.createElement('div');
  viewport.append(full);
  dialog.append(close,viewport);
  document.body.append(dialog);
  dialog.onclick=e=>{
    if(e.target===dialog)dialog.close();
    if(e.target===full)full.classList.toggle('actual');
  };
  for(const shot of shots){
    let link=shot.closest('a');
    if(!link){
      link=document.createElement('a');
      link.href=shot.src;
      shot.before(link);
      link.append(shot);
    }
    if(!link.pathname.endsWith('.webp'))continue;
    link.classList.add('enlarge');
    link.onclick=e=>{
      if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
      e.preventDefault();
      full.classList.remove('actual');
      full.src=link.href;
      full.alt=shot.alt;
      dialog.setAttribute('aria-label',shot.alt||'Screenshot');
      close.setAttribute('aria-label',shot.closest('.icon-grid')?'Close icon':'Close screenshot');
      dialog.showModal();
      viewport.scrollTo(0,0);
    };
  }
}
for(const gallery of document.querySelectorAll('.gallery')){
  const controls=document.createElement('div');
  controls.className='gallery-controls';
  for(const step of [-1,1]){
    const button=document.createElement('button');
    button.textContent=step<0?'Previous':'Next';
    button.onclick=()=>{
      const cards=Array.from(gallery.children);
      const current=cards.findIndex(card=>card.getBoundingClientRect().right>gallery.getBoundingClientRect().left+5);
      cards[(current+step+cards.length)%cards.length].scrollIntoView({block:'nearest',inline:'start'});
    };
    controls.append(button);
  }
  gallery.after(controls);
}
