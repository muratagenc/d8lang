import datetime as dt
import json
import unittest

from d8lang import codebook, codec, memory

SRC = ("I disagree with the cache plan: the key does not include the session id (room.py:812), so 2 sessions "
       "can collide. Recommend adding it [unverified].")
GOOD = "dissent #c1\nbug cache key NOT has session id room.py:812 so 2 sessions collide\nrecommend add it [unverified]"


class Codebook(unittest.TestCase):
    def test_v1_frozen_and_versions_hashed(self):
        self.assertEqual(codebook.digest("D8v1"), "d0080d9e3c2d")        # the pilot paper's codebook, unchanged
        self.assertNotEqual(codebook.digest("D8v1"), codebook.digest("D8v1.1"))
        self.assertIn("claim", codebook.acts())
        self.assertIn("MEMORY:", codebook.get())
        self.assertNotIn("MEMORY:", codebook.get("D8v1"))
        self.assertIn(codebook.digest(), codebook.system_prompt())
        with self.assertRaises(KeyError):
            codebook.get("D8v9")


class Codec(unittest.TestCase):
    def reply(self, d8):
        return json.dumps({"d8": d8})

    def test_good_reply(self):
        env = codec.finish(SRC, "```json\n" + self.reply(GOOD) + "\n```")
        self.assertTrue(env.ok, env.problems)                      # a line may start with a phrase ("dissent")
        self.assertEqual(codebook.negations("dissent #c1\nnote NOT x"), 2)    # dissent carries a negation
        env = codec.finish(SRC, "Sure! " + self.reply("claim #c1 " + GOOD.split("\n", 1)[1]))
        self.assertTrue(env.ok, env.problems)                      # text around the JSON is tolerated
        self.assertEqual(codec.render(env), env.d8)
        self.assertEqual(codec.render(env, lang=False), SRC)
        self.assertEqual(codec.Envelope.from_dict(env.to_dict()), env)

    def test_operator_lines_and_act_repair(self):
        env = codec.finish(SRC, self.reply("ACT bug cache key NOT has session id room.py:812 2 [unverified]\n"
                                           "#c4 ACT recommend add it\nBUT check first"))
        self.assertTrue(env.ok, env.problems)
        self.assertTrue(env.d8.startswith("bug cache key"))
        self.assertIn("#c4 recommend add it", env.d8)
        self.assertEqual(codec.repair("ACTION x"), "ACTION x")          # only the separate word ACT

    def test_atom_guard_restores_dropped_atoms(self):
        env = codec.finish(SRC, self.reply("bug cache key NOT has session id so sessions collide\nrecommend add it"))
        self.assertTrue(env.ok, env.problems)
        self.assertEqual(env.guard_added, 3)
        self.assertTrue(env.d8.endswith("KEEP room.py:812 2 [unverified]"))

    def test_fails_closed(self):
        cases = {"no json here": "reply_not_json", self.reply(""): "empty",
                 self.reply("bug key has session id room.py:812 2 [unverified]"): "negation_lost",
                 self.reply("banana split room.py:812 NOT 2 [unverified]"): "unknown_act",
                 self.reply("note " + SRC.replace("not", "NOT") + " extra words to make it longer"): "not_shorter"}
        for reply, kind in cases.items():
            env = codec.finish(SRC, reply)
            self.assertFalse(env.ok, kind)
            self.assertIn(kind, [p.kind for p in env.problems])
            self.assertEqual(codec.render(env), SRC)              # English is used when D8 fails

    def test_hedge_lost_fails_closed(self):
        src = "The cache may fail under load (room.py:812); it could also be fine. NOT verified."
        env = codec.finish(src, self.reply("risk cache fails under load room.py:812 NOT verified"))
        self.assertIn("hedge_lost", [p.kind for p in env.problems])
        self.assertFalse(env.ok)
        env = codec.finish(src, self.reply("risk cache may fail load room.py:812 could be fine NOT verified"))
        self.assertTrue(env.ok, env.problems)

    def test_terse_control_form(self):
        p = codec.encode_prompt("hello", form="terse")
        self.assertIn('{"terse": "..."}', p)
        self.assertNotIn("CODEBOOK", p)
        env = codec.finish(SRC, json.dumps({"terse": "Disagree: key lacks session id (room.py:812); 2 sessions may "
                                                     "collide. Add it [unverified]. NOT ok."}), form="terse")
        self.assertTrue(env.ok, env.problems)                       # plain English lines are fine in terse form
        self.assertEqual(env.version, "terse")
        env = codec.finish(SRC, json.dumps({"terse": "Key lacks session id."}), form="terse")
        self.assertEqual(env.guard_added, 3)                         # atom guard applies to terse too

    def test_fenced_code_is_verbatim_not_grammar(self):
        src = "The fix is below; it may still fail for 2 cases (retry.py:12).\n```\ntry:\n    run()\nexcept OSError:\n    pass\n```\nI am NOT sure about 2."
        d8 = "fix below may fail 2 cases retry.py:12\n```\ntry:\n    run()\nexcept OSError:\n    pass\n```\nnote NOT sure 2"
        self.assertEqual(codec.check(d8), [])
        env = codec.finish(src, self.reply(d8), require_shorter=False)
        self.assertTrue(env.ok, env.problems)
        self.assertIn("```", codec.encode_prompt("x"))

    def test_advice_should_kept_by_recommend_line(self):          # E1 pilot 2: 10 of 14 "lost" hedges
        src = "Grok should fix item 1 (retry.py:12). It should be quick, NOT risky."
        env = codec.finish(src, self.reply("recommend grok fix item 1 retry.py:12\nnote quick should NOT risky"))
        self.assertTrue(env.ok, env.problems)
        env = codec.finish(src, self.reply("fix grok item 1 retry.py:12\nnote quick NOT risky"))
        self.assertIn("hedge_lost", [p.kind for p in env.problems])
        self.assertIsNotNone(env.rejected)                          # the failed candidate is kept for analysis
        self.assertIsNone(env.d8)

    def test_prompt_and_plain(self):
        p = codec.encode_prompt("hello", "D8v1")
        self.assertIn(codebook.get("D8v1"), p)
        self.assertIn('{"d8": "..."}', p)
        self.assertEqual(codec.render(codec.plain("x")), "x")


class Memory(unittest.TestCase):
    def test_round_trip_and_checks(self):
        it = memory.Item("#c3", "claim", "cache key | misses session id", st="disputed", by=("alice", "bob"),
                         cite=("room.py:812",), src="s20261228", exp="2027-01-31")
        line = memory.format_item(it)
        self.assertEqual(line, "#c3 claim cache key / misses session id | st disputed | by alice,bob | "
                               "cite room.py:812 | src s20261228 | exp 2027-01-31")
        back = memory.parse_item(line)
        self.assertEqual((back.id, back.act, back.st, back.by, back.cite, back.exp),
                         ("#c3", "claim", "disputed", ("alice", "bob"), ("room.py:812",), "2027-01-31"))
        self.assertEqual(codec.check(line), [])                     # memory lines are valid D8
        for bad in (dict(id="c3"), dict(act="banana"), dict(st="maybe"), dict(exp="soon")):
            kw = {"id": "#c3", "act": "claim", "body": "x", **bad}
            with self.assertRaises(ValueError):
                memory.format_item(memory.Item(**kw))
        with self.assertRaises(ValueError):
            memory.parse_item("#c3 claim x | colour red")

    def test_how_field_and_verified(self):
        line = memory.format_item(memory.Item("#m7", "claim", "x", st="verified", how="cite resolver"))
        self.assertEqual(line, "#m7 claim x | st verified | how cite resolver")
        self.assertEqual(memory.parse_item(line).how, "cite resolver")

    def test_block_drops_expired(self):
        items = [memory.Item("#m1", "note", "old", exp="2026-01-01"), memory.Item("#m2", "gate", "keep tests green")]
        self.assertEqual(memory.block(items, today=dt.date(2026, 12, 28)), "#m2 gate keep tests green")


if __name__ == "__main__":
    unittest.main()
