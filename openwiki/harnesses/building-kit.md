# building-kit — 버들항 계열 테마 건물을 부품 조립으로

> **통합 안내 (`building-gen`):** 이 하네스는 5대 `*-gen` 라인업에 맞춰 **[`building-gen`](building-gen.md)** 으로 통합되었다(`npm run harness -- building-gen <parts|combine|vqa|pack|status>`, 스킬 `assistant-skills/building-gen/SKILL.md`). 기존 `building-kit` ID와 모든 명령은 호환 별칭으로 그대로 동작한다. 아래는 부품·조립 문법·마감·`massing` 상세 정본이다.

## 목적과 구조

버들항 계열(`oprn-atlas`)의 테마 건물(중세 판타지 왕국 `fantasy-kingdom` · 사막 오아시스 `desert-oasis` · 설원·북방 `northern-snow` · 버들항 귀족 구역 `beodeul-noble`)을 **잠긴 팔레트 + 재사용 부품(지붕·벽·창·문·층 띠·기단·굴뚝/탑)** 조립과 마감 손질로 제작한다.

- **코드**: `src/harnesses/building-kit/` — `harness.ts` · `node/cli.ts` · `harness.py` · `palette.py` · `dot.py`(행 문자열 `grid`, 그림 파일 읽기 없음) · `beodeul.py` · `assemble.py` · `gate.py` · `dry.py` · `review.py` · `drawer.py` · `projection.py` · `finish.py` · `sheet.py` · `massing.py` · `rounds/<테마>/<판>.py`.
- **계약·기록**: `harness-data/building-kit/<테마>/{seed.json,palette.json,ledger.json}`, `picked/<줄>/<항목>.png`, 산출물 `qa-runs/harnesses/building-kit/<테마>/<판>/`(gitignore).
- **공통 규칙**: 16px 칸, 계열 `oprn-atlas`, 빛 왼쪽 위, 먹 윤곽(밝기 ≤ 0.12) 없음(재질 자신의 명암), 팔레트 밖 색 금지(반투명은 버들항 그림자 `(12,14,20,α88)` 하나), 건물당 문 1개(문 앞 칸 걸음), 생성 이미지·트레이스·사람 그리기 금지(크기 비교는 Actor1).

## 팔레트 (`palette.py`)

`palette.py --theme T [--check]`가 `palette.json`을 생성한다(수동 편집 금지). 다시 잠그면 모든 후보 해시가 바뀌어 `pick`이 VOID가 된다.
- **공유 램프**: 버들항 공용 시트(`public/assets/beodeul-city/beodeul-city-chipset.png`) 실화소에서 밝기 구간 k등분 최빈색으로 추출(잔디·포석·기단 돌·나무·쇠·그림자).
- **테마 램프**: `from: beodeul`(공용 시트에 존재하는 색만 허용, `file` 출처 포함 — 예: 설원 변형 부품 `tiledata/beodeul-variants/snowfield/parts/*.png`) 또는 `hex: [...]`(각 단 밝기가 버들항 공유 램프 같은 단 범위 ±0.04 안이어야 통과).

## 최종 조립 문법 (`style-r5` 박공 정면 → `grammar: r7`/`style-r8` 골 이음)

초기 `style-r1~r4`의 정면 나란한 모임지붕·전폭 기단 행 문법은 사용자 반려로 폐기되었다. 현재 정본 문법은 **박공 정면 투영(`requireGableFront: true`) + 날개 골 이음(`grammar: r7` 이상)** 이다.

### 부품 세트와 처마 기하
- `roof`(모임·망사드·눈·외쪽·원뿔·평지붕): `overhang: 0`(지붕 세트 폭 = 벽 폭), 끝 조각 2칸(`end: 2`, 평지붕·외쪽은 1) 안에 모임 사선·처마 2~3px 배치. 지붕 맨 아래 2행 전폭 불투명.
- `wall`: 층별 다른 벽 세트 허용(예: 1층 석조 + 2층 반목조). 왼/오른끝 `inset: 2`, 처마 그늘은 벽 맨 위 1~2행 불투명, 맨 아래 1~3px이 벽 자체 기초(별도 전폭 기단 행 기본 금지).
- `band`(층 띠, 2층 이상) · `base`(선택적 대좌 기단) · `extra`(굴뚝·지붕창·탑·간판 걸이, `on: "roof"` 지원).
- **박공 정면·외쪽 부품**: `gable.front`(g3·g4) · `gable.step`(g5·b5) · `roof.gf.slope`(l·ml·k·k2·mr·r) · `roof.gf.back`(b4·v3) · `roof.gf.valley`(v4·v5·v6, 15×2칸) · `roof.lean.side`(lb2·hi·m·lo·lf2).

### 질량 종류 (`kind`)와 날개 이음 (`grammar: r7`/`r8`)
| kind | 위→아래 쌓기 | 비고 |
|---|---|---|
| `ridge_side` | 지붕 l·m·r → 층별 벽 | 정면 나란한 본채(최소 5칸 폭, 1층 지붕 2행·2층 3행) |
| `gable_front` | 뒤 끝 `b<폭>` 또는 골 `v<폭>` → 사면 띠(`l ml k\|k2 mr r`) × `depth_rows` → 앞 박공 `g<폭>` → 벽 | 박공이 남쪽, 세로 용마루가 북쪽으로 물러남(왼쪽 사면 밝음·오른쪽 어두움). 물매 일치(`b/v` 높이 = `g` 높이) |
| `lean_to` | `lb<폭>` → `hi m lo` × `depth_rows` → `lf<폭>` → 벽 | 폭 2~3칸, `low: left\|right` |

- **날개 이음 규칙 (`grammar: r7`+, `AS.is_depth_grammar`)**:
  - 더 뒤 질량(본채)과 가로로 겹치는 `gable_front` 날개는 **`본채 depth = 날개 depth + 1`** 로 붙고, 뒤 끝은 반드시 **`back_end: "valley"`**(`roof.gf.valley`의 `v4`·`v5`·`v6`)여야 한다.
  - 그림자(`cast_shadows`)는 날개 옆 **본채 벽에만** 얹으며 땅(투명) 화소에는 반투명 그림자를 깔지 않는다.
  - `reuseParts` 판(예: `style-r8`이 `style-r7`을 연쇄 재사용)에서는 `drawer.draw_items`가 옛 판에 없는 항목만 뼈대·BRIEF에 올리고, 미작화 부품이 남은 건물은 `needs drawing: <항목 조각>`(A0)으로 조립을 건너뛴다.

### 기계 관문 (`gate.py` · `assemble.py`)
조각 관문 P(팔레트)·Z(크기)·Q(불투명)·F(윗면 띠)·S(반복 이음)·J(세트 이음)·R(색 변형 중복)·Y(줄 재료)·G(바닥 닿음) + 조립 관문:
- **A1~A8**: 문 1개·비가림(A1), 지붕/벽·층 이음 투명 틈 없음(A2), 지붕 폭/끝/물매 일치(A3), 맨 아래 땅 닿음(A4), 맞닿은 열 이음(A5), 지붕 윗면 비율(A6: `ridge_side` 0.30~0.62, 물러나는 지붕 0.50~0.85), 질량 연결·depth 차 ≤1(A7), 다질량 높이 차 ≥1칸(A8).
- **A9~A16**: 용마루 길이·비율(A9), 질량 땅 행 정렬(A10), 탑 지붕 폭·재료(A11), 박공 정면 세로 용마루 연속·좌우 사면 명암차 ≥8(A12), 골 윗변 위 본채 지붕 접촉(A13), `on: roof` 부속 밑동 지붕 위 고정(A14), `requireGableFront` 건물당 `gable_front` ≥1(A15), **날개 이음(A16)**: 본채 `depth = 날개 depth + 1` · `back_end: valley` · 날개–본채 사이 투명 땅 0px · 날개 지붕 맨 윗행이 본채 처마 위로 상승.

## 그리기 · 마감 손질(`finish`) · 검수 · 시트 · 마을 합성

- **그리기 (`drawer.py`)**: `draw <테마> <판> --agent [--lines A,B,C] [--jobs N]`. 기본 모델 `claude-opus-5-5 --effort high`(`BUILDING_KIT_DRAWER_MODEL/EFFORT`). 후보 키마다 독립 샌드박스에서 `refs/`(버들항 기준·Actor1·팔레트·무채색 투영 안내도 `projection.py`)를 눈으로 참고하고 `python3 dry.py`로 관문·미리보기(`preview/compare.png`)를 반복 확인한다.
- **마감 손질 (`finish.py`, `finish_kit/`)**: 조립 관문을 통과한 건물을 한 채씩 Opus 5.5 high가 `finish_draw.py`(`finish_lib.py`의 `load/L/put/row/block/get/save`)로 질감 마감(기와 낱장 변화·회벽 점묘·막돌·창 꽃상자/반짝임·아치 문/소품)한다.
  - **재검사 `check.py` (a)~(g)**: (a) `mask.png` 알파 윤곽 완전 일치, (b) 문 칸 원래 문짝 램프 ≥90% 보존, (c) 잠금 팔레트 + 그림자 식 준수(북방 91색은 `finish.CHARS` 그리스 문자 확장), (d) 처마 선 ±1px 유지, (e) AST 제약(난수·numpy·중첩 반복 금지), (f) 불투명 화소 변화 ≥12%, (g) 지붕·벽 16px 자기상관이 바탕보다 낮음.
  - 하네스가 깨끗한 입력으로 `finish_draw.py`를 재실행해 `reproduced` 화소 일치를 검증한다. 통과본만 `--finished` 플래그로 `review`/`sheet`/`pick`/`village`에 올린다.
- **독립 검수 (`review.py`)**: 새 `claude -p --model opus` 프로세스, 숨긴 함정(`roof_gap`·`two_doors`·`flat`·`noise`·`thin_roof`·`flat_elevation`·`flat_depth`·`detached_wing`)을 하나라도 통과시키면 회차 무효, 유효 3회 다수결. `requireGableFront`는 GABLE-FRONT PROJECTION RULE, `grammar: r7`+는 ONE HOUSE RULE 적용. 영수증은 화소 해시에 묶인다.
- **시트·사람 고르기 (`sheet.py`)**: `sheet <테마> <판> [--finished] [--show-failed]` → `~/claude-viz/bk-<테마>-<판>.html`. 검수 `complete + PASS`만 카드로 올린다. **감독·에이전트는 고르지 않는다.** `pick <테마> <판> <항목> <후보> --sha <8자리>`는 시트·현재 그림 해시가 일치할 때만 기록한다.
- **마을 합성 (`village`)**: `harness.py village <테마> <판> --line X [--finished] [--seed N]` — 결정적 합성, 문→길 BFS 도달 확인, 검수 PASS 건물만 배치.
- **3/4 관문 (`objgate <테마>`)**: 조립 건물마다 `object-gate` kind `structure` 영수증으로 부품을 덮는다.

## 덩어리 모형 → 실제 건물 `massing` (2026-10-25)

중세 덩어리 모형(`bk-massing-100`) 기반으로 실제 건물 24채를 제작·검수·설치했다(판단 위임: 독립 검수 둘 + 3/4 관문 통과분).

### 데이터와 제작 계약
- **건물당 두 파일**: `harness-data/building-kit/massing/art/<id>.txt`(글자 = 잠금 팔레트 `palette.json` 화소, 판타지 왕국 51색 + 버들항 64색) · `art/<id>.json`(이름·재질·기준 키트 둘·`walk`: `X` 벽 · `D` 문 하나 · `*` 처마/지붕 · `.` 빈칸). `passages`는 금지하며 `check`가 땅 칸 `X`/`D`·벽 아래 `*`·벽 줄 홈을 FAIL로 차단한다.
- **재현성**: `scripts/content/building-kit/massing/work/<id>/draw.py`(난수 없음, `massing_lib.Canvas` + `kit_building`)를 `python3 scripts/content/building-kit/massing/regen.py --check`로 재실행해 커밋된 `art`와 화소 해시 일치를 확인한다.
- **참고문서 분할**: `prepare-building-references.mts`는 문서 1장을 100k자 이내로 분할하고(`addJsonPages`) `validateTilesetReferences`와 이미지 크기 검사를 통과해야 쓴다.

### 명령 (`python3 src/harnesses/building-kit/massing.py …`)
| 단계 | 하는 일 |
|---|---|
| `check [id…]` | 16배수·팔레트·`walk` 일치·문 1개(문 아래 칸이 땅)·땅 칸 막힘·먹 윤곽 ≤15%·바닥 근처 가로 틈(FAIL)·갇힌 구멍(경고) |
| `render [id…]` | 덩어리 모형 · 새 그림 3배 · 버들항 기준 3배 · 1배 나란히 |
| `gate-batch <out> [id…]` | `object-gate review --batch` 입력(`kind: structure`) |
| `review-pack` / `review-collect` | 숨긴 3px 가로 절단 함정 포함 보드 생성 및 수집(함정 놓침 시 묶음 전체 무효, 묶음마다 새 검수자) |
| `evidence` / `publish` / `decide` / `status` | `object-gate` pass + `argon` PASS + `klb-sonnet-5-5` PASS 세 원문이 현재 해시에 일치하는 건물만 `tiledata/beodeul-massing/sources/` + 18323 위임 허용(`by: delegated`)으로 기록(교체 시 구 해시에 `replaced`, 제외 시 `massing.py withdraw`) |

- **설치·배선·테스트**: `OBJECT_GATE_DATA=<18323 데이터> scripts/content/rebuild-building-bundle.sh building-kit-massing` → `beodeul_massing` 시트 + `beodeul_city` 이식 키트 `bd-house-mk-*`(본체 3층)·`bd-mk-shadow-*`(2층)·`bd-mk-foundation-*`(4층) + 참고문서 `beodeulMassingReferences.json`. 영수증·서명 허용 사본은 `harness-data/object-gate/{receipts,approvals/hold}`에 커밋.
- **조수 배치·검증**: `author_beodeul_town` `roofs: "medieval"`(`stampReviewedCompanions`가 그림자·기초 동반 배치). 최종 설치 24채(적대 VQA 후 14채 재작화·창고 추가·4채 철회, 성 쪽은 대회당 C07). 테스트: `test/projectDefaultsSuite3.test.ts` · `src/harnesses/building-kit/tests/test_massing.py`.

## 건물 100종 · 성곽 · 도시 생성 규칙 (계획 요약)

`style-r8` 이후 100종 확장·성채·도시 조립에 적용하는 구조 규칙이다(근거: `harness-data/building-kit/fantasy-kingdom/research/{building-massing,castles-and-cities}.md`).

### 1. 건물 100종 → 덩어리 원소 9개
| 원소 | 핵심 부품 | 대표 용도 |
|---|---|---|
| 상자 몸통(층=2칸) | 벽 끝·반복·창·문·층 띠·선택 기단 | 일반 건물 공통 |
| 박공 정면 덩어리 | 앞 박공·사면 띠·뒤 끝·골(`v4~v6`)·계단 박공 | 오두막, 운하 주택, 길드 회관 |
| 용마루 옆 덩어리 | 모임/박공 끝 2칸·가운데 반복 | 롱하우스, 여관 본채 |
| 외쪽 지붕 | 외쪽 좌/우/앞 | 마구간, 헛간, 대장간 작업장 |
| 원통·원뿔 | 원통 몸통 3폭, 원뿔·돔·첨탑 | 망루, 비둘기탑, 풍차, 마법탑 |
| 총안·성벽 | 성벽 끝·반복·총안·회랑·문루 | 성벽, 바비컨, 성탑 |
| 아케이드·기둥 열 | 기둥·아치 반복 | 시장홀, 시청, 신전 |
| 덧붙이 | 굴뚝·지붕창·간판 걸이·발코니·들보·바퀴 | 장식·용도 표식 |
| 바닥 도형 | 마당·광장·물길·해자·계단 | 안마당, 분수, 해자 |

확장 판 순서(테마별 선택 줄 1~2개): `r8`(9원소 부품) → `r9`(민가·상가 ~30종) → `r10`(용도 건물 ~30종) → `r11`(성채 ~25종) → `r12`(랜드마크 ~15종).

### 2. 복합 성채 규칙 (`castle` 문법 목표)
1. **단(tier) 3~7개**(기본 3단, 미나스 티리스식 7단은 수도 랜드마크 1곳만).
2. **문 엇갈림**: 단마다 문을 좌/우 번갈아 배치하고 같은 축에 정렬하지 않는다(정문 + 숨은 옆문).
3. **꺾이는 주로**: 문을 지날 때마다 방향이 바뀌는 지그재그·나선 외곽로.
4. **성벽 산책로**: `wall_top_walk`(걸음)과 `wall`(막힘)을 분리해 지상 길과 나란한 2차 동선을 만든다.
5. **3중 초크 + 의도적 약점**: 외곽 해자/토루 → 바비컨·문루 → 내부 계단·다리, 배수구·옆문 1칸.
6. **수직 3층 분리**: 지상 대로 / 성벽·지붕 / 지하 수로·감옥을 별도 맵으로 깔고 사다리·리프트로 연결.
7. **단일 최고 랜드마크**(아성·백탑) + **9~12 모듈**(입구·외벽·대계단·안마당·예배당·대회당·왕좌실·탑·부엌·감옥·수로·도서관).
- **성채 관문**: 문↔랜드마크 BFS 경로, 단별 문 ≥1, 문 동일 축 정렬 금지, 성벽 산책로 연속성, 층 연결 칸 ≥1.

### 3. 성곽 도시 생성 10단계 (Watabou 순서)
1. **지형**(물·절벽·언덕) → 2. **성벽**(구역 접점에 문, 최소 거리 유지, 나머지 꼭짓점 탑) → 3. **대로**(문↔광장/성 최단 폭 2) → 4. **구역**(성채 최상단·성전 광장 축·시장 문 근처/비인접·장인 물가·빈민 외곽·항구 최하단·군사 문 안쪽) → 5. **골목**(블록 재귀 이등분, 폭 2/1/1) → 6. **필지**(정면 2·3·4칸 교대, 용마루 2:1 혼합) → 7. **건물**(높이 1-2-3-2-1, 모퉁이 전용) → 8. **밀도**(외곽 확률 제거, 성벽 밖 30~50%) → 9. **랜드마크**(대로 끝 1~2곳) → 10. **검증**(문→광장→랜드마크 BFS, 고립 블록 0, 모든 문 앞 칸 걸음).
- 편집기 출구는 사람 `pick` → `object-gate`(kind `structure`) → 테마별 번들 시트(`ensureBundledTilesets`) + 참고문서 → 도시 조립 도구(`author_city`) + SQLite 정본 저장·재로드 순서다.
