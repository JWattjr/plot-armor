# Plot Armor release report

Website: [Plot Armor](https://plot-armor-beta.vercel.app). Repository: [JWattjr/plot-armor](https://github.com/JWattjr/plot-armor).
Contract source commit: bcc54890e5bdedc6274245aacc935f7114012089. Recorded market snapshot: 2026-10-19T15:25:36.345732+00:00.

## Fan Theories v1 milestone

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

## Submitted contracts

- [PlotMarkets](https://explorer-studio.genlayer.com/address/0xAE26C101532f706265FFc56dbD1C411062E66628) — 0xAE26C101532f706265FFc56dbD1C411062E66628
- [PlotResolver](https://explorer-studio.genlayer.com/address/0x311413A6c4f6534Dfb843E44dBf594d37ecdAf1c) — 0x311413A6c4f6534Dfb843E44dBf594d37ecdAf1c
- [PlotPools](https://explorer-studio.genlayer.com/address/0xcFC2062bFab042e9885f58c44a2B8e2Ce061e792) — 0xcFC2062bFab042e9885f58c44a2B8e2Ce061e792
- [PlotSeasons](https://explorer-studio.genlayer.com/address/0x970E83e7CeFC869FAF3e73D2E2EA28F76A26FfFB) — 0x970E83e7CeFC869FAF3e73D2E2EA28F76A26FfFB

## Markets

- market-1: War (TV series), S1 E4, Sing. Live forecast. Eligibility date passed; settlement was not requested by this update and is not claimed.
  First eligible: 2026-10-25T01:00:00.000Z; refund deadline: 2026-11-06T01:00:00.000Z. A read-only StudioNet check on 2026-12-03 returned empty resolver and pool records.
  Compiler metadata: [revision 1380962466](https://en.wikipedia.org/w/index.php?title=War%20(TV%20series)&oldid=1380962466&action=raw).
- market-2: War (TV series), S1 E5, Every Little Thing She Does. Live forecast. Eligibility date passed; settlement was not requested by this update and is not claimed.
  First eligible: 2026-11-01T01:00:00.000Z; refund deadline: 2026-11-13T01:00:00.000Z. A read-only StudioNet check on 2026-12-03 returned empty resolver and pool records.
  Compiler metadata: [revision 1380962466](https://en.wikipedia.org/w/index.php?title=War%20(TV%20series)&oldid=1380962466&action=raw).
- market-3: Breaking Bad, S5 E14, Ozymandias. Historical rehearsal. Resolution: RESOLVED; outcome: YES.
  Compiler metadata: [revision 1378002747](https://en.wikipedia.org/w/index.php?title=Ozymandias%20(Breaking%20Bad)&oldid=1378002747&action=raw).
  Evidence: [Wikipedia revision 573451886](https://en.wikipedia.org/w/index.php?title=Ozymandias%20%28Breaking%20Bad%29&oldid=573451886&action=raw).
- market-4: Breaking Bad, S5 E16, Felina. Historical rehearsal. Resolution: RESOLVED; outcome: NO.
  Compiler metadata: [revision 1377083266](https://en.wikipedia.org/w/index.php?title=Breaking%20Bad%20season%205&oldid=1377083266&action=raw).
  Evidence: [Wikipedia revision 575401727](https://en.wikipedia.org/w/index.php?title=Breaking%20Bad%20season%205&oldid=575401727&action=raw).
- market-5: Game of Thrones, S4 E8, The Mountain and the Viper. Historical rehearsal. Resolution: RESOLVED; outcome: Gregor Clegane.
  Compiler metadata: [revision 1369352962](https://en.wikipedia.org/w/index.php?title=Game%20of%20Thrones%20season%204&oldid=1369352962&action=raw).
  Evidence: [Wikipedia revision 611492258](https://en.wikipedia.org/w/index.php?title=Game%20of%20Thrones%20season%204&oldid=611492258&action=raw).
- market-6: REJECTED. Subjective opinion. Whether an episode is 'the best ever' cannot be objectively settled from a plot summary.
- market-7: Breaking Bad, S5 E14, Ozymandias. Historical rehearsal. Resolution: RESOLVED; outcome: YES.
  Compiler metadata: [revision 1378002747](https://en.wikipedia.org/w/index.php?title=Ozymandias%20(Breaking%20Bad)&oldid=1378002747&action=raw).
  Evidence: [Wikipedia revision 573451886](https://en.wikipedia.org/w/index.php?title=Ozymandias%20%28Breaking%20Bad%29&oldid=573451886&action=raw).

## Proven payout on submitted PlotPools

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

The 11 wei PAID example belongs to previous [pool 0xc5f81c02035Baf552bb55b93e3b6D716A0d84F8B](https://explorer-studio.genlayer.com/address/0xc5f81c02035Baf552bb55b93e3b6D716A0d84F8B). It is historical evidence and is not the submitted-pool payout.

## Other recorded receipts

- [legacy-fund-demo](https://explorer-studio.genlayer.com/tx/0xc2f8528c7f270c1721f78b00adf308e7c8a8c05fcda39542374e317a4feadf87)
- [legacy-prepare-demo-stake](https://explorer-studio.genlayer.com/tx/0x86e95a13db490b31855823d0e3230c72e4f6fba57e712b263b90d2695a6f887a)
- [legacy-deposit-demo-11-wei](https://explorer-studio.genlayer.com/tx/0x903736dd42ca5ab4e3b21b103e299b69e3051000095306dfcad0d6c3d685a9a4)
- [legacy-settle-demo-pool](https://explorer-studio.genlayer.com/tx/0x89898bec937bce92008b3e5c21a06e869b467f037745c77bf21383592cc0fa54)
- [legacy-settle-demo-pool-child-0](https://explorer-studio.genlayer.com/tx/0x5a932cca617167c6f81bd083eac4c5abc9f2fee76c907fc321f437b5e3543c60)
- [legacy-claim-demo-pool](https://explorer-studio.genlayer.com/tx/0x359fc4d13c642f0e110291e7f59e79a3132e0f95ec8381330c4bf33ef57294c8)
- [legacy-claim-demo-pool-child-0](https://explorer-studio.genlayer.com/tx/0xb57fde305b540d1b2bd6394bfa812df054df043fb71219cc4f60f1752d2a4ffe)
- [legacy-verify-demo-claim](https://explorer-studio.genlayer.com/tx/0x400dfd79510f0494edde9a63aa249d223ec51b19d5ad499e9ee0fa1978071d15)
- [deploy-v5-PlotMarkets](https://explorer-studio.genlayer.com/tx/0xc86ebaaacab9edc149149a19596d7506c40b0c3178268173ffc09eda546c841e)
- [deploy-v5-PlotResolver](https://explorer-studio.genlayer.com/tx/0x3b59a7205a1b9e7d39a037c984d1fc8eed0dfa84ec390ddc07386c5a053aee01)
- [deploy-v5-PlotPools](https://explorer-studio.genlayer.com/tx/0xe2dc5b17058760a82c8a11e168fce3ba04f216b85d724e2319030fa65a569fa8)
- [deploy-v5-PlotSeasons](https://explorer-studio.genlayer.com/tx/0x3eabdc15d3e5506de9cae9872ae9fc598fa91bda448f569a0b9ae6bb9c3b4eee)
- [compile-live-upcoming-4](https://explorer-studio.genlayer.com/tx/0x770fde8b939c092f965142f3fc1f6f2822f847c7f4a204e7b3d87dc4f5b4c779)
- [compile-live-upcoming-4-child-0](https://explorer-studio.genlayer.com/tx/0xebee39dc53fb4378c087adfe1599a3d47fa5527b0d4f7aa1f89a8a3178081f62)
- [compile-live-upcoming-5](https://explorer-studio.genlayer.com/tx/0xeb905fef6bc4080c5ee0bcf5d41e632c06d00c2cea07f11c5be3e81450bf0093)
- [compile-live-upcoming-5-child-0](https://explorer-studio.genlayer.com/tx/0xa6e113ba76bda8b2edf1297c1de67c38de4bdfa41dc3ddf8302eae74b2818642)
- [compile-yes](https://explorer-studio.genlayer.com/tx/0xae7a64135a36e332beb70792f574aa81bc377b904c9a43675b165f139534624e)
- [compile-yes-child-0](https://explorer-studio.genlayer.com/tx/0x064a4e83a49614d27363eb34446d524c46b8d93479b41362de79e6d40151a03f)
- [compile-no](https://explorer-studio.genlayer.com/tx/0x165c3c942a6952b64c99dcc41ab98a9f97d17125c2aa37c86052b578bbab9682)
- [compile-no-child-0](https://explorer-studio.genlayer.com/tx/0x590912907af0b732518ae854431d5f076cc773f51002bc46c3cda7ead7c03a6b)
- [compile-choice](https://explorer-studio.genlayer.com/tx/0x89e74e7b3851ec7c7c725ee8bb4e0aa8bc30a33610740778c2a3472f4783ee15)
- [compile-choice-child-0](https://explorer-studio.genlayer.com/tx/0xd69a7904d2db4e6c5f898bf99903eca0fcb3ab3d0d0f7138abbb03b23a5b7c45)
- [compile-reject](https://explorer-studio.genlayer.com/tx/0xdaa164ec7f6668428729285f980df78fa1380fc76b137014c7924a476318c2fa)
- [compile-reject-child-0](https://explorer-studio.genlayer.com/tx/0xe1f8dbbcfaceeef12cb46f02fa8d3ef6efc1abd6fdadf2a5b97081bba9fc0abb)
- [resolve-market-3-1](https://explorer-studio.genlayer.com/tx/0x0d5cba2e815a6d6295e600ac5da17e893a4725fe9ec8316d9019e5c7604fe268)
- [resolve-market-3-1-child-0](https://explorer-studio.genlayer.com/tx/0x931b3d189c76d41c375bf342a0c52fdf3cb6664d82768470d89dd1b646b6f6c5)
- [resolve-market-4-1](https://explorer-studio.genlayer.com/tx/0xa4230efdbe8c5bd43da5ddf498109a4b902d78ffc9ebe18e52ca099eba26c257)
- [resolve-market-4-1-child-0](https://explorer-studio.genlayer.com/tx/0x081137c1988d22207ef4978ae29bb2f8c90bf00ebb3387b1001eb6f401c77800)
- [resolve-market-5-1](https://explorer-studio.genlayer.com/tx/0x174a2b0a90e34ab037ccdce8892fdcfcbe3a05a990758a960aecb71c36bd53a4)
- [resolve-market-5-1-child-0](https://explorer-studio.genlayer.com/tx/0xf94cb25fc2b7099f985576444bcf39847bfeea1c038d78e6d2a2539df598de49)
- [predict-live-free](https://explorer-studio.genlayer.com/tx/0x8602b7482798f78f46851f74146dec53800b608f3bfba5506c86e7582ecdd9b6)
- [predict-browser-metamask](https://explorer-studio.genlayer.com/tx/0xcb36e99d7a9c893fa3821b042cf79c009fc7bc83709d03655c5cae1f9072bd4e)

## Honest limits

The Fan Theories case table records the extent of VOID/refund proof. The War markets' 25 October and 1 November 2026 eligibility dates have passed. The 3 December read returned empty resolver and pool records, and this milestone did not settle them. The original Plot Armor contracts were outside this milestone.

## Release status

The original release includes the verified PlotPools 2 GEN PAID claim. The [milestone draft](submission/milestone-v1.json) lists the Fan Theories results and separate contract evidence. The Portal was left untouched.

## Fan Theories fee diagnostic, 5 December 2026

**Contracts deployed, live judgments not proven.** The two archived sends used the same fee distribution and policy. The StudioNet round moved to `REVEALING` sooner for Hound and recorded zero votes. The comparison did not meet the condition for a resend. Fan Theories completion remained **0/9 (0%)**, with **0/1,000 wei** deposited.

| Measurement | Jon compile `0x0050b704…` | Hound compile `0x0af882cd…` |
|---|---:|---:|
| Fee value sent (wei) | 7,885,200,000,033,000 | 7,885,200,000,033,000 |
| Original Python estimator `feeValue` (wei, reconstructed and reproduced on 5 Dec) | 788,520,000,003,300 | 788,520,000,003,300 |
| `genlayer-js` 2.0.0 `estimateTransactionFees` (wei, read-only quote on 5 Dec) | 788,520,000,007,764 | 788,520,000,007,764 |
| Required fee recorded at submission (wei) | 788,520,000,007,764 | 788,520,000,007,764 |
| Execution budget per round (wei) | 788,520,000,000,000 | 788,520,000,000,000 |
| Allocated propose / commit time units (`leaderTimeunitsAllocation` / `validatorTimeunitsAllocation`) | 300 / 600 | 300 / 600 |
| Propose min / max time units (archived fee policy snapshot) | 30 / 600 | 30 / 600 |
| Commit min / max time units (archived fee policy snapshot) | 30 / 600 | 30 / 600 |
| Inner GenVM calldata (decoded bytes) | 123 | 138 |
| `COMMITTING` → `REVEALING` (monitoring timestamps) | 24.017 s | 6.574 s |
| Votes committed / revealed | 5 / 5 | 0 / 0 |

The Python quote is reconstructed from the archived send and its ten-times multiplier. The original runner did not journal its estimator response. Replaying the legacy Python fee options returned the reconstructed number, and a separate `genlayer-js` quote returned the required fee shown in both receipts. Both sends covered the required fee with the same headroom. Commit was already allocated the archived policy maximum. The local recipe is in `recusal/scripts/live_run.py`. In the installed JavaScript SDK, `estimateTransactionFees` takes fee and distribution options. The exact-call interface is `estimateTransactionFeesForWrite`, which takes `address`, `functionName`, `args`, `value` and the documented fee options.

Hound's leader runtime was 2.968 s. The monitoring record gathered validation results at +6.516 s and entered `REVEALING` at +6.574 s. That interval was 17.444 s shorter than Jon’s. The recorded failure was `NO_MAJORITY` with `max_recovery_cycles_exceeded` after three recovery cycles. The receipt does not establish what ended the commit phase or why the finished runs produced no recorded votes.

| Hound validator slot | `RUN_END` after `COMMITTING` | Recorded vote | Stdout in public receipt |
|---|---:|---|---|
| 0 | 2.773 s | None | Unavailable |
| 1 | No `RUN_END` recorded | None | Unavailable |
| 2 | 6.500 s | None | Unavailable |
| 3 | No `RUN_END` recorded | None | Unavailable |
| 4 | 5.730 s | None | Unavailable |

| Attempt | Evidence | Recorded outcome |
|---|---|---|
| Jon compile | [Archived Jon receipt](../deploy/receipts/theories-prior-summary-gate-v1-compile-jon-parentage.json) | `0x0050b70428a124166044799205629da2dde40b3dff3ce61fcde3602f505bf608` · `FINALIZED / MAJORITY_DISAGREE` · 2 agree and 3 disagree in the vote map, including the leader's agree vote. All three dissenting validators logged that the Wikipedia snapshot was unavailable. |
| Hound compile | [Archived Hound receipt](../deploy/receipts/theories-pinned-revisions-v1-compile-hound-cleganebowl.json) | `0x0af882cd8b06d2064b8836b3a08da7c0e16d113802d7c82900256bd885df4f73` · `CANCELED / NO_MAJORITY` · zero votes and no validator stdout published. |
| Authorized plain Hound resend | [Archived resend receipt](../deploy/receipts/theories-pinned-revisions-v1-compile-hound-cleganebowl-resend.json) | `0xc4fca09cc26a346c678bd15f65fc6a5463a239612f2d7c01f231bae83d9ae775` · `FINALIZED / MAJORITY_DISAGREE` · 0 agree, 3 disagree, 2 idle. |

### Hound resend validator breakdown

The separately authorized resend used the same TheoryBoard, pinned Wikipedia revision `895769276`, calldata, and fee as the original Hound compile. Five votes were committed and revealed. The leader and both dissenting validators returned `[EXPECTED] invalid prior evidence schema`. Both idle validators recorded cancellation after quorum on stderr. The observed commit phase was 1.007 s. The compile produced no callback. The runner stopped at the gate with **0 of 9 cases completed and 0 of 1,000 wei deposited**.

| Round slot | Address | Role | Vote | Stdout | Receipt result or stderr |
|---|---|---|---|---|---|
| 0 | `0x88E148Da14d45c5a5DD2DB25E776eBCBCe0Df539` | Leader | Disagree | Empty | `[EXPECTED] invalid prior evidence schema` |
| 1 | `0x6DC61b906F74F44612c5545b0b79486133B3556d` | Validator | Disagree | Empty | `[EXPECTED] invalid prior evidence schema` |
| 2 | `0x6fe9DE3d0adc76D6416A13CD8107aaE49A3CF98F` | Validator | Idle | Empty | `Validator execution cancelled after quorum` |
| 3 | `0x62718FbDf0509A398aA525C152D60c1F7A9d33D3` | Validator | Idle | Empty | `Validator execution cancelled after quorum` |
| 4 | `0xee46B9Dc4c860149B1d140840284e5374854e746` | Validator | Disagree | Empty | `[EXPECTED] invalid prior evidence schema` |
