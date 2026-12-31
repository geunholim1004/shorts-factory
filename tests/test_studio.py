import copy, json, re, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "factory"))
from studio import director, inbox, schema, sound, voice, render  # noqa: E402
SAMPLE = json.loads((ROOT / "tests/sample.json").read_text(encoding="utf-8"))


class T(unittest.TestCase):
    def test_sample_ok(self):
        self.assertEqual(schema.clean(copy.deepcopy(SAMPLE)), [])

    def test_every_stage_is_drawn_and_has_sound(self):
        js = (ROOT / "factory/studio/web/stages.js").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"^ (\w+)\(a\)\{", js, re.M)), set(schema.CATALOG))
        self.assertEqual(set(sound.FX), set(schema.CATALOG) | set(schema.CATALOG3D))

    def test_3d_look(self):
        js = "\n".join((ROOT / f"factory/studio/web3d/{n}.js").read_text(encoding="utf-8") for n in ("look", "stages"))
        self.assertEqual(set(re.findall(r"^ (\w+)\((?:P(?:,L)?)?\)\{", js, re.M)), set(schema.CATALOG3D))
        s = json.loads((ROOT / "remake/015-node-name.json").read_text(encoding="utf-8"))
        self.assertEqual(schema.clean(copy.deepcopy(s)), [])
        s["langs"]["KO"]["labels"][3].pop()
        self.assertTrue(any("이름표 5개" in e for e in schema.clean(copy.deepcopy(s))))
        self.assertTrue(schema.clean({**s, "look": "nope"}))

    def test_bad_values(self):
        s = copy.deepcopy(SAMPLE)
        s["beats"][0]["params"] = {"heat": 99, "evil": "x"}
        s["beats"][1]["stage"] = "nope"
        errs = schema.clean(s)
        self.assertEqual(s["beats"][0]["params"], {"heat": 1})
        self.assertTrue(any("nope" in e for e in errs))
        for junk in (None, [], {}, {"beats": [1, 2, 3, 4]}, {"beats": [{}] * 5, "langs": {"KO": 3}}):
            self.assertTrue(schema.clean(junk))

    def test_cut_ending_is_refused(self):
        for end, ok in (("들 수밖에 없는 생각,", False), ("그래서", False), ("그늘이면 돼요.", True), ("छाँव में ले जाइए।", True), ("정말?”", True)):
            s = copy.deepcopy(SAMPLE)
            s["langs"]["KO"]["lines"][-1] = "그러니 햇볕에서 버벅여도 놀라지 마세요. " + end
            self.assertEqual(not any("끝나지 않음" in e for e in schema.clean(s)), ok, end)

    def test_format_not_repeated(self):
        for seed in range(50):
            self.assertNotIn(director.pick_format(["race", "magic", "kitchen"], seed), ["race", "magic", "kitchen"])

    def test_inbox_once(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d); (r / "inbox").mkdir()
            (r / "inbox/a.json").write_text("{broken"); (r / "inbox/b.json").write_text(json.dumps(SAMPLE))
            s, p = inbox.take(r, set(), lambda m: None)
            self.assertEqual(p.name, "b.json"); inbox.done(p)
            self.assertEqual(inbox.take(r, set(), lambda m: None), (None, None))

    def test_critic_loop_keeps_best(self):
        scores = iter([5, 9])
        def ask(prompt):
            if "편집장이자" in prompt:
                n = next(scores); return dict(hook=n, clarity=n, accuracy=n, fun=n, problems=["약함"], alt_hooks=[]), "m"
            return copy.deepcopy(SAMPLE), "m"
        import os; os.environ.pop("OPENAI_API_KEY", None)
        self.assertEqual(director.write("t", "race", "a", ask, lambda m: None)["score"]["hook"], 9)

    def test_slow_or_failing_ai_still_uses_best(self):
        for slow in (True, False):
            asked = []

            def ask(prompt):
                if "편집장이자" in prompt:
                    return dict(hook=5, clarity=7, accuracy=8, fun=5, problems=["약함"], alt_hooks=[]), "m"
                asked.append(1)
                if len(asked) > 1:
                    raise RuntimeError("혼잡")
                return copy.deepcopy(SAMPLE), "m"
            with mock.patch.dict("os.environ", {"OPENAI_API_KEY": ""}), mock.patch.object(director, "WRITE_LIMIT", -1 if slow else 480):
                self.assertEqual(director.write("t", "race", "a", ask, lambda m: None)["score"]["hook"], 5)
            self.assertEqual(len(asked), 1 if slow else 2)

    def test_timing_matches(self):
        sh = render.show_of(SAMPLE, "EN", voice.guess(SAMPLE["langs"]["EN"]["lines"], "EN"), 1, "H", "S")
        self.assertAlmostEqual(sh["total"], sum(b["dur"] for b in sh["beats"]), places=2)


if __name__ == "__main__":
    unittest.main()
