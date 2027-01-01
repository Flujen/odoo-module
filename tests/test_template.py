#!/usr/bin/env python3
"""Tests what the template promises with Copier: create, update without touching code, add
parts and adopt an existing module. Needs copier and git.

Usage: tests/test_template.py
"""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent
ALL_PARTS = "[controllers, data, demo, wizard, report, static]"


def run(*command, cwd):
    subprocess.run(command, cwd=cwd, check=True)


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


def snapshot(folder):
    """Every file and folder, without the two files that "update" may change."""
    return {
        str(path.relative_to(folder)): path.read_bytes() if path.is_file() else None
        for path in folder.rglob("*")
        if path.name not in ("__manifest__.py", ".copier-answers.yml")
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

    def test_create(self):
        book = self.library_book()
        plain = self.new("plain_module")
        full = self.new("full_module", "-d", f"components={ALL_PARTS}")

        manifest = (book / "__manifest__.py").read_text()
        for expected in ('"19.0.1.0.0"', '"author": "Acme"', '"license": "AGPL-3"',
                         "example.com/acme"):
            self.assertIn(expected, manifest)
        self.assertIn("module_name: library_book",
                      (book / ".copier-answers.yml").read_text())
        self.assertTrue((book / "models/library_book.py").is_file())
        self.assertTrue((book / "models/library_book_inherit.py").is_file())
        self.assertIn("============", (book / "README.rst").read_text().splitlines())

        # The answers file of the parent folder is not read
        self.assertIn('"author": "Flujen"', (plain / "__manifest__.py").read_text())
        # The base every module has, and nothing else
        self.assertEqual(
            {"models", "security", "tests", "views"},
            {path.name for path in plain.iterdir() if path.is_dir()})

        for part in ("controllers", "data", "demo", "wizard", "report", "static", "tests"):
            self.assertTrue((full / part).is_dir(), part)
        self.assertIn('"full_module/static/src/**/*"',
                      (full / "__manifest__.py").read_text())

    def test_update_does_not_touch_code(self):
        book = self.library_book()
        commit(self.repo, "module")

        # The person changes the module
        replace(book / "__manifest__.py", '"depends": ["base"]',
                '"depends": ["base", "mail"]')
        for name, line in (("models/library_book.py", "    author_name = fields.Char()"),
                           ("security/ir.model.access.csv", "# mine"),
                           ("README.rst", "Mine.")):
            with open(book / name, "a") as file:
                file.write(line + "\n")
        (book / "tests/test_library_book.py").unlink()
        commit(self.repo, "person")
        before = snapshot(book)

        # v0.2.0 of the template changes code, drops a view and adds a manifest key
        template = self.src / "template"
        replace(next(template.glob("*models*/*}}.py.jinja")),
                "name = fields.Char(required=True)", "name = fields.Char()")
        replace(template / "__manifest__.py.jinja", '"installable": True,',
                '"installable": True,\n    "application": False,')
        next(template.glob("*views*/*_views.xml.jinja")).unlink()
        commit(self.src, "v2", tag="v0.2.0")
        run("copier", "update", "--defaults", "--quiet", cwd=book)

        self.assertIn("_commit: v0.2.0", (book / ".copier-answers.yml").read_text())
        manifest = (book / "__manifest__.py").read_text()
        for expected in ('"application": False', '"depends": ["base", "mail"]',
                         '"19.0.1.0.0"', '"author": "Acme"'):
            self.assertIn(expected, manifest)
        for path in book.rglob("*"):
            if path.is_file():
                self.assertIsNone(
                    re.search(rb"^(<<<<<<<|>>>>>>>)", path.read_bytes(), re.MULTILINE),
                    f"conflict in {path}")
        self.assertEqual(before, snapshot(book), "code was touched")

    def add_parts(self, module, parts):
        commit(self.repo, "before adding")
        run("copier", "update", "--defaults", "--quiet", "-r", ":current:",
            "-x", "add_parts", "-d", f"components={parts}", cwd=module)
        for path in module.rglob("*"):
            if path.is_file():
                self.assertNotIn(b"\n<<<<<<<", path.read_bytes(), f"conflict in {path}")

    def test_add_parts(self):
        book = self.library_book()
        # The person changes the module and deletes the inheritance example
        with open(book / "models/library_book.py", "a") as file:
            file.write("    author_name = fields.Char()\n")
        replace(book / "__manifest__.py", '"depends": ["base"]',
                '"depends": ["base", "mail"]')
        (book / "models/library_book_inherit.py").unlink()

        self.add_parts(book, "[demo]")
        self.add_parts(book, "[demo, wizard]")

        for part in ("demo/library_book_demo.xml", "wizard/library_book_wizard.py",
                     "tests/test_wizard.py"):
            self.assertTrue((book / part).is_file(), part)
        manifest = (book / "__manifest__.py").read_text()
        for expected in ('"depends": ["base", "mail"]', "demo/library_book_demo.xml",
                         "wizard/library_book_wizard_views.xml"):
            self.assertIn(expected, manifest)
        self.assertIn("author_name", (book / "models/library_book.py").read_text())
        self.assertFalse((book / "models/library_book_inherit.py").exists())

    def test_update_of_a_module_without_model(self):
        """Modules created up to v0.3.0 could have no model."""
        module = self.new("no_model")
        manifest = '{"name": "No model", "version": "19.0.1.0.0"}\n'
        (module / "__manifest__.py").write_text(manifest)
        with open(module / ".copier-answers.yml", "a") as file:
            file.write("with_model: false\n")
        commit(self.repo, "module")

        for tag in ("v0.2.0", "v0.3.0"):
            commit(self.src, tag, tag=tag)
            run("copier", "update", "--defaults", "--quiet", cwd=module)
            self.assertEqual(manifest, (module / "__manifest__.py").read_text())
            commit(self.repo, tag)

    def test_adopt(self):
        old = self.repo / "old_module"
        old.mkdir()
        (old / "__manifest__.py").write_text(
            '{"name": "Old", "version": "19.0.2.0.0", "depends": ["sale"]}\n')
        (old / "__init__.py").write_text("from . import models\n")

        def files():
            return {str(p.relative_to(old)): p.read_bytes() if p.is_file() else None
                    for p in old.rglob("*") if p.name != ".copier-answers.yml"}

        original = files()
        self.new("old_module", "-d", "adopt=true")
        self.assertEqual(original, files(), "module was overwritten")
        self.assertTrue((old / ".copier-answers.yml").is_file())

        commit(self.repo, "adopted")
        run("copier", "update", "--defaults", "--quiet", cwd=old)
        self.assertEqual(original, files(), "module was touched")
        run("copier", "update", "--defaults", "--quiet", "-r", ":current:",
            "-x", "add_parts", "-d", "components=[demo]", cwd=old)
        self.assertEqual(original, files(), "module was touched")


if __name__ == "__main__":
    unittest.main(verbosity=2)
