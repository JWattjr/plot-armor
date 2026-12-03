import assert from 'node:assert/strict';
import { chromium } from '@playwright/test';

const baseUrl=(process.argv[2]??'http://localhost:3134').replace(/\/$/,'');
const browser=await chromium.launch({channel:'chrome',headless:true});
const context=await browser.newContext({viewport:{width:1440,height:960},deviceScaleFactor:1});
const page=await context.newPage();
const errors=[];
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error')errors.push(message.text())});

try{
 const manifestResponse=await page.request.get(baseUrl+'/api/theories');
 assert.equal(manifestResponse.status(),200,'recorded proof API should be public');
 const {manifest}=await manifestResponse.json();
 assert.equal(manifest.contracts.TheoryBoard.address,'0x84DC0AeeD82aFc59c8dDC79AFc28EE008420434E');
 assert.equal(manifest.caseCompletion.percent,0);
 assert.equal(manifest.caseCompletion.total,8);
 assert.equal(manifest.caseCompletion.failed.length,7);
 assert.equal(manifest.caseCompletion.notRun[0],'theorist-record-earliest-believer');

 const checkOverflow=async(label)=>{
  const metrics=await page.evaluate(()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth}));
  assert.ok(metrics.scrollWidth<=metrics.width,`${label} has horizontal overflow: ${metrics.scrollWidth}px > ${metrics.width}px`);
 };

 let response=await page.goto(baseUrl+'/theories?case=hound-cleganebowl',{waitUntil:'networkidle'});
 assert.equal(response?.status(),200,'direct historical case load should return HTTP 200');
 await page.getByRole('heading',{name:'Fan theories.',exact:true}).waitFor();
 assert.equal(await page.locator('.theory-card-head .status').textContent(),'FAILED');
 assert.equal(await page.locator('.theory-failure').count(),1,'compile failure details are visible');
 await checkOverflow('historical case');
 await page.getByRole('button',{name:/Reveal/i}).click();
 await page.getByText('Recorded receipts',{exact:true}).waitFor();
 const houndReceipt=await page.locator('.theory-receipts a').first().getAttribute('href');
 assert.match(houndReceipt??'',/^https:\/\/explorer-studio\.genlayer\.com\/tx\/0x[\da-f]{64}$/i);

 await page.locator('.theory-index').filter({hasText:'Jon Snow'}).click();
 await page.waitForURL(/case=jon-parentage/);
 await page.getByRole('button',{name:/Reveal/i}).click();
 await page.getByText('Jon Snow is the son of Lyanna Stark.',{exact:false}).waitFor();
 await page.getByText('Recorded receipts',{exact:true}).waitFor();
 await checkOverflow('case switch');

 response=await page.goto(baseUrl+'/theories?case=scrubs-my-wonderful-life',{waitUntil:'networkidle'});
 assert.equal(response?.status(),200,'direct live case load should return HTTP 200');
 await page.getByRole('heading',{name:'My Wonderful Life',exact:true}).waitFor();
 const scrubsText=await page.locator('body').innerText();
 assert.match(scrubsText,/9 Dec 2026/);
 assert.match(scrubsText,/16 Dec 2026/);
 assert.match(scrubsText,/No pool was created because compilation failed/);
 assert.match(scrubsText,/Compile failed before theory creation/);
 assert.match(scrubsText,/no on-chain card exists yet/);
 assert.ok(await page.locator('.theory-receipts a').count()>0,'live failure receipt is visible without a wallet');
 await checkOverflow('Scrubs case');

 response=await page.goto(baseUrl+'/proof',{waitUntil:'networkidle'});
 assert.equal(response?.status(),200,'separate paid-proof page should return HTTP 200');
 const paidText=await page.locator('body').innerText();
 assert.match(paidText,/2 GEN/);
 assert.match(paidText,/PAID/);
 await checkOverflow('submitted PlotPools proof');
 assert.deepEqual(errors,[],'browser should have no console or page errors');
 console.log(JSON.stringify({status:'PASS',browser:'Chrome',viewport:'1440x960',checks:['public recorded-proof API','direct failed historical case','spoiler reveal and receipt link','case switching and query update','direct Scrubs case and dates','visible failed receipt without wallet','separate PlotPools 2 GEN PAID proof','no horizontal overflow','no console/page errors']}));
}finally{
 await context.close();
 await browser.close();
}
