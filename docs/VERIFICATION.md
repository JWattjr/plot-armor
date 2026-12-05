# Verification record

## Fan Theories v1 status

**0/9 cases completed (0%).** The run deposited **0/1000 wei** and has **0 wei** reserved.

The app and runner supply explicit Wikipedia article and revision pins. The Board and Resolver normally make one request per participant and verify the full revision digest for consensus. The Resolver judges one matching non-empty summary. A pinned empty summary leaves the episode pending, including after the seven-day evidence window. The linked Pools requires a finalized terminal Resolver result before settlement. Earlier deployments and failed receipts are retained under `supersededDeployments` in the [Proof manifest](../deploy/proof-theories.json).

The original zero-deposit Hound canary failed. StudioNet exhausted 3 recovery cycles. The first run stopped before any other case or deposit. The leader returned successfully. The receipt contains zero recorded votes and no validator stdout. The raw receipt is archived in the [Proof manifest](../deploy/proof-theories.json).

| Contract | StudioNet address (61999) | Finalized deployment |
|---|---|---|
| TheoryBoard | [0xD489D214939e14C81061ED39caF77c911F966479](https://explorer-studio.genlayer.com/address/0xD489D214939e14C81061ED39caF77c911F966479) | [0x7dc19bc84d60da44b329a1f10579c5316b977712c47a5e782a8fe5cec34e579a](https://explorer-studio.genlayer.com/tx/0x7dc19bc84d60da44b329a1f10579c5316b977712c47a5e782a8fe5cec34e579a) |
| TheoryResolver | [0xF5D52b7a154494F713d6Bce381e3E621Aac818a9](https://explorer-studio.genlayer.com/address/0xF5D52b7a154494F713d6Bce381e3E621Aac818a9) | [0x02674255a372aa166dcd5f5c729dea9bfb3456a61f3093102c0ed130bb99fa25](https://explorer-studio.genlayer.com/tx/0x02674255a372aa166dcd5f5c729dea9bfb3456a61f3093102c0ed130bb99fa25) |
| TheoryPools | [0x3DF87B990561C4a0399A49Aca6b84F3DC45c64C9](https://explorer-studio.genlayer.com/address/0x3DF87B990561C4a0399A49Aca6b84F3DC45c64C9) | [0x111c064305ca8a5720cdbd1e15cfdd2fedb8e241be8edba75818434581db0a9c](https://explorer-studio.genlayer.com/tx/0x111c064305ca8a5720cdbd1e15cfdd2fedb8e241be8edba75818434581db0a9c) |
| TheoristRecord | [0x2072BC5976c70d830B270169C5a5CB909391c981](https://explorer-studio.genlayer.com/address/0x2072BC5976c70d830B270169C5a5CB909391c981) | [0xec31adf435c9d3dfb273aa9411f5ef38ade8d088b5d7f11dd8e73f6e029661a5](https://explorer-studio.genlayer.com/tx/0xec31adf435c9d3dfb273aa9411f5ef38ade8d088b5d7f11dd8e73f6e029661a5) |

| Case | Recorded state | Receipt |
|---|---|---|
| The Clegane showdown | FAILED · Finalized MAJORITY_DISAGREE with a fail-closed contract validation error: [EXPECTED] invalid prior evidence schema. No theory state was read back; this case was not retried. | `0x0af882cd8b06d2064b8836b3a08da7c0e16d113802d7c82900256bd885df4f73` (canceled) (CANCELED · NO_MAJORITY · votes unavailable)<br>[0xc4fca09cc26a346c678bd15f65fc6a5463a239612f2d7c01f231bae83d9ae775](https://explorer-studio.genlayer.com/tx/0xc4fca09cc26a346c678bd15f65fc6a5463a239612f2d7c01f231bae83d9ae775) (FINALIZED · MAJORITY_DISAGREE · 2 idle, 3 disagree) |
| Jon Snow’s lineage | NOT_RUN | — |
| Who kills the Night King? | NOT_RUN | — |
| A finale mystery | NOT_RUN | — |
| Prompt-injection test | NOT_RUN | — |
| Arya’s northern future | NOT_RUN | — |
| theorist-record-earliest-believer | NOT_RUN | — |
| My Wonderful Life | NOT_RUN | — |
| Jacob’s holiday visitors | NOT_RUN | — |

The proof manifest lists all transaction hashes, separate receipts for callback and native transfer transactions, and the before/after balance snapshots. VOID and refund remain unproven on StudioNet for this release.

ABC schedules Scrubs S2E10 for 9 December 2026. The current run has no finalized live card. The eligible post-air revision window ends 16 December 2026. [ABC schedule](https://abc.com/news/991c57c5-6bf2-40ee-bcca-62ee975adbaa/category/1138628).

ABC schedules Abbott Elementary S6E8 “Parents” for 9 December 2026. Recorded case status: NOT_RUN. [ABC episode listing](https://www.detpress.com/abc/shows/abbott-elementary/episodes/).

The original PlotPools 2 GEN payout is separate. The Portal was left untouched.

## Checks actually run

### Contract and app checks

Local direct mode passed 113 contract tests, including 63 Fan Theories tests. The Fan Theories suite checked pinned historical fixtures, full digests, one Wikipedia request per healthy compile or resolution attempt, and bounded retries against the same URL. App tests passed 14 cases. TypeScript, ESLint, GenVM lint, and the production build passed. GenVM lint used its cached runner because the release metadata lookup failed DNS. The application’s off-chain pin picker independently returned revision 895769276 at the Hound cutoff.

The original PlotMarkets and PlotResolver date parsing audit found no dependency on the Fan Theories date-template parser. The original market contracts are unchanged.

### Desktop layout

Chrome at 1440×960 passed direct card loads, card-to-card navigation, spoiler reveal, the Scrubs dates, and the separate PlotPools paid proof without a wallet. The check also covered horizontal overflow and browser errors.

### StudioNet and links

The read-only theories verifier matched all four deployed sources, their finalized deployment receipts, the Hound cancellation, the empty Board, and the two official schedules. TheoryPools returned a cap of 1,000 wei with zero deposited and zero reserved. The verifier reported `INCOMPLETE` because the canary stopped the run.

The browser user agent audit passed 124 of 124 URLs. It verified 25 contract URLs, 75 finalized transaction URLs, and 24 other URLs returning HTTP 200. The audit is recorded in `docs/link-audit.json`. The separate native 2 GEN proof remains in the original PlotPools deployment.

## Finality and balance procedure

The Fan Theories runner saves each hash before polling and resumes pending hashes. Each case enters a voting window of at least 30 minutes before its staked episode is adjudicated. The proof manifest records the exact stake and payout balance snapshots that were reached. The original PlotPools 2 GEN rehearsal is recorded separately below.

## Proven payout on submitted PlotPools

The December 4 read-only audit verified the current `PAID` claim, the finalized credited child, and the historical balance table. StudioNet's current response for the claim parent omits its child list. The release-time parent receipt preserves that link, and the current child receipt names the same parent. Today's wallet balance includes later activity and is not the historical payout measurement.

Owner-approved stake and payout: **2 simulated GEN** (2000000000000000000 wei). Market: market-7. Wallet: 0x92bf935cc375dd667bf49733ebfcf722f9b32105. Final claim status: **PAID**.
Pool: [0xcFC2062bFab042e9885f58c44a2B8e2Ce061e792](https://explorer-studio.genlayer.com/address/0xcFC2062bFab042e9885f58c44a2B8e2Ce061e792).
verify_claim updates verified status directly; it emits no callback

| Finalized stage | Wallet (GEN) | PlotPools (GEN) | Wallet (wei) | PlotPools (wei) |
|---|---:|---:|---:|---:|
| before_stake | 2.000000000000000011 | 0 | 2000000000000000011 | 0 |
| after_deposit | 0.000000000000000011 | 2 | 11 | 2000000000000000000 |
| after_settlement | 0.000000000000000011 | 2 | 11 | 2000000000000000000 |
| after_native_credit | 2.000000000000000011 | 0 | 2000000000000000011 | 0 |
| after_verified_paid | 2.000000000000000011 | 0 | 2000000000000000011 | 0 |

Wallet decrease on deposit and increase on native payout are exactly 2 GEN. The submitted pool returns to its initial native balance.

## New finalized receipts

- [submitted-2gen-funding](https://explorer-studio.genlayer.com/tx/0x76a65c0f392ca694050eadb8bc4856fe36db5d4dc310c643058753b0c7c0b487)
- [submitted-2gen-compile](https://explorer-studio.genlayer.com/tx/0x1f5a429779b34019c31419ecfa2eba3db328b48257ceb0ed8d22204684634f1e)
- [submitted-2gen-compile-child-0](https://explorer-studio.genlayer.com/tx/0x04e28f5dca7ae988fd1c33916a76607ce9e45ba5c8ebfb70eb801fc537e2d92f)
- [submitted-2gen-resolve](https://explorer-studio.genlayer.com/tx/0x5f04eb1952bd7c3814fb3df7a7b4959178e51b334eed8eecd2c62c97ba0e63ba)
- [submitted-2gen-resolve-child-0](https://explorer-studio.genlayer.com/tx/0xbc71f009e1d8b5450ea17b0802b9e1d2f0af0d5de6fa919e42495865e24e0d2a)
- [submitted-2gen-prepare](https://explorer-studio.genlayer.com/tx/0xa43439ddce78b2ff2170a9e6b8090b83d0fb287be2499d70905e63f3e4f3bac7)
- [submitted-2gen-deposit](https://explorer-studio.genlayer.com/tx/0xd30e4ab89eaa6d710096c9c509b6e7798462df303954c3666eeb0615117f7dd8)
- [submitted-2gen-settle](https://explorer-studio.genlayer.com/tx/0x489262bdd3fdb0d24b29adc2fbda5aab4c97f6bba610ea20c6c9804157ba00bd)
- [submitted-2gen-settle-child-0](https://explorer-studio.genlayer.com/tx/0x7d6185ed7d551ee7f5241ede4d29650a1db38e164229f3ea9cc40e47d231209b)
- [submitted-2gen-claim](https://explorer-studio.genlayer.com/tx/0xb5452775429a0e1bbe117502d8b0de362a4b784f9c49987458a8318437f62158)
- [submitted-2gen-claim-child-0](https://explorer-studio.genlayer.com/tx/0x744873cb03b361f0300db38d10a40a49cd7d3cc9898fcab34b1c45bd133cc69e)
- [submitted-2gen-verify](https://explorer-studio.genlayer.com/tx/0x1d7a3f40fdecb6428d7db759eacf1a7c12ce68c3e63e964dc12d505d86f3e43f)

## Previous-deployment history

The old 11 wei payout belongs to pool 0xc5f81c02035Baf552bb55b93e3b6D716A0d84F8B, preserved in previousPoolDemos with legacy-prefixed receipts. It is previous-deployment history, not proof of the submitted PlotPools. The earlier full audit's 32-receipt result and the older partial checkpoint are historical verification scopes. The expanded audit verified the new current-pool paid state and all 44 recorded receipts; its output is in docs/proof-verifier-output.txt.

## War market eligibility dates

War S1E4 first became eligible on **25 October 2026 at 01:00 UTC** (02:00 Lagos); S1E5 first became eligible on **1 November 2026 at 01:00 UTC** (02:00 Lagos). These eligibility dates have passed. A read-only StudioNet check on 3 December 2026 returned empty resolver and pool records for both markets; this work did not settle them. They are neither called upcoming nor represented as settled. The earlier `deploy/schedule-sources.json` records the broadcast schedule and UTC conversion. Re-read finalized state before describing either market as settled.

## Browser and release evidence

The existing Plot Armor production UI has prior evidence for the 2 GEN paid market-7 claim and its canonical claim/native-transfer receipts. That proof is separate from the Fan Theories replay status.

Fan Theories case browsing is public. The Spoiler Shield covers historical propositions and quotes, and readers can distinguish recorded evidence from a fresh finalized read. The latest browser check is run with `npm run verify:theory-ui`.

The local production build passed the **1440×960** Chrome click test for public proof access, direct historical and Scrubs loads, spoiler reveal, case switching, the Dec 9 / Dec 16 schedule, and the original PlotPools 2 GEN `PAID` proof. The production click test from the earlier release used Vercel deployment `dpl_6unmofZje6jnt2va3YNv8mJt3r62`.

## Operational limits

StudioNet uses simulated GEN. The case table records the current extent of verified behavior. The Portal draft remains unsubmitted.
