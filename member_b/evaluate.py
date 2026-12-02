import json
from itertools import zip_longest
from table_extractor import HERE, ROOT, extract

def score(merge):
    examples=json.loads((HERE/'gold/examples.json').read_text()); match=total=0
    for g in examples:
        d=extract(ROOT/'inputs'/g['file'],merge=merge,manual=False)
        t=next((x for x in d['tables'] if x['id']==g['id']),None)
        expected=[g['header']]+g['rows']; actual=[t['header']]+[r['cells'] for r in t['rows']] if t else []
        for a,b in zip_longest(expected,actual,fillvalue=[]):
            for x,y in zip_longest(a,b,fillvalue=object()):
                total+=1; match+=x==y
    print(f'{"Improved" if merge else "Baseline"}: {match}/{total} cells = {100*match/total:.2f}% (logical table alignment)')
if __name__=='__main__':
    score(False);score(True)
