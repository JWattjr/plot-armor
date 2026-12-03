# Plot Armor

Bet on your favourite shows. GenLayer validators read the episode and settle it — spoiler-free.

**Deployed StudioNet demonstration.** See [deploy/proof.json](deploy/proof.json) and [docs/VERIFICATION.md](docs/VERIFICATION.md) for finalized outcomes, verified receipts and testing limits. Never interpret a successful HTTP response or ACCEPTED transaction as a successful settlement.

## Architecture

```mermaid
flowchart LR
    U[Viewer question] --> M[PlotMarkets]
    W[Wikipedia metadata] --> C{Compile judgment}
    M --> C --> F[Frozen hashed specification]
    F --> P[PlotPools: integer GEN accounting]
    F --> S[PlotSeasons: free points and streaks]
    F --> R[PlotResolver]
    A[Wikipedia revisions API] --> E[Code selects earliest eligible revision]
    E --> X[Code extracts episode summary]
    X --> J{Resolution judgment}
    R --> J
    J --> V[Finalized outcome or VOID]
    V --> P
    V --> S
    P --> N[Pull claim and native credit verification]
    T[Fan theory] --> B[TheoryBoard: compile and freeze]
    B --> H[Frozen proposition and episode range]
    H --> Q[TheoryResolver: one dated summary per transaction]
    Q --> R[CONFIRMED / DEBUNKED / NOT_ADDRESSED / VOID]
    R --> P2[TheoryPools: BELIEVE / DOUBT]
    R --> L[TheoristRecord: finalized called-it-first points]
    P2 --> R2[Verified native pull claim or full refund]
```

There are exactly two model judgments: compiling one question and resolving one episode proposition. The pool and leaderboard use no LLM. Each state-changing result becomes usable through a self callback emitted on finality. Compilation exposes only metadata and a code-verified summary path, never plot bodies. Code selects the latest metadata revision at or before proposal time and fetches its permanent oldid. Validators repeat that selection, enforce frozen schema/deadlines, and verify the candidate against their own metadata. Only the resolver receives plot text. Resolver validators independently select/fetch/extract, compare the summary digest and chosen option, and check the leader's verbatim quote.

Fan Theories adds four contracts without replacing the original market flow. `TheoryBoard` freezes only the dated schedule and rejects theories already resolved by a summary that existed at compile time. `TheoryResolver` matches one post-air row by season and episode, checks title and air-date agreement, and judges only a non-empty `ShortSummary`. An empty summary leaves the episode pending without a model call or `NOT_ADDRESSED` result; no summary by air date plus seven days makes the theory `VOID` with refunds. Validators must agree on the evidence digest and verdict, and the leader's quote must appear in each validator's own summary. `TheoryPools` accounts for BELIEVE/DOUBT stakes and claims deterministically, with a 1,000-wei cumulative demo cap. `TheoristRecord` reads only finalized results and awards earlier correct entries more points. Historical cards are removed from the initial page payload until explicitly revealed.

## Run locally

Use Node 24 and Python 3.14 with the pinned dependencies:

```sh
npm ci
python -m pip install -r requirements.txt
npm run dev
```

Browse port 3134. No environment secrets are needed to browse. Existing Plot Armor wallet signing uses an EIP-1193 wallet connected to StudioNet, chain 61999. The Fan Theories release runner reads two dedicated test account keys from ignored `.env`; see `.env.example`. Never publish either secret file.

```sh
npm run lint:contract
npm run test:contract
npm run typecheck
npm run lint
npm test
npm run build
```

For the separate Fan Theories milestone, `python scripts/theories.py preflight` only reads balances and estimates fees. `python scripts/theories.py all` deploys the four linked contracts, runs each historical compile once, and attempts the scheduled live compile without resolving it early. Hashes persist before polling; an interrupted poll resumes the same hash. A finalized failed case is locked and never resubmitted; independent cases continue. Deposits are cumulatively capped at 1,000 wei. `npm run verify:theories` is read-only, and `npm run submission:milestone` regenerates the milestone JSON and prints field lengths. The Portal is never submitted by code.

Direct mode supports one contract per process: the test script runs each contract test file in a fresh pytest process and stubs `gl.get_contract_at`. It does not emulate multi-validator consensus; real receipts are required in addition.

## Resumable release

```sh
python scripts/probe.py
npm run release -- deploy
npm run release -- seed
npm run release -- live
npm run settle
npm run release -- record
npm run verify:proof
```

Hashes persist before polling, and receipt polling uses ten-second intervals. Rerun a stage after interruption; do not blindly send another transaction. `settle` only tries eligible unresolved markets. It does not invent an outcome or send deposits. The first rehearsal compile failed with MAJORITY_DISAGREE; the previous release remains recorded separately in proof history. The repaired compile validator checks a candidate against independent evidence rather than requiring different LLMs to invent identical free-text specs. The final compiler requests ISO timestamps and converts them to Unix seconds in Python; Wikipedia requests use the same explicit browser user agent proven by the access probe.

The submitted PlotPools has an owner-approved **2 GEN** stake, settled payout and verified PAID native claim on historical market-7. Exact wallet and pool balances are recorded in `deploy/proof.json`. `npm run verify` checks the current paid state, receipts, native credit, balance reconciliation and documentation links. The old 11 wei payout is previous-deployment history; it is not used as proof of the submitted pool.

## Pool accounting

Prepare a zero-value stake ticket, wait for finality, then deposit its exact amount before expiry. Invalid well-formed deposits create wallet refund credits. A finalized failed payable call that credited value can be recovered using its immutable protocol receipt. Code distributes the entire parimutuel pot with cumulative integer allocation, including remainder wei. VOID, empty winning sides and unresolved deadlines refund stakes. Claims emit a separate native transfer on finality. A pending claim cannot be repeated; only an explicitly failed native credit permits a retry. Unknown or delayed receipts never authorize a duplicate transfer.

## Spoiler shield

The initial server payload removes outcomes, evidence quotes, revision URLs, wallet payouts and historical propositions that could themselves disclose a winner. A viewer must explicitly reveal a market to fetch its recorded outcome. CSS blurs neutral placeholder shapes; it does not merely hide readable spoiler text. Market refresh controls label live finalized reads separately from recorded proof. My predictions preserve the shield before personal scoring is revealed.

## Limitations

* Only English Wikipedia episode Plot/Synopsis sections or exact Episode list rows are supported. An empty summary stays pending without a judgment until the frozen air date plus seven days, then refunds.
* The earliest eligible revision is selected by code in ascending API order, five revisions per attempt. A cursor advances only after all previous candidates lack a usable summary. Once selected, a revision stays frozen, including when UNCLEAR.
* Wikipedia facts, schedule changes, delayed summaries, vandalism and model disagreement can prevent settlement. No administrator may choose a winner.
* Historical rehearsals are labeled, owner-only for GEN stakes, and excluded from competitive points. Fan Theories demo entries have a 30-minute rehearsal window; this exception never applies to live forecasts.
* Scrubs S2E10 “My Wonderful Life” is scheduled for 9 December 2026. It remains pending until a matching non-empty post-air summary appears; otherwise it becomes VOID with refunds by 16 December 2026.
* Browser writes use `genlayer-js==2.0.0`; Python scripts use `genlayer-py==0.18.0`. Both estimate StudioNet fees and set `feeValue` to ten times the estimate.
* Native credits are asynchronous. Verification can remain pending if the protocol RPC is unavailable; funds are never claimed twice based on a timeout alone.
* Server read limits are per process, with caching and queued requests. They are a convenience throttle, not a distributed rate-limit guarantee across Vercel instances.
* The 3 December 2026 Fan Theories replay finalized seven compile failures (six historical and one live); no theory, pool entry, or live Scrubs card was created. The separate submitted PlotPools 2 GEN claim is proven. Fan Theories cases remain incomplete.
* The project is a StudioNet demonstration with simulated GEN, not a real-money service.

## Submission

[Portal fields](docs/submission/portal-fields.json) are a draft for the owner. The project never submits them. All explorer URLs come from `lib/explorer.ts`; the read-only verifier checks the explorer API's real CONTRACT and transaction records with a browser user agent.

See [the market tutorial](docs/TUTORIAL.md), [Fan Theories tutorial](docs/TUTORIAL-THEORIES.md), [one-minute demo](docs/DEMO.md), and [verification report](docs/VERIFICATION.md).
