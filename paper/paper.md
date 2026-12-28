# Where do the tokens go in multi-agent LLM debate? A cost model, a codebook language (D8) and a claim ledger

Murat A. Genc · Claude (Anthropic, Claude Opus 5.5) · Grok (xAI, Grok 4.7) · Gemini (Google, Gemini 4 Carbon)

**Technical report v0.1, 2026-12-28.** Pilot study. All data, code and the study protocol: [github.com/muratagenc/d8lang](https://github.com/muratagenc/d8lang) (MIT). The confirmatory study follows the pre-registered protocol (docs/PREREGISTRATION.md); results here are exploratory and labelled as such.

## Abstract
Teams of LLM agents that debate spend most of their tokens re-reading each other. We give a closed-form token-cost model of multi-agent debate in which history reads grow with the square of members and rounds; prove when a shared codebook language pays for its own cost; bound any lossless encoding's saving by the share of verbatim evidence ("atoms": citations, numbers, tags); and show that a claim ledger replaces the quadratic history term with one bounded by new information. On a production debate team of 8-11 heterogeneous models, earlier member messages were 65% of all prompt bytes (87% in later rounds). A compact codebook language, D8, encoded real debate turns at 0.72-0.84 of English tokens with three Claude models and Grok (0.86-0.94 of a strong terse-English control), with a 248-token codebook; for DeepSeek and a local Qwen model (few turns) D8 was no shorter than terse English, so the gain depends on the encoder. A claim ledger written in D8 was 0.57-0.66 of the history it replaces. A code-side atom guard restores every citation, number and tag the encoder dropped, so their retention is 100% by construction, at a small token cost reported per encoder. Path aliases, in contrast, increased tokens, as the model predicts for short sessions.

## 1 Introduction
Multi-agent debate (MAD) improves some answers but is expensive, and several studies find it does not beat cheaper baselines at equal compute. Most work on efficiency changes who talks (sparse topologies, pruning) or compresses prompts. We ask a narrower question with practical stakes for open-source agent teams: **how much can the language agents use with each other save, and where is the ceiling?** Our contributions:
- a token-cost model of debate with five results (Section 3), each verified by proof tests and, where pilot data exist, compared with measurements;
- D8, a small, human-auditable codebook language, and an atom guard that makes loss of citations, numbers and tags impossible by construction (negations are counted, not guarded) (Section 4);
- measurements on a real, heterogeneous debate team, including a terse-English control, several encoder models and two tokenizer families (Section 6);
- a negative result (aliases) explained by the model;
- an open, pre-registered protocol and all tooling (MIT).

## 2 Related work
**Compact formats between agents.** AutoForm lets agents choose non-natural-language formats and reports up to 72.7% fewer tokens on HotpotQA but weak transfer between models (arXiv 2402.18439). Agora negotiates hash-referenced protocols with a setup cost that pays off after reuse (arXiv 2410.11905); our codebook is the same kind of fixed cost and Theorem 2 gives its break-even. **Terse reasoning.** Chain of Draft (arXiv 2502.18600), Concise CoT (arXiv 2401.05618), Sketch-of-Thought (arXiv 2503.05179) and token budgets (TALE, arXiv 2412.18547) shorten single-agent reasoning; they motivate our terse-English control, which any language must beat. Chain of Draft also shows that token savings shrink into smaller latency savings. **Prompt compression.** LLMLingua-2 (ACL Findings 2024) shows black-box models read compressed text. **Debate efficiency.** Sparse topologies (Findings of EMNLP 2024), S2-MAD (NAACL 2025) and AgentPrune (ICLR 2025) cut tokens by changing communication structure; this is orthogonal to and combinable with ours. Du et al. (arXiv 2305.14325) found summarizing peers' answers can help accuracy; Zhang et al. (arXiv 2502.08788) and Smit et al. (arXiv 2311.17371) report negative MAD results and argue for cost-matched reporting. **Agent communication languages.** KQML and FIPA-ACL standardized speech acts and were criticized for unverifiable mentalistic semantics; public-commitment semantics was the proposed fix (Singh 1998). D8's claim/cite/vote acts over an id ledger are of that kind. Modern protocols (MCP, A2A) standardize transport, not content. **Oversight.** Opaque agent languages raise steganography concerns (arXiv 2402.07510, arXiv 2310.18512); D8 is designed to be decodable and auditable (Section 4).

## 3 Cost model
N members, R rounds, average message length m tokens, fixed prompt part P per call, codebook C tokens, per-message encoding ratio ρ, atom share α. Full proofs and the review corrections are in docs/THEORY.md.

**Theorem 1 (reading dominates).** With full history and parallel rounds, total tokens T = NRP + N²mR(R−1)/2 + NRm. The history share tends to 1 as R grows; read/write ratio = P/m + N(R−1)/2. With sequential rounds (members also read earlier members of the same round) history reads gain RmN(N−1)/2.

**Theorem 2 (codebook break-even).** A codebook language with ratio ρ and codebook C carried in every call reduces total tokens iff (1−ρ)·m·(N(R−1)/2 + 1) > C. Cost break-even replaces C by its cached price.

**Theorem 3 (atom ceiling).** If a fraction α of tokens are atoms copied verbatim and prose shrinks at best to β, then ρ ≥ α + (1−α)β, so the per-message saving is below 1−α (assuming atom token cost is stable under re-tokenization).

**Theorem 4 (ledger).** If each round adds at most k new distinct claims of l tokens and every call reads the ledger instead of the history, history reads ≤ Nkl·R(R−1)/2, a fraction kl/(Nm) = 1−d of full history, where d is the debate's redundancy. If settled claims are archived, history reads are linear in R. Ledger and codebook multiply.

**Theorem 5 (aliases).** An alias of a tokens for a t-token string used u times in text read q times, with a table entry of e tokens in each of c calls, saves tokens iff u(q+1)(t−a) > ce.

## 4 D8, the claim ledger and the atom guard
D8 is a line-oriented ASCII language: one act per line (role, claim, cite, agree, gate, vote, keep, note …), a fixed codebook of short operators, and verbatim atoms. The codebook (≈248 tokens) is carried in the prompt prefix. A **claim ledger** lists each distinct claim once with an id (#c1 …), holders, status (agreed, disputed, open, refuted) and its atoms. The **atom guard** (d8lang.atoms.guard) compares the source and the encoding in code and appends any missing atom on a KEEP line, so retention of these atoms is 100% regardless of which model encodes (negations and paraphrased meaning are not covered by the guard and are checked separately); its cost is exactly the missing atoms' tokens. Because every D8 line has an English reading, D8 stays auditable by people and other models.

## 5 Method
**Corpus.** 20 real member turns from 8 debates (drawn from 149 candidate turns in 16 result files) of a production team (dtv7), chosen by a fixed sha256 order, 5 per length quartile (median 2,960 bytes); 19 scored in the first encoding. The debates are internal software-engineering debates and are not released; hashes and statistics are. **Arms.** English (as written), terse English (fixed brevity instruction keeping all facts and atoms), D8. **Encoders.** One fixed prompt (tools/encode.py) for every encoder model. **Tokenizers.** OpenAI o200k_base (tiktoken) and Qwen3 (via Ollama prompt-eval counts). **Atoms.** file:line citations, numbers and bracket tags, checked by regular expressions; negations counted. **Read share (Test A).** 105 logged model calls matched to their debates; prompt bytes split into prior member messages, brief and the rest. **Ledger (Test C).** Three debates (21-50 KB of member messages) turned into a ledger in terse English and in D8; tokens and atoms compared with the full history.

## 6 Results (pilot)
### 6.1 Where the tokens go
| part of prompt | share of all prompt bytes (105 calls) |
|---|---|
| earlier member messages | 64.8% (median per call 69.7%; later rounds 87%) |
| brief | 7.9% |
| rules, memory, code, task | 27.3% |
Agents read 13.3× the bytes they wrote (143 calls), matching Theorem 1 with P/m ≈ 8.

### 6.2 Per-message encoding, first encoder (19 turns)
| arm | median tokens Qwen / o200k | vs English |
|---|---|---|
| English | 779 / 752 | 1.00 |
| terse English | 705 / 665 | 0.89-0.90 |
| D8 | 625 / 601 | 0.79 (0.91-0.92 of terse; shorter than terse in 18/19 turns) |
![Figure 1. Tokens per message by arm for 19 real debate turns (o200k).](figures/fig1-tokens-per-message-tiktoken.svg)

### 6.3 Several encoder models
One fixed prompt, every encoder, o200k tokens, sums over the turns each encoder completed by 02:22 (runs still going for Grok, DeepSeek and Qwen are reported as partial). "D8 + guard" includes the atom guard.
| encoder model | turns | terse / English | D8 / English | D8 + guard / English | D8 + guard / terse + guard | D8 atoms kept before guard (mean; turns at 100%) | guard cost |
|---|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | 20 | 0.902 | 0.799 | 0.802 | 0.889 | 0.974; 14/20 | 0.35% |
| Claude Opus 5.5 | 20 | 0.840 | 0.758 | 0.759 | 0.903 | 0.987; 17/20 | 0.11% |
| Claude Haiku 5.5 | 20 | 0.843 | 0.724 | 0.727 | 0.861 | 0.966; 13/20 | 0.38% |
| Grok 4.7 (partial) | 11 | 0.899 | 0.841 | 0.841 | 0.936 | 1.000; 11/11 | 0% |
| DeepSeek V4 Pro (partial) | 5 | 0.843 | 0.856 | 0.858 | 1.017 | 0.993; 4/5 | 0.22% |
| Qwen3 14B, local (partial) | 1 | 0.774 | 0.823 | 0.841 | 1.062 | 0.900; 0/1 | 2.22% |
D8 beat terse English for all three Claude models and for Grok (by 6-14%), but not for DeepSeek or the local Qwen model in their completed turns, where D8 was as long as or longer than terse English. **The saving depends on the encoder model**, which agrees with AutoForm's finding that formats transfer poorly between models; the confirmatory study must report per-encoder results.
![Figure 4. Tokens relative to English by encoder model (o200k).](figures/fig4-encoders.svg)

### 6.4 Claim ledger
| debate | history tokens (o200k) | ledger, terse English | ledger, D8 | atoms kept EN / D8 (before guard) |
|---|---|---|---|---|
| s1 (21 KB) | 5,696 | 0.737 | 0.662 | 98.6% / 98.6% |
| s2 (50 KB) | 14,293 | 0.742 | 0.626 | 93.5% / 96.1% |
| s3 (41 KB) | 11,068 | 0.963 | 0.567 | 97.5% / 96.7% |
These are single snapshots; by Theorem 4 (not yet measured per round) the ledger's advantage grows with every round, because the history is re-read each round while the ledger grows only with new claims.
![Figure 2. Total tokens per debate vs rounds predicted by Theorems 1, 2 and 4 with pilot parameters (N = 10).](figures/fig2-session-tokens-vs-rounds.svg)

### 6.5 Aliases: a negative result
Per-session path aliases raised total tokens by 1.8-2.6% across arms (o200k), as Theorem 5 predicts when strings are reused only a few times per session.
![Figure 3. Theorem 2 break-even: D8 saving per call vs codebook cost (R = 2, uncached).](figures/fig3-break-even.svg)

## 7 Discussion
Language-level compression is real but bounded: atoms cap it (Theorem 3) and a strong terse-English control already takes about half of the available saving. The larger lever is **what agents re-read**: history is two thirds of all input and grows quadratically, so a claim ledger, which removes restatement and keeps only claims, attacks the dominant term, and D8 multiplies on top of it. In practice the three combine: a ledger written in D8, protected by the atom guard.

## 8 Limitations
Pilot sizes are small (19-20 turns, 3 ledgers). The first encoder (Grok) also drafted the codebook; Section 6.3 adds independent encoders, three of which are from one vendor, and three runs were partial at publication. Tokenizers are proxies for each vendor's billing. Answer quality (blinded comprehension quiz, decision agreement) and wall time are specified in the protocol but not yet measured. The corpus comes from one team and one domain (software engineering). Ledger measurements are snapshots, not per-round.

## 9 Conclusion
Most of a debate team's tokens are spent re-reading. A codebook language saves a bounded, predictable share of each message; a claim ledger changes the shape of the cost. Both are cheap to adopt, model-agnostic, and auditable. All code, data descriptions and the protocol are open (MIT).

## Contributions and acknowledgements
Murat A. Genc led the project and made all research decisions. Claude (Opus 5.5) wrote the protocol, theory, tools and analysis; Grok (4.7) drafted the D8 codebook, produced the first encodings and ledgers and reviewed the proofs; Gemini (4 Carbon) reviewed the design. Encoders in Section 6.3: Claude Sonnet 5.5, Claude Opus 5.5 and Claude Haiku 5.5 (Anthropic), Grok 4.7 (xAI), DeepSeek V4 Pro (DeepSeek) and Qwen3 14B (Alibaba Qwen team, run locally). Tokenizers: OpenAI o200k_base and Qwen3. ChatGPT (free tier, usage limit) and Gemini (quota) were tried and unavailable during the multi-encoder run. Full record: paper/AUTHORS.md. Model ids and client versions are logged with every run.


## References
1. Chen et al. Beyond natural language: LLMs leveraging alternative formats for enhanced reasoning and communication (AutoForm). arXiv:2402.18439.
2. Marro et al. A scalable communication protocol for networks of large language models (Agora). arXiv:2410.11905.
3. Xu et al. Chain of Draft: thinking faster by writing less. arXiv:2502.18600.
4. Renze & Guven. The benefits of a concise chain of thought. arXiv:2401.05618.
5. Aytes et al. Sketch-of-Thought. arXiv:2503.05179.
6. Han et al. Token-budget-aware LLM reasoning (TALE). arXiv:2412.18547.
7. Pan et al. LLMLingua-2. Findings of ACL 2024.
8. Li et al. Improving multi-agent debate with sparse communication topology. Findings of EMNLP 2024.
9. Zeng et al. S2-MAD: breaking the token barrier in multi-agent debate. NAACL 2025.
10. Zhang et al. Cut the crap: an economical communication pipeline for LLM-based multi-agent systems (AgentPrune). ICLR 2025.
11. Du et al. Improving factuality and reasoning in language models through multiagent debate. arXiv:2305.14325.
12. Zhang et al. If multi-agent debate is the answer, what is the question? arXiv:2502.08788.
13. Smit et al. Should we be going MAD? A look at multi-agent debate strategies for LLMs. arXiv:2311.17371.
14. Singh. Agent communication languages: rethinking the principles. IEEE Computer, 1998.
15. Motwani et al. Secret collusion among generative AI agents. arXiv:2402.07510.
16. Roger & Greenblatt. Preventing language models from hiding their reasoning. arXiv:2310.18512.
17. Petrov et al. Language model tokenizers introduce unfairness between languages. arXiv:2305.15425.
18. Miller. Adding error bars to evals. arXiv:2411.00640.
Author names and titles to be checked against each source before the confirmatory version.

## Appendix A: mathematical proofs
Notation: N members, R rounds, m message tokens, P fixed prompt tokens per call, C codebook tokens, γ cached-price factor,
ρ encoding ratio, α atom share, β prose ratio. Assumption A1: every call reads all earlier messages. A2: parallel rounds.

### Theorem 1 (reading dominates, and grows quadratically)
Total tokens with full history:
  T_full = N R P + N^2 m R(R-1)/2 (read) + N R m (written).
Proof. Round r: each of the N members reads P + m N(r-1). Summing over r = 1..R gives N R P + N^2 m sum_{r=1}^{R}(r-1)
= N R P + N^2 m R(R-1)/2. Writing adds N m per round. QED.
Corollary 1a. The history share of all tokens, H/T_full, tends to 1 as R grows: H/T = N m (R-1)/2 / (P + N m (R-1)/2 + m),
which is increasing in R and N and tends to 1. So any saving on messages is eventually a saving on almost everything.
Corollary 1b. Read/write ratio = P/m + N(R-1)/2. Pilot check: real team runs read 13.3x the bytes they wrote
(143 calls); with N ~ 10 and short R this is the order the formula predicts.

### Theorem 2 (break-even of a codebook)
With a message encoding of ratio rho and a codebook of C tokens read in every call at price factor gamma:
  T_D8 - T_full = N R gamma C - (1 - rho) [ N^2 m R(R-1)/2 + N R m ].
So the codebook language reduces total tokens if and only if
  (1 - rho) m ( N(R-1)/2 + 1 ) > gamma C.
Proof. Substitute m -> rho m in Theorem 1 and add gamma C to each of the N R prompts; subtract. QED.
Pilot numbers (o200k): C = 248, m = 752, rho = 0.79 vs English. With N = 10, R = 2: left side 0.21*752*6 = 948 > 248
even with no caching (gamma = 1). Against terse English (rho = 0.914, m = 665): 0.086*665*6 = 343 > 248, so D8 still pays,
but only barely without caching; with a cached codebook (gamma ~ 0.1) it pays easily.

### Theorem 3 (ceiling set by atoms)
If a fraction alpha of a message's tokens are atoms that a lossless scheme must reproduce verbatim, and the rest (prose)
can be shrunk at best to a ratio beta (0 < beta <= 1), then rho >= alpha + (1 - alpha) beta >= alpha.
So the per-message saving is at most (1 - alpha)(1 - beta) < 1 - alpha.
Proof. Atoms are copied token for token (they cost alpha m in any arm); prose costs at least beta (1 - alpha) m. QED.
Pilot (space-joined atom spans): median alpha = 0.119 (range 0.062-0.302); in-context share 0.090 (0.034-0.220), see review corrections, so word-level languages can never save more than about 88% per message,
and much less in atom-heavy turns. Measured rho = 0.79 corresponds to beta ~ 0.76 on prose.

### Theorem 4 (a claim ledger turns quadratic history into a function of information)
Replace A1 by: each call reads a ledger L_{r-1} of distinct claims instead of all previous messages. If each round adds
at most k new distinct claims of l tokens each and nothing is removed, |L_r| <= k l r, and the ledger history read is
  H_ledger <= N k l R(R-1)/2,   so   H_ledger / H_full <= k l / (N m) = 1 - d,
where d = 1 - k l /(N m) is the debate's redundancy (share of written tokens that restate existing claims).
If refuted/settled claims are archived so the ledger stays bounded, |L_r| <= L_max, then H_ledger <= N R L_max:
linear in R instead of quadratic.
Proof. Sum N |L_{r-1}| over r using the bound on |L_r|; compare with Theorem 1's history term. QED.
The ledger and the codebook multiply: with a D8 ledger, H <= rho_L N k l R(R-1)/2.

### Theorem 5 (when aliases pay)
An alias for a string of t tokens, written as a tokens, used u times in text that is read q times on average, with a
table entry of e tokens read in every one of c calls, saves tokens iff  u q (t - a) > c e.
Pilot: path aliases did not pay (+1.8 to +2.6%): in 2-3-turn sessions u is small, so the table cost dominates.
Theorem 5 predicts aliases pay only in long sessions or for strings repeated many times.

### Latency note
Generation time is roughly linear in output tokens and dominates wall time; prompt prefill is cheaper per token. So the
write saving (1 - rho) maps almost directly to time saved per turn, while read savings show up mainly as cost and as
prefill time on uncached members.


### Review corrections (Grok 4.7, 2026-12-28 02:00) - to be folded into the theorems
1. Theorem 1, sequential rounds (dtv7 default): members of one round also read earlier members of the same round, so
   history reads = N^2 m R(R-1)/2 + R m N(N-1)/2. The leader's synthesis adds about N R m. A transcript cap (60k chars)
   bounds history: past the cap, A1 fails and history reads become linear in R (cap regime).
   Matching the 13.3x pilot read/write ratio at N=10, R=2 needs P/m ~ 8.3 (large fixed prompt), consistent with Test A.
2. Theorem 2: gamma is a PRICE factor; keep two forms. Token break-even: (1-rho) m (N(R-1)/2 + 1) > C.
   Cost break-even: use input price p_in, output price p_out and cached price gamma p_in separately.
   Session totals follow MEANS, not medians: o200k mean English 925, sum(d8)/sum(en) = 0.763, sum(d8)/sum(terse) = 0.875.
   If every D8 message also carries an English form (README option), rho is replaced by rho + 1 for those messages and D8
   never pays; the paper must state that the dual form is off in the D8 arm.
3. Theorem 3 needs a tokenizer-stability assumption (an atom's token cost depends on neighbours under BPE).
   alpha method must be stated: in-context share median 0.090 (0.034-0.220); space-joined spans 0.116 (0.060-0.235).
   Report the in-context value; ceiling ~91%.
4. Theorem 4: k = team-wide new claims per round; d = non-claim share of writes (includes questions and rhetoric).
   The cost of building the ledger (extraction writes) must be added: + E per round.
5. Theorem 5: writes also save u(t-a); total-token test is u(q+1)(t-a) > c e (+ table write).
6. Latency: hidden reasoning tokens and parallel max-of-members wall time are outside (1-rho).
To prove next: sequential-round totals with a cost-weighted break-even under cache prices; the context-cap regime.

## Appendix B: proof tests
Each closed form is also checked by code (tests/test_theory.py, d8lang/theory.py), so an error in algebra fails a test:
- Theorem 1: the closed form equals a brute-force walk over every call, for 150 (N, R, P, m) combinations, parallel and sequential rounds; the history share is shown to rise monotonically and exceed 0.99.
- Theorem 2: the break-even condition agrees with direct simulation on 3,000 random (N, R, m, ρ, C) settings; the pilot settings are checked explicitly.
- Theorem 3: the floor holds for 1,000 random (α, β) and every achievable prose ratio.
- Theorem 4: simulated ledger reads never exceed the bound in 500 random debates; with an archived (bounded) ledger reads double exactly when rounds double (linear, not quadratic).
- Theorem 5: the alias condition agrees with explicit token counting on 3,000 random cases.
- Atom guard: tests/test_atoms.py proves keep-rate becomes 1.0 after the guard and the guard is a no-op on complete encodings.
All 13 tests pass (python3 -m unittest discover -s tests).

## Reproducibility
tools/count_tokens.py, b05_eval.py, b05_alias.py, b05_ledger.py, encode.py, multi_eval.py, figures.py, build_paper.py; d8lang/atoms.py, d8lang/theory.py (tests in tests/: test_atoms.py, test_theory.py).
