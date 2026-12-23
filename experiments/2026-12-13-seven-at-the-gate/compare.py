"""Run from repository root. Use --verify for a read-only replay of the derived tables."""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
from hashlib import sha256
import re
import sys
import json

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
DATA = EXP.parent / "data" / "raw"
HEAD = DATA / "2026-10-21-head-direction-corpora"
ORACC = DATA / "2026-10-12-bronze-age-comparison/normalized-v4/records.jsonl"
DCS = DATA / "2026-10-12-decipherment-claim-tests/dcs-sanskrit/dcs/data/conllu/files"
SOURCE = EXP / "2026-12-13-embedded-endings/seven-exploratory.json"
OBJS = DATA / "2026-10-22-object-register/run-v2/objects.jsonl"
CONTACT = EXP / "2026-11-22-external-contact-register/register-v1.json"
inputs = {}
sys.dont_write_bytecode = True


def read(path):
    b = path.read_bytes()
    inputs[path.relative_to(EXP.parent).as_posix()] = sha256(b).hexdigest()
    return b.decode("utf8")


def save(name, obj):
    text = json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    target = HERE / (name + ".json")
    if "--verify" in sys.argv:
        assert target.read_text(encoding="utf8") == text, name
    else:
        with target.open("x", encoding="utf8", newline="\n") as f:
            f.write(text)
    print(name, sha256(text.encode()).hexdigest()[:16])


def join():
    old = json.loads(read(SOURCE))["all_square"]["seven_before"]
    ids = {face: shape for shape in old for face in old[shape]}
    by_object = {"LIPI:" + face.split(".")[0]: face for face in ids}
    assert len(by_object) == len(ids) == 17
    rows = {}
    for line in read(OBJS).splitlines():
        obj = json.loads(line)
        face = by_object.get(obj["object_id"])
        if face is None:
            continue
        assert face not in rows
        cols = ["context." + s for s in ("site", "area", "room_grid", "stratum_phase",
                "period_label", "calendar_interval", "reported_production_place")]
        cols += ["object." + s for s in ("catalogue_identifier", "material", "museum_accession")]
        rows[face] = {k.split(".")[1]: obj["fields"][k].get("value") for k in cols}
        rows[face]["shape"] = ids[face]
    contacts = json.loads(read(CONTACT))["records"]
    coverage = defaultdict(Counter)
    joins = []
    for c in contacts:
        stat = coverage[c["indus_contact_evidence_class"]]
        stat["entries"] += 1
        if c["is_composite"]:
            stat["composite"] += 1
            continue
        stat["noncomposite"] += 1
        for k in ("associated_seals", "personal_names", "titles_and_offices", "goods_and_units"):
            stat[k] += bool(c[k])
        refs = re.findall(r"\bLipi\s+(\d+\.\d+)\b", str(c["cdli_or_bdtn_id"]), re.I)
        stat["with_explicit_lipi_face"] += bool(refs)
        joins.extend([c["record_id"], face] for face in refs if face in ids)
    return dict(unmatched=sorted(set(ids)-set(rows)), rows=rows, contacts=coverage,
                explicit_contact_joins=joins, sites=Counter(r["site"] for r in rows.values()),
                present={k: sum(bool(r[k]) for r in rows.values()) for k in rows["1064.1"]})


def marks(r):
    return [any(u.startswith("NUM:") for u in units) for units in r["word_units"]]


def numerals(t):
    return tuple(w for w, b in zip(t["words"], marks(t)) if b)


def windows(xs, k):
    return mean(any(xs[i:i+k]) for i in range(len(xs)-k+1))


def paired(pairs):
    out = {"pairs": len(pairs)}
    for name, detector in (("graphic", marks), ("name", lambda r: [t == "NAME" for t in r["gold"]])):
        counts, a, b = Counter(), [], []
        for s, t in pairs:
            x, y = detector(s), detector(t)
            j = min(len(x), len(y))
            counts[{(True, True): "both", (False, False): "neither",
                    (True, False): "seal_only", (False, True): "tablet_only"}[any(x), any(y)]] += 1
            a.append(windows(x, j))
            b.append(windows(y, j))
        out[name] = dict(cells=counts, equal_word_windows_seal=mean(a), equal_word_windows_tablet=mean(b))
    return out


def frames(tablets):
    table = defaultdict(lambda: defaultdict(set))
    for t in tablets:
        words, nums = t["words"], marks(t)
        lines = [r.rsplit(".", 1)[0] for r in t["source_word_refs"]]
        for i, w in enumerate(words[:-1]):
            m = re.fullmatch(r"([1-9])\(([^()]+)\)", w)
            if not m or not nums[i] or nums[i+1] or lines[i] != lines[i+1]:
                continue
            if i and nums[i-1] and lines[i] == lines[i-1]:
                continue
            table[m[2], words[i+1]][int(m[1])].add(t["document"])
    ans = {}
    for n in range(1, 10):
        cells = [c for c in table.values() if n in c]
        ans[str(n)] = dict(frames=len(cells), documents=len(set().union(*(c[n] for c in cells))),
            multiple_documents=sum(len(set().union(*c.values())) > 1 for c in cells),
            count_varies_across_documents=sum(any(d != e for d in c[n] for k in c if k != n
                                                  for e in c[k]) for c in cells))
    return ans


def ur():
    groups = defaultdict(lambda: defaultdict(list))
    for line in read(ORACC).splitlines():
        r = json.loads(line)
        if r["corpus"] == "sumerian" and r["kind"] in {"whole_tablet", "seal"} and "composite" not in r["id"].lower():
            groups[r["document"]][r["kind"]].append(r)
    first = lambda rs: min(rs, key=lambda r: r["id"])
    pairs, tablets = [], []
    for d, g in sorted(groups.items()):
        if g["whole_tablet"]:
            t = first(g["whole_tablet"])
            tablets.append(t)
            if g["seal"]:
                pairs.append((first(g["seal"]), t))
    by_legend = defaultdict(list)
    for s, t in pairs:
        by_legend[tuple(s["words"])].append((s, t))
    assert all(set(s["source_word_refs"]).isdisjoint(t["source_word_refs"]) for s,t in pairs)
    repeated = [v for v in by_legend.values() if len(v)>1]
    varying = [v for v in repeated if len({numerals(t) for _, t in v if numerals(t)}) > 1]
    alias_sets = [a for _, t in pairs for a in t["aliases"] if a.startswith("museum:")]
    museum = {}
    for s,t in pairs:
        museum.setdefault(next((a for a in t["aliases"] if a.startswith("museum:")),t["document"]), (s,t))
    return dict(tablets=len(tablets), documents_with_seals=sum(bool(v["seal"]) for v in groups.values()),
        extra_museum_mentions=len(alias_sets)-len(set(alias_sets)), multi_seal=sum(len(v["seal"])>1 for v in groups.values()),
        group_genres=Counter(t["genre"] for _, t in pairs), paired=paired(pairs),
        administrative=paired([(s,t) for s,t in pairs if t["genre"]=="Administrative"]),
        first_per_legend=paired([v[0] for v in by_legend.values()]), first_per_museum=paired(list(museum.values())),
        repeated_legends=len(repeated), varying_numerical_profiles=len(varying),
        groups_with_repeated_legends=[{"documents":[t["document"] for _, t in v],
            "distinct_nonempty_profiles":len({numerals(t) for _,t in v if numerals(t)})} for v in repeated],
        frames=frames(tablets), paired_frames=frames([t for _,t in pairs]))


def endings():
    sys.path.insert(0, str(EXP / HEAD.name))
    import discriminate as hd
    for name in ("discriminate", "hd_common", "hd_stats", "validate_records"):
        read(EXP / HEAD.name / (name + ".py"))
    ex = json.loads(read(HEAD/"review/exclusions.json"))
    records = []
    for f in ("brahmi", "akk-sargonic.adapted", "sux-sargonic.adapted", "sux-ur3.adapted"):
        records.extend(r for r in map(json.loads, read(HEAD / "normalized" / (f + ".jsonl")).splitlines())
                       if r["record_id"] not in ex)
    _, panels, _ = hd.eligible_sets(records)
    out = {}
    for corpus, panel in panels.items():
        for genre in sorted({r["genre"] for r in panel["sign"]}):
            rows = [r for r in panel["sign"] if r["genre"] == genre]
            for condition in ("all", "complete"):
                sel = [r for r in rows if condition=="all" or r["completeness"]=="complete"]
                keys = defaultdict(set)
                for r in sel:
                    ms = hd.tagged_members(r)
                    if len(ms)>1:
                        keys[ms[-1]].add(tuple(w for w, _ in ms[:-1]))
                keep = {k:v for k,v in keys.items() if len(v)>1}
                out[f"{corpus}/{genre}/{condition}"] = dict(panel=len(sel),
                    multi_member_distinct=sum(map(len,keys.values())), distinct_endings=len(keys),
                    recurring_by_tag=Counter(tag for _,tag in keep),
                    distinct_prefixes_by_tag={tag:sum(len(v) for (w,t), v in keep.items() if t==tag)
                                            for _,tag in keep})
    return out


if __name__ == "__main__":
    assert sha256((HERE/"PLAN.md").read_bytes().replace(b"\r\n",b"\n")).hexdigest() == (HERE/"plan.sha256").read_text().strip()
    save("locations", join())
    save("tablets", ur())
    save("endings", endings())
    from sanskrit import study
    read(HERE / "sanskrit.py")
    read(HERE / "compare.py")
    read(HERE / "PLAN.md")
    summary, hits = study(DCS, read)
    save("sanskrit", summary)
    save("locators", hits)
    dcs = sorted((k, v) for k, v in inputs.items() if k.endswith(".conllu"))
    save("sources", dict(files={k:v for k,v in inputs.items() if not k.endswith(".conllu")},
                         conllu_files=len(dcs), conllu_aggregate_sha256=sha256(json.dumps(dcs).encode()).hexdigest()))
