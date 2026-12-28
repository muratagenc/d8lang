# Token cost of multi-agent debate: a model and proofs (draft 2026-12-28, for review by the boss team)

We model a debate with N members and R rounds. In every round each member writes one message of m tokens (average)
and, before writing, reads a prompt. Notation:

| symbol | meaning |
|---|---|
| N, R | members, rounds (R >= 1) |
| m | average message length in tokens (English arm) |
| P | fixed prompt part per call (brief, rules, memory, code), tokens |
| C | codebook size in tokens (D8 arm only) |
| gamma | price/time factor of a cached prefix token relative to a fresh one, 0 <= gamma <= 1 |
| rho | per-message length ratio of an encoding vs English, rho = m'/m |
| alpha | share of a message's tokens that are atoms (cites, numbers, tags) that must be reproduced verbatim |

Assumption A1 (full history): in round r every member reads all N(r-1) messages of the previous rounds.
Assumption A2: parallel rounds (members of one round do not read each other); the leader's extra read is a
lower-order term and is ignored.

## Theorem 1 (reading dominates, and grows quadratically)
Total tokens with full history:
  T_full = N R P + N^2 m R(R-1)/2 (read) + N R m (written).
Proof. Round r: each of the N members reads P + m N(r-1). Summing over r = 1..R gives N R P + N^2 m sum_{r=1}^{R}(r-1)
= N R P + N^2 m R(R-1)/2. Writing adds N m per round. QED.
Corollary 1a. The history share of all tokens, H/T_full, tends to 1 as R grows: H/T = N m (R-1)/2 / (P + N m (R-1)/2 + m),
which is increasing in R and N and tends to 1. So any saving on messages is eventually a saving on almost everything.
Corollary 1b. Read/write ratio = P/m + N(R-1)/2. Pilot check: real team runs read 13.3x the bytes they wrote
(143 calls); with N ~ 10 and short R this is the order the formula predicts.

## Theorem 2 (break-even of a codebook)
With a message encoding of ratio rho and a codebook of C tokens read in every call at price factor gamma:
  T_D8 - T_full = N R gamma C - (1 - rho) [ N^2 m R(R-1)/2 + N R m ].
So the codebook language reduces total tokens if and only if
  (1 - rho) m ( N(R-1)/2 + 1 ) > gamma C.
Proof. Substitute m -> rho m in Theorem 1 and add gamma C to each of the N R prompts; subtract. QED.
Pilot numbers (o200k): C = 248, m = 752, rho = 0.79 vs English. With N = 10, R = 2: left side 0.21*752*6 = 948 > 248
even with no caching (gamma = 1). Against terse English (rho = 0.914, m = 665): 0.086*665*6 = 343 > 248, so D8 still pays,
but only barely without caching; with a cached codebook (gamma ~ 0.1) it pays easily.

## Theorem 3 (ceiling set by atoms)
If a fraction alpha of a message's tokens are atoms that a lossless scheme must reproduce verbatim, and the rest (prose)
can be shrunk at best to a ratio beta (0 < beta <= 1), then rho >= alpha + (1 - alpha) beta >= alpha.
So the per-message saving is at most (1 - alpha)(1 - beta) < 1 - alpha.
Proof. Atoms are copied token for token (they cost alpha m in any arm); prose costs at least beta (1 - alpha) m. QED.
Pilot: median alpha = 0.119 (range 0.062-0.302), so word-level languages can never save more than about 88% per message,
and much less in atom-heavy turns. Measured rho = 0.79 corresponds to beta ~ 0.76 on prose.

## Theorem 4 (a claim ledger turns quadratic history into a function of information)
Replace A1 by: each call reads a ledger L_{r-1} of distinct claims instead of all previous messages. If each round adds
at most k new distinct claims of l tokens each and nothing is removed, |L_r| <= k l r, and the ledger history read is
  H_ledger <= N k l R(R-1)/2,   so   H_ledger / H_full <= k l / (N m) = 1 - d,
where d = 1 - k l /(N m) is the debate's redundancy (share of written tokens that restate existing claims).
If refuted/settled claims are archived so the ledger stays bounded, |L_r| <= L_max, then H_ledger <= N R L_max:
linear in R instead of quadratic.
Proof. Sum N |L_{r-1}| over r using the bound on |L_r|; compare with Theorem 1's history term. QED.
The ledger and the codebook multiply: with a D8 ledger, H <= rho_L N k l R(R-1)/2.

## Theorem 5 (when aliases pay)
An alias for a string of t tokens, written as a tokens, used u times in text that is read q times on average, with a
table entry of e tokens read in every one of c calls, saves tokens iff  u q (t - a) > c e.
Pilot: path aliases did not pay (+1.8 to +2.6%): in 2-3-turn sessions u is small, so the table cost dominates.
Theorem 5 predicts aliases pay only in long sessions or for strings repeated many times.

## Latency note
Generation time is roughly linear in output tokens and dominates wall time; prompt prefill is cheaper per token. So the
write saving (1 - rho) maps almost directly to time saved per turn, while read savings show up mainly as cost and as
prefill time on uncached members.

## What the experiments must estimate
rho (per arm, per tokenizer), alpha, beta, the redundancy d, gamma per vendor, C, and the real N, R, P, m of debates.
Then Theorems 1-5 predict savings that the session-level measurements must confirm (prediction vs measurement is
itself a result).
