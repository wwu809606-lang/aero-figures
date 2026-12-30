"""Print one post-disclosure review checklist and an unsigned JSON template. Never write a report."""
import argparse
import json
from pathlib import Path

import content_design as content
import verify_style
import visual_review as visual


def blank(fields):
    return dict.fromkeys(fields.split())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def frozen(job, digest, contrast):
    import blind_read as blind

    blind.verify_if_present(job)
    first = blind.read(job / 'proof' / blind.FIRST)
    second = blind.read(job / 'proof' / blind.SECOND) if contrast else None
    blind.validate(digest, first, second)
    hashes = dict(first_read_sha256=blind.digest(first))
    if contrast:
        hashes['contrast_read_sha256'] = blind.digest(second)
    return blind.record(first), hashes


def science(p, reader, row, spec, fills):
    import result_styles

    def shown(keys):
        return {k: blank('location evidence shown') for k in keys}

    gates = blank('science representation same_task appearance source')
    checks = {k: blank('location evidence passed') for k in spec['tests']}
    for key, entry in checks.items():
        if key.startswith('style_gap.'):
            entry['source'] = None
        if key == 'reading.correspondence':
            entry.update(blank('swap cue consequence'))
    import contributions
    if 'reading.genre' in checks and reader['family']!=contributions.primary(p):
        checks['reading.genre'].update(blank('observed discrepancy safeguard scope_preserved'))
        if contributions.primary(p)=='architecture':
            checks['reading.genre'].update(blank('first_path lost_if_changed'))
    if spec.get('label_source_required'):
        checks['reading.language'].update(blank('label source locator'))
    row.update(blank('reference reason structure_reading limitation verdict issues'),
               scores=[None] * 5, gates=gates, checks=checks)
    row['observations'] = shown(r['key'] for r in p['relations'])
    if fills:
        row['fill_justification'] = None
    if 'subfigures' in p:
        gates.update(blank('lettering subfigures'))
        row.update(blank('selection_check lettering_check'))
        row['subfigures'] = {v['key']: blank('source_check visual_check faithful')
                             for v in p['subfigures'] if v['use']}
        for v in p['subfigures']:
            if v['use'] and v.get('inset_id'):
                row['subfigures'][v['key']].update(blank('inset_id inset_check'))
                if p.get('figure_form',{}).get('panel_choices',{}).get(v['key'],{}).get('depiction',{}).get('basis')=='formal':
                    row['subfigures'][v['key']]['example_check']=None
    selected = p['family'] in content.EXPLANATORY | {'mixed'}
    code = p.get('style', {}).get('code')
    if selected or code in result_styles.STYLES:
        row['style'] = dict(code=code, **blank('location evidence matched'))
    if selected:
        row.update(blank('operation_visible substitution_test'))
    if content.active(p):
        gates['contribution'] = None
    if content.explanatory(p):
        row['exemplars'] = None
    if p['family'] == 'roadmap':
        route = p['roadmap']
        gates.update(blank('purpose hierarchy handoffs endpoint same_genre'))
        row['route_test'] = None
        row['links'] = shown(link['key'] for link in route['links'])
        row['endpoints'] = shown(route['sinks'] if 'sinks' in route else [route['sink']])
        if reader['family'] == 'method':
            row['route_reading'] = blank('purpose handoff endpoint basis study_recovered')
    if selected and code == 'A2':
        h = p['hierarchy']
        gates.update(blank('hierarchy title_logic data_separation monochrome'))
        obs = row['hierarchy'] = blank('comparison grayscale data_trace')
        if h['mode'] == 'open':
            gates.update(blank('object_focus field_role numeric_scope'))
            obs.update(blank('focus field_check numbers'))
        if h.get('previous'):
            obs['previous'] = None
        obs['groups'] = {g['name']: blank('location cue children') for g in h['groups']}


def artwork(job, p, report):
    checks = {k: blank('reference there here evidence gap passed') for k in visual.CHECKS}
    checks['hierarchy'].update(blank(visual.level_fields(job)))
    checks['function'].update(blank(visual.subject_fields(p)))
    for k, field in visual.EXTRA.items():
        checks[k][field] = None
    views = {k: blank(fields + ' passed') for k, fields in visual.view_fields(job, p).items()}
    report.update(blank('reviewer independent blind_to_science verdict issues'), checks=checks, views=views)
    if visual.production(visual.read(job/'proof/packet.json')):
        report['readability']=blank('location test passed')
        report['craft']=blank('grade location feature effect')
    cues=visual.read(job/'proof/layout.json').get('composition')
    if cues is not None:
        report['composition']=visual.composition_template(cues)
        if 'craft' in report:
            report['composition']['inset']['competing']=None
    repairs=visual.repair_keys(job)
    if repairs:
        report['repairs']={k:blank('location evidence passed') for k in repairs}
    report['style_matches'] = {key: dict(original=pair['original'], **blank('there here retained changed gap passed'))
                               for key, pair in verify_style.rows(job).items()}
    report['style_exceptions'] = {key: blank('source here basis risk passed') for key in verify_style.exceptions(job)}


def framework(job, plan, digest, row, checklist):
    current='craft' in row
    first=visual.first_look(visual.read(job/visual.FIRST_FILE),current=current)
    part=row['composition']
    row['checks']['function']['first']=first['first']
    part['first_role']=first['first_role']

    def overlap(answer,xy):
        keys=visual.overlapping_support(visual.hits_at(plan,xy))
        if keys:
            answer['overlap']={k:blank('mark owner reason') for k in sorted(keys)}
            checklist.append('Resolve each requested overlap at its own point by mark, owning view key and visible reason.')

    overlap(part,first['point'])
    if current:
        row['reviewer']=first['reviewer']
        part.update(point=first['point'],incidental=first['incidental'])
        if first['first_role'] in visual.OTHER_ROLES:
            recovery=visual.print_look(visual.read(job/visual.PRINT_FILE),first,plan['width_mm'],digest)
            part['recovery']=dict(recovery,main_view=None)
            if recovery['verified']:
                overlap(part['recovery'],recovery['main_point'])
                checklist.append('Keep both frozen readings. Set first_view to the original crop or null for prose, frames or confusion outside all crops. The enabled main crop in recovery.main_view must contain main_point. Veto any competing support, ambiguous ownership or failure to recover the relationship without help.')
            else:
                checklist.append('Print recovery failed. Return revise with a required issue. Preserve both records.')
    elif first['first_role'] in visual.OTHER_ROLES:
        checklist.append('Legacy packet without a blind print reading. Return revise for an off-target first role.')
    if first['first_role'] in visual.MAIN_ROLES:
        checklist.append('Where main crops exist, name an enabled main view containing the frozen point in first_view. If none contains it, return revise.')
    checklist.insert(1,'Framework. Keep the frozen observation and identify its view. Use layout.json to check the actual marks. Test each division, wording and inset decision separately. Name the most salient picture by view key. Reject prose-dependent paths, mechanical splits and dominant or unreadable support. Trace requested handoffs to inner recipients, inspect crossings, test picture sets by removal and compare each trial PDF at equal width. See visual-review.md. Passing options '+str(visual.COMPOSITION_OPTIONS))


def brief(job, role):
    job = job.resolve()
    packet = job / 'proof/packet.json'
    if role == 'visual':
        require(packet.is_file(), 'Wait for full release before requesting the review brief.')
    digest = content.sha(packet)
    files = content.load(packet)

    def bound(name):
        path = job / name
        require(name in files and path.resolve().is_relative_to(job) and content.sha(path) == files[name],
                'Missing or changed packet evidence: ' + name)
        return files[name]

    marker = job / '.visual-packet'
    contrast = 'proof/contrast.json' in files
    if role == 'visual':
        forbidden = ('concept', 'verdict.json', 'referee.md', 'review-history', 'recheck.json', 'proof/.blind', 'proof/rubric.json',
                     'proof/first-read.json', 'proof/contrast.json', 'proof/contrast-read.json')
        require(marker.is_file() and marker.read_text().strip() == digest
                and not any((job / name).exists() for name in forbidden),
                'Use only the isolated copy from visual_review.py after the visual first look.')
    else:
        require(role == 'science' and not marker.exists() and not (job / 'concept').exists(),
                'Use a clean scientific workspace after blind reading. Keep production records private.')
        reader, hashes = frozen(job, digest, contrast)
    bound('plan.json')
    plan = content.load(job / 'plan.json')
    if role == 'science':
        require(contrast == content.active(plan), 'Incomplete contrast packet.')
    master = plan['id'] + '.pdf'
    row = dict(id=plan['id'], sha256=bound(master))
    paths = ['plan.json', master, 'caption.txt', 'draw.py', *plan['inputs']]
    if plan.get('pptx'):
        bound('editability.json')
        paths.append('editability.json')
        if role == 'visual':
            bound(plan['id'] + '.pptx')
            paths.append(plan['id'] + '.pptx')
    paths.extend(r['file'] for r in plan['references'])
    proofs = ('structure-gray.png structure.png small.png colour.png gray.png layout.json '
              'panel-proof.pdf comparison.pdf styles.json style-comparison.pdf slide.pdf pptx.png pptx-audit.json')
    result = dict(width_mm=plan['width_mm'], issue_fields='severity (required/optional), location, problem, change, retest')
    if role == 'visual':
        require(content.explanatory(plan), 'No independent visual review for this family.')
        for name in ('proof/layout.json', 'proof/styles.json'):
            bound(name)
        row.update(packet_sha256=digest, comparison_sha256=bound('proof/comparison.pdf'),
                   references={r['file']: bound(r['file']) for r in plan['references']})
        artwork(job, plan, row)
        if (job / 'visual-recheck.json').is_file():
            paths.append('visual-recheck.json')
        result.update(template=row, checklist=[
            'Keep the initial unlabelled observation in function.first. Inspect each real-size crop, source and projection.',
            'When requested, record the action visible without prose, the correspondence to its owner, and which meaning requires text. Check the actual crop or challenge a claimed exception. For each text replacement verify the retired marks, trace the risky relation, check identifiers and inspect the exact wording. Reject missing assets or undefined symbols passed off as visual impossibility.',
            'For owner_trace follow the detail back through every visible parent without hue. For level_change identify the new information and distinguish callouts from data arrows.',
            'Compare marks at equal width. Test role swap, handoff, repeated emphasis and tighter spacing.',
            'If requested, trace levels without hue and map all accents across views. For substitution name the linked feature and test the weakest repeat. Veto decorative colour or detached examples.',
            'Hide any output. Test the distinguishing structure against another design with the same ports. Verify formal marks and inspect internal box repetition. Check style pairs and visual repairs only in repairs. Return only visual-review.json per visual-review.md.'])
        if 'craft' in row:
            result['checklist'].append('At print width test readability at the limiting mark. Separately grade craft strong, adequate or weak with a located design feature and its effect. Use required issues for reproducible blockers and optional issues for polish. A grade alone cannot decide release.')
        if 'composition' in row:
            framework(job,plan,digest,row,result['checklist'])
    else:
        for name in ('proof/rubric.json', 'proof/panels.json'):
            bound(name)
        paths.append('proof/first-read.json')
        if contrast:
            bound('proof/contrast.json')
            paths.extend(['proof/contrast.json', 'proof/contrast-read.json'])
        if plan.get('pptx'):
            paths.append(plan['id'] + '.pptx')
            row['pptx_sha256'] = bound(paths[-1])
        if 'recheck.json' in files:
            paths.append('recheck.json')
        proofs += (' rubric.json panels.json audit.json rebuild.json lettering.json '
                   'nesting.json palette.json previous.png')
        row.update(hashes)
        science(plan, reader, row, content.load(job / 'proof/rubric.json'), content.load(job / 'proof/panels.json')['findings'])
        report = dict(reviewer=reader['reviewer'], independent=None, packet_sha256=digest, figures=[row])
        result.update(template=report, checklist=[
            'Read each rubric.json test. Compare frozen readings, actual task, independent sources, print views and originals.',
            'Check every relation, enabled view, repair and rebuild. Record distinct location and evidence per test.',
            'For a framework remove each example. Accept an identifiable object, matched start or visible effect. Veto disconnected galleries. Check that each accent tracks a single distinction and every expansion has a visible owner.',
            'Use acceptance.md score order. Return Chinese referee.md and verdict.json per referee.md and review-cycle.md.'])
        if 'exemplars' in row:
            result['checklist'].append('For each 4 only, key exemplars by one-based index with reference, there, here, feature.')
        if 'route_reading' in row:
            result['checklist'].append('Quote purpose, handoff and endpoint exactly from first-read.json. See roadmap.md.')
    result['paths'] = paths + ['proof/' + name for name in proofs.split() if 'proof/' + name in files]
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job', type=Path)
    parser.add_argument('role', choices=['science', 'visual'])
    args = parser.parse_args()
    try:
        print(json.dumps(brief(args.job, args.role), ensure_ascii=False, separators=(',', ':')))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as err:
        raise SystemExit('BLOCKED: ' + str(err))
