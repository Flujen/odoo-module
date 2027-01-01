# Contributing

How to change, test and publish the template. To understand it first, read
[ARCHITECTURE](ARCHITECTURE.md).

Everything in the repository is written in English.

## Test

Needs Copier, git and, for the second one, Docker:

```bash
tests/test_template.py
tests/test_odoo.py 19.0
```

- `test_template.py` checks what the README promises: that each operation creates what it
  should, keeps the changes of the author and leaves no conflicts.
- `test_odoo.py` creates three modules (the base, one with every part, and one that gets the
  parts later), installs them in the official Odoo image and runs their tests. It fails if a
  module runs none.

Both use the files as they are, without committing. The CI runs them in each pull request and
on `main`, the second one in 18.0, 19.0 and 20.0.

## Add an optional part

1. `copier.yml`: the option in `components`. If the part brings a file type that is not in
   `_exclude`, add it there, or `update` will write it in existing modules.
2. `template/`: a folder named `{% if 'my_part' in components %}my_part{% endif %}`, with an
   example to replace.
3. `template/`: what the part needs in `__manifest__.py.jinja`, `__init__.py.jinja` and the
   access rights.
4. `template/tests/`: a test of the example, and its line in `__init__.py.jinja`.
5. `tests/`: the part in `ALL_PARTS`, in both files, and in `test_create_with_all_parts`.
6. `README.md`: its row in the table of parts.

## Publish a version

Copier uses the highest tag, so a change reaches nobody until it is published. A published tag
never moves. Changes to documentation, tests or examples need no version.

1. In the pull request, write the change in [CHANGELOG.md](CHANGELOG.md) under the new version
   and its date.
2. Merge it and wait for the CI on `main`.
3. Tag that commit and create the release with the text of the changelog:

   ```bash
   git switch main && git pull
   git tag -a v0.6.0 -m v0.6.0 && git push origin v0.6.0
   gh release create v0.6.0 --verify-tag --title v0.6.0 --notes "..."
   ```

## Regenerate the examples

Only when the generated code changes enough to be worth showing. They come from a published
version, so this goes after the release:

```bash
mkdir -p examples/v0.6.0 && cd examples/v0.6.0
copier copy --defaults -r v0.6.0 gh:Flujen/odoo-module new_module
copier copy --defaults -r v0.6.0 -d components='[controllers, report]' gh:Flujen/odoo-module new_module_2
```
