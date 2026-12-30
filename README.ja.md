[한국어](README.md) · [English](README.en.md) · [中文](README.zh.md) · [日本語](README.ja.md)

# 色情報の表現方式がローカル画像生成における原画像の再現に与える影響：色ベクトルとテキストの比較

Sangsun Ahn（国民大学校ソフトウェア融合大学院、[ソウルメディア大学院大学校（SMIT）](https://www.smit.ac.kr/bbs/board.php?bo_table=engineer_professor&wr_id=15)人工知能応用ソフトウェア学科（メディア工学専攻）、湖西大学校 経営学部 兼任教授、株式会社M-Robo 代表）· Working Paper · 2026年12月

DOI: [10.5281/zenodo.25792015](https://doi.org/10.5281/zenodo.25792015)

論文ページ: https://adminmrobo.github.io/my_article_09_color_vector_vs_text/?lang=ja

本研究は、画像の色情報をテキスト（色名）で書いた場合と、色ベクトル（色コードや面積比などの数値）で書いた場合に、原画像がどの程度再現されるかを比較した。原画像196枚から、ローカル環境の Qwen-Image-2.1 を用いて六つの条件で1,176枚を生成した。

- 主要指標では平均効果の差は確認されず、95%区間が0を含まない距離の減少を示したのは色ベクトルだけで、その幅は小さかった。ヒストグラムの交差ではテキストのほうが近く、人物領域の色の差では順位検定はテキストが優位であったが、平均差の95%区間は0を含んだ。
- 場面による効果の変動はテキストが1.95倍大きかった。色の語がない条件では、テキストは画像を変化させる幅も1.89倍大きく、差の大部分はこれで説明される。
- 方式による差は、25ステップのうち3ステップ目ですでに現れていた。

## 内容

| 場所 | 説明 |
|---|---|
| `paper/` | 論文全文（韓国語、英語、中国語、日本語の PDF） |
| `data/` | 原画像196枚、参照画像、プロンプトとシード、抽出した色（[項目の説明、韓国語](data/README.md)） |
| `code/` | 読み取り、生成、採点、分析、作図のコード |
| `results/` | 画像ごとの得点、統計結果、ステップごとの距離、図に用いた画像 |

キャラクターは ID01～ID04 で表し、ファイル内の `haru`、`sia`、`moa`、`teacher` に順に対応する（`data/characters.csv`）。

## 引用

Zenodo で公開したプレプリントであり、査読は受けていない。

> Ahn, S. (2026). *Effects of Color Representation on Reproducing Original Images in Local Image Generation: A Comparison of Color Vectors and Text*. Zenodo. https://doi.org/10.5281/zenodo.25792015

## 利用条件

画像：CC BY-NC 4.0。プロンプト、得点、文書：CC BY 4.0。コード：MIT。キャラクターの名称と商標は利用許諾に含まれない。詳細は [LICENSE.md](LICENSE.md) を参照。
