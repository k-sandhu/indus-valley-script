"""Seal the research files once and compare the working copy offline afterwards."""
import argparse,csv,hashlib,json,sys,subprocess,platform
from pathlib import Path
from importlib.metadata import version
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'checks-v1.json'
RAW=ROOT/'data/raw/2026-12-13-four-routes'
STEPS=('girsu/sources','girsu/audit','oman/measure','figures/audit','figures/partners','figures/viewer',
       'routes/collect','routes/analyse','routes/names','routes/witnesses','routes/dholavira',
       'routes/register','routes/kalibangan','guide')


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def current():
    paths=sorted(f for f in HERE.rglob('*') if f.is_file() and f.suffix in
                {'.md','.py','.svg','.json','.csv'} and f!=OUT)
    def read(path):return json.loads((HERE/path).read_bytes())
    for f in paths:
        if f.suffix=='.json':read(f)
    for file in ['routes/synthetic-v1.json','routes/meaning-v1.json']:
        value=read(file)
        assert value['task']=='meaning-map' and value['synthetic']==('synthetic' in file)
        for row in value['provenance']:assert sha(ROOT/row['path'])==row['sha256'],row
    for file in ['orders','names','register','dholavira','pair']:
        for key,expected in read('routes/'+file+'-v1.json')['hashes'].items():
            assert sha(ROOT/key)==expected,key
    for item in read('routes/witnesses-v1.json')['AO6064']:
        assert sha(ROOT/item['logical'])==item['sha256']
    for name in ['girsu/REPORT.md','figures/REPORT.md','oman/REPORT.md','routes/REPORT.md']:
        assert (HERE/name).is_file()
    table=list(csv.DictReader((HERE/'routes/dholavira-index-v1.csv').read_text().splitlines()))
    assert len(table)==len({r['accession'] for r in table})==225
    audit=read('routes/register-v1.json')
    assert Counter(x['method'] for x in audit['cases'])==audit['face_counts']
    assert len(audit['cases'])==136 and sum(r['link_basis'] not in ('','existing identifier') for r in table)==100
    assert sum(1 for p in read('girsu/source-log.json'))==70
    assert len(read('figures/partners.json')['at_least_two_faces_with_count'])==3
    assert len(read('routes/orders-v1.json')['objects'])==11
    files={f.relative_to(HERE).as_posix():sha(f) for f in paths}
    local={f.relative_to(ROOT).as_posix():sha(f) for f in
           (RAW/'read.html',RAW/'pair.html',RAW.parent/'2026-12-13-four-figures/read.html')}
    return dict(python=platform.python_version(),dependencies={k:version(k) for k in
       ['numpy','scipy','pillow','pymupdf','beautifulsoup4','requests']},files=files,local_views=local)


def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--record',action='store_true',help='Create once, refusing to overwrite')
    args.add_argument('--replay',action='store_true',help='Recompute the offline branch checks first')
    opts=args.parse_args()
    assert sys.flags.optimize==0
    if opts.replay:
        for step in STEPS:
            subprocess.run([sys.executable,'-B','-X','utf8',str(HERE/(step+'.py')),'--check'],
                           cwd=ROOT,check=True)
    result=current()
    if opts.record:
        with OUT.open('x',encoding='utf8',newline='\n') as f:
            json.dump(result,f,ensure_ascii=False,sort_keys=True,indent=2)
            f.write('\n')
    else:
        previous=json.loads(OUT.read_bytes())
        for key in ('files','local_views'):
            assert result[key]==previous[key],key
    print('Verified',len(result['files']),'research files and',len(result['local_views']),'private views')


if __name__=='__main__':main()
