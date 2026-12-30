[한국어](README.md) · [English](README.en.md) · [中文](README.zh.md) · [日本語](README.ja.md)

# Effects of Color Representation on Reproducing Original Images in Local Image Generation: A Comparison of Color Vectors and Text

> **Looking for an arXiv endorser (cs.CV) 🙏**
>
> This would be my first cs.CV submission, and I have not yet found an endorser. If you submitted three or more computer science papers to arXiv between three months and five years ago, you are eligible. An endorsement does not vouch for the conclusions; it only confirms that the topic fits the category. The 196 originals, the records of all 1,176 generations and the code are open for you to check. If you cannot endorse, even a one-line comment would mean a lot.
>
> [Endorse on arXiv](https://arxiv.org/auth/endorse?x=P8MWMP) (code P8MWMP) · [Leave a comment](https://github.com/adminmrobo/my_article_09_color_vector_vs_text/issues)

Sangsun Ahn (Adjunct Professor, Graduate School of Software Technology, Kookmin University; Adjunct Professor, AI Software Engineering (Media Engineering), [Seoul Media Institute of Technology (SMIT)](https://www.smit.ac.kr/bbs/board.php?bo_table=engineer_professor&wr_id=15); Adjunct Professor, Division of Business Administration, Hoseo University; CEO, M-Robo Inc.) · Working Paper · December 2026

DOI: [10.5281/zenodo.25792015](https://doi.org/10.5281/zenodo.25792015)

Paper page: https://adminmrobo.github.io/my_article_09_color_vector_vs_text/?lang=en

This study compares how well original images are reproduced when their color information is written as text (color names) or as a color vector (numeric color codes, area ratios and related values). From 196 originals, 1,176 images were generated with Qwen-Image-2.1 in a local environment under six conditions.

- No difference in mean effect was found on the primary metric, where only the color vector produced a (small) decrease in distance whose 95% interval excluded 0. Text was closer on histogram intersection; on the person-area color difference a rank test favored text, but the 95% interval of the mean difference included 0.
- Across scenes the effect varied 1.95 times more for text. Without color words, text also changed the images 1.89 times more, which accounts for most of this difference.
- The difference between the two forms was already present at step 3 of 25.

## Contents

| Path | Description |
|---|---|
| `paper/` | Full paper in Korean, English, Chinese and Japanese (PDF) |
| `data/` | 196 originals, reference images, prompts and seeds, extracted colors ([field descriptions, in Korean](data/README.md)) |
| `code/` | Code for reading, generation, scoring, analysis and figures |
| `results/` | Per-image scores, statistics, distances by step, images used in the figures |

Characters are written as ID01–ID04; the file keys `haru`, `sia`, `moa` and `teacher` correspond to them in that order (`data/characters.csv`).

## Citation

Preprint published on Zenodo. It has not been peer reviewed.

> Ahn, S. (2026). *Effects of Color Representation on Reproducing Original Images in Local Image Generation: A Comparison of Color Vectors and Text*. Zenodo. https://doi.org/10.5281/zenodo.25792015

## License

Images: CC BY-NC 4.0. Prompts, scores and documents: CC BY 4.0. Code: MIT. Character names and trademarks are not licensed. See [LICENSE.md](LICENSE.md).
