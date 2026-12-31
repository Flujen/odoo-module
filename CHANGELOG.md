# Changelog

Versions follow [SemVer](https://semver.org/). A published tag never moves.

## Unreleased

- A new model comes with an example of extending it with `_inherit`: a field, an inherited
  view and a test. Existing modules do not get it.
- Every new module has tests: one with no model, `controllers` or `data` checks that it
  installs. Existing modules get no test, because `update` does not touch code.
- The `static` part loads everything under `static/src`, not only `js/*.js` and
  `scss/*.scss`. `update` brings this to the manifest of existing modules.
- The template's own tests are written in Python instead of Bash.

## v0.3.0 - 12-31-2026

- The generated Python code has type hints. Existing modules keep their code.
- The template is published under the MIT license.

## v0.2.0 - 12-31-2026

- The template is standalone: it reads nothing outside the module folder, so `--trust`
  is no longer needed. The defaults are Flujen's.
- New modules bring a `README.rst` in their root instead of `readme/DESCRIPTION.rst`.
  Existing modules keep what they have.
- The answers file and the menu item XML are no longer formatted to suit another
  repository's formatter, which may rewrite them on its first run.

## v0.1.0 - 12-31-2026

- First version, split from the `module/` folder of `odoo-addons-template` v0.7.0. The
  generated modules have the same structure; their texts are now in English.
- The template is applied on the module folder, which keeps its own answers.
- `copier update` changes the manifest and the answers, never the code.
- `-d adopt=true` saves the answers of an existing module without touching it.
