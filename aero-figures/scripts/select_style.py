"""Resolve a brief or an actual figure plan to local reference artwork. Never draws.
Usage: select_style.py --task "机翼扭转与三维涡结构", --plan JOB, or --style wing.twist.
"""
from __future__ import annotations

import argparse
import medium
import panel_layout
import hashlib
import json
import os
import re
import shutil
from content_design import EXPLANATORY
from functools import lru_cache
from pathlib import Path

_LOCAL_LIBRARY = Path.home() / '.local/share/aero-figures/library'
if not _LOCAL_LIBRARY.is_dir():
    _LOCAL_LIBRARY = Path.home() / 'Desktop/fig-skill'

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / 'references/style-index.json'
CARD_DIR = INDEX.parent / 'style-cards'
LOCAL = _LOCAL_LIBRARY / '论文子图素材库/分用途子图与整图'
ART = ('Design a wordless explanation first. Invoke ImageGen for original local artwork now or '
       'select an appropriate source-backed visual. Preserve live labels. A suggested tool is not '
       'a completed illustration. See references/subject-view.md. No coded illustrations.')
RULE = ART + ' Keep quantitative marks tied to project data and layout to frames, labels and connectors.'
NO_RESULTS = re.compile(r'技术路线|研究路线|路线图|road[ -]?map|'
                        r'(?:不要?|不得|禁止|无|别)(?:展示|显示|放|出现|含|画|给出)?(?:任何|具体|实验|数值|仿真|性能|真实|计算|的)*结果|'
                        r'无数据|没有数据|(?:without|no|do not show|omit|exclude) (?:any |experimental |numerical )*(?:results?|outcomes?|data)\b', re.I)
DESIGN = re.compile(r'四阶段|four.stage|方法图|架构图|原理图|(?:method|architecture|mechanism) diagram', re.I)
SCHEMATIC = re.compile(r'示意|说明性|插图|schematic|illustration|illustrative', re.I)
URBAN = re.compile(r'城区|城市|建筑|楼群|楼宇|高楼|街区|\b(?:urban|buildings?|cityscape|city)\b', re.I)


def read(p):
    return Path(p).read_text(encoding='utf8')


def load(p):
    return json.loads(read(p))


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def canonical(doi):
    value=re.split(r'[?#]',doi.casefold().strip().split('doi.org/')[-1].removeprefix('doi:').strip())[0].rstrip('/')
    if value.startswith('10.48550/arxiv.'): value=re.sub(r'v[0-9]+$','',value)
    return value


def aliases(row):
    names={canonical(row['doi'])}
    for m in re.finditer(r'arxiv\.org/(?:pdf|abs)/([0-9]{4}\.[0-9]{4,5})',row['source'],re.I):
        names.add('10.48550/arxiv.'+m[1])
    return names


def require(condition, message):
    if not condition:
        raise ValueError(message)


def norm(s):
    return re.sub(r'[\s‐‑–—_-]+', ' ', str(s).lower()).strip()


@lru_cache(maxsize=8192)
def _expression(term):
    q = norm(term)
    if not q:
        return False
    left = r'(?<![a-z0-9])' if q[0].isascii() and q[0].isalnum() else ''
    right = r'(?![a-z0-9])' if q[-1].isascii() and q[-1].isalnum() else ''
    return re.compile(left + re.escape(q) + right)


def contains(s, term):
    return bool(term.strip() and _expression(term).search(s))


def catalogue():
    src = load(INDEX)['sources']
    cards = {}
    for file in sorted(CARD_DIR.glob('*.json')):
        for c in load(file):
            name = c['id']
            require(name not in cards and c['family'] == file.stem, 'Conflicting card ' + name)
            cards[name] = c
    components = {row['library_id']: row for row in load(ROOT / 'assets/journal.json') if row.get('library_id')}
    require({k for k, v in src.items() if v['ready']} == set(components), 'Unsynchronised journal registry')
    return src, cards, components


def original(src, key):
    """Resolve the original preview only after applying task exclusions."""
    path = ROOT / src[key]['file']
    require(path == ROOT/'assets/styles'/(key+'.png') and digest(path) == src[key]['preview'],
            'Changed reference preview ' + key)
    return path


def deny_set(config, src):
    ban = config.get('exclude_doi', [])
    require(isinstance(ban, list) and all(isinstance(v, str) and re.fullmatch(r'10\.\d{4,9}/\S+', canonical(v)) for v in ban),
            'Use a list of complete publication DOIs in exclude_doi')
    require(not config.get('blind') or ban, 'Supply the held-out DOI before style lookup')
    if not ban:return set()
    denied={canonical(t) for t in ban}
    names={k:aliases(v) for k,v in src.items()}
    # Exclude every connected edition, even when an alias is discovered later in the index.
    while True:
        size=len(denied)
        for editions in names.values():
            if editions&denied:denied.update(editions)
        if len(denied)==size:return {k for k,v in names.items() if v&denied}


# Explicit object descriptions and deployed use cases take priority over broad subject tags.
TERMS = {
    'wing.oblique': ['crm', '三维机翼', '三维翼', '3d wing', 'finite wing', 'swept wing', '后掠翼', '有限翼', '机翼斜视'],
    'airfoil.control_points':['控制点参数化翼型','翼型参数化','翼型控制点','cst samples','cst airfoil','airfoil parameterization'],
    'mesh.wall':['wall layers','近壁加密','near-body mesh','near-wall refinement'],
    'optimization.pso':['swarm update','particle swarm','粒子群'],
    'experiment.probe':['五孔探针','探针布置','压力传感器','压力探头'],
    'experiment.piv':['piv','粒子图像测速'],
    'agent.planning':['agent planner','规划智能体','智能体规划'],
    'agent.feedback':['agent feedback','review feedback'],
    'wing.twist': ['扭转', '展向截面', 'wing twist', 'twisted wing'],
    'wing.ffd': ['ffd', '自由形变', '自由变形', '机翼参数化'],
    'airfoil.outline': ['翼型轮廓', '翼型外形', 'airfoil outline'],
    'sensor.surface': ['mirrored loads', 'wing load sensing', '压力测点', '翼面测点', '传感器布置', '机翼测点', '测压点', 'pressure taps', '翼面传感器', 'same-station markers', 'sensing sites', 'sensor layout'],
    'mesh.domain_detail': ['网格与放大', '全域和局部网格', '网格局部', '网格细节'],
    'field.vortices': ['翼尖涡', '三维涡', 'q 准则', 'q 判据'],
    'network.mlp': ['mlp', '全连接', '黑实心节点', '实心节点', 'dense network', 'fully connected'],
    'network.field_reconstruction': ['气流重构', '流场重构', '流场重建', '风场重构', 'flow reconstruction', 'field reconstruction', 'state reconstruction'],
    'network.cnn': ['cnn', 'convolution kernel', 'convolutional kernel', 'convolutional layer', '卷积核', '卷积网络', '卷积神经网络', 'u-net', 'unet'],
    'network.attention': ['transformer', 'cross attention', 'self attention', '注意力', 'qkv'],
    'network.operator': ['fno', 'deeponet', 'neural operator', 'fourier neural operator'],
    'agent.team': ['多智能体', 'multi-agent', 'multiagent', 'co-scientist', '团队分工'],
    'agent.tools': ['coscientist', '工具调用', '调用工具', 'tool use', 'tool calls', 'tool calling'],
    'agent.review': ['智能体审核', '元评审', '智能体评审', 'meta-review', '人工复核'],
    'agent.memory': ['智能体记忆', '记忆读写', '记忆更新', 'skill 调用', '技能调用'],
    'agent.log': ['实验记录', '运行记录', '实验日志', 'past runs', 'experiment history'],
    'agent.database': ['记忆库', '知识库', 'case memory'],
    'optimization.pareto': ['帕累托', 'pareto'],
    'plot.lines': ['折线图', '多条折线', '多条曲线', '升力曲线', 'line plot', 'line chart'],
    'plot.scatter': ['散点图', 'scatter plot'], 'plot.convergence': ['收敛曲线', '收敛历史'],
    'plot.box': ['箱形图', '箱线图', 'boxplot'], 'plot.uncertainty': ['误差棒', '不确定性'],
    'flight.attitude': ['滚转', '俯仰角', '偏航', '姿态角', 'euler angles'],
    'experiment.tunnel': ['风洞装置', '风洞示意', 'wind tunnel layout','tunnel section','wind tunnel setup','风洞试验段'],
    'experiment.validation': ['实验对比', '实验验证', '试验对比', '仿真与实验', 'cfd validation'],
    'layout.research_route': ['四阶段', 'four-stage', '分框路线'],
    'layout.method': ['无结果技术路线', '无结果的技术路线', '不展示结果', '不含结果', '不展示实验结果'],
    'layout.experiment_loop': ['实验反馈闭环', '实验回传', '自动实验闭环', '闭环实验', '实验闭环', 'closed-loop experiment'],
    'layout.inverse_design': ['逆向设计', 'inverse design'],
    'layout.field_curve': ['云图与曲线', '云图和曲线'],
    'layout.wing': ['机翼四视图', '四图几何定义'],
}
# Generic labels only suggest a card when the operation is not more specific.
GENERIC = {
    'airfoil.outline': ['翼型', '翼剖面', 'airfoil', 'airfoils', 'aerofoil', 'naca'],
    'wing.oblique': ['机翼', '半翼', '全翼', 'wing', 'wings', 'wingtip'],
    'aircraft.oblique': ['固定翼', '飞机', '无人机', '整机', 'fixed wing', 'aircraft', 'uav'],
    'mesh.domain_detail': ['网格', 'mesh', 'meshes', 'meshing', 'grid refinement'],
    'network.mlp': ['网络示意','神经网络', 'neural network', 'neural networks', '前馈网络'],
    'agent.tools': ['智能体', 'agent', 'research agent', 'ai agent'],
    'plot.lines': ['折线', '曲线', 'curves', 'curve'],
    'experiment.tunnel': ['风洞', 'wind tunnel'],
}
DEFAULTS = {
    'airfoil':'airfoil.outline', 'wing':'wing.oblique', 'aircraft':'aircraft.oblique',
    'sensor':'sensor.surface', 'agent':'agent.tools', 'network':'network.mlp',
    'mesh':'mesh.domain_detail', 'domain':'mesh.domain', 'curve':'plot.lines',
    'line':'plot.lines', 'plot':'plot.lines', 'validation':'experiment.validation',
    'uncertainty':'plot.uncertainty', 'trajectory':'flight.trajectory',
    'polar':'plot.lines', 'control':'layout.control',
}
FAMILY_LAYOUT = {'roadmap':'layout.method', 'architecture':'layout.hierarchy'}
SPECIAL = {
    'network.mlp': [(r'vertical|bottom to top|竖向|纵向|自下而上|4[ ,→]+4[ ,→]+4[ ,→]+1','R-D2')],
    'agent.team': [(r'debug|调试','R-E7')],
    'agent.tools': [(r'技能选择|选择技能|select skill|skill selection','R-P3'),
                    (r'(?:检索文档|检索出的文档|retrieved document)(?!.*(?:调用|返回|请求|call|return))','R-P10'),
                    (r'文档|说明书|api|ot 2|documentation|manual','M-S2'),
                    (r'chemcrow|推理循环','R-E1')],
    'agent.review': [(r'模型打分|智能体判分|模型判分|model judg|llm (?:as )?(?:a )?judge','J-07K'),(r'human|人工|真人','N-team-pheno')],
    'layout.experiment_loop': [(r'robin|团队|假设|hypothes','N-team-robin')],
    'wing.ffd': [(r'crm|ffd|控制点','N-geo-cage')],
    'network.cnn': [(r'u net|unet','J-06H')],
    'network.operator': [(r'fno|fourier|傅里叶','N-deep-sfo')],
    'field.pressure':[(r'(?:翼面|曲面|三维机翼|表面|surface|3d wing).*?(?:压力|静压|压强|pressure|cp)|(?:pressure|cp).*?surface','J-05A')],
    'aircraft.side':[(r'客机|民航|passenger|airliner','J-03F')],
    'aircraft.planform':[(r'喷气|jet|航向符号','J-03D')],
    'agent.communication':[(r'交互网络|交互状态|五节点|interaction state','J-07J')],
    'field.vorticity': [(r'跨声速|transonic','J-05D')],
    'experiment.piv': [(r'wind tunnel|风洞|bos|纹影','J-11D')],
    'agent.log': [(r'写入|记录动作|write to log','R-P9')],
    'layout.callout': [(r'liseagle|翼腕|翼根机构','N-craft-lije')],
    'layout.slices': [(r'力元|force element','N-flow-forces')],
    'plot.uncertainty': [(r'standard deviation|标准差','N-stat-conv')],
}
TERMS.update({
    'field.velocity':['velocity map','velocity magnitude','speed contours','速度分布云图'],
    'field.pressure':['表面压力','表面静压','翼面压力','压力云图','表面压强','翼面 cp','压力场','static pressure map','pressure contour'],
    'network.deep':['深层 mlp','深层全连接网络'],
    'network.mlp':TERMS['network.mlp']+['图神经网络','gnn','graph neural network'],
    'plot.uncertainty':TERMS['plot.uncertainty']+['error bars','standard deviation','标准差误差棒','confidence intervals'],
    'plot.lines':TERMS['plot.lines']+['line plots','multi-series lines','lift versus angle of attack','升力系数随攻角','升力系数随迎角'],
    'plot.history':['时间历程','时序曲线','time histories','time-series plot'],
    'agent.tools':TERMS['agent.tools']+['技能选择','选择技能','检索文档','retrieved document','skill selection'],
    'agent.review':TERMS['agent.review']+['模型判分','模型打分','智能体判分','independent recalculation','独立复算'],
    'agent.communication':['交互网络','交互状态','五节点交互'],
    'field.vortices':TERMS['field.vortices']+['Q 等值面','Q isosurface','Q-criterion','λ₂ isosurface','lambda2 isosurface'],
    'layout.research_route':TERMS['layout.research_route']+['R2 技术路线图','R2 roadmap'],
})
# Prefer role-local constraints to attributes of other objects in a compound brief.
TOPIC={
    'airfoil':r'airfoil|aerofoil|翼型|翼剖面|naca|rae\s*\d',
    'wing':r'wing|crm|机翼|半翼|翼面|翼尖|扭转|ffd',
    'aircraft':r'aircraft|airplane|uav|飞机|固定翼|整机|无人机|客机',
    'network':r'神经网络|网络用|全连接|节点|网络换|network|mlp|cnn|fno|fourier|operator|gru|卷积|编码器|重构|神经算子|注意力|r d[12]|n dense',
    'agent':r'智能体|工具|规划器|记忆|判分|文档|日志|技能|独立复算|回传实测|返回实验数据|测量|recalcul|recomput|instrument|measurements|agent|llm|tool|log|model judg|skill',
    'field':r'云图|等值|涡量|压力|速度|pressure|contour|field|vort|velocity',
    'mesh':r'网格|mesh|计算域|domain',
    'plot':r'曲线|时程|图表|误差棒|散点|标准差|折线|curve|time history|error bar|plot',
    'layout':r'整体|整图|整页|架构|版式|流程|闭环|路线|阶段|layout|stage|workflow|roadmap',
}
TRANSFER=r'风格|模仿|照着|仿照|按原图|换成|那套画法|用我们|按我们|我们自己的|imitate|restyle|style of|styling|our own|match .*style'
DIRECT=r'直接插|原样|直接用|直接放|复用|直接引用|insert|reuse|unchanged'
GEOMETRY=r'naca\s*\d|rae\s*\d|(?:^|\W)(?:s|e|ls|sc|nlf)\s*\d{3,}|坐标|精确|实测|测量|我的翼型|我们的翼型|项目翼型|自己的翼型|coordinates|measured|measurements?\b|cad\b|our airfoil|my airfoil|project geometry'
SURFACE=r'(?:翼面|曲面|三维机翼|表面|surface|3d wing).*?(?:压力|静压|压强|pressure|cp)|(?:pressure|cp).*?surface'


def positive(text):
    s=panel_layout.subject(text)
    s=re.sub(r'你(?:会|将|要|打算|准备)?(?:怎么|怎样|如何)(?:来)?(?:调用|使用)工具|\bhow (?:will|would|do) you (?:use|call) (?:the )?tools?\b',' ',s,flags=re.I)
    s=re.sub(r'(?:没有|缺少|暂无|未提供|无可用)(?:匹配的?|真实的?)?(?:流场|涡量场?|云图|时程|快照)(?:文件|数据|记录)?',' ',s)
    s=re.sub(r'(?:无扭转|不扭转|untwisted|without twist)', ' straight ',s,flags=re.I)
    s=re.sub(r'(?:不要|不含|无需|禁止|别画|不画|排除|不展示|不需要|不放|不带|去掉|\bwithout\b|\bexclude\b|\bdo not (?:use|show|draw)\b)[^，。；,;!\n]*', ' ',s,flags=re.I)
    s=re.sub(r'(?:然后|最后|再|请)?(?:组织|进行|做|安排|让)?(?:多智能体)?独立(?:审核|审稿|复核)(?!流程|节点|模块|环节)', ' ',s)
    return s


def focus(text,name):
    s=norm(positive(text))
    pattern=TOPIC.get(name.split('.')[0])
    if not pattern:return s
    # A measured wing and a schematic network can share a clause without sharing a medium.
    if SCHEMATIC.search(s) and re.search(GEOMETRY,s):
        s=re.sub(r'以及|[与和、]|\b(?:and|with)\b','，',s)
    chunks=re.split(r'[,，。;；!\n]|\b(?:with a|and a|and an)\b',s)
    qualifiers={'network':r'竖向|横向|横排|竖排|自上而下|自下而上|水平|实心|空心|vertical|horizontal|solid nodes|open nodes',
                'airfoil':GEOMETRY,'wing':GEOMETRY,'aircraft':GEOMETRY,
                'agent':r'复算|复现|实验数据|回传|判分|instrument|measurements'}
    related=[]
    for chunk in chunks:
        if re.search(pattern,chunk):related.append(chunk)
        elif related and not any(re.search(p,chunk) for p in TOPIC.values()) and re.search(qualifiers.get(name.split('.')[0],r'(?!)'),chunk):
            related.append(chunk)
    if not related:return s
    result=' '.join(related)
    if not re.search(DIRECT,result) and re.search(TRANSFER,s) and not re.search(DIRECT,s):
        result+=' imitate'
    if name.startswith('network.') and re.search(r'横向|水平|horizontal',result):
        result=re.sub(r'(?:整图|整页|整体)(?:采用)?(?:纵向|竖向|竖排)|\bvertical (?:four|three) stage\b','',result)
    return result


def explicit_mentions(cards,src,text):
    """Resolve literal role IDs and original IDs only when the pair is real."""
    pins={}
    s=positive(text)
    for name in cards:
        m=re.search(r'(?<![a-z0-9_.])'+re.escape(name)+r'(?![a-z0-9_])(?:@([a-z0-9_-]+))?',s,re.I)
        if m:
            origin=m[1]
            if origin:
                origin=next((k for k in src if k.lower()==origin.lower()),origin)
                explicit_list([dict(id=name,original=origin)],cards)
            pins[name]=origin
    for k in src:
        if not re.search(r'(?<![a-z0-9_@-])'+re.escape(k)+r'(?![a-z0-9_-])',s,re.I):continue
        linked=[c for c in cards.values() if k in c['primary']+c['alternates'] and c['status']!='gap']
        if not linked:continue
        priority=next((c for c in linked if c['id'] in pins),None) or next((c for c in linked if k in c['primary']),linked[0])
        role=priority['id']
        require(not pins.get(role) or pins[role]==k,'Choose separate views for different sources of '+role)
        pins[role]=k
    return pins


# A form does not determine a physical variable. An unknown subject has no invented default.
def infer(cards, text, tags=(), *, page=False, family='', has_views=False):
    s = norm(positive(text))
    s = re.sub(r'(?<![a-z])fixed wing(?:s)?(?![a-z])', 'aircraft', s)
    specific = {}
    for name, c in cards.items():
        hits = [x for x in [*c['terms'], *TERMS.get(name, []), name] if contains(s,x)]
        if hits:
            specific[name] = max(hits, key=len)
    if re.search(r'(?:飞机|无人机|整机|客机|固定翼)(?:的)?(?:俯视|顶视|平面图)',s):
        specific['aircraft.planform']='aircraft plan view'
    if re.search(r'(?:飞机|无人机|整机|客机|固定翼).{0,14}侧视',s):
        specific['aircraft.side']='aircraft side'
    if re.search(r'(?:机翼|半翼|全翼|有限翼)(?:的)?(?:俯视|顶视|平面图|平面形)',s):
        specific['wing.planform']='wing planform'
    if re.search(r'cross section of (?:the |a )?wing|(?:机翼|半翼)(?:的)?(?:剖面|横截面)',s):
        specific['airfoil.outline']='airfoil'
    if re.search(r'翼型.{0,3}ffd|airfoil ffd|ffd airfoil',s):
        specific['airfoil.control_points']='airfoil control points'
        if not re.search(r'机翼|wing',s):specific.pop('wing.ffd',None)
    if re.search(r'(?:云图|流场).{0,12}(?:曲线|时程)|(?:field|contour).{0,25}(?:time history|curve)',s):
        specific['layout.field_curve']='field and curve'
    if 'plot.lines' in specific and re.search('lift versus angle|升力系数随',s):
        specific.pop('airfoil.incidence',None)
    if re.search(r'(^|[，, ])(?:画|只画|展示|用)?网络(?:$|[，, ])',s):
        specific.setdefault('network.mlp','generic network')
    if 'agent.planning' in specific and re.search(r'llm|大模型|语言模型',s) and not re.search(r'世界模型|world model|内部推演',s):
        specific.pop('agent.planning')
        specific.setdefault('agent.tools','LLM planner')
    if re.search(r'naca\s*[\d-]+', s) and not any(k.startswith('airfoil.') for k in specific):
        specific['airfoil.outline'] = 'NACA'
    if re.search(r'智能体|\bagents?\b|\bllm\b',s):
        for hint,name in [('审核|评审|reviewer|critique|agent authority','agent.review'),
                          (r'记忆|\bmemory\b','agent.memory'),(r'\bplanning\b','agent.planning')]:
            if re.search(hint,s) and not (name=='agent.memory' and 'agent.database' in specific):
                specific.setdefault(name,name)
        if specific.get('agent.research') in ('科研智能体','科学智能体','research agent','scientific agent') and len([k for k in specific if k.startswith('agent.')]) > 1:
            specific.pop('agent.research')
    if 'sensor.surface' in specific and re.search(r'mirrored loads|opposite wings|两侧机翼|镜像测点|左右翼',s):
        specific.setdefault('aircraft.planform','bilateral sampling')
    if 'network.field_reconstruction' in specific and re.search(r'神经网络训练|\bneural network training\b',s):
        specific.setdefault('network.mlp','neural network training')
    # Longer exact phrases outrank embedded matches, e.g. convergence vs a generic line.
    for key, hit in list(specific.items()):
        if any(key != other and len(norm(hit)) < len(norm(term)) and norm(hit) in norm(term)
               and cards[key]['family'] == cards[other]['family']
               for other, term in specific.items()):
            specific.pop(key)
    for key, words in GENERIC.items():
        if any(k.split('.')[0] == key.split('.')[0] for k in specific):
            continue
        match = next((w for w in words if contains(s,w)),None)
        if match:
            specific[key] = match
    for tag in tags:
        val = DEFAULTS.get(tag)
        if val and not any(k.split('.')[0] == val.split('.')[0] for k in specific):
            specific[val] = tag
    if 'aircraft.planform' in specific and 'sensor.surface' in specific and not re.search('oblique|斜视|半翼',s):
        specific.pop('wing.oblique',None)
    if (('sensor.surface' in specific and re.search(r'左右机翼|左右翼|对称测点|same station markers',s))
            or ('airfoil.outline' in specific and re.search('cross section|横截面|机翼的?剖面',s))):
        specific.pop('wing.oblique',None)
        if 'sensor.surface' in specific:specific.pop('aircraft.oblique',None)
    if 'wing.oblique' in specific and any(k in specific for k in ('wing.twist','wing.ffd','wing.planform','wing.wingbox','wing.dihedral')) and not re.search('crm|斜视|实体|oblique',s):
        specific.pop('wing.oblique')
    # Generic network language alone cannot establish a dense implementation.
    if ('network.mlp' in specific and re.search(r'architecture|framework|架构|框架',s)
            and not re.search(r'mlp|dense|fully connected|全连接|前馈|feedforward',s)):
        specific.pop('network.mlp')
    if 'network.mlp' in specific and any(k.startswith('network.') and k!='network.mlp' for k in specific) and not re.search(r'mlp|全连接|dense|fully connected|神经网络训练|neural network training',s):
        specific.pop('network.mlp')
    if re.search(r'(?:ordinary|standard|regular) mlp|与全连接|和全连接',s):specific['network.mlp']='distinct dense comparison'
    if re.search(r'agent|智能体|llm',s) and re.search('工具调用|tool calls|调用工具',s):specific.setdefault('agent.tools','tool call')
    if 'agent.team' in specific and re.search('架构|architecture|分工',s):
        specific.setdefault('layout.agents','team architecture')
    if 'layout.research_route' in specific and re.search('四阶段|four stage|jfm|编号分框|阶段分框|layout.research route|r2',s):
        specific.pop('layout.method',None)
    if 'layout.research_route' in specific and not re.search('四阶段|four stage|jfm|编号分框|阶段分框|layout.research route|r2',s):
        specific.pop('layout.research_route')
        specific.setdefault('layout.method','design route')
    if 'layout.method' not in specific and 'layout.research_route' not in specific:
        if family == 'roadmap' or re.search(r'技术路线|研究路线|roadmap',s):
            specific['layout.method'] = 'roadmap'
    # Conditions index the records. Preserve a separate geometry only when it is requested.
    history=re.search(r'时程|时间历程|时序曲线|随时间|(?:lift|drag|load|force|pressure|response|time) (?:time )?(?:history|histories|trace|traces|series)|time series',s)
    snapshots=re.search(r'快照|场图|关键帧|标记时刻|对应时刻|[0-9一二三四五六七八九十]帧|snapshots?|frames?',s)
    if history or (snapshots and re.search(r'升力曲线|载荷曲线|阻力曲线|lift curve|load curve|force curve',s)):
        specific['plot.history']='response time history'
        if not re.search(r'另画|另加|另外|separate (?:line|curve)|polar|极曲线',s):
            specific.pop('plot.lines',None)
    if re.search(r'涡量(?:场|云图|图|快照|分布)|vorticity (?:fields?|snapshots?|maps?|contours?)',s) and not re.search(r'三维涡|3d vort|iso.?surface',s):
        specific.setdefault('field.vorticity','vorticity field')
    if (history or snapshots or re.search(r'云图|流场|流线|分布曲线|响应曲线|contours?|flow fields?',s)) and not re.search(r'攻角定义|定义攻角|迎角定义|来流方向|来流示意|攻角示意|标注攻角|几何定义|姿态示意|incidence diagram|define (?:the )?angle|show incidence',s):
        specific.pop('airfoil.incidence',None)
    if page and has_views:
        specific = {k:v for k,v in specific.items() if cards[k]['mode']=='layout'}
    if page and family in FAMILY_LAYOUT and not any(cards[k]['mode']=='layout' for k in specific):
        specific[FAMILY_LAYOUT[family]] = family
    if re.search(r'ecdf|累积分布|经验分布函数|cumulative error distribution',s):
        specific.pop('plot.lines',None)
        specific.pop('plot.box',None)
    if re.search(r'网格收敛|grid convergence|mesh convergence',s):
        specific.pop('plot.convergence',None)
        if not re.search('网格展示|网格示意|mesh view|网格图',s):specific.pop('mesh.domain_detail',None)
    return sorted(specific, key=lambda k: (-len(norm(specific[k])), cards[k]['index']))


def explicit_list(items, cards):
    require(isinstance(items,list) and items, 'Use a non-empty list of card IDs or {id, original}')
    names={}
    for item in items:
        spec = {'id':item} if isinstance(item,str) else item
        require(isinstance(spec,dict) and 'id' in spec and set(spec) <= {'id','original'}, 'Invalid explicit style')
        name = spec['id']
        require(name in cards and name not in names, 'Unknown or duplicate style '+str(name))
        source = spec.get('original')
        require(not source or source in cards[name]['primary']+cards[name]['alternates'], 'Source outside role '+name)
        names[name]=source
    return names


def view_use(plan, view):
    """Read the intended medium even before assets have been staged. Plan lock validates them."""
    key=view['key']
    item=plan.get('figure_form',{}).get('panel_choices',{}).get(key,{})
    basis=item.get('depiction',{}).get('basis')
    tools={a.get('tool') for a in plan.get('illustrations',[]) if a.get('view')==key}
    if basis=='formal':return 'formal'
    if basis=='relation' or (not basis and item.get('kind')=='criterion' and item.get('supported_by')):
        return 'layout'
    if basis in ('direct','derived'):
        if tools:return 'needs-evidence'
        try:
            medium.check_evidence(plan,view,item)
        except ValueError:
            return 'needs-evidence'
        return 'data'
    if basis=='schematic' or tools:
        return next(iter(tools)) if len(tools)==1 and tools<=medium.TOOLS else 'schematic'
    if basis:return 'needs-evidence'
    return None


def select(c, view, text, src, assets, denied, pin=None, *, no_results=False, use=None):
    """The card chooses a reference. Only the panel's purpose can enable its data helper."""
    name=c['id']
    words=focus(text,name)
    no_results=no_results or use in medium.TOOLS or use=='schematic' or (not use and bool(SCHEMATIC.search(words)))
    b=_match(c,view,words,src,assets,denied,pin,no_results=no_results)
    geom=c.get('template',{}).get('module')=='geometry_views'
    if use is None:
        if c['mode']=='layout' and ('template' not in c or no_results):
            use='layout'
        elif b['mode']=='design' or (no_results and name.startswith('mesh.')):
            use='layout'
        elif not no_results and (c['mode']=='data' or name.startswith(('mesh.','layout.')) or
                                 name in ('experiment.piv','flight.trajectory')):
            use='data'
        elif geom and re.search(GEOMETRY,words) and not SCHEMATIC.search(words):
            use='needs-evidence'
        else:
            use='schematic'
    if use=='data' and b['mode']=='design':
        use='layout'
    if re.search(r'kernel|equivarian|weight sharing|卷积核|等变|权重共享',words,re.I) and name=='network.cnn':
        b['detail_check']='Verify the local mathematical rule from project sources. A generic network overview cannot establish this detail.'
    if use=='schematic':
        use='journal' if b.get('candidate') else 'ImageGen'
    if use!='journal':
        b.pop('candidate',None)
    if use in medium.TOOLS:
        b['mode']='component' if use=='journal' else 'transfer'
    elif use=='formal':
        b['mode']='layout'
        b['scope']='Exact scientific notation. Transfer visual organization only. Verify symbols and topology from the project.'
    elif use=='layout' and b['mode']!='design':
        if c['mode']!='layout':
            b['scope']='Layout only. Keep labels, frames and connections. Separate any depicted subject or measured layer.'
        b['mode']='layout'
    elif use=='needs-evidence':
        b['requires']='Bind an independent project source, quantity and locator. Calibrate measured geometry.'
    elif use=='data' and 'template' in c and not b.get('requires') and b['mode']!='design' and b['status']!='excluded':
        b['template']=c['template']
    if use in ('data','needs-evidence') and b['mode']=='component':
        b['mode']='geometry' if geom else 'data'
    b['medium']=use
    return b


def _match(c, view, words, src, assets, denied, pin=None, *, no_results=False):
    name=c['id']
    pref=c['primary']+c['alternates']
    require(not pin or pin in pref,'Source outside role '+name)
    require(not pin or pin not in denied,'Explicit source excluded by blind protocol')

    def missing(why,status='gap'):
        return dict(id=name,view=view,status=status,original=None,preview=None,mode=c['mode'],instruction=why)

    if c['status']=='gap':
        require(not pin, 'No approved primary source for '+name)
        r=missing('Use project evidence or find a fresh source. No default original.')
        r['related_only']=[k for k in pref if k not in denied]
        if not denied:r.update(check=c['check'],avoid=c['avoid'])
        return r

    if name in ('agent.review','agent.tools') and re.search('独立复算|independent recalcul|独立复现|independent recomput',words) and not (name=='agent.tools' and re.search('调用工具|工具调用|tool call',words)):
        return missing('Verify separate execution and authority from the project record. No approved independent rerun exemplar.')
    if name=='agent.tools' and re.search(r'返回实验数据|回传实测|回传测量|回传实验数据|仪器读数|返回测量|return(?:s|ed)? (?:actual )?(?:measurements|experiment(?:al)? data)',words):
        return missing('Find a source for actual measurement return. Interface documentation cannot prove an instrument run.')
    if name=='agent.planning' and re.search('llm|大模型|语言模型',words) and not re.search('世界模型|world model|内部推演', words):
        return missing('Choose a language planner with documented interfaces. No simulated rollout is established.')
    if name=='airfoil.outline' and re.search('纯轮廓|无字|unlabelled|outline only',words):
        pref=['R-A1']
    if name=='network.mlp':
        if re.search(r'图神经|\bgnn\b|graph neural',words):
            return missing('Require the real graph and neighbourhood operator. No compatible dense-network substitute.')
        vertical=re.search(r'vertical|bottom to top|竖向|纵向|自下而上|竖排|空心|open nodes',words)
        horizontal=re.search(r'horizontal|横向|横排|实心|solid (?:black )?(?:nodes|discs)',words)
        if (vertical and horizontal) or re.search('自上而下|从上往下|top down|top to bottom',words):
            return missing('Find a matching network direction and node style. The reviewed orientations do not fit.')
        if vertical:pref=['R-D2']
        elif horizontal:pref=['N-dense-chem']
    if name=='network.field_reconstruction' and re.search(r'sparse|sensor|稀疏|测点|传感器',words):
        pref=['K-892']
    if name=='field.pressure':
        if re.search(SURFACE,words):pref=['J-05A']
        elif re.search(r'二维|平面|2d|切面|流体|slice|流场|fluid|plane',words):pref=['J-05G']
    if name=='layout.research_route' and re.search(r'\bjfm\b|四阶段|four stage|\br2\b',words):
        pref=['K-358']
    if name=='network.operator' and re.search(r'branch net|trunk net|deeponet|dimon',words):
        pref=['J-06D']
    if c.get('specialist') in pref and name!='agent.tools':
        pref=[c['specialist'],*pref]
    for expr,key in SPECIAL.get(name,[]):
        if re.search(expr,words) and key in pref:
            pref=[key]
            break
    if pin:
        if pin not in pref:
            return missing('Explicit original conflicts with the orientation or scientific operation. Verify the requested source.')
        pref=[pin]
    allowed=[k for k in dict.fromkeys(pref) if k not in denied]
    if not allowed:
        return missing('Find an independent, non-excluded original for this role.','excluded')
    key=allowed[0]
    z=src[key]
    if len(c['primary']+c['alternates'])>1:
        info=c['by_original'][key]
    else:info=c
    result=dict(id=name,view=view,status='selected',mode=c['mode'],original=key,
                preview='proof/style-sources/'+key+'.png',sha256=z['preview'],
                cite=f"{z['authors']} {z['year']} / {z['journal']} / Fig. {z['fig']} / {z['version']} p.{z['page']} / https://doi.org/{z['doi']}",
                source=z['source'],limit=z['limit'],check=info['check'],keep=info['keep'],
                replace=info['replace'],avoid=info['avoid'],alternatives=allowed[1:])
    if key=='J-05A':
        result['requires']='Depth-resolved solver surface export with wall topology and verified Cp. No planar template.'
    if key==c.get('specialist') and key not in c['primary']:
        result['preference']='Selected for this specific use by the later specialist comparison. Check the original against the requested role.'
    if no_results:
        result['scope']='Design only. Omit outcomes, performance, result curves and recovered fields.'
        if c['mode']=='data' or name in ('experiment.piv','flight.trajectory','layout.slices','layout.field_curve','layout.conditions'):
            result.pop('requires',None)
            result.update(mode='design',keep=['Use only the input definition, observation location or comparison design.'],
                          replace=['Use actual study inputs, operation and planned test. Show no outcome.'],
                          avoid=['Do not include observed values, solution plots, ranks or result-shaped placeholders.'],
                          check='Locate the actual study input and the operation. Confirm no measured or solved result appears, even as a thumbnail.')
    if key in assets and not assets[key].get('legacy_only'):
        a=assets[key]
        result['candidate']={'key':a['key'],'why':a['role'],'print_width':a['print_width'],
                             'condition':'Check the exact depiction, lettering, topology, width, permission and credit before any placement.'}
    if result['mode']=='component' and not result.get('candidate'):
        result['mode']='transfer'
    if name.startswith(('wing.','airfoil.','aircraft.')) and re.search(GEOMETRY,words):
        result['mode']='geometry'
        result.pop('candidate',None)
    exact_model=name.startswith('network.') and re.search(r'\d+\s*(?:→|×|x|,| )\s*\d+|hidden layers|隐藏层|实际拓扑|actual graph',words)
    if exact_model or (re.search(TRANSFER,words) and not re.search(DIRECT,words)):
        if result['mode']=='component':result['mode']='transfer'
        result.pop('candidate',None)
    return result


def resolve(plan, *, registry=None, request='', styles=None):
    """Pure, deterministic selection. Nothing enters a figure automatically as project evidence."""
    src,cards,assets=registry or catalogue()
    cfg=plan.get('style_library',{})
    require(isinstance(cfg,dict) and set(cfg) <= {'blind','exclude_doi','views','brief'}, 'Unknown style_library option')
    cfg=dict(cfg)
    if plan.get('blind'):
        cfg['blind']=True
    if plan.get('exclude_doi'):
        cfg['exclude_doi']=[*cfg.get('exclude_doi',[]), *plan['exclude_doi']]
    denied=deny_set(cfg,src)
    views=[v for v in plan.get('subfigures',[]) if v.get('use')]
    names=['page']+[v['key'] for v in views]
    require(len(set(names))==len(names), 'Reserve page for whole-figure style')
    overrides=cfg.get('views',{})
    require(isinstance(overrides,dict) and set(overrides)<=set(names),'Choose an enabled view key or page')
    family=plan.get('family','')
    if family=='mixed':
        family=plan.get('style',{}).get('primary','')
    brief='，'.join(w for w in (request,cfg.get('brief',''),str(plan.get('roadmap',{}).get('brief',''))) if w)
    text='，'.join([brief,str(plan.get('question','')),str(plan.get('layout',''))]).strip('，')
    # An explicit per-view pair may use two different originals for the same role.
    assigned={}
    for items in overrides.values():
        if isinstance(items,list):
            for card,key in explicit_list(items,cards).items():
                if key:assigned.setdefault(card,set()).add(key)
    shared={n:values for n,values in assigned.items() if len(values)>1}
    unresolved=brief
    for role,keys in shared.items():
        for source in keys:
            unresolved=re.sub(r'(?<![a-z0-9_-])(?:'+re.escape(role)+'@)?'+re.escape(source)+r'(?![a-z0-9_-])',' ',unresolved,flags=re.I)
    mentions=explicit_mentions(cards,src,unresolved)
    inferred=infer(cards,brief) if brief and (views or overrides or styles) else []
    require(not (set(mentions.values())&denied), 'Explicit source excluded by blind protocol')
    page_styles=styles or overrides.get('page',[])
    pinned=set(explicit_list(page_styles,cards)) if isinstance(page_styles,list) and page_styles else set()
    design=DESIGN.search(text) or {'layout.method','layout.research_route'} & (pinned | set(mentions))
    embargo=family=='roadmap' or bool(NO_RESULTS.search(text))
    no_results=embargo or family in EXPLANATORY or (not (views and family in medium.DATA) and bool(design))
    # One optional recommendation. No per-cell cards or approval gates.
    evidence=' '.join([text, *(str(v.get(k,'')) for v in views for k in ('question','operation','encoding','kind','quantity'))])
    layout=panel_layout.choose(plan,positive(evidence),family,no_results or bool(DESIGN.search(evidence) or NO_RESULTS.search(evidence)),denied,cfg)
    bindings=[]
    unmatched=[]
    if (not views and not styles and not overrides and re.search(r'architecture|framework|架构|框架',norm(positive(text)))
            and re.search(r'neural network|神经网络',norm(positive(text)))
            and not any(k.startswith('network.') for k in infer(cards,text))):
        unmatched.append(dict(view='page',id='network.unspecified',
            reason='Identify the actual model structure from the project. Search its local operations before choosing an exemplar.'))
    # Keep ordered panels separate when a brief explicitly names the two directions.
    directions=re.split(r'[,，。;；]',brief)
    numbered=[x for x in directions if re.search(r'第[一二三四五六七八九十1-9]+[个幅张]|网络[一二三四五六七八九1-9]',x)
              and re.search(TOPIC['network'],norm(x))]
    net_views=[v['key'] for v in views if 'network.mlp' in str(overrides.get(v['key'],'')) or
               re.search(TOPIC['network'],norm(' '.join(v.get(k,'') for k in ('operation','encoding','question') if isinstance(v.get(k),str))))]
    local_network=dict(zip(net_views,numbered)) if len(numbered)==len(net_views)>1 else {}
    for scope in [{'key':'page','standards':plan.get('standards',[])},*views]:
        key=scope['key']
        page=key=='page'
        words=text if page else '，'.join(str(scope.get(a,'')) for a in (
            'question','encoding','operation','role','quantity','mapping'))
        use=view_use(plan,scope) if not page else None
        # A verified measurement can accompany an explanation unless results are expressly out of scope.
        design_only=embargo or bool(NO_RESULTS.search(words)) or (no_results and use!='data')
        urban=bool((not page or not views) and URBAN.search(positive(words)))
        def exception(reason, **more):
            row=dict(view=key,reason=reason,**more)
            if use:row['medium']='ImageGen' if use=='schematic' else use
            elif urban or SCHEMATIC.search(positive(words)):row['medium']='ImageGen'
            unmatched.append(row)
        tags=list(scope.get('standards',[]))
        tags.append(family if page and not views else scope.get('kind',''))
        explicit=styles if page and styles else overrides.get(key)
        if isinstance(explicit,dict) and set(explicit)=={'outside_library'}:
            why=explicit['outside_library']
            require(isinstance(why,str) and why.strip(),'Explain the mismatch to the library')
            exception(why)
            continue
        if explicit is not None:
            chosen=explicit_list(explicit,cards)
        else:
            matches=infer(cards,words,tags,page=page,family=family if page else '',has_views=bool(views))
            if no_results and scope.get('kind')=='algorithm' and 'plot.uncertainty' in matches:
                # A numerical term in an algorithm description is not evidence of a visible error bar.
                if not re.search(r'plot|chart|interval|error bar|uncertainty band|误差棒|区间|图表|折线',words,re.I):
                    matches.remove('plot.uncertainty')
            chosen={name:None for name in matches}
            if not page:
                # A generic local noun can inherit a single specific operation from the brief.
                for fallback in list(chosen):
                    if fallback not in GENERIC or fallback in inferred:continue
                    group=fallback.split('.')[0]
                    specific=[role for role in dict.fromkeys([*mentions,*inferred])
                              if role.split('.')[0]==group and cards[role]['mode']!='layout']
                    strong=any(contains(norm(words),w) for w in TERMS.get(fallback,[]) if w not in GENERIC[fallback])
                    if fallback=='wing.oblique' and not re.search('斜视|oblique|crm',norm(words)):
                        strong=False
                    if len(specific)==1 and not strong:
                        del chosen[fallback]
                        chosen[specific[0]]=None
            for role,origin in mentions.items():
                if (page and (not views or cards[role]['mode']=='layout')) or role in chosen:
                    if role.startswith('layout.') and role in ('layout.research_route','layout.method'):
                        for k in ('layout.method','layout.research_route'):chosen.pop(k,None)
                    if origin and role in ('network.mlp','network.deep','network.local'):
                        chosen={k:v for k,v in chosen.items() if not (k.startswith('network.') and k!=role and k not in mentions)}
                    chosen[role]=origin
        reason='No specific match. Inspect project evidence and the staged same-task papers.'
        if re.search(r'ecdf|累积分布|经验分布函数|cumulative error distribution',words,re.I):
            reason='Use actual sample denominators and a cumulative distribution. Check the filtered result-style registry for S03.'
        elif re.search(r'网格收敛|grid convergence|mesh convergence',words,re.I):
            reason='Use the mesh-verification series at fixed controls. An optimization history does not establish grid convergence.'
        elif re.search(r'流场云图|cfd contour|flow field',words,re.I):
            reason='Recover the physical variable, sign, section and common scale from project evidence before choosing a field template.'
        quantitative=not no_results and (scope.get('kind') in medium.DATA or
            any(cards[k]['mode']=='data' or k.startswith('mesh.') for k in chosen) or
            (layout or {}).get('pattern') in ('station-profile','field-matrix','event-fields','history-candidates'))
        if urban and use not in ('data','layout','needs-evidence') and (not quantitative or use or SCHEMATIC.search(words)):
            exception('Find a compatible urban scene original and inspect its caption before use.',id='urban.scene')
        elif not chosen:
            exception(reason)
        for name,pin in chosen.items():
            origin=mentions.get(name)
            require(not (origin and pin and origin!=pin),'Conflicting source pin for '+name)
            pin=pin or origin
            task=words
            if not page and brief:
                local_brief=local_network.get(key,brief) if name.startswith('network.') else brief
                if name in shared and pin:
                    other=shared[name]-{pin}
                    local_brief='，'.join(x for x in re.split(r'[,，;；。]',local_brief) if not any(k.lower() in x.lower() for k in other))
                    if re.search(TRANSFER,brief,re.I) and not re.search(DIRECT,brief,re.I):
                        local_brief+=' imitate'
                context=focus(local_brief,name)
                relevant=name in inferred or name in mentions
                family_hint=TOPIC.get(name.split('.')[0])
                if relevant or (family_hint and re.search(family_hint,context)) or re.search(TRANSFER,context):
                    task=context+'，'+words
            purpose=use
            if not use and quantitative and name.startswith(('wing.','airfoil.','aircraft.','sensor.')):
                # A wing mentioned in a field or mesh is normally a boundary, not a separate illustration.
                if not SCHEMATIC.search(focus(task,name)):purpose='needs-evidence'
            b=select(cards[name],key,task,src,assets,denied,pin,no_results=design_only,use=purpose)
            b['selection']='explicit' if explicit is not None or name in mentions else 'automatic'
            bindings.append(b)
    if views or overrides or styles:
        got={b['id'] for b in bindings}
        for topic in dict.fromkeys([*mentions,*inferred]):
            if topic in got:continue
            unmatched.append(dict(view='page',id='requested.'+topic,
                                  reason='Brief mentions '+topic+' without a matching active view. Locate the mark or justify omission.'))
    result={}
    if layout:
        if layout['pattern']=='study-comparison':
            page=next((b for b in bindings if b['view']=='page' and b.get('mode')=='layout' and b.get('original')),None)
            if page:layout['example']=page['original']
        if layout['pattern']=='engineering-handoff' and not layout.get('example'):
            unmatched.append(dict(view='page',id='project.rerun',reason='Check the CFD rerun and handoff in project records. No direct exemplar.'))
        result['composition']=layout
    result.update(schema=1,rule=RULE,bindings=bindings,unmatched=unmatched)
    for code,pattern in (('S03',r'ecdf|累积分布|经验分布函数|cumulative error distribution'),
                          ('E04',r'测站.*(?:压力|压强)|station.*pressure|pressure.*station')):
        if not no_results and re.search(pattern,' '.join([text,*[str(v.get('question','')) for v in views]]),re.I):
            info=load(INDEX.parent/'result-styles.json')[code]
            excluded={canonical(t) for t in cfg.get('exclude_doi',[])}
            for denied_key in denied:excluded.update(aliases(src[denied_key]))
            if not aliases(info)&excluded:
                result.setdefault('result_guides',[]).append(dict(code=code,guide='references/results.md',check=info['check']))
    return result


def show_choices(result,src,short):
    for b in result['bindings']:
        if b.get('preview'):
            b['preview']=str(original(src,b['original']))
        if short:
            for field in ['source','keep','replace','avoid','limit','sha256','check','alternatives','scope']:
                b.pop(field,None)
    return result


def local_pdf(src,key,folder=None):
    """Find the original clip by content, never by subject name alone."""
    d=src[key]
    candidates=[]
    if folder:
        candidates.append(Path(folder).expanduser())
    if os.getenv('AERO_FIGURE_LIBRARY'):
        candidates.append(Path(os.environ['AERO_FIGURE_LIBRARY']).expanduser())
    candidates.append(LOCAL)
    for home in candidates:
        for path in [home/'原图'/(key+'.pdf'),home/(key+'.pdf')]:
            if path.is_file():
                require(digest(path)==d['sha'],'Wrong source PDF hash for '+key)
                return path
    return None


def copy_once(src,dst):
    require(not dst.is_symlink() and (not dst.exists() or (dst.is_file() and digest(dst)==digest(src))),
            'Existing path is not the selected file: '+str(dst))
    if not dst.exists():
        shutil.copyfile(src,dst)


def stage_reference(job,entry,src,library=None):
    """Stage an exact local PDF for the existing workflow without granting placement rights."""
    k=entry.get('original')
    require(k in src and entry.get('status')=='selected','Need an available original')
    file=local_pdf(src,k,library)
    require(file is not None,'Original PDF unavailable. Use the linked paper/version. No PNG substitution.')
    folder=job/'references'
    require(not folder.is_symlink(),'Use a native references folder')
    folder.mkdir(parents=True,exist_ok=True)
    copy_once(file,folder/(k+'.pdf'))
    return dict(file='references/'+k+'.pdf',cite=entry['cite'],page=1,
                short_cite=src[k]['authors']+' / Fig. '+src[k]['fig'],
                match=' '.join(entry['keep']),difference=' '.join(entry['replace']))


DEPENDENCIES = {
    'geometry_views': ['panel_art', 'wing_geometry', 'aero_style'],
    'field_views': ['panel_art', 'mesh_edges', 'result_data', 'wing_geometry', 'aero_style'],
    'plot_styles': ['aero_style'],
}


def stage_templates(job,bindings):
    """Copy reproducible helpers. Never import rendering libraries here or invent inputs."""
    found={r['id']:r['template'] for r in bindings if r.get('medium')=='data' and r.get('template')}
    require(found,'No quantitative template. Use --plan for calibrated geometry. '+ART)
    names=set()
    for t in found.values():
        m=t['module']
        names.update([m,*DEPENDENCIES[m]])
    folder=job/'inputs'
    require(not folder.is_symlink(),'Use a native inputs folder')
    folder.mkdir(parents=True,exist_ok=True)
    files=['inputs/'+m+'.py' for m in sorted(names)]
    for rel in files:
        copy_once(ROOT/'scripts'/Path(rel).name,job/rel)
    return dict(inputs=files,templates=found)


def medium_hint(binding):
    return 'journal? '+binding['candidate']['key'] if binding.get('candidate') else binding['medium']


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--plan',type=Path,help='Read a plan.json or its job folder, without changing it')
    ap.add_argument('--task','--brief',default='')
    ap.add_argument('--style',action='append',help='Select a card or card@original, repeat for several views in a brief')
    ap.add_argument('--list',action='store_true',help='List the role IDs')
    ap.add_argument('--compact',action='store_true')
    ap.add_argument('--start',action='store_true',help='Read media, matching roles, gaps and page structure once.')
    ap.add_argument('--blind',action='store_true')
    ap.add_argument('--exclude-doi','--exclude',action='append',default=[])
    stage=ap.add_mutually_exclusive_group()
    stage.add_argument('--stage-template',type=Path,metavar='JOB',help='Stage quantitative helpers only. Measured geometry requires --plan.')
    stage.add_argument('--stage-reference',type=Path,metavar='JOB',help='Copy exact original PDF for one explicit card and print plan reference')
    ap.add_argument('--library',type=Path,help='Optional version of the private original library')
    ap.add_argument('--search',metavar='TEXT',help='Find source by exact key, title, subject, or DOI')
    args=ap.parse_args()
    reg=catalogue();src,cards,assets=reg
    p=load(args.plan/'plan.json' if args.plan.is_dir() else args.plan) if args.plan else {}
    if args.list:
        require(not (args.blind or args.exclude_doi or args.plan),'Use a filtered task lookup for blind work')
        for c in cards.values():
            print(c['family'],c['id'],c['role'],medium_hint(select(c,'page','',src,assets,set())),c['status'],sep=' | ')
        return
    config=p.setdefault('style_library',{})
    if args.exclude_doi:
        config['exclude_doi']=[*config.get('exclude_doi',[]),*args.exclude_doi]
    if args.blind:
        config['blind']=True
    if args.search:
        require(not args.plan,'Use --search or --plan separately')
        excluded=deny_set(config,src)
        answer=[]
        q=norm(args.search)
        for key,z in src.items():
            if key in excluded:continue
            if any(q in norm(v) for v in (key,z['title'],z['subject'],z['doi'],z['authors'])):
                answer.append(dict(id=key,subject=z['subject'],doi=z['doi'],figure=z['fig'],
                                   reference=str(original(src,key)),component=assets.get(key,{}).get('key'),
                                   limit=z['limit']))
        print(json.dumps(answer,ensure_ascii=False,indent=2))
        return
    explicit=[]
    for token in args.style or []:
        name,_,key=token.partition('@')
        explicit.append({'id':name,'original':key or None})
    require(args.task or args.plan or explicit,'Supply --task, --plan, --style, --search or --list')
    require(not (args.plan and (args.task or explicit)),'Keep per-view plan choices in style_library.views')
    result=resolve(p,registry=reg,request=args.task,styles=explicit or None)
    if args.start:
        require(not (args.stage_template or args.stage_reference),'Use --start only for a lookup')
        layout=result.get('composition')
        if layout and layout.get('example') in src:
            layout['original']=str(original(src,layout['example']))
        if layout and layout.get('pattern')=='event-fields':
            import result_styles
            layout['original']=next(result_styles.lookup('C06'))['local_pdf']
            require(layout['original'],'Changed C06 paper page')
        # Preserve every requested role and gap. Full instructions remain in the regular lookup.
        roles=[[b['view'],b['id'],b.get('original'),b['status']] for b in result['bindings']]
        gaps=[dict(view=b['view'],id=b['id'],reason=b['instruction']) for b in result['bindings'] if b.get('instruction') and not b.get('original')]
        media=[medium_hint(b) for b in result['bindings']]
        art=any(b.get('medium') in medium.TOOLS for b in result['bindings']+result['unmatched'])
        result=dict(media=media,roles=roles,**({'art':ART} if art else {}),composition=layout,unmatched=result['unmatched']+gaps,
                    **{k:result[k] for k in ('result_guides',) if k in result})
    elif args.stage_template:        result=stage_templates(args.stage_template,result['bindings'])
    elif args.stage_reference:
        require(len(explicit)==1,'For exact PDF staging supply one explicit --style')
        result=stage_reference(args.stage_reference,result['bindings'][0],src,args.library)
    else:
        show_choices(result,src,args.compact)
    print(json.dumps(result,indent=None if args.start else 2,ensure_ascii=False))


if __name__=='__main__':
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit(str(exc))
