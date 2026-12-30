"""Keep the depicted subject distinct from optional outcomes and exact notation."""
from pathlib import Path

from contributions import applies
from content_design import check, explain, norm

GUIDE = 'references/subject-view.md'
HINT = ('Draw the wordless explanation first. Record content.subject_view independently of results. '
        'Generate original local pictures with ImageGen or select a matching real image to show '
        'the object in action. Formal support graphs alone do not resolve this. See '+GUIDE)


FAILURES = {'unsupported_visual','false_relation','ambiguous','print_loss'}


def replacements(plan):
    return (plan.get('content') or {}).get('text_replacements', {})


def check_replacements(plan):
    rows = replacements(plan)
    check(isinstance(rows, dict), 'Map retired view IDs to text replacements')
    if not rows:
        return
    active = {v['key']:v for v in plan.get('subfigures', []) if v.get('use')}
    art = plan.get('illustrations', []) + plan.get('result_images', [])
    assets = {a.get(k) for a in art for k in ('file','prompt','source') if a.get(k)}
    assets.update(r['file'] for r in plan.get('references',[]))
    for key, row in rows.items():
        check(isinstance(key,str) and key.strip() and key not in active and not any(t.get('view')==key for t in art),
              'Remove the failed view and its artwork before replacing it: '+key)
        explain(row, 'owner source locator failure misreading alternative remaining_error text')
        check(row['failure'] in FAILURES,'Use a material failure from references/visual-accuracy.md')
        owner = active.get(row['owner'])
        check(owner and owner.get('crop'), 'Locate replacement in a surviving view')
        src = row['source']
        check(src in plan['inputs'] and src in owner['sources'] and src not in assets,
              'Use independent project evidence for replacement wording')
        check(len({norm(row[k]) for k in ('misreading','alternative','remaining_error','text')})==4,
              'Distinguish the failed reading, alternative, remaining error and replacement')


def check_print(page, plan):
    """Match editable wording in the owner, preserving mathematical signs."""
    rows = replacements(plan)
    if not rows or not applies(plan):
        return
    import fitz
    import unicodedata
    def compact(value):
        return ' '.join(unicodedata.normalize('NFC',value).split())
    crops = {v['key']:v['crop'] for v in plan['subfigures'] if v.get('use')}
    for key, row in rows.items():
        box = fitz.Rect(crops[row['owner']]) * fitz.Matrix(page.rect.width,page.rect.height)
        lines = page.get_text('text',clip=box,sort=False).splitlines()
        text = compact(row['text'])
        check(any(compact(' '.join(lines[i:j])) == text for i in range(len(lines))
                  for j in range(i+1,min(len(lines), i+len(text.split()))+1)),
              'Missing exact live replacement in its owner for '+key)


def validate(job, plan, media):
    if not applies(plan):
        return
    row = (plan.get('content') or {}).get('subject_view')
    check(isinstance(row, dict), HINT)
    check_replacements(plan)
    from structure_evidence import applies as system
    example=plan['content'].get('example',{})
    if system(plan) and row.get('view') and row['view']==example.get('view'):
        cues=plan['content'].get('shared_picture',{})
        feature='action_cue' if media.get(row['view'])=='schematic' else 'observation_cue'
        explain(cues,'subject_cue '+feature)
        check(norm(cues['subject_cue'])!=norm(cues[feature]),'show distinct subject and example cues')
    if row.get('decision') == 'text':
        explain(row, 'subject question replacement')
        check(row['replacement'] in replacements(plan) and not row.get('view'),
              'Identify the retired subject and its documented replacement')
        return
    explain(row, 'subject question feature decision reason without_words')
    check(len({norm(row[k]) for k in ('subject','question','feature','reason')}) == 4,
          'Separate the subject, reading, landmark and decision in subject_view')
    check(norm(row['without_words']) not in {norm(row[k]) for k in ('subject','question','feature','reason')},
          'Describe the visible action separately from its name or rationale')
    kind = row['decision']
    check(kind in ('generate','existing','abstract','restricted'), HINT)
    if kind == 'restricted':
        explain(row, 'brief quote')
        name = row['brief']
        check(name in ('inputs/reviewer-brief.txt','inputs/task.txt') and name in plan['inputs'],
              'Bind the actual scope restriction to the user brief')
        f = Path(job) / name
        check(f.is_file() and f.resolve().is_relative_to(Path(job).resolve()/'inputs')
              and row['quote'] in f.read_text(encoding='utf8') and not row.get('view'),
              'Quote the user restriction verbatim. Missing result figures are not a restriction')
        return
    explain(row, 'view')
    key = row['view']
    live = {v['key']:v for v in plan.get('subfigures',[]) if v.get('use')}
    check(key in live and live[key].get('crop') and key in media,
          'Bind subject_view to an enabled, separately inspectable crop')
    form = plan['figure_form']
    choice = form['panel_choices'][key]
    check(choice.get('source') in plan['inputs'] and choice.get('source') in live[key].get('sources',[]),
          'The subject needs a project source shared with the depicted view')
    explain(choice.get('depiction'), 'locator')
    if live[key].get('role') == 'support':
        link = form.get('supporting_views', {}).get(key, {})
        check(link.get('parent') in live and link['parent'] != key, 'Identify the actual parent of the insert')
        explain(link, 'link')
    if kind == 'abstract':
        explain(row, 'misrepresentation')
        check(media[key] in ('formal','relation') and not plan.get('illustrations'),
              'Reserve abstract for a genuinely non-pictorial subject and its exact view')
        check(norm(row['misrepresentation']) != norm(row['reason']),
              'Name a specific false inference the proposed illustration would introduce')
        return
    tools = {a['tool'] for a in plan.get('illustrations',[]) if a['view'] == key}
    if kind == 'generate':
        check(media[key] == 'schematic' and 'ImageGen' in tools,
              'Generate the proposed insert using ImageGen and bind it to this schematic view. '
              'A reference recommendation, formal drawing or saved prompt alone is insufficient')
    else:
        check((media[key] == 'schematic' and 'journal' in tools) or media[key] == 'evidence',
              'Existing art needs a credited schematic or the actual calibrated study view')
        explain(row, 'correspondence')
        check(norm(row['correspondence']) != norm(row['feature']),
              'Identify where the existing feature maps to the operation')


def decision_record(plan, mapping):
    """A suggestion is never evidence that a generator ran."""
    if not applies(plan):
        return {}
    row = plan.get('content', {}).get('subject_view', {})
    suggested = [str(b.get('view','page'))+'/'+str(b.get('id','unmatched'))
                 for b in mapping.get('bindings',[]) + mapping.get('unmatched',[])
                 if b.get('medium') == 'ImageGen']
    assets = [{'view':a['view'], 'file':a.get('file'), 'prompt':a.get('prompt')}
              for a in plan.get('illustrations',[]) if a.get('tool') == 'ImageGen']
    return dict(imagegen_suggestions=suggested, registered_assets=assets,
                decision=row.get('decision','unresolved'), view=row.get('view'), reason=row.get('reason'))


def questions(plan):
    row = plan.get('content',{}).get('subject_view')
    if not applies(plan) or not row:
        return {}
    tests = {'replacement.'+key:
             'Verify the cited claim and feature, trace the risky relation, and check that a symbol definition, '
             'correct legend or real source image would not suffice. Inspect the best alternative. '
             'Check that the proposed wording retains conditions and the rejected marks are absent. '
             'Reject convenience as a reason for text.' for key in replacements(plan)}
    if row.get('decision') == 'text':
        tests['reading.subject'] = ('Independently challenge the retired subject illustration. '
            'Inspect the remaining structure, source and words. Restore a picture if a faithful one is available.')
        return tests
    tests.update({'reading.subject':
        'Start from the actual task. Identify the object and the operation on it independently of the author. '
        'Compare a new local illustration with the exact notation and available material separately. '
        'Cover prose. Verify recognition, shared conditions, change and the feature in its actual crop. '
        'A second valid example can perform the same role. Reject text doing the work of a missing picture. '
        'Veto an applied subject dismissed as abstract, an incidental result, or a scope restriction absent from the user request. '
        'Compare suggested media in styles.json with actual placements in audit.json. '
        'Reject a missing essential subject even when every calculation is correct.'})
    return tests
