"""Print a family form as a JSON plan fragment. Blind trials receive an empty schema."""
import argparse
import json
from pathlib import Path
import re
import sys

FORMS=Path(__file__).resolve().parents[1]/'references/figure-forms.json'
def load():
    return json.loads(FORMS.read_text(encoding='utf8'))

def template(family, *, blind=False, exclude_doi=()):
    """Withhold all examples under any exclusion, including mixed-source observations."""
    protected = blind or bool(exclude_doi)
    if protected:
        if not isinstance(exclude_doi, (list, tuple)) or not exclude_doi:
            raise ValueError('Supply the held-out DOI with --exclude-doi for a blind form.')
        for doi in exclude_doi:
            if not isinstance(doi, str) or not re.fullmatch(
                    r'(?:(?:https?://)?(?:dx\.)?doi\.org/|doi:\s*)?10\.\d{4,9}/\S+', doi.strip(), re.I):
                raise ValueError('Use a complete publication DOI for each --exclude-doi.')
    form=load()[family]
    return dict(family=family,reference='' if protected else form['papers'],
                observed_information='' if protected else form['information'],
                observed_style='' if protected else form['style'],project={k:'' for k in form['fields']},
                visual_choices='',omissions='',evidence=[])

def validate(plan,require,need):
    form=plan.get('figure_form')
    family=plan['family']
    cfg = plan.get('style_library') or {}
    protected = plan.get('blind') or (isinstance(cfg,dict) and (cfg.get('blind') or cfg.get('exclude_doi')))
    flags = ' --blind --exclude-doi DOI' if protected else ''
    need(isinstance(form,dict),'Fill figure_form first with scripts/figure_form.py '+family+flags)
    need(form.get('family')==family,'Match the form to the primary family')
    require(form,'reference observed_information observed_style visual_choices omissions')
    need(isinstance(form.get('project'),dict),'Fill the project fields')
    require(form['project'],' '.join(load()[family]['fields']))
    need(isinstance(form.get('evidence'),list) and form['evidence'] and set(form['evidence'])<=set(plan['inputs']),'Bind the form to actual inputs')
    if family=='roadmap':
        excluded={'plot','field','response_surface','statistics','curve','polar','trajectory'}
        for view in plan.get('subfigures',[]):
            if view.get('use'):
                need(view['kind'] not in excluded,'Move result views out of the roadmap. Show design, apparatus or operation.')
                need(view.get('purpose') in {'design','setup','operation','criterion'},'Assign each roadmap view its design purpose')
        need(not plan.get('result_views'),'Keep measured and solved results in a separate figure')
def main(argv=None):
    forms=load()
    parser=argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('family', choices=tuple(forms))
    parser.add_argument('--blind', action='store_true', help='Omit all examples. Requires --exclude-doi.')
    parser.add_argument('--exclude-doi', action='append', default=[], metavar='DOI',
                        help='Repeat for each held-out version. Implies a blank form.')
    args=parser.parse_args(argv)
    k=args.family
    protected=args.blind or bool(args.exclude_doi)
    try:
        output={'figure_form':template(k, blind=protected, exclude_doi=args.exclude_doi)}
    except ValueError as exc:
        parser.error(str(exc))
    if not protected:
        print(forms[k]['omit'],file=sys.stderr)
    import content_design
    if k in content_design.EXPLANATORY:
        output['content']={'claim':'','rival':'','shared':'','limit':'','focus':{
            'replace_with_view_key':{'evidence':{'file':'','locator':'','excerpt':''},'instead':'','change':''}}}
        import contributions
        if contributions.applies({'family':k}):
            output['content']['contributions']=[dict.fromkeys('subject source locator alternative decision reason view precedent'.split(),'')]
        if not protected:
            print('Choose the decisive view using scientific-content.md before planning.',file=sys.stderr)
    print(json.dumps(output,indent=2,ensure_ascii=False))

if __name__=='__main__':
    main()
