"""Offline regression tests for GitHub + CurseForge release notes."""
from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'generate_release_notes.py'
spec = importlib.util.spec_from_file_location('bagcleaner_release_notes', SCRIPT)
notes = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(notes)


class ReleaseNotesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-q')
        self.git('config', 'user.email', 'test@example.invalid')
        self.git('config', 'user.name', 'Release Test')
        (self.root / 'BagCleaner').mkdir()
        self.path = self.root / 'BagCleaner' / 'CHANGELOG.md'
        self.path.write_text('## 1.4.11 – WoW Forever\n\n- Old change\n', encoding='utf-8')
        self.commit('chore: seed repository')
        self.git('tag', 'v1.4.11')
        self.root_patch = patch.object(notes, 'ROOT', self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True, stderr=subprocess.STDOUT)

    def commit(self, title, *body):
        self.git('add', '--all')
        cmd = ['git', '-c', 'commit.gpgsign=false', 'commit', '--allow-empty', '-q', '-m', title]
        for paragraph in body:
            cmd += ['-m', paragraph]
        subprocess.check_call(cmd, cwd=self.root)

    def test_includes_all_commit_types_and_full_bodies_since_previous_tag(self):
        self.path.write_text('## 1.4.12 – WoW Forever\n\n- New visible feature\n\n## 1.4.11\n\n- Old change\n', encoding='utf-8')
        self.commit('fix(cleanup): correct deletion', '- Use the stable API.\n- Check inventory identity.')
        self.commit('docs: update instructions', '- Document new behavior.')
        self.commit('ci(release): publish complete notes', '- Preserve all commit body paragraphs.')
        self.commit('test: cover regressions')
        self.commit('Housekeeping without conventional prefix', 'Detailed explanation.')
        self.git('tag', 'v1.4.12')
        output = notes.generate('v1.4.12')
        self.assertIn('## 1.4.12 – WoW Forever', output)
        self.assertIn('New visible feature', output)
        self.assertNotIn('Old change', output)
        self.assertIn('Complete Commit History (v1.4.11 → v1.4.12)', output)
        for phrase in ('fix(cleanup): correct deletion', 'docs: update instructions',
                       'ci(release): publish complete notes', 'test: cover regressions',
                       'Housekeeping without conventional prefix', 'Use the stable API.',
                       'Check inventory identity.', 'Preserve all commit body paragraphs.',
                       'Detailed explanation.'):
            self.assertIn(phrase, output)
        self.assertNotIn('chore: seed repository', output)
        self.assertEqual(len(notes.commits_since('v1.4.12', 'v1.4.11')), 5)

    def test_includes_merge_commit_messages(self):
        main = self.git('branch', '--show-current').strip()
        self.git('checkout', '-q', '-b', 'merge-source')
        (self.root / 'docs.txt').write_text('external change', encoding='utf-8')
        self.commit('docs: add merged documentation', '- Details from feature branch.')
        self.git('checkout', '-q', main)
        self.git('merge', '--no-ff', '-m', 'Merge documentation updates', 'merge-source')
        self.git('tag', 'v1.4.12')
        output = notes.generate('v1.4.12')
        self.assertIn('docs: add merged documentation', output)
        self.assertIn('Merge documentation updates', output)
        self.assertIn('Details from feature branch.', output)

    def test_first_release_falls_back_to_complete_history(self):
        self.git('tag', '-d', 'v1.4.11')
        self.commit('feat(core): add helpful behavior', 'Full detail line.')
        self.git('tag', 'v1.4.12')
        output = notes.generate('v1.4.12')
        self.assertIn('Complete Commit History (initial → v1.4.12)', output)
        self.assertIn('chore: seed repository', output)
        self.assertIn('feat(core): add helpful behavior', output)
        self.assertIn('Full detail line.', output)

    def test_changelog_fallback_keeps_diff_without_version_heading(self):
        self.path.write_text('## 1.4.11 – WoW Forever\n\n- Old change\n- Added documentation after release\n', encoding='utf-8')
        self.commit('docs: correct old changelog')
        self.git('tag', 'v1.4.12')
        output = notes.generate('v1.4.12')
        self.assertIn('## Changes to CHANGELOG.md', output)
        self.assertIn('Added documentation after release', output)

    def test_includes_edits_to_older_changelog_sections_as_well(self):
        self.path.write_text(
            '## 1.4.12 – WoW Forever\n\n- Fresh release\n\n'
            '## 1.4.11 – WoW Forever\n\n- Corrected old notes\n',
            encoding='utf-8',
        )
        self.commit('docs: correct old notes while shipping new version')
        self.git('tag', 'v1.4.12')
        output = notes.generate('v1.4.12')
        self.assertIn('## Additional CHANGELOG.md Edits', output)
        self.assertIn('Removed: - Old change', output)
        self.assertIn('Added: - Corrected old notes', output)
        self.assertEqual(output.count('- Fresh release'), 1)

    def test_rejects_non_release_tags_and_missing_refs(self):
        with self.assertRaises(ValueError):
            notes.generate('feature/my-branch')
        with self.assertRaises(ValueError):
            notes.generate('v9.9.9')


if __name__ == '__main__':
    unittest.main()
