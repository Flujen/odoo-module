# Architecture

How the template works and why it is the way it is. To use it, read the
[README](README.md); to change it, [CONTRIBUTING](CONTRIBUTING.md).

## Purpose

Give every Odoo module the same starting point, with tests from the first day, and keep the
part that belongs to the template up to date.

It is a starting point, not a finished module. It aims to be practical, quick and flexible
rather than to fit every case: what a module does not need is deleted by hand, and `update`
does not bring it back.

It does not:

- Migrate modules to another Odoo version.
- Create the repository that holds the modules:
  [odoo-repo](https://github.com/Flujen/odoo-repo) does.
- Run Odoo. A third template, `odoo-env`, is planned for the environments.

## Map

| Path                     | What it holds                                                  |
| ------------------------ | -------------------------------------------------------------- |
| `copier.yml`             | The questions, and what each operation may write               |
| `template/`              | The files of a module. Only the ones in `.jinja` are rendered  |
| `tests/test_template.py` | Tests of the template with Copier                              |
| `tests/test_odoo.py`     | Installs sample modules in Odoo and runs their tests           |
| `examples/`              | Modules generated with published versions, to read             |
| `.github/workflows/`     | CI: both tests, the second one on each Odoo version            |

## How it works

Copier asks the questions in `copier.yml`, renders `template/` with the answers and saves
them in the module's `.copier-answers.yml`, with the version of the template. `update` reads
that file to know what the module was created with.

File and folder names are templates too. One that renders to nothing is not created, and that
is how optional parts work: `{% if 'wizard' in components %}wizard{% endif %}`.

What each operation writes:

| Operation                                   | Manifest | Code           | Answers |
| ------------------------------------------- | -------- | -------------- | ------- |
| `copier copy`                               | Creates  | Creates        | Creates |
| `copier update`                             | Merges   | No             | Updates |
| `copier update -r :current: -x add_parts`   | Merges   | Adds the parts | Updates |
| `copier copy -d adopt=true`                 | No       | No             | Creates |
| Either `update` in an adopted module        | No       | No             | Updates |

The `_exclude` list in `copier.yml` does this. In an `update` it leaves out every file type
with code, and the `i18n` folder. `add_parts` is not a Copier option: it is an exclude pattern
that matches no file, and the list checks whether it is there. It is not an answer passed with
`-d` because Copier applies exclude patterns to every render of an update, and answers not.

The Odoo versions share one set of files. The differences are conditions on `odoo_version`:
the version in the manifest and, in 20.0, `ir.access.csv` instead of `ir.model.access.csv`.

## Decisions

| Decision                                         | Why                                                                                                 |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------------- |
| `update` does not touch code                     | After creating the module, the code belongs to its author                                           |
| Nothing is read outside the module folder        | The module can move to another repository, and `update` needs no `--trust`                          |
| Every module has a model, with views and a test  | One base to maintain and test. A module that only extends others keeps the `_inherit` example       |
| Every module brings tests                        | Without them nobody knows whether it works, so a sample module that runs none fails the CI          |
| `depends` has one line per dependency            | The template adds `web` above the comment and the author writes below it, without conflicts         |
| `i18n` comes empty                               | Modules are written in English and translated later; Odoo exports the texts the module really has   |
| One branch for all Odoo versions                 | Copier updates to the highest tag, not to the last one of a branch                                  |

## Known limits

- A folder name that is not a valid module name (`My-Module`) ends in a Python traceback. The
  message to read is the last one.
- Changing `model_name` in an existing module replaces its model and deletes its files.
- A module that already has a folder of its own with the name of a part, such as `controllers`,
  gets a conflict in its `__init__.py` when that part is added.
- The translation commands in the README were run in Odoo 19.0. Those for 18.0 and 20.0 come
  from reading the Odoo source.
