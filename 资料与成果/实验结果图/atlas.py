from pathlib import Path
import fitz,json,html
p=Path(__file__).resolve().parent
lib=next(i/'期刊配图参考库' for i in [p.parent,Path.home()/'Desktop/科研绘图skill制作'] if (i/'期刊配图参考库').exists())
s=json.loads((p/'samples.json').read_text())
items=[
(21,'曲线','动态失速的升力回线','黑点是风洞数据，曲线代表不同网格设置。框选失速附近的局部，再用同一条线型去右边找峰值。','保留升、降攻角的采集顺序，按运动方向标记。按攻角重新排序会抹去滞回。插图范围要能从原坐标复原。'),
(336,'曲线','周期输入与测量是否同步','速度和迎角分别成组，点与线区分实测和正弦拟合。','量纲不同可把两条曲线放到上下两个共享相位轴的子图。标清相位零点和方向，避免双纵轴放大同步感。'),
(354,'曲线','相位剖面和测量视场','三幅图共用高度坐标。红色实线代表测速结果，黑色点划线覆盖更宽的计算区域。','让实测线止于真实视场。不能把没有采到的区间连到零点，也不能向外补齐。'),
(505,'曲线','来流条件如何影响空间分布','工况同时对应颜色与点形。下排固定站位，谱线沿用上排颜色。','在密集谱线中补充线型或直接标注，统一频率单位及谱归一化。站位名称贴近小图。'),
(1225,'时间','衰减峰值如何导出阻尼','左边显示振荡全程，并用标记指出包络峰值。右边保留介质身份和阻尼趋势。','展示参与拟合的峰值与选取范围，标明拟合区间和遗漏周期。不能把同一条衰减记录的多个峰当成独立实验。'),
(1258,'时间','翼展开过程中何时发生接触','连续影像、运动曲线和阶段对照按事件对齐。局部色彩指向一个时间点。','照片属于证据。只在有来源时使用，方法图可另画矢量结构。先确定同步触发和独立个体，再概括重复轨迹。'),
(1254,'时间','飞行信号与转弯响应','路径和气流方向先解释信号来自哪里。分量按色区分，曲线通过同一时间轴比较。','信号先对时。放大框要有清楚的时间边界。某一条航迹不能单独支持总体性能判断。'),
(577,'流场','带正负号的瞬态涡量','多相位面板共用发散色标，在翼型边界附近叠加速度向量。','保持同一个坐标系、剖面、几何遮罩和向量标尺。标明时间平均与瞬时切片。灰度下补正负等值线。'),
(583,'流场','速度大小和测量遮挡','同一几何位置上的两个时刻共用色标，遮挡区保留边界。','这张原图使用彩虹色。重绘速度大小时优先采用亮度单调的连续色阶。遮罩单独编码，不能解释成低速。'),
(1279,'轨迹与统计','飞行轨迹和角速度的参数关联','同一参数从紫到黄连续变化。相同顺序出现在轨迹、角速度和散点中。','确认控制量有自然次序才用连续色带。给白底上的浅黄色点加深色轮廓。核对独立试次和误差条定义。'),
(1289,'轨迹与统计','校准距离与压力测量','传感器位置用不同色点标识。下方关系曲线用同色带状范围表达变化。','不能靠外观猜带宽是标准差还是区间估计。核对图注、统计单位和标定量程，必要时另画残差。'),
(259,'时间','从振荡起始到稳定循环','曲线、阈值和右侧力矩关系相互补充。灰色区间指示特殊工作区。','把区间定义留在图注。不要把标示工况的阴影误作置信带。量纲换算和等价坐标轴必须可复算。')]
def esc(v):return html.escape(str(v),quote=True)
out='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>实验结果图的读法与画法</title>
<style>body{font:16px/1.75 -apple-system,BlinkMacSystemFont,sans-serif;color:#202b32;max-width:1330px;margin:auto;padding:30px 4vw 6rem}h1{font:600 clamp(26px,3vw,41px)/1.2 system-ui}h2{font:600 22px/1.4 system-ui;margin:.45em 0}a{color:#18546c;text-underline-offset:4px}small{font:14px/1.65 system-ui;color:#56626a}nav{display:flex;gap:12px;align-items:center;flex-wrap:wrap;position:sticky;top:0;background:white;z-index:1;padding:14px 0;border-bottom:1px solid #ccd0d2}button{font:inherit;background:none;border:0;cursor:pointer;padding:.18rem .6rem;color:#34505f}button.on{background:#143e51;color:white}label{margin-left:auto}section{display:grid;grid-template-columns:54% auto;gap:4%;align-items:center;border-bottom:1px solid #ccd0d2;padding:36px 0}img{width:100%;max-height:470px;object-fit:contain}.chips{display:flex;gap:8px;flex-wrap:wrap;font:12px ui-monospace,monospace}.chips span{display:grid;gap:6px}.chips i{width:65px;height:17px}.grey img,.grey i{filter:grayscale(1)}header p{max-width:90ch}h3{font-size:17px;margin:1.4em 0 0}summary{cursor:pointer}aside{padding:12px 0}footer{margin-top:3em}[hidden]{display:none}@media(max-width:800px){section{display:block}button{font-size:14px}nav{gap:2px}small{display:block}}</style>
<header><small>AERO FIGURES　 /　实验数据与物理结果</small><h1>先确定读者要比较什么，再选颜色</h1>
<p>从本地原图库选读十二幅图，包含实测、实验与计算对照、信号处理和校准。点击原图可放大。切换灰度可检查哪些信息过度依赖颜色。期刊发表图与作者稿可能有差别，以下观察只针对所列版本。</p>
<details><summary>取色方式、建议配色与审稿要求</summary><p>每幅参考 PDF 按宽 1600 像素渲染，从彩色像素中按 RGB 分箱挑出常见色，排除近似重复。下方色片来自实际渲染像素，照片、文字、平滑边缘也可能入选。色片不能直接等同于绘图软件原始线色。</p>
<p>项目起点可用深灰空心圆 <code>#22262A</code> 表示观测，蓝实线 <code>#205F95</code> 表示预测，砖红虚线 <code>#B44926</code> 表示另一模型。两组实验可用蓝圆与赭方。带方向的场量先找物理中性点，无方向的幅值优先用亮度单调的色阶。这些属于重绘建议。</p>
<p>审稿时独立核对一个极值、一个不利工况和共同坐标上的第二条曲线。依次查样本单位、分母、输入单位、时间触发、区间定义和图形位置。定量图保留真实刻度与单位。<a href="../aero-figures/references/experimental-results.md">英文规则</a>　<a href="../aero-figures/scripts/experiment.py">绘图与检查函数</a>　<a href="samples.json">样本记录</a></p></details></header><nav>'''
for k in ['全部','曲线','时间','流场','轨迹与统计']:out+=f'<button onclick="selectGroup(this)" class="{"on" if k=="全部" else ""}">{k}</button>'
out+='''<label><input type="checkbox" onchange="document.body.classList.toggle('grey',this.checked)"> 灰度检查</label></nav>'''
(p/'images').mkdir(exist_ok=True)
for id,cat,title,read,how in items:
    r=s[str(id)]
    with fitz.open(lib/r['文件']) as d:
        pg=d[0];pg.get_pixmap(matrix=fitz.Matrix(1250/pg.rect.width,1250/pg.rect.width)).save(p/f'images/{id}.png')
    chips=''.join(f'<span><i style="background:{c}"></i>{c}</span>' for c in r['samples'][:5])
    out+=f'''<section data-group="{cat}"><a href="../期刊配图参考库/{r['文件']}"><img loading="lazy" src="images/{id}.png" alt="{title}"></a><div><small>{r['期刊']} · {r['年份']} · Fig. {r['图号']} · 馆藏 {id}</small><h2>{title}</h2><p>{read}</p><div class="chips">{chips}</div><h3>重画时怎么取舍</h3><p>{how}</p><small><a href="{esc(r['DOI'])}">{esc(r['论文'])}</a>　<a href="{esc(r['原文位置'])}">来源页</a></small></div></section>'''
out+='''<footer>阅读建议　<a href="https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/">Nature 图件规范</a>　<a href="https://www.nature.com/articles/nmeth.2659">Nature Methods 误差条</a>　<a href="../index.html">返回工具目录</a></footer><script>function selectGroup(b){document.querySelectorAll('button').forEach(t=>t.classList.toggle('on',t===b));document.querySelectorAll('section').forEach(s=>s.hidden=b.innerText!=='全部'&&s.dataset.group!==b.innerText);document.querySelector('nav').scrollIntoView()}</script></html>'''
(p/'index.html').write_text(out)
