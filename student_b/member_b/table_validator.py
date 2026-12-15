"""Semantic checks beyond JSON Schema. Unmeasured manual geometry stays null."""
import json, math
from jsonschema import Draft202012Validator
from pathlib import Path
HERE = Path(__file__).resolve().parent


def validate(data, page_sizes, sections=None):
    errors = []
    def check(ok, code, where):
        if not ok: errors.append(f'{code}: {where}')
    schema = json.loads((HERE/'table.schema.json').read_text(encoding='utf-8'))
    schema_errors = list(Draft202012Validator(schema).iter_errors(data))
    if schema_errors:
        return [f'SCHEMA: {list(e.absolute_path)}: {e.message}' for e in schema_errors]
    def box_ok(box, page, manual=False, allow_null=False):
        if box is None: return manual or allow_null
        if page not in page_sizes: return False
        x0,y0,x1,y1=box; w,h=page_sizes[page]
        return all(math.isfinite(x) for x in box) and -0.02<=x0<x1<=w+.02 and -0.02<=y0<y1<=h+.02
    ids=set()
    for t in data['tables']:
        tid=t['id']; pages=t['pages']; width=len(t['header']); manual=t['method']=='manual_scan'
        check(tid not in ids,'DUPLICATE_ID',tid); ids.add(tid)
        check(t['file']==data['file'],'FILE',tid)
        check(all(p in page_sizes for p in pages),'PAGE',tid)
        check(pages==list(range(pages[0],pages[-1]+1)), 'PAGE_SEQUENCE',tid)
        check(t['split_across_pages']==(len(pages)>1),'SPLIT_FLAG',tid)
        check(width>0,'EMPTY_HEADER',tid)
        check(t['section']!='unresolved','SECTION',tid)
        if sections is not None:
            check(t['section'] in sections,'SECTION_LINK',tid)
            if t['section'] in sections:
                sec=sections[t['section']]
                check(all(sec['page']<=p<=sec['end_page'] for p in pages),'SECTION_PAGE',tid)
        for field in ('bounding_boxes','header_locations'):
            check([x['page'] for x in t[field]]==pages,'GEOMETRY_PAGES',f'{tid}/{field}')
            for x in t[field]: check(box_ok(x['bbox'],x['page'],manual),'BBOX',f'{tid}/{field}')
        for i,row in enumerate(t['rows']):
            where=f'{tid}/row{i+1}'; src=row['source']; page=src['page']
            check(len(row['cells'])==len(row['raw_cells'])==len(row['cell_bboxes'])==width,'ROW_WIDTH',where)
            check(row['cells']!=t['header'],'REPEATED_HEADER',where)
            check(src['file']==data['file'],'FILE',where)
            check(page in page_sizes and page in pages,'PAGE',where)
            check(src['section']==t['section'],'SECTION',where)
            check(src['quote']==' '.join(c for c in row['raw_cells'] if c),'QUOTE',where)
            check(box_ok(row['bbox'],page,manual),'BBOX',where)
            for j,cell in enumerate(row['cell_bboxes']):
                check(box_ok(cell,page,manual,allow_null=j<len(row['raw_cells']) and row['raw_cells'][j] is None),'BBOX',f'{where}/cell{j}')
            inherited=row['inherited_columns']; check(len(inherited)==len(set(inherited)) and all(0<=j<width and j<len(row['raw_cells']) and j<len(row['cells']) and row['raw_cells'][j] is None and row['cells'][j] is not None for j in inherited),'INHERITANCE',where)
    return errors
