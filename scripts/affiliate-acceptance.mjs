import { chromium } from 'playwright';
import { mkdir, readFile } from 'node:fs/promises';
const base = 'https://vps.madebyyong.com';
const snapshot = JSON.parse(await readFile('data/offers.json','utf8')).generated_at.slice(0,10);
const paths = ['privacy','terms','disclaimer','contact','about'];
const browser = await chromium.launch({headless:true});
const page = await browser.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1});
await mkdir('acceptance-screenshots',{recursive:true});
try {
  let ready=false;
  for(let attempt=0;attempt<12;attempt++){
    try{
      const response=await page.goto(base+'/?phase-a-acceptance='+Date.now(),{waitUntil:'domcontentloaded',timeout:20000});
      ready=response?.status()===200 && await page.locator('.affiliate-disclosure').count()===1 && (await page.locator('body').innerText()).includes('Data snapshot: '+snapshot);
      if(ready)break;
    }catch(e){console.log('Deployment not ready: '+e.message);}
    await new Promise(r=>setTimeout(r,5000));
  }
  if(!ready)throw Error('Public deployment did not show expected disclosure and snapshot '+snapshot);
  await page.screenshot({path:'acceptance-screenshots/01-home.png'});
  const count=await page.locator('.price-stats > div').nth(1).locator('strong').innerText();
  for(const path of paths)if(await page.locator('footer a[href="/'+path+'"]').count()!==1)throw Error('Missing footer link '+path);
  await page.locator('#plans').scrollIntoViewIfNeeded();
  await page.screenshot({path:'acceptance-screenshots/02-price-table.png'});
  for(const [index,path] of paths.entries()){
    const response=await page.goto(base+'/'+path,{waitUntil:'domcontentloaded'});
    if(response?.status()!==200||new URL(page.url()).hostname!==new URL(base).hostname)throw Error('Public page failed '+path);
    if(!(await page.locator('body').innerText()).includes('contact@madebyyong.com'))throw Error('Missing contact '+path);
    for(const dest of paths)if(await page.locator('footer a[href="/'+dest+'"]').count()!==1)throw Error('Missing legal footer '+dest);
    console.log('PASS '+path+' HTTP '+response.status());
    await page.screenshot({path:'acceptance-screenshots/'+(index+3).toString().padStart(2,'0')+'-'+path+'.png',fullPage:true});
  }
  const provider=await page.goto(base+'/digitalocean-pricing/',{waitUntil:'domcontentloaded'});
  if(provider?.status()!==200||await page.locator('.affiliate-disclosure').count()!==1||!(await page.locator('body').innerText()).includes('Source checked'))throw Error('Provider pricing acceptance failed');
  await page.screenshot({path:'acceptance-screenshots/08-provider.png'});
  const compare=await page.goto(base+'/compare/',{waitUntil:'domcontentloaded'});
  if(compare?.status()!==200||!(await page.locator('body').innerText()).includes('Providers ('+count+')'))throw Error('Provider count mismatch');
  console.log('PASS homepage / provider disclosure, all 5 legal pages, source dates, providers='+count+', snapshot='+snapshot);
}finally{await browser.close();}
