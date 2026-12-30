"""Read an existing master. Locate labels for a human source check, without rendering."""
import argparse
import json
import re
from pathlib import Path

import fitz

# Retrieval cues only. A heading, leader or neighbouring mark may supply the context.
CUES = (
    (r'(?:choice|selection|decision|model use|agent decision)', 'Which alternatives and which joint outputs? Who decides?'),
    (r'(?:nearest|closest|reference|trial|control)', 'Which object or reference population does this name?'),
    (r'(?:single|final|blind) test', 'One specimen, one evaluation or an access restriction?'),
    (r'(?:\w+ )?scales?|(?:within|outside) (?:range|radius|limits?)', 'Which variable, scale or bound? Check the reference set.'),
    (r'(?:.* )?lift[- ]to[- ]drag', 'Is this a ratio, a ranking criterion or two quantities?'),
    (r'(?:.* )?\b(?:matched|verified|validated|measured|optimal|unseen|independent)\b.*',
     'What evidence and scope justify the modifier?'),
)


def prompts(text):
    return [why for rx, why in CUES if re.fullmatch(rx, text.strip(), re.I)]


def locate(page, views):
    w, h = page.rect.width, page.rect.height
    lines = []
    for block in page.get_text('dict', flags=0)['blocks']:
        for line in block.get('lines', []):
            text = ' '.join(''.join(s['text'] for s in line['spans']).split())
            if not text:
                continue
            rect = fitz.Rect(line['bbox']) * page.rotation_matrix
            x, y = (rect.x0+rect.x1)/(2*w), (rect.y0+rect.y1)/(2*h)
            in_views = [key for key, (a,b,c,d) in views.items() if a<=x<=c and b<=y<=d]
            lines.append(dict(text=text, views=in_views, bbox_pt=[round(t,2) for t in rect]))
    return lines


def candidates(lines):
    # Preserve raw lines even if a possible wrapped phrase is detected.
    wrapped = set()
    for i, top in enumerate(lines):
        if i in wrapped:
            continue
        text = top['text']
        if not any(c.isalpha() for c in text):
            continue
        x,y,u,v = top['bbox_pt']
        height = v-y
        for j, bottom in enumerate(lines):
            a,b,c,d = bottom['bbox_pt']
            if not (0.65*height < b-y < 1.65*height and abs(d-b-height)<0.25*height):
                continue
            if min(abs(a-x),abs(a+c-x-u)/2) > 0.45*height:
                continue
            if top['views']!=bottom['views'] or not bottom['text'][:1].islower():
                continue
            phrase = text+' '+bottom['text']
            if prompts(phrase):
                yield dict(lines=[i,j], text=phrase, inspect=prompts(phrase))
                wrapped.add(j)
                break
        else:
            if prompts(text):
                yield dict(lines=[i], text=text, inspect=prompts(text))


def report(pdf, plan):
    views = {s['key']:s['crop'] for s in plan.get('subfigures', []) if s.get('use') and s.get('crop')}
    pages = []
    with fitz.open(pdf) as doc:
        for page in doc:
            lines = locate(page, views)
            pages.append(dict(page=page.number+1, lines=lines, cues=list(candidates(lines))))
    return dict(note='Zero-based line indices. View overlaps and wraps are tentative. Check actual marks, including outlined text. Cues are neither failures nor a complete list.', pages=pages)


def check(answer, audit, plan, need, require):
    require(answer, 'label source locator')
    provenance={it[k] for it in plan.get('illustrations',[]) for k in ('source','prompt','file') if k in it}
    need(answer['source'] in plan['inputs'] and answer['source'] not in provenance, 'Cite a staged project input for the actual label')
    labels = {item['text'] for page in audit['pages'] for group in ('lines','cues') for item in page[group]}
    need(answer['label'] in labels, 'Quote one displayed label or its exact PDF line from label_report')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job', type=Path)
    root = parser.parse_args().job
    plan = json.loads((root/'plan.json').read_text(encoding='utf8'))
    print(json.dumps(report(root/(plan['id']+'.pdf'),plan), ensure_ascii=False, indent=2))
