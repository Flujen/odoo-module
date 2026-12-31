#!/usr/bin/env bash
# Generates sample modules, installs them and runs their tests on the official Odoo image.
# Needs copier and Docker.
# Usage: tests/test_odoo.sh 19.0
set -euo pipefail

version="${1:?Usage: tests/test_odoo.sh <Odoo version>}"
template="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
id="test-odoo-module-$$"
cleanup() {
  docker rm -f -v "$id-db" >/dev/null 2>&1 || true
  docker network rm "$id" >/dev/null 2>&1 || true
  rm -rf "$work"
}
trap cleanup EXIT

# Copied without .git to test the current content and not the last tag
mkdir "$work/src" "$work/addons"
cp -R "$template/copier.yml" "$template/template" "$work/src/"

new_module() {
  local name="$1"
  shift
  copier copy --defaults --quiet -d odoo_version="$version" "$@" "$work/src" "$work/addons/$name"
}
new_module library_book
new_module empty_module -d with_model=false
new_module full_module -d components='[controllers, data, demo, wizard, report, static]'
new_module plain_parts -d with_model=false -d components='[controllers, data, demo, static]'
chmod -R a+rX "$work"

docker network create "$id" >/dev/null
docker run -d --name "$id-db" --network "$id" --network-alias db \
  -e POSTGRES_USER=odoo -e POSTGRES_PASSWORD=odoo -e POSTGRES_DB=postgres \
  postgres:17 >/dev/null
for _ in $(seq 60); do
  docker exec "$id-db" pg_isready -h 127.0.0.1 -U odoo >/dev/null 2>&1 && break
  sleep 1
done

# 18 loads demo data by default; from 19 on it has to be asked for
demo=(--with-demo)
if [ "$version" = 18.0 ]; then demo=(); fi

log="$work/odoo.log"
status=0
docker run --rm --network "$id" -v "$work/addons:/mnt/extra-addons:ro" "odoo:$version" \
  odoo -d test --db_host db --db_user odoo --db_password odoo \
  -i library_book,empty_module,full_module,plain_parts \
  --test-tags /library_book,/empty_module,/full_module,/plain_parts \
  --test-enable --stop-after-init ${demo[@]+"${demo[@]}"} >"$log" 2>&1 || status=$?

if [ "$status" != 0 ] || grep -E ' (ERROR|CRITICAL) ' "$log" ||
  grep -E ' WARNING .*(library_book|empty_module|full_module|plain_parts)' "$log"; then
  tail -60 "$log"
  echo "ERROR Odoo $version (exit $status)" >&2
  exit 1
fi
# Zero tests does not count as passing
summary="$(grep -oE '[0-9]+ failed, [0-9]+ error\(s\) of [0-9]+ tests' "$log" | tail -1)"
if ! [[ "$summary" =~ ^0\ failed,\ 0\ error\(s\)\ of\ [1-9] ]]; then
  tail -60 "$log"
  echo "ERROR Odoo $version: $summary" >&2
  exit 1
fi
# The module with nothing else has to run its own test
grep -q 'TestInstall' "$log" || { echo "ERROR Odoo $version: no install test" >&2; exit 1; }
echo "OK Odoo $version: $summary"
