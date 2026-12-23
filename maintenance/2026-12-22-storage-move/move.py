"""Move local-only project files from the C: checkout to D: and leave links behind.

python -P move.py plan | copy | swap     (run from the checkout root)

plan  lists the files Git ignores that are still physically on C:, with SHA-256. Changes nothing.
copy  copies them to the same relative path on D:, then re-reads and hashes every copy.
swap  needs a clean copy. Renames each original, puts a link in its place, reads through the
      link, and only then deletes the original. Anything busy or changed is put back and listed.
"""
import collections
import hashlib
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import _winapi

ROOT, DEST = Path.cwd(), Path("D:/projects/indus_valley_script")
MANIFEST = DEST / "migration-2026-12-22.json"
SKIP_TOP = {"_site", ".git", ".claude"}       # generated website, Git and tool settings
SKIP_PART = {"__pycache__", ".pytest_cache"}
KEEP = ("data/storage-remnants-2026-10-24",)  # folders Windows denies; kept intact since October


def long(p):
    p = str(Path(p)).replace("/", "\\")
    return p if p.startswith("\\\\?\\") else "\\\\?\\" + p


def digest(p):
    h = hashlib.sha256()
    with open(long(p), "rb") as f:
        for b in iter(lambda: f.read(1 << 19), b""):
            h.update(b)
    return h.hexdigest()


def scan():
    files, links, stack = [], [], [""]
    while stack:
        d = stack.pop()
        with os.scandir(long(ROOT / d)) as it:
            for e in it:
                rel = f"{d}/{e.name}" if d else e.name
                if e.is_junction() or e.is_symlink():
                    links.append(rel)
                elif e.is_dir(follow_symlinks=False):
                    if not (rel in SKIP_TOP or e.name in SKIP_PART or rel in KEEP):
                        stack.append(rel)
                else:
                    files.append((rel, e.stat(follow_symlinks=False)))
    return files, links


def git(*a, data=None):
    return subprocess.run(["git", *a], input=data, stdout=subprocess.PIPE, cwd=ROOT).stdout.decode("utf-8")


def plan():
    files, links = scan()
    tracked = [t for t in git("ls-files", "-z").split("\0") if t]
    busy = set()
    for t in tracked:
        p = os.path.dirname(t)
        while p and p not in busy:
            busy.add(p)
            p = os.path.dirname(p)
    ts = set(tracked)
    local = {r: s for r, s in files if r not in ts}
    ignored = set(git("check-ignore", "--stdin", "-z", data="".join(r + "\0" for r in local).encode()).split("\0"))
    stays = [r for r in local if r not in ignored]
    for r in stays:                                # a folder holding new, unignored work is not moved whole
        p = os.path.dirname(r)
        while p:
            busy.add(p)
            p = os.path.dirname(p)
    for r in links:                                # nor one with a link that does not lead to its own place on D:
        if Path(os.path.realpath(ROOT / r)) != DEST / r:
            p = os.path.dirname(r)
            while p:
                busy.add(p)
                p = os.path.dirname(p)
    rows, folders, singles = [], set(), []
    for r in sorted(ignored & set(local)):
        name = os.path.basename(r).lower()
        if name.startswith(".env") or name.endswith((".pem", ".key", ".pyc")) or name == ".gitignore":
            stays.append(r)
            continue
        parts = r.split("/")
        top = next(("/".join(parts[:i]) for i in range(1, len(parts)) if "/".join(parts[:i]) not in busy), None)
        folders.add(top) if top else singles.append(r)
        rows.append({"path": r, "bytes": local[r].st_size, "mtime_ns": local[r].st_mtime_ns})
    with ThreadPoolExecutor(2) as pool:
        for row, h in zip(rows, pool.map(lambda x: digest(ROOT / x["path"]), rows)):
            row["sha256"] = h
    clash = [x["path"] for x in rows if os.path.exists(long(DEST / x["path"])) and digest(DEST / x["path"]) != x["sha256"]]
    MANIFEST.with_suffix(".plan.json").write_text(json.dumps({"files": rows, "folders": sorted(folders), "singles": singles, "stays": stays}, indent=1), encoding="utf-8")
    print(json.dumps({"files": len(rows), "MB": round(sum(x["bytes"] for x in rows) / 1e6, 1), "folders": len(folders), "single_files": len(singles),
                      "single_MB": round(sum(x["bytes"] for x in rows if x["path"] in set(singles)) / 1e6, 1),
                      "single_types": collections.Counter(os.path.splitext(s)[1] for s in singles).most_common(12),
                      "stays": len(stays), "different_file_already_on_D": clash}, indent=1))


def copy():
    p = json.loads(MANIFEST.with_suffix(".plan.json").read_text(encoding="utf-8"))

    def one(x):
        t = DEST / x["path"]
        if not os.path.exists(long(t)):
            os.makedirs(long(t.parent), exist_ok=True)
            shutil.copy2(long(ROOT / x["path"]), long(t))
        return None if digest(t) == x["sha256"] else x["path"]
    with ThreadPoolExecutor(2) as pool:
        bad = [b for b in pool.map(one, p["files"]) if b]
    p["copy_failures"] = bad
    MANIFEST.write_text(json.dumps(p, indent=1), encoding="utf-8")
    print({"copied_and_checked": len(p["files"]) - len(bad), "failures": bad})


def save(p):
    MANIFEST.write_text(json.dumps(p, indent=1), encoding="utf-8")


def swap():
    p = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if p["copy_failures"]:
        sys.exit("copies did not verify")
    by, done, skipped = collections.defaultdict(list), p.get("swapped", []), []
    extra, limit = 0, int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
    folders = p["folders"]
    for x in p["files"]:
        by[next((f for f in folders if x["path"].startswith(f + "/")), x["path"])].append(x)
    todo = [r for r in by if r not in set(done)]
    if limit < len(todo):                          # a small trial takes the smallest folder and some single files
        todo = sorted((r for r in todo if r in folders), key=lambda r: len(by[r]))[:1] + [r for r in todo if r not in folders][:limit - 1]
    for rel in todo:
        xs = by[rel]
        src, dst, old = ROOT / rel, DEST / rel, ROOT / (rel + ".moving-2026-12-22")
        folder = rel in folders
        try:
            for x in xs:
                s = os.stat(long(ROOT / x["path"]))
                if (s.st_size, s.st_mtime_ns) != (x["bytes"], x["mtime_ns"]):
                    raise OSError("changed since the plan")
            if folder:
                for d, _, fs in os.walk(long(src)):   # caches and the like: nothing leaves C: without a checked copy
                    for f in fs:
                        a = os.path.join(d, f)
                        b = long(dst) + a[len(long(src)):]
                        if not os.path.exists(b):
                            os.makedirs(os.path.dirname(b), exist_ok=True)
                            shutil.copy2(a, b)
                            extra += 1
                            if digest(a) != digest(b):
                                raise OSError("bad copy of " + a)
            os.rename(long(src), long(old))
        except OSError as e:
            skipped.append([rel, str(e)])
            continue
        try:
            _winapi.CreateJunction(str(dst).replace("/", "\\"), str(src)) if folder else os.symlink(dst, src)
            for x in (xs[0], xs[-1]):
                if digest(ROOT / x["path"]) != x["sha256"]:
                    raise OSError("wrong content through the link")
        except OSError as e:
            if os.path.lexists(src):
                os.rmdir(src) if folder else os.unlink(src)
            os.rename(long(old), long(src))
            skipped.append([rel, str(e)])
            continue
        done.append(rel)
        if folder:
            for d, ds, fs in os.walk(long(old)):   # links inside the old folder are removed as links, never followed
                for n in ds[:]:
                    q = os.path.join(d, n)
                    if os.path.isjunction(q) or os.path.islink(q):
                        os.rmdir(q)
                        ds.remove(n)
            shutil.rmtree(long(old), onexc=lambda f, q, e: (os.chmod(q, 0o700), f(q)))
        else:
            os.unlink(long(old))
    p["swapped"], p["skipped"], p["extra_files_copied"] = done, skipped, p.get("extra_files_copied", 0) + extra
    save(p)
    print({"links_in_place": len(done), "of": len(by), "extra_files_copied": extra, "skipped": skipped})


{"plan": plan, "copy": copy, "swap": swap}[sys.argv[1]]()
