"""Local lemma counts. Sentence IDs for spot checks, no verse texts."""
from collections import Counter, defaultdict
import re

TEXTS = ["Ṛgveda", "Atharvaveda (Śaunaka)", "Śatapathabrāhmaṇa", "Manusmṛti", "Arthaśāstra", "Rāmāyaṇa"]
NUM = "pañcan ṣaṣ saptan aṣṭan navan daśan".split()
NOUN = "pur sindhu nadī dvār gṛha ṛṣi aśva go svasṛ mātṛ agni".split()


def study(base, read):
    summary = {}
    locators = {}
    for title in TEXTS:
        groups = [title]
        if title == TEXTS[0]:
            groups.append("RV 2-5,9,10")
        hits = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        ranking = defaultdict(lambda: defaultdict(set))
        sizes = {g:Counter() for g in groups}
        totals = {g:Counter() for g in groups}
        counts = {g:Counter() for g in groups}
        for path in sorted((base/title).rglob("*.conllu")):
            raw = read(path)
            chapter = re.search(r"^## chapter: (.+)", raw, re.M)[1]
            chapter_id = re.search(r"^## chapter_id: (\d+)", raw, re.M)[1]
            chosen = [title]
            if title == TEXTS[0]:
                book = int(re.search(r"(\d+)", chapter)[1])
                if book not in (1, 6, 7, 8):
                    chosen += groups[1:]
            for g in chosen:
                sizes[g]["chapters"] += 1
            for block in re.split(r"\n\s*\n", raw):
                tokens = [line.split("\t") for line in block.splitlines() if re.match(r"^\d+\t",line)]
                if not tokens:
                    continue
                sent = re.findall(r"^# sent_id = (.+)", block, re.M)
                assert len(sent)==1, (path, sent)
                lemmas = [t[2] for t in tokens]
                near = [(i, l) for i,l in enumerate(lemmas) if l in NUM]
                nouns = [(i,l) for i,l in enumerate(lemmas) if l in NOUN]
                for g in chosen:
                    sizes[g]["sentences"] += 1
                    totals[g].update(set(l for _,l in near))
                    counts[g].update(set(l for _,l in nouns))
                if not near:
                    continue
                for n in set(l for _,l in near):
                    for l in set(v for _,v in nouns):
                        d = min(abs(i-j) for i,v in near if v == n for j,w in nouns if w==l)
                        for g in chosen:
                            hits[g][n][l].append([chapter, chapter_id, sent[0], d])
                    if n == "saptan":
                        for j,t in enumerate(tokens):
                            if t[3]=="NOUN" and any(abs(i-j)<=3 for i,v in near if v==n):
                                for g in chosen:
                                    ranking[g][t[2]].add(chapter_id)
        for g in groups:
            assert sizes[g]["sentences"]
            matrix = {}
            for n in NUM:
                matrix[n] = {}
                for l in NOUN:
                    cells = sorted(hits[g][n][l])
                    matrix[n][l] = {name:dict(sentences=len([r for r in cells if r[3]<=w]),
                                    chapters=len({r[1] for r in cells if r[3]<=w}))
                                    for name,w in (("sentence",10**8),("within3",3),("adjacent",1))}
                    if g==TEXTS[0] and cells and (l in ("pur","sindhu") or n=="saptan"):
                        locators[f"{n}+{l}"]=cells
            top = sorted([(l,len(s)) for l,s in ranking[g].items()], key=lambda x:(-x[1],x[0]))[:12]
            summary[g] = dict(sizes=sizes[g], numeral_sentences=totals[g], noun_sentences=counts[g],
                              matrix=matrix, top_nouns_by_chapters=top)
    return summary,locators
