import sys,json
from pathlib import Path
import pytest
from jsonschema import Draft202012Validator
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from table_extractor import extract,ROOT,HERE
@pytest.fixture(scope='module')
def docs():return {p.name:extract(p) for p in (ROOT/'inputs').glob('*.pdf')}
@pytest.mark.parametrize('g',json.loads((HERE/'gold/examples.json').read_text()))
def test_gold(docs,g):
    t=next(t for t in docs[g['file']]['tables'] if t['id']==g['id'])
    for k in ('header','pages','section'):assert t[k]==g[k]
    assert [r['cells'] for r in t['rows']]==g['rows']
def test_seed(docs):
    g=json.loads((ROOT/'seed/tmr_pages_1_2.gold.json').read_text())['tables'][0];t=docs['tmr_datasheet_rev0.9_draft.pdf']['tables'][0]
    for k in ('id','caption','pages','header','split_across_pages'):assert t[k]==g[k]
    assert len(t['rows'])==g['rows']
def test_sources(docs):
    import fitz
    schema=json.loads((ROOT/'common/schema/source.schema.json').read_text())
    for f,d in docs.items():
        with fitz.open(ROOT/'inputs'/f) as pdf:
            for t in d['tables']:
                for r in t['rows']:
                    s=r['source'];Draft202012Validator(schema).validate(s)
                    assert s['file']==f and 1<=s['page']<=len(pdf) and s['page'] in t['pages'] and s['section']==t['section']!='unresolved'
                    assert len(r['cells'])==len(t['header'])
def test_scan_and_conflicts(docs):
    d=docs['tmr_datasheet_rev0.9_draft.pdf'];assert len([t for t in d['tables'] if t['method']=='manual_scan'])==8
    assert any(f['type']=='handwritten_correction' for f in d['flags']);assert d['conflicts'][0]['status']=='unresolved'
def test_merged_cells(docs):
    d=docs['gpio_datasheet_v0.4.pdf'];t=d['tables'][-1];assert t['rows'][7]['raw_cells'][:2]==[None,None];assert t['rows'][7]['inherited_columns']==[0,1]
    assert t['rows'][7]['cells'][:2]==['DEBOUNCE','0x18']
def test_no_false_merge(docs):
    d=docs['gpio_datasheet_v0.4.pdf'];assert len([t for t in d['tables'] if t['pages']==[4]])==8
