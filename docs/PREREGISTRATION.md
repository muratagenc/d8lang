# d8lang study protocol (pre-registration draft, 2026-12-28)

Goal: a publishable answer to "does a codebook language (D8) and/or a claim ledger reduce the tokens multi-agent LLM
teams spend, without losing evidence or answer quality?" A null or negative result is published too.

## Status of current numbers
Everything measured on 2026-12-28 01:00-02:00 is a PILOT (exploratory, used to design this protocol). Pilot data is
reported separately and never pooled with confirmatory data.

## Hypotheses (confirmatory)
- H1: Per message, D8 uses fewer tokens than terse English (strong brevity prompt), at 100% atom keep-rate.
- H2: A claim ledger replacing re-read debate history reduces tokens READ per member call vs full history,
  at 100% atom keep-rate and no loss in answer quality.
- H3: H2 holds whether the ledger is written in terse English or in D8 (D8 adds a further, smaller reduction).

## Primary endpoint
Total tokens read + written per completed debate (whole session), per tokenizer.
Secondary: median tokens per message; wall time; atom keep-rate; answer-quality score; fallback/parse-error rate.

## Arms
English (as written) | terse English (fixed brevity prompt with examples) | D8 | ledger-EN | ledger-D8.
Rounds, members and topology are identical across arms.

## Materials and fairness
- Corpus: real debate turns selected by a fixed hash order, stratified by length; sha256 of every item published.
  Public release uses anonymized/generic debates; private items are described, not released.
- Encoders: at least 3 different models (vendors) each encode every item in every arm; results reported per encoder,
  so no single model's style decides the outcome. The codebook author is not the only encoder.
- Tokenizers: at least 2 independent families (e.g. OpenAI o200k, Qwen); more where available.
- Atoms: file:line cites, numbers, tags checked verbatim by code; negations counted.
- Quality: a held-out judge model answers a fixed question set per debate from each arm's text (comprehension quiz);
  score compared with the English arm. Judge never sees which arm it is (blinded labels).

## Statistics
Paired per item: log token ratios with bootstrap 95% CIs; sign test; Holm correction across H1-H3.
Equivalence (TOST) for quality: margin 5 points. Sample: >= 40 items for per-message tests; >= 12 debates x 3 repeats for
session tests. Exclusion rules fixed in advance: malformed encoder output is re-requested once, then counted as a failure
(not dropped).

## Reproducibility
All scripts in tools/ (count_tokens.py, b05_eval.py, b05_alias.py, b05_ledger.py), versioned codebook with hash,
raw counts and encoder outputs archived, exact model ids and dates logged.
