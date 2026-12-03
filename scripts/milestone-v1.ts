import {readFileSync,writeFileSync} from 'node:fs';
import {explorer} from '../lib/explorer';

type TransactionMap=Record<string,string>;
const proof=JSON.parse(readFileSync('deploy/proof-theories.json','utf8')) as {
 project:string;chainId:number;contracts:Record<string,{address?:string|null;source:string;sourceSha256?:string|null;role:string}>;
 cases:Array<Record<string,unknown>>;liveCases:Array<Record<string,unknown>>;verificationCases?:Array<Record<string,unknown>>;transactions:TransactionMap;
 caseRuns?:Record<string,{status?:string}>;
 failedTransactions?:Record<string,{hash:string;state:string;result?:string;reason?:string}>;limitations?:Record<string,string>;compileBlockedReason?:string;
 depositCapWei?:string;depositsUsedWei?:string;balanceTable?:unknown[];supersededDeployments?:unknown[];sourceCommit?:string|null;
};
const oneLiner='Fan theories survive episode by episode while GenLayer checks evidence, guards spoilers, and settles BELIEVE/DOUBT pools.';
const description='Plot Armor Fan Theories freezes a dated episode schedule before each prediction. Past summaries can reject an already-resolved claim; future summaries are not required. After an episode airs, validators judge one non-empty Wikipedia ShortSummary: the season, episode and air date must match, and validators must agree on the digest and verdict while the leader’s quote appears in each source. Empty summaries leave the episode pending without a model judgment; the theory becomes VOID with refunds seven days after air if no summary appears. Deterministic contracts handle BELIEVE/DOUBT pools, verified native claims and called-it-first points. Historical replays are labeled and owner-only for deposits. The submitted PlotPools also has a proven 2 GEN PAID claim with verified native credit and exact balances. VOID/refund remains test-only; the Scrubs S2E10 card is scheduled for 9 December 2026 and remains pending until summary availability.';
const expectedOutcome='Historical replays show confirmed, contradicted, rejected and expired theories with source receipts. The submitted PlotPools has a verified 2 GEN paid claim and reconciled balances. Scrubs S2E10 remains pending until its 9 December 2026 air date and a non-empty summary; otherwise it becomes VOID with refunds by 16 December.';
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
const completedLive=0;
const completionTotal=historicalTotal+proof.liveCases.length;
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
 caseRuns:proof.caseRuns??{},
 balances:proof.balanceTable??[],depositsUsedWei:proof.depositsUsedWei??'0',depositCapWei:proof.depositCapWei??'1000',
 sourceCommit:proof.sourceCommit??null,supersededDeployments:proof.supersededDeployments??[],
 completion:{complete:completedHistorical+completedLive,total:completionTotal,
  percent:completionTotal?Math.round((completedHistorical+completedLive)*100/completionTotal):0,
  historicalComplete:`${completedHistorical}/${historicalTotal}`},
 howToVerify:{command:'npm run verify:theories',mode:'read-only',checks:['deployed source hashes','finalized receipts and callbacks','recorded case outcomes','verified native credit and paid status','deposit cap and balance snapshots','canonical explorer records','official live schedule']},
 compileBlockedReason:null,limitations:proof.limitations??{},
};
for(const [field,value] of Object.entries(output.portalFields)){
 const length=value.length;const limit=output.fieldLimits[field as keyof typeof output.fieldLimits];
 console.log(`${field}: ${length}/${limit} characters`);
 if(length>limit)throw new Error(`${field} exceeds the Portal limit`);
}
writeFileSync('docs/submission/milestone-v1.json',JSON.stringify(output,null,2)+'\n','utf8');
console.log('Wrote docs/submission/milestone-v1.json');
