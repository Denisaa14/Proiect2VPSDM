"""Cell-level comparison on the existing reference examples, independent of continuation IDs."""
import csv, json
from itertools import zip_longest
from pathlib import Path
from table_extractor import HERE, ROOT, extract


def compare(gold, tables):
    # Prefer a unique page/header/section match; use reference ID as fallback.
    # Locate continuation fragments by page,
    # matching header/section and no new caption. Do not select by cell values.
    candidates=[t for t in tables if t['pages'][0]==gold['pages'][0] and t['header']==gold['header'] and t['section']==gold['section']]
    start=candidates[0] if len(candidates)==1 else next((t for t in tables if t['id']==gold['id'] and t['pages'][0]==gold['pages'][0]),None)
    fragments=[start] if start else []
    covered=set(start['pages']) if start else set()
    if start:
        for p in gold['pages']:
            if p in covered: continue
            candidates=[t for t in tables if t['pages'][0]==p and t['header']==gold['header'] and t['section']==gold['section'] and not t.get('caption')]
            if len(candidates)==1:
                fragments.append(candidates[0]); covered.update(candidates[0]['pages'])
    expected=gold['rows']; actual=[row['cells'] for t in fragments for row in t['rows']]
    def count(a,b):
        missing=object(); good=total=0
        for x,y in zip_longest(a,b,fillvalue=[]):
            for v,w in zip_longest(x,y,fillvalue=missing):
                total+=1; good+=v==w
        return good,total
    matches,total=count(expected,actual)
    hmatch,htotal=count([gold['header']], [start['header']] if start else [])
    return {'table_cell_accuracy':(matches,total),'header_accuracy':(hmatch,htotal), 'logical_table_reconstruction':(int(len(fragments)==1 and start['pages']==gold['pages'] and start['header']==gold['header'] and len(actual)==len(expected)) if start else 0,1)}


def evaluate(documents, gold_path=HERE/'gold/examples.json'):
    examples=json.loads(Path(gold_path).read_text(encoding='utf-8')); rows=[]
    seed=json.loads((ROOT/'seed/tmr_pages_1_2.gold.json').read_text(encoding='utf-8'))
    for (file,method),data in sorted(documents.items()):
        totals={}
        for g in examples:
            if g['file']!=file: continue
            for metric,(good,total) in compare(g,data['tables']).items():
                counts=totals.setdefault(metric,[0,0]); counts[0]+=good;counts[1]+=total
        if file==seed['file']:
            seed_good=seed_total=0
            for g in seed['tables']:
                t=next((x for x in data['tables'] if x['id']==g['id']),None)
                for key in ('id','caption','pages','split_across_pages','header','rows'):
                    seed_total+=1
                    actual=(len(t['rows']) if key=='rows' else t.get(key)) if t else None
                    seed_good+=actual==g[key]
            totals['seed_table_metadata']=[seed_good,seed_total]
        for metric,(good,total) in totals.items():
            rows.append(dict(input=file,method=method,metric=metric,matched=good,total=total,value=round(good/total,6) if total else ''))
    return rows


def write_csv(rows,path):
    with Path(path).open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['input','method','metric','matched','total','value']);writer.writeheader();writer.writerows(rows)

if __name__=='__main__':
    documents={(p.name,method):extract(p,merge=method=='improved') for p in sorted((ROOT/'inputs').glob('*.pdf')) for method in ('baseline','improved')}
    for row in evaluate(documents): print(row)
