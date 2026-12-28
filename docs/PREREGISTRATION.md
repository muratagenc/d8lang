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

## Everything we measure (Murat 2026-12-28 01:54: "aim for the actual paper, measure everything we can")
Every item, arm, encoder, tokenizer and model call is logged as one JSON row (raw data released where not private).

Size and cost
- tokens per tokenizer family: input, output, thinking/reasoning, cache-read, cache-write (where the vendor reports them)
- bytes and characters; tokens per byte (tokenizer efficiency of each arm)
- codebook / ledger / alias-table overhead, charged per call that carries it
- money cost per call at published list prices (dated), and subscription-usage units where that is all we get
- local compute for local models: prompt-eval and generation time, tokens/s, CPU/GPU time, peak RAM

Speed
- wall time per call, per round, per completed debate; time to first token where the client exposes it
- prefill vs decode time (local models report both)

Fidelity
- atom keep-rate by type: file:line cites, numbers, identifiers, tags, negations (each separately)
- round-trip: a DIFFERENT model decodes D8 back to English; semantic match vs the original (judge + exact atom diff)
- meaning drift over rounds (does a claim's wording/status change as it is re-encoded)
- hidden-content check: anything in D8 not present in its English line (interpretability / steganography risk)

Quality of the team's work
- comprehension quiz from each arm's text (blinded judge), per question type
- decision agreement: does the team reach the same decision/verdict per arm; vote margins; dissent rate
- task outcome where it exists: tests pass, review verdict, bench result
- error rates: parse errors, fallbacks to English, retries, member drops

Usability and learning
- zero-shot vs few-shot: how many examples a model needs to write valid D8
- per-model/vendor validity rate (who can and cannot use it)
- encoder variance: same item encoded by 3+ models, spread of token counts
- content breakdown: share of each message that is atoms vs prose (explains where savings can and cannot come from)
- human readability: time and accuracy for a person reading the English vs the ledger (small, optional)

Context of every number
- exact model ids, client versions, tokenizer versions, codebook hash, date/time, network conditions noted
