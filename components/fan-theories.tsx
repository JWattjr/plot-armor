'use client';
import {useEffect,useMemo,useState,type FormEvent} from 'react';
import {useRouter} from 'next/navigation';
import {ArrowRight,ArrowUpRight,Clock,Eye,EyeOff,LoaderCircle,RefreshCw,Shield,Trophy,Wallet} from 'lucide-react';
import {explorer} from '@/lib/explorer';
import type {Proof} from '@/lib/domain';

type EpisodeDetails={season:number;episode:number;title:string;air_utc?:number;article?:string;extraction?:string};
type Episode={season?:number;episode?:number|EpisodeDetails;title?:string;live_title?:string;air_utc?:number;article?:string;extraction?:string;revision?:number;url?:string;digest?:string;quote?:string;verdict?:string;reason?:string};
type Entry={label:string;hash:string};
type TheoryCase={id:string;label:string;cardTitle?:string;spoilerShield?:boolean;theory?:string;show:string;expirySeason:number;asOfUtc?:string;episodeTitle?:string;airDate?:string;settlesAfter?:string;summaryDeadline?:string;officialSchedule?:string;status:string;theoryId?:string;compiled?:Record<string,unknown>;failure?:{stage?:string;hash?:string;result?:string;reason?:string};timeline?:Episode[];resolution?:{status?:string;timeline?:Episode[]};pool?:{status?:string;total?:string|number;sides?:(string|number)[];payouts?:Record<string,string|number>;entries?:Record<string,unknown>};claims?:Record<string,{status:string;amount:number|string}>;stakePlan?:{role:string;side:string;sideIndex:number;amountWei:string;episode:number}[];proofLinks?:Entry[];expected?:unknown[];expectedStatus?:string;};
export type Manifest={cases?:TheoryCase[];liveCases?:TheoryCase[];transactions?:Record<string,string>;caseCompletion?:{completed:number;total:number};depositsUsedWei?:string;depositCapWei?:string;leaderboard?:{wallet:string;points:number;correct_theories:number;episodes_called_early:number}[];recordedAt?:string;};
type LiveRead={theory?:Record<string,unknown>;resolution?:Record<string,unknown>;pool?:TheoryCase['pool'];leaderboard?:Manifest['leaderboard'];readAt?:string;error?:string};
type Act=(proof:Proof,contract:string,method:string,args:unknown[],label:string,value?:bigint)=>Promise<{hash:string;account:string}|null>;

async function getJson(url:string){const response=await fetch(url,{cache:'no-store'});const data=await response.json();if(!response.ok)throw Error(data.error??'StudioNet read failed');return data}
const prettyDate=(value:string)=>new Intl.DateTimeFormat('en-GB',{dateStyle:'medium',timeZone:'UTC'}).format(new Date(value+'T00:00:00Z'));

export default function FanTheories({proof,manifest:initial,account,connect,act,busy,selectedId}:{proof:Proof;manifest:Manifest;account:string;connect:()=>void;act:Act;busy:boolean;selectedId?:string}){
 const router=useRouter();
 const [manifest,setManifest]=useState(initial);
 const [selected,setSelected]=useState(selectedId??'hound-cleganebowl');
 const [live,setLive]=useState<Record<string,LiveRead>>({});
 const [leaderboard,setLeaderboard]=useState<Manifest['leaderboard']>(initial.leaderboard);
 const [revealed,setRevealed]=useState<Record<string,boolean>>({});
 const [loading,setLoading]=useState('');
 const [error,setError]=useState('');
 const [theory,setTheory]=useState('');
 const [show,setShow]=useState('');
 const [article,setArticle]=useState('');
 const [expiry,setExpiry]=useState('1');
 const [formMessage,setFormMessage]=useState('');
 const [side,setSide]=useState('0');
 const [amount,setAmount]=useState('100');
 const [ticket,setTicket]=useState('');
 const [ticketMessage,setTicketMessage]=useState('');
 const [lookup,setLookup]=useState('');
 const [found,setFound]=useState<TheoryCase|null>(null);
 const [viewTime,setViewTime]=useState<number|null>(null);
 useEffect(()=>{
  const update=()=>setViewTime(Date.now()/1000);
  const initialTime=window.setTimeout(update,0);
  const timer=window.setInterval(update,30000);
  return()=>{window.clearTimeout(initialTime);window.clearInterval(timer)};
 },[]);
 useEffect(()=>{let gone=false;void getJson('/api/theories').then(data=>{if(!gone&&data.manifest)setManifest(data.manifest)}).catch(e=>{if(!gone)setError(String(e))});return()=>{gone=true}},[]);
 const all=useMemo(()=>[...(manifest.liveCases??[]),...(manifest.cases??[]),...(found?[found]:[])], [manifest,found]);
 const current=all.find(item=>item.id===selected)??all[0];
 const remote=live[selected];
 const theoryId=String(current?.theoryId??remote?.theory?.id??'');
 const recordedTimeline=(current?.timeline??current?.resolution?.timeline??[]) as Episode[];
 const liveTimeline=(remote?.resolution?.timeline??[]) as Episode[];
 const timeline=recordedTimeline.length?recordedTimeline:liveTimeline;
 const liveStatus=String(remote?.resolution?.status??remote?.theory?.status??current?.status??'NOT_RUN');
 const pool=remote?.pool??current?.pool;
 const sides=pool?.sides??[0,0];
 const recordedProof=current?.proofLinks??[];
 const isHistorical=current?.label?.toLowerCase().includes('historical')||current?.label?.toLowerCase().includes('replay');
 const proposition=String(current?.compiled?.proposition??current?.theory??remote?.theory?.reason??'');
 const isShieldedCase=isHistorical||current?.spoilerShield===true;
 const shielded=isShieldedCase&&!revealed[current?.id??''];
 const isLiveCase=current?.label?.toLowerCase().includes('live');
 const cap=Number(manifest.depositCapWei??1000);
 const used=Number(manifest.depositsUsedWei??0);
 const capLeft=Math.max(0,cap-used);
 const boardDeployed=Boolean(proof.contracts.TheoryBoard?.address);
 const boardReady=['TheoryBoard','TheoryResolver','TheoryPools','TheoristRecord'].every(name=>Boolean(proof.contracts[name]?.address));
 const nextEpisode=(current?.compiled?.episodes as EpisodeDetails[]|undefined)?.[Number(remote?.resolution?.index??0)];
 const canResolve=Boolean(isLiveCase&&theoryId&&nextEpisode?.air_utc&&nextEpisode.article&&viewTime!==null&&
  viewTime>nextEpisode.air_utc&&['ACTIVE','WAITING'].includes(liveStatus));
 const beforeCutoff=Boolean(nextEpisode?.air_utc&&viewTime!==null&&viewTime<nextEpisode.air_utc-3600);
 const canStake=isLiveCase&&theoryId&&liveStatus==='ACTIVE'&&beforeCutoff&&capLeft>0;

 const select=(id:string)=>{setManifest(initial);setSelected(id);setRevealed({});setError('');setTicket('');setTicketMessage('');if(id!==found?.id)router.push('/theories?case='+encodeURIComponent(id))};
 const revealCase=async(item:TheoryCase)=>{setLoading('reveal:'+item.id);setError('');try{const data=await getJson('/api/theories?case='+encodeURIComponent(item.id)+'&reveal=yes');setManifest(data.manifest);setRevealed(rows=>({...rows,[item.id]:true}));}catch(e){setError(e instanceof Error?e.message:String(e))}finally{setLoading('')}};
 const revealQuote=async(item:TheoryCase,episode:string)=>{setLoading('quote:'+item.id+':'+episode);setError('');try{if(recordedTimeline.length||!item.theoryId){const data=await getJson('/api/theories?case='+encodeURIComponent(item.id)+'&reveal=yes&episode='+encodeURIComponent(episode));setManifest(data.manifest);}else{const data=await getJson('/api/theories/'+encodeURIComponent(item.theoryId)+'?reveal=yes&episode='+encodeURIComponent(episode));setLive(rows=>({...rows,[item.id]:data}));}setRevealed(rows=>({...rows,[item.id+':'+episode]:true}));}catch(e){setError(e instanceof Error?e.message:String(e))}finally{setLoading('')}};
 const refresh=async(item=current)=>{
  if(!item)return;
  const id=String(item.theoryId??'');
  if(!/^theory-\d+$/.test(id)){setError('No finalized on-chain theory ID is recorded for this card yet.');return}
  setLoading(item.id);setError('');
  try{
   const data=await getJson('/api/theories/'+encodeURIComponent(id)+'?reveal='+(revealed[item.id]?'yes':'no'));
   setLive(rows=>({...rows,[item.id]:data}));
  }catch(e){setError(e instanceof Error?e.message:String(e))}finally{setLoading('')}
 };
 const refreshLeaderboard=async()=>{
  setLoading('leaderboard');setError('');
  try{const data=await getJson('/api/theories/leaderboard');setLeaderboard(data.leaderboard);}
  catch(e){setError(e instanceof Error?e.message:String(e))}finally{setLoading('')}
 };
 const submitTheory=async(e:FormEvent)=>{
  e.preventDefault();setFormMessage('');setError('');
  if(!boardReady){setFormMessage('TheoryBoard is not deployed on StudioNet yet.');return}
  if(!account){connect();setFormMessage('Connect a StudioNet wallet to submit. Browsing stays public.');return}
  setLoading('compile');
  try{
   const pin=await getJson('/api/theories/revision?'+new URLSearchParams({article:article.trim()}));
   setFormMessage(`Using ${pin.article}, revision ${pin.revision}.`);
   const result=await act(proof,'TheoryBoard','compile_from_article',
    [theory.trim(),show.trim(),Number(expiry),pin.article,pin.revision],'Compile fan theory');
   if(result){setFormMessage(`Revision ${pin.revision} submitted. Check Activity for finality.`);setTheory('');}
  }catch(e){setFormMessage(e instanceof Error?e.message:String(e));}
  finally{setLoading('');}
 };
 const resolveEpisode=async()=>{
  if(!canResolve||!account||!nextEpisode?.air_utc||!nextEpisode.article)return;
  setError('');setLoading('episode');
  try{
   const cutoff=Math.min(Math.floor(Date.now()/1000),nextEpisode.air_utc+7*86400);
   const pin=await getJson('/api/theories/revision?'+new URLSearchParams({article:nextEpisode.article,cutoff:String(cutoff)}));
   if(pin.article!==nextEpisode.article||Date.parse(pin.timestamp)/1000<=nextEpisode.air_utc){
    throw Error('A matching post-air Wikipedia revision is still pending.');
   }
   const result=await act(proof,'TheoryResolver','resolve_episode',[theoryId,pin.revision],`Judge episode using revision ${pin.revision}`);
   if(result)await refresh();
  }catch(e){setError(e instanceof Error?e.message:String(e));}
  finally{setLoading('');}
 };
 const readValue=async(contract:string,method:string,args:unknown[])=>{
  const data=await getJson('/api/read?'+new URLSearchParams({contract,method,args:JSON.stringify(args)}));
  return data.value;
 };
 const loadCompiled=async(mine=false)=>{
  setFormMessage('');
  try{
   const id=mine&&account?String(await readValue('TheoryBoard','get_latest_theory',[account])):lookup.trim();
   if(!/^theory-\d+$/.test(id))throw Error('Enter a finalized theory ID from Activity.');
   const data=await getJson('/api/theories/'+encodeURIComponent(id));
   const spec=data.theory.spec as Record<string,unknown>|null;
   if(spec?.historical_replay)throw Error('Open historical cases from the recorded shelf.');
   const existing=(manifest.liveCases??[]).find(item=>item.theoryId===id);
   if(existing){select(existing.id);return}
   const episode=(spec?.episodes as EpisodeDetails[]|undefined)?.[Number(data.resolution?.index??0)];
   const air=episode?.air_utc;
   const date=(stamp:number)=>new Date(stamp*1000).toISOString().slice(0,10);
   setFound({id,label:'Live theory',theoryId:id,show:String(spec?.show??'Compiled theory'),
    expirySeason:Number(spec?.expiry_season??0),status:String(data.theory.status),compiled:spec??undefined,
    airDate:air?date(air):undefined,summaryDeadline:air?date(air+7*86400):undefined,
    theory:String(data.theory.text??'')});
   setLive(rows=>({...rows,[id]:data}));
   setSelected(id);
   setTicket('');
   setTicketMessage('');
  }catch(e){setFormMessage(e instanceof Error?e.message:String(e))}
 };
 const prepareStake=async()=>{
  if(!current||!theoryId||!account){connect();setTicketMessage('Connect a wallet before staking.');return}
  if(!/^\d+$/.test(amount)||BigInt(amount)<=0n||BigInt(amount)>BigInt(capLeft)){setTicketMessage(`Enter a positive amount within the ${capLeft}-wei remaining demo cap.`);return}
  setError('');setTicketMessage('');
  const result=await act(proof,'TheoryPools','prepare_stake',[theoryId,Number(side),BigInt(amount)],'Prepare theory stake');
  if(result)setTicketMessage('Ticket preparation submitted. Read the finalized ticket after it appears in Activity.');
 };
 const loadTicket=async()=>{
  if(!account){connect();return}
  try{const latest=await readValue('TheoryPools','get_latest_ticket',[account]);if(!latest)throw Error('No finalized ticket is recorded for this wallet yet.');setTicket(String(latest));const data=await readValue('TheoryPools','get_ticket',[String(latest)]);setTicketMessage(`${data.amount} wei · ${data.side===0?'BELIEVE':'DOUBT'} · expires ${new Date(Number(data.expires)*1000).toLocaleString()}`)}catch(e){setTicketMessage(e instanceof Error?e.message:String(e))}
 };
 const deposit=async()=>{
  if(!current||!account)return;
  try{const data=await readValue('TheoryPools','get_ticket',[ticket]);if(!data||data.theory!==theoryId||data.wallet!==account.toLowerCase()||String(data.amount)!==amount||data.used||Date.now()/1000>=Number(data.expires))throw Error('Ticket does not match this theory, wallet, amount, or expiry.');
   await act(proof,'TheoryPools','deposit',[ticket],'Deposit theory stake',BigInt(amount));
  }catch(e){setTicketMessage(e instanceof Error?e.message:String(e))}
 };

 return <section className="fan-theories" aria-label="Fan theories">
  <div className="page-heading"><div><h1>Fan theories.</h1></div><span className="recorded">STUDIONET · 61999</span></div>
  <p className="theory-intro">A theory can survive episode after episode. Validators read a frozen Wikipedia revision, then the receipts tell you when the plot finally answers.</p>
  {boardReady&&manifest.caseCompletion?.completed===0&&<p><strong>Contracts deployed, live judgments not proven.</strong></p>}
  {manifest.caseCompletion&&<p className="muted small">{manifest.caseCompletion.completed} of {manifest.caseCompletion.total} milestone proof cases complete.</p>}
  {error&&<div role="alert" className="error"><span>{error}</span><button aria-label="Dismiss error" onClick={()=>setError('')}>×</button></div>}
  <div className="theory-workbench">
   <aside className="theory-shelf"><h2>On the shelf</h2><p className="muted small">Recorded replays beside the next live watch.</p>
    {all.map(item=><button type="button" className={`theory-index ${selected===item.id?'chosen':''}`} key={item.id} onClick={()=>select(item.id)}>
      <span className="theory-index-meta">{item.label.toUpperCase()} · {item.show}</span><strong>{item.cardTitle??item.episodeTitle??item.theory??item.show}</strong><span className="theory-index-status">{item.status==='FAILED'?'Case failed':item.theoryId?item.status:'Proof preparation'} <ArrowRight size={14}/></span>
     </button>)}
    {!all.length&&<p className="empty compact">Recorded theories will appear after their receipts are saved.</p>}
   </aside>
   <div className="theory-stage">
    {current?<article className="theory-card">
      <div className="theory-card-head"><div><p className="eyebrow">{current.label} <span>{current.show}{current.expirySeason>0?' · Expiry season '+current.expirySeason:''}</span></p><h2>{current.episodeTitle??current.show}</h2></div><span className={'status '+(liveStatus==='NOT_RUN'?'':'')}>{liveStatus.replaceAll('_',' ')}</span></div>
      {liveStatus==='REJECTED'&&typeof remote?.theory?.reason==='string'&&<p role="status">{remote.theory.reason}</p>}
      {current.status==='FAILED'&&<div className="error theory-failure" role="status"><strong>{current.theoryId?'Replay stopped before completion':'Compile failed before theory creation'}</strong>{current.failure?.reason&&<p>{current.failure.result?current.failure.result+' · ':''}{current.failure.reason}</p>}{current.failure?.hash&&!recordedProof.length&&<p className="hash">{current.failure.hash}</p>}</div>}
      {shielded?<div className="theory-shield"><Shield size={23}/><div><strong>Past the credits.</strong><span>The theory and its evidence may reveal a completed plot.</span></div><button className="secondary" disabled={loading==='reveal:'+current.id} onClick={()=>void revealCase(current)}>{loading==='reveal:'+current.id?<LoaderCircle className="spin" size={15}/>:<>Reveal <Eye size={15}/></>}</button></div>:<div className="theory-proposition"><span>{current.compiled?'FROZEN PROPOSITION':'SUBMITTED THEORY'}</span><p>{proposition}</p>{isShieldedCase&&<button className="text-button" onClick={()=>setRevealed(rows=>({...rows,[current.id]:false}))}>Restore spoiler shield <EyeOff size={14}/></button>}</div>}

      <div className="theory-pools" aria-label="BELIEVE and DOUBT totals">
       <div><span>BELIEVE</span><strong>{sides[0]??0} wei</strong></div><div><span>DOUBT</span><strong>{sides[1]??0} wei</strong></div><p>{pool?.status?`Pool ${pool.status.toLowerCase().replaceAll('_',' ')}`:current.status==='FAILED'&&!current.theoryId?'No pool was created because compilation failed.':'Pool opens when the first ticket is prepared.'} · Demo deposit cap {used}/{cap} wei</p>
      </div>

      <section className="theory-timeline"><div className="section-heading"><div><h3>Episode by episode</h3><p className="muted small">NOT_ADDRESSED keeps the theory alive. A verdict ends the pool.</p></div><button className="text-button" disabled={loading===current.id} onClick={()=>void refresh()}>{loading===current.id?<LoaderCircle className="spin" size={15}/>:<RefreshCw size={14}/>} Refresh finalized state</button></div>
       {timeline.length?<ol>{timeline.map((item,index)=>{
         const frozen=item.episode&&typeof item.episode==='object'?item.episode:undefined;
         const season=frozen?.season??item.season;
         const number=frozen?.episode??(typeof item.episode==='number'?item.episode:undefined);
         const title=item.live_title||frozen?.title||item.title||'Episode';
         const episode=season&&number?`S${season}E${number}`:'Episode '+(index+1);
         const quoteKey=`${current.id}:${episode}`;
         const revision=item.revision;
         return <li key={quoteKey}><div className="timeline-mark"/><div className="timeline-copy"><div className="timeline-title"><strong>{episode} · {title}</strong><span className="status">{item.verdict??'RECORDED'}</span></div>
          {isShieldedCase&&!revealed[quoteKey]?<button className="spoiler-quote" disabled={loading==='quote:'+current.id+':'+episode} onClick={()=>void revealQuote(current,episode)}>{loading==='quote:'+current.id+':'+episode?<LoaderCircle className="spin" size={14}/>:<Shield size={14}/>} Reveal episode quote</button>:item.quote?<blockquote>“{item.quote}”</blockquote>:null}
          {item.url&&(!isShieldedCase||revealed[quoteKey])&&<a className="source-link" href={item.url} target="_blank" rel="noreferrer">Wikipedia · revision {revision??'source'} <ArrowUpRight size={13}/></a>}
          {item.reason&&<p className="muted small">{item.reason}</p>}
         </div></li>
       })}</ol>:<div className="timeline-empty"><Clock size={17}/><p>{isLiveCase
        ? `Scheduled for ${current.airDate?prettyDate(current.airDate):'a future broadcast'}. ${current.theoryId?'Judgment requires a matching summary revision after airing':'No finalized live card is recorded'}. ${current.summaryDeadline?`Evidence window ends ${prettyDate(current.summaryDeadline)}.`:''}`
        : current.status==='FAILED'?'The replay stopped before recording an episode result.':'No finalized episode result is recorded yet.'}</p></div>}
       {canResolve&&account&&<button className="secondary" disabled={busy||loading==='episode'} onClick={()=>void resolveEpisode()}>Judge next episode</button>}
       {remote?.readAt&&<p className="micro">LIVE FINALIZED READ · {new Date(remote.readAt).toLocaleString()}</p>}
      </section>
      {current.claims&&Object.values(current.claims).some(claim=>claim.status==='PAID')&&<section className="theory-receipts"><h3>Verified native claims</h3>{Object.entries(current.claims).filter(([,claim])=>claim.status==='PAID').map(([role,claim])=><p key={role}>{claim.amount} wei · PAID</p>)}</section>}

      {isLiveCase&&current.officialSchedule&&<p className="schedule-source">Official schedule: <a href={current.officialSchedule} target="_blank" rel="noreferrer">ABC lists “{current.episodeTitle}” on {prettyDate(current.airDate??'2026-12-09')} <ArrowUpRight size={13}/></a></p>}
      {canStake&&<section className="theory-stake"><h3>Make your call</h3><p className="muted small">One ticket per wallet per episode. A wager is capped by the remaining {capLeft}-wei authorized demo pool.</p>
       <div className="stake-side" role="group" aria-label="Choose BELIEVE or DOUBT"><button className={side==='0'?'selected':''} onClick={()=>setSide('0')}>BELIEVE</button><button className={side==='1'?'selected':''} onClick={()=>setSide('1')}>DOUBT</button></div>
       <label>Stake in wei<input inputMode="numeric" value={amount} onChange={e=>setAmount(e.target.value)} aria-label="Theory stake in wei"/></label>
       <div className="theory-stake-actions"><button className="secondary" disabled={busy||!account} onClick={()=>void prepareStake()}>Prepare ticket</button><button className="text-button" onClick={()=>void loadTicket()}>Read latest ticket</button></div>
       {ticket&&<><p className="micro">Finalized ticket {ticket} · {ticketMessage}</p><button className="primary" disabled={busy} onClick={()=>void deposit()}>Deposit {amount} wei</button></>}
       {ticketMessage&&!ticket&&<p className="micro">{ticketMessage}</p>}
      </section>}
      {isLiveCase&&!canStake&&<section className="theory-stake-closed"><Clock size={17}/><p>{liveStatus==='ACTIVE'?'Stakes are closed for this episode or the demo cap is reached.':`New deposits open after compilation is finalized. Live entry cutoff is one hour before broadcast.`}</p>{!account&&<button className="secondary" onClick={connect}>Connect wallet <Wallet size={14}/></button>}</section>}

      {recordedProof.length>0&&<section className="theory-receipts"><h3>Recorded receipts</h3>{recordedProof.map(item=><a key={item.hash} href={explorer('tx',item.hash)} target="_blank" rel="noreferrer"><span>{item.label}</span><span>{item.hash.slice(0,10)}…{item.hash.slice(-6)} <ArrowUpRight size={14}/></span></a>)}</section>}
      {remote?.error&&<p role="alert" className="muted">The recorded proof is still available. This live finalized read could not be refreshed: {remote.error}</p>}
    </article>:<div className="empty"><Shield size={38}/><h2>No theories in the reel.</h2><p>The first compiled theory will appear here.</p></div>}
   </div>
  </div>

  <section className="theory-compile">
   <div><h2>Pitch the next theory.</h2><p className="muted">Validators will decide whether it is falsifiable, then freeze its criteria and episode range. No stake is sent when you compile.</p></div>
   <form onSubmit={submitTheory}>
    <label>Your theory<textarea required minLength={8} maxLength={700} value={theory} onChange={e=>setTheory(e.target.value)} placeholder="e.g. The missing character returns before the season finale."/></label>
    <div className="form-row"><label>Show<input required maxLength={120} value={show} onChange={e=>setShow(e.target.value)} placeholder="Game of Thrones"/></label><label>Expiry season<input required type="number" min="1" max="100" value={expiry} onChange={e=>setExpiry(e.target.value)}/></label></div>
    <label>Wikipedia article title<input required minLength={2} maxLength={180} value={article} onChange={e=>setArticle(e.target.value)} placeholder="Game of Thrones season 6"/></label>
    <button className="primary" type="submit" disabled={busy||!boardReady||loading==='compile'}>{busy?'Waiting for StudioNet…':loading==='compile'?'Checking Wikipedia…':boardReady?'Compile theory':boardDeployed?'Compile paused':'Compile after deployment'} <ArrowRight size={16}/></button>
    {formMessage&&<p role="status" className="micro">{formMessage}</p>}
    {!boardDeployed&&<p className="micro">TheoryBoard deployment is not recorded yet. Browsing recorded theories and evidence never needs a wallet.</p>}
    {boardReady&&!account&&<p className="micro">Connect a wallet to submit. Browsing recorded theories and evidence never needs a wallet.</p>}
   </form>
   <div><h3>Read a finalized theory</h3><label>Theory ID<input value={lookup} onChange={e=>setLookup(e.target.value)} placeholder="theory-1"/></label>
    <button className="secondary" type="button" disabled={!boardReady||!/^theory-\d+$/.test(lookup.trim())} onClick={()=>void loadCompiled()}>Read by ID</button>
    {account&&<button className="text-button" type="button" onClick={()=>void loadCompiled(true)}>Read my latest theory</button>}
   </div>
  </section>

  <section className="theory-leaderboard"><div className="section-heading"><div><h2><Trophy size={21}/> Called it first</h2><p className="muted small">Finalized correct entries earn 100 points plus one point for each episode the stake came before resolution.</p></div><button className="secondary" disabled={loading==='leaderboard'} onClick={()=>void refreshLeaderboard()}>{loading==='leaderboard'?<LoaderCircle className="spin" size={15}/>:<RefreshCw size={14}/>} Read finalized standings</button></div>
   {leaderboard?.length?<table><thead><tr><th>Viewer</th><th>Points</th><th>Correct theories</th><th>Episodes called early</th></tr></thead><tbody>{leaderboard.map(row=><tr key={row.wallet}><td>{row.wallet.slice(0,8)}…{row.wallet.slice(-6)}</td><td>{row.points}</td><td>{row.correct_theories}</td><td>{row.episodes_called_early}</td></tr>)}</tbody></table>:<p className="empty compact">The leaderboard updates after a theory and its pool both finalize.</p>}
  </section>
 </section>
}
