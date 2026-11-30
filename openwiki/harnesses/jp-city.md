# jp-city — 일본 도시 칩셋(`jp_city`) 그림 후보 하네스

번들 타일셋 `jp_city`(modern3 팔레트, 16px 칸, 3/4 시점)에 넣을 **주택가·역·공원·신사** 그림을 사람이 후보 중에서 고르게 한다.
생성 이미지가 아니라 pxgrid로 한 글자씩 놓는 손 도트다. **이 하네스는 `pick` 결과를 `harness-data/jp-city/picked/`에 남기는 데까지만 담당**하며, 시트 굽기(`bake`)는 `scripts/content/jp-city/bake_jp.py`가 수행한다. 타일셋 전체 배선·구성기·시골/지역 팩 상세는 `openwiki/jp-city.md`를 따른다.

## 흐름
```
draw <항목> [--n 5] ─► 판 j<MMDD-HHMMSS> (qa-runs/harnesses/jp-city/<판>/, gitignore)
   Sonnet 5.5 high × 5 (A 목표 충실 · B 큰 면 · C 일본식 디테일 · D 이웃 정합 · E 자유)
   → check.py (기계 검사)  불합격이면 이유 들고 다시 그림
   → 독립 검수자(review.md): 참고 그림 옆에서 8배·3배·맥락으로 PASS/FAIL  FAIL 이면 다시 그림(최대 3번)
sheet ─► ~/claude-viz/jp-<판>.html (자체완결: 참고 그림·후보 6배·맥락/조립 3배)   사용자가 고른다
pick ─► harness-data/jp-city/picked/<항목>.pxg|png (+ palette.pal 사본) + ledger.json   ← 여기까지
```
감독자는 고르지 않는다. 검수 ✓ 는 보증이 아니다 — 사용자가 고른 것만 정본이다.

## 명령 (`python3 src/harnesses/jp-city/harness.py …` 또는 `npm run harness -- jp-city …`)

| 명령 | 뜻 |
|---|---|
| `palette` | `harness-data/jp-city/{palette.pal,mats.txt}` 다시 쓰기 |
| `validate` | 시드 점검(크기·슬롯·칸·조립 예·참고 그림 해석) |
| `list [--wave houses\|station\|park\|shrine]` | 시드 항목 목록, 고른 것은 ★ |
| `anchors` | 시드 anchors 크롭을 `harness-data/jp-city/anchors/`에 출력 |
| `draw <항목> [--n 5] [--note …] [--fg]` | 판을 열고 백그라운드로 그린다 |
| `status [판]` · `sheet <판>` · `review <판>` | 현황 · 고르기 시트 · 재검수 |
| `pick <판> <글자>` · `reject <판> <글자> --why …` | 사용자 선택 · 반려(다음 판 「하지 말 것」) |

환경 변수: `JP_HARNESS_MODEL`(기본 `claude-sonnet-5-5`) · `JP_HARNESS_EFFORT`(high) · `JP_HARNESS_ATTEMPTS`(3) · `JP_HARNESS_TIMEOUT`(2400초).

## 파일과 시드 항목 (40개)

- **코드**: `src/harnesses/jp-city/` — `harness.py` · `palette.py`(modern3 램프 → `palette.pal` `@rampc` 28줄, `mats.txt`) · `check.py` · `anchors.py` · `prompt.md` · `review.md` · `style-{common,<kind>}.md` · `criteria-<kind>.md`.
- **데이터**: `harness-data/jp-city/seed.json` · `picked/` · `ledger.json`.
- **웨이브 4종** (`kind`: `building-part` · `prop` · `tilesheet` · `kit`):
  - **houses (12)**: `house_gable_kawara` · `house_gable_slate` · `house_hip_kawara` · `house_garage_modern` · `apartment_wood2` · `blockwall_kit` · `bike_parking` · `garbage_station` · `utility_pole` · `wire_overlay` · `vending_pair` · `garden_props`.
  - **station (8)**: `station_building` · `platform_tiles` · `platform_roof_kit` · `platform_bench` · `platform_door_kit` · `ticket_gate_kit` · `ticket_vending` · `station_signs`.
  - **park (9)**: `pond_edge_kit` · `stone_lantern` · `sakura_tree` · `petal_overlay` · `playground_set` · `public_toilet` · `azumaya` · `drinking_fountain` · `park_fence_kit`.
  - **shrine (11)**: `torii_kit` · `komainu_pair` · `shimenawa_kit` · `saisen_box` · `ema_rack` · `omikuji_rack` · `haiden` · `honden` · `stone_stairs` · `temizuya_roofed` · `cedar_tree`.

## 기계 검사(`check.py`)와 함정

- **공통 검사**: `@cell 16` · 크기 = 칸×16 · `#` 잔존·마커색 `#e040c0` 금지 · **modern3 밖 색 금지** · **반투명 화소 금지** · 빈 그림 금지. 오브젝트는 귀퉁이 투명·가장자리 80%+ 램프 0~1단 윤곽·접지·한 덩어리. 슬롯은 COVER/접지, 타일은 불투명/반복 이음, 키트는 빈 부품·이음 검사(`flags`: `overlay`·`thin`·`bleed`·`multi`·`no_outline`).
- **램프 격자**: 154색은 단일 글자 풀로 못 담으므로 `@mat`/`@mblock`/`@tblock`/`@tadj`를 쓴다.
- **사람·상표 금지 / 일본어 간판 허용(2026-10-20)**: 행인·실제 상표는 금지하되, 간판·편액·역명판의 가상 일본어(한자·가나)는 `glyphs.json`(jiskan16, 퍼블릭 도메인) 글리프로 허용한다.
- **키트 통행·맥락 바닥**: 도리이·개찰구·문 칸은 위→아래 통행이 읽혀야 한다(조립 3배 미리보기 확인). 검수 맥락 바닥은 `tiledata/jp-city/sources/jp_shopstreet16.catalog.json` 카탈로그 이름을 참조한다.

## 직각 지붕 다시 그리기 (2026-11-12, 오너 면제 14채)

오너 지시로 사다리꼴(우진각·옆 물매) 지붕 14채(시골 6 · 지역 1 · 건물 블록 7)의 지붕만 Claude Fable 5.2 medium 한 방으로 직각 지붕(`sengoku_edo` 계열 직교 시야각)으로 재작화했다(후보·pick 경로 예외).
- **덮어쓰기**: `tiledata/jp-city/fable-roofs/<키트>.png` + `index.json` → `scripts/content/jp-city/fable_roofs.py`가 `bake_inaka` · `jp_regions_pack` · `buildings` 코드 그림 위에 덮는다(코드 그림 해시가 바뀌면 굽기 중단).
- **관문·칸 번호**: **3/4 관문 미통과 — 오너 면제** 묶음 `fable-redraw-roofs-jp-city-2026-11-12`(`bundle`·`shared`, 스토어 미개방). 바뀐 칸 260개는 새 자리 키(`…@r<해시>`)로 끝에 덧붙여(20,199 → 20,459) 기존 맵 호환을 보존한다.

## 구성기 · 시골(`jp-inaka`) · 대나무 · 숲 팩 핵심 규칙 (요약)

상세 설계·배선·좌표는 `openwiki/jp-city.md`에 있으며, 하네스·재작화 작업 시 반드시 지켜야 할 계약만 남긴다.

- **거리 구성기 (`planJpCityStreet`, `src/project/jpCityStreetComposer.ts`)**:
  - 수정 후 `bun scripts/qa/jp-street-probe.mts --out <폴더> --from N --seeds N` (`NOMARK=1`)로 적대적 시각 QA 1판을 수행한다.
  - 대지 바닥은 맵당 하나(자갈 참배길), 잔디는 담·생울타리 안 앞마당(폭 4+)에만, 광장 빈터에 풀 조각 금지, 옥상 간판(`roofsign.*`)은 3층+·폭 6+ 구획당 하나 + 글자 필수, 전선 없는 단독 전봇대 금지.
- **일본 시골 (`jp-inaka`, `inakaCountrysideComposer.ts` · `scripts/content/jp-inaka/bake_inaka.py`)**:
  - 시골 팩 50장(키트 31 · 바닥 그룹 16 · 대나무 3)은 `bake_inaka.py --bake`가 `object_gate.require_all(context='bundle')`을 우회 없이 강제한다(R14 Opus VQA 영수증 `harness-data/jp-inaka/vqa-r14/`, 18323 위임 허용 `inaka-handpixel-r14`).
  - 배치 규칙: 전선 높이는 전봇대 높이(`jp-pole-wood` 9칸 / `jp-pole` 10칸) 연동, 2×4 망루·자전거는 전봇대 열(x..x+2) 회피, 개울은 2줄 이상 좌우 굽이침, 다랑논 논·돌담 동쪽 끝 정렬.
- **3/4 깊이 지붕·탈것 (`houses/depth34.py`, `vehicles/{cars,heavy}.py`)**:
  - `depth34.townify()`로 상점가 妻入り(`gable_front_top`)·평지붕 사방 난간(`flat_top`)·지붕 높이 상한 `cap_roof()`(절대 36줄, 단층 최소 24줄) 적용.
- **대나무 공용 문법 (`scripts/content/jp-city/blocks/jp_regions_pack.py`)**:
  - `bamboo_culm` · `bamboo_spray` · `bamboo_plume` · `bamboo_grove_art` 공용 함수를 `jp-inaka` 등 다른 팩에서도 import해 화풍을 통일한다(`jp-rg-bamboo-grove`, `-grove-b`, `-clump`; `regionComposer.ts` `bambooVariant` 50%/32%/18% 혼합).
- **숲 팩 (`jp_forest_r4` · `jp_forest_r3` · `jp_forest_pack`)**:
  - `TreeComposerDef`(`src/project/defaults/treeComposer.ts`, 1층 숲 바닥 오토타일 `jp-forest4-bl` + r6 접지 그림자)와 `AutotileGroup.phaseVariants`(`autotileEngine.ts`)가 엔진에 구현되어 있으며, 숲 그림 시트 굽기는 3/4 관문 보정까지 보류 상태다.
