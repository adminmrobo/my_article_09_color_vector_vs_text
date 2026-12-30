[한국어](README.md) · [English](README.en.md) · [中文](README.zh.md) · [日本語](README.ja.md)

# 颜色信息的表达方式对本地图像生成中原图再现的影响：颜色向量与文本的比较

Sangsun Ahn（韩国国民大学软件融合大学院、[首尔媒体大学院大学（SMIT）](https://www.smit.ac.kr/bbs/board.php?bo_table=engineer_professor&wr_id=15)人工智能应用软件学科（媒体工学专业）、湖西大学经营学部兼任教授，M-Robo 株式会社代表）· Working Paper · 2026年12月

DOI: [10.5281/zenodo.25792015](https://doi.org/10.5281/zenodo.25792015)

论文页面: https://adminmrobo.github.io/my_article_09_color_vector_vs_text/?lang=zh

本研究比较了将图像的颜色信息写成文本（颜色名称）与写成颜色向量（颜色代码、面积比例等数值）时，原图能在多大程度上得到再现。从196张原图出发，在本地环境中使用 Qwen-Image-2.1，在六种条件下生成了1,176张图像。

- 在主要指标上未发现平均效果的差异，只有颜色向量带来的距离减小其95%区间不包含0，但幅度很小。在直方图交集上文本更接近原图；在人物区域的颜色差异上，秩检验偏向文本，但平均差的95%区间包含0。
- 效果在场景间的变动，文本是颜色向量的1.95倍。没有颜色词时，文本改变图像的幅度也是1.89倍，这可以解释大部分差异。
- 两种方式之间的差异在25步中的第3步就已出现。

## 内容

| 路径 | 说明 |
|---|---|
| `paper/` | 论文全文（韩文、英文、中文、日文 PDF） |
| `data/` | 196张原图、参考图、提示词与种子、提取的颜色（[字段说明，韩文](data/README.md)） |
| `code/` | 读取、生成、评分、分析和绘图代码 |
| `results/` | 每张图像的得分、统计结果、各步骤的距离、图中使用的图像 |

角色以 ID01–ID04 表示，依次对应文件中的 `haru`、`sia`、`moa`、`teacher`（`data/characters.csv`）。

## 引用

本文为发布在 Zenodo 上的预印本，未经同行评审。

> Ahn, S. (2026). *Effects of Color Representation on Reproducing Original Images in Local Image Generation: A Comparison of Color Vectors and Text*. Zenodo. https://doi.org/10.5281/zenodo.25792015

## 使用许可

图像：CC BY-NC 4.0。提示词、得分与文档：CC BY 4.0。代码：MIT。角色名称与商标不在许可范围内。详见 [LICENSE.md](LICENSE.md)。
