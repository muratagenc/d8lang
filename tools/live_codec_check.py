"""Live check of the codec with any model: encode 3 generic messages, run d8lang.codec.finish, print one JSON line each.

Usage: python3 tools/live_codec_check.py BACKEND...   (BACKEND as in tools/encode.py; quote empty values: "cmd:claude -p --tools ''")
"""
from __future__ import annotations
import json, sys, time
sys.path.insert(0, __file__.rsplit("/", 2)[0])
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from d8lang import codec
from encode import call

MSGS = [
    "I reviewed the retry logic. The backoff in client.py:140 doubles the wait but never caps it, so after 12 retries a "
    "call can wait over an hour. I do not think we should merge this as is. Recommend capping at 60 seconds and adding "
    "a test [needs-test]. Bob's point about jitter is right too.",
    "I agree with the plan in #c2 to move parsing into parser.py, but the benchmark is missing: we have no numbers for "
    "files over 10 MB. The old reader took 3.4 seconds on the 50 MB sample (bench.py:22). Before we choose, measure peak "
    "memory too. If memory stays under 512 MB, keep the streaming version; otherwise fall back to chunks of 4096 lines.",
    "Answer to Carol: yes, the config flag is read once at startup (config.py:31-35), so changing it needs a restart. "
    "That is not a bug, it is documented. The real risk is that the dashboard shows the new value before the restart "
    "[unverified]. I propose a warning banner instead of hot reload; hot reload touched 7 modules last time and broke 2 tests.",
]

for backend in sys.argv[1:]:
    for i, m in enumerate(MSGS):
        t = time.time()
        env = codec.finish(m, call(backend, codec.encode_prompt(m)))
        print(json.dumps({"backend": backend, "msg": i, "ok": env.ok, "bytes_ratio": round(len((env.d8 or "").encode()) /
                          len(m.encode()), 2), "guard_added": env.guard_added,
                          "problems": [p.kind for p in env.problems], "seconds": round(time.time() - t), "d8": env.d8}))
