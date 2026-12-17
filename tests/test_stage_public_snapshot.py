"""The explicit low-disk path must not overwrite unreviewed generated output."""

from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import stage_public_snapshot as stage


class CleanCheckoutTests(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        for name in stage.OUTPUT_PATHS:
            (self.root / name).mkdir(parents=True)

    @patch.object(stage, "verify_local_tree")
    @patch.object(stage.subprocess, "run")
    def test_clean_generated_paths_are_validated(self, git, verify):
        git.return_value = CompletedProcess([], 0, "", "")
        stage.require_clean_generated_checkout(self.root)
        self.assertEqual(git.call_args.args[0][-2:], list(stage.OUTPUT_PATHS))
        self.assertTrue(git.call_args.kwargs["check"])
        verify.assert_called_once_with(self.root / "site/public")

    @patch.object(stage, "verify_local_tree")
    @patch.object(stage.subprocess, "run")
    def test_pending_generated_changes_are_rejected(self, git, verify):
        git.return_value = CompletedProcess([], 0, " M site/public/data/stats.json\n", "")
        with self.assertRaisesRegex(ValueError, "Generated site directories have changes"):
            stage.require_clean_generated_checkout(self.root)
        verify.assert_not_called()

    @patch.object(stage, "verify_local_tree")
    @patch.object(stage.subprocess, "run")
    def test_output_symlink_is_rejected_even_with_clean_git(self, git, verify):
        git.return_value = CompletedProcess([], 0, "", "")
        (self.root / "site/public/data").symlink_to(self.root / "outside")
        with self.assertRaisesRegex(ValueError, "contains a symlink"):
            stage.require_clean_generated_checkout(self.root)
        verify.assert_not_called()

    @patch.object(stage, "verify_local_tree", side_effect=ValueError("Asset hash mismatch"))
    @patch.object(stage.subprocess, "run")
    def test_bad_baseline_manifest_is_rejected(self, git, verify):
        git.return_value = CompletedProcess([], 0, "", "")
        with self.assertRaisesRegex(ValueError, "Asset hash mismatch"):
            stage.require_clean_generated_checkout(self.root)
