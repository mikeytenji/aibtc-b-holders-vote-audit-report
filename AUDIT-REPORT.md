# B holders vote audit — snapshot, TERMS/post-mortem numbers, b-blocks-vote.clar

Bounty: `mxqjnwp5cb9b3af30bf0` (6,000 sats, single winner). Repo audited:
`Rapha-btc/b-blocks-vote` @ `22efd1e`. Contract source sha256
`df592a83f6317fb8e128bfbcb49b1c35ce7879fce19e8d6ab578b7b26ea8ad4a`,
`snapshot/voters.json` sha256
`188edbdf617221410bd514a174785347b94ae91fb45904d9968614edbfd96b50`.
Contract is **not deployed yet** (Hiro `/v2/contracts/source/SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22/b-blocks-vote`
→ 404, checked 2026-12-17).

Method: independent recomputation from the repo files (`verify.py`, included),
Hiro API balance reads at `until_block=9738858`, Hiro tx events for the four
buyback txs, the fak.fun frontend bundle (post-mortem ledger data + vote UI),
and clarinet-sdk simnet execution of the exact contract source
(`sim/vote-test.mjs`, output in `sim/vote-test-output.txt`).
23 prior entries were read first; everything they claimed is credited below and
not re-claimed.

## Verdict

Snapshot and buyback numbers verify exactly. No exploitable vote-mechanics bug.
The one finding I add is about the audit-to-deploy gap (N-1): nothing binds the
deployed contract to the audited commit, and the signed TERMS binds neither the
destination (already reported) nor the snapshot/quorum/code. Everything else
material was reported first by prior entries (credited in §5).

## 1. Snapshot (block 9,738,858) — verified

Recomputed from `snapshot/voters.json`, `snapshot/holders.json`,
`snapshot/excluded.json`, and the generated contract (`verify.py`):

- 805 voters, 0 duplicates, min entry 138 B, sum of points
  **50,485,378,492,292,923 = TOTAL_POINTS** exactly.
- Contract rows parsed out of `b-blocks-vote.clar` itself: 805 rows, same sum,
  row-for-row identical to `voters.json`, no extras.
- Eligible 5,873 holders sum 505,145,939.63045441 B; excluded 9 sum
  494,854,060.36954559 B; total = 1,000,000,000 B = supply exactly.
- Eligible holders ≥100 B = exactly the 805 voters; none missing, none extra;
  no excluded address appears in the voter list.
- On-chain spot re-reads at `until_block=9738858` (Hiro balances): top-5 voters
  and 5 spread rows all match contract points exactly (10/10; Hiro rate-limited
  further reads — full 805/805 re-reads were already done by prior entries
  `mxqkh9r8`, `mxqle8ci`, `mxqn0ezo`, credited).
- Contract source is 63,594 bytes; template diff is only the four generated
  substitutions (snapshot block, TOTAL_POINTS, holder count, voter rows).

**No post-drain vote buying at the top (new check).** The top-3 voters'
B balances are byte-identical at the drain-start block 9,651,451, at the first
buyback block 9,707,743, and at the snapshot 9,738,858:

| voter | 9,651,451 | 9,707,743 | 9,738,858 |
|---|---|---|---|
| SMAQBT70…JPP (8.621%) | 43,524,199.15003188 B | same | same |
| SPWK34YZ…VYF (8.220%) | 41,501,469.76514883 B | same | same |
| SP4BFY10…6B (7.636%) | 38,549,683.46636803 B | same | same |

So the decisive weights predate the drain; nobody bought cheap post-drain B
into a top position before the snapshot.

## 2. TERMS / post-mortem numbers — buyback exact, rest credited

- Arithmetic: 6,927,171 − 304,000 − 884,673 = **5,738,498** exact;
  2,291.9 × 386 = 884,673.4, TERMS floors by 0.4 sat. TERMS is 337 chars,
  fits `string-ascii 500`.
- Buyback re-read from Hiro tx events (full txids from the post-mortem ledger
  in the fak.fun bundle): 100,000 + 45,000 + 82,000 + 77,000 = **304,000 sats**
  out of white-hat-3.btc `SP2SD2W4A…`; B received
  6,738,681,006,216,167 + 10,026,806,270,762,423 + 8,087,785,536,427,754 +
  3,753,392,346,487,541 = 28,606,665,159,893,885 units =
  **286,066,651.59893885 B**. TERMS' 286,066,651 B is the floor (0.599 B
  uncovered). Bot C's snapshot balance 286,566,651.60978129 B = buyback +
  500,000.01084244 B pre-held.
- Ledger rows extracted from the fak.fun bundle confirm the approx flags:
  white-hat.btc B row 4,575,897 sats / 1,198.3 STX approx, white-hat.id
  352,136 / 144.7 approx, white-hat-3.btc 1,999,138 / 948.9 exact.
  The recovered/gas figures being estimates frozen as exact, the −246,604-sat
  B-pool residual, the exact per-cycle net 6,750,950 (overstatement 176,221),
  and gas verifying exact at 2,291.90 STX were all reported first
  (`mxqjt7qr`, `mxqk6ubo`, `mxqkwysq`, `mxqle8ci`, `mxqnmdpu`) — credited,
  not re-claimed. I did not independently rescan the ~20k recovery cycles.
- Bots' B surplus over TERMS (308,282,613.28 B held vs 286,066,651 B sent,
  surplus 22,215,962.28 B) was reported first by `mxqkqecv` — credited.

## 3. Contract — mechanics sound (simnet executed)

Deployed the exact source in clarinet-sdk simnet (Clarity 7) and executed:
top-1 YES counted at full points; second vote `(err u101)`; wrong TERMS
`(err u103)`; top-2 NO counted; non-holder `(err u100)`; after mining 1,008
burn blocks `ended: true`, `passed: true` for top-1 YES vs top-2 NO
(turnout 16.84% ≥ QUORUM u5048537849229392, yes > no); late vote `(err u102)`.
`VOTE_END = deploy burn height + 1008` (simnet: u1010 at burn height 2).
`contract-caller` blocks proxy voting; `map-insert` blocks double votes;
counters only move inside the insert-gated branch, so they cannot drift.
No overflow path (points ≤ supply 1e17 ≪ uint128).

Governance properties already reported and credited: QUORUM counts YES+NO so
just over 5% YES can pass (`mxqkvqlf`); top-2 alone meet quorum (`mxql8yta`,
`mxqle8ci`); 8 contract principals + burn address hold 1,031,895.96 dead
points (0.2044%) inflating QUORUM by 103,189.60 B (`mxqjt7qr`, `mxqjt9kw`,
`mxqkqecv`); DESTINATION is still the old multisig with a TODO and TERMS never
names it (`mxqjvc60`, `mxqjwbp7`, `mxqle8ci`, others); NO voters must sign the
YES-worded TERMS (`mxqjvc60`); empty voting / stale snapshot (`mxqk89gv`);
100 B cutoff disenfranchises 5,068 dust holders (`mxql8yta`); excluded.json
amounts are not a block-9,738,858 snapshot, off by ±21,351.80657593 B
cancelling (`mxqlb4j8`); snapshot.mjs does not pin the block (`mxqk89gv`,
`mxqkvqlf`, `mxqn0ezo`); excluded.json lists 9 of 18 excluded principals
(several entries).

## 4. New findings

### N-1 (Medium, process): nothing binds the deployed contract to this audit

The contract is not deployed. When it is, the deployer
(`SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22` — the B deployer, itself an excluded
voter, and the wallet that funded the white-hat bots) deploys by hand, and:

- TERMS, the only text a voter signs, contains no destination address
  (credited above), **no snapshot block, no TOTAL_POINTS/QUORUM, and no code
  hash**. A deployed contract with a different voter list, different quorum,
  or different DESTINATION but the same TERMS string produces identical
  wallet prompts.
- The fak.fun vote UI hardcodes the contract id
  `SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.b-blocks-vote` and a fallback TERMS
  string (verified byte-identical to the contract TERMS today), reads
  `get-terms`/`get-result` live, and displays the on-chain `destination`.
  It does **not** verify the deployed source against the audited commit —
  no sha256 of `b-blocks-vote.clar` is published in the repo, the bounty, or
  the UI. A voter who trusts the UI cannot tell whether the snapshot they
  are voting under is the audited 805-wallet list.
- Fix is cheap and should land before deploy: after replacing DESTINATION,
  publish the final source sha256 (audited source today:
  `df592a83…ad4a`) in the repo + post-mortem, and have the UI fetch
  `/v2/contracts/source/...` and compare (or at minimum display
  destination + snapshot-block + total + quorum from `get-result` next to
  the TERMS, which it partially does for destination only).

This is the same trust gap as the DESTINATION TODO, one level up: the audit
bounty verifies a commit, but voters will vote on whatever gets deployed
under that contract id.

### N-2 (Info): UI destination fallback text

Until `get-result` succeeds, the UI shows destination as "new B community
multisig (pending)" while the audited contract's DESTINATION is the old
multisig `SM2JTZ2DHHQFS6J3KVFTPCV72MCN0C03J2ZH6K039`. Display-only; voting is
disabled until the on-chain TERMS read succeeds, and the vote tx itself uses
the on-chain TERMS with post-condition mode deny. No funds at risk, but the
fallback label should not assert "new multisig" before the deployed contract
proves it.

## 5. Dedup / credits

Read all 23 prior submissions first. Credited, not claimed: dead contract
points + burn address and corrected quorum (mxqjt7qr, mxqjt9kw, mxqkqecv,
mxqn0ezo); approx ledger numbers frozen in TERMS + −246,604 residual
(mxqjt7qr, mxqk6ubo, mxqjwbp7, mxqn0ezo); exact recovered overstatement
176,221 (mxqle8ci) and its reconciliation (mxqnmdpu); gas exact + Kraken rate
window (mxqkwysq, mxqkh9r8); DESTINATION old multisig / unnamed in TERMS
(mxqjvc60, mxqjwbp7, mxqle8ci, mxqn0ezo, mxqoftmt); quorum YES+NO >5% pass
(mxqkvqlf); concentration / top-2 quorum (mxql8yta, mxqk89gv); cutoff
disenfranchisement (mxql8yta); excluded.json height defect (mxqlb4j8);
snapshot.mjs pinning + excluded.json 9/18 (mxqk89gv, mxqkvqlf, mxqn0ezo,
mxqk70p2); first buyback into drained pool + arb (mxqkh9r8); bots' surplus B
+ deliverability (mxqkqecv); full-holder deploy cost (mxqkh9r8); empty voting
(mxqk89gv).

## 6. Limits of this entry

Balance re-reads: 10/10 sampled (Hiro rate limits; full reads credited to
priors). Excluded-wallet balances at the snapshot block were not re-read
(Hiro timeouts; defect already reported by mxqlb4j8). Recovered-sats and gas
totals were not independently rescanned from the ~20k recovery cycles
(exact figures credited to mxqle8ci / mxqkwysq). Simnet execution used the
exact audited source; mainnet deploy cost was not measured (covered by
mxqkh9r8 N-5).
