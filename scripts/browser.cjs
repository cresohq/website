// Run against a local build served by python3 -m http.server 8432 --directory public.
const assert = require('node:assert/strict');
const {chromium, devices} = require('playwright-core');

const site = process.env.TEST_SITE || 'http://127.0.0.1:8432';
const failures = [];
async function visit(page, route) {
  const response = await page.goto(site + route);
  assert.equal(response.status(), 200, route);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth), 0, route);
}

async function test(browser, options, cases) {
  const page = await browser.newPage({reducedMotion:'reduce', ...options});
  page.setDefaultTimeout(7500);
  page.on('pageerror', e => failures.push(e.message));
  page.on('response', r => {if (r.status() >= 400) failures.push(r.url())});
  try { await cases(page) } finally { await page.close() }
}

// The rows of a table fill its frame, also where phones and tablets show it differently.
async function tables(p) {
  const size=p.viewportSize();
  for (const route of ['/performance/', '/docs/performance/', '/docs/rust-extensions/', '/blog/blinking-cursor/', '/changelog/']) {
    await visit(p, route);
    // Older releases on the changelog are closed, and nothing in them has a size.
    await p.evaluate(()=>{for(const release of document.querySelectorAll('.release'))release.open=true});
    for (const width of [320, 411, 600, 900]) {
      await p.setViewportSize({width, height:900});
      const gaps=await p.locator('.prose table').evaluateAll(all=>all.map(table=>
        table.getBoundingClientRect().right-table.querySelector('tbody tr').getBoundingClientRect().right));
      assert(gaps.length>0 && gaps.every(gap=>gap<3), `${route} at ${width}px: ${gaps}`);
      assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth), 0, `${route} at ${width}px`);
    }
  }
  await p.setViewportSize(size);
}

async function workflows(p) {
  for (const route of ['/alternatives/conductor/', '/guides/claude-code-and-codex/', '/pilot/', '/phone/', '/cli/', '/smart-connect/']) {
    await visit(p, route);
    assert.equal(await p.locator('article h1').count(), 1);
    assert.equal(await p.locator('.download-cta a[href="/download/"]').count(), 1);
  }
}

async function mobile(p) {
  await tables(p);
  await workflows(p);
  await visit(p,'/');
  assert.equal(await p.locator('.intro .direct').getAttribute('href'), '/download/');
  assert.equal(await p.locator('.intro .meta').isVisible(), false);
  await film(p,'portrait');
  await delegation(p,'portrait');
  await p.evaluate(()=>scrollTo(0,0));
  const toggle = p.locator('.menu summary');
  await toggle.click();
  assert(await p.locator('.menu a[href="/changelog/"]').isVisible());
  await p.keyboard.press('Escape');
  assert(await toggle.evaluate(el => el === document.activeElement && !el.parentElement.open));
  await toggle.click();
  // Stay below both the open mobile menu and the hero links so Chrome does not retarget the tap.
  const menuBox=await p.locator('.menu nav').boundingBox();
  const filmBox=await p.locator('#film').boundingBox();
  await p.touchscreen.tap(12,Math.max(menuBox.y+menuBox.height+20,filmBox.y+20));
  assert.equal(new URL(p.url()).pathname,'/');
  assert.equal(await p.locator('.menu nav').isVisible(),false);
  assert.equal(await p.locator('.picker strong').innerText(),'Linen');
  const deck=p.locator('.deck');
  await deck.scrollIntoViewIfNeeded();
  const area=await deck.boundingBox();
  const touch=await p.context().newCDPSession(p);
  for(const [type,x] of [['touchStart',.8],['touchMove',.5],['touchMove',.2],['touchEnd',0]]){
    const touchPoints=x?[{x:area.x+x*area.width,y:area.y+area.height/2}]:[];
    await touch.send('Input.dispatchTouchEvent',{type,touchPoints});
  }
  assert.equal(await p.locator('.picker strong').innerText(),'Matcha Light');
  assert.equal(await p.locator('dialog[open]').count(),0);
  await p.locator('.picker-links button').click();
  await p.waitForFunction(()=>document.querySelector('.picker strong').textContent==='Linen');
  await visit(p,'/agents/');
  assert.equal(await p.locator('tbody td').first().evaluate(td => getComputedStyle(td).display),'block');
  await p.locator('.copy-cli').first().scrollIntoViewIfNeeded();
  assert.equal((await p.locator('header').boundingBox()).y,0);
  await visit(p,'/remote/');
  const gallery = p.locator('.gallery');
  assert.equal(await gallery.locator('img[src^="/captures/linen/phone-"]').count(),5);
  assert((await gallery.locator('img').first().boundingBox()).width > 145);
  await p.getByText('Next',{exact:true}).click();
  await p.waitForFunction(() => document.querySelector('.gallery').scrollLeft > 120);
  await gallery.locator('a').nth(1).click();
  assert(await p.locator('dialog').isVisible());
  const image=p.locator('dialog img');
  assert(await image.evaluate(img=>img.src.endsWith('/linen/phone-approve.webp')));
  await image.click();
  assert(await image.evaluate(img=>img.classList.contains('actual')));
  await p.keyboard.press('Escape');
  assert(!await p.locator('dialog').isVisible());
  await visit(p,'/docs/');
  assert(!await p.locator('.guides a').first().isVisible());
  await p.locator('.guides > summary').click();
  assert(await p.locator('.guides a').first().isVisible());
  for(const [query,route] of [['git','/docs/git/'],['ARM64','/docs/downloads/'],['Pilot','/docs/pilot/']]){
    await p.fill('input[type=search]',query);
    await p.waitForSelector('.results a span');
    assert.equal((await p.locator('.results a').first().getAttribute('href')).split('#')[0],route,query);
  }
  for(const route of ['settings','agent-chats','shortcuts','cli','remote','themes','rust-extensions','performance','downloads'])await visit(p,`/docs/${route}/`);
  await visit(p,'/docs/settings/');
  assert.equal(await p.locator('.records').count()>0,true);
  assert(!await p.locator('.chapters a').first().isVisible());
  await p.locator('.chapters summary').click();
  await p.locator('.chapters a[href="#appearance"]').click();
  assert((await p.locator('#appearance').boundingBox()).y<200);
  await visit(p,'/');
  const latest = p.locator('.updates > a').first();
  const notes = await latest.getAttribute('href');
  await latest.click();
  assert.equal(p.url(),site+notes);
  await p.locator('article a[href="/changelog/"]').first().click();
  assert.equal(await p.locator('.release[open]').count(),1);
  const old = await p.locator('.release').nth(1).getAttribute('id');
  await p.goto(site+'/changelog/#'+old);
  await p.waitForSelector('.release:nth-of-type(2)[open]');
}

async function delegation(p,format) {
  const demo=p.locator('#delegation video');
  if(!await demo.count())return;
  // Chrome covers a CSS background with a gray box, so the matching image must also be the poster.
  assert.equal(await demo.getAttribute('poster'),'/media/delegation/'+format+'.webp');
  assert(await demo.evaluate((v,fmt)=>getComputedStyle(v).backgroundImage.endsWith('/media/delegation/'+fmt+'.webp")'),format));
  assert(await demo.evaluate(v=>v.paused && v.controls && v.preload==='none'));
  await demo.evaluate(v=>v.play());
  await p.waitForFunction(()=>document.querySelector('#delegation video').currentTime>.1);
  assert(await demo.evaluate((v,fmt)=>v.currentSrc.endsWith('/'+fmt+'.mp4'),format));
  await demo.evaluate(v=>v.pause());
}

async function film(p,format) {
  const video=p.locator('#film video');
  if(!await video.count())return;
  assert.equal(await video.getAttribute('poster'),'/media/film/'+format+'.webp');
  assert(await video.evaluate(v=>v.paused && v.controls && v.preload==='none'));
  await p.locator('.paths a[href="#film"]').click();
  await p.waitForFunction(()=>document.querySelector('#film video').currentTime>.1);
  assert(await video.evaluate((v,fmt)=>v.currentSrc.endsWith('/'+fmt+'.mp4'),format));
  await video.evaluate(v=>v.pause());
}

async function positioning(p) {
  assert.equal(await p.locator('.faq details').count(),7);
  assert(await p.locator('.faq a[href="/docs/faq/"]').isVisible());
  assert.equal((await p.locator('h1').innerText()).replace(/\s+/g,' '),'Your coding agents. Wherever you work.');
  for(const route of ['/features/','/cli/','/phone/'])assert(await p.locator('.paths a[href="'+route+'"]').isVisible(),route);
  assert.equal(await p.locator('.row').count(),5);
  assert(await p.locator('#switch a[href="/features/#switch-to-cresoedit"]').isVisible());
}

async function documentation(p) {
  await visit(p,'/docs/');
  const pages=await p.locator('.guide-groups a').evaluateAll(as=>as.map(a=>a.getAttribute('href')));
  assert.deepEqual(await p.locator('.guides a').evaluateAll(as=>as.slice(1).map(a=>a.getAttribute('href'))),pages);
  for(const route of pages){
    await visit(p,route);
    const current=p.locator('.guides [aria-current=page]');
    assert.equal(await current.getAttribute('href'),route);
    assert(await current.evaluate(a=>{
      const link=a.getBoundingClientRect(),list=a.closest('aside').getBoundingClientRect();
      return link.top>=list.top-1 && link.bottom<=Math.min(list.bottom,innerHeight)+1;
    }),route);
  }
  await visit(p,'/docs/settings/');
  assert(await p.locator('.chapters a').first().isVisible());
  await p.fill('input[type=search]','blame');
  await p.waitForSelector('.results a span');
  assert(await p.locator('aside').evaluate(list=>list.scrollTop===0));
  await p.keyboard.press('Escape');
  await p.locator('.near [rel=prev]').click();
  assert.equal(new URL(p.url()).pathname,'/docs/shortcuts/');
}

async function desktop(p) {
  await documentation(p);
  await visit(p,'/');
  assert.equal(await p.locator('.intro .direct').getAttribute('href'),'/download/#linux');
  await positioning(p);
  await film(p,'wide');
  await delegation(p,'wide');
  assert.equal(await p.locator('.closer .direct').getAttribute('href'),'/download/#linux');
  await p.evaluate(()=>scrollTo(0,0));
  const links = await p.locator('.intro .package-link').evaluateAll(as=>as.map(a=>a.href));
  assert.deepEqual(links.map(link=>new URL(link).pathname), ['/get/linux','/get/linux/arm64']);
  await visit(p,'/download/');
  await p.locator('header .button').focus();
  await p.keyboard.press('Tab');
  assert(await p.evaluate(()=>!!document.activeElement.closest('#agent')));
  await p.locator('#agent a').last().focus();
  await p.keyboard.press('Tab');
  assert(await p.evaluate(()=>!!document.activeElement.closest('#linux')));
  await visit(p,'/linux/');
  assert(!await p.locator('.prose').getByText('Contributing',{exact:true}).count());
  await p.locator('.prose img').first().click();
  await p.locator('dialog button').click();
  await visit(p,'/themes/');
  assert.equal(await p.locator('.icon-grid img').count(),await p.locator('.swatch').count()+1);
  await p.getByText('Matte',{exact:true}).click();
  assert(await p.locator('.swatch:visible').count() > 0);
  const appearance=p.locator('.appearance summary');
  await appearance.click();
  await p.mouse.move(0,0);
  const light=p.locator('.appearance button[value=light]');
  assert(await light.isVisible());
  await light.click();
  assert.equal(await p.locator('html').getAttribute('data-theme'),'light');
  await p.reload();
  assert.equal(await appearance.innerText(),'Light');
  assert.equal(await p.locator('.picker strong').innerText(),'Linen');
  assert.match(await p.locator('link[rel=icon]').getAttribute('href'),/^\/media\/icons\/creso-linen-[a-f0-9]{12}\.png$/);
  await appearance.click();
  await p.keyboard.press('Escape');
  assert(await light.isHidden());
  await p.getByText('All',{exact:true}).click();
  await p.locator('[data-apply="forest"]').click();
  assert.equal(await appearance.innerText(),'Forest');
  await visit(p,'/');
  assert.equal(await p.locator('html').getAttribute('data-theme'),'forest');
  const brandLogos = await p.locator('.brand img').evaluateAll(imgs => imgs.map(i => i.getAttribute('src')));
  assert.equal(brandLogos.length,2);
  for(const src of brandLogos)assert.match(src,/^\/media\/icons\/creso-forest-[a-f0-9]{12}\.webp$/);
  const selected=p.locator('.deck [data-step="0"]');
  assert.equal(await selected.getAttribute('href'),'/captures/forest/workspace.webp');
  assert.equal(await p.locator('.visual a').first().getAttribute('href'),'/captures/forest/agents.webp');
  assert.equal(await p.locator('.visual img[src^="/captures/forest/phone-"]').count(),2);
  await p.getByRole('button',{name:'Next theme'}).click();
  assert.equal(await appearance.innerText(),'Graphite');
  await p.keyboard.press('ArrowLeft');
  assert.equal(await appearance.innerText(),'Forest');
  await p.locator('.colors [title="Sand"]').click();
  assert.equal(await p.locator('.phone-preview a[href^="/captures/sand/phone-"]').count(),2);
  await selected.click();
  assert(await p.locator('dialog img').evaluate(img=>img.src.endsWith('/sand/workspace.webp')));
  await p.keyboard.press('Escape');
  await appearance.click();
  await p.getByRole('button',{name:'System',exact:true}).click();
  assert.equal(await p.locator('html').getAttribute('data-theme'),'');
  assert.equal(await selected.getAttribute('href'),'/captures/espresso/workspace.webp');
  await p.emulateMedia({colorScheme:'light'});
  await p.waitForFunction(()=>document.querySelector('.visual img').src.endsWith('/linen/agents.webp'));
  for(const route of ['/blog/remote-ssh-projects/']){
    await visit(p,route);
    const ssh=p.locator('img[src$="/ssh.webp"]').first();
    assert.equal(await ssh.getAttribute('src'),'/captures/linen/ssh.webp');
    await ssh.scrollIntoViewIfNeeded();
    await p.waitForFunction(img=>img.complete && img.naturalWidth>0,await ssh.elementHandle());
  }
  await visit(p,'/linux/');
  await p.locator('.prose img').first().click();
  assert(await p.locator('dialog img').evaluate(img=>img.src.endsWith('/linen/linux/editor.webp')));
  await visit(p,'/cli/');
  assert(await p.locator('#linux a[href^="/get/cli/linux"]').count()>0);
  await p.locator('.prose img').first().click();
  assert(await p.locator('dialog img').evaluate(img=>img.src.endsWith('/media/cli/approve.webp')));
  await p.keyboard.press('Escape');
  await visit(p,'/phone/');
  assert.equal(await p.locator('#iphone a[href="https://apps.apple.com/app/id6852706717"]').count(),1);
  assert.equal(await p.locator('#android a[href="https://groups.google.com/g/cresoedit-android-testers/about"]').count(),1);
  assert.equal(await p.locator('#android a[href="https://play.google.com/apps/testing/dev.creso.edit"]').count(),1);
  assert.equal(await p.locator('.gallery img[src^="/captures/linen/phone-"]').count(),5);
  const qr=p.locator('.phone-qr img');
  await p.waitForFunction(img=>img.complete && img.naturalWidth>0,await qr.elementHandle());
}

(async()=>{
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH || '/usr/bin/google-chrome'});
  try {
    await test(browser,{userAgent:'Mozilla/5.0 (X11; Linux aarch64)',colorScheme:'dark'},desktop);
    await test(browser,{...devices['iPhone 13'],colorScheme:'light'},mobile);
    await test(browser,{userAgent:'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}, async p=>{
      await visit(p,'/');
      assert.match(await p.locator('.closer .direct').innerText(),/Apple Silicon/);
      assert.match(await p.locator('.intro .direct').innerText(),/Apple Silicon/);
      assert.equal(await p.locator('.intro .direct').getAttribute('href'),'/get/macos');
    });
    await test(browser,{userAgent:'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}, async p=>{
      await visit(p,'/');
      for(const area of ['.intro','.closer']){
        assert.match(await p.locator(area+' .direct').innerText(),/for Windows \(x64\)/);
        const href = await p.locator(area+' .direct').getAttribute('href');
        assert(['/get/windows','/download/#windows'].includes(href));
        if(href==='/get/windows') assert.equal(await p.locator(area+' .meta .windows a').getAttribute('href'),'/get/windows/zip');
        assert(await p.locator(area+' .meta .windows').isVisible());
      }
      await visit(p,'/download/');
      assert.deepEqual(await p.locator('.platforms section').evaluateAll(all=>all.slice(0,2).map(card=>card.id)),['agent','windows']);
      await visit(p,'/windows/');
    });
    await test(browser,{javaScriptEnabled:false,viewport:{width:320,height:680}},async p=>{
      await visit(p,'/');
      await positioning(p);
      await workflows(p);
      for(const route of ['/docs/','/docs/settings/','/docs/agent-chats/'])await visit(p,route);
      assert(await p.locator('.guides a').first().isVisible());
      await visit(p,'/download/');
      assert.ok(await p.locator('#requirements').evaluate(heading =>
        heading.getBoundingClientRect().bottom <= heading.nextElementSibling.getBoundingClientRect().top
      ), 'Download requirements must appear below their heading');
      // One macOS ZIP and eight Linux packages with checksums; Windows adds a button and two packages with checksums.
      const windows=await p.locator('#windows .button').count();
      assert.equal(await p.locator('.platforms a[href^="/get/"]:visible').count(),9+3*windows);
      assert.equal(await p.locator('.platforms a[href$=".sha256"]:visible').count(),8+2*windows);
    });
    assert.deepEqual(failures,[]);
    console.log('Desktop, mobile and no-JavaScript browser checks passed.');
  } finally { await browser.close() }
})();
