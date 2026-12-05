import {readFileSync,writeFileSync} from 'node:fs';
import {explorer} from '../lib/explorer';

type TransactionMap=Record<string,string>;
const proof=JSON.parse(readFileSync('deploy/proof-theories.json','utf8')) as {
 project:string;chainId:number;contracts:Record<string,{address?:string|null;source:string;sourceSha256?:string|null;role:string}>;
 cases:Array<Record<string,unknown>>;liveCases:Array<Record<string,unknown>>;verificationCases?:Array<Record<string,unknown>>;transactions:TransactionMap;transactionStates?:Record<string,string>;
 caseRuns?:Record<string,{status?:string;terminal?:string;claims?:Record<string,{status?:string}>}>;
 caseCompletion?:{failed?:string[];notRun?:string[]};
 failedTransactions?:Record<string,{hash:string;state:string;result?:string;reason?:string}>;limitations?:Record<string,string>;compileBlockedReason?:string;
 depositCapWei?:string;depositsUsedWei?:string;balanceTable?:unknown[];supersededDeployments?:unknown[];sourceCommit?:string|null;
 canary?:unknown;houndResend?:unknown;requestBudget?:unknown;receiptFiles?:Record<string,string>;
};
const oneLiner='Plot Armor tracks fan theories episode by episode using pinned Wikipedia evidence and spoiler controls.';
const description='Plot Armor freezes an episode schedule from a pinned Wikipedia revision before a fan theory can take stakes. Each consensus participant normally fetches one revision and independently checks the schedule, proposition and already-aired summaries. After air, validators judge one matching episode with a non-empty summary. They agree on the evidence digests and verdict and check the leader’s quote against their own extraction. Revisions must fall within seven days after air. An empty summary leaves an episode pending. A fully judged range with no decisive result can VOID and refund stakes. Pools use deterministic accounting and verify native credit before marking a claim paid. Historical replays are labeled and have a cumulative 1,000-wei deposit cap.';
const transactionLinks=(map:TransactionMap)=>Object.entries(map)
 .filter(([label])=>proof.transactionStates?.[label]?.startsWith('FINALIZED_'))
 .map(([label,hash])=>({label,hash,url:explorer('tx',hash)}));
const receiptStatus=(label:string)=>{
 const file=proof.receiptFiles?.[label];
 if(!file)return {status:proof.transactionStates?.[label]??null,result:null,votes:{}};
 const row=JSON.parse(readFileSync(file,'utf8')) as {
  status?:string;result_name?:string;consensus_data?:{votes?:Record<string,string>};
 };
 return {status:row.status??null,result:row.result_name??null,votes:row.consensus_data?.votes??{}};
};
const cases=[...proof.cases,...(proof.verificationCases??[]),...proof.liveCases].map(item=>{
 const id=String(item.id??'');
 const receipts=transactionLinks(proof.transactions).filter(row=>row.label.includes(id));
 const transactionLabel=String(item.transactionLabel??'');
 if(item.receipt&&transactionLabel&&!receipts.some(row=>row.label===transactionLabel))
  receipts.push({label:transactionLabel,hash:String(item.receipt),url:explorer('tx',String(item.receipt))});
 const failures=Object.entries(proof.failedTransactions??{}).filter(([label])=>label.includes(id))
  .map(([label,row])=>({label,...row,url:row.state==='FINALIZED_ERROR'?explorer('tx',row.hash):null}));
 const run=proof.caseRuns?.[id];
 return {id,label:item.label,status:run?.status??item.status,theoryId:item.theoryId??null,
  terminal:run?.terminal??null,receipts:receipts.map(row=>({...row,...receiptStatus(row.label)})),failures};
});
const contracts=Object.entries(proof.contracts).map(([name,item])=>({
 name,address:item.address??null,explorer:item.address?explorer('address',item.address):null,
 source:item.source,sourceSha256:item.sourceSha256??null,role:item.role,
}));
const completedHistorical=proof.cases.filter(item=>proof.caseRuns?.[String(item.id)]?.status==='COMPLETE').length+(proof.verificationCases??[]).filter(item=>item.status==='COMPLETE').length;
const historicalTotal=proof.cases.length+(proof.verificationCases??[]).length;
const completedLive=proof.liveCases.filter(item=>proof.caseRuns?.[String(item.id)]?.status==='COMPLETE').length;
const completionTotal=historicalTotal+proof.liveCases.length;
const completed=completedHistorical+completedLive;
const paidClaims=Object.values(proof.caseRuns??{}).flatMap(run=>Object.values(run.claims??{})).filter(claim=>claim.status==='PAID').length;
const activeLive=proof.liveCases.filter(item=>proof.caseRuns?.[String(item.id)]?.status==='COMPLETE');
const liveJudgmentsProven=proof.liveCases.some(item=>['CONFIRMED','DEBUNKED'].includes(
 String(proof.caseRuns?.[String(item.id)]?.terminal??item.status)));
const releaseStatus=contracts.every(item=>Boolean(item.address))
 ? liveJudgmentsProven?'Contracts deployed, live judgments proven.':'Contracts deployed, live judgments not proven.'
 : 'Fan Theories deployment incomplete.';
const live=activeLive.length?
 `${activeLive.map(item=>String(item.show)).join(' and ')} live theory proof is recorded. The air date and evidence deadline are shown on the card.`:
 'The live card proofs are incomplete. ABC schedules Scrubs S2E10 for Dec 9.';
const refunds=proof.caseRuns?.['expiry-void-refund']?.status==='COMPLETE'?'Historical VOID/refund proof is recorded.':'The historical VOID/refund case is unproven on StudioNet.';
const expectedOutcome=`${releaseStatus} ${completed}/${completionTotal} Fan Theories cases completed on StudioNet, with ${paidClaims} verified native claims and ${proof.depositsUsedWei??'0'}/${proof.depositCapWei??'1000'} wei deposited. ${live} ${refunds} The separate original PlotPools 2 GEN payout is verified.`;
const contractEvidence=contracts.filter(item=>item.address&&item.explorer).map(item=>({
 type:'GenLayer Explorer Contract',label:String(item.name),url:String(item.explorer),
}));
const output={
 milestone:'Fan Theories v1',project:'Plot Armor',network:{name:'StudioNet',chainId:proof.chainId},
 portalSubmitted:false,releaseStatus,
 portalFields:{oneLiner,description,expectedOutcome},
 fieldLimits:{oneLiner:180,description:1000,expectedOutcome:500},
 contracts,
 judgmentPoints:[
  {contract:'TheoryBoard',judgment:'Verify one falsifiable proposition and its pinned schedule against the original input and prior episode summaries.'},
  {contract:'TheoryResolver',judgment:'Resolve one fixed episode summary per transaction as CONFIRMED, DEBUNKED, or NOT_ADDRESSED with matching evidence digest and a source quote.'},
  {contract:'TheoryPools',judgment:'No model judgment. Deterministic BELIEVE/DOUBT allocation, 1,000-wei demo cap, refunds, and receipt-verified native claims.'},
  {contract:'TheoristRecord',judgment:'No model judgment. Deterministic points from finalized theory, resolution, and pool state.'},
 ],
 cases,transactions:transactionLinks(proof.transactions),verificationCases:proof.verificationCases??[],
 canary:proof.canary??null,houndResend:proof.houndResend??null,requestBudget:proof.requestBudget??null,
 pendingTransactions:Object.entries(proof.transactions).filter(([label])=>proof.transactionStates?.[label]==='SUBMITTED')
  .map(([label,hash])=>({label,hash})),
 evidenceEntries:contractEvidence,
 caseRuns:proof.caseRuns??{},
 balances:proof.balanceTable??[],depositsUsedWei:proof.depositsUsedWei??'0',depositCapWei:proof.depositCapWei??'1000',
 sourceCommit:proof.sourceCommit??null,supersededDeployments:proof.supersededDeployments??[],
 completion:{complete:completed,total:completionTotal,
  percent:completionTotal?Number((completed*100/completionTotal).toFixed(1)):0,
  historicalComplete:`${completedHistorical}/${historicalTotal}`,
  failed:(proof.caseCompletion as {failed?:string[]}|undefined)?.failed??Object.keys(proof.failedTransactions??{}),
  notRun:(proof.caseCompletion as {notRun?:string[]}|undefined)?.notRun??[]},
 howToVerify:{command:'npm run verify:theories',mode:'read-only',checks:['deployed source hashes','finalized receipts and callbacks','recorded case outcomes','verified native credit and paid status','deposit cap and balance snapshots','canonical explorer records','official live schedule']},
 limitations:proof.limitations??{},
};
for(const [field,value] of Object.entries(output.portalFields)){
 const length=value.length;const limit=output.fieldLimits[field as keyof typeof output.fieldLimits];
 console.log(`${field}: ${length}/${limit} characters`);
 if(length>limit)throw new Error(`${field} exceeds the Portal limit`);
}
writeFileSync('docs/submission/milestone-v1.json',JSON.stringify(output,null,2)+'\n','utf8');
console.log('Wrote docs/submission/milestone-v1.json');
