"""Follow-up. In which grammatical cases are the candidate nouns found?"""
from collections import Counter
import re
import json
from compare import HERE, DCS, read, save

def cases():
    loc = json.loads(read(HERE / "locators.json"))
    result = {}
    for noun in ("sindhu","pur"):
        forms, adjacent, additional = Counter(), Counter(), Counter()
        rows=[]
        for chapter, cid, sid, d in loc["saptan+"+noun]:
            if d>3:
                continue
            path,=list((DCS/"Ṛgveda").glob("*-"+cid+".conllu"))
            blocks = read(path).replace("\r","").split("\n\n")
            block,=[b for b in blocks if "# sent_id = "+sid.strip()+"\n" in b+"\n"]
            words=[l.split("\t") for l in block.splitlines() if re.match(r"^\d+\t",l)]
            word,=[w for w in words if w[2]==noun]
            features=dict(pair.split("=",1) for pair in word[5].split("|"))
            case=features["Case"]
            assert features["Number"]=="Plur"
            forms[case]+=1
            if d==1:
                adjacent[case]+=1
                if int(chapter.split(",")[1]) not in (1,6,7,8):
                    additional[case]+=1
            rows.append(dict(chapter=chapter.strip(),sentence=sid.strip(),case=case,distance=d))
        result[noun]=dict(within_three=forms,adjacent=adjacent,additional_adjacent=additional,rows=rows)
    return result

if __name__=="__main__":
    save("cases",cases())
