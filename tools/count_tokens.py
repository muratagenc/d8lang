"""Count tokens for a text with several real tokenizers (no network downloads needed).

Backends:
  ollama:<model>  local Ollama, prompt_eval_count of a raw prompt (num_predict=1)
  claude:<model>  Claude Code CLI usage minus a baseline call. UNRELIABLE (agent loop adds 7-11k varying tokens);
                  kept only for completeness, not used in results
  tiktoken:<enc>  OpenAI tokenizer, if the tiktoken package is installed
Usage: python3 count_tokens.py BACKEND [BACKEND ...] < text
"""
from __future__ import annotations
import json, subprocess, sys, urllib.request
from functools import lru_cache


def ollama(model: str, text: str) -> int:
    body = json.dumps({"model": model, "prompt": text, "raw": True, "stream": False,
                       "options": {"num_predict": 1, "temperature": 0}, "keep_alive": "5m"}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return int(json.load(r)["prompt_eval_count"])


def _claude_raw(model: str, text: str) -> int:
    out = subprocess.run(["claude", "-p", "--model", model, "--output-format", "json", "--tools", "",
                          "--strict-mcp-config"], input=text, capture_output=True, text=True, timeout=600)
    u = json.loads(out.stdout)["usage"]
    return int(u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0))


@lru_cache(maxsize=None)
def _claude_base(model: str) -> int:
    return _claude_raw(model, ".")


def claude(model: str, text: str) -> int:
    return _claude_raw(model, text) - _claude_base(model) + 1


def tiktoken_count(enc: str, text: str) -> int:
    import tiktoken
    return len(tiktoken.get_encoding(enc).encode(text))


def count(backend: str, text: str) -> int:
    kind, _, arg = backend.partition(":")
    return {"ollama": ollama, "claude": claude, "tiktoken": tiktoken_count}[kind](arg, text)


if __name__ == "__main__":
    t = sys.stdin.read()
    print(json.dumps({b: count(b, t) for b in sys.argv[1:]}))
