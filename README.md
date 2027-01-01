# odoo-module

[![CI](https://github.com/Flujen/odoo-module/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Flujen/odoo-module/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Flujen/odoo-module)](https://github.com/Flujen/odoo-module/releases)

[Copier](https://copier.readthedocs.io/) template to create and maintain Odoo 18.0, 19.0
and 20.0 modules the Flujen way.

Needs Copier 9.8 or later. It is standalone: it reads nothing outside the module folder
and needs no particular repository around it.

**Status:** tested on the three Odoo versions. v1.0.0 will come after using it in a real module;
until then a version may change the questions or the base. See the [changelog](CHANGELOG.md).

What you can do with it:

- [Create a module](#create-a-module) that installs and passes its tests.
- [Add parts later](#add-parts-later): controllers, data, demo, wizard, report or static.
- [Translate a module](#translate-a-module).
- [Adopt an existing module](#adopt-an-existing-module) without touching it.
- [Update from the template](#update-from-the-template) without touching the code.

How it works and why: [ARCHITECTURE](ARCHITECTURE.md). To change it:
[CONTRIBUTING](CONTRIBUTING.md).

## Create a module

From the folder where the module will live:

```bash
copier copy gh:Flujen/odoo-module new_module
```

The technical name comes from the folder. The defaults are Odoo 19.0, author `Flujen`,
website `https://github.com/Flujen` and license LGPL-3. The answers are saved in
`new_module/.copier-answers.yml`.

Every new module has the same base: a model with its access rights, views, menu and test.
It also brings an example of how to extend a model with `_inherit`: a second class that adds
a field, the view that shows it and their tests. Delete it if you do not need it.

Optional parts can be added, when creating the module or later, each with an example to
replace:

| Part          | Example it brings                        |
| ------------- | ---------------------------------------- |
| `controllers` | `/<module>/ping` route for logged users  |
| `data`        | System parameter                         |
| `demo`        | A demonstration record                   |
| `wizard`      | Dialog to archive records                |
| `report`      | PDF report                               |
| `static`      | Icon, a JavaScript service and styles    |

The generated access rights give internal users full access: adjust them before using the
module.

## Add parts later

If the module was created with v0.3.0 or earlier, [update it](#update-from-the-template) and
commit first: with those versions the manifest would name files that are not created.

With your changes committed:

```bash
cd new_module && copier update -r :current: -x add_parts
```

It asks the questions again with your answers: mark the new parts and accept the rest. Your
changes are kept; if you edited the same lines the template adds to, you get a conflict to
resolve. In `depends`, keep the comment and write your dependencies below it: `report` and
`static` add `web` above. To do it without questions:

```bash
copier update --defaults -r :current: -x add_parts -d components='[controllers, demo]'
```

Do not change `model_name`: it does not add a second model, it **replaces** the one the module
has and deletes its files. Write other models by hand.

The list **replaces** the previous one, so name the parts the module already has too: the
files of a part left out are deleted (`git diff` shows it and `git restore .` undoes it).

`-r :current:` stays on the template version the module was created with, and `-x add_parts`
lets `update` write code. Neither does anything in an adopted module.

## Translate a module

Write the module in English and translate it when its texts are final. With the module
installed in a database, in Odoo 19.0 and 20.0:

```bash
odoo-bin i18n loadlang -d my_database -l es_AR
odoo-bin i18n export -d my_database -l pot es_AR -- new_module
```

The second command writes to the `i18n` folder: the original texts in `new_module.pot` and the
translation in `es_AR.po`. Fill in each empty `msgstr` and load it with
`odoo-bin -d my_database -u new_module`. Export again when the texts change: the translations
already loaded are kept.

Odoo 18.0 has no `i18n` command. Use:

```bash
odoo-bin -d my_database --load-language=es_AR --stop-after-init
odoo-bin -d my_database --modules=new_module -l es_AR --i18n-export=new_module/i18n/es_AR.po
```

New modules bring the `i18n` folder empty, and `update` does not touch it. Modules created with
v0.4.0 or earlier do not get it: in Odoo 18.0, create it before exporting.

## Adopt an existing module

It only adds `.copier-answers.yml`; nothing else is created or changed.

```bash
copier copy -d adopt=true gh:Flujen/odoo-module my_module
```

## Update from the template

With your changes committed:

```bash
cd new_module && copier update --defaults
```

`--defaults` keeps your answers without asking. If you leave it out, do not mark new parts: the
manifest would name files that are not created. To add them, see
[Add parts later](#add-parts-later).

Without `-x add_parts`, `update` only changes `__manifest__.py` and the answers. **Code is not
touched**: no Python, XML, CSV, JavaScript, SCSS, icons or `README.rst`. It does not delete or
recreate files either. In an adopted module it changes no file of the module.

It does not migrate a module to another Odoo version: do not change `odoo_version` when
updating.

## License

[MIT](LICENSE). It covers the template: what it generates is yours, under the license you
choose, without this notice.
