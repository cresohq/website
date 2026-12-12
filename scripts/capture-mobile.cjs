// Render the app checkout's Companion in Chromium with local sample project data.
const {chromium} = require('playwright-core');
const {readdirSync, readFileSync} = require('node:fs');
const {join} = require('node:path');
const {execFileSync} = require('node:child_process');
const assert = require('node:assert/strict');
const app = process.argv[2] || '../cresoedit';
const web = join(app, 'crates/creso-remote/web');
const palette = join(app, 'crates/creso-ui/themes');

// Match the desktop bridge in creso-ui/src/remote_bridge/host_theme.rs.
function hostTheme(file) {
  const [theme] = JSON.parse(readFileSync(join(palette,file))).themes;
  const c = theme.colors;
  const accent = theme.active_tab_accent || c.ring;
  const [r,g,b] = accent.slice(1).match(/../g).map(hex=>{
    const v = parseInt(hex,16)/255;
    return v <= .03928 ? v/12.92 : ((v+.055)/1.055)**2.4;
  });
  return {
    id:file.slice(0,-5), name:theme.name, dark:theme.mode==='dark',
    background:c['sidebar.background'], surface:c.background, surface_elevated:c['muted.background'],
    surface_hover:c['secondary.hover.background'], border:c.border, text:c.foreground,
    text_muted:c['muted.foreground'], accent, accent_text:.2126*r+.7152*g+.0722*b>.179?'#000000':'#ffffff',
    ok:c['success.background'], warn:c['warning.background'], danger:c['danger.background']
  };
}
const themes = readdirSync(palette).filter(f=>f.endsWith('.json')).sort().map(hostTheme);
const workspaces = [{id:'demo',name:'cresoedit',window_open:true,working_count:1,git_dirty_count:4},
  {id:'web',name:'website',window_open:true},{id:'docs',name:'docs',window_open:false}];
const active = ['Pilot retry timing','Pilot #42: Test the retry delay','Review pull request #41',
  'Restore tabs after restart','Fix a stale Git diff','Document keyboard shortcuts'].map((title,i)=>({
  title,workspace_id:'demo',chat_id:String(i),provider_label:['OpenCode','Claude Code','Codex'][i%3],
  selected_model:'Default',message_count:[4,8,6,12,4,2][i],run_state:i===1?'working':'idle'
}));
const messages = [
  ['user','How does Pilot decide when to retry?'],
  ['assistant','Pilot checks when each provider becomes available again. If every provider is rate limited, it waits for the earliest reset plus a **30-second margin**.'],
  ['user','What if there is no reset time?'],
  ['assistant','Pilot uses the retry interval from **Pilot settings**. Both paths wait at least **60 seconds**.\n\nFor example, with a five-minute interval:\n\n- Reset in 10 seconds → wait 1 minute.\n- Reset in 2 minutes → wait 2 minutes 30 seconds.\n- No reset time → wait 5 minutes.\n\nThe logic lives in `retry_delay` in `fallback.rs`.']
].map(([role,text],i)=>({id:String(i),role,text}));
const pilot = {
  state:'running',current:{number:42,title:'Test the minimum retry delay',phase:'Testing',
    provider:'Claude Code',started_at:Math.floor(Date.now()/1000)-185,chat_id:'1',url:'#'},
  queue:[{number:43,title:'Show the next retry time',waiting_on:[42]}],
  results:['Handle provider rate limits','Restore tabs after restart'].map((title,i)=>({
    number:41-i,title,kind:'pr_open',label:'PR open',provider:'Codex',url:'#'
  })),manual_tests:[]
};
const git = {is_repo:true,branch:'fix/retry-delay',upstream:'origin/fix/retry-delay',ahead:1,
  staged:[{badge:'A',path:'crates/creso-pilot/src/fallback/tests.rs'}],
  unstaged:[{badge:'M',path:'crates/creso-pilot/src/fallback.rs'},{badge:'M',path:'CHANGELOG.md'}],
  untracked:[{badge:'?',path:'docs/retry-timing.md'}]};

async function capture(browser,theme,folder) {
  const page=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:2,
    isMobile:true,hasTouch:true,serviceWorkers:'block',reducedMotion:'reduce'});
  page.setDefaultTimeout(4000);
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  const routes={
    me:{host_name:'CresoEdit',device_label:'Phone',host_theme:theme},themes:{themes},workspaces:{workspaces},
    'workspaces/demo/chats':{active,pilot,providers:[{provider:'codex',display_name:'Codex',installed:true}]},
    'workspaces/demo/git':git,'workspaces/demo/chats/0':{summary:active[0],messages},
    'workspaces/demo/providers/codex/models':{preferred_model:'gpt-5.4',models:[{id:'gpt-5.4',label:'GPT-5.4',
      thinking:['Low','Medium','High'].map(label=>({label,option:'effort',value:label.toLowerCase()}))}]}
  };
  await page.routeWebSocket('**/*',ws=>ws.onMessage(()=>{}));
  await page.route('**/*',route=>{
    const {pathname}=new URL(route.request().url());
    if(pathname.startsWith('/api/v1/')){
      const json=routes[pathname.slice(8)];
      if(!json)errors.push(pathname);
      return route.fulfill({json:json||{}});
    }
    return route.fulfill({path:join(web,pathname==='/'?'index.html':pathname)});
  });
  const shot=async name=>{
    await page.evaluate(()=>document.fonts.ready);
    assert.equal(await page.evaluate(()=>document.documentElement.style.getPropertyValue('--bg')),theme.background);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390);
    assert.deepEqual(errors,[]);
    const png=await page.screenshot({animations:'disabled'});
    execFileSync('magick',['png:-','-quality','92',join('static/captures',folder,'remote-mobile-'+name+'.webp')],{input:png});
  };
  await page.goto('http://companion.test/');
  await page.locator('.chat-card').first().waitFor();
  await shot('chats');
  await page.locator('.chat-card').first().click();
  await page.locator('.msg').last().waitFor();
  await shot('chat');
  await page.getByText('Back',{exact:true}).click();
  for(const name of ['Git','Pilot','Chats']){
    await page.locator('.bottom-nav-btn').filter({hasText:name}).click();
    if(name!=='Chats'){
      await page.locator('.git-header-card').waitFor();
      await shot(name.toLowerCase());
    }
  }
  await page.getByText('New Chat',{exact:true}).click();
  await page.getByText('Start Chat',{exact:true}).waitFor();
  await shot('new-chat');
  await page.locator('.sheet-header button').click();
  await page.getByLabel('App Settings').click();
  await page.getByText('Choose',{exact:true}).click();
  await page.locator('.theme-row').filter({hasText:theme.name}).click();
  await page.locator('.theme-row.active').evaluate(row=>{
    const sheet=row.closest('.sheet');
    const group=[...sheet.querySelectorAll('.theme-group-label')].find(label=>
      label.textContent===(document.documentElement.dataset.theme==='dark'?'Dark':'Light'));
    sheet.scrollTop=0;
    const top=sheet.getBoundingClientRect().top;
    if(row.getBoundingClientRect().bottom>top+sheet.clientHeight-12){
      sheet.scrollTop=group.getBoundingClientRect().top-top-12;
    }
    if(row.getBoundingClientRect().bottom>sheet.getBoundingClientRect().bottom)throw Error('Clipped theme');
  });
  await shot('themes');
  await page.close();
  console.log(folder);
}

(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||'/usr/bin/google-chrome'});
  try{
    for(const theme of themes){
      const folder=theme.name.replace(/^Creso /,'').toLowerCase().replaceAll(' ','-');
      if(!process.argv[3]||process.argv.slice(3).includes(folder))await capture(browser,theme,folder);
    }
  }finally{await browser.close()}
})();
