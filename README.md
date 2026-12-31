# odoo-module

[Copier](https://copier.readthedocs.io/) template to create and maintain Odoo 18.0, 19.0
and 20.0 modules the Flujen way.

Needs Copier 9.6 or later. It is standalone: it reads nothing outside the module folder
and needs no particular repository around it.

## Create a module

From the folder where the module will live:

```bash
copier copy gh:Flujen/odoo-module new_module
```

The technical name comes from the folder. The defaults are Odoo 19.0, author `Flujen`,
website `https://github.com/Flujen` and license LGPL-3. The answers are saved in
`new_module/.copier-answers.yml`.

Every new module comes with at least one test. With no model, `controllers` or `data`, it
only checks that the module installs: add your own tests with your code.

A model brings an example of how to extend one with `_inherit`: a second class that adds a
field, the view that shows it and its test. Delete it if you do not need it.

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
copier copy -d adopt=true gh:Flujen/odoo-module my_module
```

## Update from the template

With your changes committed:

```bash
cd new_module && copier update
```

`update` only changes `__manifest__.py` and the answers. **Code is not touched**: no
Python, XML, CSV, JavaScript, SCSS, icons or `README.rst`. It does not delete or recreate files
either. In an adopted module it changes no file of the module.

It does not migrate a module to another Odoo version: do not change `odoo_version` when
updating.

## Developing the template

```bash
tests/test_template.py
```

To install the sample modules in Odoo and run their tests, with Docker:

```bash
tests/test_odoo.py 19.0
```

Copier uses the last tag. To publish a version: run the tests, write the change in
[CHANGELOG.md](CHANGELOG.md), push the commit, wait for CI and only then create the tag.

## License

[MIT](LICENSE). It covers the template: what it generates is yours, under the license you
choose, without this notice.
