"""Make a private searchable transcription index and freeze its digest."""
from pathlib import Path
from zipfile import ZipFile
import csv
import hashlib
import json
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / 'data/raw/2026-12-13-four-girsu'
DUMP = ROOT / 'data/raw/2026-10-21-head-direction-corpora'
ATF = DUMP / 'src-cdli-data-atf-v1/cdliatf_unblocked.atf'
CAT = DUMP / 'src-cdli-data-cat-v1/cdli_cat.csv'
ORA = ROOT / 'data/raw/2026-10-12-bronze-age-comparison/acquisition/sumerian-ur3-v1/response.bin'
CACHE = LOCAL / 'text-index.jsonl'
PREFIX = 'epsd2/admin/ur3/'


def digest(f):
    with f.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()


def rows():
    # Headers and comments are deliberately excluded from the search.
    atf = ATF.read_bytes()
    for block in atf.split(b'\n&'):
        block = block.lstrip(b'&')
        if not re.match(rb'P\d{6} ', block):
            continue
        lines = [s.strip() for s in block.decode('utf8').splitlines()[1:]]
        yield ['cdli', block[:7].decode(), ' '.join(s.split('. ', 1)[1]
               for s in lines if re.match(r"^\d+'?\. ", s))]
    del atf
    with ZipFile(ORA) as archive:
        for f in sorted(archive.namelist()):
            if not re.fullmatch(PREFIX + r'corpusjson/P\d{6}\.json', f):
                continue
            b = archive.read(f)
            fragments = re.findall(rb'"frag": "([^"\n]*)"', b)
            yield ['oracc', Path(f).stem, b' '.join(fragments).decode('utf8')]


def encode(r):
    return (json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf8')


def build():
    if sys.platform == 'win32' and LOCAL.resolve().parent != Path('D:/projects/indus_valley_script/data/raw'):
        raise RuntimeError('Expected project junction to D:')
    if '--check' in sys.argv:
        h = hashlib.sha256()
        for r in rows():
            h.update(encode(r))
        assert h.hexdigest() == digest(CACHE), 'Private transcription index differs'
    else:
        LOCAL.mkdir(exist_ok=True)
        with CACHE.open('xb') as dst:
            for r in rows():
                dst.write(encode(r))
    print('Private index', digest(CACHE))


if __name__ == '__main__':
    build()
