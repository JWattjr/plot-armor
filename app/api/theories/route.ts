import {publicTheoryProof} from '@/lib/server';

export const dynamic='force-dynamic';

export async function GET(request:Request){
  const url=new URL(request.url);
  const caseId=url.searchParams.get('case')??undefined;
  const reveal=url.searchParams.get('reveal')==='yes';
  const episode=url.searchParams.get('episode')??undefined;
  return Response.json({manifest:publicTheoryProof(reveal?caseId:undefined,reveal?episode:undefined),readAt:null,source:'recorded proof'});
}
