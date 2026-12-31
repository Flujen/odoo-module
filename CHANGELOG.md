# Changelog

Versions follow [SemVer](https://semver.org/). A published tag never moves.

## v0.1.0 - 12-31-2026

- First version, split from the `module/` folder of `odoo-addons-template` v0.7.0. The
  generated modules have the same structure; their texts are now in English.
- The template is applied on the module folder, which keeps its own answers.
- `copier update` changes the manifest and the answers, never the code.
- `-d adopt=true` saves the answers of an existing module without touching it.
