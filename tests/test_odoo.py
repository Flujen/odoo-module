#!/usr/bin/env python3
"""Generates sample modules, installs them and runs their tests on the official Odoo
image. Needs copier and Docker.

Usage: tests/test_odoo.py 19.0
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent
ALL_PARTS = "components=[controllers, data, demo, wizard, report, static]"
MODULES = {
    "library_book": [],
    "full_module": [ALL_PARTS],
    "added_later": [],  # gets every part after it was created
}


def run(*command, check=True, **options):
    return subprocess.run(command, check=check, **options)


def quiet(*command):
    """Runs a command that may fail, without showing anything."""
    return run(*command, check=False, stdout=subprocess.DEVNULL,
               stderr=subprocess.DEVNULL)


def commit(repo):
    git = ("git", "-C", str(repo), "-c", "user.name=test",
           "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false")
    if not (repo / ".git").exists():
        run("git", "init", "--quiet", str(repo))
    run(*git, "add", "-A")
    run(*git, "commit", "--quiet", "-m", "test")


def generate(work, version):
    # A repository with the current content, to test it and not the last tag
    source = work / "src"
    shutil.copytree(TEMPLATE / "template", source / "template")
    shutil.copy(TEMPLATE / "copier.yml", source)
    commit(source)
    run("git", "-C", str(source), "tag", "v1.0.0")
    for name, answers in MODULES.items():
        options = [word for answer in [f"odoo_version={version}", *answers]
                   for word in ("-d", answer)]
        run("copier", "copy", "--defaults", "--quiet", *options, str(source),
            str(work / "addons" / name))
    added = work / "addons" / "added_later"
    commit(added)
    run("copier", "update", "--defaults", "--quiet", "-r", ":current:",
        "-x", "add_parts", "-d", ALL_PARTS, str(added))
    shutil.rmtree(added / ".git")


def make_readable(folder):
    """The user inside the container has to read what was generated."""
    for path in (folder, *folder.rglob("*")):
        mode = path.stat().st_mode
        execute = 0o111 if path.is_dir() or mode & 0o111 else 0
        os.chmod(path, mode | 0o444 | execute)


def run_odoo(work, version, network, database):
    """Installs the modules and runs their tests. Returns the exit code and the log."""
    run("docker", "network", "create", network, stdout=subprocess.DEVNULL)
    run("docker", "run", "-d", "--name", database, "--network", network,
        "--network-alias", "db", "-e", "POSTGRES_USER=odoo",
        "-e", "POSTGRES_PASSWORD=odoo", "-e", "POSTGRES_DB=postgres", "postgres:17",
        stdout=subprocess.DEVNULL)
    for _ in range(60):
        if quiet("docker", "exec", database, "pg_isready", "-h", "127.0.0.1",
                 "-U", "odoo").returncode == 0:
            break
        time.sleep(1)
    # 18 loads demo data by default; from 19 on it has to be asked for
    demo = [] if version == "18.0" else ["--with-demo"]
    result = run(
        "docker", "run", "--rm", "--network", network,
        "-v", f"{work / 'addons'}:/mnt/extra-addons:ro", f"odoo:{version}",
        "odoo", "-d", "test", "--db_host", "db", "--db_user", "odoo",
        "--db_password", "odoo", "-i", ",".join(MODULES),
        "--test-tags", ",".join(f"/{name}" for name in MODULES),
        "--test-enable", "--stop-after-init", *demo,
        check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, errors="replace")
    return result.returncode, result.stdout


def problem(status, log):
    """Why the run does not pass, or None."""
    if status != 0:
        return f"Odoo exited with {status}"
    names = "|".join(MODULES)
    bad = [line for line in log.splitlines()
           if re.search(rf" (ERROR|CRITICAL) | WARNING .*({names})", line)]
    if bad:
        return "\n".join(bad)
    # A module without tests does not count as passing
    untested = [name for name in MODULES
                if not re.search(rf"odoo\.tests\.stats: {name}: [1-9]\d* tests", log)]
    if untested:
        return f"no tests ran in: {', '.join(untested)}"
    summaries = re.findall(r"\d+ failed, \d+ error\(s\) of \d+ tests", log)
    if not summaries or not re.match(r"0 failed, 0 error\(s\) of [1-9]", summaries[-1]):
        return f"tests: {summaries[-1] if summaries else 'none ran'}"
    return None


def main(version):
    work = Path(tempfile.mkdtemp()).resolve()  # "update" rejects symlinked paths
    network = f"test-odoo-module-{os.getpid()}"
    database = f"{network}-db"
    try:
        generate(work, version)
        make_readable(work)
        status, log = run_odoo(work, version, network, database)
    finally:
        quiet("docker", "rm", "-f", "-v", database)
        quiet("docker", "network", "rm", network)
        shutil.rmtree(work, ignore_errors=True)

    reason = problem(status, log)
    if reason:
        print("\n".join(log.splitlines()[-60:]))
        sys.exit(f"ERROR Odoo {version}: {reason}")
    summary = re.findall(r"\d+ failed, \d+ error\(s\) of \d+ tests", log)[-1]
    print(f"OK Odoo {version}: {summary}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
