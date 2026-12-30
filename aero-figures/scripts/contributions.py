"""Bind scientific distinctions to visible evidence independently of the global probe."""
from content_design import check, explain, norm

def primary(p):
    return p.get('style',{}).get('primary') if p.get('family')=='mixed' else p.get('family')

def applies(p):
    return primary(p) in {'architecture','method','mechanism'}

def validate(p):
    if not applies(p):
        return
    content=p['content']
    rows=content.get('contributions')
    check(isinstance(rows,list) and rows,'map scientific contributions before layout per references/contributions.md')
    views={s['key']:s for s in p['subfigures'] if s['use']}
    choices=p['figure_form']['panel_choices']
    names=set()
    shown=set()
    for row in rows:
        explain(row,'subject source locator alternative decision reason')
        subject=norm(row['subject'])
        check(subject not in names and subject!=norm(row['alternative']), 'distinguish contribution and alternative')
        names.add(subject)
        src=row['source']
        check(src in p['inputs'],'stage contribution evidence in inputs')
        mode=row['decision']
        if mode=='omit':
            check(not row.get('view'),'omitted contributions cannot claim a view')
            continue
        k=row.get('view')
        check(k in views and src in views[k]['sources'],'bind contribution to an enabled view and its own source')
        basis=choices[k].get('depiction',{}).get('basis')
        if mode=='internal':
            explain(row,'precedent')
            if basis=='formal':
                dep=choices[k]['depiction']
                explain(dep,'encoding mark swap')
                check(dep['encoding'] in {'scale','arrangement','connectivity','correspondence',
                      'interval','state','symmetry','distribution'},'choose a visible encoding for '+k)
                check(norm(dep['mark'])!=norm(dep['swap']),'identify an alternative changing actual geometry in '+k)
            check(basis in {'formal','schematic','direct','derived'},'show internal construction beyond an interface in '+k)
        elif mode=='observation':
            check(basis in {'direct','derived'},'observations require evidence')
        else:
            check(mode=='interface','choose internal, interface, observation or omit')
        shown.add(mode)
    check(shown.intersection({'interface','internal'}),'an output alone cannot explain the design')
    if 'internal' not in shown:
        explain(content,'interface_scope')
        return
    example=content.get('example')
    explain(example,'decision candidate reason')
    action=example['decision']
    check(action in {'show','omit','unavailable'},'record the actual example or why it cannot help')
    if action=='show':
        ev=example.get('view')
        check(ev in views and choices[ev]['depiction']['basis'] in {'schematic','direct','derived'},
              'a real example needs a separate schematic or evidence view, not more notation')
    else:
        check(not example.get('view'),'omission cannot claim a displayed example')

def questions(p):
    rows=p.get('content',{}).get('contributions',[])
    if not applies(p) or not rows:return {}
    tests={
        'reading.explanation':'Identify the central reader question and locate the marks that answer it. Compare with a plausible new explanatory illustration or an exact construction. Check what an alternative would clarify or distort. Reject a generic black box when it hides a supported central operation. Respect verified local text replacements and inspect the surviving structure. Never require an illustration by quota.',
        'reading.scope':'Read the original brief and source independently. Identify the strongest missing scientific view, including concealed internal mechanisms. Cover any outcome. Could the same boxes and formulas stand for a different contribution? Require a visible distinction or a justified interface-only scope.',
        'reading.genre':'Compare the frozen first-read family and its basis with the requested genre. Name the decisive visible evidence for that genre. On a mismatch, explain the discrepancy from visible marks and test the closest rival. Reject reduction to a narrower task, even after a successful contrast.',
        'reading.economy':'Trace the actual sender, quantity and recipient at print width. Check what each repeated row or column means. Inspect nested boundaries, alignment, padding and label weight. Preserve inner frames. Check every ordinary arrow shaft and head for pure black even in tinted regions. Reject inherited panel hues. Respect explicit encodings.'}
    if any(r['decision']=='internal' for r in rows):
        tests['reading.example']='Check whether the view makes a subject, common starting state, transformation, intervention or consequence visible at print size. Test a mismatched landmark or control. Equivalent specimens are allowed. Reject unlinked examples. A missing result is independent of the need for a schematic.'
        tests['reading.subfigures']='Inspect the unlettered proof and the actual local crops. Which key internal structure can be recovered from geometry? Apply the proposed alternative to each formal encoding. Require revision if changing text alone would suffice or the strongest contribution is confined to a token inset.'
    for i,r in enumerate(rows,1):
        tests['contribution.'+str(i)]=('Verify '+r['subject']+' against '+r['source']+' at '+r['locator']+
            '. Change the proposed rule while holding other inputs fixed. Locate the visible difference or check the cost of omission. Check the local reference or gap for an internal view.')
    return tests

def check_genre(p,reader,answers):
    if not applies(p) or reader['family']==primary(p):return
    a=answers['reading.genre']
    check(a.get('observed')==reader['family'],'report the actual anonymous genre')
    explain(a,'discrepancy safeguard')
    check(norm(a['discrepancy'])!=norm(a['safeguard']),'distinguish the source of the mismatch from visible counterevidence')
    if primary(p)=='architecture':
        explain(a,'first_path lost_if_changed')
        check(any(a['first_path'] and a['first_path']==sentence.strip()
                  for field in ('ownership','trace','handoff','sequence')
                  for sentence in reader.get(field,'').splitlines()),
              'cite an intact frozen path from ownership, trace, handoff or sequence')
        check(len({norm(a[k]) for k in ('first_path','lost_if_changed','discrepancy','safeguard')})==4,
              'explain a distinct consequence of replacing the assembly')
    check(a.get('scope_preserved') is True,'restore scientific scope before release')
