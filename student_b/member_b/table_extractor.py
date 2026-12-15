"""Extract logical tables with row-level evidence; never silently resolve conflicts."""
import argparse, io, json, re
from pathlib import Path
import pymupdf as fitz
import pdfplumber
from jsonschema import Draft202012Validator
ROOT = Path(__file__).resolve().parents[2] / "shared/handouts"
REPO = ROOT.parent.parent
HERE = Path(__file__).resolve().parent

def clean(x):
    return ' '.join(x.split()) if x is not None else None

def source(file, page, section, quote):
    return dict(file=file, page=page, section=section, quote=quote)

def bbox_original(box, matrix):
    if box is None: return None
    return [round(float(v), 3) for v in (fitz.Rect(box) * matrix)]

def should_merge(prev,page,index,caption,headings,edges,header,top,height):
    if not prev: return False
    compatible=len(edges)==len(prev["edges"]) and all(abs(a-b)<=5 for a,b in zip(edges,prev["edges"]))
    return bool(prev["page"]==page-1 and prev["last"] and index==0 and not caption and not headings and compatible and prev["table"]["header"]==header and prev["bottom"]>.85*prev["height"] and top<.2*height)

def extract(path, merge=True, manual=True):
    path=Path(path); file=path.name; tables=[]; flags=[]; section=None; prev=None
    # Normalize sideways text in memory, without altering the input PDF.
    with fitz.open(path) as doc:
        rotations={}; transforms={}
        original_matrices={i+1:p.rotation_matrix for i,p in enumerate(doc)}
        if merge:
            for i,p in enumerate(doc):
                lines=[l for b in p.get_text('dict')['blocks'] if 'lines' in b for l in b['lines']]
                vertical=[l for l in lines if abs(l['dir'][1])>.9]
                if lines and len(vertical)>len(lines)/2:
                    angle=90 if sum(l['dir'][1] for l in vertical)<0 else 270
                    p.set_rotation((p.rotation+angle)%360); rotations[i+1]=angle
        transforms={i+1:p.derotation_matrix * original_matrices[i+1] for i,p in enumerate(doc)}
        data=doc.tobytes()
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for p in pdf.pages:
            n=p.page_number
            box=lambda value: bbox_original(value, transforms[n])
            if n in rotations: flags.append(dict(page=n,type='rotated_table',detail=f'Rotated {rotations[n]} degrees in memory'))
            if not p.chars:
                flags.append(dict(page=n,type='scan',detail='No text layer; manual review required'))
                prev=None; section=None
                if manual and merge:
                    for t in json.loads((HERE/'manual_scan.json').read_text(encoding='utf-8')):
                        if t['file']==file and t['pages']==[n]:
                            t['bounding_boxes']=[dict(page=n,bbox=None)]
                            t['header_locations']=[dict(page=n,bbox=None)]
                            for row in t['rows']:
                                row.update(bbox=None,cell_bboxes=[None]*len(row['cells']))
                            tables.append(t)
                continue
            found=sorted(p.find_tables(),key=lambda t:t.bbox[1]); last_bottom=0
            for i,t in enumerate(found):
                above=p.crop((0,last_bottom,p.width,t.bbox[1])).extract_text() or ''
                headings=re.findall(r'^\s*(\d+(?:\.\d+)*|Appendix [A-Z])\s+[-A-Za-z].*$',above,re.M)
                if headings: section=headings[-1]
                caption=next((x.strip() for x in reversed(above.splitlines()) if re.match(r'^Table \d',x.strip())),None)
                raw=[[clean(c) for c in r] for r in t.extract()]; last_bottom=t.bbox[3]
                if len(raw)<2: continue
                header,*rows=raw
                if header==['Rev','Date','Author','Change']: section='rev'; caption='Revision history'
                edges=[c[0] for c in t.rows[0].cells if c is not None]
                join=bool(merge and should_merge(prev,n,i,caption,headings,edges,header,t.bbox[1],p.height))
                if join: out=prev['table']; out['pages'].append(n); out['split_across_pages']=True; section=out['section']
                else:
                    out=dict(id=f'T{n}-{i+1}',file=file,caption=caption,section=section or 'unresolved',pages=[n],split_across_pages=False,header=header,rows=[],method='pdfplumber'); tables.append(out)
                    if section=='rev': out['id']='T0-1'
                    out['bounding_boxes']=[]; out['header_locations']=[]
                out['bounding_boxes'].append(dict(page=n,bbox=box(t.bbox)))
                out['header_locations'].append(dict(page=n,bbox=box(t.rows[0].bbox)))
                previous_cells=None
                for row, geometry in zip(rows,t.rows[1:]):
                    raw_row=row[:]; inherited=[]
                    if merge and previous_cells:
                        for j,c in enumerate(row):
                            if c is None and previous_cells[j] is not None:
                                row[j]=previous_cells[j]; inherited.append(j)
                    quote=' '.join(c for c in raw_row if c)
                    out['rows'].append(dict(cells=row,raw_cells=raw_row,inherited_columns=inherited,source=source(file,n,out['section'],quote),bbox=box(geometry.bbox),cell_bboxes=[box(c) for c in geometry.cells]))
                    if inherited: flags.append(dict(page=n,type='merged_cells',detail=f'{out["id"]}: inherited columns {inherited}'))
                    previous_cells=row
                prev=dict(page=n,last=i==len(found)-1,edges=edges,table=out,bottom=t.bbox[3],height=p.height)
            # Detect trailing headings for the next page, avoiding table body.
            tail=p.crop((0,last_bottom,p.width,p.height)).extract_text() or ''
            hs=re.findall(r'^\s*(\d+(?:\.\d+)*)\s+[-A-Za-z].*$',tail,re.M)
            if hs: section=hs[-1]
    if merge:
        evidence=json.loads((HERE/'special_cases.json').read_text(encoding='utf-8'))
        flags.extend(evidence.get(file,{}).get('flags',[])); conflicts=evidence.get(file,{}).get('conflicts',[])
    else: conflicts=[]
    result=dict(file=file,tables=tables,flags=flags,conflicts=conflicts,coordinate_system="pdf_points_top_left_original_page")
    Draft202012Validator(json.loads((HERE/'table.schema.json').read_text(encoding='utf-8'))).validate(result)
    return result

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('pdf',nargs='*',type=Path); ap.add_argument('--baseline',action='store_true'); ap.add_argument('--no-manual',action='store_true'); args=ap.parse_args()
    for p in args.pdf or sorted((ROOT/'inputs').glob('*.pdf')):
        r=extract(p,not args.baseline,not args.no_manual); target=HERE/'output'/(p.stem+('.baseline' if args.baseline else '')+'.json'); target.parent.mkdir(exist_ok=True); target.write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf-8'); print(p.name,len(r['tables']),'tables ->',target.name)
if __name__=='__main__': main()
