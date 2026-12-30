"""Select a reading task before choosing marks. Hints only, never project evidence."""
import re


def subject(text):
    """Remove figure-production instructions, leaving scientific review stages intact."""
    review=r'(?:(?:组织|安排|进行|启动|请|找|让|开|做|再|并由|交给|画完后|画完)(?:一轮|一组|几个|多个)?|一轮)(?:独立的?)?(?:多智能体|多个智能体|几个智能体|subagents?)\s*(?:去|来|一起|做|进行|的)?(?:独立的?)?(?:审核|审稿|审查|评审|复核|盲审)'
    text=re.sub(review+r'(?!流程|节点|模块|机制|环节|系统|策略|模型|方案|架构|智能体|平台|方法|任务|工具)', ' ', str(text),flags=re.I)
    return re.sub(r'\b(?:arrange|run|organize|request|conduct|perform|use)\s+(?:a |an )?(?:round of )?(?:independent )?multi[- ]agent (?:independent )?(?:figure )?review\b(?!\s+(?:system|mechanism|workflow|architecture|module))',' ',text,flags=re.I)

def choose(plan, text, family, no_results, denied, cfg):
    if cfg.get('blind'): return None
    def has(s):return bool(re.search(s,text,re.I))
    def pick(key,source,idea,check):
        result=dict(pattern=key,arrange=idea,verify=check)
        if source in denied:return None
        if source=='C06':
            if 'J-06C' in denied:return None
            result.update(reference='C06 · Fukami & Taira 2023 Fig. 2, layout and details only',original='references/structures/C06.pdf')
        elif key=='shared-history':
            result['reference']='C01 · Fig. 4'
            result['original']='https://arxiv.org/pdf/2403.00263#page=5'
        elif key=='field-matrix':
            result['original']='https://arxiv.org/pdf/1903.03050#page=5'
        elif key=='station-profile':
            result['original']='https://arxiv.org/pdf/1507.06012#page=14'
        elif source:result['example']=source
        return result
    # Match a relation. A field or a curve alone does not license an event grid.
    route=family=='roadmap' or has(r'路线图|技术路线|研究路线|road[ -]?map')
    design=no_results or route or has(r'不(?:画|要|含|放|展示|显示)(?:任何|具体|实验|数值|仿真|真实|性能|计算|的)*结果|无(?:实验|仿真|计算)?结果|仅示意|no (?:experimental |numerical )?results?|without (?:any )?results?|无数据|没有数据|仅画方法|方法[图框]|架构图|原理图|method diagram|schematic')
    trace=has(r'曲线|时程|时序|时间历程|响应历程|折线|历时|时域|history|histories|trace|time series|response curve|waveform|[升阻]力响应|升力随时间|lift curve|force curve')
    field=has(r'流场|涡量|涡度|涡场|云图|尾迹|尾流|涡结构|压力场|速度场|vortic|wake\b|flow[ -]?fields?|contours?|field snapshots?|velocity field|pressure field')
    event=has(r'时刻|快照|对应帧|瞬时|逐帧|关键帧|两帧|各帧|对应的?流场|对应的?涡量|[0-9一二三四五六七八九十]帧|相位|同步|峰值|谷值|极值|无扰|对照帧|受扰|标记点|事件|○|△|snapshot|instant|event|phase|marker|extrem|peak|matched times?|frame|undisturbed|synchron')
    agent=has(r'智能体|\bagents?\b|\bllms?\b|multiagent')
    if route:
        return pick('study-comparison','K-358' if has('四阶段|four.stage|jfm|编号分框|阶段分框|K-358|R2') else 'K-89','Show the study object once. Align actual alternatives against their shared controls and trace handoffs to the planned test. Keep distinct endpoints separate.','Name the changed input, shared condition and test. No scores, response curves or outcome maps.')
    code=plan.get('style',{}).get('code')
    if not design and code!='C06' and not has(r'\bC06\b') and (code=='C01' or (field and trace and has(r'共用.{0,6}时间轴|共享.{0,6}时程|同一条.{0,4}曲线|common time axis|shared history|shared trace'))):
        return pick('shared-history','K-358','Place the shared history above registered snapshots. Align event columns and key every frame to the trace.','Check actual times and case IDs. Use C01 Fig. 4, not a design roadmap.')
    if not design and ((field and trace and event) or plan.get('style',{}).get('code')=='C06' or has(r'\bC06\b|Fukami.{0,25}(?:图\s*2|fig(?:ure)?\.?\s*2)')):
        return pick('event-fields','C06','One row per case. Trace with event symbols | matched undisturbed field if available | snapshots keyed to the same symbols. Share field scale.','Join run, event and time twice. Try swapping frames. No fixed extrema or invented reference. Without matched records keep only supported views.')
    if not design and trace and field:
        return pick('check-registration',None,'Establish whether the history and fields share a case and a measured event before aligning panels.','If no shared event exists keep separate views. Do not infer synchronization from filenames.')
    if not design and has(r'测站|站位|截面位置|取样线|剖面位置|station|spanwise cut|sampling line') and has(r'压力|剖面|曲线|分布|profile|pressure|\bcp\b'):
        return pick('station-profile','J-04B','Locate stations once on the geometry. Align profiles by station and overlay matched sources.','Verify side, station, units and x direction. Fig. 6 compares profiles. A separate locator comes from project geometry.')
    if not design and has(r'候选|迭代|优化|优化历程|candidate|optimi[sz]|iteration') and trace and has(r'翼型|形状|几何|外形|airfoil|geometry|shape'):
        return pick('history-candidates','J-08A','Link selected records on the history to registered shapes or distributions. Use the source only for shape comparison.','Check design IDs, feasible set and operating point. A best-so-far step may come from an earlier evaluation.')
    if not design and field and has(r'多工况|各攻角|不同|比较|对比|无扰|多个|对照|compare|cases|conditions|different|phase'):
        return pick('field-matrix','J-01A','Rows change one condition, columns one comparison or phase. Give shared headers, camera and physical scale.','Check the actual paired variables before claiming a controlled sweep. Mark missing cells.')
    if agent and has(r'工具|交接|反馈|复算|验证|判定|权限|求解器|优化|协作|分工|审核|评审|工具链|handoff|tools?|feedback|review|solver|optimi[sz]|validat|verif|collaborat|team'):
        if has(r'复算|复现|重算|recomput|rerun|recalcul'):
            return pick('engineering-handoff',None,'Show the actual handoff of geometry, operating conditions and settings to the CFD rerun. Trace the returned quantity and comparison criterion.','Verify who reruns what and under which controls. Require records for independence. No vetted rerun picture. Use project evidence.')
        return pick('engineering-handoff','J-07F','Follow one real engineering object through action, returned artifact and independent check. Show a role only if visibility or authority changes.','Identify the modified file or state and the criterion for continuing. Avoid generic avatars and chat panels.')
    if has(r'网格|mesh|grid refinement') and has(r'加密|局部|切面|近壁|翼尖|计算域|网格收敛|detail|refine|wingtip|near.wall|domain|convergence'):
        return pick('domain-detail','J-04H','Use a domain locator and a registered cut or magnification at the resolved feature.','Keep the cut anchored. Mesh density alone cannot establish convergence. Omit result overlays from design views.')
    if has(r'传感|测点|测压|测力|风洞|执行器|测量|sensor|pressure taps?|wind tunnel|actuator|instrument') and has(r'布局|布置|采集|标定|驱动|位置|控制|测点|翼|测量|信号|布局|placement|control|wing|measurement|signal|layout'):
        return pick('instrument-path','J-11C','Place each sensing site once. Trace the measured quantity through acquisition to its physical use. Separate reference-only signals.','Can a validation channel be mistaken for an available input?')
    if has(r'网络|代理模型|自编码|神经算子|network|autoencoder|surrogate|neural operator') and has(r'分支|输出|潜空间|重建|映射|几何域|多任务|branch|latent|reconstruct|mapping|output|multi.task'):
        return pick('operator-branches','J-06C','Keep input and output in physical terms. Expand the distinctive transform or auxiliary branch only.','Check what the branch receives, predicts and whether it runs at inference. Omit illustrative output fields in design views.')
    if has(r'优化|筛选|更新|迭代|主动学习|optimi[sz]|active learning|iterat') and has(r'选择|筛选|候选|采样|更新|支配|下一|选择|candidate|sampling|update|selection|pareto'):
        return pick('selection-step','J-08C','Show the same candidates before and after a rule and identify the next admissible action.','Distinguish a selection rule from measured improvement.')
    if has(r'飞行|飞行器|无人机|操纵|机翼|翼型|airfoil|wing|flight|drone') and has(r'俯仰|运动|自由度|姿态|扭转|升沉|转轴|pitch|twist|heave|degrees of freedom|motion|pose'):
        return pick('motion-datum','J-01A','Use registered poses with one common datum and pivot. Add a second projection only for hidden motion.','Verify rotation origin, sign and independent degrees of freedom.')
    return None
