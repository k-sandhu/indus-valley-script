"""Read only existing discovery data. Rebuild the aggregate search and both ledgers."""
import csv
import html
import json
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile
from index_sources import ATF, CACHE, CAT, HERE, LOCAL, ORA, PREFIX, ROOT, digest

ACCOUNTS = {'P123177', 'P202783', 'P136196'}
TARGETS = {5797, 18160, 79615}
UNIT = {"gesz'u": 180000, 'gesz2': 18000, 'u': 3000, 'asz': 300,
        'barig': 60, 'ban2': 10, 'disz': 1}
NUMBER = r"\d+\((?:gesz'u|gesz2|u|asz|barig|ban2|disz)\)"
AMOUNT = re.compile(r"(?<!\S)(?:" + NUMBER + r" )+(?:sila3 )?(?:sze )?gur(?![a-z0-9-])")
PART = re.compile(r"(\d+)\(([a-z0-9']+)\)")
TRANS = str.maketrans(dict(zip("₀₁₂₃₄₅₆₇₈₉", "0123456789")) |
                      {'š': 'sz', 'ḫ': 'h', 'ʾ': "'", 'ŋ': 'g'})
MARK = re.compile(r'[⸢⸣⸤⸥#?\[\]!<>*]')
LAM = r'(?<![a-z{}0-9-])ur[- ](?:\{d\}|d-)?(?:lamma\d*|lama\d*|lam?-ma\d*|lam-mar)(?![a-z0-9])'
MEL = r'(?:me|mi)[- ]luh?\d*[- ]ha\d*'
DAM = r'(?<![a-z{}0-9-])ur[- ]dam dumu ur[- ](?:\{d\}|d-)?nan(?:sze|sz[e]?3)(?![a-z0-9])'
DESIG = LAM + r' dumu ' + MEL
ADMIN = re.compile(r'(?:nig2-ka[9s]|sag-nig2-gur11|szunigin|szu\+nigin)')
PATTERNS = {k: re.compile(v) for k, v in {
    'lamma': LAM, 'meluhha': MEL, 'designation': DESIG, 'dam': DAM,
    'sealed_lamma': r'kiszib(?:3)? ' + LAM, 'sealed_dam': r'kiszib(?:3)? ' + DAM,
    'sealed_designation': r'kiszib(?:3)? ' + DESIG}.items()}


def normalize(s):
    return MARK.sub('', s.lower().translate(TRANS))


def quantities(s):
    # This is an inclusive search for potential values. It tolerates repairs.
    # Keep each value once per document, including subtotals in the loose screen.
    for m in AMOUNT.finditer(s):
        block = m[0]
        units = PART.findall(block)
        if ('sila3' in block) != ('disz' in block):
            continue
        if m.start() and re.search(r"(?:[\d/nx]+\([^) ]+\)|la2) $", s[max(0, m.start()-30):m.start()]):
            continue
        scale = [UNIT[u] for n, u in units]
        if any(a <= b for a, b in zip(scale, scale[1:])):
            continue
        yield sum(int(n) * UNIT[u] for n, u in units)


def audit_search():
    side = defaultdict(lambda: defaultdict(set))
    amounts = defaultdict(set)
    full_hits = defaultdict(lambda: defaultdict(set))
    count = Counter()
    raw = defaultdict(set)
    by_pid = defaultdict(set)
    with CACHE.open(encoding='utf8') as f:
        for l in f:
            k, p, text = json.loads(l)
            count[k] += 1
            raw[k].add(p)
            # All three amounts require barig and ban units. Avoid skipping
            # other possible component values in every name-bearing text.
            lower = text.lower()
            if not any(tag in lower for tag in ('lam', 'la-ma', 'dam', 'me-lu', 'me lu', 'mi-lu',
                                                 'mi lu', 'barig', '⁻', 'me-lú')):
                # Marked forms with a broken span might lack a literal key.
                if not MARK.search(lower):
                    continue
            s = normalize(text)
            found = {tag for tag, pat in PATTERNS.items() if pat.search(s)}
            for tag in found:
                side[k][tag].add(p)
            by_pid[p].update(found)
            if 'gur' not in s:
                continue
            values = set(quantities(s))
            for q in values & TARGETS:
                full_hits[q][k].add(p)
            if 'lamma' in found or 'dam' in found:
                amounts[p].update(values)
                for tag in found & {'lamma', 'dam', 'sealed_lamma', 'sealed_dam'}:
                    side[k][tag + '_gur'].add(p)
                if ADMIN.search(s):
                    by_pid[p].add('summary_hint')

    def has(tag):
        return set().union(*(x[tag] for x in side.values()))

    focus = has('lamma') | has('dam')
    cat = {}
    csv.field_size_limit(1000000)
    with CAT.open(encoding='utf8', newline='') as f:
        for r in csv.DictReader(f):
            p = 'P' + r['id_text'].zfill(6)
            if p in focus:
                cat[p] = r
    with ZipFile(ORA) as z:
        oracc = json.loads(z.read(PREFIX + 'catalogue.json'))['members']

    def site_date(p):
        if p in oracc:
            r = oracc[p]
            return r.get('provenience', '-'), r.get('date_of_origin', '-')[:4]
        r = cat.get(p, {})
        return (r.get('provenience', '-').split()[0] if r.get('provenience') else '-',
                r.get('date_of_origin', '-').replace('Šulgi.', 'SH')[:4])

    def same(p):
        return site_date(p) == ('Girsu', 'SH40')

    def sums(pop):
        # Deliberately overinclusive. Allow unrelated numbers in an account,
        # mixing weight and capacity contexts only when the units say gur.
        pairs = defaultdict(set)
        out = defaultdict(list)
        for p in sorted(pop - ACCOUNTS):
            for n in amounts[p]:
                if 0 < n < 79615:
                    for q, r in pairs[79615 - n]:
                        out[(q[0], r[0], p)].append([q[1], r[1], n])
            previous = [(q, a) for q in sorted(pop - ACCOUNTS) if q < p
                        for a in amounts[q] if 0 < a < 79615]
            for n in amounts[p]:
                for q, a in previous:
                    if 0 < n and n + a < 79615:
                        pairs[n + a].add(((q, a), (p, n)))
        return [{'pids': ids, 'examples': sorted(v)[:2]} for ids, v in sorted(out.items())]

    groups = {tag: sorted(p for p in has(tag) if same(p))
              for tag in ('lamma', 'lamma_gur', 'dam', 'sealed_lamma_gur', 'sealed_dam_gur')}
    loose = set(groups['lamma_gur'])
    exact = has('designation')
    nearby = sorted(p for p, v in by_pid.items() if {'lamma', 'meluhha'} <= v)
    return {
        'texts': dict(count), 'unique_P_numbers': {k: len(v) for k, v in raw.items()},
        'corpus_overlap_P_numbers': len(raw['cdli'] & raw['oracc']),
        'per_source': {k: {tag: len(v) for tag, v in d.items()} for k, d in side.items()},
        'designation': {k: sorted(v['designation']) for k, v in side.items()},
        'seal_term_plus_designation': sorted(has('sealed_designation')),
        'anywhere_lamma_and_meluhha': nearby, 'ur_dam_with_designation': sorted(has('dam')),
        'same_place_year': groups,
        'normalized_quantities': {q: {s: sorted(v) for s, v in d.items()} for q, d in full_hits.items()},
        'three_documents_sum_79615': {
            'designation_any_date_excluding_focal': sums(exact),
            'same_place_year_even_other_patrons_excluding_focal': sums(loose)},
        'review': {p: {'site_date': site_date(p), 'bdtns': oracc.get(p, {}).get('bdtns_id'),
                       'flags': sorted(by_pid[p]), 'capacity_candidates_to_79615': sorted(
                           q for q in amounts[p] if q <= 79615),
                       'cdli_seal_id': cat.get(p, {}).get('seal_id', '')}
                   for p in sorted(set(nearby) | loose | set(groups['dam']) | {'P207529'})},
    }


def atf_amounts():
    # Exact column and line assignments from the three underlying texts.
    values = {}
    for block in ATF.read_bytes().split(b'\n&'):
        p = block[:7].decode()
        if p not in ACCOUNTS:
            continue
        loc = {}
        for line in block.decode().splitlines():
            if line.startswith(('@obverse', '@reverse')):
                prefix = line[1]
            if line.startswith('@column'):
                prefix = prefix[0] + line.split()[-1]
            if not re.match(r"^\d+\. ", line) or 'gur' not in line:
                continue
            amounts = list(quantities(normalize(line)))
            if amounts:
                assert len(amounts) == 1
                loc[prefix + '.' + line.split('.')[0]] = {
                    'sila': amounts[0], 'restored': '[' in line,
                    'supplied_unit': '<sila3>' in line, 'flagged': '!' in line}
        values[p] = loc
    return values


def bdt_rows(n):
    src = (LOCAL / f'{n}.bdtns.html').read_text(encoding='utf8')
    for r in re.findall(r'(?s)<tr[^>]*>(.*?)</tr>', src):
        yield ' '.join(html.unescape(re.sub('<[^>]+>', '', r)).split())


def bdt_values(n):
    vals = []
    for line in bdt_rows(n):
        m = re.search(r'(\d+(?:\+\d+)?)\.(\d+)\.(\d+)(?: (\d+) sila3)?(?: še)? gur', line)
        if m:
            g, b, x, s = m.groups()
            vals.append(sum(map(int, g.split('+'))) * 300 + int(b) * 60 + int(x) * 10 + int(s or 0))
        elif line == '2 197 sila3 gur':
            vals.append(None)
    return vals


def ledgers():
    data = atf_amounts()
    at = {p: [r['sila'] for r in lines.values()] for p, lines in data.items()}
    c, b, y = (bdt_values(n) for n in ('001512', '054707', '005447'))
    assert b == at['P202783'] and y == at['P136196']
    assert c[1:3] == [0, 0] and c[6] is None
    c = c[:1] + c[3:]  # Remove explicit zero rows for the line-to-line comparison.
    a = at['P123177']
    assert len(a) == len(c) == 12 and len(b) == 13 and len(y) == 8
    for n, expected in [('001512', [3, 3]), ('054707', [2, 3]), ('005447', [])]:
        assert [int(m[1]) for line in bdt_rows(n) if (m := re.search('kišib-bi (\\d+)-am3', line))] == expected
    assert c[4] is None
    implied = c[8] - c[3] - c[7]
    assert implied == a[4] == 57007

    def check(v):
        return {'principal_minus_visible_inputs': v[2] - sum(v[:2]),
                'reported_expenses': v[11], 'expenses_from_three_subtotals': sum(v[8:11]),
                'expenses_from_five_entries': sum(v[3:8]) if v[4] is not None else None,
                'principal_less_expenses': v[2]-v[11], 'dam_subtotal': v[8],
                'dam_subtotal_minus_components': v[8]-v[3]-v[4]-v[7] if v[4] is not None else None}

    return {'atf_by_locator': data, 'cdli_culc': check(a), 'cdli_and_bdtns_bm': check(b),
            'bdtns_culc': check(c), 'bdtns_culc_ordered_nonzero': c,
            'culc_ii_2_implied_by_subtotal': implied,
            'changes_CULC_minus_BM': {
                'ATF_dam_early_entry': a[4]-b[4], 'ATF_ba_alla_entry': a[7]-b[7],
                'ATF_expenses_by_entries': sum(a[3:8])-sum(b[3:8]),
                'ATF_expenses_as_reported': a[11]-b[11],
                'BDTNS_dam_subtotal': c[8]-b[8], 'BDTNS_expenses_as_reported': c[11]-b[11],
                'BDTNS_ba_alla_entry': c[7]-b[7], 'BM_stated_deficit': b[12]},
            'udt64': {'expense_sum': sum(y[2:6]), 'reported_expense': y[6],
                      'principal_less_expenses': y[1] - y[6], 'deficit': y[7]}}


def write(name, obj):
    out = json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + '\n'
    f = HERE / name
    if '--check' in sys.argv:
        assert f.read_text(encoding='utf8') == out, name
    else:
        with f.open('x', encoding='utf8', newline='\n') as dest:
            dest.write(out)


if __name__ == '__main__':
    write('balance.json', ledgers())
    write('candidates.json', audit_search())
    print('Reconciled arithmetic and completed the two-corpus search.')
