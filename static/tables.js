// Reuse the real column names so mobile labels also follow upstream doc edits.
for(const table of document.querySelectorAll('.prose table')){
  const headings=Array.from(table.querySelectorAll('thead th'),th=>th.textContent.trim());
  if(!headings.length)continue;
  const agents=!!table.closest('.page-agents,.page-docs-agents');
  if(headings.length>2 && !agents)table.classList.add('records');
  for(const row of table.querySelectorAll('tbody tr')){
    Array.from(row.cells).forEach((cell,i)=>{
      if(headings[i])cell.dataset.column=headings[i];
    });
    if(!agents || !navigator.clipboard)continue;
    for(const code of row.cells[1].querySelectorAll('code')){
      const button=document.createElement('button');
      button.type='button';
      button.className='copy-cli';
      button.textContent='Copy';
      button.setAttribute('aria-label','Copy '+code.textContent);
      button.onclick=async()=>{
        try{
          await navigator.clipboard.writeText(code.textContent);
          button.textContent='Copied';
        }catch{
          getSelection().selectAllChildren(code);
          button.textContent='Selected';
        }
        setTimeout(()=>button.textContent='Copy',1800);
      };
      code.after(button);
    }
  }
}
