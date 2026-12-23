"""Re-open the exposed discovery frame used by two-sides. No corpus edits."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'two-sides'))
from study import label, load, ok, sign  # noqa: E402

# Geography of the *recorded find*, without assigning manufacturing origin.
WEST = {'Ur', 'Susa', 'Tell Umma', 'Failaka', 'Kish', 'Girsu', 'Tello',
        'Nippur', 'Tepe Yahya', 'Karzakan', 'Hajar', 'Janabiyah', 'Saar',
        "Qala'at al-Bahrain", 'Luristan', 'Kalba', "Ra's al-Junayz", 'Salut'}
EXTRA = {'Unknown', 'Shortughai', 'Gonur Depe', 'Altyn Depe'}


def windows(s, size):
    return {s[i:i+size] for i in range(len(s)-size+1)}


def describe(r):
    return f'{r["record_id"]} {r["site"]} {label(r)}'


def run():
    rows = load()  # Checks source hash and excludes 3898.1 and 6000.1.
    western = [r for r in rows if r['site'] in WEST]
    home = [r for r in rows if r['site'] not in WEST | EXTRA]
    clear = [r for r in home if ok(r)]
    by_id = {r['record_id']: sign(r) for r in rows}
    full = defaultdict(list)
    for r in clear:
        full[sign(r)].append(describe(r))
    texts = set(full)
    eight = {sign(r) for r in clear if r['length'] == 8 and r['object_type'] == 'SEAL:S'}
    with_jar = {s for s in eight if s[-1] == '740'}
    kish = by_id['1971.1']
    assert len(kish) == 8 and kish[-5:] == by_id['2621.1']
    assert by_id['1175.1'][2:] == by_id['3066.2']
    assert by_id['1175.1'][:2] == by_id['1110.1'][:2]
    assert by_id['1110.1'][2:] == by_id['2434.1']
    assert by_id['1970.1'] == by_id['2434.1'][:2] + ('000',)

    def count_suffixes(candidates):
        return {
            'distinct_texts': len(candidates),
            **{f'has_complete_proper_suffix_at_least_{k}':
               sum(any(s[-j:] in texts for j in range(k, len(s))) for s in candidates)
               for k in (3, 4, 5)},
        }

    def paired_frames():
        # Restrict to endings 390 740 and 405 740. Do not conflate fork signs.
        return [{'shared_start': ' '.join(s[:-2]), '390_740': full[s],
                 '405_740': full[s[:-2]+('405', '740')]}
                for s in sorted(texts)
                if s[-2:] == ('390', '740') and s[:-2]+('405', '740') in texts]

    # Only the reference bank is linear. For each eight-sign candidate,
    # allow all cyclic offsets in both directions. Exclude *every* length-eight
    # reference so no control can serve as its own match.
    triples = {w for s in texts if len(s) != 8 for w in windows(s, 3)}

    def cycle(s):
        assert len(s) == 8
        return len(triples & (windows(s+s, 3) | windows((s+s)[::-1], 3)))

    prefix = by_id['1110.1'][:2]
    prefixed = {s[2:] for s in texts if s[:2] == prefix}
    # Supplementary checks added after spotting the two forks and the 550 parallel.
    for fork_swap in (prefix + kish[-5:], kish[:-2] + ('405', '740')):
        assert not any(fork_swap in windows(sign(r), len(fork_swap)) for r in rows)
    shorter = {s[2:] for s in texts if s[:2] == ('550', '060')}
    assert (len(shorter), len(shorter & texts)) == (20, 6)
    assert ('550', '740') in texts and ('590', '390', '740') in shorter & texts
    for fork, expected in (('390', 26), ('405', 11)):
        cases = [s for s in texts if s[-2:] == (fork, '740') and len(s) > 2]
        assert len(cases) == expected and all(s[-3] == '590' for s in cases)
    umma = by_id['3884.1'][-3:]
    # Inspect the tag records after identifying Ashmolean 1931.120.
    tags = [r for r in home if r['object_type'].startswith('TAG')]
    assert len(tags) == 260
    assert {r['record_id'] for r in tags if sign(r)[-3:] == kish[-3:]} == {'2118.2', '2929.1'}
    assert not any(sign(r)[-3:] == umma for r in tags)
    oxford = by_id['3884.1']
    for r in home:
        t = sign(r)
        if len(t) == len(oxford) and sum(v != '000' for v in t) >= 2:
            assert not all(v == '000' or v == q for v, q in zip(t, oxford))
    short = by_id['1970.1'][:2]
    return {
        'exposed_faces': len(rows), 'west_faces': len(western),
        'domestic_faces_before_quality_filter': len(home),
        'domestic_eligible_faces': len(clear), 'domestic_distinct_texts': len(texts),
        'kish_1971_suffix_by_length': {
            k: {'eligible_faces_ending_this_way': sum(sign(r)[-k:] == kish[-k:] for r in clear),
                'distinct_texts_ending_this_way': sum(t[-k:] == kish[-k:] for t in texts),
                'whole_text_witnesses': full.get(kish[-k:], [])} for k in range(1, 9)},
        'eight_sign_square_seals': count_suffixes(eight),
        'eight_sign_square_seals_ending_740': count_suffixes(with_jar),
        'west_with_whole_domestic_text_as_4_plus_proper_suffix': {
            r['record_id']: full[sign(r)[-k:]] for r in western
            for k in range(4, r['length']) if sign(r)[-k:] in texts},
        'kish_1970_pair_anywhere_before_filter': [
            describe(r) for r in home if short in windows(sign(r), 2)],
        'kish_1971_opening_pair_plus_151': full[kish[:2]+('151',)],
        'kish_1971_opening_pair_plus_740': full[kish[:2]+('740',)],
        'kish_1971_opening_three_anywhere_before_filter': [
            describe(r) for r in home if kish[:3] in windows(sign(r), 3)],
        '861_002_initial_distinct': len(prefixed),
        '861_002_rest_is_whole_text': len(prefixed & texts),
        '861_002_rest_is_whole_text_length_at_least_five': [
            full[prefix+s] for s in sorted(prefixed & texts) if len(s) >= 5],
        'paired_frames': paired_frames(),
        'fork_after_590_before_740_distinct': {
            c: sum(s[-3:] == ('590', c, '740') for s in texts) for c in ('390', '405')},
        'shared_cyclic_triples_from_either_direction': {
            'susa_3882': cycle(by_id['3882.1']), 'kish_1971': cycle(kish),
            'eight_sign_square_seals_histogram': dict(Counter(map(cycle, eight)))},
        'umma_last_three_anywhere': [describe(r) for r in clear if umma in windows(sign(r), 3)],
        'umma_last_three_terminal': sum(sign(r)[-3:] == umma for r in clear),
        'umma_distinct_terminal_texts': len({sign(r) for r in clear if sign(r)[-3:] == umma}),
        'western_figures_unfiltered': {
            sign_id: [describe(r) for r in western if sign_id in sign(r)]
            for sign_id in ('090', '091', '093')},
    }


if __name__ == '__main__':
    result = json.dumps(run(), indent=2, sort_keys=True, ensure_ascii=False) + '\n'
    path = HERE / 'counts.json'
    if '--check' in sys.argv:
        assert path.read_text(encoding='utf-8') == result, 'Saved counts differ'
        print('Western joins and counts reproduced.')
    else:
        with path.open('x', encoding='utf-8', newline='\n') as out:
            out.write(result)
