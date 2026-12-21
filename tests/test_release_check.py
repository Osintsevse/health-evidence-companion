"""Synthetic host requests only. No network or real user settings."""
from datetime import date
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/health-explain/scripts"))
from check_release import ASSET, decide


class CheckReleaseTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 3, 1)
        self.state = {"enabled": True, "last_attempt": "2026-01-30", "last_notified": None}
        self.request = {"state": self.state, "installed": "0.9.9"}
        self.release = {"tag_name": "v0.10.0", "draft": False, "prerelease": False,
                        "assets": [{"name": ASSET, "state": "uploaded", "size": 10}]}

    def action(self, **changes):
        return decide({**self.request, **changes}, self.today)["action"]

    def test_reserve_before_fetch_even_if_lookup_fails(self):
        self.assertEqual(decide(self.request, self.today),
                         {"action": "fetch", "reserve_last_attempt": "2026-03-01"})
        self.assertEqual(self.action(release=None), "unknown")
        self.state["last_attempt"] = "2026-03-01"
        self.assertEqual(self.action(), "skip")

    def test_no_access_on_silence_opt_out_recent_or_unknown_state(self):
        for state in (None, {}, {"enabled": False}, {"enabled": "yes"},
                      *({"enabled": True, "last_attempt": s}
                        for s in ("2026-01-31", "2026-03-02", "bad", None))):
            with self.subTest(state=state):
                self.assertEqual(self.action(state=state), "skip")
        for installed in ("", None, "main", "0.9.1-beta"):
            self.assertEqual(self.action(installed=installed), "skip")

    def test_manual_does_not_enable_periodic_checks(self):
        self.assertEqual(decide({"manual": True, "installed": "1.0.0"}, self.today),
                         {"action": "fetch"})
        self.assertEqual(self.action(manual=True, state=None, release=self.release), "notify")

    def test_compare_integers_skip_old_equal_and_repeated(self):
        self.assertEqual(self.action(release=self.release), "notify")
        for installed in ("0.10.0", "0.10.1", "1.0.0"):
            self.assertEqual(self.action(installed=installed, release=self.release), "no_update")
        self.state["last_notified"] = "v0.10.0"
        self.assertEqual(self.action(release=self.release), "skip")
        self.assertEqual(self.action(manual=True, release=self.release), "notify")

    def test_reject_partial_unstable_or_wrong_download(self):
        for change in ({"draft": True}, {"prerelease": True}, {"tag_name": "v2.0.0-rc"},
                       {"assets": []}, {"assets": None}, {"tag_name": "v1.0.0\ninvalid"}):
            self.assertEqual(self.action(release={**self.release, **change}), "unknown")
        for change in ({"state": "new"}, {"name": "source.zip"}, {"size": 0}, {"size": True}):
            asset = {**self.release["assets"][0], **change}
            self.assertEqual(self.action(release={**self.release, "assets": [asset]}), "unknown")

    def test_onboarding_and_routine_skills_have_local_instructions(self):
        manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf8"))
        entry = ROOT / manifest["extensions"]["com.openai"]["onboardingSkill"]
        self.assertIn("references/agent-setup.md", entry.read_text(encoding="utf8"))
        self.assertEqual((entry.parent / "references/agent-setup.md").read_bytes(),
                         (ROOT / "docs/agent-setup.md").read_bytes())
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            linked = "references/release-check.md" in skill.read_text(encoding="utf8")
            self.assertEqual(linked, skill.parent.name != "health-first-aid", skill)
            if linked:
                self.assertEqual((skill.parent / "references/release-check.md").read_bytes(),
                                 (ROOT / "docs/release-check.md").read_bytes())
