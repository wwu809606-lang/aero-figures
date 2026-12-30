# 神经网络运算与输入输出

以下是检索者的初选记录。最终用途和深色件清单见[评审结果](../评选结果.json)。

六篇均为 Nature Communications 的正式期刊版，原文来自 PMC 公开馆藏。已逐项检查 PDF 末页许可、对应图注、裁切边界、放大版和 300 像素宽预览。六个 DOI 均未见于 `atlas12/old.tsv` 或 `work/catalog.json`。裁切保留原图编号、文字、颜色和比例，未加任何标记。

## 最值得看

- [Zhu 等，图 1b](https://www.nature.com/articles/s41467-022-28702-0/figures/1) 的 [光学网络单层](../../原图/N-deep-layer.pdf) 在小尺寸下依然能分清四组运算。蓝色出现两次，标记彼此对应的正、逆变换。幅相调制与激活各用不同颜色。CC BY 4.0。
- [Buterez 等，图 4A](https://www.nature.com/articles/s41467-025-60252-z/figures/4) 的 [掩码注意力](../../原图/N-deep-edge.pdf) 用同一个图生成两个输入，特征从左上进入，掩码经左下汇到加号，随后才是 Softmax。放大能逐项核对两个矩阵，窄幅宜看路径。CC BY 4.0。
- [Miles 等，图 1](https://www.nature.com/articles/s41467-021-23952-w/figures/1) 的 [相关卷积网络](../../原图/N-deep-spin.pdf) 展示一张完整的计算图。三张输入图中框选了相同位置，框线收束到卷积后特征图中的一个格点。中间几种颜色代表不同阶，特征向量保留了这些颜色。CC BY 4.0。晶格和分类问题均来自原文，归为整图参考。
- [Lin 等，图 8](https://www.nature.com/articles/s41467-026-70562-5/figures/8) 的 [风场降尺度](../../原图/N-deep-terrain.pdf) 将 300 × 300 地形信息和 9 × 9 粗网格风速画在同一栏，四个解码分支各对齐一个三维输出。适合看共享编码与分支关系。中央编码器仅画为一个模块，解码器色浅。CC BY-NC-ND 4.0，仅供参考。
- [Yao 等，图 3b](https://www.nature.com/articles/s41467-026-77929-8/figures/3) 的 [自注意力](../../原图/N-deep-para.pdf) 在 300 像素宽下仍能直接读出 V 绕过权重计算的线路。图中压缩了点积与缩放步骤。CC BY-NC-ND 4.0，仅供参考。
- [Liu 等，图 2c](https://www.nature.com/articles/s41467-025-62997-z/figures/2) 的 [空间与频域并行分支](../../原图/N-deep-sfo.pdf) 给出了两次乘法和末端拼接，曲面、频谱和卷积核各有对应含义。浅绿和渐变较多，仅供结构参考。CC BY 4.0。该图注明列的第三方图片仅在 2a。

## 对照后未选用的图

- [Oommen 等，图 7b](https://www.nature.com/articles/s41467-026-70145-4/figures/7) 用淡黄和灰蓝表示编码和解码，缩小后连接线弱，未把卷积操作画出来。
- [Zhai 等，图 6](https://www.nature.com/articles/s41467-025-63019-8/figures/6) 的稀疏输入和稠密输出能对应，但多头注意力仅用一个浅绿色矩形表示。
- [Kontolati 等，图 1](https://www.nature.com/articles/s41467-024-49411-w/figures/1) 分开画了自编码器和潜空间训练，浅灰密集连线在小尺寸下难辨。
- [Sun，图 1](https://www.nature.com/articles/s41467-026-73965-6/figures/1) 把台站内傅里叶算子和台站间图算子拆成两个局部，值得看[多尺度排版](https://www.nature.com/articles/s41467-026-73965-6/figures/1)。该篇只保留期刊入口，浅蓝底较多，输入输出对应地震监测。CC BY 4.0。
