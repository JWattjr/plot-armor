import 'server-only';
import fs from 'node:fs';
import path from 'node:path';
import {createClient,decodeLocalnetTransaction} from 'genlayer-js';
import {studionet} from 'genlayer-js/chains';
import {TransactionHashVariant,type TransactionHash} from 'genlayer-js/types';
import type {Proof,Market} from './domain';
import {transactionState} from './domain';
import {parseWire} from './wire';
// The browser reaches this server; upstream RPC gets the required browser UA.
const marker=Symbol.for('plot-armor.rpc-ua');
const state=globalThis as typeof globalThis&{[marker]?:boolean};
if(!state[marker]){const original=globalThis.fetch;globalThis.fetch=async(input,init)=>{const url=typeof input==='string'?input:input instanceof URL?String(input):input.url;if(url==='https://studio.genlayer.com/api'){const headers=new Headers(init?.headers);headers.set('User-Agent','Mozilla/5.0 PlotArmor/1.0');return original(input,{...init,headers})}return original(input,init)};state[marker]=true}
export function theoryProof():Record<string,unknown>{
 const target=path.join(process.cwd(),'deploy/proof-theories.json');
 if(!fs.existsSync(target))return {};
 return parseWire(fs.readFileSync(target,'utf8')) as Record<string,unknown>;
}
export function publicTheoryProof(revealCase?:string,revealEpisode?:string):Record<string,unknown>{
 const manifest=JSON.parse(JSON.stringify(theoryProof())) as Record<string,unknown>;
 const failures=manifest.failedTransactions as Record<string,Record<string,unknown>>|undefined;
 const runs=manifest.caseRuns as Record<string,Record<string,unknown>>|undefined;
 const transactions=manifest.transactions as Record<string,string>|undefined;
 const states=manifest.transactionStates as Record<string,string>|undefined;
 for(const key of ['cases','liveCases']){
  const cases=manifest[key];
  if(!Array.isArray(cases))continue;
  manifest[key]=cases.map((value)=>{
   if(!value||typeof value!=='object')return value;
   const item={...(value as Record<string,unknown>)};
   const id=String(item.id??'');
   const run=runs?.[id];
   const failureLabel=String(run?.failedTransaction??Object.keys(failures??{}).find(label=>label.includes(id))??'');
   const recordedFailure=failures?.[failureLabel];
   const failureHash=String(run?.failedHash??recordedFailure?.hash??'');
   if(run?.pool)item.pool=run.pool;
   if(run?.claims)item.claims=run.claims;
   item.proofLinks=Object.entries(transactions??{}).filter(([label])=>
    (label.endsWith('-'+id)||label.includes('-'+id+'-'))&&states?.[label]?.startsWith('FINALIZED_'))
    .map(([label,hash])=>({label,hash}));
   if(item.status==='FAILED'&&/^0x[\da-f]{64}$/i.test(failureHash)){
    const stage=failureLabel.split('-',1)[0]||'case';
    item.failure={stage,hash:failureHash,result:String(run?.result??recordedFailure?.result??'FINALIZED_ERROR'),reason:String(run?.reason??recordedFailure?.reason??'The scripted case stopped at this finalized write.')};
    if(!(item.proofLinks as unknown[]).length&&states?.[failureLabel]==='FINALIZED_ERROR')
     item.proofLinks=[{label:'Finalized '+stage+' receipt',hash:failureHash}];
   }else if(item.status==='FAILED'&&typeof item.failure==='string'){
    item.failure={stage:'check',reason:item.failure};
   }
   const historical=String(item.label??'').toLowerCase().includes('historical')||String(item.label??'').toLowerCase().includes('replay');
   const terminal=['CONFIRMED','DEBUNKED','VOID','REJECTED'].includes(String(item.status??''));
   const shielded=historical||key==='cases'||terminal;
   if(!shielded)return item;
   if(item.id===revealCase){
    item.spoilerShield=true;
    const keyOf=(episode:unknown)=>{const row=episode as Record<string,unknown>|undefined;return row?`S${row.season}E${row.episode}`:''};
    for(const field of ['timeline'])if(Array.isArray(item[field]))item[field]=(item[field] as Record<string,unknown>[]).map(row=>{
     if(keyOf(row.episode)===revealEpisode)return row;
     const copy={...row};for(const hidden of ['quote','url','revision'])delete copy[hidden];return copy;
    });
    if(item.resolution&&typeof item.resolution==='object'){
     const resolution={...(item.resolution as Record<string,unknown>)};
     if(Array.isArray(resolution.timeline))resolution.timeline=(resolution.timeline as Record<string,unknown>[]).map(row=>{
      if(keyOf(row.episode)===revealEpisode)return row;
      const copy={...row};for(const hidden of ['quote','url','revision'])delete copy[hidden];return copy;
     });
     item.resolution=resolution;
    }
    return item;
   }
   for(const field of ['theory','compiled','timeline','resolution','proofLinks','expected','expectedProposition','expectedStatus','pool','claims','failure','pinnedEvidence'])delete item[field];
   item.spoilerShield=true;
   item.status=item.status==='FAILED'?'FAILED':item.status==='NOT_RUN'&&!item.theoryId?'PROOF PREPARATION':'RECORDED';
   return item;
  });
 }
 // Journal and superseded records can contain evidence a viewer has yet to reveal.
 for(const field of ['caseRuns','supersededDeployments','failedTransactions','receipts','receiptFiles','canary','houndResend'])delete manifest[field];
 return manifest;
}
export function proof():Proof{
 const base=parseWire(fs.readFileSync(path.join(process.cwd(),'deploy/proof.json'),'utf8')) as Proof;
 const contracts={...base.contracts};
 const declared=theoryProof().contracts as Record<string,{address?:string;source?:string;sourceSha256?:string}>|undefined;
 for(const [name,value] of Object.entries(declared??{})){
  if(value?.address&&/^0x[\da-f]{40}$/i.test(value.address))contracts[name]={address:value.address,source:value.source??'',sourceSha256:value.sourceSha256??''};
 }
 return {...base,contracts};
}
const client=createClient({chain:studionet,endpoint:'https://studio.genlayer.com/api'});
let history:number[]=[];
let tail=Promise.resolve();
const cache=new Map<string,{at:number;value:unknown}>();
const inflight=new Map<string,Promise<unknown>>();
async function limited<T>(key:string,fn:()=>Promise<T>,ttl=30000):Promise<T>{
 const old=cache.get(key);if(old&&Date.now()-old.at<ttl)return old.value as T;
 const active=inflight.get(key);if(active)return active as Promise<T>;
 const promise=(async()=>{const previous=tail;let release!:()=>void;tail=new Promise<void>(r=>{release=r});await previous;try{history=history.filter(t=>Date.now()-t<3600000);if(history.length>=440||history.filter(t=>Date.now()-t<60000).length>=24)throw Error('StudioNet read budget reached. Retry later.');history.push(Date.now());const value=await fn();cache.set(key,{at:Date.now(),value});return value}finally{await new Promise(r=>setTimeout(r,2200));release()}})().finally(()=>inflight.delete(key));inflight.set(key,promise);return promise;
}
const methods:Record<string,string[]>={PlotMarkets:['get_market','get_ids'],PlotResolver:['get_resolution'],PlotPools:['get_pool','get_ticket','get_account'],PlotSeasons:['get_predictions','leaderboard'],TheoryBoard:['get_theory','get_ids','get_latest_theory'],TheoryResolver:['get_resolution'],TheoryPools:['get_pool','get_ticket','get_account','get_cap','get_latest_ticket'],TheoristRecord:['get_record','leaderboard']};
export async function read<T>(contract:string,method:string,args:unknown[]=[]):Promise<T>{
 if(!methods[contract]?.includes(method)||args.length>2||args.some(a=>typeof a!=='string'||a.length>200))throw Error('Unsupported read');
 const address=proof().contracts[contract]?.address;if(!address)throw Error('Contract deployment is not recorded yet.');
 return limited(contract+method+JSON.stringify(args),async()=>{const v=await client.readContract({address:address as `0x${string}`,functionName:method,args:args as never[],transactionHashVariant:TransactionHashVariant.LATEST_FINAL});return (typeof v==='string'&&/^[\[{]/.test(v)?parseWire(v):v) as T});
}
export async function market(id:string):Promise<Market>{
 const m=await read<Market>('PlotMarkets','get_market',[id]);
 if(!m.id)throw Error('Market does not exist in finalized state.');
 if(m.accepted){m.resolution=await read('PlotResolver','get_resolution',[id]);m.pool=await read('PlotPools','get_pool',[id])}
 return m;
}
export async function transaction(hash:string){
 if(!/^0x[\da-f]{64}$/i.test(hash))throw Error('Invalid transaction hash');
 return limited('tx:'+hash,async()=>{
  const raw=await client.getTransaction({hash:hash as TransactionHash});if(!raw)return {hash,state:'SUBMITTED',appealDeadline:null,children:[]};
  const r=decodeLocalnetTransaction(raw as never) as unknown as Record<string,unknown>;
  const status=transactionState(r);let appealDeadline:number|null=null;
  if(status==='ACCEPTED'){
   const window=await client.request({method:'sim_getFinalityWindowTime' as never});
   const start=Number(r.timestamp_awaiting_finalization),processing=Number(r.appeal_processing_time??0),failed=Number(r.appeal_failed??0);
   if(r.leader_only===false&&r.appealed!==true&&start>0&&Number(window)>0)appealDeadline=start+processing+Number(window)*0.8**failed;
  }
  return {hash,state:status,appealDeadline,children:r.triggered_transactions??[],error:status==='FINALIZED_ERROR'?'Execution failed. No successful state change is recorded. Inspect the receipt.':null};
 },10000);
}
