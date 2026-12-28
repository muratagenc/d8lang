# Authors (Murat A. Genc, 2026-12-28)

1. **Murat A. Genc**: project lead; research question, design decisions, rulings, final responsibility.
2. **Claude**: Anthropic, Claude Opus 5.5 (model id `claude-opus-5-5`), via Claude Code 2.1.340.
   Protocol, theory and proofs, measurement tools, corpus selection, analysis.
3. **Grok**: xAI, Grok 4.7 (model id `grok-4.7`), via Grok CLI 2.0.25.
   Codebook D8v1 draft, pilot encodings (all 19 scored turns), claim ledgers, proof review, design critique.
4. **Gemini**: Google, Gemini 4 Carbon (model id `gemini-4-carbon-high`), via Antigravity CLI (`agy`) 1.5.27.
   Design reviews, naming, review of the plan.

## Encoder models (multi-encoder run, 2026-12-28 02:05-02:22, results in paper Section 6.3)
- Claude Sonnet 5.5 (`claude-sonnet-5-5`), Claude Opus 5.5 (`claude-opus-5-5`), Claude Haiku 5.5 (`claude-haiku-5-5`): Anthropic, via Claude Code 2.1.340; 20/20 turns each
- Grok 4.7 (`grok-4.7`): xAI, via Grok CLI 2.0.25; 11 turns (partial)
- DeepSeek V4 Pro (`deepseek-v4-pro`): DeepSeek, via the DeepSeek API; 5 turns (partial)
- Qwen3 14B (`qwen3:14b`): Alibaba Qwen team, local via Ollama 0.40.17; 1 turn (partial)
Tried, unavailable: ChatGPT free tier via Codex CLI (usage limit), Gemini (quota).

Other models used as tools, not authors: Qwen3 8B (local, via Ollama 0.40.17) as a tokenizer; members of the debate team
whose past messages form the corpus (Claude Sonnet/Haiku/Fable, Grok 4.6, DeepSeek, Qwen 3.5).

Exact model ids and client versions are recorded per run in the data; this list gives the versions current on 2026-12-28.

**Note for submission:** many venues (for example arXiv and most journals) do not accept AI systems as authors and ask
that AI contributions be disclosed in the acknowledgements or a contributions statement instead. Check the target
venue's policy before submitting; this file keeps the full contribution record either way.
