"""Audit the two fish codes and the two openings. All choices followed inspection."""
import hashlib
import json
from collections import Counter
from compare import INPUT, HERE, EXCLUDE, save, signs, texts


def environments(sequence, strings):
    q = tuple(sequence.split())
    return {(t[:i], t[i+len(q):]) for t in strings if len(t) > len(q)
            for i in range(len(t)-len(q)+1) if t[i:i+len(q)] == q}


def main():
    raw = INPUT.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == json.loads((HERE/'swaps.json').read_text(encoding='utf8'))['input_sha256']
    data = [r for r in map(json.loads,raw.splitlines()) if r['record_id'] not in EXCLUDE]
    clean = [r for r in data if r['clean_rtl_singleline']]
    ts = texts(clean)
    matrix = {}
    for prefix in ('817 002','861 002'):
        for middle in ('220','235','017 585'):
            query = prefix + ' ' + middle + ' 840 032 740'
            matrix[query] = [[r['record_id'],r['source_cisi'],r['object_type'],
                              r['clean_rtl_singleline'], query == ' '.join(signs(r))]
                             for r in data if query in ' '.join(signs(r))]
    frames = {q: environments(q,ts) for q in ('220','235','017 220','017 585','017 575')}
    common = {a+' vs '+b:sorted(frames[a] & frames[b])
              for a,b in [('220','235'),('220','017 585'),('235','017 585'),('220','017 575')]}
    strokes = {s:Counter(t[i-1] for t in ts for i,x in enumerate(t)
                         if x==s and i and t[i-1].startswith('01')) for s in ('220','235','575','585')}
    co = {q:[r['record_id'] for r in data if q in ' '.join(signs(r))] for q in ('017 220','017 235')}
    assert len(common['235 vs 017 585']) == 3 and len(common['220 vs 235']) == 4
    assert sum(bool(x) for x in matrix.values()) == 4
    save(HERE/'fish.json',dict(input_sha256=digest, exact_frame_intersections=common,
        frames_excluding_empty={k:len(v) for k,v in frames.items()},preceding_01_codes=strokes,
        all_records_including_fragments=co, matrix_including_fragments=matrix,
        matrix_columns=['record_id','catalogue','type','clean','exact_whole_text']))


if __name__ == '__main__':
    main()
