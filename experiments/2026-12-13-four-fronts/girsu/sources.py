"""Validate the saved source witnesses and record physical-carrier joins."""
import html
import json
import re
import sys
from audit import write
from index_sources import ATF, CACHE, CAT, HERE, LOCAL, ORA, ROOT, digest


def stock():
    urls = {ORA: json.loads((ORA.parent / 'request.json').read_text())['url'],
            CACHE: 'Derived locally by index_sources.py'}
    for src, label in [(ATF, 'atf'), (CAT, 'cat')]:
        record = ROOT / f'experiments/2026-10-21-head-direction-corpora/acquisition/cdli-data-{label}-v1.json'
        urls[src] = json.loads(record.read_text())['url']
    for f in sorted(LOCAL.glob('*.json')):
        data = json.loads(f.read_text(encoding='utf8'))
        src = f.with_suffix('')
        assert src.stat().st_size == data['bytes'] and digest(src) == data['sha256']
        urls[src] = data['requested']
    return {str(src.relative_to(ROOT).as_posix()): {
        'sha256': digest(src), 'bytes': src.stat().st_size, 'url': u,
        'physical_path': 'D:/projects/indus_valley_script/' + src.relative_to(ROOT).as_posix()}
        for src, u in urls.items()}


def plain(f):
    return ' '.join(html.unescape(re.sub('<[^>]+>', '', (LOCAL/f).read_text('utf8'))).split())


def groups():
    out = {}
    for p in ['P455754', 'P456110', 'P456064', 'P457739']:
        text = plain(p + '.cdli.html')
        listing = text.split('Impression Provenience Period Date', 1)[1].split('Record Record CDLI number', 1)[0]
        links = re.findall(r'\((P\d{6})\)', listing)
        years = re.findall(r'(?:Amar-Suen|Šū-Suen|Šulgi)\.\d\d', listing)
        out[p] = {'carriers': links, 'dated': years, 'no_year': len(links)-len(years)}
    assert 'P207529' in out['P455754']['carriers']
    assert 'P132682' in out['P455754']['carriers']
    assert out['P457739']['carriers'] == ['P132682']
    return out


def links(legacy=False):
    out = {}
    for f in sorted(LOCAL.glob('*.bdtns.html')):
        t = plain(f.name)
        p = re.search(r'\bP\d{6}\b', t)[0]
        link = re.search(r'Seal (.+?) Collection', t)
        assert p not in out and link
        s = (LOCAL / (p + '.cdli.html')).read_text(encoding='utf8')
        flag = re.search(r' ([NS])(?: \((\d+)\))?$', link[1])
        assert flag, p
        out[p] = {'bdtns': f.name[:6], 'date': link[1].split()[0],
                  'seal_flag': link[1][-1] if legacy else flag[1],
                  'seal_numbers': sorted(set(re.findall(r'\bS\d{6}\b', s))),
                  'museum_links': sorted(set(re.findall(
                      r'href="(https?://(?:www.britishmuseum.org|collections.peabody.yale.edu)/[^"]+)"', s)))}
    return out


if __name__ == '__main__':
    write('source-log.json', stock())
    if '--check' in sys.argv:
        old = links(legacy=True)
        for rec in old.values():
            rec['date'] = rec['date'][:4]
        write('seal-links.json', {'groups': groups(), 'tablets': old})
    write('seal-links-v2.json', {'groups': groups(), 'tablets': links()})
    print('Source metadata, stored hashes and seal links verified.')
