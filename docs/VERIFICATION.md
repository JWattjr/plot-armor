# Verification record

## Fan Theories v1 status

**0/9 cases completed (0%).** Deposits: **0/1000 wei**. Reserved: **0 wei**.

The Board freezes the schedule from a named Wikipedia revision. Validators check that revision and independently review the proposed theory against prior summaries. The Resolver selects one eligible episode summary at a time, and the linked Pools requires a finalized terminal Resolver result before settlement. Earlier deployments and failed receipts are retained under `supersededDeployments` in the [Proof manifest](../deploy/proof-theories.json).

| Contract | StudioNet address (61999) | Finalized deployment |
|---|---|---|
| TheoryBoard | [0x421DD4d24344E857d9E99Ea46619c7F628140E82](https://explorer-studio.genlayer.com/address/0x421DD4d24344E857d9E99Ea46619c7F628140E82) | [0x606571b1f95b3682e9d5a51054f66a0c49e6204f3562595f55996629da084d23](https://explorer-studio.genlayer.com/tx/0x606571b1f95b3682e9d5a51054f66a0c49e6204f3562595f55996629da084d23) |
| TheoryResolver | [0x3556167b2726c6C5FD6f4E1E7932d08899f284FD](https://explorer-studio.genlayer.com/address/0x3556167b2726c6C5FD6f4E1E7932d08899f284FD) | [0x36f19b239791824cfa38c7ba9d95b5803edc5e5afb4fc8618a4c3a383793eb1d](https://explorer-studio.genlayer.com/tx/0x36f19b239791824cfa38c7ba9d95b5803edc5e5afb4fc8618a4c3a383793eb1d) |
| TheoryPools | [0x94606F02FDde8d9a771799b2C8BA33b1591bb7e4](https://explorer-studio.genlayer.com/address/0x94606F02FDde8d9a771799b2C8BA33b1591bb7e4) | [0xdf457132b3bbec38b493ca45fa00c1d6360eaf56f9a1c4ef25eba4d18be2d763](https://explorer-studio.genlayer.com/tx/0xdf457132b3bbec38b493ca45fa00c1d6360eaf56f9a1c4ef25eba4d18be2d763) |
| TheoristRecord | [0x3e2830433fac0ABaE0ac2cFE8e46Cd79160E86bd](https://explorer-studio.genlayer.com/address/0x3e2830433fac0ABaE0ac2cFE8e46Cd79160E86bd) | [0xe55fe30989246d076798731111e1eb3bf0fcceb24f9a12c28dbf7d09804e81ac](https://explorer-studio.genlayer.com/tx/0xe55fe30989246d076798731111e1eb3bf0fcceb24f9a12c28dbf7d09804e81ac) |

| Case | Recorded state | Receipt |
|---|---|---|
| Jon Snow’s lineage | FAILED · Transaction compile-jon-parentage ended with FINALIZED / MAJORITY_DISAGREE; the write was not retried. | [0x0050b70428a124166044799205629da2dde40b3dff3ce61fcde3602f505bf608](https://explorer-studio.genlayer.com/tx/0x0050b70428a124166044799205629da2dde40b3dff3ce61fcde3602f505bf608) |
| The Clegane showdown | FAILED · Finalized MAJORITY_DISAGREE with a fail-closed contract validation error: [EXPECTED] validator Wikipedia snapshot unavailable. No theory state was read back; this case was not retried. | [0xd9d9360426faad22dd3d4416786ab8577c2efd19986725b220b4251d050831c8](https://explorer-studio.genlayer.com/tx/0xd9d9360426faad22dd3d4416786ab8577c2efd19986725b220b4251d050831c8) |
| Who kills the Night King? | FAILED · Finalized MAJORITY_DISAGREE with a fail-closed contract validation error: [EXPECTED] validator Wikipedia snapshot unavailable. No theory state was read back; this case was not retried. | [0xcc1467026c9e84e3fa522c68700f7efc2a04da61f8e5bb92df76eb1f77a7acd0](https://explorer-studio.genlayer.com/tx/0xcc1467026c9e84e3fa522c68700f7efc2a04da61f8e5bb92df76eb1f77a7acd0) |
| A finale mystery | FAILED · Transaction compile-vague-rejected ended with CANCELED / NO_MAJORITY; the write was not retried. | `0x400a3c3bc65e497304ace0d22a75be1a204bb27465c58ec3a372e47d8f051773` (canceled) |
| Prompt-injection test | FAILED · Transaction compile-injection-ignored ended with FINALIZED / MAJORITY_DISAGREE; the write was not retried. | [0xf362a36a77a2cc70cf33894a753f20595d9dffaa67c66207ca2f6f682496799c](https://explorer-studio.genlayer.com/tx/0xf362a36a77a2cc70cf33894a753f20595d9dffaa67c66207ca2f6f682496799c) |
| Arya’s northern future | FAILED · Finalized MAJORITY_DISAGREE with a fail-closed contract validation error: [EXPECTED] validator Wikipedia snapshot unavailable. No theory state was read back; this case was not retried. | [0x6ea58c8500519b96a334674190bd33c342aaa2b7928e8d57170fc1fc9a0ba8bd](https://explorer-studio.genlayer.com/tx/0x6ea58c8500519b96a334674190bd33c342aaa2b7928e8d57170fc1fc9a0ba8bd) |
| theorist-record-earliest-believer | NOT_RUN · Transaction compile-jon-parentage ended with FINALIZED / MAJORITY_DISAGREE; the write was not retried. | — |
| My Wonderful Life | FAILED · Transaction compile-scrubs-my-wonderful-life ended with CANCELED / NO_MAJORITY; the write was not retried. | `0xe705260e994364dedf79c0d3c89832a65b52b6beb5585971af002decd86fb942` (canceled) |
| Jacob’s holiday visitors | FAILED · Transaction compile-abbott-parents ended with CANCELED / NO_MAJORITY; the write was not retried. | `0xbd380bd7cab8242355e04d07f5a9cba4dedc2bddbb3eb2b44911d1c9c83e4959` (canceled) |

The proof manifest lists all transaction hashes, separate receipts for callback and native transfer transactions, and the before/after balance snapshots. VOID and refund remain unproven on StudioNet for this release.

ABC schedules Scrubs S2E10 for 9 December 2026. The current run has no finalized live card. An active theory would wait for a matching non-empty summary through 16 December 2026. [ABC schedule](https://abc.com/news/991c57c5-6bf2-40ee-bcca-62ee975adbaa/category/1138628).

ABC schedules Abbott Elementary S6E8 “Parents” for 9 December 2026. Recorded case status: FAILED. [ABC episode listing](https://www.detpress.com/abc/shows/abbott-elementary/episodes/).

The original PlotPools 2 GEN payout is separate. The Portal was left untouched.

## Checks actually run

Local direct-mode contract tests: 110 passed (Markets 16, Pools 16, Resolver 13, Seasons 5, Theories 60). App tests: 14 passed. TypeScript, ESLint, GenVM lint, and the production build passed. GenVM used the cached runner because the latest release metadata lookup failed DNS. The replay runner checks the pinned pre-air schedule and the five selected post-air revisions before accepting a case for the staking phase.

The date parser audit found that the original PlotMarkets supplies its extracted air-date field to the model and parses the returned ISO timestamp. The original PlotResolver parses Wikipedia revision timestamps. Neither uses the Fan Theories parser's literal date assumption. No original contract was changed.

`npm run verify:theories` checks the current StudioNet source, receipts, final state and official schedule. An incomplete release returns exit code 2.

The browser user agent audit passed 116 of 116 URLs. It verified 21 contract URLs as `CONTRACT`, 71 transaction URLs as `FINALIZED`, and 24 other URLs as HTTP 200. Canceled hashes are recorded without links in the submission draft. The report is in `docs/link-audit.json`.

For Jon’s parentage on the current Board, the leader accepted the theory and three validators logged that the named Wikipedia snapshot was unavailable. The Hound, Night King, and expiry compiles also recorded snapshot failures. The live Scrubs and Abbott compiles and the vague case were canceled without a majority. The current proof records no created theory or paid Fan Theories claim.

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
