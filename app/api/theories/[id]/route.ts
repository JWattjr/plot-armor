import {read} from '@/lib/server';

export const dynamic='force-dynamic';

export async function GET(request:Request,{params}:{params:Promise<{id:string}>}){
  const {id}=await params;
  try{
    if(id==='leaderboard'){
      const rows=await read('TheoristRecord','leaderboard');
      return Response.json({leaderboard:rows,readAt:new Date().toISOString(),source:'live finalized'});
    }
    if(!/^theory-\d+$/.test(id))return Response.json({error:'Unknown theory ID.'},{status:400});
    const [theoryValue,resolutionValue,pool]=await Promise.all([
      read('TheoryBoard','get_theory',[id]),
      read('TheoryResolver','get_resolution',[id]),
      read('TheoryPools','get_pool',[id]),
    ]);
    const reveal=new URL(request.url).searchParams.get('reveal')==='yes';
    const episode=new URL(request.url).searchParams.get('episode')??'';
    const theory=theoryValue as Record<string,unknown>;
    if(theory.id!==id)return Response.json({error:'This theory has no finalized record yet.'},{status:404});
    const resolution=resolutionValue as Record<string,unknown>;
    const spec={...(theory.spec as Record<string,unknown>|undefined)};
    const historical=spec.historical_replay===true;
    if(historical&&!reveal){delete theory.text;delete spec.proposition;delete spec.confirmed;delete spec.debunked;}
    const hideEvidence=(rows:unknown)=>Array.isArray(rows)?rows.map((value)=>{
      const row={...(value as Record<string,unknown>)};
      const ep=row.episode as Record<string,unknown>|undefined;
      const key=ep?`S${ep.season}E${ep.episode}`:'';
      if(!reveal||!episode||episode!==key)for(const field of ['quote','url','revision','digest'])delete row[field];
      return row;
    }):rows;
    if(historical)theory.spec=spec;
    resolution.timeline=hideEvidence(resolution.timeline);
    const result={...(resolution.result as Record<string,unknown>|undefined)};
    if(!reveal||!episode)for(const field of ['quote','url','revision','digest'])delete result[field];
    resolution.result=result;
    return Response.json({theory,resolution,pool,readAt:new Date().toISOString(),source:'live finalized'});
  }catch(error){
    return Response.json({error:error instanceof Error?error.message:'Finalized StudioNet read failed.'},{status:503});
  }
}
