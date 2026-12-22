"""Does one name take the jar in one text and a different closing sign in another? The reviewer's suggested test.
A stem is a text without its last sign, after a final comb (400) and man sign (090) are removed. Stems of two or more signs, any object, distinct texts."""
import sys, json, collections
sys.path.insert(0,'review')
from comb import clean
from corp import legends
from c2_lines import sumer
def outer(t):
    if len(t)>2 and t[-1]=='400': t=t[:-1]
    if len(t)>2 and t[-1]=='090': t=t[:-1]
    return t
def swaps(texts,e,lab,minstem):
    X=set(texts); D=collections.defaultdict(set)
    for t in X:
        if len(t)>minstem: D[t[:-1]].add(t[-1])
    s=sorted(k for k,v in D.items() if e in v); other=[k for k in s if len(D[k])>1]; bare=[k for k in s if k in X]
    # how often could a swap have been seen: stems of the same length found with any two closing signs
    rest=[k for k,v in D.items() if e not in v]; r2=[k for k in rest if len(D[k])>1]
    o=dict(stems=len(s),with_other_closing=len(other),bare=len(bare),stems_without_it=len(rest),of_these_two_or_more_closings=len(r2),examples=[[' '.join(k),sorted(D[k])] for k in other[:14]])
    print('%-26s stem>=%d  stems with it %4d | also with another closing %3d (%.1f%%) | also bare %3d (%.1f%%) | other stems with 2+ closings %d/%d (%.1f%%)'%(lab,minstem,len(s),len(other),100*len(other)/max(1,len(s)),len(bare),100*len(bare)/max(1,len(s)),len(r2),len(rest),100*len(r2)/max(1,len(rest)))); return o
print('\n@@'); out={}
I={outer(tuple(r['signs_reading_rtl'])) for r in clean if r['signs_reading_rtl'][-1]!='700'}; B=[tuple(s for w,_,_ in l for s in w) for l in legends('brahmi.jsonl')]
for m in(2,3):
    for lab,T,e in(('Indus jar',I,'740'),('Indus arrow 520',I,'520'),('Sanskrit -sya',B,'sya'),('Sumerian ta',sumer,'ta'),('Sumerian še₃',sumer,'še₃'),('Sumerian ki',sumer,'ki')): out[f'{lab} {m}']=swaps(T,e,lab,m)
for k in('Indus jar 2','Indus jar 3'): print(k,out[k]['examples'])
json.dump(out,open('swap.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
