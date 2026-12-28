"""Encode corpus turns into terse English and D8 with any model, using ONE fixed prompt for every encoder.

Usage: python3 encode.py CORPUS.jsonl CODEBOOK.txt BACKEND OUT.jsonl [IDS...]
BACKEND:
  cmd:<argv...>        a CLI that reads the prompt on stdin (e.g. "cmd:claude -p --model sonnet --tools  --strict-mcp-config")
  argp:<argv...>       a CLI that takes the prompt as the value of its last option (e.g. "argp:grok --model grok-4.7 -p")
  ollama:<model>       local Ollama at $OLLAMA_URL (default http://127.0.0.1:11434)
  openai:<model>@<base_url>   OpenAI-compatible chat API, key in $D8_API_KEY
Each output line: {"id", "encoder", "terse", "d8", "seconds", "ok"}. Malformed output is retried once, then recorded
with ok=false (never silently dropped, see docs/PREREGISTRATION.md).
"""
from __future__ import annotations
import json, os, re, shlex, subprocess, sys, time, urllib.request

PROMPT = """You rewrite one message from a multi-agent debate in two ways.
1. "terse": the same content in the shortest clear English you can. Keep every fact, decision, disagreement and
   question. Copy VERBATIM every file:line citation, number, identifier and [tag]. Keep every negation.
2. "d8": the same content in the D8 language defined by the codebook below, as short as possible, with the same
   verbatim-copy rules.
Reply with ONE line of JSON only, no code fence: {{"terse": "...", "d8": "..."}}

=== D8 CODEBOOK
{codebook}
=== MESSAGE
{text}
"""


def call(backend: str, prompt: str) -> str:
    kind, _, spec = backend.partition(":")
    if kind == "cmd":
        return subprocess.run(shlex.split(spec), input=prompt, capture_output=True, text=True, timeout=1800).stdout
    if kind == "argp":
        return subprocess.run(shlex.split(spec) + [prompt], capture_output=True, text=True, timeout=1800,
                              stdin=subprocess.DEVNULL).stdout
    if kind == "ollama":
        url = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat"
        body = {"model": spec, "messages": [{"role": "user", "content": prompt}], "stream": False, "think": False,
                "options": {"num_ctx": 16384, "temperature": 0}}
        req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(req, timeout=3600))["message"]["content"]
    if kind == "openai":
        model, _, base = spec.partition("@")
        body = {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0}
        req = urllib.request.Request(base.rstrip("/") + "/chat/completions", json.dumps(body).encode(),
                                     {"Content-Type": "application/json",
                                      "Authorization": "Bearer " + os.environ["D8_API_KEY"]})
        return json.load(urllib.request.urlopen(req, timeout=900))["choices"][0]["message"]["content"]
    raise ValueError(f"unknown backend {backend!r}")


def parse(out: str) -> dict | None:
    for m in reversed(list(re.finditer(r"\{.*\}", out, re.S))):
        for cand in (m.group(0), m.group(0)[m.group(0).rfind('{"terse"'):]):
            try:
                j = json.loads(cand)
            except ValueError:
                continue
            if isinstance(j.get("terse"), str) and isinstance(j.get("d8"), str):
                return j
    return None


def main(corpus, codebook, backend, out_path, *ids):
    cb = open(codebook).read()
    done = set()
    if os.path.exists(out_path):
        done = {json.loads(l)["id"] for l in open(out_path) if l.strip()}
    for item in map(json.loads, open(corpus)):
        if (ids and item["id"] not in ids) or item["id"] in done:
            continue
        t0 = time.time(); j = None
        for _ in range(2):
            try:
                j = parse(call(backend, PROMPT.format(codebook=cb, text=item["text"])))
            except Exception as e:  # recorded, not hidden
                print(f"{item['id']}: {type(e).__name__}: {e}", file=sys.stderr)
            if j:
                break
        row = {"id": item["id"], "encoder": backend.split(":", 1)[1].split()[0:4] and backend[:80],
               "terse": (j or {}).get("terse", ""), "d8": (j or {}).get("d8", ""),
               "seconds": round(time.time() - t0, 1), "ok": bool(j)}
        with open(out_path, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(item["id"], row["ok"], row["seconds"], file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:])
