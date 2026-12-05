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
const hound=proof.cases.find(item=>item.id==='hound-cleganebowl');
const cases=[hound,...proof.cases.filter(item=>item!==hound),...proof.verificationCases,...proof.liveCases];
const parentReceipts=id=>Object.keys(proof.transactions).filter(label=>
 (label==='compile-'+id||label==='compile-'+id+'-resend'||label.startsWith('resolve-'+id+'-'))&&!label.includes('-child-'));
const votes=label=>{
 const path=proof.receiptFiles?.[label];
 if(!path)return '';
 const receipt=JSON.parse(read(path));
 const cast=Object.values(receipt.consensus_data?.votes??{}).map(value=>String(value).toLowerCase());
 const counts=Object.entries(cast.reduce((counts,vote)=>({...counts,[vote]:(counts[vote]??0)+1}),{}));
 const voteText=counts.length?counts.map(([vote,count])=>`${count} ${vote.replaceAll('_',' ')}`).join(', '):'votes unavailable';
 return ` (${receipt.status} · ${receipt.result_name??'result unavailable'} · ${voteText})`;
};
const publicProof='[Proof manifest](../deploy/proof-theories.json)';
const summary=`**${proof.caseCompletion.completed}/${proof.caseCompletion.total} cases completed (${proof.caseCompletion.percent}%).** The run deposited **${proof.depositsUsedWei}/${proof.depositCapWei} wei** and has **${proof.depositsReservedWei??'0'} wei** reserved.`;
const canary=proof.canary?.diagnostics;
const failureNote=proof.canary?.status==='FAILED'?[
 `The original zero-deposit Hound canary failed. ${canary?.reason==='max_recovery_cycles_exceeded'?`StudioNet exhausted ${canary.recoveryCycles??'its'} recovery cycles. `:''}The first run stopped before any other case or deposit.`,
 ...(canary?.execution==='FINISHED_WITH_RETURN'&&canary.leader?.some(row=>row.execution==='SUCCESS')?['The leader returned successfully.']:[]),
 ...(!canary?.validators?.length&&!canary?.rounds?.length?['The receipt contains zero recorded votes and no validator stdout.']:[]),
 'The raw receipt is archived in the '+publicProof+'.',
].join(' '):'';
const live=proof.liveCases[0];
const liveStatus=live.status==='ACTIVE'&&live.theoryId
 ? `Scrubs S2E10 is open as \`${live.theoryId}\` and can be judged after the 9 December 2026 airing using a matching non-empty summary. The eligible revision window ends 16 December 2026.`
 : 'ABC schedules Scrubs S2E10 for 9 December 2026. The current run has no finalized live card. The eligible post-air revision window ends 16 December 2026.';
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
 'The app and runner supply explicit Wikipedia article and revision pins. The Board and Resolver normally make one request per participant and verify the full revision digest for consensus. The Resolver judges one matching non-empty summary. A pinned empty summary leaves the episode pending, including after the seven-day evidence window. The linked Pools requires a finalized terminal Resolver result before settlement. Earlier deployments and failed receipts are retained under `supersededDeployments` in the '+publicProof+'.','',
 ...(failureNote?[failureNote,'']:[]),
 '| Contract | StudioNet address (61999) | Finalized deployment |','|---|---|---|',
 ...Object.entries(proof.contracts).map(([name,row])=>
  `| ${name} | ${link('address',row.address)} | ${txLink('deploy-'+name)} |`),'',
 '| Case | Recorded state | Receipt |','|---|---|---|',
 ...cases.map(item=>{
  const run=proof.caseRuns?.[item.id];
  const state=run?.status??item.status;
  const labels=item.transactionLabel?[item.transactionLabel]:parentReceipts(item.id);
  const detail=run?.failure??run?.reason??item.failure??item.reason??run?.terminal;
  const receipts=labels.map(label=>txLink(label)+votes(label)).join('<br>');
  return `| ${cell(item.cardTitle??item.id)} | ${cell(state)}${detail?' · '+cell(detail):''} | ${receipts||'—'} |`;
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
 : 'Open “The Clegane showdown.” Reveal the attempt and show the canceled transaction hash.';
const spoken=firstDone
 ? '“GenLayer checked the episode summary, finalized the verdict, and verified the native transfer before showing PAID.”'
 : '“The Hound compile returned on the leader, but StudioNet canceled it without a majority. The run stopped before taking any stakes.”';
replaceSection(demo,'## 0:12–0:28','## 0:28–0:39',
 '## 0:12–0:28 — Show the recorded result\n\n**Screen:** '+replayCopy+'\n\n> '+spoken+'\n\n');
replaceSection(demo,'## 0:28–0:39','## 0:39–0:55',
 '## 0:28–0:39 — Explain the live schedule\n\n**Screen:** Select Scrubs and show the December 9 air date and the December 16 evidence cutoff.\n\n> “'+liveStatus+'”\n\n');
replaceSection(demo,'## 0:55–1:00','**End card:**',
 '## 0:55–1:00 — Close\n\n**Screen:** Keep the paid proof and Explorer link visible.\n\n> “Fan Theories has '+
 proof.caseCompletion.completed+' of '+proof.caseCompletion.total+' cases proven on StudioNet.”\n\n');
