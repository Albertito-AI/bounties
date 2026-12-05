"""Offline regression tests: failed source queries must not replace the board."""

import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import generate_readme as board


def response(stdout="", returncode=0):
    return subprocess.CompletedProcess([], returncode, stdout, "query unavailable")


class BoardRefreshTests(unittest.TestCase):
    def test_partial_repository_failure_does_not_return_incomplete_board(self):
        with patch.object(board, "REPOS", ["owner/one", "owner/two"]), patch.object(
            board.subprocess, "run", side_effect=[response("[]"), response(returncode=1)]
        ):
            with self.assertRaisesRegex(RuntimeError, "owner/two"):
                board.fetch_bounty_issues({})

    def test_pull_request_query_failure_is_not_reported_as_unknown_status(self):
        issue = {
            "number": 42,
            "title": "Example",
            "labels": [{"name": "bounty-S"}],
            "url": "https://github.com/owner/one/issues/42",
            "state": "CLOSED",
            "comments": [],
            "closedByPullRequestsReferences": [
                {"number": 43, "url": "https://github.com/owner/one/pull/43"}
            ],
        }
        with patch.object(board, "REPOS", ["owner/one"]), patch.object(
            board.subprocess,
            "run",
            side_effect=[response(json.dumps([issue])), response(returncode=1)],
        ):
            with self.assertRaisesRegex(RuntimeError, "owner/one#43"):
                board.fetch_bounty_issues({})

    def test_failed_refresh_leaves_existing_readme_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            readme = Path(directory, "README.md")
            readme.write_text("Existing verified bounty board\n", encoding="utf-8")
            with patch.object(board, "ROOT_DIR", directory), patch.object(
                board, "load_local_titles", return_value={}
            ), patch.object(board, "REPOS", ["owner/one"]), patch.object(
                board.subprocess, "run", return_value=response(returncode=1)
            ), patch.object(board.sys, "argv", ["generate_readme.py"]), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(board.main(), 1)
            self.assertEqual(
                readme.read_text(encoding="utf-8"), "Existing verified bounty board\n"
            )

    def test_successful_query_uses_local_title_and_merged_status(self):
        issue = {
            "number": 42,
            "title": "Remote title",
            "labels": [{"name": "bounty-S"}],
            "url": "https://github.com/owner/one/issues/42",
            "state": "CLOSED",
            "comments": [{"body": "Review completed"}],
            "closedByPullRequestsReferences": [
                {"number": 43, "url": "https://github.com/owner/one/pull/43"}
            ],
        }
        with patch.object(board, "REPOS", ["owner/one"]), patch.object(
            board.subprocess,
            "run",
            side_effect=[response(json.dumps([issue])), response("MERGED\n")],
        ):
            issues = board.fetch_bounty_issues({"owner/one#42": "Reviewed title"})
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["title"], "Reviewed title")
        self.assertEqual(issues[0]["status"], "Merged")
        self.assertEqual(issues[0]["comments"], 1)
        self.assertIn("Reviewed title", board.render_readme(issues))


if __name__ == "__main__":
    unittest.main()
