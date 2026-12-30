"""Run after analyze.py. No network access required."""
from pathlib import Path
from urllib.parse import quote
from html import escape as e
from collections import defaultdict
import csv, numpy as np
from analyze import save
here=Path(__file__).resolve().parent
def load(name):
    with (here/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
rows=load('measurements.csv')
G=load('groups.csv')
byid={int(r['id']):r for r in rows}
def refs(ids):
    s=[]
    for i in ids:
        r=byid[i]
        s.append(f"""<span><a href="../../期刊配图参考库/{quote(r['path'])}" target="_blank" title="{e(r['source'])}">{r['journal']} · Fig. {r['fig']} <small>#{i}</small></a> <a title="原文页 · {r['source']}" target="_blank" href="{e(r['sourceurl'])}">↗</a></span>""")
    return ' '.join(s)
def table(head,data):
    return '<div><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in data)+'</tbody></table></div>'
def stats(group):
    return table(['图型或期刊','图 / 论文','彩色 % · 按图','彩色 % · 按论文 [Q1, Q3]','宽 / 高','近白 %'],[[r['category'].split(' / ')[-1],r['n_fig']+' / '+r['n_doi'],f"{float(r['color36_figure_median']):.1f}",'%.1f [%.1f, %.1f]'%tuple(float(r[f'color36_paper_q{q}']) for q in (50,25,75)),f"{float(r['aspect_paper_q50']):.2f}",f"{float(r['white_paper_q50']):.1f}"] for r in group])
pairs=[];comp=[]
papers=defaultdict(lambda:defaultdict(list))
for r in rows:papers[r['doi']][r['kind'][:2]].append(r)
for a,b in [('算法','几何'),('流场','曲线'),('曲线','几何'),('算法','曲线')]:
    d=[]
    for doi,grp in papers.items():
        if not (a in grp and b in grp):continue
        rec=dict(doi=doi,A=a,B=b,nA=len(grp[a]),nB=len(grp[b]))
        for k in ['color24','color36','color48','aspect']:
            for lab,sub in zip('AB',[a,b]):rec[lab+'_'+k]=round(float(np.median([float(x[k]) for x in grp[sub]])),6)
            rec['diff_'+k]=round(rec['A_'+k]-rec['B_'+k],6)
        pairs.append(rec);d.append(rec)
    v=np.array([r['diff_color36'] for r in d]);w=np.array([r['diff_aspect'] for r in d])
    comp.append([a+' − '+b,len(v),f'{sum(v>0)} / {sum(v==0)} / {sum(v<0)}','%+.2f [%+.2f, %+.2f]'%tuple(np.percentile(v,[50,25,75])),' / '.join('%+.2f'%np.median([r[f'diff_color{k}'] for r in d]) for k in (24,48)),f'{np.median(w):+.2f}'])
save('paired.csv',pairs)
pairtable=table(['A − B','论文','彩色多 / 平 / 少','差中位 [Q1, Q3]','阈值 24 / 48','宽高比差'],comp)
examples=[
('角度的起点在哪里',[222,955,287],'后掠翼旁单列截面，迎角弧从弦线基准指向来流方向。多站位彩色坐标系挤在翼面时，先把一个局部系移至外侧。','先画几何和基准，再加角弧与箭头。核对整翼或半翼、弦线和来流的方向、角的正号。用手遮住颜色后，是否还能复述角的定义？'),
('只改变一项物理条件',[350,351,645],'前两幅保留左侧扰动、翼型和局部速度三角形的位置，第二幅增加流向分量。激波示意让蓝色物体保持相近形态，波形变化容易分辨。','并排对照共用视角、原点、范围和物体尺寸。若条件导致真实几何改变，保留尺寸差别并标明尺度。'),
('局部动作如何改变整体运动',[1221,1277,1278,1280],'翼型前缘的局部着色指出执行器。昆虫机器人将同一视图拆成三个转动动作，再用姿态序列与时程联系飞行过程，单一时刻另解力的作用。','一层只解释一种运动。转轴、转向、位置与时刻逐个对应。需要照片才能支持的观测另引原文，示意图只能陈述已知构造。'),
('从测量位置读到响应',[525,1254,1259,1289],'绿色平面嵌入灰色装置，机体上的标记对应时程，关节放大解释局部响应，压力孔布局连到测量装置。','在测点旁写通道编号，同一编号复用到响应图。放大框连接到真实区域，局部坐标与单位写全。结构示意不能代替校准证据。'),
('轨迹、状态和类别分开编码',[1256,1267,1285,1300],'三维航迹沿路径变色，策略对比另列。生物与机械系统按测量条件排列，列间色标含义不同。风矢量密集时会淹没轨迹。','连续量带单位和色标，类别另用符号。不同变量不得共享色条。矢量抽稀时固定采样准则，保留轨迹转折和关键区域。'),
('反馈应回到哪个节点',[314,889,886,887],'信号沿主线穿过求和点，扰动从侧面接入。智能体与环境间动作、状态和奖励分路。粗略闭环可另画一幅，解释应力、求解器和更新量。','从输出沿回线逆查到接收端，检查符号、时间索引与更新条件。若项目只做离线验证，去掉虚构的在线更新。'),
('分支是相加、拼接还是另一个目标',[681,364,1168],'低保真预测分成线性与非线性支路，末端求和。编码器瓶颈另接升力输出。成组的 RANS 求解器表示并列评估。','在分岔处写共享输入，在合并处给真实运算。在辅助输出上写监督量。重复图元只表示实际存在的多个实例。'),
('何时把网络单元拆出来',[1163,1164,873,874,1174],'主图与展开图沿用算子颜色。两幅镜像网络可对照新增的时间处理，黑白简图也能说明压缩与恢复。','先核对输入输出形状和跨层连接，再决定是否展开内部算子。若没有厚度与通道数的映射，采用平面表示。'),
('训练、部署与多尺度',[1240,1243,1305],'训练与实飞分行，控制器保留同一识别色。施工流程和实物证据上下对应。天气模型从预测序列下钻到编码、处理、解码和网格。','复用模块保持名称与图形一致。检查部署阶段是否错误接入训练标签。多尺度网络可单列空间拓扑，避免把尺度变化画成时间推进。'),
('让结果能反查机理',[401,408,1216,550,569],'阵风符号与翼型工况分用颜色和线型。流场按时刻或展向站位成组，升力时程与快照相连。网格图标出放大区。前沿图依赖坐标方向。','保持同量同标尺。标出时间与截面，网格按真实连通性绘制。多目标比较先注明优劣方向及可行性。'),
('哪些做法在缩栏时会失败',[428,646,1235,1263],'多级流程的小字、网络与损失项的高密度堆叠、多个饱和色竞争、轨迹重叠都增加辨认难度。','在目标栏宽和灰度下试读。若无法追踪一条完整路径，先拆出次级说明。若两条线几乎重合，增设差值图或稀疏符号，勿人为平移数据。')]
cards=''.join(f'<article><h3>{i:02d}　{t}</h3><p>{refs(ids)}</p><p>{obs}</p><p><b>迁移与检查　</b>{apply}</p></article>' for i,(t,ids,obs,apply) in enumerate(examples,1))
focus=['JFM','JCP','Nature','Science']
subsets=['坐标、受力与运动','构型、剖面与布局','涡、流动与作用机理','空间关系与轨迹','流程、建模与验证','系统分层与软硬件','网络结构与算子','闭环、控制与反馈']
html=f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>科研配图研究 · 967 幅图的证据</title>
<style>body{{max-width:940px;margin:auto;padding:4vw 5%;font:17px/1.8 "Times New Roman","Songti SC",serif;color:#172d3b}}h1,h2,h3{{line-height:1.35}}h1{{font-size:2.2em}}h2{{border-top:2px solid;margin:2em 0 1em;padding-top:1em}}h3{{margin-bottom:0}}a,b{{color:#00675e}}article{{border-bottom:1px solid #c9dadc;break-inside:avoid}}article p{{margin:0.6em 0 1em}}span{{white-space:nowrap;margin-right:1em}}small{{color:#5c6e77}}div{{overflow:auto}}table{{width:100%;border-collapse:collapse;font-size:15px;white-space:nowrap;font-variant-numeric:tabular-nums}}th,td{{text-align:right;padding:6px 9px;border-bottom:1px solid #c9dadc}}th:first-child,td:first-child{{text-align:left}}th{{background:#f1f6f6}}aside{{border-left:3px solid #a7492c;padding:0 1em}}summary{{cursor:pointer}}</style>
<header>低空飞行 · 流体力学 · 计算方法　 /　 257 篇论文　967 幅图</header><h1>从物理关系到可检验的配图</h1>
<p>原理图先让人找到基准和动作，架构图先让人追踪输入与输出。给两类图规定不同的彩色面积，证据很弱。同篇论文内比较，39 篇中只有 20 篇的框架图用色面积更大。更值得学的是哪些关系要用颜色强调，哪些必须靠形状、方向与位置说明。</p>
<nav><a href="#read">逐图对照</a>　<a href="#counts">统计结果</a>　<a href="#methods">来源与复核</a></nav>
<h2 id="read">从图号回到设计决策</h2>
<p>以下为针对性目视选例。点图号打开本地参考图，箭头打开来源页。编号与图号沿用采集版本。每组先描述可见结构，再提出供新图测试的判断。参考图允许使用原始字体、照片和渲染。新图统一使用 Times New Roman 和纯矢量。</p>{cards}
<h2 id="counts">把同一篇论文的多幅图折算成一票</h2>
<p>各组先取每篇论文的中位数，再跨论文求中位数及四分位数。图数与论文数同时列出，同篇论文可落入多个组。按图统计列用于观察取样密度的影响。宽高比与近白面积均按论文等权。</p>
{stats([r for r in G if r['category'].startswith(('总体','kind /'))])}
<h3>相同论文内比较</h3><p>限定同时出现两种图的论文。每篇先算 A 类中位数减 B 类中位数，再汇总差值。彩色面积之差以百分点计。中间采用阈值 36，另列较宽和较严两档。</p>
{pairtable}
<aside><p>流场与曲线的区别在三档阈值下都较明显。面填色承担了连续量表达，曲线可把色彩留给细线和符号。算法与几何图的差异随阈值趋近零，布局和功能应优先。曲线与几何图的宽高比也不同，优先按比较轴和几何形状定画幅。这些描述不支持把百分比或宽高比写成验收限值。</p></aside>
<h3>原理与架构的八个细分方向</h3>{stats([r for r in G if r['category'][6:] in subsets])}
<h3>四本重点期刊 · 381 图，93 篇</h3>
{stats([r for r in G if r['category'] in ['journal / '+j for j in focus]])}
<p>JFM 的原理样本覆盖 31 篇，JCP 的框架样本覆盖 17 篇。Science 的框架只有一篇，Nature 的框架只有三篇。综合刊例子适合研究如何连接实物、机理与证据。无法据此判断某刊偏爱某套色板。</p>
{''.join('<details><summary>'+j+' 按图型查看</summary>'+stats([r for r in G if r['category'].startswith(j+' / ')])+'</details>' for j in focus)}
<h2 id="methods">测量方法和适用范围</h2>
<p>核对索引与目录完全对应，967 个文件的 SHA-256 全部匹配，文件哈希及 DOI 与图号组合均无重复。每个文件均为可渲染的单页，未检出全白图。不同论文复用同一视觉材料、裁切完整性和原图归属仍需人工判断。</p>
<p>裁去参考库导出时每侧增加的 4 pt，以每点 1.6 像素在白底渲染为八位 RGB。彩色像素按最大与最小通道差大于 36 计数，与原索引最大偏差 0.000 个百分点。近白面积按三个通道均至少 245 计，包含物体内部和图中白底，不能直接等同于排版留白。宽高比按裁切框计算。抗锯齿、照片与背景都会影响面积。</p>
<p>公开稿来自 arXiv 710 图、bioRxiv 6 图、Research Square 5 图，另有机构库 230 图、PMC 4 图和出版方文件 12 图。平台标识仅说明取得渠道，无法逐一确认最终排版。样本面向工程与算法任务定向收集，受可下载性、图型筛选和已有分类影响，组合图按库中主类统计。全部文件做了机器复核，目视案例为有目的选例。数量无法证明风格已穷尽。后续出现新图型、反例或迁移失败时，应优先补齐相应证据，再修订规则。</p>
<p><a href="measurements.csv">逐图值与哈希</a>　<a href="groups.csv">完整分组</a>　<a href="paired.csv">论文内配对</a>　<a href="verification.json">核验与版本</a>　<a href="analyze.py">测量脚本</a>　<a href="report.py">报告脚本</a></p>
<p>在本目录使用带 PyMuPDF、NumPy 的 Python，依次运行 <code>python3 analyze.py</code> 和 <code>python3 report.py</code>。参考库应与交付包并列。测量脚本也可接收库路径。</p></html>"""
(here/'index.html').write_text(html,encoding='utf-8')
print(comp)
