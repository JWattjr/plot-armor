import {readFileSync,writeFileSync} from 'node:fs';
import {explorer} from '../lib/explorer';

type TransactionMap=Record<string,string>;
const proof=JSON.parse(readFileSync('deploy/proof-theories.json','utf8')) as {
 project:string;chainId:number;contracts:Record<string,{address?:string|null;source:string;sourceSha256?:string|null;role:string}>;
 cases:Array<Record<string,unknown>>;liveCases:Array<Record<string,unknown>>;verificationCases?:Array<Record<string,unknown>>;transactions:TransactionMap;
 caseRuns?:Record<string,{status?:string}>;
 caseCompletion?:{failed?:string[];notRun?:string[]};
 failedTransactions?:Record<string,{hash:string;state:string;result?:string;reason?:string}>;limitations?:Record<string,string>;compileBlockedReason?:string;
 depositCapWei?:string;depositsUsedWei?:string;balanceTable?:unknown[];supersededDeployments?:unknown[];sourceCommit?:string|null;
};
const oneLiner='Fan theories survive episode by episode while GenLayer checks evidence, guards spoilers, and settles BELIEVE/DOUBT pools.';
const description='Plot Armor Fan Theories freezes an episode schedule before a prediction. Existing pre-air summaries can reject resolved claims; future summaries need not exist. After air, validators judge one non-empty ShortSummary only when season, episode, matching titles and air date agree with the frozen row. Validators must agree on the summary digest and verdict, with the leader quote present in each extraction. Empty summaries wait seven days from air, then VOID with refunds. Pools and verified claims are deterministic; historical stakes are owner-only under a 1,000-wei cap. The separate submitted PlotPools has a proven 2 GEN paid claim with native-credit verification. All seven Fan Theories compile attempts finalized MAJORITY_DISAGREE; no theory, stake, payout or Scrubs card was created. Scrubs S2E10 is scheduled for 9 December 2026. VOID/refund remains test-only.';
const expectedOutcome='Schedule parsing and summary-availability rules pass direct tests. Seven Fan Theories compiles finalized MAJORITY_DISAGREE; the earliest-believer check did not run. No theory or deposit was created (0/8; 0/1,000 wei). The separate submitted PlotPools 2 GEN payout is verified. Scrubs S2E10 is scheduled for 9 Dec 2026; it needs a matching post-air summary or becomes VOID with refunds by 16 Dec. The Portal was not submitted.';
const transactionLinks=(map:TransactionMap)=>Object.entries(map).map(([label,hash])=>({label,hash,url:explorer('tx',hash)}));
const cases=[...proof.cases,...(proof.verificationCases??[]),...proof.liveCases].map(item=>{
 const id=String(item.id??'');
 const receipts=transactionLinks(proof.transactions).filter(row=>row.label.includes(id));
 const transactionLabel=String(item.transactionLabel??'');
 if(item.receipt&&transactionLabel&&!receipts.some(row=>row.label===transactionLabel))
  receipts.push({label:transactionLabel,hash:String(item.receipt),url:explorer('tx',String(item.receipt))});
 const failures=Object.entries(proof.failedTransactions??{}).filter(([label])=>label.includes(id)).map(([label,row])=>({label,...row,url:explorer('tx',row.hash)}));
 return {id,label:item.label,status:item.status,theoryId:item.theoryId??null,terminal:item.expectedTerminal??null,receipts,failures};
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
const contractEvidence=contracts.filter(item=>item.address&&item.explorer).map(item=>({
 type:'GenLayer Explorer Contract',label:String(item.name),url:String(item.explorer),
}));
const output={
 milestone:'Fan Theories v1',project:'Plot Armor',network:{name:'StudioNet',chainId:proof.chainId},
 portalSubmitted:false,
 portalFields:{oneLiner,description,expectedOutcome},
 fieldLimits:{oneLiner:180,description:1000,expectedOutcome:500},
 contracts,
 judgmentPoints:[
  {contract:'TheoryBoard',judgment:'Compile one theory into a falsifiable proposition, explicit confirmation/debunk criteria, and dated episode range; reject vague, subjective, resolved, or off-plot claims.'},
  {contract:'TheoryResolver',judgment:'Resolve one fixed episode summary per transaction as CONFIRMED, DEBUNKED, or NOT_ADDRESSED with matching evidence digest and a source quote.'},
  {contract:'TheoryPools',judgment:'No model judgment. Deterministic BELIEVE/DOUBT allocation, 1,000-wei demo cap, refunds, and receipt-verified native claims.'},
  {contract:'TheoristRecord',judgment:'No model judgment. Deterministic points from finalized theory, resolution, and pool state.'},
 ],
 cases,transactions:transactionLinks(proof.transactions),verificationCases:proof.verificationCases??[],
 evidenceEntries:contractEvidence,
 caseRuns:proof.caseRuns??{},
 balances:proof.balanceTable??[],depositsUsedWei:proof.depositsUsedWei??'0',depositCapWei:proof.depositCapWei??'1000',
 sourceCommit:proof.sourceCommit??null,supersededDeployments:proof.supersededDeployments??[],
 completion:{complete:completed,total:completionTotal,
  percent:completionTotal?Math.round(completed*100/completionTotal):0,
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
