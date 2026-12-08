import json
import subprocess
import sys
import unittest
from pathlib import Path

from support import complete, draft, git, repo, scratch, write


class HookTests(unittest.TestCase):
    def setUp(self):
        self.temp = scratch()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        repo(self.root)
        self.folder = self.root / 'exports/x-posts/fixture'
        self.folder.mkdir(parents=True)
        self.guard = self.root / 'scripts/hooks/x_post_guard.py'
        self.hook = self.root / '.githooks/pre-commit'

    def precommit(self):
        return subprocess.run([sys.executable, str(self.hook)], cwd=self.root, capture_output=True, text=True)

    def edit(self, tool='Bash', path=None):
        payload = {'tool_name': tool, 'tool_input': {'file_path': str(path)} if path else {}}
        return subprocess.run([sys.executable, str(self.guard)], cwd=self.root, input=json.dumps(payload),
                               capture_output=True, text=True)

    def test_bash_and_file_hook_detect_managed_output_without_manifest(self):
        target = self.folder / 'card.png'
        target.write_text('synthetic')
        for result in [self.edit(), self.edit('Write', target)]:
            self.assertEqual(result.returncode, 2)
            self.assertIn('missing post-review.json', result.stderr)

    def test_draft_save_allowed_review_stage_holds_block(self):
        row = draft(self.folder)
        self.assertEqual(self.edit().returncode, 0)
        row['stage'] = 'review'
        write(self.folder / 'post-review.json', row)
        self.assertEqual(self.edit().returncode, 2)

    def test_unrelated_private_app_is_out_of_scope(self):
        (self.folder / 'orphan.png').write_text('incomplete managed post')
        app = self.root / 'hub/app.py'
        app.parent.mkdir()
        app.write_text('print("unrelated")')
        self.assertEqual(self.edit('Edit', app).returncode, 0)
        git(self.root, 'add', 'hub/app.py')
        self.assertEqual(self.precommit().returncode, 0)

    def test_broken_staged_bytes_not_masked_by_fixed_working_copy(self):
        row = draft(self.folder)
        git(self.root, 'add', 'exports')
        (self.folder / 'copy.txt').write_text('Bad staged content')
        git(self.root, 'add', 'exports')
        (self.folder / 'copy.txt').write_text('What would distinguish a lost response from a failed operation?')
        self.assertEqual(self.edit().returncode, 0)
        result = self.precommit()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('Changed artifact', result.stderr)

    def test_clean_index_not_contaminated_by_broken_working_copy(self):
        row = draft(self.folder)
        complete(self.folder, row)
        row['stage'] = 'review'
        write(self.folder / 'post-review.json', row)
        git(self.root, 'add', 'exports')
        (self.folder / 'copy.txt').write_text('Broken working copy')
        result = self.precommit()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.edit().returncode, 2)

    def test_partial_deletion_blocks_full_deletion_allowed(self):
        row = draft(self.folder)
        git(self.root, 'add', 'exports')
        git(self.root, 'commit', '-qm', 'Synthetic packet')
        git(self.root, 'rm', 'exports/x-posts/fixture/post-review.json')
        result = self.precommit()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('missing post-review.json', result.stderr)
        git(self.root, 'rm', 'exports/x-posts/fixture/copy.txt')
        self.assertEqual(self.precommit().returncode, 0)

    def test_rename_checks_source_and_destination_packets(self):
        draft(self.folder)
        git(self.root, 'add', 'exports')
        git(self.root, 'commit', '-qm', 'Original synthetic packet')
        other = self.root / 'exports/x-posts/other'
        other.mkdir()
        git(self.root, 'mv', 'exports/x-posts/fixture/post-review.json',
            'exports/x-posts/other/post-review.json')
        (other / 'copy.txt').write_bytes((self.folder / 'copy.txt').read_bytes())
        git(self.root, 'add', 'exports')
        self.assertIn('R100', git(self.root, 'diff', '--cached', '--name-status', '-M'))
        result = self.precommit()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('exports/x-posts/fixture: missing post-review.json', result.stderr)

    def test_missing_staged_manifest_not_masked_by_working_manifest(self):
        draft(self.folder)
        git(self.root, 'add', 'exports/x-posts/fixture/copy.txt')
        result = self.precommit()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('missing post-review.json', result.stderr)


if __name__ == '__main__':
    unittest.main()
