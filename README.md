[한국어](README.md) · [English](README.en.md) · [中文](README.zh.md) · [日本語](README.ja.md)

# 색상 정보의 표현 방식에 따른 로컬 이미지 생성의 원본 재현 효과: 색상 벡터와 텍스트의 비교

> **arXiv 추천을 부탁드립니다 🙏**
>
> 이 논문을 arXiv cs.CV에 처음 투고하려고 하는데, 추천해 주실 분을 아직 찾지 못했습니다. 최근 5년 안에(최근 3개월 제외) 컴퓨터과학 분야 논문을 arXiv에 세 편 이상 올리셨다면 추천하실 수 있습니다. 추천은 결론을 보증하는 일이 아니라 주제가 분야에 맞는지 확인해 주시는 절차입니다. 원본 196장, 생성 기록 1,176건, 코드를 모두 공개했으니 살펴보시고 cs.CV에 맞는다고 생각되시면 도와주세요. 추천이 어려우시면 의견 한 줄도 큰 힘이 됩니다.
>
> [arXiv에서 추천하기](https://arxiv.org/auth/endorse?x=P8MWMP) (코드 P8MWMP) · [의견 남기기](https://github.com/adminmrobo/my_article_09_color_vector_vs_text/issues)

안상선 (국민대학교 소프트웨어융합대학원 · [서울미디어대학원대학교(SMIT)](https://www.smit.ac.kr/bbs/board.php?bo_table=engineer_professor&wr_id=15) 인공지능응용소프트웨어학과(미디어공학전공) · 호서대학교 경영학부 겸임교수, (주)M-Robo 대표) · Working Paper · 2026년 12월

DOI: [10.5281/zenodo.25792015](https://doi.org/10.5281/zenodo.25792015)

논문 페이지: [한국어](https://adminmrobo.github.io/my_article_09_color_vector_vs_text/?lang=ko) · [English](https://adminmrobo.github.io/my_article_09_color_vector_vs_text/?lang=en) · [中文](https://adminmrobo.github.io/my_article_09_color_vector_vs_text/?lang=zh) · [日本語](https://adminmrobo.github.io/my_article_09_color_vector_vs_text/?lang=ja)

이미지의 색상 정보를 텍스트(색 이름)로 적은 경우와 색상 벡터(색 코드와 비율 등 수치)로 적은 경우에 로컬 이미지 생성 모델이 원본을 얼마나 재현하는지 비교한 실험의 자료, 코드, 결과이다.

## 실험 요약

| 항목 | 내용 |
|---|---|
| 원본 | 49장면 × 캐릭터 4명 = 196장 |
| 조건 | 색상 정보(없음 N, 텍스트 T, 색상 벡터 V) × 의상·배경의 색 낱말(없음 off, 있음 on) = 6조건, 1,176장 |
| 생성 | Qwen-Image-2.1 (int8), Qwen3-VL 8B (int8), ComfyUI 0.48.0, 25단계, CFG 1, 원본마다 시드 하나 |
| 주 지표 | RGB 색 분포의 2-바서슈타인 거리(작을수록 원본에 가까움) |

| 조건 | N-off | T-off | V-off | N-on | T-on | V-on |
|---|---|---|---|---|---|---|
| 주 지표 평균 | 0.263 | 0.258 | 0.248 | 0.231 | 0.227 | 0.231 |

- 두 표현 방식의 평균 효과는 주 지표에서 차이가 확인되지 않았다(보정 p = .174). 거리가 95% 구간이 0을 벗어나 줄어든 것은 색상 벡터뿐이었으나 그 폭은 작았다.
- 히스토그램 교집합에서는 텍스트가 원본에 더 가까웠고, 인물 영역의 색 차이에서는 순위 검정이 텍스트 쪽이었으나 평균 차이의 95% 구간은 0을 포함하였다.
- 장면에 따른 효과의 변동은 텍스트가 1.95배 컸다(보정 p = .022). 처음 결과를 본 뒤 추가한 가설이며, 효과가 큰 세 장면을 빼면 유의하지 않다(p = .211).
- 표현 방식에 따른 차이는 3단계에서 이미 나타났다.

## 폴더

| 위치 | 내용 |
|---|---|
| `index.html`, `assets` | 논문 소개 페이지와 그림 |
| `paper/manuscript_ko.pdf`, `_en`, `_zh`, `_ja` | 논문 전체(한국어, 영어, 중국어, 일본어). 논문 페이지와 내용이 같다 |
| `paper/figures` | 그림 원본 10장(파일 번호는 논문의 Fig. 번호와 다르다) |
| `data/original` | 비교 기준인 원본 196장 |
| `data/refs` | 생성에 넣은 참고 그림: 얼굴 `chars`, 신체 비율 `lib`, 포즈 `pose`. `swatch`는 예비 실험에만 사용 |
| `data/jobs_2x2.jsonl` | 이미지 1,176장마다 넣은 프롬프트, 시드, 크기, 참고 그림 |
| `data/palette.json` | 원본에서 추출한 16색, 면적 비율, 색 이름, 채도·밝기·대비 |
| `data/camera.json`, `data/scene_groups.json` | 장면별 카메라 값, 배경 구분 |
| `data/reading` | 로컬 모델(gemma4:12b)의 판독 기록과 관절점 |
| `data/pilot` | 본 실험 전 예비 실험 두 차례의 기록 |
| `code/1_read` ~ `code/4_analyze` | 판독, 생성, 채점, 분석에 실제로 실행한 코드 |
| `code/5_figures` | 논문 그림을 만드는 코드 |
| `results/score` | 이미지별 점수, 통계 결과, 생성 기록(`log.csv`), 모아 보기 14장 |
| `results/analyze` | 추가 가설, 생성 단계, 장면 특징의 분석 결과 |
| `results/images` | 논문 그림에 쓴 결과 이미지(높이 1000화소 이하 JPG)와 중간 단계 이미지 |

## 이름 읽는 법

- 파일 이름 `T5off_545_haru`는 조건, 장면 번호, 캐릭터 순서이다. 코드의 `T5`는 논문의 텍스트(T), `V5`는 색상 벡터(V)이다.
- `haru` = ID01, `sia` = ID02, `moa` = ID03, `teacher` = ID04. 논문과 그림에는 코드만 쓴다(`data/characters.csv`)
- 자료 항목의 뜻은 `data/README.md`에 있다.
- 모아 보기는 왼쪽부터 원본, N-off, T-off, V-off, N-on, T-on, V-on이다.

## 다시 계산하기

```
pip install numpy scipy matplotlib opencv-python
cd code/5_figures
python fig01_02.py
python fig03_06_07_09_10.py
python fig04_08.py
python page_pairs.py
```

- 그림의 글꼴은 Noto Sans CJK이다. 논문 Fig. 9와 Fig. 10은 저장된 JPG로 다시 만들면 원래 파일과 화소가 조금 다르다.
- `run_make.py`, `run_score.py`, `run_analyze.py`는 연구자 컴퓨터의 작업 폴더(`B_make`) 구조를 기준으로 한다. 이 저장소 구조에서 바로 실행되지 않으며, 채점과 분석에는 결과 이미지 전체(`out2x2`)가 필요하다.
- 장면 구분은 처음 결과를 확인한 뒤 두 장면(540, 553)을 고쳤다. `results/analyze`의 `result.txt`, `tables.json`, `per_image.csv`에는 고치기 전의 구분이 남아 있다. 논문 Table 9의 값은 `code/4_analyze/regroup_scenes.py`로 계산한다.

## 이 저장소에 없는 것

- 결과 이미지 1,176장의 원본 크기 파일과 중간 단계 이미지 전체. 연구자 컴퓨터에 보관하며, 파일의 해시값은 `results/score/log.csv`와 `scores.csv`에 있다.
- 원본을 만들 때 참고한 실사풍 작화 샘플 82장. 창작자들이 AI 생성 이미지임을 표시하여 페이스북에 공개한 것을 수집한 이미지이므로 싣지 않는다.
- 판독 점검에 쓴 시점 각도를 아는 이미지 96장

## 인용

Zenodo에 공개한 프리프린트이며, 동료 심사는 거치지 않았다.

> Ahn, S. (2026). *Effects of Color Representation on Reproducing Original Images in Local Image Generation: A Comparison of Color Vectors and Text*. Zenodo. https://doi.org/10.5281/zenodo.25792015

## 이용 조건

이미지는 CC BY-NC 4.0, 프롬프트·점수·문서는 CC BY 4.0, 코드는 MIT이다. 캐릭터의 이름과 상표는 이용 허락에 포함되지 않는다. 자세한 내용은 [LICENSE.md](LICENSE.md)에 있다.
