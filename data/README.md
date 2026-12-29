# 데이터 설명 (Data dictionary)

논문과 그림에서는 캐릭터를 코드(ID01~ID04)로 적는다. 파일 이름과 프롬프트에는 실험 때의 표기가 그대로 있으며, 대응표는 `characters.csv`이다.

| 코드 | 파일의 표기 |
|---|---|
| ID01 | `haru` |
| ID02 | `sia` |
| ID03 | `moa` |
| ID04 | `teacher` |

## 이름 규칙

- 원본: `src_장면_캐릭터` (예: `src_554_haru` = 장면 554, ID01)
- 생성 이미지: `조건_장면_캐릭터` (예: `T5off_554_haru`). `N` = 색상 정보 없음, `T5` = 텍스트, `V5` = 색상 벡터, `off`/`on` = 의상·배경의 색 낱말 없음/있음

## jobs_2x2.jsonl (1,176건)

| 항목 | 뜻 |
|---|---|
| `key`, `cond`, `id`, `scene`, `who` | 생성 이름, 조건, 원본, 장면, 캐릭터 |
| `words` | 색 낱말 유무 |
| `seed`, `w`, `h` | 시드와 크기. 같은 원본의 여섯 조건은 시드가 같다 |
| `refs` | 참고 그림 세 장(얼굴, 신체 비율, 포즈). `data/` 기준 경로 |
| `original` | 비교 대상 원본. `data/` 기준 경로 |
| `color_index` | `palette.json`의 16색 가운데 프롬프트에 쓴 색의 순번 |
| `prompt` | 모델에 입력한 글 전체 |

## palette.json (원본 196장)

`hex` 색 코드 16개, `share` 면적 비율, `lab` CIELAB 값, `names` XKCD 색 이름, `sat`·`bright`·`contrast` 채도·밝기·대비(0~100). 면적이 넓은 순서이다.

## 그 밖의 파일

| 파일 | 내용 |
|---|---|
| `camera.json` | 장면별 화면 범위, 카메라 높이, 방향 |
| `scene_groups.json` | 장면별 배경 구분(단순한 바탕, 배경, 배경과 소품) |
| `reading/descriptions.json` | 로컬 모델(gemma4:12b)이 원본을 판독한 글 |
| `reading/keypoints.jsonl` | 관절점 17개. 원본 196장과 각도를 아는 점검용 이미지 96장 |
| `pilot/` | 본 실험 전 예비 실험 두 차례의 기록 |
| `../results/score/scores.csv` | 이미지별 점수. `w2`(작을수록 가까움), `hist`(클수록 가까움), `de00`(작을수록 가까움) |
| `../results/analyze/colors.jsonl` | 생성 단계별 거리. `orig` 원본과의 거리, `own` 자기 완성본과의 거리, `vsN` 색상 정보 없는 이미지와의 거리 |
| `../results/analyze/pose.jsonl` | 색 낱말 없는 세 조건의 결과 이미지 588장에서 구한 관절점 |
