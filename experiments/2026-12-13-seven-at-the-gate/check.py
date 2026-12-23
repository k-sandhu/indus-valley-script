"""Check derived claims and independently reconstruct Basarh expectations by a recurrence."""
import json
from hashlib import sha256
from compare import HERE, save, HEAD
from collections import Counter


def table(name):
    return json.loads((HERE/(name+".json")).read_text(encoding="utf8"))


def expectation(counts):
    chance = 0.0
    for m in counts:
        p = 1.0
        for j in range(10):
            p *= max(0, sum(counts)-m-j)/(sum(counts)-j)
        chance += 1-p
    return chance


def checks():
    basis = table("inscription-basis")
    assert basis["task"]=="shots" and basis["opened"] and set(basis["shots"])=={"embedding"}
    assert basis["split_id"]==json.loads((HERE.parent/"2026-12-13-embedded-endings/inspected.json").read_text())["split_id"]
    geo = table("locations")
    assert not geo["unmatched"] and Counter(o["shape"] for o in geo["rows"].values())=={"575":5,"585":12}
    assert geo["sites"]=={"Mohenjo-daro":11,"Harappa":5,"Kalibangan":1}
    assert sum(c["entries"] for c in geo["contacts"].values())==196 and not geo["explicit_contact_joins"]
    control=table("tablets")
    for panel in ("paired","administrative","first_per_legend","first_per_museum"):
        t=control[panel]
        assert all(sum(t[k]["cells"].values())==t["pairs"] for k in ("graphic","name"))
    assert control["paired"]["graphic"]["cells"]==dict(tablet_only=230,neither=3)
    assert control["frames"]["7"]["count_varies_across_documents"]==21
    follow=table("followup")
    acc=follow["account"]
    assert sorted(r["count"] for r in acc["sheep"])==[1,4,15]
    assert acc["all_repeated"]==dict(repeats=29,matched=12,changed=12,strict=5)
    assert all(g["distinct_nonempty_profiles"]>=2 for g in control["groups_with_repeated_legends"])
    assert sorted(sorted(g["documents"]) for g in control["groups_with_repeated_legends"])==sorted(
        sorted(g["all_documents"]) for g in acc["groups"])
    rv=table("sanskrit")
    assert sum(r["sizes"]["chapters"] for k,r in rv.items() if not k.startswith("RV "))==2465
    screen={}
    for noun in ("sindhu","pur"):
        for name,rows in (("Ṛgveda",table("cases")[noun]["rows"]),
                          ("RV 2-5,9,10",[r for r in table("cases")[noun]["rows"]
                                        if int(r["chapter"].split(",")[1]) in (2,3,4,5,9,10)])):
            m=rv[name]["matrix"]
            assert len({r["chapter"] for r in rows})==m["saptan"][noun]["within3"]["chapters"]
            assert len({r["chapter"] for r in rows if r["distance"]==1})==m["saptan"][noun]["adjacent"]["chapters"]
        seven=m["saptan"][noun]["within3"]["chapters"]
        screen[noun]=seven>=3 and seven>max(v[noun]["within3"]["chapters"] for n,v in m.items() if n!="saptan")
    assert screen==dict(sindhu=True,pur=False)
    assert table("cases")["sindhu"]["adjacent"]["Loc"]==1
    assert follow["vedic"]["saptan+sindhu"]["additional_adjacent"]["frames"]==4
    partners=table("partners")
    assert len(partners["panels"]["main"])==6
    assert len(partners["panels"]["sensitivity"])==10
    assert all(v[:2]==["29","94"] for v in partners["panels"].values())
    printed={"29":[1,4,3,5,4,16,6,5,1,4,4,5,1,37,2,1,7,75,2,3,38,1,1,3,3,4,18,20],
             "94":[3,1,2,2,10,2,2,4,1]}
    for k,counts in printed.items():
        assert abs(expectation(counts)-partners["results"][k]["expected_in_ten"])<1e-12
    assert max(table("titled-controls"),key=lambda k:table("titled-controls")[k]["expected_in_ten"])=="81"
    assert table("sources")["conllu_files"]==2465
    assert sha256((HEAD/"pages-asi-1903-04/dli207529-p0209.png").read_bytes()).hexdigest().startswith("37997da06fc02672")
    return dict(status="passed",split=basis["split_id"],paired_documents=control["paired"]["pairs"],
                matched_groups=acc["all_repeated"]["matched"],vedic_screen=screen,
                basarh_expected={k:expectation(v) for k,v in printed.items()},
                files={q.name:sha256(q.read_bytes().replace(b"\r\n",b"\n")).hexdigest() for q in HERE.iterdir()
                       if q.suffix in (".py",".json") and q.name not in ("checks.json","repository-check.json")})


if __name__=="__main__":
    save("checks",checks())
