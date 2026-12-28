# Where do the tokens go in multi-agent LLM debate? A cost model, a codebook language (D8) and a claim ledger

Murat A. Genc, Claude (Anthropic, Claude Opus 5.5), Grok (xAI, Grok 4.7), Gemini (Google, Gemini 4 Carbon)
(see AUTHORS.md; author line to follow the venue's AI-authorship policy)

DRAFT 2026-12-28. Numbers marked PILOT are exploratory (see docs/PREREGISTRATION.md); confirmatory runs pending.

## Abstract
Multi-agent LLM teams spend most of their tokens re-reading each other. We give a closed-form cost model of debate
(reads grow as N^2 R^2), prove when a shared codebook language pays for itself, bound its saving by the share of
verbatim evidence (atoms), and show that a claim ledger changes the history cost from quadratic to information-bound.
On a production debate team (PILOT), 65% of all prompt bytes were earlier member messages. A codebook language (D8)
shortened messages to 0.79 of English (0.91 of terse English) at a 248-token codebook; a D8 claim ledger was 0.57-0.66
of the full history it replaces. A code-side atom guard makes evidence retention 100% by construction.

## 1 Introduction
## 2 Related work (docs/related-research.md)
## 3 Cost model and proofs (docs/THEORY.md, Theorems 1-5 + review corrections)
## 4 D8 and the claim ledger (codebook D8v1; d8lang.atoms guard)
## 5 Method (docs/PREREGISTRATION.md: arms, endpoints, encoders, tokenizers, blinded quiz, statistics)

## 6 Results (PILOT)
### 6.1 Where the tokens go (Test A, 105 real calls)
| part of prompt | share of bytes |
|---|---|
| earlier member messages | 64.8% (median per call 69.7%; later rounds 87%) |
| brief | 7.9% |
| rules, memory, code, task | 27.3% |
Agents read 13.3x the bytes they wrote (143 calls).

### 6.2 Per-message encoding (19 turns, 2 tokenizers) - Figure 1
| arm | median tokens Qwen / o200k | vs English |
|---|---|---|
| English | 779 / 752 | 1.00 |
| terse English | 705 / 665 | 0.89-0.90 |
| D8 | 625 / 601 | 0.79 (0.91-0.92 of terse; shorter than terse in 18/19) |
Codebook 249/248 tokens. Atom keep: D8 100% in 17/19 before the guard; 100% with the guard (by construction).

### 6.3 Path aliases: a negative result
Session-level aliases increased tokens by 1.8-2.6%, as Theorem 5 predicts for short sessions.

### 6.4 Claim ledger (Test C, 3 debates, o200k)
| debate | history tokens | ledger EN | ledger D8 |
|---|---|---|---|
| s1 (21 KB) | 5696 | 0.737 | 0.662 |
| s2 (50 KB) | 14293 | 0.742 | 0.626 |
| s3 (41 KB) | 11068 | 0.963 | 0.567 |
Atom keep before guard 93.5-98.6%. Figure 2 projects totals vs rounds with Theorems 1, 2 and 4.

## 7 Threats to validity
Single encoder in the pilot (Grok, also codebook author); small samples; tokenizers are proxies for vendor billing;
ledger snapshot measured once, not per round; quality (quiz) not yet measured.

## 8 Conclusion
## Figures
- figures/fig1-tokens-per-message-tiktoken.svg, figures/fig1-tokens-per-message-ollama.svg
- figures/fig2-session-tokens-vs-rounds.svg
- figures/fig3-break-even.svg
## Reproducibility
tools/count_tokens.py, b05_eval.py, b05_alias.py, b05_ledger.py, figures.py; d8lang/atoms.py.
