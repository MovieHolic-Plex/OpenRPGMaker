# 일본 도시 번들 타일셋 (jp_city)

modern3 팔레트(154색) 손 도트로 그린 일본 도시(상가·주택·역·신사) 칸을 48열 시트로 구운 번들 칩셋. 새 프로젝트가 처음부터 갖고, 기존 프로젝트는 로드할 때 심긴다.
**`modern_city`(`oprn-modern`, 도쿄풍 합성 도시 통그림 키트)와 별개 번들이다.** 칸 번호·시트·키트·팔레트 규칙이 서로 다르고 섞지 않는다.

## 식별자

| 항목 | 값 |
|---|---|
| 타일셋 id | `jp_city` |
| 텍스처 키 | `tex_jp_city` (접두 `tex_` 제거 규칙과 같아 `bundledTilesetIdForAsset` 에 분기 없음) |
| 계열 | `oprn-jp` (라벨 "일본 도시(도트)", `src/project/tilesetFamily.ts`) |
| 이름 | 일본 도시 · 상가·주택·역·신사 (도트) |
| 시트 | 16px 칸, 한 줄 96열(2026-10-08 에 48 → 96), 높이 ≤ 8192px(2026-11-14 에 4096 → 8192 — `bake_lib.MAX_H`, WebGL 최소 보장 텍스처 크기 안이고 `modern_city` 굽기 단언과 같은 값. 열 수는 그대로라 칸 번호는 안 바뀐다. 49,152칸까지) |
| 조립 부품·오토타일 그룹·참고문서 id 머리 | `jp-` (번들 소유) |

## 파일

- 정의 모듈 `src/project/defaults/jpCity.ts` — `createJpCityTileset`, `ensureJpCityTileset`, `ensureJpCityReferences`, `isJpCityTileset`.
- 굽기가 만드는 파일(굽기 담당 소유): `public/assets/jp-city/jp-city-chipset.png`, 시트 메타 `src/assets/jpCitySheet.json`(`count`, `tilesPerRow`), 정의 `src/assets/jpCityTileset.json`(`name`·`tileSize`·`passability`·`priority`·`terrain`·`tileMeta`·`tileGroups`·`autotileGroups`·`animationStrips`·`structureKits`), 굽기 스크립트·소스 `scripts/content/jp-city/`, 자리 키 핀·출처 `tiledata/jp-city/`.
- 참고문서 `src/assets/jpCityReferences.json` (`TilesetReferenceCategory[]`, 이미지 바이트 없음 — `/assets/jp-city-references/*.png` 경로만). 15용도 145쪽·그림 267장 (2026-10-13 재굽기: 거리 시설에 하천·다리·철도·일체형 정면 143종·지붕·옥상 키트 추가, 계획 단계 철도는 「아직 연결 안 됨」 표시). `createJpCityTileset` 이 들고 태어나고 `ensureJpCityReferences` 가 기존 프로젝트에 채운다. 굽기·검증은 아래 「AI 참고문서」 절.
- 배선: `src/assets/bundled.ts`(시트 import·항목·`bundledChipsetFrameCount`), `src/assets/bundledChipsetGeometry.ts`(열 수), `src/project/defaults/defaultAssets.ts`(`ensureBundledTilesets` 기존 사본 블록·`bundledEasyRpgTilesetBase`; 새 프로젝트는 `defaultTilesets()` 가 번들 목록을 돌며 자동 포함), `src/project/tilesetFamily.ts`, `src/project/tilesetHarness/combinedTown.ts`(RM2k3 투명 칩 보정 제외), `test/projectDefaultsSuite4.test.ts`.

## 굽기 규약 (TS 가 기대하는 것)

- 칸 번호는 덧붙이기 전용(자리 키 핀: 같은 번호에서 그림만 바뀌고 새 칸은 끝에 붙는다). `bake_jp.py` 는 `pins.json` 이 `origin/main` 핀을 그대로 품지 않으면 굽기 전후에 멈추고(`bake_lib.base_pin_problems`), `ci-fast` 는 `check-pins.mjs --base HEAD~1` 로 감시한다.
- **사용자 프로젝트 핀 복구 (`src/editor/jpCityPinRepairDialog.ts`, `src/assets/jpCityPinEras.json`):** 2026-10-14~18 핀 이동 사고 기간에 저장된 맵은 자동 이주하지 않고, 편집기 맵 목록 우클릭 **「jp_city 칸 번호 복구」** 로 미리보기 후 수동 적용한다(`backups/` 백업 + Undo 1단계 + `meta.oprnJpCityPinRepairs` 멱등 기록; 표 굽기는 `maps/bake-pin-eras.mjs`).
- **키트 모양 변경 시 새 자리 키:** 건물 키트는 `tiledata/jp-city/buildings-shapes-v1.json` 과 폭×높이가 다르면 `@폭x높이` 를 붙여 옛 번호·그림을 보존한다.
- 조립 부품·오토타일 그룹 id 는 반드시 `jp-` 로 시작해야 번들 갱신이 소유를 인식한다. 정의 JSON 의 필수 키는 `modernCityTileset.json` 과 동일하다.

## 이야기 기물 1종 (2026-11-12, 블록 `story_objects`) — 3/4 관문 미통과 · 오너 면제

게임이 바랐는데 그림이 없던 **샘(돌 수반)** 을 시트 끝(20459~20462, 칸 20463 · 키트 1574)에 덧붙였다. **이 그림은 3/4 관문을 통과하지 않았다** — 오너 면제 묶음 `fable-oneshot-2026-11-12`(`harness-data/object-gate/waivers/`)가 그림 화소 해시·종류에 묶여 번들 출구만 연다. 스토어로는 나가지 않는다.

| 키트 | 무엇 | 크기 · 놓는 법 | 칸 | 막힌 칸 | 관문 종류 |
|---|---|---|---|---|---|
| `jp-spring-basin` | 샘(돌 수반 샘물) | 2×2 · prop | 20459~20462 | 네 칸 | container |

- 목록·그림: `tiledata/jp-city/objects/spec.json`(이름·크기·막힌 칸·찾는 낱말·놓는 규칙) · `pieces/jp-spring.png`. **그림은 한 화소도 바꾸지 않는다** — 블록은 PNG 를 그대로 칸으로 자른다(코드 그림이 아니다). 이 그림의 22색은 모두 modern3 ∪ 일본 팔레트 계약 색 안이고 계약이 옮기는 색이 없어서, 굽기의 야외 칸 계약 맞춤(`contract_remap`)을 거쳐도 화소가 그대로다(검사 `test/editorToolsSuite3.test.ts` `jpCityStoryObjects` 가 시트 칸과 원본을 대조한다). 계약이 옮기는 색을 쓴 그림을 더하면 화소가 바뀌어 면제가 풀리니, 그런 그림은 여기에 넣지 않는다.
- 블록 `scripts/content/jp-city/blocks/story_objects.py`(`BLOCK_ORDER` 끝): 번호 핀 키 `story_objects/<id>/<x>.<y>`, 묶음 `jp:story-objects`. 이미 있는 `jp-lot-spring` 은 놀이터 스프링 놀이기구다 — 물이 솟는 샘은 `jp-spring-basin`.
- 출구 검사는 관문 자신의 규칙 하나다: 블록의 `pictures()` 가 그림마다 `object_gate.refusal(그림, kind, context='bundle')` 을 묻고, None 이 아니면 굽기 전체가 멈춘다. 둘째 규칙은 없다(`gate_kinds.enforce()` 는 street_hand 키트만 본다 — 그대로다).
- 조수가 찾는 길: 키트 이름·태그(`words` — 샘·샘물·돌 샘·돌 수반·약수터·물이 솟는 돌 샘). v2 코드에 낱말 목록은 없다. `list_tileset_objects` 는 이 칩셋 키트를 돌려주지 않는다(전부터). v2 `draw_object` 는 낱말로 짚는다.
- 참고문서: 용도 `jp-story-objects`(문서 1·그림 3 — 사전·순서·6×5 자갈 조립 예제 전체 배열·정상/오류 그림). `python3 scripts/content/jp-city/refs_story.py`(문서 틀은 칩셋 공용 `scripts/content/story-objects/refs_lib.py`), 그림 `public/assets/jp-city-story-references/`, 저장본 `tiledata/jp-city/objects/refs/`.
  **`bake_refs.py` 는 2026-11-12 main 에서 이미 멈춘다**(322줄 `REGION` 미분류 칸 19577… — 그 스크립트를 마지막으로 돌린 뒤 덧붙은 블록의 칸). 그래서 이 용도는 `refs_story.py` 가 JSON 에 따로 넣고, `bake_refs.py` 끝에는 이 용도를 다시 붙이는 줄만 넣어 두었다(그 스크립트가 다시 돌게 되면 쓰인다 — 지금은 실행해 보지 못했다).
- 탐침(모델 없음): `bun scripts/content/story-objects/probe.mts jp_city <out> --base-sheet <고치기 전 시트>` — `compose_jp_city_street`(residential, 씨앗 1) 공원 잔디에 v2 `place_object` 로. 화면 증거 `verify-shots/jp-city-story-objects/`.
- 기존 저장본: 이 칩셋 끝에 다른 칩셋 그림을 붙여 쓴 프로젝트는 `settleThemeBundleTail`(`openwiki/runtime-project-schema.md` 「시트 끝에 칸을 끼운 번들」)이 이식 꼬리를 새 번들 끝 뒤로 밀고 키트를 채운다.

## 기존 프로젝트 갱신 규칙

`ensureJpCityTileset` (`modern_city` 규칙 복제 + 오토타일 보존 개선):

- 열 수가 같고 칸 수 <= 번들: 같은 시트의 옛 굽기 — 번들 소유 칸 표(`count`·`passability`·`priority`·`terrain`·`tileMeta`·`tileGroups`·`animationStrips`)를 새 굽기로 바꾼다. **오토타일 그룹과 조립 부품은 `jp-` 항목만 번들 것으로 바꾸고 저자가 더한 것(다른 id)은 보존한다**(`modern_city` 는 오토타일 그룹을 통째로 교체한다). 맵·저작 참고문서는 건드리지 않는다.
- 칸 수 > 번들(더 새 번들에서 저장): 줄이지 않는다.
- 열 수가 다름: 다른 시트로 보고 칸 표를 통째로 바꾼다(저자 항목 포함).
- 변경 감지 요약은 층·통행 + `tileGroups` 개수 + `jp-` 오토타일 수 + 애니메이션 수 + `jp-` 키트 수다. 저자 항목은 세지 않는다(세면 로드마다 다시 갱신한다). `tileGroups` 는 번들이 통째로 소유한다.
- `ensureJpCityReferences`: `jp-` 문서·그림만 번들 것으로 바꾸고 빠진 용도는 덧붙인다. 저자 문서·공유 포인터(`referenceSourceTilesetId`)는 건드리지 않는다.

## 행인·팔레트

- 행인 `person.*`(Actor1 프레임)은 번들에서 **제외**한다. Actor1 은 타일이 아니고 출처·라이선스가 불확실하다.
- 새 칸의 색은 modern3 팔레트(`tiledata/atlas-pick/palette/modern3.pal`) 안이어야 한다. modern4(modern_city 쪽)로 확장하지 않는다.
- **일본 로케일 팔레트 계약**(`src/editor/jpCity/paletteContract.ts` → `bun scripts/content/jp-city/export_palette_contract.mts` → `tiledata/jp-city/palette-contract.json`): 6계열 × 재료 3~4개. 바깥 칸(실내·던전 블록 제외)은 굽기에서 퇴출 램프 색이 계약 색으로 옮겨지고, 허용 색 = modern3 ∪ 계약 색(`bake_jp.py`·`bake_inaka.py`).
  - **2026-10-20 사용자 결정: 「재료당 5단」 제한을 푼다.** 재료는 핵심 5단(`steps`, 뜻 불변 — 시간대 단 이동·퇴출 램프 짝·`jp_regions_pack` 의 단 번호) 위에 버들항식 **확장 램프** `ramp`(6~10단, 핵심 5단을 순서대로 품는다)와 **하위 램프** `subRamps`(3~10단, 같은 재료의 다른 결)를 가질 수 있다. JSON v2 의 `ramps` 가 이름 붙은 램프 전부를 펼친다: `<재료>`(핵심) · `<재료>+`(확장) · `<재료>/<하위>`. jp_city 와 시골 팩(`jp_inaka_pack`) 모두 적용.
  - 처음 넣은 것: `pine_bamboo+`(9단) · `pine_bamboo/sunleaf`(9단, 그늘 청록 → 빛 연두로 색상이 도는 버들항 숲 실측 램프, 채도 ≤ 0.49) · `pine_bamboo/culm`(대 줄기 7단) · `moss+`(7단) · `aged_cedar/bark`(나무껍질 7단) · `sakura_petal+`(벚나무 숲 9단) · `autumn_maple+`(단풍 숲 9단). 쓰는 곳: 숲 팩 `jp_forest_pack`(`openwiki/harnesses/jp-city.md` 「이어지는 숲 팩」). 새 재료 결이 필요하면 같은 자리로 더한다 — 램프 밖 낱색은 여전히 금지.
  - 검사 `validateJpPaletteContract()`(내보내기가 부르고 실패하면 JSON 을 안 쓴다): 핵심 5단 · 확장 6~10단·핵심 포함 · 하위 3~10단 · 단마다 밝기 증가 · 채도 ≤ 램프 상한 ≤ 0.50. 정규화(`nearestContractColor`)는 핵심 5단 색만 본다 — 확장 전에 구운 칸의 정규화 결과가 그대로다.

## M3 건물 조립 도구 (`build_jp_city_building`)

가변 폭·층수 상가 건물을 부품 사전(`scripts/content/jp-city/bake_spec.py` → `src/assets/jpCityBuildingSpec.json`, `--check` 검증) + 순수 조립기(`src/editor/jpCity/builder.ts`) + 도구(`src/editor/tools/jpCityTools.ts`: `list_jp_city_building_parts`·`build_jp_city_building`)로 짓는다. 오류가 하나라도 있으면 맵을 바꾸지 않는다.

- **조립 규칙:** 폭 최소 3칸(왼쪽 끝 1 + 모듈 반복 + 채움 + 오른쪽 끝 2). 위→아래: 지붕/옥상 간판 → 윗층들(각 2줄) → 처마 → 1층(3줄). 문(`door.*`)은 1층 위 부착물(접근칸 = 문 바로 아래 1줄). L자 `wing` 별채는 오른쪽 5px 그림자를 생략(`SHADOW_OMITTED`). 한 칸에 3·4층 위층 3장 초과나 창 위 부착물 겹침은 `DECO_CLASH`.
- **오류 코드:** `TOO_NARROW` · `ROOF_ORDER` · `FLOOR_PAIR` · `NO_DOOR` · `DOOR_NOT_BOTTOM` · `DOOR_BLOCKED`(접근칸 고립 <6칸) · `DECO_CLASH` · `UNKNOWN_PART` · `DOOR_OUT_OF_RANGE` · `DECO_OUT_OF_RANGE` · `OUT_OF_MAP` · `BAD_INPUT`.
- **증명·변조:** `node scripts/content/jp-city/diff_builder.mjs` · `tamper_builder.mjs`.

### 조수 연결 (`src/ai/jpCityPolicy.ts`)

- `plainTurn.classifyPlainPiTurn` 에서 시대 테마 다음, 버들항·`modern_city` 앞에 둔다. 대상 맵이 `jp_city` 이거나 칩셋 이름(`jp_city`·`oprn-jp`)·일본 상가/거리를 말하면 `formatJpCityNote` + `JP_CITY_EXPOSED_TOOLS` 를 붙인다.
- `buildPiAgentSystemPrompt` 는 항상 짧은 포인터 줄을, 범위에 `jp_city` 맵이 있으면 `compose_jp_city_street` 우선 + `link_jp_city_interior` 실내 연결 지침을 붙인다. `describesCityStreet` 는 `jp_city` 맵이 있는 프로젝트에서만 허용한다.
- 조수 스킬 원본 `assistant-skills/jp-city-building-authoring/SKILL.md`. 테스트 `test/editorToolsSuite3.test.ts` (`jpCityAssistantWiring`).

## 구 건물·거리 블록 (`buildings` · `street_hand` · `school` — 참고)

- 옛 손 도트 건물(`jp-bldg-*` 69종, `blocks/buildings.py`)은 아래 `fable_city` 새 건물 67종(`jp-bldg-f-*`)으로 대체되어 `ai.supersededBy` 가 붙는다(학교·체육관·유치원·주유소·시장·공장·창고·마치코바 8종과 `jp-school` 블록 33종은 유지).
- 옛 거리 시설(`blocks/street_hand.py`) 중 전봇대·전선(4층)·노면 표시(2층)·거점(`jp-torii`·`jp-school-gate`)은 유지되나, 3/4 관문 불합격 키트(`jp-bwall-*`·`jp-bwallf-*`·`jp-rail-fence`·`jp-rail-signal`·`jp-tsukigime`·`jp-pole-guy`)는 제외되었다.
- 예제 맵 장소: `jp-city-town-96x80`(`maps/town.mjs`), `jp-city-school-68x48`(`maps/school.mjs`, 25m 수영장·트랙·정문).

## 적대적 검증 관문 (`scripts/content/jp-city/gate/adversarial_gate.py`) — 2026-10-07

`run --stage S --files … --focus …` 가 `claude -p --model opus --effort medium` 검수자에게 파일·그림을 주고 「통과시키지 않을 이유」를 찾게 한다. 판정은 `tiledata/jp-city/gates/<stage>.json` 에 **파일 sha256 과 묶여** 남고, blocker·major 가 0 이어야 통과. `check --stage S` 는 판정 뒤 파일이 바뀌었으면 실패 — `kitmap.mjs --publish` 가 이것을 부른다(안 통과면 게시 거부, `SKIP_GATE=1` 은 비상구). 단계: `vehicles`(통과) · `school`(8회차 통과) · `transit`(진행 중).
- 관문 파일 목록에 공용 코드(`kitmap.mjs`)가 들어 있으면 덧붙이는 변경 하나로도 판정이 무효가 된다 — 실측: 학교 7회차 통과 뒤 kitmap 에 옵션을 더해 8회차를 다시 돌렸다. 공용 코드를 고치기 전에 관문을 먼저 끝내거나, 고친 뒤 다시 돌린다.
- 동시 실행은 Opus 3개까지(사용자 허용). 검수자가 큰 그림을 통째로 읽어도 되지만 **작업자(그림 고치는 에이전트)는 1000px 넘는 PNG 를 통째로 Read 하면 컨텍스트가 넘쳐 죽는다**(실측) — 크롭만 읽게 지시한다.

## kitmap 공용 검사기 (`scripts/content/jp-city/maps/kitmap.mjs`)

예제 맵 생성기 공용: `stamp`/`put`(발 기준)/`tryPut`(빈 자리만) · `fillL1` · `addLane`+`shapeLanes`(생활도로 오토타일) · `railLine` · `fenceLine` · `groupLine`(3층 오토타일 선, 마스크 감사) · `groupLineL2`(2층 투명 오토타일 선 — 점자 블록) · `edgeMarks`(側溝+흰 선) · `stampL2` · `poleRow`(전봇대 동적 계획) · `finish`(검사·출력) · `publish`.
- 검사: 문(entrance) 접근칸 도달 · **입구 anchor 칸 도달**(수영장·역 계단) · 막힘 칸 엔진 일치 · 겹침 0 · 오토타일 마스크 · 빈칸. `report.ok` 가 전부 묶는다.
- 빈칸(사용자 규칙 map-emptiness-gate): `bare` 에 준 **바탕 칸만** 빈칸(길·포장·고무 칩·물은 목적 있는 바닥), 1~3층만 본다(4층 전선은 공중), `emptyIgnore` 사각은 분모에서 빼고(운동장), 17×13 창 중 셀 수 111 미만은 건너뛰고 수를 `skippedWindows` 로 보고, `emptinessMax` 를 넘으면 ok=false.
- `finish({events, transit})` 로 이동 이벤트·탈것 노선을 맵에 같이 쓴다.

## 탈것 · 노면전차 · 지하철 (`mapTransit.ts` · `playSceneTransit.ts`)

- **그림·데이터:** `public/assets/jp-city/vehicles/<id>.png` 14종(`src/assets/jpCityVehicles.json`, 동쪽행 버스는 문이 왼쪽 면이라 `right_open` 없음). 저장은 `GameMap.transit = { routes: MapTransitRoute[] }` (`src/project/mapTransit.ts`, 좌측통행 `laneOffsetFor`).
- **시뮬레이션 (`createTransitSim`/`stepTransitSim`, 1/30초 고정 걸음, 진입 시 90초 warmup):**
  - 앞차와 1칸 간격, 정류장 `waitSec` 정차·문 열기, 엇갈린 방향 교착만 6초(`STUCK_RELEASE_SEC`) 후 해제.
  - **사람 양보·정지선·안착:** `playerBlocksCell` 이 주인공·자율 NPC 칸을 검사하고 `laneShift` 가 들어간 `transitGroundRect` 로 앞 2칸과 건널목 구역(`crossZoneOf`, 정지선 간격 `STOP_LINE_GAP=2`)에 사람이 있으면 선다. 진입 후 첫 30프레임(`TRANSIT_SETTLE_FRAMES`)은 `transitClearPeople` 로 행인과 겹친 차를 정리한다.
  - **장면 제어 열차:** 노선 `callSwitch`(켜질 때만 출발)·정류장 `departSwitch`(켜지면 `DEPART_DOOR_SEC` 1.5초 내 출발)를 `stepTransitSim(..., switchOn)` 으로 구동한다.
- **도구·UI·블록:** `src/editor/tools/transitTools.ts`(`inspect_map_transit`·`set_map_transit`, `at:"center"`, 순수 `src/project/transitAuto.ts`, 2층 노면전차 레일은 차도 띠에서 제외) + 맵 설정 「탈것」 탭(`renderTransitTab`).
- **노면전차 거리·지하철역 (`blocks/transit_street.py` · `transit_station.py`):** 안전지대 섬(`jp-tram-stop`)은 3/4 시점 가림 때문에 두 방향 모두 궤도 남쪽. 키 큰 기물(센터 전주·보행 신호기)은 `foot-dy:N` 태그로 발밑 줄 기준 깊이 정렬(`characterDepth.ts` `tileFootRowsBelow`). 예제 `maps/station.mjs` · `maps/tramstreet.mjs`, 런타임 QA `scripts/qa/runtime/transit.probe.mjs` · `scripts/content/jp-city/qa/tram-street.probe.mjs`.

## 일본 집 실내 · 가게/공공 실내 · 문 잇기 (`interior_*` · `jpHouseBlueprint.ts`)

판타지 손 도트 실내(`atlas_biome_interior`)와 같은 조립기(`HAND_INTERIOR_SPECS.jp_city`)로 `build_hand_interior_room({tileset:"jp_city"})`·`list_hand_interior_parts` 를 구동한다.

- **블록·사양:** `blocks/interior_{shell,entry,washitsu,ldk,wet,bed,doors}.py` + 2묶음 `interior_{konbini,food,shop,public,home2}.py` → `bake_interior_spec.py` → `src/assets/jpInteriorSpec.json`(가구 220·바닥 18·벽면 11·탁자 5·탁상 44; 널 마루는 `lay: "rowShift"`). 분류 정본은 `scripts/content/jp-city/interior/categories.py` 한 표.
- **2층 단독주택 청사진 (`src/editor/handInterior/jpHouseBlueprint.ts`):** `composeJpHouse1F/2F(spec, seed)` 가 1·2층 같은 3×2 격자(1층 18×20, 2층 18×18, 계단 1층 (10,9) ↔ 2층 계단통 (10,8))로 짓는다. `blueprintComposers.ts` 가 `jp-house-1f`/`2f`·`house-1f`/`2f`·`jp_house` 를 가로챈다. 검사 `qa/jp-house-blueprint.mts --seeds 1-60`, 정본 예제 검사 `qa/check-interior-examples.mts`.
- **방문·옆문·다층 가져오기:** 가로 칸막이 1칸 틈 `door`(`door-open-*`·`fusuma-open`, `door-not-in-gap`), 세로 칸막이 3줄 틈 `sidedoor`(`door-side-*`, `sidedoor-not-in-gap`), 현관 문턱 `genkan-door`. `importReferenceScene` 은 같은 타일셋의 층간 이동 맵을 `scene.floors` 로 묶어 한 번에 가져온다.
- **거리 문 잇기 `link_jp_city_interior` (`src/editor/tools/jpCityInteriorLink.ts`):** 문 앞 접근칸(문 아래)에 진입 발판, 실내 맨 아래 줄 1~4칸 통행 덩이에 퇴장 발판(`interior-exit-ambiguous`/`too-wide`/`no-interior-exit`, `no-interior-landing`). 여러 층 장소는 1층에만 잇는다. 런타임 QA `scripts/content/jp-city/qa/door-link.probe.mjs`.

## 지면 오토타일은 맵 밖을 같은 재료로 센다 (2026-10-20)

- 증상: 모든 jp_city 맵 둘레에 회색 톱니(맵 밖을 다른 재료로 세어 고른 가장자리 그림). 출처 `~/claude-viz/jp-inaka-countryside-1.html` F1.
- 원인: 지면 8방 7세트(`jp-sidewalk-curb`·`jp-lane-road`·`jp-lawn-dirt`·`jp-gravel-lawn`·`jp-plaza-pave`·`jp-water-pond`·`jp-water-canal`)가 `edgeConnects:false`·`outsideConnects` 없음이었다. 그때 `rmTypeExpander.ts resolveAutotile`(`fill_region` 도구·조수·예제 구성기 경로)은 `outsideConnects` 만 읽었어서 둘 다 켰다(beodeul_city 와 같음, `build-beodeul-city.py` 301~306). **2026-11-07 부터 `resolveAutotile` 은 붓 엔진과 같은 규칙(neighborhood·`edgeConnects||outsideConnects`·phaseVariants·interiorVariants)을 쓴다** — 두 플래그 중 하나만 켜도 된다. 근거·측정은 `openwiki/editor-ai-tools.md` 「오토타일 재성형은 붓과 한 규칙」.
- 수정: `blocks/autotiles_ground.py` 에서 두 플래그를 켜고 `jpCityTileset.json` 을 굽는다. `jpCity.ts` 의 `shapeSignature` 에 플래그 지문(`edgeBits`)을 넣어 기존 프로젝트의 타일셋 사본이 갱신되게 했다. 선형 4방 10세트는 그대로(맵 끝 벽·차선이 밖으로 새지 않게). 그림·간판 글자는 안 바뀐다. jp_city_interior 는 별도 타일셋이 아니라(실내 맵도 `jp_city` id) 같이 고쳐진다.
- 이주가 필요한 이유: 맵은 변형 타일 번호를 **구워서** 저장하고 엔진은 칠하거나 도구를 쓸 때만 이웃을 다시 센다(렌더 때 재계산 없음). 타일셋 플래그만 고치면 저장된 맵 둘레 톱니가 남는다. `src/project/defaults/jpCityEdgeMigration.ts` `reshapeJpCityMapBorders` 가 `store.ts normalizeCurrentProject`(`jpCityEdgeConnect`)와 헤드리스 `normalizeHeadlessProject` 에서 돈다.
- 이주 규칙: 둘레 한 줄 칸만, **맵 밖 방향 비트만** 바꾼다(현재 그림이 뜻하는 이웃 모양 + 맵 밖 = 같은 재료 → 사전에서 다시 고름). 둘레 칸을 이웃에서 통째로 다시 세면 안 된다 — 구성기가 안쪽 칸에 "꽉 찬" 잔디를 그대로 두고 그 곁에 개울·길을 나중에 올리므로 둘레만 엄격히 세면 회색 가장자리가 새로 생긴다. 안쪽 칸·저자가 둔 다른 칸은 안 건드리고, 같은 입력엔 같은 결과(멱등)다. 공개 지역 스냅숏(`public/assets/region-references/jp-city-*.oprn.json`)은 둘레가 대부분 비그룹 칸이라 결함도 이주 변화도 없고, 생성기 출력(`maps/*.mjs`)은 다시 굽지 않는다.
- 증명: `bun scripts/qa/jp-inaka-showcase.mts --old-edge --out <dir>` 는 옛 플래그로 구성한 맵을 저장→이주 후 `<장면>.migrated.png` 를 낸다. 6장면 모두 이주본이 새 구성과 화소 단위로 같고(차이 0) 두 번째 패스는 변화 없음.

## 실제 거리 조사 (2026-10-06)

`tiledata/jp-city/research/` — 상점가·역 앞·요코초 / 주택가 생활도로·가로 시설 / 건물 유형별 치수 / 도트 게임 선례 웹 조사 4편(출처 URL)과 요약 `README.md`(축척 1칸≈0.9~1m, 「일본」 신호 우선순위·흔한 실수, 블록 구성, 현재 번들 대조, 다음 작업 순서). 새 건물·소품·거리 키트를 그리기 전에 먼저 읽는다.

## AI 참고문서 (10용도 · 61쪽 · 그림 167장)

계약 `tiledata/AI-REFERENCE-CONTRACT.md` 8항목을 모두 채운 번들 소유 참고문서다. 범위는 **지금 있는 부품만**(오토타일 17세트 · `build_jp_city_building` · 도로 키트 29 · 상가 키트: 레시피 25·문 9·소품 142 · 손 도트 건물 77 · 손 도트 거리 시설 60)이다. 공원은 전용 키트 없이 소품(나무·놀이기구·벤치)으로 짓는다.

| 용도 id | 쪽 | 그림 | 내용 |
|---|---|---|---|
| `jp-start` | 3 | 3 | 읽는 순서·층과 통행·실행 순서 · 칸 번호 영역 지도·거리 칸 사전 · 그룹 사전 |
| `jp-autotile` | 18 | 51 | 사용법·도구 행렬 + 17세트 문서(마스크 사전·입력→전체 배열→그림·오류 2건) |
| `jp-building` | 11 | 42 | 도구 사용법·부품 사전·완성 예제 25(전체 배열·그림)·변조 B1~B11 |
| `jp-road` | 7 | 12 | 키트 사전 29 · 팔 오프셋 공식·정답 조립·오토타일 이음 한계 · 오류 3건 |
| `jp-shop` | 5 | 15 | 레시피·문·소품 사전(칸 번호 전체) · 문 앞 접근칸·오류 3건 |
| `jp-buildings-hand` | 5 | 13 | 손 도트 건물 77종(단품 69·상점가 줄 8, 셔터 가게는 출입구 없음) 쓰는 법·통행·줄지어 세우기 · 분류별 사전(칸 번호 전체·도달) · 정답 조립 3(상점가 단품·주택가·벽 맞댄 줄 키트) · 오류 2(`door-access-blocked`·`wall-overwritten`) |
| `jp-street-hand` | 3 | 9 | 손 도트 거리 시설 60종: 층(전봇대·전선 4층·노면 2층)·전봇대/전선 공식(전선 x = 전봇대 x + 3)·생활도로 노면·집 앞 담 · 사전(칸 번호 전체·`layer`·`rules`) · 정답 조립 1(전체 1~4층 배열) · 오류 3(`upper-overwritten`·`pole-arm-overwritten`·`door-access-blocked`) · 엔진 실측 `engine_dump.mts` 의 `streetHand` |
| `jp-school` | 3 | 10 | 손 도트 小学校 33종: 층(트랙 선 2층)·배치 순서·빈칸 규칙 · 사전(칸 번호 전체) · 예제 맵 jp-city-school 전체 1~4층 배열 · 오류 3(`overlay-in-base-layer`·`door-access-blocked`·`anchor-blocked`) |
| `jp-transit` | 3 | 10 | 탈것 14종·노면전차·지하철: `set_map_transit` 쓰는 법·좌측통행 칸 규칙·정류장·도구 거절 코드 · 키트 사전(거리+역) · さくら町駅 콘코스·승강장 전체 배열과 지하철 노선 · 탈것 도감·실제 런타임 화면 · 오류 2(`fare-gate-bypass`·`anchor-blocked`) |
| `jp-errors` | 3 | 1 | 코드 → 문서·그림 지도 · 변조 좌표 전체표 · 엔진 판정 대 정의 층 설명 정정(전/후) |
| `jp-buildings-f` | 3 | 5 | 새 건물 67종(탑 3/4 시점, `jp-bldg-f-*`): 쓰는 법(다음 x = x + w · 문 열 · 지나는 열) · 사전 2쪽(칸 번호 전체·통행 글자는 정의의 통행·층 표에서 읽음) · 역할별 도감 그림 5장. **따로 굽는다** — `refs_fable.py`(아래 「새 건물」 절). 3/4 관문 미통과 — 오너 면제 |

### 굽는 법 (한 줄)

```bash
npx --no-install tsx --import ./tiledata/jp-city/refs/css-stub.mjs tiledata/jp-city/refs/engine_dump.mts    # 실제 도구·엔진 실측 → refs/engine-results.json (약 8분, 저장소 루트)
python3 scripts/content/jp-city/bake_refs.py                   # 문서·그림·번들 JSON·refs/*.md 사본·refs/check-evidence.json
```

- 문서의 칸 번호·키트 배열·오류 좌표는 **전부 실측**이다: 건물은 실제 `build_jp_city_building`(25예제 + 변조 11건, 오류 때 맵 불변 확인), 오토타일은 `paint_tiles`·`fill_region`·`lay_path`·`stamp_layer_block`, 키트는 `stamp_object`, 판정은 `isPassable`·`passabilityOf`·`tileLayerPolicy().home`·`mapUpperTileDepth`. 손으로 쓴 값 없음.
- `bake_refs.py` 는 쓰기 전에 문서의 키트 배열을 정의와 대조하고(205종), 정의에 없는 키트 id·범위 밖 칸 번호·그림 파일 부재·긴 변 820px 초과·128색 초과를 막는다. 같은 입력이면 같은 바이트(JSON·PNG 해시 두 번 실행 일치).
- 오류 코드(`autotile-stale` `wrong-layer` `road-gap` `arm-misaligned` `overlay-in-base-layer` `door-access-blocked` `back-over-front` `building-in-lower-layer`)는 문서 수준 검사 이름이다. 건물 도구 코드(`TOO_NARROW` 등)만 런타임 코드다. 검사 범위는 구조·층·통행이고 이벤트 실행·미적 품질·모델 성공률은 주장하지 않는다.
- 층 정정(2026-10-03, **정의 정정 완료**): 그룹 `defaultLayer` 와 엔진 칸 홈이 어긋난 칸이 있었다(투명 덧그림 5그룹 74칸 = 그룹 lower·엔진 upper, 소품·육교 8그룹의 아래층 칸 103개 = 그룹 upper·엔진 lower). **엔진이 정본**이다 — 엔진은 커스텀 타일셋의 칸 홈을 칸 단위(`tileLayerHome`: 잠긴 칸의 `defaultLayer`, 아니면 `priority`)로만 정하고 그룹 `defaultLayer` 는 홈 판정에 안 쓴다(칸 쪽 값은 처음부터 엔진과 일치). 그래서 굽기 `bake_lib.derive_group_layer` 가 **그룹 층을 멤버 칸 홈에서 유도**한다(전부 위 `upper`·전부 아래 `lower`·섞이면 `mixed`+`layerHome: perCell`) — 투명 덧그림 5그룹 → `upper`, 소품 7그룹(`street` `green` `gate` `shrine` `stairs` `storefront` `play`)·`underpass-footbridge` → `mixed`. 정의 검사 `group-layer-vs-tile-home` 가 일치를 굽기마다 지키고, `engine_dump.mts` 가 엔진 함수로 다시 잰다(어긋남 0). 칸 번호·시트 PNG·`pins.json`·칸 `priority`/`passability` 는 불변. **동작 변화 하나**: 위층 그룹은 `fill_region` 재료가 아니므로(`tileVocabulary.isFlatFillGroup`) 투명 덧그림 5그룹의 `fill_region`(예: `layer:"2"` 로 깔던 경로)은 이제 `material-not-found` 로 거부되고 `paint_tiles` layer "2" 만 남는다(그룹 `placementRules` 에 적어 둠). 이미 만든 프로젝트의 사본은 형태 서명이 그룹 층을 안 봐 갱신되지 않는다(새 프로젝트부터; 칠하는 결과는 칸 홈이 정하므로 같다).
- 계단 63칸(54 + 지하철역 계단 9, `star` + stair·계단·사다리 태그)은 정정 대상이 아니다 — 엔진이 일부러 캐릭터 아래로 그린다(`characterDepth.isWalkableStairTile`). 처음 어긋남으로 센 것은 덤프의 기대값 오류였고 `engine_dump.mts` 가 이 규칙을 안다.
- 한계(문서에 명시): 도로 키트 칸(3616~)은 오토타일 멤버가 아니라 이음새에서 끊긴다 · 예제 3개(`machiya_izakaya` `L_machiya_annex` `L_flats_lot`)는 도구가 `DECO_CLASH` 로 거부한다 · `stamp_layer_block` 은 3층 오토타일을 재성형하지 않는다 · 투명 덧그림을 layer "1"·"3" 로 칠하면 도구가 3층으로 돌려 놓고 재성형하지 않는다.
- 새 블록·키트 계열을 더하면 `bake_refs.py` 에 용도·문서를 덧붙이고 이 표를 갱신한다. `finalize` 가 **모든 키트가 문서에 나왔는지** 단언하므로 문서 없이 키트만 더하면 굽기가 실패한다(키트 id 접두로 계열을 가르는 정규식은 `jp-prop-` 처럼 **하이픈까지** 써야 한다 — `jp-prop` 만 쓰면 `jp-propane` 이 빠진다).

## 거리 구성기 불변식 · 시설 실내 · 숲 (`compose_jp_city_street` · `paint_jp_forest`)

구 거리 구성기(`jpCityStreetComposer.ts` + `jpCityLotUse.ts` 빈터 채우기)는 아래 「거리 장면 구성기」와 `fable_street` · `fable_city` 로 대체되었으나, 도구 인터페이스(`compose_jp_city_street`)와 다음 계약은 그대로 유지된다:

- **문 도달 검사 (`src/project/walkComponent.ts` `mainWalkComponent`):** `compose_jp_city_street` 는 큰길에서 걸어 닿지 않는 문을 경고하고 건물 이름표에 표시하며, `link_jp_city_interior` 는 해당 문을 `door-unreachable` 로 거부한다(시험 `test/defaultMaps.test.ts` `jpCityDoorReachability`).
- **`avoidProps`:** `avoidProps:["bike"]` 등 지정 키트 마디는 소품 단계에서 건너뛴다(3자 이하 낱말은 마디 전체 일치). 건물 이름표에는 `jp-building`·`composed-layout` 태그를 달아 배치 품질 권고에서 제외한다.
- **시설 실내 6묶음 (`interior_hospital` `hs-`, `interior_school2` `sx-`, `interior_office2` `ox-`):** 핀 15554→15876(관문 보류 19종은 `interior/gate_hold.py` `HOLD`). 예제 5맵(종합병원 1·2층·학교 별관·IT 사옥 1·2층)과 `extract.mts` 방 구성(`program`, 견본 144)을 제공한다. `jpCityPolicy.ts` `jpFacilityOf` 가 사무실·병원·일본 학교 요청을 `jp_city` 시설 실내로 라우팅한다(`fitDoorsToPlan` 은 실내↔실내 계단을 거리 출구 틈으로 옮기지 않는다). 일본 집 보강 8종(`interior_house3`, `tiledata/jp-city/interior/house3/`)은 3/4 관문 보류 상태로 `jpHouseBlueprint.ts` 는 대역을 사용한다.
- **숲 (`paint_jp_forest`, PR #3058):** 1층 숲 바닥 오토타일(`jp-forest4-bl` 잔디 / `jp-forest4-bm` 이끼) + `treeComposer.ts` `composeR4Family(…, 0)`(씨앗 0 고정, 접지 그늘 상시 활성화). `compose_jp_region`·`compose_jp_city_street` 공원·`paint_jp_forest` 세 경로를 공유하며 참고문서 `jp-forest`(`src/assets/jpForestReferences.json`)는 `bake_forest_refs.py` 로 별도 굽는다. 구조 검사 `checkJpForest`.
- **옛 번호 보호 (`bake_jp.py` `Cells._frozen_key`):** 정의 `count` 미만 번호의 화소가 새 그림과 달라지면 키를 `<키>@r<sha8>` 로 바꿔 새 번호를 받게 한다(`old_cells_changed !== 0` 이면 굽기 거절).

## 거리 계단 — 육교·옆 계단·단상·벽 사다리 (블록 `street_stairs`, `BLOCK_ORDER` 끝, 2026-10-22)

- 원본 `scripts/content/jp-city/blocks/street_stairs.py` (코드 손 도트, modern3 잠긴 팔레트, 빛 왼쪽 위). 칸 20071~20129(59칸, 덧붙이기만 — 옛 핀·화소 불변).
  사용자 견본(`.herdr-web-ui/paste-…png`)은 **구조만** 읽었다(두 갈래·층계참·그레이팅). 화소·색을 따거나 커밋·게시하지 않는다.
- 키트 7: `jp-overpass-stair-e/-w`(2×8, 13단 + 2×3 층계참, 가운데 손잡이) · `jp-overpass-deck-red`(2×6 가로 반복: 북 난간·바닥 2줄·남 난간·거더·기둥·그늘) ·
  `jp-side-stair-l/-r`(3×2, 콘크리트 판 4단, 짝) · `jp-stage-platform`(2×4 가로 반복, 나무 마루 + 옹벽) · `jp-wall-ladder`(1×3, 4층 덧그림).
  초록 상판(`kokuban`)은 관문 눈이 12/12 「정면 입면」으로 막아 이번에 넣지 않았다.
- 이름·설명은 모두 «올라가는 계단/사다리 · 들어서는 쪽 · 오를 때 보는 쪽 · 도착»을 적는다. 육교와 옆 계단은 같은 맵 안의 오르내림(`leads: same`, 층 이동 이벤트 없음), 사다리는 다른 맵(옥상)으로 가는 `up`.
- 통행은 칸 방향(`dirs`)으로 굽는다(`bake_jp.py` 의 dirs 패치): 육교 계단 칸은 위·아래만, 층계참 0줄(먼 난간) 막힘, 상판 2줄은 남쪽으로 못 나간다(남 난간),
  옆 계단 0줄은 동서만·1줄(앞면) 막힘, 단상 0줄은 북쪽으로 못 나간다. 엔진 `canMove` 가 나가는 칸·들어오는 칸 양쪽 방향을 다 보므로 옆으로 새지 않는다.
- 3/4 관문: 부품(계단·상판·옆 계단·단상)은 kind `part` 이고 조립 그림 `_gate/jp-overpass-assembled-red.png`·`jp-stage-assembled.png`(kind `structure`)의 영수증이 화소 그대로 덮는다
  (`_gate/assembled.json` → `gate_rooms.EXTRA_MANIFESTS`). 육교 조립·사다리 PASS(미보정 프로필 임시통과), 단상 조립은 눈 4/12 로 REFER → Opus 적대 VQA r24(major 0) 뒤 위임 허용
  (`harness-data/object-gate/vqa/jp-street-stairs.opus-vqa-r24.json`).
- 출하 플레이어 걷기: `scripts/qa/runtime/jp-street-stairs-fixture.mts` → `jp-street-stairs.scenario.mjs`(육교 오르기·층계참 막힘·상판 건너기·내려오기·옆 막힘·옆 계단으로 단상 건너기·사다리).

- **단상 · 옆 계단 한 쌍을 다시 그렸다 (2026-11-16, 오너 «일본 계단은 다시 그려 걍»)**: `jp-stage-platform`(2×4) · `jp-side-stair-l/r`(3×2)와 조립 그림 `jp-stage-assembled`(160×64)가 나무 마루 + 콘크리트 판에서 화강석 판석 단상 + 화강석 돌계단 4단으로 바뀌었다(Fable 5.2 medium, 확장 팔레트). 크기 · 이름 · 시트 칸 번호(20107~20126) · 통행 · 계단 계약은 그대로다. 그림 정본은 `tiledata/jp-city/fable-stairs/`(`sheet.png` 128×64 와 거기서 자른 세 조각) — 블록 `street_stairs.py` 가 그 파일을 그대로 칸으로 자른다(색 맞춤 · 다시 그리기 없음). 이 20칸은 `bake_jp.py` 의 `REDRAW_IN_PLACE` 에 적혀 «옛 번호는 옛 그림» 규칙에서 빠진다 — 옛 그림이 시트에 남으면 일본 도시 팩이 스토어 출구에서 계속 거절되기 때문이다. 이미 깔린 맵은 같은 자리에 새 돌계단이 보인다. 단상 윗면은 보도보다 밝은 큰 판석(32px 조각에 두 장, 조각 이음에 줄눈 없음)이고 뒤 끝 · 계단 바깥 끝에 어두운 선과 안쪽 밝은 테가 있다. 윗면의 왼 · 오른 끝에는 선이 없다 — 가로로 되풀이되는 조각이라 선을 넣으면 이은 자리에도 생긴다(끝 선을 넣으려면 끝 조각 키트가 따로 필요하다). **3/4 관문 미통과 — 오너 면제**(묶음 `fable-jpstairs-2026-11-16`, 감독이 `object-gate owner-waive --manifest tiledata/jp-city/fable-stairs/waive-manifest.json` 으로 기록). 면제가 기록된 뒤 `bake_jp.py` 로 굽는다. 옛 묶음 `owner-jpstreetstairs-2026-11-15` 는 옛 화소에만 닿으므로 새 그림에는 쓰이지 않는다(파일은 기록으로 남는다). 구운 결과(2026-11-16): `redrawn_in_place` 20 · 옛 칸 바뀜 0 · 시트 크기 · 핀 · 키트 색인 동일, 정의 JSON 은 그 20칸의 꼬리표와 키트 셋의 설명만 다르다. `gate_kinds.state` 는 판정 영수증이 아예 없는 새 그림도 면제 기록이 닿으면 `waived` 로 받는다(다른 굽기의 `object_gate.refusal` 과 같은 순서 — 면제 기록이 없으면 «영수증이 없다» 로 거절). `gate_waiver_check.py` 는 지금 `_gate` 화소가 묶음 `fable-jpstairs-2026-11-16` 에 닿는지 본다. 그때 함께 다시 구운 계단 참고 그림(jp_city 38·39)은 2026-11-23 계단 참고 그림 전체 삭제로 없어졌다.

## 거리 장면 구성기 — 조수가 짓는 거리 (2026-11-15)

오너 2026-11-14: «근데 생각해보니까 일본 도시랑 한국 도시는 어떻게할거임 ? 아직 퀄리티가 좀 떨어지는거같은데 .. 오브젝트 수랑 도로 뭐 이것저것»

조수가 짓는 거리(게임 열쇠가 켜진 `compose_jp_city_street` 호출)는 옛 구성기(`jpCityStreetComposer.ts`) 대신 장면 구성기로 짓는다. 열쇠 없는 호출(사람 손 호출·대표작 `shitamachiFourthSeason`)은 옛 배치 그대로다 — 저장된 지도와 대표작이 그 배치에 기댄다.

### 파일

| 파일 | 맡은 일 |
|---|---|
| `src/assets/jpCityStreetKinds.json` | 손으로 쓰는 자료: 바닥 톤 4벌, 거리 종류 10가지, 장면 벌(소품 목록), 옥상 면 |
| `src/assets/jpCityStreetCatalog.json` | 칩셋에서 뽑은 건물·킷 크기 목록. `python3 scripts/content/jp-city/street/catalog.py` 로 다시 만든다(`--check` 는 대조만) |
| `src/project/jpCitySceneKinds.ts` | 자료 읽기와 종류 고르기(`pickSceneKind`) |
| `src/project/jpCitySceneComposer.ts` | 계획(`planJpCityScene`, 순수 함수): 띠·길·구획·쓰임 |
| `src/project/jpCitySceneRows.ts` | 가게 줄·집 줄·뒷골목·뒷마당 |
| `src/project/jpCityScenePieces.ts` | 구획 조각: 공원·신사·작은 사당·코인 주차·공사장·자전거 주차장·빈터·역 앞 |
| `src/project/jpCitySceneStreets.ts` | 길 꾸밈: 하천·다리·육교·횡단보도·전봇대·아케이드 |
| `src/project/jpCitySceneRun.ts` | 계획 실행(담 모양·4층 덧그림·처마 칸 되살리기)과 건물 이름표 |
| `scripts/qa/jp-street-measure.mts` | 측정(모델 없음): 건물·그림 종류·되풀이·소품 종류·도로 몫·죽은 띠·빈 8×6 창·닿지 않는 문 |

### 거리 종류와 고르는 법

| 꼴(style) | 종류 id |
|---|---|
| shopping | `ekimae` 역 앞 상가 · `kawazoi` 강변 상가 · `zakkyo` 잡거빌딩 번화가 |
| residential | `jutaku` 조용한 주택가 · `kawa-jutaku` 강변 주택가 · `tera-machi` 신사 낀 주택가 |
| shitamachi | `roji` 시타마치 골목 · `monzen` 참배길 문 앞 거리 |
| shotengai | `arcade` 아케이드 상점가 · `ichiba` 노천 시장 거리 |

- 종류 하나는 큰길 꼴(연석 차도 · 보도 없는 생활도로 · 보행자 시장 길), 하천, 건물 섞임, 구획 조각, 장면 벌, 바닥 톤을 한 벌로 묶는다.
- 고르기: 꼴에 맞고 요청한 가게 수를 담을 수 있는 종류 가운데 `(게임 열쇠 해시 + 씨앗)` 번째. 같은 게임·같은 씨앗은 늘 같은 거리이고, 게임이 다르면 종류·톤·건물 순서가 다르다.
- 이름으로 고르기: `style` 에 종류 id 를 준다(`compose_jp_city_street({style:"kawazoi"})`, v2 는 `spec.preset` — 예전 이름 `hints.style` 도 받는다). 새 인자는 없다. 열쇠 없는 호출이어도 이름을 주면 장면 구성기로 짓는다.
- v2 빌더(`src/ai/v2/place/builders/jpCity.ts`)는 요청 소품이 다 들어가는 씨앗을 찾을 때 도구가 실제로 세울 계획(같은 열쇠·같은 횡단보도 칸)을 미리 본다. 씨앗이 바뀌면 종류도 돌기 때문에 «강·다리» 요청은 강변 종류에 닿는다.
- 결과 글: 도구 요약 앞머리와 빌더 요약에 종류 이름과 장면 벌 이름을 영어로 적는다(모델이 읽는 글). 도구 `data` 에 `streetKind`·`streetKindName`·`scenes`·`blockUses`.

### 규칙

- 같은 건물 그림은 한 지도에 한 번. 그 분류의 그림을 다 세웠을 때만 20칸 넘게 떨어진 자리에 되풀이한다. 맞는 크기가 없으면 세우지 않고 틈 쓰임(주차 한 칸 · 자판기 줄 · 화단 + 뒤 담)으로 닫는다.
- 가게 줄은 벽을 맞대고(처마 칸 겹침) 집은 제 필지 바닥(흙·잔디·자갈) 위에 담·대문·디딤돌·카포트와 함께 선다. 포장은 길과 보도에만.
- 보도 블록은 게임이 고른 거리 톤에 따라 회색·따뜻한 색·밝은 색 중 한 벌을 이어 깐다. 연석 차도는 기존 아스팔트 원단 한 장을 교차로까지 이어 쓰고, 생활도로·뒷길에는 기존 생활도로 원단에서 잔잔한 칸을 골라 깐다. 맨홀과 가는 갈라짐은 드물게 놓는다.
- 가게 뒤 대지는 뒷마당이다: 건물마다 대지 포장과 다른 바닥(흙·자갈·돌길)을 깔고 빨래 건조대·쓰레기 수거함·물탱크·창고·프로판·실외기·자전거를 둔다. 세로 길에 닿는 끝 필지는 주차 한 칸.
- 키 큰 소품(전봇대·가로등·벚나무·간판 기둥)과 건물 정면에 겹치는 진열대는 4층 덧그림으로 찍는다 — `stamp_object` 는 서 있는 그림이 윗층 칸과 겹치면 거절한다.
- 지은 건물의 문은 모두 큰길에서 걸어서 닿아야 한다(`test/jpCitySceneComposer.test.ts`). 이름표 글 꼴은 옛 구성기와 같아 `link_jp_city_interior` 가 그대로 읽는다.
- 새 건물(`jp-bldg-f-*`)·옥상 기물(`jp-prop-okujo-*`)이 구워지면 `catalog.py` 를 다시 돌리면 건물은 바로 쓰이고, 옥상 기물은 `jpCityStreetKinds.json` 의 `roofs`(건물 id 와 옥상 면 `[dx, dy, w, h]`)에 적은 건물에만 올라간다.

### 실측 (60×48 · 씨앗 1~6 · 꼴 넷 = 24장, 전 = 열쇠 없는 옛 구성기)

| 항목 | 전 | 후 |
|---|---|---|
| 같은 건물 그림 최대 되풀이가 1인 지도 | 0 / 24 | 24 / 24 |
| 소품 종류 45 이상인 지도(최소) | 0 / 24 (20) | 22 / 24 (40) |
| 건물도 기물도 없는 8×6 창(평균) | 11.2~12.3% | 0.3~1.4% |
| 죽은 띠 6% 이하인 지도 | 8 / 24 | 24 / 24 |
| 닿지 않는 문(52×34 포함 48장) | 51 / 769 | 0 / 604 |
| 건물 20채 이상인 지도(최소) | 18 / 24 (18) | 8 / 24 (13) |
| 도로 몫 19% 이하인 지도(최대) | 24 / 24 (17.1%) | 22 / 24 (19.8%) |

건물 수가 준 것은 알려진 한계다: 같은 그림을 되풀이하지 않는데 지금 건물 킷 폭이 7~8칸이라 60칸 줄에 일곱 채쯤 선다. 폭 좁은 새 건물이 구워지면 다시 잰다.

## 새 거리 조각과 규칙 — 블록 `fable_street` (2026-11-15)

오너 2026-11-15 «확대해서 보면 엉망진창인 게 너무많다. 버들항급 퀄리티도 안 되고». 거리의 바닥·소품을 한 손(Fable 5.2)으로 다시 그리고, 구성기가 조각마다 «어디에 서는가»를 자료로 읽어 그 자리에만 놓는다. 건물은 건물 일꾼의 `fable_city`(`jp-bldg-f-*`) — 구워지면 그것만 쓴다.

### 구운 것
- 블록 `fable_street`, 칸 28527~32558(예약 4,032칸 — `bake_lib.RESERVE`), 쓴 칸 1,486. 조각 342종 · 키트 그림 986장(`jp-st-<조각>` 또는 `jp-st-<조각>--<바닥>` — 바닥별 발치 그림자 변형).
- 바닥 무늬 9가족(`jp-st-gnd-<가족>`: pave 보도 블록 · forecourt 앞마당 판 · tarmac 아스팔트(결 둘 — 연석 큰길·주차장) · lane 생활도로 포장 · laneside 생활도로 길가 띠(배수로·흰 선) · alley 골목 돌길 · earth 다진 흙 · lawn 잔디 · water 물), 재료 테(연석·돌 테·배수로 테·잔디 테, 안·바깥 모퉁이), 다리 난간, 노면 표시, 둑(면·갓돌·계단·난간), 경계 줄 8가족(wall·hedge·fence·rail·railcap·guard·barricade·net — 끝·가운데·모퉁이·대문), 서 있는 소품 147종.
- 원본 그림 `tiledata/jp-city/fable-street/sheets/` → `scripts/content/jp-city/street/fable_street_spec.py` 가 `pieces/`·`spec.json`·`index.json`·`src/assets/jpCityStreetPieces.json` 을 만든다 → 블록 `scripts/content/jp-city/blocks/fable_street.py` 가 굽는다. 팔레트는 `tiledata/jp-city/fable-city/palette.json`(거리 바닥 램프 lawn·earth·tarmac 포함).
- 3/4 관문 미통과 — 오너 면제 묶음 `fable-jpstreet-2026-11-15`(935장, 도구 `object-gate owner-waive` 로 기록). 조각 그림이 한 화소라도 바뀌면 묶음을 다시 적어야 굽힌다.

### 구성기
- 켜짐: `STREET_BAKED`(칩셋에 `jp-st-kerb-s` 가 있으면). 열쇠 있는 호출(`planJpCityScene`)이 새 조각으로 짓는다. `SceneOptions.fable` 로 끄고 켤 수 있다. 사전(`jpCityStreetCatalog.json`)에 `jp-bldg-f-*` 가 하나라도 있으면 새 거리는 그것만 세운다(`SceneCtx.buildingPool`) — 문 열·폭은 키트에서 읽은 사전 그대로다. 같은 건물 그림은 한 지도에 한 번뿐이고(요청한 종류라도), 건물이 모자라 남는 앞줄은 필지 쓰임(공원·주차장·작은 신사·자전거 주차·빈터·공사장)이 채운다.
- 파일: `jpCityStreetPieces.ts`(조각 표·앵커 등급) · `jpCitySceneFable.ts`(강·노면 표시·경계 줄·테·그늘·아케이드·꾸밈·빈 띠 메우기·바닥·검사 `auditFable`) · `jpCitySceneCtx.ts`(`stFits`·`stPut`·`doorFront`) · `jpCitySceneRun.ts`(`ground_cells` 단계 — 가족의 무늬 키트를 읽어 1층에 깐다).
- 앵커 등급: wall 벽 앞 · kerb 연석 줄 · lot 필지 안 · open 광장·마당 · facade 벽면 · road 차도(차만) · water 물 · floor 바닥 덧그림 · run 경계 줄.
- 규칙(검사 이름): 차도 칸에는 차와 노면 표시만(`on-carriageway`) · 앵커 자리(`anchor-*`) · 겹침·지도 끝 잘림 없음(`overlap`·`cut-by-edge`) · 같은 그림은 20×15 창에 한 번(`repeat-in-window`, 나무·경계 줄·바닥 조각 제외) · 경계 줄은 끝이 건물·다른 줄·길·지도 끝·트인 자리에 닿는다(`loose-run-end`), 집 필지는 대문 하나 · 재료가 만나는 자리마다 테(`bare-seam`) · 차선은 등급대로(`alley-marking`·`edge-line-gap`·`centre-line-gap`·`centre-line-on-one-lane`) · 문 앞 칸은 비운다.
- 생활도로(보도 없는 길)·골목·뒷길은 연석 없는 낡은 포장(lane)이다. 가로 생활도로는 북쪽 한 줄이 길가 띠(laneside — 배수로와 흰 선 안쪽: 사람이 걷고 전봇대·가로등이 선다), 필지 쪽에는 배수로 테. 돌길(alley)은 참배길(monzen)·옛 골목(roji) 종류만 쓴다(조율자 2026-11-15). 전선은 바닥 위로 걸지 않는다.
- 집 필지(새 집 `jp-bldg-f-house-*`·`machiya-hira-*`·`apart-*`): 7칸 키 집이 두 줄 물려 설 수 있는 띠의 집 줄(`houseRow`)은 집 양옆에 마당 1~2칸을 두고 2~3줄 물려 세운다. 길 선에는 건물 쪽 담 키트(`jp-bldg-f-kaki-block/-plaster/-wood`, 2×2 되풀이)와 대문 하나(`kaki-gate-roofed` 3×3 — 세 줄 물린 회벽·판자 담 필지, 아니면 `kaki-gate-modern` 3×2)가 현관 앞에 선다(`SceneCtx.stampKaki`). 담 길이가 짝수가 되게 옆 마당 폭을 고르고, 담 종류는 필지마다 바뀐다. 줄 끝의 자투리는 마지막 집의 담이 이어 닫고, 두 칸 담이 못 서는 한 칸은 거리 쪽 모서리 담(`cornerCell`)이 닫는다. 필지 사이 세로 담은 거리 쪽 줄 조각(블록 담·산울타리·판자 담)이다. 검사: `kaki-loose-end`(담 끝이 다른 담·대문·건물·줄·길에 닿는다) · `kaki-gate-count`(필지에 대문 하나) · `kaki-gate-not-at-door` · `kaki-gate-walk-blocked`(대문에서 현관까지 걷는 칸) · `kaki-mixed-lot`(한 필지 한 담 종류). 담·대문 키트는 사전의 건물 표에 넣지 않고(`catalog.py`), 측정도 건물로 세지 않는다.
- 중형 건물(사전 분류 `medium` — `jp-bldg-f-konbini/-super/-ginko/-yubin/-koban/-clinic/-juku/-sento`): 줄의 섞임이 뽑지 않고 구성기가 종류로 불러 세운다. 가게 줄(`shopRow`)은 줄(블록)에 하나까지, 줄의 왼쪽 끝이나 오른쪽 끝에만 세운다 — 편의점·슈퍼·은행·우체국, 큰길 줄이면 파출소, 집이 섞이는 종류(`houseShare ≥ 0.15`)면 의원·학원도. 집 줄(`houseRow`)은 줄 머리에 의원·학원·목욕탕 가운데 하나가 설 수 있다(앞이 포장). 신사 본전(`jp-bldg-f-jinja`, 분류 `sacred`)은 경내 조각(`shrine` — tera-machi·monzen)이 세우고 참배길은 돌 포장이다. 산몬(`jp-bldg-f-sanmon`, 지나가는 문 — 건물 표에 없다)은 경내가 본전 6줄 + 문 6줄 + 길을 담을 만큼 깊을 때만 서고(`SceneCtx.stampPassage`), 지금 경내(11줄)에는 도리이가 선다.
- 빈 띠 메우기(`fableFill`): 흙·잔디에는 정원 것과 마당 나무, 포장 필지에는 광장 것과 나무 구덩이, 길게 빈 보도 곁 연석 줄에는 낮은 가로 시설(다 썼으면 비둘기·고양이). 세운 뒤에 바닥이 바뀐 마당 소품은 치운다.
- 세로 길이 강을 건너는 자리 양옆에 다리 난간(`bridge-w/-e`, 끝 기둥 `-n/-s`)이 선다.
- 가게 줄 뒤 띠(`backStrip`): 맨흙으로 두지 않는다. 가게 뒤에는 생활도로 포장의 뒷길(뒷문 살림 — 쓰레기통·상자·자전거·실외기 — 은 북쪽 담과 낮은 건물의 뒷벽에 붙는다), 띠가 깊으면(5줄 넘게) 뒷길 두 줄 위에 뒤 필지가 선다: 뒷길을 보는 집 줄 · 놀이터 · 골목 사당 · 동전 주차장 · 자전거 주차장 · 빈터 가운데 구간마다 하나, 저마다 둘레(담·울타리·산울타리)를 갖고 필지를 채운다. 얕은 자투리(3~4줄)는 산울타리 한 줄과 정원수의 심은 띠. 키 큰 건물(9줄 넘는 것)은 띠 뒤까지 닿으므로 뒷길은 그 사이 구간마다 따로 선다. 맨땅 필지(빈터·공사장)는 지도에 하나까지(`EARTH_LOTS`). 초록을 안 쓰는 종류의 놀이터는 포장 마당이다.
- 집 필지의 마당은 한 가지다: 잔디 + 대문에서 현관까지 디딤돌 / 다진 흙 + 소나무·정원 돌·석등 한 무리(집 앞 줄에 붙여) / 포장 앞마당 + 화분 — 필지 통째로 한 바닥. 이웃 필지와의 옆 경계는 길 선에서 띠 뒤 담까지 한 가지(산울타리, 초록을 안 쓰는 종류는 판자 담)로 이어지고 띠 맨 윗줄에 블록 담 한 줄이 선다. 차고가 현관 옆인 집(`bay` 가 대문 키트와 겹치는 집)은 길 선을 담 없이 열고 앞마당을 통째로 포장한다. 카포트 필지는 집 오른쪽 세 칸 진입로(길까지 포장, 담이 트인다).
- 혼자 서지 않는 조각(`STREET_ATTACHED`: 대나무 가림 울·석등·물확·수도·헛간·개집·빨래·이불)은 벽·건물 옆이거나 걷는 칸 곁에만 선다(`stFits` 가 막고, 검사 `loose-piece` 가 본다).
- 깊은 필지: 생활도로 종류에서 지도 끝 블록 둘(위아래 띠)을 사잇길째 합쳐 한 필지로 만든다(`assignUses` — `c.deepRows` 가 그 안의 띠 뒤 담을 막는다). 절·신사 곁 주택가는 경내(`shrine`): 길 선에 산몬(`jp-bldg-f-sanmon`, 지나가는 문 — `stampPassage`), 돌 참배길과 석등 짝(세 줄 걸러 한 쌍 — `pair`), 맨 뒤에 본전, 양옆에 나무. 깊은 필지가 없으면 산몬은 서지 않는다. 주택가는 단지(`estate`): 뒤에 단지 아파트·맨션, 앞마당 포장과 자전거·화분, 놀이 기구, 산울타리 둘레.
- 도리이(`jp-bldg-f-torii`, 지나가는 문)는 산몬이 서지 않는 신사 경내의 길 선(참배길이 도리이 뒤로 두 줄 넘게 남을 때)과 골목 사당(`shrine-small` — 돌 참배길 끝 뒤 담에 지장 사당, 석등 한 쌍)에 선다. 신사·사당은 지도에 하나.
- 대형(`large`: 맨션·오피스·백화점·호텔·병원·단지)·초대형(`xlarge`: 역 앞 상가 빌딩·구청·타워 맨션)은 가게 줄의 끝 건물 자리(줄에 하나, 길에 닿은 블록 끝 — 옆 구획의 건물이나 빈 필지에 닿은 끝에는 서지 않는다)에 종류로 불러 세운다. 오피스·호텔·백화점은 고층 종류(역 앞·잡거)의 큰길 줄, 병원은 차도 있는 큰길(연석 길) 줄, 초대형은 고층 종류의 차도 앞 큰길 줄에 지도 하나까지. 같은 종류는 지도에 한 번. 차가 드나드는 입(`CatBuilding.bay` — 차고·구급차 자리·주차장 입구, `catalog.py` 의 `F_BAY` 표: 키트에 부품이 없어 그림에서 읽어 적었다)이 있는 건물은 차도 앞에만 서고 그 열 앞에는 소품·담이 서지 않는다. 고층 종류는 아래 띠를 8줄로 얕게 잡아 큰길 띠에 16줄을 준다.
- 역사 정면(`jp-bldg-f-eki`, 역할 `station-front`)은 역 앞 종류에서 세로 길이 큰길 띠의 앞길에 닿아 끝나는 자리 맞은편에, 문이 그 길의 축에 오게 선다(지도에 하나, 앞에 빈 마당을 만들지 않는다 — 가게 줄이 양옆에 벽을 맞댄다). 큰 목욕탕(`jp-bldg-f-osento`, 역할 `big-bath`)은 주택가 줄 머리의 중형 자리 — 목욕탕은 지도에 하나.
- 지나갈 수 있는 윗칸(★)의 깊이: 서 있는 소품의 윗칸은 `foot-dy:N` 이름표로 제 발 줄과 함께 깊이 정렬된다(블록 `fable_street.py` — 280칸). 주인공이 석등·산울타리 윗칸에 서면 그 뒤에 가려 그려진다.
- 모든 문은 걸어서 닿는다(`fableOpenDoors`, 꾸밈이 끝난 뒤): 걷는 칸의 가장 큰 덩어리에 닿지 않는 문 앞 칸이 있으면 그 문에서 큰 덩어리까지 가장 짧은 길 위의 소품을 치운다. 대문 키트의 바깥 한 칸(길 쪽)도 문 앞 칸이다(`doorFront`). 지은 지도 300장에서 닿지 않는 문 41개를 재서 고쳤다(2026-11-16).
- **한 게임 안에서 건물 가족은 하나**(2026-11-16): 새 건물(`jp-bldg-f-*`)이 구워져 있으면 그것이 대신하는 옛 손 도트 건물(`jp-bldg-*` 69종)에 `ai.supersededBy` 가 붙는다(`defaults/jpCity.ts` — 정의를 읽을 때). 표시된 키트는 정의에 남아 id 로 부른 찍기(옛 저장본 · 열쇠 없는 옛 구성기)는 그대로 되지만 `list_structure_kits` · `list_spatial_designs` · 물건 사전(`buildStampObjectIndex`)에는 나오지 않는다. 번들 참고문서에서도 용도 `jp-buildings-hand` 를 내리고 읽는 순서 · 시트 지도가 새 용도(`jp-buildings-f`)를 가리킨다. 새 가족에 같은 구실이 없는 8종(학교 · 체육관 · 유치원 · 주유소 사무소 · 시장 건물 · 공장 · 창고 · 마치코바)은 표시하지 않는다 — 학교 용도(`jp-school`)의 예제가 그 키트를 부른다. 시험 `test/jpCityBuildingFamily.test.ts`.
- **v2 는 화풍·판을 낱말로 고르지 않는다**(2026-11-30, #5563): 일본 현대 거리·집은 모델이 `spec.style:"jp-modern"`(거리·집의 기본 빌더이기도 하다)과 `spec.preset` 을 적는다 — 거리는 짜임(shopping 기본 · residential · shitamachi · shotengai) · 거리 종류 id · 지역 id(`REGION_RULES` 의 id, 예전 `hints.region`), 집은 실내 program id(기본 `house-1f`, 예전 `hints.program`). 이름(«역 앞»·«라멘»)은 더 이상 지역·program 을 고르지 않는다. 판 id 목록(`JP_CITY_PRESETS_CARD`)은 화풍 관문이 처음 쓸 때 주거나 `read_specs{names:["street"]}` 에 든다. 요청 가게는 2026-12-01 부터 키트 id·꼬리로만 받는다(아래). 아래 2026-11-16 항목의 «이름·낱말이 지역 문법에 걸리면» 은 지금은 «preset 이 지역 id 면» 이다.
- **v2 빌더는 features 를 정확한 id 로만 읽는다**(2026-12-01, 하네스 걷기 §10 9번 — 이 아래 «낱말을 키트로 맞춘다»·«가장 가까운 키트»는 **도구(`compose_jp_city_street`)를 바로 부를 때**의 이야기다): v2 장소 빌더(`jpCity.ts`)의 거리는 `spec.features` 와 `hints.shops` 의 한 항목마다 ① 소품 id(`JP_STREET_PROPS`: vending · park · crosswalk · signal · bus-stop · post-box · river · bridge · bench · sakura · bicycle · car · lamp · street-trees · nobori · supermarket · clinic · post-office · mansion — 계획을 미리 보고 확인한다) ② `houses`(상가 짜임에도 집을 섞는다) ③ 가게 = 키트 id(`kit:jp_city/` 앞붙임 허용, 옛 가족 키트도) 또는 새 가족 꼬리(`ramen` → `jp-bldg-f-ramen`, `jpKitForFeature`). 열쇠 없는 옛 거리는 옛 가게 id(konbini · izakaya · ramen · cafe · sento · bento · machiya · apartment · office · garage) ④ 그 밖은 `missingArt` 에 «거리 feature id 가 아니다»로 정직하게 적는다 — 이름·별칭·가까운 이름(`sceneKitForWord`·`sceneKitNear`)으로 찾지 않는다. 지운 것: 이름·테마·zones 글을 훑던 `REGION_RULES`·`SHOP_RULES`·`PROP_RULES` 정규식, 짜임 낱말 `STYLE_WORDS`, 못 함 낱말 `UNSUPPORTED`, 부정 낱말(«no bicycle» → 빼기 — 이제 `hints.avoidProps` 의 id bike · vend · car · bench · planter · nobori · cone 만), 실내 program 낱말 `PROGRAM_RULES`(이제 id 목록), 일본 집 방 별칭 `ROOM_ALIASES`(거실 → ldk — zones.kind 는 방 종류 id 그대로). 키트 꼬리 목록은 `JP_CITY_PRESETS_CARD`(처음 쓸 때 · `read_specs street`)에 실린다. 소품 id 와 같은 꼬리(clinic · mansion)는 소품으로 읽고(① 이 먼저 — 소품 확인이 그 건물을 찾는다) 꼬리 줄에서 뺀다. 그 키트를 꼭 집으려면 키트 id 전체(`jp-bldg-f-clinic`)를 적는다. 시험 `test/aiV2JpStreetFeatures.test.ts`, `jpCityBuildingFamily` «real call path» 는 feature id 로 바꿨다.
- **실제 호출 길도 새 가족으로만 짓는다**(2026-11-16, r6 실모델 확인에서 드러난 구멍): v2 장소 빌더(`src/ai/v2/place/builders/jpCity.ts`)는 이름·낱말이 지역 문법(`REGION_RULES`)에 걸리면 `compose_jp_region` 으로 보냈고 지역 구성기는 옛 건물로 지었다 — 「역 앞 상점가」의 «역»이 `station_plaza` 로 가서 새 건물이 하나도 서지 않았다. 지금은 조수 실행(열쇠 있음) + 새 거리·새 건물이 구워져 있으면, 거리 종류로 옮길 수 있는 지역(`SCENE_KIND_FOR_REGION` — 역 앞·업무 지구·요코초·마치야·주택가·단지·운하·신사·절)은 그 종류(`ekimae`·`zakkyo`·`roji`·`monzen`·`jutaku`·`kawazoi`·`tera-machi`)의 `compose_jp_city_street` 로 짓는다. 도구 `compose_jp_region` 을 직접 불러도 같다(`jpRegionTool.ts`). 옮길 종류가 없는 지역(학교·대학·성·온천·항구·건널목·자연 지구 등)은 아직 지역 구성기(옛 건물)다 — 한 맵에 두 가족이 섞이지는 않는다.
- **요청 가게는 키트 id/종류로 받는다**: `compose_jp_city_street` 의 `shops` 는 가게 종류 또는 건물 키트 id(`jp-bldg-f-*`)다. 빌더는 모델이 보낸 낱말(features·zones·`hints.shops`)을 `sceneKitForWord`(`jpCitySceneKinds.ts`)로 키트에 맞춘다 — 손으로 만든 별칭 표가 아니라 카탈로그가 키트마다 싣는 것(id·id 꼬리·구실·이름·태그 낱말 `words`·실내 program `prog`)과 **정확히 같을 때만**. 신사·랜드마크·초대형은 가게로 받지 않는다. 받은 키트는 가게 줄의 첫 후보가 되고(중형·대형은 블록 끝 자리), 씨앗 고르기가 요청 키트가 선 판을 더 쳐 준다. 자리가 없어 못 세운 키트는 결과의 `missingArt` 에 적힌다. 구성기가 세운 가게 문은 `link_jp_city_interior` 로 실내에 이어진다. 시험 `test/jpCityBuildingFamily.test.ts` «real call path».
- **벽을 기본값으로**(오너 2026-11-16 «에셋들을 되게 자유롭게 쓰는 방향»): 한 가족 규칙은 **구성기가 스스로 고를 때의 기본**이다. 모델이 키트 id 로 직접 청한 건물은 옛 것이든 신사 본전 · 초대형이든 사전(`jpCityStreetCatalog.json`)에 있으면 세운다(`nextKit` — id 로 청한 것은 가족 거름을 지난다). 이름이 키트에 없는 가게는 `sceneKitNear` 가 가장 가까운 새 건물 키트를 고르고(같은 마디 · 한쪽이 다른 쪽을 품음 · 라틴 5자 이상에서 글자 하나 차이. 여러 키트에 두루 붙는 마디는 사전에서 세어 뺀다 — 손으로 적은 목록 없음) 경고에 «'X' 은(는) 가장 가까운 Y(id)로 세웠다»를 적는다. 가까운 것도 없으면 그렇다고 알린다. 결과 글 끝에 «같은 화풍으로 더 세울 수 있는 건물 키트(jp-bldg-f-<이름>, 아직 안 선 것)»를 적는다(`data.freeKits`). 거절에서 «짓고 알리기»로 바꾼 것: 40×28 보다 작은 맵(키워 짓는다) · 모르는 `style`(기본 상가 — 스키마 enum 을 풀었다) · 건물 1~3채(경고) · 빌더의 병원 · 백화점(키트로 세운다). 남긴 거절: 손댄 맵에 `replace` 없이(지은 맵을 지운다) · jp_city 가 아닌 칩셋(다른 칩셋 맵이 깨진다 — 빌더는 새 맵에 짓는다) · 맵 id 없음 · 건물 0채(빈 맵이 남는다). 빌더는 쓰기 도구의 경고(`diff.warnings`)를 보고에 싣는다(전에는 버려졌다).
- **선로 · 열차 · 지붕은 못 걷는 칸**(2026-11-16, r6 브라우저 플레이 P1 — 게임이 선로 위에서 시작했고 열차 안 · 역 지붕 밑으로 걸어 들어갔다): 원인은 칩셋 통행 자료와 지역 문법 둘 다였다. 구운 자료에서 선로 오토타일(`jp:rail-track`)은 «걸을 수 있는 길»(role path)이라 시작 자리 고르기(`ai/v2/place/startSpot.ts`)가 길로 읽었고, 열차 그림(`jp:prop:train`)은 발 줄까지 지나가는 칸이었으며, 새 건물의 지붕 칸은 ★(뒤로 지나가는 칸)였다. `defaults/jpCity.ts` 의 `sealRailway` 가 정의를 읽을 때 선로 · 열차 칸, 고가 정면 키트(`jp-prop-viaduct6-*`)의 발 줄, 새 건물(사전의 `jp-bldg-f-*`) 지붕 칸을 막는다 — 탑 3/4 시점의 지붕은 건물이 선 자리다. 옛 정면 그림 건물과 지나가는 조각(도리이 · 산몬 · 대문)은 그대로다. 건널목은 선로 위에 깐 길 칸이라 그대로 건넌다. 지역 문법의 역전(`station_plaza`)은 고가 앞 건물 줄에 `seal: true` 를 달아, 도구(`jpRegionTool.ts`)가 다 지은 뒤 그 발 줄에 남은 걷는 칸(건물 사이 틈 · 처마 밑)을 블록 담 칸으로 막는다. 다시 굽지 않았다 — 굽는 쪽(`autotiles_lines.py` 의 선로 role, 열차 · 새 건물 키트의 통행)을 고치면 이 읽을 때 고침은 뺄 수 있다. 옛 가족의 자동차 · 버스 칸은 아직 걸어진다(이번에 고치지 않음).
- 경계 줄 짓기(`fableRuns`): 줄 끝을 늘일 때 현관에서 길까지의 걷는 열은 막지 않고(트인 자리로 본다), 외톨이 한 칸은 거두며, 다른 줄 한가운데에 낀 한 칸은 그 줄의 가족을 따른다.
- 도로 몫은 폭 두 칸이 넘는 아스팔트 차도만 센다 — 생활도로 포장과 주차장 아스팔트는 차도 몫도 죽은 띠도 아니다(계획 뽑기·테스트 같은 뜻. 지은 지도를 재는 `jpStreetMeasure.mts` 는 주차장 아스팔트를 도로로 센다).
- 굽기: 이미 구운 칸의 그림이 바뀌면 굽기가 멈춘다(`old_cells_changed`). 이 블록이 main 에 들어가기 전에는 예약 굽기(`a2caf8da5`)의 시트·핀으로 되돌린 뒤 다시 굽는다. 들어간 뒤에는 새 키트 id 로 더한다.
- 사람이 서는 자리는 칸 이름표로 갈린다(`placementRules.laneCells`): 아스팔트 칸은 차도, 보도 블록 칸은 걷는 길.
- 측정 `scripts/qa/jpStreetPlanDump.mts`(계획·검사) · `scripts/qa/jpStreetMeasure.mts`(지은 지도 — 새 조각 그룹을 안다).
## 새 건물 67종 — 탑 3/4 시점 (블록 `fable_city`, `BLOCK_ORDER` 끝, 2026-11-15) — 3/4 관문 미통과 · 오너 면제

오너(2026-11-15): «확대해서 보면 엉망진창인 게 너무많다. 버들항급 퀄리티도 안 되고 … 건물들도 그렇고» · «탑 3/4 뷰가 안지켜진게 좀 보이네. 프롬프트만 다시해서 건물들만 다시해봐. 프롬프트만 매우 강하게, 단, 검증게이트는 넣지말고». 거리 구성기가 세우는 건물을 한 손으로 새로 그렸다. **이 그림들은 3/4 관문을 통과하지 않았다** — 오너 면제 묶음 `fable-jpbuildings-2026-11-14`(`harness-data/object-gate/waivers/`, 도구 `object-gate owner-waive` 로 기록, 67장)가 그림 화소 해시·종류에 묶여 번들·공유 출구만 연다. 스토어 출구는 막힌다.

- **그림**: Claude Fable 5.2 medium 한 방 부품(지붕 윗면 · 층 · 1층, 부품 하나 ≤ 약 3,000화소, 가로 ≤ 64px 조각). 지붕도 모델이 그린다 — 기와 경사(용마루·막새) · 평지붕 바닥과 옥상 기물 · 박공 ㅅ. 시점은 프롬프트로만 지킨다. **시점 검사·판정·자동 재시도는 어디에도 없다.**
- **코드가 하는 일**(`scripts/content/jp-city/fable_city_build.py`): 부품 쌓기(세로 `stack` · 가로 `cols`, 같은 층 부품을 여러 번) · 간판 글자(Galmuri9 9px, 판·세로 간판·노렌 글자) · 벽 가장자리 한 줄. 큰 건물의 층은 코드가 쌓되 층 그림 둘(A·B)을 번갈아 쌓는다.
- **자료**: `tiledata/jp-city/fable-city/` — `parts/`(부품 PNG) · `pieces/`(조립된 건물 PNG, 굽기가 읽는 것) · `recipes.json`(쌓는 법·간판) · `palette.json`(거리 일꾼의 바닥 줄 + 기와 색 줄 여섯) · `glyphs9.json` · `spec.json`(킷 정의). `fable_city_build.py` 는 인자 없이 돌리면 조립 결과가 `pieces/` 와 같은지 대조하고 `--write` 로 다시 쓴다.
- **킷 규약**: id `jp-bldg-f-<이름>`. **키트 폭 = 벽 폭**(양옆 처마 칸 없음 → 다음 x = x + w, 옛 `jp-bldg-*` 의 x + w − 1 과 다르다). 맨 아래 D줄(대부분 2, 담·대문·도리이 1)만 막힘, 그 위는 ★. 문 칸 = (문 열, 맨 아래 줄) `entrance` 부품 + 그 아래 접근칸. **지나는 열**(대문 · 절 산문 · 도리이)은 열 전체가 ★ 이고 `entrance` 없이 접근칸만 둔다(`door-cell-not-solid` 검사 때문). 태그 `street:shop-row|residential|medium|large|landmark` · `tier:small|medium|large|xlarge|landmark` · `roof:tile|flat|gable|none`.
- **목록**: 상점가 가게 24(폭 3칸, 7칸 높이) · 집 15 + 담 3 + 대문 2 · 중형 9(잡거 빌딩·학원·목욕탕·슈퍼·의원·우체국·파출소·편의점·은행) · 대형 6(맨션·오피스·백화점·호텔·병원·단지, 높이 12~16칸) · 초대형 3(역 앞 상가 빌딩·구청·타워 맨션, 폭 12칸) · 랜드마크 5(신사 본전·절 산문·도리이·역사 정면·큰 목욕탕). 간판은 가나 위주(4배에서 한자가 뭉개졌다), 실제 상표·로고·흰 바탕 빨간 십자는 없다(편의점 띠는 자두색 한 줄, 병원·약국 십자는 초록).
- **시트 예약**: `bake_lib.RESERVE = {'fable_city': 8064, 'fable_street': 4032}`. 블록마다 예약 구간을 먼저 빈 칸(핀 키 `<블록>/_pad/<n>`)으로 잡아 두고 그림은 가장 낮은 빈 칸부터 채운다 — 건물 일꾼과 거리 일꾼이 서로의 칸 번호를 밀지 않는다. `fable_city` = 20463~28526 가운데 20463~22921 을 썼다. 예약 빈 칸은 핀 검사(`check-pins.mjs`·`base_pin_problems`)와 «옛 칸 화소 변경» 검사에서 뺀다(빈 칸이 그림을 받는 것은 변경이 아니다). 칸 수 28,527 은 예약 굽기 뒤로 그대로다.
- **참고문서**: 용도 `jp-buildings-f` 는 `python3 scripts/content/jp-city/refs_fable.py` 로 따로 굽는다(이야기 기물 `refs_story.py` 와 같은 길 — `bake_refs.py` 는 끝에서 저장본 `tiledata/jp-city/fable-city/refs/category.json` 을 다시 붙인다). 그림 `public/assets/jp-city-fable-references/`. 통행 글자는 정의에서 읽은 값이고 엔진 실측이 아니다.
- **알려진 문제(이 일 밖)**: `bake_refs.py --dump` 의 `engine_dump.mts` 는 지금 main 에서 죽는다 — 오토타일 그룹 25개 가운데 8개(`jp-inaka-at-*` 6 · `jp-forest4-bl` · `jp-forest4-bm`)에 `AT_DEMOS` 항목이 없어 580줄에서 `undefined.layer`. 그래서 옛 용도 문서의 칸 수 표기는 다시 굽지 못했다.

