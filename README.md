# d8lang

**A dense language for AI agents to talk to each other, with English kept alongside for humans.**

Status: **v0.1.0, first working codec** (pilot study: see `paper/`). Follow along or open an issue with ideas.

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

## Use

```python
from d8lang import codec, memory, system_prompt

prompt = codec.encode_prompt(english)          # send this to ANY model you like (the library never calls one)
env = codec.finish(english, model_reply)       # checks the reply; fails closed to English
text_for_models = codec.render(env)            # D8 if it passed, else the English
env.to_dict()                                  # {"en": ..., "d8": ..., "version": "D8v1.1", "hash": ..., "problems": [...]}

memory.format_item(memory.Item("#c3", "claim", "cache key misses session id", st="disputed",
                               by=("alice", "bob"), cite=("room.py:812",)))
# -> "#c3 claim cache key misses session id | st disputed | by alice,bob | cite room.py:812"

system_prompt()                                # the block that teaches a model to read D8 (put it in a cached prefix)
```

- **Codebooks** (`d8lang.codebook`): versioned and hashed. D8v1 is the pilot study's codebook, frozen. D8v1.1 adds
  MEMORY forms: one stored item per line with optional fields (status, holders, cites, how it was checked, source,
  expiry).
- **Checks** (`codec.finish`): the reply must be JSON with a `d8` field; every line must start with a codebook word;
  negations and hedges (may, might, could, should, probably) must not be lost;
  the atom guard restores any dropped citation, number or tag; negations must not be lost; D8 must be shorter than the
  English. Any problem means the English is used, and the problem is recorded.
- **Memory forms** (`d8lang.memory`): built and parsed by code, so stored items are always valid D8.

Live check (`tools/live_codec_check.py`, 3 generic messages, 2026-12-28): 9 of 9 encodings by Claude Sonnet, Claude
Haiku and Grok 4.7 passed with the final codec, after two fixes found by this check (lines may start with operators; a literal "ACT"
prefix is removed). D8 was 0.75-0.90 of the English bytes (after the hedge check was added; 0.72-0.86 before it).

Still planned: a multi-tokenizer cost tool and a public benchmark (dense vs English vs terse English).

## Related research
Prior work on compressed agent communication (AutoForm, LLMLingua, latent communication, agent protocols such as MCP and
A2A) is summarized in `docs/`. d8lang lives *inside* message payloads; it does not replace transport protocols.

## License
MIT. See `LICENSE`.
