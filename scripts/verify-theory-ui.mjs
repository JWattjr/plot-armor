import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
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
 const proof=JSON.parse(readFileSync(new URL('../deploy/proof-theories.json',import.meta.url),'utf8'));
 const hasReceipt=id=>['compile-'+id,'compile-'+id+'-resend']
  .some(label=>proof.transactionStates[label]?.startsWith('FINALIZED_'));
 assert.equal(manifest.contracts.TheoryBoard.address,proof.contracts.TheoryBoard.address);
 assert.deepEqual(manifest.caseCompletion,proof.caseCompletion);
 assert.equal('caseRuns' in manifest,false,'public proof should hide the complete rehearsal journal');
 assert.equal('canary' in manifest,false,'public proof should keep validator logs out of the spoiler-free payload');
 assert.equal('houndResend' in manifest,false,'public proof should keep resend logs out of the public payload');

 const checkOverflow=async(label)=>{
  const metrics=await page.evaluate(()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth}));
  assert.ok(metrics.scrollWidth<=metrics.width,`${label} has horizontal overflow: ${metrics.scrollWidth}px > ${metrics.width}px`);
 };

 let response=await page.goto(baseUrl+'/theories?case=hound-cleganebowl',{waitUntil:'networkidle'});
 assert.equal(response?.status(),200,'direct historical case load should return HTTP 200');
 await page.getByRole('heading',{name:'Fan theories.',exact:true}).waitFor();
 if(proof.caseCompletion.completed===0&&Object.values(proof.contracts).every(contract=>contract.address))
  await page.getByText('Contracts deployed, live judgments not proven.',{exact:true}).waitFor();
 await checkOverflow('historical case');
 await page.getByRole('button',{name:'Reveal',exact:true}).click();
 const hound=proof.cases.find(item=>item.id==='hound-cleganebowl');
 if(hasReceipt('hound-cleganebowl')){
  await page.getByText('Recorded receipts',{exact:true}).waitFor();
  const houndReceipt=await page.locator('.theory-receipts a').first().getAttribute('href');
  assert.match(houndReceipt??'',/^https:\/\/explorer-studio\.genlayer\.com\/tx\/0x[\da-f]{64}$/i);
 }
 const failedHound=proof.caseRuns['hound-cleganebowl']?.failedTransaction;
 if(proof.transactionStates[failedHound]==='CANCELED'&&!hasReceipt('hound-cleganebowl')){
  const hash=proof.transactions[failedHound];
  await page.getByText(hash,{exact:true}).waitFor();
  assert.equal(await page.locator(`a[href$="/${hash}"]`).count(),0);
 }
 if(hound.status==='CONFIRMED'){
  await page.locator('.theory-timeline').getByText('CONFIRMED',{exact:true}).waitFor();
  assert.equal(await page.locator('.theory-timeline blockquote').count(),0);
  await page.getByRole('button',{name:'Reveal episode quote'}).click();
  await page.locator('.theory-timeline blockquote').waitFor();
  if(proof.caseRuns['hound-cleganebowl']?.claims)
   await page.getByRole('heading',{name:'Verified native claims'}).waitFor();
 }

 await page.locator('.theory-index').filter({hasText:'Jon Snow'}).click();
 await page.waitForFunction(()=>new URL(location.href).searchParams.get('case')==='jon-parentage');
 await page.getByRole('button',{name:'Reveal',exact:true}).click();
 const jon=proof.cases.find(item=>item.id==='jon-parentage');
 await page.locator('.theory-proposition p').waitFor();
 assert.equal(await page.locator('.theory-proposition p').textContent(),jon.compiled?.proposition??jon.theory);
 if(hasReceipt('jon-parentage'))await page.getByText('Recorded receipts',{exact:true}).waitFor();
 await checkOverflow('case switch');

 response=await page.goto(baseUrl+'/theories?case=scrubs-my-wonderful-life',{waitUntil:'networkidle'});
 assert.equal(response?.status(),200,'direct live case load should return HTTP 200');
 await page.getByRole('heading',{name:'My Wonderful Life',exact:true}).waitFor();
 const scrubsText=await page.locator('body').innerText();
 assert.match(scrubsText,/9 Dec 2026/);
 assert.match(scrubsText,/16 Dec 2026/);
 const scrubs=proof.liveCases.find(item=>item.id==='scrubs-my-wonderful-life');
 if(!scrubs.theoryId)assert.match(scrubsText,/No finalized live card is recorded/);
 if(scrubs.status==='ACTIVE')assert.match(scrubsText,/Judgment requires a matching summary revision after airing/);
 if(hasReceipt('scrubs-my-wonderful-life'))
  assert.ok(await page.locator('.theory-receipts a').count()>0,'live receipt is visible without a wallet');
 await checkOverflow('Scrubs case');

 response=await page.goto(baseUrl+'/proof',{waitUntil:'networkidle'});
 assert.equal(response?.status(),200,'separate paid-proof page should return HTTP 200');
 const paidText=await page.locator('body').innerText();
 assert.match(paidText,/2 GEN/);
 assert.match(paidText,/PAID/);
 await checkOverflow('submitted PlotPools proof');
 assert.deepEqual(errors,[],'browser should have no console or page errors');
 console.log(JSON.stringify({status:'PASS',browser:'Chrome',viewport:'1440x960',checks:['public recorded-proof API with journal hidden','direct historical case','spoiler reveal and recorded evidence','case switching and query update','direct Scrubs case and dates','recorded receipts without wallet','separate PlotPools 2 GEN PAID proof','no horizontal overflow','no console/page errors']}));
}catch(error){
 console.error(JSON.stringify({url:page.url(),errors}));
 throw error;
}finally{
 await context.close();
 await browser.close();
}
