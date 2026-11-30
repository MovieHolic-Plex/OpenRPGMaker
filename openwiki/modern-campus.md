# modern_campus — 현대 학교·캠퍼스 칩셋 (야외 · 실내 · 조수)

학원·연애·학교 호러·코미디의 공통 무대(한국·서양식 중·고등학교, 기숙사, 대학 캠퍼스). 계열 `oprn-campus`. 상표·글자·사람 금지(사람은 Actor1), 코드 손 도트만 사용한다. 첫 판(2026-10-13 초안)은 반려되어 2026-10-14 전면 재작화했다.

## 그림 · 관문 · 굽기 · 구성기 (2026-10-14 정본)

**그림**은 코드 손 도트이고 modern3 램프를 쓴다(`px.C`). 3/4 시점이다: 윗면 + 남쪽 앞면, 빛은 왼쪽 위.
- `scripts/content/modern-campus/art/terrain.py`: 바닥 37. 잔디 a/b/꽃, 운동장 흙·흰 선, 포석 넷, 아스팔트·점선·횡단보도, 연석 8방.
- `art/buildings.py`: 건물 18. 학교 본관 12/8·별관·6칸·급식동·체육관 둘, 대학 강의동 12/9/7/6·도서관·본부·학생회관·연구동·기숙사 7/5/평지붕. 한 장을 그린 뒤 칸으로 자른다.
- `art/props.py`: 소품 38(나무 다섯 포함). 분수는 3프레임 애니메이션이다.
- `interior/interior_art.py` + `campus_interior.py`: 실내 가구 50, 바닥 6, 벽면 5.
- 검수 페이지 `~/claude-viz/campus-wip.html`.

**관문** object-gate(gemini-3.8-flash ×4 과반, 프로필 미보정이므로 **임시통과**):
- 야외 93/93 통과, 실내 61/61 통과(`python3 scripts/content/modern-campus/gate_report.py`).
- 4판까지 다시 그려도 FAIL 이 남은 14종은 기준을 낮추지 않고 **뺐다**(`art/props.py` DROPPED, `campus_interior.py` DROPPED). 참고문서 「없는 소재」에 적었다.
  - 야외: 철망 울타리, 깃대, 소화전, 자판기, 철봉, 허들, 미닫이 교문.
  - 실내: 실내 자판기, 식판 카트, 구급함, 이젤 보드, 앰프 둘, 칸막이 칸.
- 통과시킨 버릇이 둘 있다.
  - 윗면을 사다리꼴로 그린다. 뒤 두 줄을 1~2px 들이고 sumi 사선 가장자리를 넣는다.
  - 윗면에 작은 물건을 올린다.
- 반대로 키 크고 가는 기둥·철망·틀은 끝까지 「정면 입면」으로 읽혔다.

**굽기**는 `python3 scripts/content/modern-campus/bake_mc.py`로 한다(공용 부품 `scripts/content/lib/theme_bake.py`).
- 결과: 칸 950(20행, 768×320), 키트 158, 애니메이션 스트립 9, 그룹 52.
- 야외 조각 92, 실내 기물 103(새 50 + jp_city 학교 기물 재사용 53).
- 정의 위반 0, 재조립 불일치 0. 번호 핀은 덧붙이기 전용이다.
- 나무 키트의 역할은 `prop` + 태그 「나무」다. `tree` 는 역할 enum 에 없다.

**구성기** `src/project/campusComposer.ts`(순수 함수, 씨앗마다 다른 교정)는 계획 → 건물 → 길 → 소품 순서로 짠다.
- `school`(48×36 이상):
  - 남쪽 도로·보도, 벽돌 담과 교문.
  - 북쪽 건물 줄 [옆동·본관·체육관]과 앞 광장.
  - 운동장(흙·흰 선·골대·스탠드)은 주 통로 옆에 두고, 방향은 씨앗이 정한다.
  - 정원, 가로등, 나무 줄(간격을 흔든다), 빈 잔디에는 숲 덩이(`groves`).
- `university`(52×40 이상):
  - 생울타리와 교문, 남쪽 두 동, 북쪽 세 동(같은 키트를 두 번 쓰지 않는다).
  - 쿼드: 벽돌 앞길, 판석 남쪽 길, 십자 길, 분수 광장, 철쭉 화단.
  - 시계탑은 쿼드에 자리가 없으면 교문 가로수길 옆에 선다.
- 조수 도구 `compose_campus_grounds({style, buildings?, seed?})`(`src/editor/tools/campusTools.ts`)가 결과를 맵에 쓴 뒤 엔진 `isPassable` 로 확인한다.
  - 확인 항목: 문 칸은 막힘, 접근칸은 걸을 수 있음, 시작 칸에서 모든 접근칸에 닿음.
  - 실패하면 맵을 바꾸지 않는다.
  - 판 6종×씨앗 12 = 72판에서 실패 0이다(엔진 판정).
  - 이 검사로 한 줄짜리 앞길 위에 놓인 화분이 길을 끊는 결함을 찾아 고쳤다.

**참고문서** `bake_refs_mc.py` → `src/assets/modernCampusReferences.json`(문서 5, 그림 4는 `public/assets/modern-campus-references/`).
- 문서: 사용법, 사전, 학교 예제, 대학 예제, 오류.
- 예제 배열은 구성기 출력 그대로다.
- 검증기는 BFS 를 포함한다: E_BOUNDS · E_OVERLAP · E_DOOR_CELL_OPEN · E_DOOR_ACCESS_BLOCKED · E_DOOR_UNREACHABLE.
- 변조 4종을 모두 잡는다.

**시각 QA 1회**(원 해상도로 잘라 봄; 장면은 학교 둘, 대학 둘, 교실 동, 특별교실 동, 기숙사 1·2층):
- 결함 11을 찾았다: 나무 밑 네모 그늘, 꽃 점 잡음, 48×36 에서 빠진 운동장, 텅 빈 잔디, 도장 찍은 나무 줄, 대학 도서관 중복, 회색 둘레 길, 안 서는 시계탑, 기숙사 서랍장 떠 있음, 교실 서가가 책상에 붙음, 강의실 카트 떠 있음.
- 11개 모두 고쳤다. 시계탑은 개선 패스에서 자리 후보를 넓혀 고쳤다.
- 검사 스크립트(직접 돌린다, 테스트 스위트 아님):
  - `scripts/content/modern-campus/qa/check-campus-compose.mts`
  - `check-campus-interiors.mts`
  - `compose-scene.mts` · `compose-room.mts` + `render_scene.py`

배선은 첫 판과 같다: `bundled.ts`·`bundledChipsetGeometry.ts`·`defaultAssets.ts`·`modernCampus.ts`·`concepts/format.ts`·`seed.json`·`startRoutePaint.ts`·`tilesetFamily.ts`(`oprn-campus`). `defaultMaps.ts` 의 빈칸 잔디는 1번이다.

## 직각 지붕 다시 그리기 (2026-11-12, 오너 지시)

오너 2026-11-12: «이 에디터는 시야각이 직교해야하므로 sengoku_edo se-machiya-a 이런 식의 직각 지붕이어야». 오너가 이름으로 짚은 칩셋은 아니지만 같은 측정(지붕 기울기, 모델 없음)에서 사다리꼴(우진각) 지붕 8채가 모두 11px 로 걸렸다.

- Claude Fable 5.2 medium 한 방으로 **지붕만** 다시 그렸다(벽·문은 코드 그림 그대로): `mc-bld-hall-6`·`hall-7`·`hall-9`·`hall-12`·`dorm-5`·`dorm-7`·`gym`·`gym-green`. 11px → 0px. `gym`(160px 폭)은 줄 길이가 4자 틀려 두 번째 호출까지 썼다.
- 덮어쓰기: `tiledata/modern-campus/fable-roofs/<조각>.png` + `index.json` → `art/kit.py` 내보내기가 `scripts/content/lib/fable_roofs.py` 로 코드 그림 위에 덮는다.
- 관문: **3/4 관문 미통과 — 오너 면제** 묶음 `fable-redraw-roofs-modern-campus-2026-11-12`(bundle·shared, 스토어 제외). `theme_bake.gate_status` 가 면제된 그림을 받는다. 통과가 아니다.
- 칸(jp_city 와 같은 규칙): **옛 칸은 옛 그림 그대로, 다시 그린 지붕은 시트 끝의 새 칸**(964 → 1132, 새 칸 168)이고 그 8채의 키트만 새 칸을 가리킨다 — 이미 깔린 맵은 전과 똑같고 새로 찍는 건물만 새 지붕이다. `theme_bake.Outdoor.keep_old_cells(옛 시트)` 를 `bake_mc.py` 가 부른다(부르지 않는 굽기는 예전 동작 그대로 — `put` 의 새 갈래는 `old_sheet` 가 있을 때만 탄다). 검사(모델 없음, `~/z-project/assistant-fable-runs/redraw/roofs/laid_check.py`): 옛 칸 964개 중 새 시트에서 화소가 달라진 칸 0 · 옛 칸 통행/우선순위 변화 0 · 옛 건물 키트 18채를 찍은 맵(14×176칸)의 옛 시트/새 시트 그림 차이 0화소 · 두 번 구워 시트·정의·핀 해시 동일. 고딕 저택(`bake_gm.py`)은 이 파일을 불러 쓰지 않는다(jp_city `bake_lib` 를 쓴다) — 이 가지에서 다시 구워 시트·정의 해시가 그대로임을 확인했다.
- **같이 딸려 온 것(지붕 아님)**: 캠퍼스 실내가 빌려 쓰는 jp 학교 계단 두 키트(`mc-in-sc-stairs-up`·`mc-in-sc-stairwell-down`)는 원본 그림이 #3270(2026-10-23, 올라가는/내려가는 방향이 보이는 계단)에서 바뀌었는데 캠퍼스 시트는 그 뒤로 구운 적이 없었다. 이번 굽기에서 그 두 키트도 새 칸 12개(지금 원본 그림)를 가리킨다. 옛 칸 911~922 는 옛 계단 그대로이고, 옛 칸과 새 칸의 통행·우선순위·지형 값은 자리마다 같다.
- **지붕 높이(2026-11-12, 오너 «지붕의 height 그러니까 세로 길이가 너무 길면 또 곤란함»)**: 한도는 `~/z-project/assistant-fable-runs/redraw/CONTRACT.md` §1 «roof height»(지붕 덩이 높이 ≤ 44px · 폭 128px 이상 48px · 덩이 몫 ≤ 55%). 넘는 3채를 **코드로** 낮췄다(모델 호출 0 — 용마루·처마 줄을 지키고 지붕 가운데에서 무늬 주기의 배수만큼 줄을 뺌): `mc-bld-gym` 60 → 40px · `mc-bld-hall-12` 60 → 40px · `mc-bld-hall-6` 45 → 36px. 벽·문 화소·그림 크기·키트 칸 수·입구는 그대로, 맨 윗줄 칸 22개(체육관 10 · 강당 12)가 빈 칸(-1). 굽기 1132 → 1163칸, 옛 칸 1132개 화소·통행 변화 0, 옛 건물 키트 18채 맵 화소 차이 0. `theme_bake.Outdoor.retire_cells`: 아무도 안 쓰게 된 번호(앞선 높은 지붕의 `…@r<해시>` 칸)도 옛 그림·옛 정의 그대로. **구성기**: `campusComposer.building()` 이 키트 사각형 전체를 건물 자리(`bld`)로 표시한다 — 전에는 그림이 있는 칸만 표시해서, 맨 윗줄이 빈 칸이 된 체육관의 그 줄에 관목·진달래가 놓였다(참고문서 굽기의 검증기가 E_OVERLAP 으로 잡음). main 의 건물 키트에는 빈 칸이 없어 다른 건물의 배치는 그대로다. 같은 씨앗 전/후: 걸을 수 있는 칸 1998 → 2008(school 1) · 2077 → 2089(university 3), 통행이 바뀐 칸은 빈 칸이 된 자리뿐.
- 표·전후 그림 http://mdc-server:18301/roof-orthogonal.html

## quality-b 화풍 보정 (2026-10-14) — 버들항 수준 맞추기

- 바꾼 것: 학교·체육관 벽 미색 칠 + 1층 벽돌 허리벽, 평지붕 초록 우레탄(판 이음·파라펫 그늘), 체육관 파란 골판, 잔디·운동장 흙·콘크리트 길 결,
  나무 넷(같은 2×3 칸, 넓은 수관·짧은 줄기·잎송이 5단·톱니 윤곽)·관목·철쭉·생울타리, **큰 느티나무 `mc-tree-zelkova-l`(3×4, 칸 952~963 덧붙임)** — 구성기 `groves` 가 먼저 쓴다.
- 팔레트: `modern3.pal` 에 램프 `shiba`(잔디·활엽 잎 밝은 연두, 5단) **덧붙임**(기존 색 불변, 색 154→159 / 상한 160). ki 만으로는 잔디가 칙칙했다.
- 지표(시트 전체): 평균 채도 0.30→0.32, p90 12→12, 어두운 5% V 38→38(시트 대부분이 실내·바닥이라 거의 안 움직임). 학교 52×40 씨앗 1 장면: 채도 0.34→0.44, 칸당 색 중앙값 5→6.
- 관문: 바뀐 조각 39개 object-gate 다시 받음 39/39 **임시통과**(프로필 미보정). 굽기 칸 950→964(21행 768×336), 키트 158→159, 핀 덧붙이기만.
- 조수(gemini-4-argon medium, 실제 입력창, 고등학교 캠퍼스 요청): 6.5 → 7점, 정본 저장·재로드 일치. 남은 결함은 복도 사물함 겹침(기존 실내)·체육관·별관 죽은 문(답에 밝힘).
- 남은 이질감: 칸당 색 수는 여전히 버들항(p90 46)보다 훨씬 적다(잠긴 램프의 한계), 교사 정면은 창 반복이 길고 그림자가 없다, 잔디 무늬가 16칸 주기로 보인다.

## 실내 12방 · 평면 5장 · 방 구성 (`interior/`)

야외 시트(`bake_mc.py`)에 실내 블록을 함께 굽고 `HAND_INTERIOR_SPECS.modern_campus` 로 구동한다.

| 무엇 | 파일 |
|---|---|
| 그림(새 조각 50 · 바닥 6 · 벽면 5 + jp_city 학교 기물 재사용 53) | `scripts/content/modern-campus/interior/interior_art.py`, `campus_interior.py` (`DROPPED` 7종 제외) |
| 평면 5장 + 좌표 검증 + 변조 | `…/interior/campus_plans.py` → `tiledata/modern-campus/interior/plans/*.json` |
| 합성 그림(정상/오류·도감) | `…/interior/campus_plan_render.py` → `public/assets/modern-campus-references/interior-*.png` |
| 참고문서 번들 + 방 표 | `…/interior/prepare_campus_interior_refs.py` → `src/assets/modernCampusInteriorReferences.json`, `src/assets/modernCampusRoomTable.json` |
| 방 견본 | `scripts/content/interior-templates/extract.mts` → `src/assets/interiorRoomTemplates.json` (`modern_campus`, 견본 20·종류 12) |
| 조수 정책 · 테스트 | `src/ai/campusPolicy.ts` (`plainTurn.ts`·`executionRoute.ts`·`systemPrompt.ts`·`startVariety.ts`), `test/aiPiAgentSuite.test.ts` (`campusPolicy`) |

- **방 12종:** 교실·복도·계단실·화장실·사물함 구역·교무실·급식실·도서관·기숙사 방·동아리방·강의실·보건실(+ 라운지·공용 욕실). 재사용 jp_city id(`sc-desk-n`·`sc-blackboard`·`sc-back-locker`·`sc-stairs-up`·`sc-stairwell-down` 등)와 새 조각(`mc-`)을 합쳐 쓴다.
- **평면 5장 (`CAMPUS_PROGRAMS`):** `school-class-wing`(교실 둘+복도) · `school-special-wing`(도서관·보건실·교무실+계단) · `school-cafeteria-club-wing`(급식실·화장실·동아리방) · `dorm-1f`(라운지·방 둘·현관·계단) · `dorm-2f`(방 셋·공용 욕실·계단). `build_hand_interior_room({tileset:"modern_campus", exitWidth:2})` 엔진 검증 5/5 OK(`qa/check-campus-interiors.mts`).
- **문 그림 / 접근칸 / 출입 이벤트 분리:** 교실 문은 같은 맵 안이라 이벤트가 없다. 이벤트는 계단(`sc-stairs-up` ↔ `sc-stairwell-down` 아래 줄)과 건물 출입구 틈에만 두고, 문 위·아래 접근칸은 비운다.

## 조수 길 (`src/ai/campusPolicy.ts`)

- **대상 판정 (`campusTargetFor`):** 의도 선언이 create/modify + (보는 맵이 캠퍼스 **또는** 야외 생성 + 학교·학원·캠퍼스·교실·동아리·교정 낱말/칩셋 이름) — **프로젝트에 칩셋이 있을 때만**. 일본풍 학교는 `jp_city`, 마법 학교는 `wizarding_world` 가 이긴다.
- **실내 길:** 의도 공간이 `interior` 이거나, 공간이 `unclear`/`both` 이면서 교실·복도·기숙사 방 같은 실내 낱말만 있고 야외 낱말이 없으면 `{indoor:true}` 를 돌려 `formatCampusNote` 가 실내 노트(layout 처방, 바닥·벽 id, 판타지·일본 실내 금지)를 붙인다.
- **시스템 프롬프트 (`campusPromptLines`):** 프로젝트에 칩셋이 없으면 아무 줄도 붙지 않는다. 있으면 포인터 줄, 범위에 캠퍼스 맵이 있으면 상세·실내 줄을 붙인다.
- **컨셉 힌트 & 시작 칩셋:** `harness-data/game-concepts/seed.json` `tilesetHints` 와 `BUILDABLE_CONCEPT_TILESETS` 에 함께 등록(`test/source.test.ts` `conceptSource` 가 일치 검사). `startVariety.ts` `KIT_BUILD_LINES.modern_campus` 로 연결한다.

## 활성화

`modern_campus` 는 2026-10-14 번들 배선·활성화를 마쳤다(`ensureBundledTilesets` 가 모든 프로젝트에 심는다). 그래도 `campusPolicy.ts` 는 프로젝트에 칩셋이 존재할 때만 길을 연다.

1. 야외 `bake_mc.py` 가 실내 블록(`campus_interior.py` + `interior_art.py`)을 함께 구워 `modernCampusInteriorSpec.json`·`modernCampusRoomTable.json` 을 산출한다(출구에 `object_gate` 검사).
2. `HAND_INTERIOR_SPECS` (`src/editor/handInterior/builder.ts`) 에 `modern_campus` 사양을 등록해 `build_hand_interior_room`·`list_hand_interior_parts` 가 동작한다.
3. `ensureModernCampusReferences` (`src/project/defaults/modernCampus.ts`, 접두 `mc-`/`mci-`) 가 참고문서를 번들 소유로 연결한다.
4. `seed.json` `tilesetHints` + `BUILDABLE_CONCEPT_TILESETS` + `startRoutePaint.ts` 로 컨셉·시작 맵 경로를 활성화한다.

## 죽은 문 강제 (2026-10-14, known-bugs-fix)

옛 구성기는 건물마다 문 그림을 찍고, 실내 연결은 조수가 건물마다 따로 불러야 했다. 본관만 잇고 강당·별관 문은 말없이 «죽은 문»이 됐고, 알림은 `link_campus_interior` 결과의 안내 문장뿐이라 강제가 아니었다.
지금은 **문 그림과 이음이 한 거래**다.

- 구성기(`campusComposer.ts`): `CampusSpec.entrances`(키트 끝말 또는 `"all"`)에 든 건물만 문 그림을 찍고 길을 문 앞으로 잇는다. 나머지 건물은 `campusDoors.plainFacadePatch` 로 문 칸을 옆 벽 타일로 덮은 **문 없는 벽면**이다(장식 문 금지). 기본값은 문 0개.
- `compose_campus_grounds({entrances:[{building,interiorMapId}]})`(`campusTools.ts`): 건물 이름·실내 맵 존재를 **먼저 검증**하고 다 맞을 때만 깐다(실패하면 맵 불변). 같은 호출에서 `linkEntrance()` 가 접근칸 이동 이벤트와 실내 출구 되돌림을 낸다. `replace:true` 재구성은 옛 `ev_mc_enter_*` 이벤트를 지운다(예전엔 남아 허공 이동이 됐다).
- `link_campus_interior({building|door, interiorMapId})`: 문 없는 건물에 실내를 달 때 문 그림 + 이음을 한 번에 낸다. 이음이 실패하면 문 그림도 안 난다.
- `projectLint` `campus-dead-door`(`src/project/lint/campusDoorLint.ts`, 순수 판정 `src/project/campusDoors.ts`): 캠퍼스 칩셋 맵의 모든 문 그림 칸은 ① 접근칸(바로 아래)이 걸을 수 있고 ② 거기에 존재하는 맵으로 가는 transfer 가 있고 ③ 시작 칸/진입 착지 칸에서 닿아야 한다. 어기면 error(손으로 칠한 맵의 «이음 없음»만 warning). `commitChangeset` 게이트는 새 error 를 막으므로 변조·누락이 저장 전에 거절된다.
- 검증: `node node_modules/vite-node/dist/cli.mjs --script scripts/content/modern-campus/qa/check-campus-doors.mts`(기본 문 0·entrances 본관만·없는 실내 거부·link 로 강당 추가·이음 제거 시 lint error). 참고문서 예제 렌더는 `compose-scene.mts` 가 `entrances:["all"]` 로 문 전체를 보여 준다.
