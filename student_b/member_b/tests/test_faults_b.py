"""Each planted fault must trigger its intended check."""
import copy, json, sys
from pathlib import Path
import pytest
import pymupdf
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from table_extractor import extract, ROOT, HERE, should_merge
from table_validator import validate
from evaluate import compare

@pytest.fixture(scope='module')
def valid():
    p=ROOT/'inputs/tmr_datasheet_rev0.9_draft.pdf'
    with pymupdf.open(p) as pdf: sizes={i+1:(pg.rect.width,pg.rect.height) for i,pg in enumerate(pdf)}
    data=extract(p); assert not validate(data,sizes)
    return data,sizes

@pytest.mark.parametrize('fault,code',[
    ('missing_cell','ROW_WIDTH'),('extra_cell','ROW_WIDTH'),('missing_page','SCHEMA'),('invalid_page','PAGE'),('wrong_file','FILE'),('bad_bbox','BBOX'),('missing_bbox','BBOX'),('repeat_header','REPEATED_HEADER'),('duplicate_id','DUPLICATE_ID'),('wrong_section','SECTION'),('bad_quote','QUOTE'),('bad_inheritance','INHERITANCE'),('bad_split','SPLIT_FLAG'),('bad_sequence','PAGE_SEQUENCE'),('geometry_pages','GEOMETRY_PAGES'),('empty_header','EMPTY_HEADER'),('nonexistent_section','SECTION_LINK'),('outside_section','SECTION_PAGE')])
def test_planted_fault(valid,fault,code):
    original,sizes=valid; data=copy.deepcopy(original); t=data['tables'][0]; row=t['rows'][0]; sections=None
    if fault=='missing_cell': row['cells'].pop()
    elif fault=='extra_cell': row['cells'].append('extra')
    elif fault=='missing_page': del row['source']['page']
    elif fault=='invalid_page': row['source']['page']=999
    elif fault=='wrong_file': row['source']['file']='other.pdf'
    elif fault=='bad_bbox': row['bbox']=[20,20,10,10]
    elif fault=='missing_bbox': row['bbox']=None
    elif fault=='repeat_header': row['cells']=t['header'][:]
    elif fault=='duplicate_id': data['tables'].append(copy.deepcopy(t))
    elif fault=='wrong_section': row['source']['section']='wrong'
    elif fault=='bad_quote': row['source']['quote']='fake evidence'
    elif fault=='bad_inheritance': row['inherited_columns']=[999]
    elif fault=='bad_split': t['split_across_pages']=True
    elif fault=='bad_sequence': t['pages']=[1,3]
    elif fault=='geometry_pages': t['header_locations'][0]['page']=2
    elif fault=='empty_header': t['header']=[]
    elif fault in ('nonexistent_section','outside_section'):
        sections={x['section']:{'page':min(x['pages']),'end_page':max(x['pages'])} for x in data['tables']}
        assert not validate(data,sizes,sections)
        if fault=='nonexistent_section': del sections[t['section']]
        else: sections[t['section']]={'page':2,'end_page':2}
    assert any(e.startswith(code+':') for e in validate(data,sizes,sections))

@pytest.mark.parametrize('change',[{'caption':'Table 9 new'},{'headings':['5']},{'edges':[30,50]},{'header':['Other','B']},{'page':5},{'index':1},{'top':400}])
def test_false_merge(change):
    prev=dict(page=3,last=True,edges=[10,20],table={'header':['A','B']},bottom=790,height=842)
    args=dict(prev=prev,page=4,index=0,caption=None,headings=[],edges=[10,20],header=['A','B'],top=50,height=842)
    assert should_merge(**args)
    args.update(change); assert not should_merge(**args)

def test_wrong_cell_value(valid):
    data,_=valid; g=json.loads((HERE/'gold/examples.json').read_text())[0]
    baseline=compare(g,data['tables'])['table_cell_accuracy']; assert baseline==(50,50)
    bad=copy.deepcopy(data); t=next(t for t in bad['tables'] if t['id']==g['id']); t['rows'][0]['cells'][1]='WRONG'
    assert compare(g,bad['tables'])['table_cell_accuracy']==(49,50)

def test_rotated_coordinates():
    p=ROOT/'inputs/gpio_datasheet_v0.4.pdf'; t=extract(p)['tables'][-1]
    assert t['pages']==[5]
    with pymupdf.open(p) as pdf:
        page=pdf[4]; box=pymupdf.Rect(t['bounding_boxes'][0]['bbox']); assert page.rect.contains(box)
        # Original portrait coordinates must cover sideways text, not the rotated copy.
        first=pymupdf.Rect(t['rows'][0]['cell_bboxes'][0]); text=page.get_textbox(first+(-1,-1,1,1)); assert 'DATA_IN' in text.replace('\n','')

def test_scan_geometry_is_not_invented(valid):
    for t in valid[0]['tables']:
        if t['method']=='manual_scan':
            assert all(x['bbox'] is None for x in t['bounding_boxes']+t['header_locations'])
            assert all(r['bbox'] is None and all(c is None for c in r['cell_bboxes']) for r in t['rows'])
