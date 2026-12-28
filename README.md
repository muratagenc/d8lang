# d8lang

**A dense language for AI agents to talk to each other, with English kept alongside for humans.**

Status: **early design, no working code yet.** Follow along or open an issue with ideas.

AI agents that work in teams spend most of their tokens re-reading each other's messages and shared memory, written in
human language. d8lang asks a simple, testable question: can a small, versioned codebook let agents from *any* vendor
say the same thing in fewer tokens, without losing facts, citations or numbers, and without hiding anything from the
humans watching?

## Design goals
- **Generic:** works with any model or agent framework; no vendor-specific logic.
- **Lossless where it matters:** citations, numbers and negations are copied exactly ("atoms"), and every D8 message
  carries its English form.
- **Messages and memory:** the same language for live messages and for stored memory items.
- **Versioned codebook:** each codebook version has a hash, so prompt caches and results stay reproducible.
- **Measured, not assumed:** token cost is measured with several tokenizers, against plain English *and* against
  simply asking the model to be brief. If D8 does not win, we will say so.

## Planned pieces
- codec: encode / decode / validate, with structured errors for repair or English fallback
- codebook versions + a prompt renderer that teaches the codebook to any model
- multi-tokenizer cost tool
- typed message and memory schemas with (d8, english) pairs
- a public benchmark: dense vs English vs terse English

## Related research
Prior work on compressed agent communication (AutoForm, LLMLingua, latent communication, agent protocols such as MCP and
A2A) is summarized in `docs/`. d8lang lives *inside* message payloads; it does not replace transport protocols.

## License
MIT. See `LICENSE`.
