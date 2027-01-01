# Changelog

Versions follow [SemVer](https://semver.org/). A published tag never moves.

## v0.5.1 - 01-01-2027

- The JavaScript and the menu of a new module have the format that `odoo-repo` checks.

## v0.5.0 - 01-01-2027

- New modules bring an empty `i18n` folder for their translations, and `update` never
  touches it. Modules created with v0.4.0 or earlier do not get it.
- The README explains how to translate a module, and warns that changing `model_name`
  replaces the model.

## v0.4.0 - 01-01-2027

- A new model comes with an example of extending it with `_inherit`: a field, an inherited
  view and their tests. Existing modules do not get it.
- Every new module has the same base: a model with access rights, views, menu and test.
  The `with_model` question is gone, and modules created without a model can no longer be
  updated.
- `depends` has one dependency per line, with yours below a comment, so adding `report` or
  `static` does not conflict with them. If you had edited `depends`, the first `update`
  gives a conflict there, only once.
- Optional parts can be added to an existing module:
  `copier update -r :current: -x add_parts`. Update modules created with v0.3.0 or earlier
  first.
- Needs Copier 9.8 or later.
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
