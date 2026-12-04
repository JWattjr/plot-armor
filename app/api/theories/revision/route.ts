export const dynamic = 'force-dynamic';

type WikipediaPage = {
  ns: number;
  title: string;
  revisions?: {revid: number; timestamp: string}[];
};

export async function GET(request: Request) {
  const params = new URL(request.url).searchParams;
  const article = params.get('article')?.trim() ?? '';
  const latest = Date.now();
  const cutoff = params.has('cutoff') ? Number(params.get('cutoff')) * 1000 : latest;
  if (article.length < 2 || article.length > 180 || article.includes('|') ||
      !Number.isSafeInteger(cutoff) || cutoff <= 0 || cutoff > latest) {
    return Response.json({error: 'Enter one English Wikipedia article and a valid cutoff.'}, {status: 400});
  }
  const query = new URLSearchParams({action: 'query', prop: 'revisions', titles: article,
    redirects: '1', rvprop: 'ids|timestamp', rvdir: 'older', rvlimit: '1',
    rvstart: new Date(cutoff).toISOString(), format: 'json', formatversion: '2'});
  try {
    const response = await fetch('https://en.wikipedia.org/w/api.php?' + query, {
      headers: {'User-Agent': 'Mozilla/5.0 PlotArmor/1.0 (episode prediction research)'},
      signal: AbortSignal.timeout(8000), cache: 'no-store',
    });
    if (!response.ok) throw new Error('Wikipedia returned HTTP ' + response.status);
    const data: {query?: {pages?: WikipediaPage[]}; error?: unknown} = await response.json();
    if (data.error) throw new Error('Wikipedia revision lookup failed');
    const pages = data.query?.pages ?? [];
    const page = pages[0];
    const revision = page?.revisions?.[0];
    if (pages.length !== 1 || page.ns !== 0 || !revision || !Number.isSafeInteger(revision.revid) ||
        revision.revid <= 0 || !Number.isFinite(Date.parse(revision.timestamp)) || Date.parse(revision.timestamp) > cutoff) {
      return Response.json({error: 'Wikipedia has no eligible revision for that article and cutoff.'}, {status: 404});
    }
    return Response.json({article: page.title, revision: revision.revid, timestamp: revision.timestamp});
  } catch {
    return Response.json({error: 'Wikipedia revision lookup is unavailable. Try again before signing.'}, {status: 502});
  }
}
