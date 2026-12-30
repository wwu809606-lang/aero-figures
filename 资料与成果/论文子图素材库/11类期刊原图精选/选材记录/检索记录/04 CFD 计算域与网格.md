# 计算域与网格原图筛选

在 JFM、JCP、PRF、AIAA Journal、Aerospace Science and Technology、Computers & Fluids 等刊物检索机翼剖面、边界条件、曲边单元、重叠子域和近壁加密。以公开稿原页核对各图图注，使用 Crossref 逐项复核期刊题名、DOI 和卷年，记录在同名 .crossref.json。候选图号和页号均取实际使用的稿件。图片只按矩形截取，未调色、重排或抹除原标注。

8 图各出自 1 篇已刊论文。按 DOI 对比原有 967 条目录，5 篇为新收录。Lombard、Li、Toosi 三篇已核原库 004、097、288 文件的 SHA-256，重新从全文裁图。原 60 张素材库用过 Toosi 的图 1，此次取其图 3。Lombard 的 AIAA Journal 卷年为 2016，Li 的 AST 卷年为 2020，原目录分别记作 2015、2019。

在约 365 像素宽的预览中，[翼尖剖切](https://arxiv.org/pdf/1507.06012#page=11)与[冰面网格](https://arxiv.org/pdf/2506.08413#page=14)的立体层次较明确。[声学圆域](https://arxiv.org/pdf/1507.04052#page=27)保留矢量单元边。[激波入射的平板计算域](https://arxiv.org/pdf/2010.10571#page=6)经缩小后部分下标偏小，适合宽图。[翼尖涡与谱元网格](https://arxiv.org/pdf/2310.10857#page=8)作者稿标有 CC BY 4.0，含流向速度着色的实际等值面。所有候选均作图面参考，全文仅作内部来源核查。

## 对照后未选

- [Ribeiro 等，图 1(b)](https://arxiv.org/pdf/2304.07587#page=4) 的三维剖切很好，但 (b) 标记上沿与相邻 (a) 的尺寸箭头处于同一水平带，单独矩形裁出会留下箭头或丢标记。
- [Kojima 等，图 1](https://arxiv.org/pdf/2103.12920#page=4) 的灰色全域网线很密，翼型附近叠加浅蓝流场后，局部色标和网格在小幅面相互干扰。
- [Fu 等，图 2](https://arxiv.org/pdf/2009.02411#page=5) 的双鳍几何视角清楚，但灰底上细灰网线缩小后很难辨认。
- [Marcon 等的机翼分块案例](https://arxiv.org/abs/1901.01968) 对应会议文献，按来源排除。[JFM 粗糙元绕流图 2](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/numerical-investigation-of-airfoil-tonal-noise-reduction-by-roughness-elements/5C25EC6198969EBE38DC7AB56135ACA3) 在原网页可查图注，原图请求返回 403，未纳入。

## 文件核验

原稿和图件的散列值见 verify.sha256。用 PyMuPDF 将原页相同范围和裁出页按两倍比例渲染，7 幅逐像素一致。声学圆域图的矢量对象 Im40 解码内容散列相同，渲染时 478 × 480 像素中有 168 个像素出现轻微边缘灰度差异，最大差为 13/255。底层矢量路径保留。
