import {readFileSync,writeFileSync} from 'node:fs';

const read=path=>readFileSync(path,'utf8');
const save=(path,value)=>writeFileSync(path,value);
const proof=JSON.parse(read('deploy/proof-theories.json'));
const explorer='https://explorer-studio.genlayer.com';
const link=(kind,value,label=value)=>value?`[${label}](${explorer}/${kind}/${value})`:'—';
const txLink=(label)=>proof.transactionStates?.[label]?.startsWith('FINALIZED_')?
 link('tx',proof.transactions[label]):proof.transactions[label]?
  `\`${proof.transactions[label]}\` (${proof.transactionStates?.[label]==='CANCELED'?'canceled':'pending'})`:'—';
const cell=value=>String(value??'').replaceAll('|','\\|').replaceAll('\n',' ');
const cases=[...proof.cases,...proof.verificationCases,...proof.liveCases];
const publicProof='[Proof manifest](../deploy/proof-theories.json)';
const summary=`**${proof.caseCompletion.completed}/${proof.caseCompletion.total} cases completed (${proof.caseCompletion.percent}%).** Deposits: **${proof.depositsUsedWei}/${proof.depositCapWei} wei**. Reserved: **${proof.depositsReservedWei??'0'} wei**.`;
const live=proof.liveCases[0];
const liveStatus=live.status==='ACTIVE'&&live.theoryId
 ? `Scrubs S2E10 is open as \`${live.theoryId}\` and settles after the 9 December 2026 airing once a matching non-empty summary is available. The evidence deadline is 16 December 2026.`
 : 'ABC schedules Scrubs S2E10 for 9 December 2026. The current run has no finalized live card. An active theory would wait for a matching non-empty summary through 16 December 2026.';
const supplemental=proof.liveCases.find(item=>item.id==='abbott-parents');
const supplementalNote=supplemental
 ? `ABC schedules Abbott Elementary S6E8 “Parents” for 9 December 2026. Recorded case status: ${proof.caseRuns?.[supplemental.id]?.status??supplemental.status}. [ABC episode listing](${supplemental.officialSchedule}).`:'';
const refund=proof.caseRuns?.['expiry-void-refund']?.status==='COMPLETE'
 ? 'VOID and refund are proven only as a historical replay.'
 : 'VOID and refund remain unproven on StudioNet for this release.';
const report=[
 summary,'',
 ...(Object.values(proof.contracts).some(row=>!row.address)?
  ['The deployment is in progress. A contract appears below once its deployment has finalized.','']:[]),
 'The Board freezes the schedule from a named Wikipedia revision. Validators check that revision and independently review the proposed theory against prior summaries. The Resolver selects one eligible episode summary at a time, and the linked Pools requires a finalized terminal Resolver result before settlement. Earlier deployments and failed receipts are retained under `supersededDeployments` in the '+publicProof+'.','',
 '| Contract | StudioNet address (61999) | Finalized deployment |','|---|---|---|',
 ...Object.entries(proof.contracts).map(([name,row])=>
  `| ${name} | ${link('address',row.address)} | ${txLink('deploy-'+name)} |`),'',
 '| Case | Recorded state | Receipt |','|---|---|---|',
 ...cases.map(item=>{
  const run=proof.caseRuns?.[item.id];
  const state=run?.status??item.status;
  const label=run?.failedTransaction??item.transactionLabel??'compile-'+item.id;
  const detail=run?.failure??run?.reason??item.failure??item.reason??run?.terminal;
  return `| ${cell(item.cardTitle??item.id)} | ${cell(state)}${detail?' · '+cell(detail):''} | ${txLink(label)} |`;
 }),'',
 'The proof manifest lists all transaction hashes, separate receipts for callback and native transfer transactions, and the before/after balance snapshots. '+refund,'',
 liveStatus+' [ABC schedule]('+live.officialSchedule+').','',
 ...(supplementalNote?[supplementalNote,'']:[]),
 'The original PlotPools 2 GEN payout is separate. The Portal was left untouched.','',
].join('\n');

function replaceSection(path,heading,nextHeading,contents){
 const old=read(path);
 const start=old.indexOf(heading);
 const end=old.indexOf(nextHeading,start+heading.length);
 if(start<0||end<0)throw Error('Release section not found in '+path);
 save(path,old.slice(0,start)+contents+old.slice(end));
}

replaceSection('docs/VERIFICATION.md','## Fan Theories v1 status','## Checks actually run','## Fan Theories v1 status\n\n'+report+'\n');
replaceSection('docs/RELEASE_REPORT.md','## Fan Theories v1 milestone','## Submitted contracts','## Fan Theories v1 milestone\n\n'+report+'\n');
const tutorial='docs/TUTORIAL-THEORIES.md';
const releaseHeading='### Recorded release status';
replaceSection(tutorial,read(tutorial).includes(releaseHeading)?releaseHeading:'**Actual replay result','## The leaderboard and the app',
 releaseHeading+'\n\n'+summary+' See the '+publicProof+' and [verification report](VERIFICATION.md) for the recorded outcomes.\n\n'+liveStatus+' [ABC episode synopsis](https://www.detpress.com/abc/pressrelease/scrubs-my-wonderful-life-12-9/).\n\n');

const demo='docs/DEMO.md';
const firstDone=proof.cases.find(item=>proof.caseRuns?.[item.id]?.claims&&
 Object.values(proof.caseRuns[item.id].claims).some(claim=>claim.status==='PAID'));
const replayCopy=firstDone
 ? `Open “${firstDone.cardTitle}.” Reveal the historical case and show its episode verdict, quote, and PAID claim.`
 : 'Open a recorded attempt. Show its receipt and describe the exact state shown on the card.';
const spoken=firstDone
 ? '“GenLayer checked the episode summary, finalized the verdict, and verified the native transfer before showing PAID.”'
 : '“This is the receipt for the historical run. The milestone report tracks which cases completed and which are still open or failed.”';
replaceSection(demo,'## 0:12–0:28','## 0:28–0:39',
 '## 0:12–0:28 — Show the recorded result\n\n**Screen:** '+replayCopy+'\n\n> '+spoken+'\n\n');
replaceSection(demo,'## 0:28–0:39','## 0:39–0:55',
 '## 0:28–0:39 — Explain the live schedule\n\n**Screen:** Select Scrubs and show December 9 and the December 16 summary deadline.\n\n> “'+liveStatus+'”\n\n');
save(demo,read(demo).replace(/Fan Theories replay completion: [^.]+\./,
 `Fan Theories case completion: ${proof.caseCompletion.completed} of ${proof.caseCompletion.total}.`));
