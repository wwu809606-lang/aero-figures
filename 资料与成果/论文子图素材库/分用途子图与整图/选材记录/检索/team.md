# 协作、工具与复核

以下是检索者的初选记录。最终用途和深色件清单见[评审结果](../评选结果.json)。

通过期刊文章页检索，以 PMC 开放存档的期刊版 PDF 回查图号、图注、许可和署名。五张整图均保留全部分图，单列一个黑白子图。已逐张查看原页、裁页与 300 像素宽预览。六个 DOI 均未出现于 old.tsv 和 work/catalog.json。源文件、来源网址和裁切坐标见 [送审原图清单](../送审原图.json)。

## 建议先看

1. [Li 等，Nature Communications，图 3](https://www.nature.com/articles/s41467-026-72797-8/figures/3) 将机器人团队与一台机器人的内部架构并排。两条斜虚线交代放大关系，两条横向实线专门画消息进出。左图的蓝、红两种线各自表示协商与招募。要看跨层通信，优先看这张。
2. [Hubert 等，Nature，图 1](https://www.nature.com/articles/s41586-025-09833-y/figures/1) 用同一个证明状态贯穿工具执行、网络输出和搜索树。上图执行一步的前后状态恰好出现在下方树的两个相邻节点中。用具体对象串起三个视图，无须额外的跨图长箭头。按期刊卷期记为 2026 年，在线首发于 2025 年。
3. [Webb 等，Nature Communications，图 1](https://www.nature.com/articles/s41467-025-63804-5/figures/1) 用双层嵌套框和两条弧线区分动作检查与状态预测。两条回线都能追到提出动作的模块。六种功能由语言模型按提示执行，仅凭这张图不能声称审核独立。
4. [Chen 等，Nature Communications，图 1](https://www.nature.com/articles/s41467-026-71090-y/figures/1) 把人工介入定位到计划完成、工具选定两个时间点。右侧长清单和浅蓝底不利于缩小阅读。图注中另有 Surang 和 Freepik 的图标署名，未拆作素材。
5. [Ghareeb 等，Nature，图 1](https://www.nature.com/articles/s41586-026-10652-y/figures/1) 按系统、反馈、分工逐层展开，假设生成与实验分析始终用蓝红两色。纵向实验栏衔接两侧，底部虚线把实验分析送回上一步。文字很多，适合参考层次，阅读细节须放大。

## 可单独看的黑白原件

[Ranković 等，Nature Machine Intelligence，图 1c](https://www.nature.com/articles/s42256-026-01283-z/figures/1) 左端的三张实验记录在 300 像素宽下依然清晰。只裁取三张完整的纸，保留 Run 1 至 Run 3 原字样。图中没有实验数值。原文图注指明它们是供模型读取的历史实验记录。期刊 PDF 第 12 页标为 CC BY 4.0，图注及正文未发现排除该图形的署名或许可声明。

## 比较后未选

- [AIDE，图 3](https://www.nature.com/articles/s41467-026-78887-x/figures/3) 左右分置写代码和检查代码的角色，切合复核主题。但图中的浅黄箭头与白底对比不足，代码框和两张统计图占去近一半篇幅，整图缩小时很难追踪纠错路径。
- [iDesignGPT，图 2](https://www.nature.com/articles/s41467-026-68672-1/figures/2) 工程主题贴合，机器人群和弯曲的渐变带占据主位，实际工具、文献如何传给各角色很难从细弧线辨认。
- [MOFGen，图 1](https://www.nature.com/articles/s43588-026-01058-x/figures/1) 每个阶段含有科学对象，但中心标志占据较多空间，外围细箭头与浅橙标题在缩图时不如团队通信图清楚。
- [ERA，图 1](https://www.nature.com/articles/s41586-026-10658-6/figures/1) 代码搜索树层次明确，整图另有排行榜柱图和研究点子来源，无法专注解释工具如何检验一条候选路径。
