"""Contact sheet: the same signs on a seal (bare) and on a tablet (with the comb). Images stay local."""
import csv, collections, sys
from pathlib import Path
from PIL import Image, ImageDraw
R=Path(__file__).resolve().parents[2]
links=collections.defaultdict(list)
for x in csv.DictReader(open(R/'experiments/2026-10-13-image-index-and-units/run-2026-10-13/images/face-image-links.csv',encoding='utf8')): links[x['cisi']].append(x)
root=None
def find(name):
    global root
    if root is None:
        hits=[p for b in(R/'data/lipi/public',R/'data/lipi') if b.exists() for p in b.rglob('Agr-1_A_1_19_.jpg')]; root=hits[0].parent; print('image dir',root)
    return root/name
pairs=[a.split('=') for a in sys.argv[2:]]
W,H=520,300; S=Image.new('RGB',(W*2*2+30,(H+26)*((len(pairs)+1)//2)),'white'); d=ImageDraw.Draw(S)
for i,(a,b) in enumerate(pairs):
    for j,k in enumerate((a,b)):
        ls=sorted({(l['kind'],l['file']) for l in links[k]},key=lambda z:(z[0]!='impression' if j==0 else z[0]!='object',z[1]))
        x=(i%2)*(2*W+15)+j*W; y=(i//2)*(H+26)
        n=min(2,len(ls))
        for m,(kind,f) in enumerate(ls[:n]):
            im=Image.open(find(f)).convert('RGB'); im.thumbnail((W//n-6,H-4)); S.paste(im,(x+m*(W//n),y+22))
        d.text((x+4,y+4),f'{k}  '+' | '.join(f"{kk}:{ff}" for kk,ff in ls[:n]),fill='black')
S.save(sys.argv[1]); print(S.size)
