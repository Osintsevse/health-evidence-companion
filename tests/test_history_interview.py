"""Structural checks for the voluntary history workflow, not clinical validation."""
from pathlib import Path
import json
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "health-history-intake"


class HistoryInterviewTests(unittest.TestCase):
    def test_packaged_guides_match_sources(self):
        instructions = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for name in ("history-questionnaire.md", "history-interview.md"):
            with self.subTest(name=name):
                self.assertIn(f"(references/{name})", instructions)
                self.assertEqual((ROOT / "docs" / name).read_bytes(),
                                 (SKILL / "references" / name).read_bytes())

    def test_emergency_source_in_installed_form(self):
        refs = SKILL / "references"
        form = (refs / "history-questionnaire.md").read_text(encoding="utf-8")
        warning = form.split("\n\n")[1]
        self.assertIn("call local emergency services now", warning)
        self.assertNotIn("medlineplus.gov/ency/", form.lower())
        reviews = json.loads((refs / "source-review.json").read_text(encoding="utf-8"))
        review, = [r for r in reviews["records"] if r["local_key"] == "history-emergency-stop"]
        self.assertIn("medical:" + review["source_id"], warning)
        self.assertIn("(" + review["url"] + ")", warning)
        self.assertIn("https://department.va.gov/copyright-policy/", review["rights"])
        sources = json.loads((refs / "sources.json").read_text(encoding="utf-8"))
        self.assertIn((review["source_id"], review["url"]), {(s["id"], s["url"]) for s in sources})

    def test_stable_answer_ids(self):
        form = (ROOT / "docs/history-questionnaire.md").read_text(encoding="utf-8")
        rows = re.findall(r"^(\d+)\. (.+)$", form, re.MULTILINE)
        self.assertEqual([key for key, _ in rows], [f"{i:02}" for i in range(1, 48)])
        for key, topic in {"06": "symptoms", "18": "actually use", "20": "never started",
                           "21": "reactions", "24": "relatives", "38": "Pending",
                           "46": "exclusion", "47": "permission"}.items():
            self.assertIn(topic, dict(rows)[key])

    def test_forward_branches(self):
        form = (ROOT / "docs/history-questionnaire.md").read_text(encoding="utf-8")
        rows = dict(re.findall(r"^(\d+)\. (.+)$", form, re.MULTILINE))
        for start, target in [("06", "12"), ("18", "20"), ("21", "24")]:
            self.assertIn(target, rows[start])
            self.assertIn(target, rows)
        self.assertIn("skip 19", rows["18"])

    def test_state_and_permission_boundaries(self):
        guide = (ROOT / "docs/history-interview.md").read_text(encoding="utf-8")
        for phrase in ("unanswered", "unknown", "deferred", "declined", "inapplicable",
                       "interrupt the interview", "those rows only", "do not write"):
            self.assertIn(phrase, guide)
