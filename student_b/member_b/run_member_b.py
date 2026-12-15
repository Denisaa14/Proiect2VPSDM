"""Rebuild B outputs only; does not overwrite Member A/C work."""
import csv, json, subprocess, sys, platform
from importlib.metadata import version
from pathlib import Path
import pymupdf
from table_extractor import HERE, ROOT, REPO, extract
from table_validator import validate
from evaluate import evaluate, write_csv


def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def main():
    results=REPO/'results'; results.mkdir(exist_ok=True)
    logs=REPO/'logs'; logs.mkdir(exist_ok=True)
    write(results/'member_b_environment.json',dict(python=platform.python_version(),packages={p:version(p) for p in ('pdfplumber','PyMuPDF','jsonschema','pytest')}))
    docs={}; summary=[]; cases=[]; audit=[]; validation=[]
    for p in sorted((ROOT/'inputs').glob('*.pdf')):
        name=p.name; key=name.split('_')[0]; out=REPO/'out'/key; out.mkdir(parents=True,exist_ok=True)
        with pymupdf.open(p) as pdf: sizes={i+1:(pg.rect.width,pg.rect.height) for i,pg in enumerate(pdf)}
        for method in ('baseline','improved'):
            d=extract(p,merge=method=='improved'); docs[name,method]=d
            write(HERE/'output'/(p.stem+('.baseline' if method=='baseline' else '')+'.json'),d)
            if method=='baseline':
                write(out/'tables.baseline.json',d); continue
            errors=validate(d,sizes); validation.append(dict(file=name,errors=errors))
            write(out/'tables.json',d)
            if key=='tmr': write(REPO/'student_b/results/student_b_tmr.json',d)
            summary.append(dict(file=name,tables=len(d['tables']),rows=sum(len(t['rows']) for t in d['tables']),multi_page=sum(t['split_across_pages'] for t in d['tables'])))
            for flag in d['flags']: cases.append(dict(file=name,page=flag['page'],type=flag['type'],detail=flag['detail']))
            for conflict in d['conflicts']:
                for src in conflict['sources']: cases.append(dict(file=name,page=src['page'],type='conflict',detail=conflict['topic']+': '+src['quote']))
            # Prefer freshly generated A files; saved snapshots are clearly marked.
            a_path=out/'sections.json'; origin='shared_output'
            if not a_path.exists(): a_path=REPO/'student_a/member_a/output'/(p.stem+'.json'); origin='M1_snapshot'
            if a_path.exists():
                a=json.loads(a_path.read_text(encoding='utf-8')); index={s['id']:s for s in a['sections']}
                issues=[]
                for t in d['tables']:
                    sec=index.get(t['section'])
                    if sec is None: issues.append(dict(id=t['id'],section=t['section'],reason='missing_section'))
                    elif not all(sec['page']<=n<=sec['end_page'] for n in t['pages']): issues.append(dict(id=t['id'],section=t['section'],reason='page_outside_section'))
                audit.append(dict(file=name,source=str(a_path.relative_to(REPO)),origin=origin,issues=issues))
            else: audit.append(dict(file=name,origin='not_available',issues=None))
    write(results/'member_b_summary.json',summary); write(results/'table_validation.json',validation);write(results/'section_links_b.json',audit)
    with (results/'special_cases_b.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['file','page','type','detail']);w.writeheader();w.writerows(cases)
    metrics=evaluate(docs);write_csv(metrics,results/'eval_m2_b.csv')
    (HERE/'output/evaluation.txt').write_text('\n'.join(str(row) for row in metrics)+'\n',encoding='utf-8')
    result=subprocess.run([sys.executable,'-m','pytest','student_b/member_b/tests','-q'],cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (logs/'pytest_member_b.log').write_text(result.stdout,encoding='utf-8');(HERE/'output/tests.txt').write_text(result.stdout,encoding='utf-8');print(result.stdout)
    for item in summary: print(item)
    if any(v['errors'] for v in validation): print('Semantic validation failed; see results/table_validation.json');return 1
    return result.returncode

if __name__=='__main__': raise SystemExit(main())
