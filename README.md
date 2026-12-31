# odoo-module

[Copier](https://copier.readthedocs.io/) template to create and maintain Odoo 18.0, 19.0
and 20.0 modules the Flujen way.

Needs Copier 9.6 or later. The commands use `--trust` because, when it creates a module,
the template reads the `.copier-answers.yml` of the parent folder, the one of the
repository.

## Create a module

From the root of a module repository:

```bash
copier copy --trust gh:Flujen/odoo-module library_book
```

The technical name comes from the folder. The Odoo version, author, website and license
are proposed from what the repository says, and are saved in
`library_book/.copier-answers.yml`: the module takes them along if it moves to another
repository.

Optional parts can be added, each with an example to replace:

| Part          | Example it brings                        |
| ------------- | ---------------------------------------- |
| `controllers` | `/<module>/ping` route for logged users  |
| `data`        | System parameter                         |
| `demo`        | A demonstration record                   |
| `wizard`      | Dialog to archive records (needs model)  |
| `report`      | PDF report (needs model)                 |
| `static`      | Icon, a JavaScript service and styles    |

The generated access rights give internal users full access: adjust them before using the
module.

## Adopt an existing module

It only adds `.copier-answers.yml`; nothing else is created or changed.

```bash
copier copy --trust -d adopt=true gh:Flujen/odoo-module my_module
```

## Update from the template

With your changes committed:

```bash
cd library_book && copier update --trust
```

`update` only changes `__manifest__.py` and the answers. **Code is not touched**: no
Python, XML, CSV, JavaScript, SCSS, icons or `readme/` fragments. It does not delete or
recreate files either. In an adopted module it changes no file of the module.

It does not migrate a module to another Odoo version: do not change `odoo_version` when
updating.

## Developing the template

```bash
tests/test_template.sh
```

To install the sample modules in Odoo and run their tests, with Docker:

```bash
tests/test_odoo.sh 19.0
```

Copier uses the last tag. To publish a version: run the tests, write the change in
[CHANGELOG.md](CHANGELOG.md), push the commit, wait for CI and only then create the tag.
