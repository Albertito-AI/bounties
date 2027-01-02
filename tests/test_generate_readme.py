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
    def test_actions_missing_token_stops_before_queries_or_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            readme = Path(directory, "README.md")
            readme.write_bytes(b"Verified board\n")
            for supplied in ({}, {"GH_TOKEN": ""}, {"GH_TOKEN": "   "}):
                env = {"GITHUB_ACTIONS": "true", **supplied}
                with (
                    self.subTest(supplied=supplied),
                    patch.dict(board.os.environ, env, clear=True),
                    patch.object(board, "ROOT_DIR", directory),
                    patch.object(board.subprocess, "run") as run,
                    contextlib.redirect_stderr(io.StringIO()) as errors,
                ):
                    self.assertEqual(board.main(), 1)
                    run.assert_not_called()
                    self.assertIn("GH_PAT", errors.getvalue())
                    self.assertIn("GH_TOKEN", errors.getvalue())
                    self.assertEqual(readme.read_bytes(), b"Verified board\n")

    def test_configured_actions_and_local_gh_still_report_query_errors_safely(self):
        for env in (
            {"GITHUB_ACTIONS": "true", "GH_TOKEN": "test-marker"},
            {"GITHUB_ACTIONS": "true", "GITHUB_TOKEN": "test-marker"},
            {},
        ):
            with (
                self.subTest(keys=list(env)),
                patch.dict(board.os.environ, env, clear=True),
                patch.object(board, "load_local_titles", return_value={}),
                patch.object(board, "REPOS", ["owner/one"]),
                patch.object(
                    board.subprocess, "run",
                    return_value=subprocess.CompletedProcess([], 1, "", "test-marker"),
                ) as run,
                contextlib.redirect_stderr(io.StringIO()) as errors,
            ):
                self.assertEqual(board.main(), 1)
                run.assert_called_once()
                self.assertIn("Failed to query owner/one", errors.getvalue())
                self.assertNotIn("test-marker", errors.getvalue())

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

    def test_fork_pr_cannot_borrow_the_same_number_from_the_issue_repo(self):
        fork = "https://github.com/fork/one/pull/43"
        issue = {
            "number": 42, "title": "Example", "labels": [], "state": "CLOSED",
            "url": "https://github.com/owner/one/issues/42",
            "closedByPullRequestsReferences": [
                {"number": 43, "url": fork},
                {"number": 43, "url": "https://github.com/Owner/One/pull/43"},
            ],
        }
        with patch.object(board, "REPOS", ["owner/one"]), patch.object(
            board.subprocess, "run",
            side_effect=[response(json.dumps([issue])), response("MERGED"), response("MERGED")],
        ) as calls:
            issues = board.fetch_bounty_issues({})
        self.assertEqual(calls.call_count, 2)
        self.assertEqual(calls.call_args.args[0][:6], ["gh", "pr", "view", "43", "-R", "owner/one"])
        self.assertEqual([pr["state"] for pr in issues[0]["prs"]], ["UNKNOWN", "MERGED"])
        self.assertEqual(issues[0]["status"], "Merged")
        self.assertIn(f"[#43 (unknown)]({fork})", board.render_readme(issues))

    def test_unverified_references_do_not_change_issue_status_or_trigger_lookups(self):
        issue = {
            "number": 42, "title": "Example", "labels": [], "state": "OPEN",
            "url": "https://github.com/owner/one/issues/42",
            "closedByPullRequestsReferences": [
                {"number": 43, "url": "https://github.com/owner/two/pull/43"},
                {"number": 43, "url": "https://github.com/owner/one/pull/44"},
                {"number": 43, "url": "https://example.org/owner/one/pull/43"},
                {"number": "43", "url": "https://github.com/owner/one/pull/43"},
                None,
            ],
        }
        with patch.object(board, "REPOS", ["owner/one"]), patch.object(
            board.subprocess, "run", side_effect=[response(json.dumps([issue]))],
        ) as calls:
            issues = board.fetch_bounty_issues({})
        calls.assert_called_once()
        self.assertEqual(issues[0]["status"], "Open")
        self.assertEqual([pr["state"] for pr in issues[0]["prs"]], ["UNKNOWN"] * 5)
        rendered = board.render_readme(issues)
        self.assertIn("PR state unknown", rendered)
        self.assertNotIn("example.org", rendered)
        self.assertNotIn("/one/pull/", rendered)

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

    def test_unsafe_refresh_preserves_existing_board(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root, "README.md")
            path.write_text("verified", encoding="utf-8")
            for effect in (
                subprocess.TimeoutExpired("gh", 30), [response("{")],
                [response("[]")], [response(json.dumps([{}] * 1000))],
            ):
                with (
                    self.subTest(failure=type(effect).__name__),
                    patch.object(board, "ROOT_DIR", root),
                    patch.object(board, "REPOS", ["owner/one"]),
                    patch.object(board.sys, "argv", ["generate_readme.py"]),
                    patch.object(board.subprocess, "run", side_effect=effect) as calls,
                    patch.dict(board.os.environ, {}, clear=True),
                    contextlib.redirect_stderr(io.StringIO()),
                ):
                    self.assertEqual(board.main(), 1)
                    self.assertEqual(calls.call_args.kwargs["timeout"], 30)
                    self.assertEqual(path.read_text(encoding="utf-8"), "verified")

    def test_failed_replace_preserves_readme_and_removes_temporary_file(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root, "README.md")
            path.write_text("verified", encoding="utf-8")
            with (
                patch.object(board, "ROOT_DIR", root),
                patch.object(board.sys, "argv", ["generate_readme.py"]),
                patch.dict(board.os.environ, {}, clear=True),
                patch.object(board, "fetch_bounty_issues", return_value=[{}]),
                patch.object(board, "render_readme", return_value="replacement"),
                patch.object(Path, "replace", side_effect=OSError),
                self.assertRaises(OSError),
            ):
                board.main()
            self.assertEqual(path.read_text(encoding="utf-8"), "verified")
            self.assertEqual(list(Path(root).iterdir()), [path])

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
