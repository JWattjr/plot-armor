import {readFileSync,writeFileSync} from 'node:fs';
import {explorer} from '../lib/explorer';

type TransactionMap=Record<string,string>;
const proof=JSON.parse(readFileSync('deploy/proof-theories.json','utf8')) as {
 project:string;chainId:number;contracts:Record<string,{address?:string|null;source:string;sourceSha256?:string|null;role:string}>;
 cases:Array<Record<string,unknown>>;liveCases:Array<Record<string,unknown>>;transactions:TransactionMap;
 failedTransactions?:Record<string,{hash:string;state:string;result?:string;reason?:string}>;limitations?:Record<string,string>;compileBlockedReason?:string;
 depositCapWei?:string;depositsUsedWei?:string;balanceTable?:unknown[];
};
const oneLiner='Fan theories survive episode by episode while GenLayer checks evidence, guards spoilers, and settles BELIEVE/DOUBT pools.';
const description='Plot Armor Fan Theories freezes each claim into a falsifiable proposition, confirmation and contradiction rules, and a dated episode range. Validators judge one fixed Wikipedia episode summary per transaction: the extraction digest and verdict must agree, and the leader quote must appear in each validator’s source. A NOT_ADDRESSED result advances the theory; confirmation, contradiction, expiry, or an evidence deadline ends it. Deterministic contracts handle BELIEVE/DOUBT pools, verified native claims, refunds, and called-it-first points. Historical replays are labeled, shielded, and owner-only for deposits. VOID/refund remains a replay test until a live theory naturally expires. Live show dates are published as “settles after” the official air date plus the evidence delay.';
const expectedOutcome='Each finalized episode advances or resolves the frozen theory. Winning stakes settle pro rata, and a claim is PAID only after verified native credit. Historical VOID/refund is a replay test; live results remain pending until evidence is eligible.';
const transactionLinks=(map:TransactionMap)=>Object.entries(map).map(([label,hash])=>({label,hash,url:explorer('tx',hash)}));
const cases=[...proof.cases,...proof.liveCases].map(item=>{
 const id=String(item.id??'');
 const receipts=transactionLinks(proof.transactions).filter(row=>row.label.includes(id));
 const failures=Object.entries(proof.failedTransactions??{}).filter(([label])=>label.includes(id)).map(([label,row])=>({label,...row,url:explorer('tx',row.hash)}));
 return {id,label:item.label,status:item.status,theoryId:item.theoryId??null,terminal:item.expectedTerminal??null,receipts,failures};
});
const contracts=Object.entries(proof.contracts).map(([name,item])=>({
 name,address:item.address??null,explorer:item.address?explorer('address',item.address):null,
 source:item.source,sourceSha256:item.sourceSha256??null,role:item.role,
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
 cases,transactions:transactionLinks(proof.transactions),
 balances:proof.balanceTable??[],depositsUsedWei:proof.depositsUsedWei??'0',depositCapWei:proof.depositCapWei??'1000',
 howToVerify:{command:'npm run verify:theories',mode:'read-only',checks:['deployed source hashes','finalized receipts and callbacks','recorded case outcomes','verified native credit and paid status','deposit cap and balance snapshots','canonical explorer records','official live schedule']},
 compileBlockedReason:proof.compileBlockedReason??null,limitations:proof.limitations??{},
};
writeFileSync('docs/submission/milestone-v1.json',JSON.stringify(output,null,2)+'\n','utf8');
for(const [field,value] of Object.entries(output.portalFields))console.log(`${field}: ${value.length}/${output.fieldLimits[field as keyof typeof output.fieldLimits]} characters`);
console.log('Wrote docs/submission/milestone-v1.json');
