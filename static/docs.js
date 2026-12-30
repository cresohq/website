// Search in the documentation. The index loads when somebody uses the field.
const search=document.querySelector('input[type=search]');
const results=search.nextElementSibling;
let index,loading=false;
search.onfocus=loadIndex;
async function loadIndex(){
  if(index||loading)return;
  loading=true;
  try {
    const script=document.createElement('script');
    script.src='/elasticlunr.min.js';
    await new Promise((ok,fail)=>{script.onload=ok;script.onerror=fail;document.head.append(script)});
    const response=await fetch('/search_index.en.json');
    index=elasticlunr.Index.load(await response.json());
    if(search.value)search.oninput();
  } catch {results.textContent='Search unavailable. Browse the guides below.'}
  finally {loading=false}
}
search.oninput=()=>{
  // The results are at the top of the list, which may be scrolled to the current guide.
  search.parentElement.scrollTop=0;
  results.replaceChildren();
  const q=search.value.trim().toLowerCase().replace(/\barm64\b/g,'aarch64').replace(/\bamd64\b/g,'x86_64');
  if(!q)return;
  if(!index){results.textContent='Loading…';loadIndex();return}
  const matches=index.search(q,{expand:true,fields:{title:{boost:12},body:{boost:1}}});
  // Notes for developers of CresoEdit come after the guides.
  const developer=/\/docs\/(linux|windows|performance|translating|remote-server)\//;
  matches.sort((a,b)=>developer.test(a.ref)-developer.test(b.ref));
  for(const match of matches.slice(0,6)){
    const {title,body}=index.documentStore.getDoc(match.ref);
    if(!title)continue;
    const link=document.createElement('a');
    let address=new URL(match.ref,location.href).pathname;
    link.textContent=title;
    const snippet=document.createElement('span');
    const text=body.replace(/\s+/g,' ');
    const found=text.toLowerCase().indexOf(q);
    const start=Math.max(0,found-26);
    // Long guides open at the words somebody looked for, in browsers that support it.
    if(found>=0 && !title.toLowerCase().includes(q))address+='#:~:text='+encodeURIComponent(q).replace(/-/g,'%2D');
    link.href=address;
    snippet.textContent=(start?'…':'')+text.slice(start,start+90)+(text.length>start+90?'…':'');
    link.append(snippet);
    results.append(link);
  }
  if(!results.children.length)results.textContent='No matches';
};
search.onkeydown=e=>{
  if(e.key==='Escape'){search.value='';search.oninput()}
  if(e.key==='Enter')results.querySelector('a')?.click();
};
