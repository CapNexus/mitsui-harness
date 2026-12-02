"""_resolve_plan must accept every first-line SPEC format the plan prompts ask for.

    uv run --with-requirements harness/drivers/requirements.txt python -m unittest discover -s harness/tests -v
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "harness", "drivers"))

import run_plan_build as rpb  # noqa: E402


class ResolvePlan(unittest.TestCase):
    def setUp(self):
        self.cwd = os.getcwd()
        self.parent = tempfile.mkdtemp(prefix="harness-resolve-")
        self.repo = os.path.join(self.parent, "project-mep-AWS-Code")
        os.makedirs(os.path.join(self.repo, "plans"))
        with open(os.path.join(self.repo, "plans", "F04-S04-x.md"), "w") as fh:
            fh.write("# F04-S04\n")
        os.chdir(self.parent)
        self.pbc = types.SimpleNamespace(repo_dir=self.repo)
        self.expected = "project-mep-AWS-Code/plans/F04-S04-x.md"

    def tearDown(self):
        os.chdir(self.cwd)
        shutil.rmtree(self.parent, ignore_errors=True)

    def test_bare_repo_relative_path(self):
        self.assertEqual(rpb._resolve_plan("plans/F04-S04-x.md", self.pbc), self.expected)

    def test_bare_parent_relative_path(self):
        self.assertEqual(rpb._resolve_plan(self.expected, self.pbc), self.expected)

    def test_plan_file_label_parent_relative(self):
        line = "plan_file: project-mep-AWS-Code/plans/F04-S04-x.md"
        self.assertEqual(rpb._resolve_plan(line, self.pbc), self.expected)

    def test_plan_file_label_repo_relative_with_backticks(self):
        self.assertEqual(rpb._resolve_plan("plan_file: `plans/F04-S04-x.md`", self.pbc), self.expected)

    def test_missing_file_is_none(self):
        self.assertIsNone(rpb._resolve_plan("plan_file: plans/missing.md", self.pbc))


if __name__ == "__main__":
    unittest.main()
