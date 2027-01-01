#!/usr/bin/env python3
"""Tests what the template promises with Copier: create, update without touching code, add
parts and adopt an existing module. Needs copier and git.

Usage: tests/test_template.py
"""

import ast
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent
ALL_PARTS = "[controllers, data, demo, wizard, report, static]"


def run(*command, cwd):
    # Without input, an unexpected question fails instead of waiting for an answer
    subprocess.run(command, cwd=cwd, check=True, stdin=subprocess.DEVNULL)


def commit(repo, message, tag=None):
    git = ("git", "-c", "user.name=test", "-c", "user.email=test@example.com",
           "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false")
    run(*git, "add", "-A", cwd=repo)
    run(*git, "commit", "--quiet", "--allow-empty", "-m", message, cwd=repo)
    if tag:
        run(*git, "tag", tag, cwd=repo)


def replace(path, old, new):
    text = path.read_text()
    assert old in text, f"{path.name} has no {old!r}"
    path.write_text(text.replace(old, new))


def snapshot(folder, ignore=("__manifest__.py", ".copier-answers.yml")):
    """Every file and folder, without the files that "update" may change."""
    return {
        str(path.relative_to(folder)): path.read_bytes() if path.is_file() else None
        for path in folder.rglob("*")
        if path.name not in ignore
    }


class TestTemplate(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)
        # A repository with the current template, to test uncommitted content
        self.src = self.work / "src"
        shutil.copytree(TEMPLATE / "template", self.src / "template")
        shutil.copy(TEMPLATE / "copier.yml", self.src)
        run("git", "init", "--quiet", cwd=self.src)
        commit(self.src, "v1", tag="v0.1.0")
        # A repository that holds modules, with answers the template must ignore
        self.repo = self.work / "repo"
        self.repo.mkdir()
        (self.repo / ".copier-answers.yml").write_text("org_name: Ignored\n")
        run("git", "init", "--quiet", cwd=self.repo)
        commit(self.repo, "repo")

    def new(self, name, *options):
        """Creates a module from inside its folder, as a person would with "."."""
        module = self.repo / name
        module.mkdir(exist_ok=True)
        run("copier", "copy", "--defaults", "--quiet", *options, str(self.src), ".",
            cwd=module)
        return module

    def library_book(self):
        return self.new("library_book", "-d", "license=AGPL-3", "-d", "org_name=Acme",
                        "-d", "repo_website=https://example.com/acme")

    def assert_no_conflicts(self, module):
        for path in module.rglob("*"):
            if path.is_file():
                self.assertIsNone(
                    re.search(rb"^(<<<<<<<|>>>>>>>)", path.read_bytes(), re.MULTILINE),
                    f"conflict in {path}")

    def test_create_uses_the_answers(self):
        book = self.library_book()
        manifest = (book / "__manifest__.py").read_text()
        for expected in ('"19.0.1.0.0"', '"author": "Acme"', '"license": "AGPL-3"',
                         "example.com/acme"):
            self.assertIn(expected, manifest)
        self.assertIn("module_name: library_book",
                      (book / ".copier-answers.yml").read_text())
        self.assertIn("============", (book / "README.rst").read_text().splitlines())

    def test_create_only_the_base(self):
        plain = self.new("plain_module")
        self.assertEqual(
            {"i18n", "models", "security", "tests", "views"},
            {path.name for path in plain.iterdir() if path.is_dir()})
        self.assertTrue((plain / "models/plain_module.py").is_file())
        self.assertTrue((plain / "models/plain_module_inherit.py").is_file())
        # The answers file of the parent folder is not read
        self.assertIn('"author": "Flujen"', (plain / "__manifest__.py").read_text())

    def test_create_with_all_parts(self):
        full = self.new("full_module", "-d", f"components={ALL_PARTS}")
        for part in ("controllers", "data", "demo", "wizard", "report", "static"):
            self.assertTrue((full / part).is_dir(), part)
        self.assertIn('"full_module/static/src/**/*"',
                      (full / "__manifest__.py").read_text())

    def test_update_does_not_touch_code(self):
        book = self.library_book()
        commit(self.repo, "module")

        # The person changes the module
        replace(book / "__manifest__.py", '        "base",\n',
                '        "base",\n        "mail",\n')
        for name, line in (("models/library_book.py", "    author_name = fields.Char()"),
                           ("security/ir.model.access.csv", "# mine"),
                           ("README.rst", "Mine.")):
            with open(book / name, "a") as file:
                file.write(line + "\n")
        (book / "tests/test_library_book.py").unlink()
        (book / "i18n/es_AR.po").write_text("# mine\n")
        commit(self.repo, "person")
        before = snapshot(book)

        # v0.2.0 of the template changes code, drops a view, and adds a translation and a
        # manifest key
        template = self.src / "template"
        replace(next(template.glob("*models*/*}}.py.jinja")),
                "name = fields.Char(required=True)", "name = fields.Char()")
        replace(template / "__manifest__.py.jinja", '"installable": True,',
                '"installable": True,\n    "application": False,')
        next(template.glob("*views*/*_views.xml.jinja")).unlink()
        (template / "i18n/es_AR.po").write_text("# template\n")
        commit(self.src, "v2", tag="v0.2.0")
        run("copier", "update", "--defaults", "--quiet", cwd=book)

        self.assertIn("_commit: v0.2.0", (book / ".copier-answers.yml").read_text())
        manifest = (book / "__manifest__.py").read_text()
        for expected in ('"application": False', '        "base",\n        "mail",\n    ],',
                         '"19.0.1.0.0"', '"author": "Acme"'):
            self.assertIn(expected, manifest)
        self.assert_no_conflicts(book)
        self.assertEqual(before, snapshot(book), "code was touched")

    def add_parts(self, module, parts):
        commit(self.repo, "before adding")
        run("copier", "update", "--defaults", "--quiet", "-r", ":current:",
            "-x", "add_parts", "-d", f"components={parts}", cwd=module)
        self.assert_no_conflicts(module)

    def test_add_parts(self):
        book = self.library_book()
        # The person changes the module and deletes the inheritance example
        with open(book / "models/library_book.py", "a") as file:
            file.write("    author_name = fields.Char()\n")
        replace(book / "__manifest__.py", '        "base",\n',
                '        "base",\n        "mail",\n')
        (book / "models/library_book_inherit.py").unlink()

        self.add_parts(book, "[demo]")
        self.add_parts(book, "[demo, wizard]")

        for part in ("demo/library_book_demo.xml", "wizard/library_book_wizard.py",
                     "tests/test_wizard.py"):
            self.assertTrue((book / part).is_file(), part)
        manifest = (book / "__manifest__.py").read_text()
        for expected in ('        "base",\n        "mail",\n    ],', "demo/library_book_demo.xml",
                         "wizard/library_book_wizard_views.xml"):
            self.assertIn(expected, manifest)
        self.assertIn("author_name", (book / "models/library_book.py").read_text())
        self.assertFalse((book / "models/library_book_inherit.py").exists())

    def test_add_a_part_that_needs_web(self):
        """The template adds "web" next to the dependencies the person edited."""
        module = self.new("library_book")
        replace(module / "__manifest__.py", '        "base",\n',
                '        "sale",\n        "mail",\n')
        self.add_parts(module, "[report]")
        manifest = ast.literal_eval((module / "__manifest__.py").read_text())
        self.assertEqual(["web", "sale", "mail"], manifest["depends"])

    def test_adopt_does_not_touch_the_module(self):
        old = self.repo / "old_module"
        old.mkdir()
        (old / "__manifest__.py").write_text('{"name": "Old", "depends": ["sale"]}\n')
        (old / "__init__.py").write_text("from . import models\n")
        original = snapshot(old, ignore=())

        def assert_untouched():
            self.assertEqual(original, snapshot(old, ignore=(".copier-answers.yml",)))

        self.new("old_module", "-d", "adopt=true")
        assert_untouched()
        self.assertTrue((old / ".copier-answers.yml").is_file())

        commit(self.repo, "adopted")
        run("copier", "update", "--defaults", "--quiet", cwd=old)
        assert_untouched()
        self.add_parts(old, "[demo]")
        assert_untouched()


if __name__ == "__main__":
    unittest.main(verbosity=2)
