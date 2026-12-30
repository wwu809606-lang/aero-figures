"""Validate reviewer-supplied verdicts and the exact submitted PDFs. Cannot authenticate the reviewer."""
import argparse,hashlib,json
from pathlib import Path

def check(report,files):
    errors=[]
    if not report.get('reviewer','').strip() or report.get('independent') is not True:
        errors.append('Independent reviewer declaration required')
    actual={p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    if not files or len(actual)!=len(files):
        errors.append('Provide unique PDF names')
    seen=set()
    for row in report['figures']:
        k=row['id']
        if k in seen:errors.append(f'{k} duplicate')
        seen.add(k)
        if k not in actual or row.get('sha256')!=actual[k]:
            errors.append(f'{k} missing file or changed digest')
        s=row.get('scores',[])
        if len(s)!=5 or any(type(v)!=int or not 3<=v<=4 for v in s) or sum(s)<17:
            errors.append(f'{k} score gate failed')
        if row.get('verdict')!='pass':errors.append(f'{k} not approved')
        if not all(row.get(f,'').strip() for f in ['reference','reason']):
            errors.append(f'{k} missing evidence')
    for k in sorted(actual.keys()-seen):errors.append(f'{k} missing review')
    return errors

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('verdict',type=Path)
    p.add_argument('pdfs',type=Path,nargs='+')
    a=p.parse_args()
    try:
        failures=check(json.loads(a.verdict.read_text(encoding='utf8')),a.pdfs)
    except (KeyError,AttributeError,OSError,ValueError,TypeError) as err:
        p.error(str(err))
    if failures:raise SystemExit('\n'.join(failures))
    print('Historical score and identity check only for',len(a.pdfs),'PDFs. Release requires workflow.py accept.')
