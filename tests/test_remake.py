import json, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "factory"))
import make, remake


class Remake(unittest.TestCase):
    def test_storyboards_valid(self):
        for p in (ROOT / "remake").glob("0*.json"):
            with self.subTest(p.name):
                remake.load(p)

    def test_request_rewrites_with_note_and_keeps_identity(self):
        sample = json.loads((ROOT / "tests/sample.json").read_text(encoding="utf-8"))
        old = json.loads(make.HIST_PATH.read_text(encoding="utf-8"))["done"][0]
        seen = []

        def ask(prompt):
            seen.append(prompt)
            if "편집장이자" in prompt:
                return dict(hook=9, clarity=9, accuracy=9, fun=9, problems=[], alt_hooks=[]), "m"
            return {**json.loads(json.dumps(sample)), "pipeline": "auto-19990101", "episode": 99, "topic": "딴 주제"}, "m"
        with tempfile.TemporaryDirectory() as d, mock.patch.object(make, "gemini_json", ask), mock.patch.dict("os.environ", {"OPENAI_API_KEY": ""}):
            f = Path(d) / "r.json"
            f.write_text(json.dumps({"pipeline": old["pipeline"], "note": "화면이 안 움직여요"}), encoding="utf-8")
            s = remake.load(f)
        self.assertIn("화면이 안 움직여요", seen[0])
        self.assertEqual([s[k] for k in ("pipeline", "episode", "date", "topic")], [old[k] for k in ("pipeline", "episode", "date", "topic")])

    def test_request_refuses_unknown_or_empty(self):
        for req in ({"pipeline": "auto-19990101", "note": "x"}, {"pipeline": "auto-20261216", "note": " "}):
            with self.assertRaises(SystemExit):
                remake.compose(req)

    def fill(self, d, skip=()):
        base = "2026-12-20_auto-20261220"
        for L in make.LANGS:
            for x in ("mp4", "json"):
                if f"{L}.{x}" not in skip:
                    (Path(d) / f"{base}_{L}.{x}").write_text("{}")
        (Path(d) / f"{base}_review.json").write_text(json.dumps({"pipeline": "auto-20261220"}))

    def test_send_files_then_ready(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(make, "post") as post, \
                mock.patch.object(make, "WEBAPP", "x"), mock.patch.object(make, "SECRET", "y"):
            self.fill(d)
            remake.send(d)
            kinds = [c.args[0]["kind"] for c in post.call_args_list]
            self.assertEqual(kinds, ["file"] * 7 + ["ready"])

    def test_send_only_named_and_refuses_missing(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(make, "post") as post, \
                mock.patch.object(make, "WEBAPP", "x"), mock.patch.object(make, "SECRET", "y"):
            self.fill(d)
            with self.assertRaises(SystemExit):
                remake.send(d, ["auto-20261220", "auto-20261221"])
            post.assert_not_called()
            remake.send(d, ["auto-20261220"])
            self.assertEqual(post.call_count, 8)

    def test_send_nothing_when_incomplete(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(make, "post") as post, \
                mock.patch.object(make, "WEBAPP", "x"), mock.patch.object(make, "SECRET", "y"):
            self.fill(d, skip=("HI.mp4",))
            with self.assertRaises(SystemExit):
                remake.send(d)
            post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
