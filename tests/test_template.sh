#!/usr/bin/env bash
# Tests what the template promises with Copier: create, update without touching code and
# adopt an existing module. Needs copier and git.
set -euo pipefail

template="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

commit() {
  git add -A
  git -c user.name=test -c user.email=test@example.com -c commit.gpgsign=false \
    commit --quiet -m "$1"
}
tag() { git -c tag.gpgsign=false tag "$1"; }
fail() {
  echo "ERROR: $1" >&2
  exit 1
}
new() { copier copy --trust --defaults --quiet "$@"; }

# A repository with the current template, to test uncommitted content
src="$work/src"
mkdir "$src"
cp -R "$template/copier.yml" "$template/template" "$src/"
(cd "$src" && git init --quiet && commit v1 && tag v0.1.0)

# A module repository with its answers
repo="$work/repo"
mkdir "$repo"
cat >"$repo/.copier-answers.yml" <<'YAML'
license: AGPL-3
odoo_version: "19.0"
org_name: Acme
repo_website: https://example.com/acme
YAML
(cd "$repo" && git init --quiet && commit repo)

echo "=== Create"
new "$src" "$repo/library_book"
mkdir "$repo/empty_module"
(cd "$repo/empty_module" && new -d with_model=false "$src" .)
grep -q '"author": "Acme"' "$repo/empty_module/__manifest__.py" || fail "author with destination ."
new -d components='[controllers, data, demo, wizard, report, static]' \
  "$src" "$repo/full_module"
manifest="$repo/library_book/__manifest__.py"
grep -q '"19.0.1.0.0"' "$manifest" || fail "version"
grep -q '"author": "Acme"' "$manifest" || fail "author"
grep -q '"license": "AGPL-3"' "$manifest" || fail "license"
grep -q 'example.com/acme' "$manifest" || fail "website"
grep -q 'module_name: library_book' "$repo/library_book/.copier-answers.yml" ||
  fail "the name did not come from the folder"
test -f "$repo/library_book/models/library_book.py" || fail "missing model"
test ! -e "$repo/empty_module/models" || fail "unwanted model"
for part in controllers data demo wizard report static tests; do
  test -d "$repo/full_module/$part" || fail "missing $part"
done

echo "=== Without repository answers, Flujen defaults apply"
mkdir "$work/alone"
new "$src" "$work/alone/solo_module"
grep -q '"author": "Flujen"' "$work/alone/solo_module/__manifest__.py" || fail "author"

echo "=== Update does not touch code"
(
  cd "$repo"
  commit modules
  cd library_book
  sed -i.bak 's/"depends": \["base"\]/"depends": ["base", "mail"]/' __manifest__.py
  rm __manifest__.py.bak
  echo "    author_name = fields.Char()" >>models/library_book.py
  echo "# mine" >>security/ir.model.access.csv
  rm tests/test_library_book.py
  commit person
)
cp -R "$repo/library_book" "$work/before"
(
  cd "$src"
  # v0.2.0 changes code, drops a view and adds a manifest key
  sed -i.bak 's/name = fields.Char(required=True)/name = fields.Char()/' \
    "template/{% if with_model %}models{% endif %}/{{ model_name.replace('.', '_') }}.py.jinja"
  sed -i.bak 's/"installable": True,/"installable": True,\n    "application": False,/' \
    template/__manifest__.py.jinja
  find . -name '*.bak' -delete
  rm "template/{% if with_model %}views{% endif %}/{{ model_name.replace('.', '_') }}_views.xml.jinja"
  commit v2 && tag v0.2.0
)
(cd "$repo/library_book" && copier update --trust --defaults --quiet)
cd "$repo/library_book"
grep -q '_commit: v0.2.0' .copier-answers.yml || fail "not updated"
grep -q '"application": False' __manifest__.py || fail "new key not added"
grep -q '"depends": \["base", "mail"\]' __manifest__.py || fail "lost dependencies"
grep -q '"19.0.1.0.0"' __manifest__.py || fail "lost version"
grep -q '"author": "Acme"' __manifest__.py || fail "lost author"
if grep -rnE '^(<<<<<<<|>>>>>>>)' .; then fail "conflicts"; fi
diff -r -x __manifest__.py -x .copier-answers.yml "$work/before" . || fail "code was touched"
cd "$work"

echo "=== Adopt an existing module"
mkdir "$repo/old_module"
printf '{"name": "Old", "version": "19.0.2.0.0", "depends": ["sale"]}\n' \
  >"$repo/old_module/__manifest__.py"
printf 'from . import models\n' >"$repo/old_module/__init__.py"
cp -R "$repo/old_module" "$work/old.orig"
new -d adopt=true "$src" "$repo/old_module"
diff -x .copier-answers.yml "$work/old.orig" "$repo/old_module" ||
  fail "module was overwritten"
test -f "$repo/old_module/.copier-answers.yml" || fail "missing answers"
(cd "$repo" && commit adopted)
(cd "$repo/old_module" && copier update --trust --defaults --quiet)
diff -x .copier-answers.yml "$work/old.orig" "$repo/old_module" || fail "module was touched"

echo "OK"
