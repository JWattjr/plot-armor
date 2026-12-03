import {notFound} from 'next/navigation';
import PlotApp from '@/components/app';
import type {Manifest} from '@/components/fan-theories';
import {proof,publicTheoryProof} from '@/lib/server';
import {publicProof} from '@/lib/domain';

export const dynamic='force-dynamic';

export default async function Page({params,searchParams}:{params:Promise<{route:string}>;searchParams:Promise<{case?:string}>}){
 const [{route},{case:caseId}]=await Promise.all([params,searchParams]);
 if(!['propose','predictions','activity','proof','theories'].includes(route))notFound();
 const p=proof();
 const manifest=publicTheoryProof() as Manifest;
 return <PlotApp route={route==='predictions'?'mine':route} proof={publicProof(p)} theoryManifest={manifest} selectedTheory={caseId}/>;
}
