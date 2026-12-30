"""Apply subject-specific defaults inside larger figures, independently of the page family."""
import json
import re
from pathlib import Path

# Aliases are prompts for inspection. They cannot establish which quantities were plotted.
RULES = {
 'agent': (r'\bagents?\b|\bllms?\b|\bskill(?:s|spec)?\b|tool (?:use|call|dispatch)|智能体|工具调用|技能选择|科研助手',
    'Check the actual planner, access to state or memory, selected tool, executed computation, returned artifact and who checks it. '
    'Verify one invocation against the materials. Distinguish evidence, decision authority and an independent review from a self-check. '
    'A chip, gear, robot or static flow icon alone cannot demonstrate agency or independent validation.'),
 'airfoil': (r'air[ -]?foils?|aero[ -]?foils?|naca\s*\d{4,5}|翼型|翼剖面',
    'Use a true-aspect section, nose left, thin outline and common chord. Register sections before comparing shapes. '
    'Verify leading/trailing edges, reference line, sign and angle or thickness. Preserve real scale changes, orientation or a justified 3-D view.'),
 'wing': (r'wing\b|wings\b|wingtip|spanwise|wingspan|half[ -]span|机翼|半翼|翼展|翼梢',
    'Use planform for span stations, registered local chords for twist and rear view for bank. Verify observer, side, span extent and mirrored location.'),
 'sensor': (r'sensor|pressure tap|sampling site|measuring point|virtual (site|point)|测点|传感|探头',
    'Locate sites in one frame. Verify a pair, axis or time order and what is actually observed. Distinguish point, difference, history and unavailable field.'),
 'network': (r'neural|autoencoder|perceptron|convolution|transformer|\b(?:mlp|cnn|gnn|lstm|rnn|unet|u-net|attention)\b|神经网络|卷积|自编码',
    'Follow an actual input through the defining transform to the output. Check feature maps versus dense units, shared versus separate layers, supervision and inference. Reject fictitious connectivity.'),
 'mesh': (r'\bmesh(es)?\b|\bmesh\b|grid (?:lines?|cells?|refinement)|computational domain|网格|计算域',
    'Locate the domain, body and decisive detail at consistent orientation. Verify actual face connectivity or explicitly schematic extent. Check decimation and any inset. Do not infer convergence from density.'),
 'field': (r'contour|colou?r ?map|flow field|vorticity (?:map|field)|pressure field|velocity field|云图|等值|流场图|涡量场',
    'Verify one mapped quantity, slice, case, unit, colour limits, body mask and sign. Match viewport and scale for direct comparisons. No invented or inferred map.'),
 'curve': (r'\bcurves?\b|line (?:plot|chart)|time (?:trace|series|history)|coefficient histories|(?:pressure|velocity) profiles?|solver iteration|prescribed (?:position )?commands?|折线|曲线|时程|迭代历程|收敛史|时间序列|剖面分布',
    'For an embedded or stand-alone curve, check the line panel at print size. For discrete points or bars check that no spurious interpolation is implied. Trace a datum, extremum or prescribed vertex and a possible gap. Inspect axes, variables, line/marker roles, nearby labels and greyscale. Distinguish input laws, measurements and computed responses.'),
 'polar': (r'\bpolars?\b|pressure distribution|lift (?:slope|curve)|hysteresis|极曲线|压力分布|升力线斜率|滞回',
    'Verify held conditions, coefficient conventions, angle or chord order and sweep branches. Locate the same point in the linked curve or section.'),
 'validation': (r'parity|predicted (?:vs|versus)|reference measurements|experimental reference|measured and computed|symbols for the experiment|validation data|predicted and measured|residual plot|验证数据|预测与实测|残差图',
    'Compare like quantities at matching conditions. Check a held-out observation, agreement line or signed discrepancy. Identify missing coverage.'),
 'uncertainty': (r'confidence (?:band|interval)|error bars?|quartile|box ?plot|distribution of errors|violin plot|interquartile|within-field change|paired conditions|置信|四分位|误差棒|箱线',
    'Locate one independent unit. Verify the estimator, interval definition, denominator and actual paired observations or dependence. Do not present repetition as extra independent samples.'),
 'optimization': (r'pareto|swarm|objective space|feasible region|optimis(?:er|ation)|optimiz(?:er|ation)|粒子群|可行域|优化',
    'Locate a proposal, constraint or front. Separate candidate, surrogate estimate, checked design and selected outcome. Omit apparent winners in study designs.'),
 'control': (r'feedback|closed.loop|actuator|controller|decision rule|控制器|致动|反馈|决策规则',
    'Trace available observation to choice, actuator or command. Verify threshold, actual sign and time. Distinguish reference and response. Draw feedback only when real.'),
 'study': (r'held.out|frozen model|training target|paired test|data split|matched (?:pairs?|control|case)|留出|配对|训练目标|冻结模型',
    'Trace the source, change and controlled condition separately. In fitted workflows distinguish training labels, features, frozen parameters and evaluation. In paired designs try swapping the matched unit without changing the treatment.'),
}
KINDS={'agent':'agent','airfoil':'airfoil','wing':'wing','network':'network','mesh':'mesh','domain':'mesh',
       'field':'field','polar':'polar','curve':'curve','line':'curve','trajectory':'curve','validation':'validation',
       'uncertainty':'uncertainty','control':'control','sensor':'sensor','optimization':'optimization'}
def roles(p):
    groups={}
    def add(k,which):
        if k not in RULES: raise ValueError('Unknown panel standard '+str(k))
        groups.setdefault(k,[])
        if which not in groups[k]:groups[k].append(which)
    def inspect(v,which,fields):
        tags=v.get('standards',[])
        if not isinstance(tags,list) or any(not isinstance(s,str) for s in tags):
            raise ValueError('Use a list of subject standards on '+which)
        for k in tags:add(k,which)
        desc=' '.join(str(v.get(f,'')) for f in fields)
        for k,(pattern,_) in RULES.items():
            if re.search(pattern,desc,re.I):add(k,which)
    inspect(p,'page',['question','layout'])
    primary=p.get('style',{}).get('primary') if p.get('family')=='mixed' else p.get('family')
    if primary in ('field','mesh'):add(primary,'page')
    if primary=='statistics':add('uncertainty','page')
    if primary=='plot':add('curve','page')
    for v in p.get('subfigures',[]):
        if not v.get('use'):continue
        key=v['key']
        if v.get('kind') in KINDS:add(KINDS[v['kind']],key)
        if v.get('kind') in ('polar','plot'):add('curve',key)
        inspect(v,key,['question','encoding','operation','role','quantity','mapping'])
    return groups

def questions(p):
    result={}
    for k,views in roles(p).items():
        result['panel.'+k]='Inspect '+', '.join(views)+'. '+RULES[k][1]+' Check the visible role, including other relevant crops. If a term only names an upstream source, explain the actual depiction. A justified different view is valid.'
    return result

def distinct(checks):
    seen=set()
    for k,v in checks.items():
        if not k.startswith('panel.'):continue
        actual=re.sub(r'[\s\W_]+','',v.get('evidence','')).lower()
        if not actual or actual in seen or actual in ('ok','none','na','notapplicable','不适用','通过','无'):
            raise ValueError('Provide distinct visible evidence or a specific scope explanation for '+k)
        seen.add(actual)

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan',type=Path)
    arg=ap.parse_args().plan
    p=json.loads((arg/'plan.json' if arg.is_dir() else arg).read_text(encoding='utf-8'))
    print(json.dumps(questions(p),indent=2,ensure_ascii=False))
