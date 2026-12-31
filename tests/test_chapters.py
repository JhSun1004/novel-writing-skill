"""Run with python -m unittest discover -s tests. All input is synthetic."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROGRAM = Path(__file__).resolve().parents[1] / "skills" / "novel-writing" / "scripts" / "chapters.py"
HEADING = r"^\[(?P<id>[^\]]+)\] .+$"


class RevisionTest(unittest.TestCase):
    def setUp(self):
        space = tempfile.TemporaryDirectory()
        self.addCleanup(space.cleanup)
        self.root = Path(space.name)

    def cli(self, *args, fail=False):
        run = subprocess.run([sys.executable, "-X", "utf8", str(PROGRAM), *args],
                             cwd=self.root, capture_output=True, encoding="utf-8")
        if fail:
            self.assertNotEqual(run.returncode, 0)
            return
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def snapshot(self, name, data, book="sample", fail=False):
        (self.root / "export.txt").write_bytes(data.encode("utf-8"))
        return self.cli("snapshot", "--book", book, "--text", "export.txt",
                        "--heading", HEADING, "--out", name, fail=fail)

    def test_same_size_rewrite_title_change_and_insertion(self):
        self.snapshot("v1", "\ufeff[a] 开门\r\n交出\r\n[b] 分拣\r\n两枚\r\n")
        self.snapshot("v2", "[x] 序\n引言\n[a] 开门\n收回\n[b] 复核\n两枚\n")
        diff = self.cli("diff", "v1", "v2")
        self.assertEqual(diff["body_changed"], ["a"])
        self.assertEqual(diff["heading_changed"], ["b"])
        self.assertEqual(diff["added"], ["x"])
        self.assertFalse(diff["order_changed"])
        inventory = (self.root / "v2").read_text(encoding="utf-8")
        for fragment in ("开门", "收回", "复核", "两枚", "export.txt"):
            self.assertNotIn(fragment, inventory)

    def test_reorder_missing_empty_and_possible_relabel(self):
        self.snapshot("v1", "[a] A\nA\n[b] B\nB\n[c] C\nC\n[d] D\n")
        self.snapshot("v2", "[b] B\nB\n[a] A\nA\n[z] Z\nC\n[e] E\n")
        diff = self.cli("diff", "v1", "v2")
        self.assertEqual(diff["missing"], ["c", "d"])
        self.assertEqual(diff["blank"], ["e"])
        self.assertEqual(diff["order_review"], ["b", "a"])
        self.assertEqual(diff["possible_id_changes"], [{"new": "z", "old_candidates": ["c"]}])

    def test_catalog_partial_chapter_and_relocated_file(self):
        for version, body in (("v1", "她敲了门。"), ("v2", "她敲了门。灯亮了。")):
            filename = version + ".md"
            (self.root / filename).write_text(body, encoding="utf-8")
            row = {"id": "one", "title": "门外", "file": filename}
            (self.root / "input.json").write_text(json.dumps([row]), encoding="utf-8")
            self.cli("snapshot", "--book", "sample", "--catalog", "input.json", "--out", version)
        diff = self.cli("diff", "v1", "v2")
        self.assertEqual(diff["body_changed"], ["one"])
        self.assertEqual(diff["added"] + diff["missing"], [])

    def test_revised_message_does_not_relabel_an_unchanged_later_scene(self):
        # The tool locates edits. A later scene can need review even if its text is unchanged.
        first = "[notice] 通知\n她读完换角单。\n"
        revised = "[notice] 通知\n信封滑进门内。\n"
        later = "[stage] 台口\n她把外套交给场务。\n"
        self.snapshot("old", first + later)
        self.snapshot("new", later + revised)
        diff = self.cli("diff", "old", "new")
        self.assertEqual(diff["body_changed"], ["notice"])
        self.assertEqual(diff["order_review"], ["stage", "notice"])
        self.assertFalse(diff["added"] or diff["missing"] or diff["heading_changed"])
        self.assertEqual(diff, self.cli("diff", "old", "new"))

    def test_identical_scenes_keep_all_possible_previous_ids(self):
        self.snapshot("old", "[north] 北\n散场。\n[south] 南\n散场。\n")
        self.snapshot("new", "[exit] 出口\n散场。\n")
        diff = self.cli("diff", "old", "new")
        self.assertEqual(diff["possible_id_changes"],
                         [{"new": "exit", "old_candidates": ["north", "south"]}])
        self.assertEqual(diff["missing"], ["north", "south"])
        self.assertEqual(diff["added"], ["exit"])

    def test_refuses_ambiguous_or_destructive_inputs(self):
        self.snapshot("old", "[a] A\noriginal")
        saved = (self.root / "old").read_bytes()
        self.snapshot("old", "[a] A\nreplacement", fail=True)
        self.assertEqual(saved, (self.root / "old").read_bytes())
        for invalid in ("no header", "orphan\n[a] A\n", "[a] A\n[a] B\n"):
            self.snapshot("bad", invalid, fail=True)
            self.assertFalse((self.root / "bad").exists())
        self.snapshot("other", "[a] A\n", book="another")
        self.cli("diff", "old", "other", fail=True)
        (self.root / "index.json").write_text('[{"id":"a","file":"../elsewhere.md"}]', encoding="utf-8")
        self.cli("snapshot", "--book", "test", "--catalog", "index.json", "--out", "bad", fail=True)
        self.assertFalse((self.root / "bad").exists())


if __name__ == "__main__":
    unittest.main()
