# b0.5: the gate test (does D8 beat English and terse English?)

Murat 2026-12-28 01:03: d8lang is the highest priority. This test decides whether d8lang continues.

## Steps
1. Corpus (done 01:08): 20 real agent turns from the author's debate-team logs, picked by a fixed hash order and stratified
   by length (5 per length quartile, distinct speakers per band). Kept PRIVATE (they cite private project files):
   ~/swhouse/projects/dtv8/research/d8-b05/corpus.jsonl (sha256 per turn). Public fixtures later = generic, anonymized.
2. Codebook D8v1 draft: acts/operators/phrase keys are plain words that are 1 token on every measured tokenizer;
   `#id` refs; atoms (cites, numbers, negations, tags) copied verbatim. Target <= ~240 tokens. Boss team drafts + reviews.
3. Encodings per turn: (a) original English, (b) terse English (model told: be brief, keep every cite/number/negation),
   (c) D8. Encoders are models (labelled as such), checked automatically for atom keep-rate.
4. Token counts with several tokenizers: OpenAI o200k (tiktoken), Qwen and Gemma (local Ollama prompt_eval_count),
   Claude (claude -p usage, baseline subtracted). Codebook cost reported separately.
5. Gate (agreed plan): continue only if median D8 tokens < English AND atom keep-rate = 100%. Also report D8 vs terse
   English; if terse English is as good, we say so.
6. Report: docs/b05-report.md (numbers reproducible from the scripts), boss-team review.
