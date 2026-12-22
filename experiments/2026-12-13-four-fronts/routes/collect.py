"""One-time local acquisition for the catalogue crosswalk. --check stays offline."""
from pathlib import Path
from hashlib import sha256
from urllib.parse import urljoin
import sys,json,datetime,requests
from bs4 import BeautifulSoup

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[2]/'data/raw/2026-12-13-four-routes'
origin='https://hatamti-elam.uliege.be/elamiteli/doc_detail/22'
catalogue='https://cdli.earth/artifacts/247651'
keys={'hatamti.html':origin,'cdli.html':catalogue,
      'desset.pdf':'https://cris.unibo.it/bitstream/11585/890284/1/Marchesi%20et%20al%202022_Linear%20Elamite.pdf'}


def collect():
    assert RAW.resolve().parent==Path('D:/projects/indus_valley_script/data/raw')
    ledger=RAW/'fetch.jsonl'
    if '--check' in sys.argv:
        records=list(map(json.loads,ledger.read_bytes().splitlines()))
        for row in records:
            f=RAW/row['file']
            assert sha256(f.read_bytes()).hexdigest()==row['sha256']
        print('Rechecked',len(records),'stationary source files')
        return
    for k,url in list(keys.items()):
        acquire(k,url,ledger)
    for key,base,filterby in [('hatamti.html',origin,'/media/doc/'),('cdli.html',catalogue,'/dl/tn_lineart/')]:
        soup=BeautifulSoup((RAW/key).read_bytes(),'html.parser')
        for img in soup.find_all('img',src=True):
            src=img['src']
            if src.startswith(filterby):acquire(src.rsplit('/',1)[-1],urljoin(base,src),ledger)


def acquire(k,url,ledger):
    path=RAW/k
    if path.exists():return
    r=requests.get(url,timeout=35)
    r.raise_for_status()
    data=r.content
    assert (k.endswith('html') or data.startswith((b'%PDF',b'\x89PNG',b'\xff\xd8')))
    with path.open('xb') as out:out.write(data)
    record=dict(url=url,final=r.url,file=k,sha256=sha256(data).hexdigest(),bytes=len(data),
                path=path.relative_to(HERE.parents[2]).as_posix(),physical=str(path.resolve()),
                retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat(),rights='local-only')
    with ledger.open('a',encoding='utf8') as log:log.write(json.dumps(record)+'\n')
    print(k,len(data))


if __name__=='__main__':collect()
