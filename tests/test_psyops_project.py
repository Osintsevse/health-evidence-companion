"""Offline migration checks for the psychology-only ChatGPT Project."""
import json
import re
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from psyops_project import build_project, project_files


class PsyOpsProjectTests(unittest.TestCase):
    def test_complete_project_uses_current_psychology_only(self):
        folder = ROOT / 'knowledge/psychology'
        with tempfile.TemporaryDirectory() as tmp:
            path = build_project(ROOT, Path(tmp))
            self.assertEqual(path.name, 'psyops-chatgpt-project.zip')
            with zipfile.ZipFile(path) as archive:
                self.assertIsNone(archive.testzip())
                self.assertCountEqual(archive.namelist(), [
                    'START_HERE.md', 'PROJECT_INSTRUCTIONS.md', 'PROJECT_KNOWLEDGE.md',
                    'SOURCE_REGISTER.json', 'LICENSE', 'PRIVACY.md', 'TERMS.md'])
                for name in ('LICENSE', 'PRIVACY.md', 'TERMS.md'):
                    self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
                register = archive.read('SOURCE_REGISTER.json')
                self.assertEqual(register, (folder / 'sources.json').read_bytes())
                text = archive.read('PROJECT_KNOWLEDGE.md').decode()
                instructions = archive.read('PROJECT_INSTRUCTIONS.md').decode()
        names = sorted(p.name for p in folder.glob('[0-9][0-9]_*.md'))
        self.assertEqual(re.findall(r'^Source module: (.+)$', text, re.M), names)
        self.assertGreaterEqual(len(names), 36)
        self.assertIn(json.loads((ROOT / 'plugin.json').read_bytes())['version'], text.splitlines()[0])
        self.assertIn(f"{len(json.loads(register)['sources'])} psychology source records", text)
        self.assertNotIn('There are 102 sources in the registry', text)
        self.assertNotRegex(text, r'\]\((?!https?://|#)')
        for anchor in re.findall(r'\]\(#module-(\d+)\)', text):
            self.assertIn(f'\n## Module {anchor}\n', text)
        self.assertIn("Respond in the user's current language", instructions)
        self.assertIn('Medical access excludes journals.', instructions)
        policy = (ROOT / 'knowledge/clinical/source-use-policy.json').read_text(encoding='utf-8')
        self.assertIn(policy.strip(), text)
        self.assertIn("apply the Source-use policy in PROJECT_KNOWLEDGE.md", instructions)
        self.assertRegex(text, r'(?m)^- .*\bS13\b.*nice-ai-licensing — bibliographic_pointer_only')
        for sid in ('S10', 'S34'):
            self.assertRegex(text, rf'(?m)^- .*\b{sid}\b.*cochrane-site-ai-restriction')

    def test_unlisted_files_excluded_and_bad_instructions_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for subdir in ('docs/psyops-project', 'knowledge/psychology'):
                shutil.copytree(ROOT / subdir, root / subdir)
            policy = Path('knowledge/clinical/source-use-policy.json')
            (root / policy).parent.mkdir()
            shutil.copyfile(ROOT / policy, root / policy)
            for name in ('plugin.json', 'PRIVACY.md', 'TERMS.md', 'LICENSE'):
                shutil.copyfile(ROOT / name, root / name)
            (root / 'knowledge/psychology/99_UNREVIEWED.md').write_text('Unreviewed synthetic note')
            (root / 'docs/psyops-project/extra.txt').write_text('Unreviewed synthetic note')
            self.assertEqual(project_files(root), project_files(ROOT))
            instructions = root / 'docs/psyops-project/PROJECT_INSTRUCTIONS.md'
            original = instructions.read_text(encoding='utf-8')
            instructions.write_text(original.replace('Respond in', 'Do not respond in'), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Project language'):
                project_files(root)
            instructions.write_text(original + '\nhttps://' + 'drive.google.com/synthetic', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'private link'):
                project_files(root)
