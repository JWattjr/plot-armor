# Verification record

# Verification record

## Fan Theories v1 status (2026-12-03)

The date-template parser fix and the approved schedule-only compile / post-air summary rules are implemented in source and redeployed as a linked four-contract set. The pinned pre-air fixtures passed local schedule checks; direct-mode contract tests cover the requested date and row-match cases. These local checks do not override the on-chain results below.

All seven compile attempts were sent once, each hash was saved before polling, and every receipt finalized. Six historical attempts returned `MAJORITY_DISAGREE` with execution `FINISHED_WITH_RETURN` and validator votes of 3 disagree / 2 idle. The Scrubs compile also finalized `MAJORITY_DISAGREE`, with `FINISHED_WITH_ERROR`: the board rejected identical confirmation and contradiction criteria. No theory was created. Failed attempts were not retried.

| Case | Finalized transaction | On-chain result |
|---|---|---|
| Jon Snow parentage | [0xf9e50b3517a4a195c5f1494fca0f77e7fec2cd99becba96f0939f32ecce7cb99](https://explorer-studio.genlayer.com/tx/0xf9e50b3517a4a195c5f1494fca0f77e7fec2cd99becba96f0939f32ecce7cb99) | `MAJORITY_DISAGREE` |
| Hound and Mountain | [0xb02cec58767e0e32a71d2970fa3b8c33370bdcff5c5c5b6a1decbadd9ce27a7a](https://explorer-studio.genlayer.com/tx/0xb02cec58767e0e32a71d2970fa3b8c33370bdcff5c5c5b6a1decbadd9ce27a7a) | `MAJORITY_DISAGREE` |
| Jon Night King prediction | [0xd4038418e465e5726534f04c0f66fb0abf66017379621dabcf4f836b2532ba08](https://explorer-studio.genlayer.com/tx/0xd4038418e465e5726534f04c0f66fb0abf66017379621dabcf4f836b2532ba08) | `MAJORITY_DISAGREE` |
| Vague theory rejection | [0x21ea11534fc78ee6e19b8920c235364e67270345f188bd94418b76af2533a900](https://explorer-studio.genlayer.com/tx/0x21ea11534fc78ee6e19b8920c235364e67270345f188bd94418b76af2533a900) | `MAJORITY_DISAGREE` |
| Prompt injection | [0x504feb81750f38ad614d3c2b65d02f7ef2e7381698292c6575e5b5f0bc0c3688](https://explorer-studio.genlayer.com/tx/0x504feb81750f38ad614d3c2b65d02f7ef2e7381698292c6575e5b5f0bc0c3688) | `MAJORITY_DISAGREE` |
| Expiry / VOID-refund rehearsal | [0x756ff5d4181407a97f16b12e9c40a5c1a8b8ecee9a398ac0e55af1021771f2cb](https://explorer-studio.genlayer.com/tx/0x756ff5d4181407a97f16b12e9c40a5c1a8b8ecee9a398ac0e55af1021771f2cb) | `MAJORITY_DISAGREE` |
| Scrubs S2E10 compile | [0xd09a40b64d78a6788071fac27761eb6db5f33bea8d16cfd6d492230041618633](https://explorer-studio.genlayer.com/tx/0xd09a40b64d78a6788071fac27761eb6db5f33bea8d16cfd6d492230041618633) | Failed closed: identical criteria |

The original `Bran is the Night King` draft was substituted before any write because the S8E3 summary states Arya kills the Night King but does not directly disprove Bran's identity. The on-chain attempt used the documented prediction that Jon would kill the Night King. The six historical attempts did not produce any of the intended case verdicts.

The current StudioNet contracts (chain 61999) are:

| Contract | Current address | Deployment transaction |
|---|---|---|
| TheoryBoard | [0x84DC0AeeD82aFc59c8dDC79AFc28EE008420434E](https://explorer-studio.genlayer.com/address/0x84DC0AeeD82aFc59c8dDC79AFc28EE008420434E) | [0xa7d165fab5b1ed981b6ce3204113b5862ba40b9b9c966f282dbb9d683b6faabc](https://explorer-studio.genlayer.com/tx/0xa7d165fab5b1ed981b6ce3204113b5862ba40b9b9c966f282dbb9d683b6faabc) |
| TheoryResolver | [0x994E58A859d4A19CbEE070DC6235b32b515dCbBf](https://explorer-studio.genlayer.com/address/0x994E58A859d4A19CbEE070DC6235b32b515dCbBf) | [0x46a56a0a0f308c5a670ba14d2eb8c6b2db7a2c12b640e266e1fb83ce7bec8125](https://explorer-studio.genlayer.com/tx/0x46a56a0a0f308c5a670ba14d2eb8c6b2db7a2c12b640e266e1fb83ce7bec8125) |
| TheoryPools | [0xA487dA15601992AD439f14c92f2AD22717A70C25](https://explorer-studio.genlayer.com/address/0xA487dA15601992AD439f14c92f2AD22717A70C25) | [0x201aa079ba6b8091705e8cd69a1546892e85cc0fa1b94eab640e9424f1381189](https://explorer-studio.genlayer.com/tx/0x201aa079ba6b8091705e8cd69a1546892e85cc0fa1b94eab640e9424f1381189) |
| TheoristRecord | [0xaD1779D1D5Fd16B84150Fd84FBDC9bc31550ba56](https://explorer-studio.genlayer.com/address/0xaD1779D1D5Fd16B84150Fd84FBDC9bc31550ba56) | [0xf4c953b8ae6c9398c50eae03d3dcb4c4f7ad56b86ecd6c9bb1370af6b41935c6](https://explorer-studio.genlayer.com/tx/0xf4c953b8ae6c9398c50eae03d3dcb4c4f7ad56b86ecd6c9bb1370af6b41935c6) |

The prior linked set is **SUPERSEDED**: TheoryBoard [0x13e88FA5D5C80CB90ebFeaB3A4C936cA448A7Ca1](https://explorer-studio.genlayer.com/address/0x13e88FA5D5C80CB90ebFeaB3A4C936cA448A7Ca1), TheoryResolver [0x6Db022437eB0F7977dB71a58A5BFE64927dD58fd](https://explorer-studio.genlayer.com/address/0x6Db022437eB0F7977dB71a58A5BFE64927dD58fd), TheoryPools [0xF504Ff5ca5e39936dE66734A6638039e742B0CF9](https://explorer-studio.genlayer.com/address/0xF504Ff5ca5e39936dE66734A6638039e742B0CF9), and TheoristRecord [0xFaE3a6aFe1F9558028f9406d392Ae5B79E348D15](https://explorer-studio.genlayer.com/address/0xFaE3a6aFe1F9558028f9406d392Ae5B79E348D15). It is retained only in the superseded deployment history in the proof manifest.

Finalized state reads after the compile attempts returned `TheoryBoard.get_ids = []` and `TheoryPools.get_cap = {cap: 1000, deposited: 0, reserved: 0}`. Fan Theories deposits used: **0/1,000 wei**; reservations: **0 wei**. Case completion is **0/8 (0%)**: seven failed compile attempts, and the dependent earliest-believer check was not run because the Jon theory was never created.

VOID/refund remains **test-only**; no VOID was manufactured. Scrubs S2E10 “My Wonderful Life” is scheduled for **9 December 2026**. Its compile failed, so no on-chain card exists. If later compiled, wait for a matching post-air row and non-empty summary; without one by **16 December 2026**, the case becomes VOID with refunds. [Official ABC schedule](https://abc.com/news/991c57c5-6bf2-40ee-bcca-62ee975adbaa/category/1138628).

## Checks actually run

Local direct-mode contract tests: 103 passed (Markets 16, Pools 16, Resolver 13, Seasons 5, Theories 53). App tests: 14 passed. TypeScript, ESLint, GenVM lint, and production build passed. GenVM used the local cached runner because the latest-runner metadata lookup failed DNS resolution. Mocked compile judgments checked the frozen range and digest against the pinned pre-air fixtures; the post-air fixtures assert that S6E10 states Jon's parentage, S8E3 states Arya kills the Night King, and S8E5 states the Hound fights the Mountain. Scrubs' pinned pre-air schedule selects S2E10 on 9 December with an empty summary. No transaction was sent by the local tests.

`npm run verify:theories` completed read-only and reported `INCOMPLETE` as expected: all four deployed source hashes matched, 11 transactions were checked, all seven compile receipts were finalized, the Board was empty, the pool had 0 deposited / 0 reserved of 1,000 wei, and the ABC schedule check found one live Scrubs episode.

The final browser-user-agent link audit passed **98/98 distinct URLs**: 16 canonical contract URLs whose API records were `CONTRACT`, 61 canonical transaction URLs whose API records were `FINALIZED`, and 21 other links returning HTTP 200. No failures or non-canonical Explorer routes remained; details are in `docs/link-audit.json`.

## Finality and balance procedure

The Fan Theories runner saves each transaction hash before polling. Every compile attempt finalized once; failed hashes were not resubmitted. No Fan Theories deposit or reservation was made. The separate submitted PlotPools 2 GEN rehearsal remains a distinct proof recorded below.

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

The old 11 wei payout belongs to pool 0xc5f81c02035Baf552bb55b93e3b6D716A0d84F8B, preserved in previousPoolDemos with legacy-prefixed receipts. It is previous-deployment history, not proof of the submitted PlotPools. The earlier full audit's 32-receipt result and the older partial checkpoint are historical verification scopes. The expanded audit verified the new current-pool paid state and all 44 recorded receipts; its output is in docs/proof-verifier-output.txt.

## War market eligibility dates

War S1E4 first became eligible on **25 October 2026 at 01:00 UTC** (02:00 Lagos); S1E5 first became eligible on **1 November 2026 at 01:00 UTC** (02:00 Lagos). These eligibility dates have passed. A read-only StudioNet check on 3 December 2026 returned empty resolver and pool records for both markets; this work did not settle them. They are neither called upcoming nor represented as settled. The earlier `deploy/schedule-sources.json` records the broadcast schedule and UTC conversion. Re-read finalized state before describing either market as settled.

## Browser and release evidence

The existing Plot Armor production UI has prior evidence for the 2 GEN paid market-7 claim and its canonical claim/native-transfer receipts. That proof is separate from the Fan Theories replay status.

The latest local production build passes after adding visible compile-failure reasons and receipt links. Fan Theories case browsing does not need a wallet. The Spoiler Shield remains in place for historical propositions, and a failed compile is labeled as having no theory, episode result, or pool.

Production desktop click-test passed with Chrome at **1440x960** using `npm run verify:theory-ui -- https://plot-armor-beta.vercel.app`. It covered public manifest access, direct historical and Scrubs loads, spoiler reveal, switching cases and URL state, finalized receipt links, the Dec 9 / Dec 16 live label, and the separate submitted-PlotPools 2 GEN `PAID` proof. Horizontal overflow, console errors, and page errors: none. The browser did not connect a wallet or send a transaction.

## Operational limits

StudioNet uses simulated GEN. Wikipedia and RPC access can be intermittent; server read budgets are process-local rather than distributed. No Fan Theories case reached a compiled state. VOID/refund remains test-only, and no natural VOID was manufactured. The Portal draft has not been submitted.

Vercel production deployment `dpl_6unmofZje6jnt2va3YNv8mJt3r62` reached **READY** and was aliased to `https://plot-armor-beta.vercel.app` from pushed commit `af9c2049e438bcc775a763bad17a5e76911d6bbb`.
