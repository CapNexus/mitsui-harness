"""The commit step must not fail when the work was already merged and only the plan is left.

    uv run --with-requirements harness/drivers/requirements.txt python -m unittest discover -s harness/tests -v
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "harness", "drivers"))

import run_plan_build as rpb  # noqa: E402


def git(repo, *args):
    subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", *args],
                   check=True, capture_output=True)


class SettleNoCommit(unittest.TestCase):
    def setUp(self):
        self.cwd = os.getcwd()
        self.repo = tempfile.mkdtemp(prefix="harness-settle-")
        git(self.repo, "init", "-q")
        os.makedirs(os.path.join(self.repo, "specs"))
        self.plan = os.path.join(self.repo, "specs", "plan.md")
        with open(self.plan, "w") as fh:
            fh.write("v1\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.pbc = rpb.PlanBuildContext("F99-S01", "issue", "p", "builder", "reviewer", self.repo,
                                        base_ref="a" * 40, repo_dir=self.repo)

    def tearDown(self):
        os.chdir(self.cwd)
        shutil.rmtree(self.repo, ignore_errors=True)

    def test_only_plan_dirty_is_committed_by_driver(self):
        with open(self.plan, "w") as fh:
            fh.write("v2\n")
        before = self.pbc.head()
        msg = rpb.settle_no_commit(self.pbc, self.plan, "")
        self.assertIn("committed the plan file only", msg)
        self.assertNotEqual(self.pbc.head(), before)
        self.assertEqual(rpb._changed_files(self.repo), [])

    def test_clean_tree_is_already_implemented(self):
        before = self.pbc.head()
        msg = rpb.settle_no_commit(self.pbc, self.plan, "")
        self.assertIn("already implemented", msg)
        self.assertEqual(self.pbc.head(), before)

    def test_other_uncommitted_file_still_fails(self):
        with open(os.path.join(self.repo, "code.sh"), "w") as fh:
            fh.write("x\n")
        with self.assertRaises(RuntimeError) as cm:
            rpb.settle_no_commit(self.pbc, self.plan, "")
        self.assertIn("code.sh", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
