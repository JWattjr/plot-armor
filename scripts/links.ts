import {readFileSync,existsSync} from 'node:fs';
import {explorer} from '../lib/explorer';
import {wikipediaRevision} from '../lib/evidence';
import type {Proof} from '../lib/domain';

const p=JSON.parse(readFileSync(process.argv[2]??'deploy/proof.json','utf8')) as Proof&{poolDemo?:{legacyContracts?:Proof['contracts']}};
const theoryPath='deploy/proof-theories.json';
const theories=existsSync(theoryPath)?JSON.parse(readFileSync(theoryPath,'utf8')) as {
 contracts?:Record<string,{address?:string|null}>;transactions?:Record<string,string>;transactionStates?:Record<string,string>
}:{};
const contractLinks=(contracts:Record<string,{address?:string|null}>)=>Object.fromEntries(Object.entries(contracts).flatMap(([name,c])=>c.address?[[name,{page:explorer('address',c.address),api:explorer('addressApi',c.address)}]]:[]));
const transactionLinks=(transactions:Record<string,string>)=>Object.fromEntries(Object.entries(transactions).map(([name,hash])=>[name,{page:explorer('tx',hash),api:explorer('txApi',hash)}]));
console.log(JSON.stringify({
 contracts:contractLinks(p.contracts),
 legacyContracts:contractLinks(p.poolDemo?.legacyContracts??{}),
 theoryContracts:contractLinks(theories.contracts??{}),
 metadata:Object.fromEntries(p.markets.flatMap(m=>m.spec?.source_revision?[[m.id,wikipediaRevision(m.spec.article,m.spec.source_revision)]]:[])),
 transactions:transactionLinks(p.transactions),
 theoryTransactions:transactionLinks(Object.fromEntries(Object.entries(theories.transactions??{})
  .filter(([name])=>theories.transactionStates?.[name]?.startsWith('FINALIZED_')))),
}));
