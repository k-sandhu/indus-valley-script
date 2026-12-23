"""Run one part of the study and save it locally. The frozen files must match PROTOCOL.sha256.

Usage: python run.py NAME POPULATION VARIANT KIND START STOP
       python run.py jobs            list every part, one per line

KIND none or doubtful: the statistic and its own test, once. KIND uniform or matched: the statistic
for random masks START to STOP. KIND null-none or null-doubtful: shuffled corpora or random sign
groupings START to STOP, for the two tests that need refitting.
"""
import hashlib
import json
import sys
import time

import inputs

OUT = inputs.LOCAL / "results-v1"
LIGHT, HEAVY = 1000, 400
STEP = {"previous": 100, "two-signs": 25, "families": 50, "repeats": 250}
NULLS = 200


def jobs():
    for name in ("edges", "lines", "strokes", "fish", "repeats", "previous", "families", "two-signs"):
        heavy = name in ("previous", "families", "two-signs")
        for variant in ("base", "merged"):
            for population in ("full", "checked"):
                head = f"{name} {population} {variant}"
                for kind in ("none", "doubtful"):
                    yield f"{head} {kind} 0 1"
                    if name in ("previous", "families"):
                        for a in range(0, NULLS, 50):
                            yield f"{head} null-{kind} {a} {a + 50}"
                n = (HEAVY if heavy else LIGHT) if variant == "base" else 200
                step = STEP.get(name, 1000)
                for kind in ("uniform", "matched") if variant == "base" else ("uniform",):
                    for a in range(0, n, step):
                        yield f"{head} {kind} {a} {min(a + step, n)}"


def frozen():
    for line in (inputs.HERE / "PROTOCOL.sha256").read_text().splitlines():
        digest, name = line.split(" *")
        if hashlib.sha256((inputs.HERE / name).read_bytes()).hexdigest() != digest:
            sys.exit(f"{name} differs from the frozen version")


def main(name, population, variant, kind, start, stop):
    frozen()
    path = OUT / f"{name}-{population}-{variant}-{kind}-{int(start):04d}.json"
    if path.exists():
        return
    import findings
    began = time.time()
    f = findings.ALL[name](population, variant)
    ks = range(int(start), int(stop))
    if kind in ("none", "doubtful"):
        m = inputs.mask(kind, variant=variant)
        out = {"stat": f.stat(m)}
        if hasattr(f, "criterion"):
            out["test"] = f.criterion(m)
    elif kind.startswith("null-"):
        out = {"null": f.null(inputs.mask(kind[5:], variant=variant), ks)}
    else:
        out = {"stats": [f.stat(inputs.mask(kind, k, variant)) for k in ks]}
    OUT.mkdir(exist_ok=True)
    out["seconds"] = time.time() - began
    path.write_text(json.dumps(out), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["jobs"]:
        print("\n".join(jobs()))
    elif len(sys.argv) == 7:
        main(*sys.argv[1:])
    else:
        sys.exit(__doc__)
