# Fan Theories: implementation tutorial

Fan Theories is designed to carry a claim forward one episode at a time. The app labels historical replays and protects plot evidence behind a reveal. A live case remains pending after a successful compile until eligible evidence is available. Four StudioNet contracts support the feature; the existing Plot Armor contracts remain unchanged.

## Compile and freeze the schedule

The app picks a canonical article and pre-air revision off-chain and passes both to `TheoryBoard.compile_from_article`. The Board fetches the timestamp and content together and checks that the revision predates or equals the compile cutoff. The compile judgment sees summaries that already existed by `as_of` so it can reject a theory those summaries have resolved. It freezes only the schedule: season and episode numbers, air dates, article, revision, and source digest. It does not require summaries for future episodes or copy summaries into the frozen theory. Rows are identified by season plus episode number. A blank title is valid and stays blank in the frozen schedule; a title that exists is informational. Compilation fails closed if the schedule cannot be parsed, has duplicate or non-contiguous episode numbers, or has no upcoming episode.

The leader first checks whether the wording states an objective prediction. A separate check looks for a prior summary that resolves it and requires a verbatim quote from that summary before it can trigger rejection. Validators independently fetch the named Wikipedia revision, reconstruct the schedule, and review the result using the original input and prior summaries. Code sets the range, applies fixed outcome criteria, and hashes the frozen specification. `rehearse_from_article` uses the named-article compiler with a historical as-of time and is restricted to the contract owner.

## Resolve one episode at a time

`TheoryResolver.resolve_episode` takes an off-chain post-air revision pin and handles one frozen episode per transaction. It matches by season and episode number first. If the frozen and live rows both have a title, they must agree. A blank frozen title accepts the live title and records it with the result. The live air date must match the frozen date exactly for the row to reach judgment.

Only a non-empty `ShortSummary` reaches the model. If the summary is absent or empty, the resolver stores `WAITING`, does not call the model, does not append a `NOT_ADDRESSED` result, and does not advance the episode index. The eligible revision window ends seven days after air. An empty pin leaves the theory pending because that revision alone cannot prove that no summary appeared by the deadline. A schedule mismatch also remains unjudged.

Each participant normally makes one Wikipedia request and validates the pin and schedule independently. For a non-empty summary, validators receive the frozen criteria and the extracted summary as untrusted data. Their strict JSON response contains only a verdict and an 8–400 character verbatim quote. Agreement requires matching full-revision and summary digests and the same verdict, and the leader's quote must appear in each validator's own extracted summary. `NOT_ADDRESSED` advances to the next frozen episode. `CONFIRMED` or `DEBUNKED` ends the theory. A complete range with no decisive result becomes `VOID` with refunds.

## Pool accounting and claims

`TheoryPools` is deterministic code; it does not ask a model to calculate money. Side 0 is BELIEVE and side 1 is DOUBT. A prepared ticket reserves its amount before the payable `deposit` call. The deposit must match the ticket's wallet, theory, side, episode, amount, and expiry. Each wallet can enter once per episode. The 1,000-wei demo cap includes deposited and reserved value. Historical replay tickets have a 30-minute window. Live tickets close one hour before the scheduled episode.

Once the resolver has a terminal result and the latest entry cutoff has passed, `settle` calculates pro-rata integer payouts and emits a finality callback. A `VOID` result or an empty winning side gives each entry a full refund allocation. Claims are pull-based: a wallet requests only its own payout, and the transfer appears as a separate native child transaction. A claim stays pending until `verify_claim` checks the finalized parent and child receipts, calldata, relationship, sender, recipient, amount, and `value_credited`. It becomes `PAID` only after verified native credit.

## Historical cases and live schedule

The intended replay set covers Jon Snow's parentage through S6E10, the Hound and the Mountain in S8E5, a source-supported Night King prediction contradicted in S8E3, a vague theory, prompt injection, expiry/refund, and the earliest-believer leaderboard rule. “Bran is the Night King” was replaced before any transaction because the S8E3 summary says Arya kills the Night King but does not disprove Bran's identity. The substitute is the documented prediction that Jon would kill the Night King.

### Recorded release status

**0/9 cases completed (0%).** The run deposited **0/1000 wei** and has **0 wei** reserved. See the [Proof manifest](../deploy/proof-theories.json) and [verification report](VERIFICATION.md) for the recorded outcomes.

ABC schedules Scrubs S2E10 for 9 December 2026. The current run has no finalized live card. The eligible post-air revision window ends 16 December 2026. [ABC episode synopsis](https://www.detpress.com/abc/pressrelease/scrubs-my-wonderful-life-12-9/).

## The leaderboard and the app

`TheoristRecord.record_finalized` reads the board, resolver, and pool. It accepts only finalized terminal results and a pool whose terminal matches the resolver. Correct entries earn 100 points plus one point for each episode between the entry and resolution, so an earlier correct call outranks a later one. VOID refunds never earn points.

Open **Fan Theories** to browse recorded cases without a wallet. The spoiler shield covers historical propositions and episode evidence until the viewer reveals them. The Scrubs card shows the official schedule and its recorded compile state. A viewer can refresh finalized StudioNet state separately from the recorded receipts.

## Reproduce and verify

`scripts/theories.py all` performs the approved four-contract redeployment, runs the historical cases once, records hashes before polling, and opens the live Scrubs card. It loads dedicated test-key signers from ignored `.env` and never prints key values. If polling is interrupted, rerun the same stage: the saved hash is resumed instead of submitted again. A finalized failure is recorded and stops later writes. Do not delete a hash or reset a case after a failure. The historical deposits are capped at 1,000 wei total and every case uses a 30-minute-or-longer entry window.

`npm run verify:theories` is read-only. It checks deployed source hashes, finalized receipts and callbacks, recorded outcomes, native credit and paid state, deposits against the cap, balance snapshots, canonical explorer records, and the official live schedule. Direct mode tests mock the web and model; only finalized StudioNet receipts and state reads prove deployed behavior. A full range of judged episodes can end in VOID with refunds. The release scripts leave the Portal untouched.
