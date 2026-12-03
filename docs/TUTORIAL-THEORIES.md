# Fan Theories: implementation tutorial

Fan Theories is designed to carry a claim forward one episode at a time. The app labels historical replays and protects plot evidence behind a reveal. A live case remains pending after a successful compile until eligible evidence is available. Four StudioNet contracts support the feature; the existing Plot Armor contracts remain unchanged.

## Compile and freeze the schedule

`TheoryBoard.compile_theory` selects a Wikipedia revision at or before compile time. The compile judgment sees summaries that already existed by `as_of` so it can reject a theory those summaries have resolved. It freezes only the schedule: season and episode numbers, air dates, article, revision, and source digest. It does not require summaries for future episodes or copy summaries into the frozen theory. Rows are identified by season plus episode number. A blank title is valid and stays blank in the frozen schedule; a title that exists is informational. Compilation fails closed if the schedule cannot be parsed, has duplicate or non-contiguous episode numbers, or has no upcoming episode.

The validator returns a strict schema with an accepted/rejected result, reason, falsifiable proposition, confirmation and contradiction criteria, and the code-selected episode range. The model cannot choose the schedule or stake amounts. The frozen specification is hashed and stored with the theory. `rehearse_theory` uses the same compiler with an explicit historical as-of time and is restricted to the contract owner.

## Resolve one episode at a time

`TheoryResolver.resolve_episode` selects a post-air Wikipedia revision in code and handles one frozen episode per transaction. It matches by season and episode number first. If the frozen and live rows both have a title, they must agree. A blank frozen title accepts the live title and records it with the result. The live air date must match the frozen date exactly; a changed date is not evidence and the row is not judged.

Only a non-empty `ShortSummary` reaches the model. If the summary is absent or empty, the resolver stores `WAITING`, does not call the model, does not append a `NOT_ADDRESSED` result, and does not advance the episode index. The theory remains pending through the episode's air date plus seven days. If no usable summary appears by that deadline, it becomes `VOID` and staked entries receive refunds. A schedule mismatch also remains unjudged until evidence matches or the deadline expires.

For a non-empty summary, validators receive the frozen criteria and the extracted summary as untrusted data. Their strict JSON response contains only a verdict and an 8–400 character verbatim quote. Agreement requires the same summary digest and verdict, and the leader's quote must appear in each validator's own extracted summary. A quote outside the source is rejected. `NOT_ADDRESSED` advances to the next frozen episode; `CONFIRMED` or `DEBUNKED` ends the theory. A complete range with no decisive result becomes `VOID` with refunds.

## Pool accounting and claims

`TheoryPools` is deterministic code; it does not ask a model to calculate money. Side 0 is BELIEVE and side 1 is DOUBT. A prepared ticket reserves its amount before the payable `deposit` call. The deposit must match the ticket's wallet, theory, side, episode, amount, and expiry. Each wallet can enter once per episode. The 1,000-wei demo cap includes deposited and reserved value. Historical replay tickets have a 30-minute window. Live tickets close one hour before the scheduled episode.

Once the resolver has a terminal result and the latest entry cutoff has passed, `settle` calculates pro-rata integer payouts and emits a finality callback. A `VOID` result or an empty winning side gives each entry a full refund allocation. Claims are pull-based: a wallet requests only its own payout, and the transfer appears as a separate native child transaction. A claim stays pending until `verify_claim` checks the finalized parent and child receipts, calldata, relationship, sender, recipient, amount, and `value_credited`. It becomes `PAID` only after verified native credit.

## Historical cases and live schedule

The intended replay set covers Jon Snow's parentage through S6E10, the Hound and the Mountain in S8E5, a source-supported Night King prediction contradicted in S8E3, a vague theory, prompt injection, expiry/refund, and the earliest-believer leaderboard rule. “Bran is the Night King” was replaced before any transaction because the S8E3 summary says Arya kills the Night King but does not disprove Bran's identity. The substitute is the documented prediction that Jon would kill the Night King.

**Actual replay result, 3 December 2026:** six historical compile attempts and one live compile finalized as `MAJORITY_DISAGREE`. None created a theory, stake, payout, or resolution. The leaderboard case was not run because the Jon theory was not created. Each failed case is locked to its saved receipt; no failed transaction was retried. Case completion is **0/8 (0%)**. Current addresses, reasons, and receipts are listed in `docs/VERIFICATION.md` and `deploy/proof-theories.json`.

ABC lists Scrubs S2E10, “My Wonderful Life,” for **9 December 2026**. Its compile attempt failed, so there is no on-chain live card. If a card is compiled later, it must wait for a matching post-air row with a non-empty summary; if none is available by **16 December 2026**, the result is `VOID` with refunds. No early result is recorded. [Official ABC schedule](https://abc.com/news/991c57c5-6bf2-40ee-bcca-62ee975adbaa/category/1138628) · [ABC episode synopsis](https://www.detpress.com/abc/pressrelease/scrubs-my-wonderful-life-12-9/).

## The leaderboard and the app

`TheoristRecord.record_finalized` reads the board, resolver, and pool. It accepts only finalized terminal results and a pool whose terminal matches the resolver. Correct entries earn 100 points plus one point for each episode between the entry and resolution, so an earlier correct call outranks a later one. VOID refunds never earn points.

Open **Fan Theories** to browse the recorded case attempts without a wallet. Historical propositions and quotes remain behind the spoiler shield until a viewer reveals a specific episode. The Scrubs schedule is shown as a failed compile attempt, not a created on-chain card. The app never fabricates an outcome when Wikipedia has not written one. The separate market page distinguishes recorded proof from a fresh finalized StudioNet read.

## Reproduce and verify

`scripts/theories.py all` performs the approved four-contract redeployment, runs the historical cases once, records hashes before polling, and opens the live Scrubs card. It loads dedicated test-key signers from ignored `.env` and never prints key values. If polling is interrupted, rerun the same stage: the saved hash is resumed instead of submitted again. A finalized failure is recorded and stops later writes. Do not delete a hash or reset a case after a failure. The historical deposits are capped at 1,000 wei total and every case uses a 30-minute-or-longer entry window.

`npm run verify:theories` is read-only. It checks deployed source hashes, finalized receipts and callbacks, recorded outcomes, native credit and paid state, deposits against the cap, balance snapshots, canonical explorer records, and the official live schedule. Direct mode tests mock the web and model; only finalized StudioNet receipts and state reads prove deployed behavior. VOID/refund remains a historical test unless a real live theory reaches its evidence deadline. No live VOID is manufactured, and the Portal is not submitted by these scripts.
