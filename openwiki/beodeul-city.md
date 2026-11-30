# 버들항 v6·v7 — 로마풍 항구 도시를 편집기 맵·공용 타일셋으로 (beodeul_city)

## 기본 기물 카탈로그

새 프로젝트와 불러온 버들항 칩셋 맵의 왼쪽 **기물**에서 분류별 묶음을 펼쳐 찍거나 한국어 이름·ID·태그로 검색한다. 조수는 `list_tileset_objects({mapId, query:"버들항 기본 기물"})`의 id·크기·태그를 보고 `stamp_tileset_object`로 놓는다. `list_spatial_designs({kind:"object"})`와 `stamp_object`도 같은 구조 킷을 쓴다.

**장면 키트(2026-11-23, object-search-2 레인).** `list_spatial_designs`(kind object) 의 query·place 가 장소를 말하면(편의점 앞·수산시장·조선 장터…) `data.shared.sceneKit` 에 역할 칸(건물·바닥 소품·생활 소품·조명·자연)마다 일상 물건 낱말과 맞는 행, 칸을 돌며 하나씩 고른 `suggested` 한 벌이 붙는다. 사전 `src/assets/objectScenes.json`(장소 146) 은 `scripts/content/object-search/prepare-scenes.mts` 가 상식 초안(`scenes-source.json`)·다른 이름(`scenes-synonyms.json`)을 카탈로그 이름에 맞춰 만든다 — 손으로 고치지 말고 원본을 고친 뒤 다시 돌린다. Sonnet 5.5 측정(요청 40·3회) recall 0.592→0.676, 숫김 요청 20(사전 작성자 미열람) 0.482→0.522. `measure.mts` 는 기물·개념 최대 짝짓기 `recallMatched` 도 낸다.

**계열 기반 묶음과 검색 필터(2026-11-23, object-search 레인).** `src/project/familyObjectBundles.ts` 등록부가 `oprn-atlas` 계열에 이 카탈로그(«버들항풍 기물»)를 단다. 같은 계열 칩셋(실내 v5 `atlas_biome_interior`·건물 덩어리 등) 맵에서도 `list_tileset_objects` 가 이 기물을 `source:"family"` 로 보이고, `stamp_tileset_object` 는 그 킷의 칸만 대상 타일셋에 이식(`tileGrafts`)해 단 뒤 찍는다. 저장 형식은 그대로다. 두 목록 도구는 `place`(장소·용도 — 맞는 행을 앞으로 올리고 거르지는 않는다)·`surface`(floor/water/wall)·`maxWidth`·`maxHeight` 를 받고(`list_spatial_designs` 는 `family`·`mapId` 도), 같은 칩셋의 「이름 A/B/C」「이름 1/2」 변형은 한 행으로 접어 `variantIds` 로 남긴다(Sonnet 5.5 3회 평균 recall 0.548 → 0.591). 순위는 이름이 질의와 같음 → 이름에 낱말 → 태그가 질의와 같음 → 태그에 낱말(`src/editor/tools/objectSearch.ts`). 응답은 요약(총 수·많은 태그 또는 계열별 개수) + 앞 40개 + `nextOffset`. 측정은 `scripts/content/object-search/measure.mts`(요청 40개, 결정적·LLM).

`public/assets/beodeul-objects/catalog.json`이 독립 PNG, 이름, 팔레트 그룹, 통행표, 검색 태그, 세트 소속, 출처의 정본이다. 같은 폴더의 `manifest.json`은 그룹 이름과 순서, 세트별 필수 조각을 정한다. `src/project/defaults/beodeulPlaceableObjects.ts`에서 투명 빈 칸을 제외한 그림을 기존 버들항 칩셋 끝에 이식하고, 이미 저장한 칸은 같은 원본 그림을 찾아 재사용한다. 추가 절차는 [기물 README](../public/assets/beodeul-objects/README.md)에 있다.

## 출처 정정 (2026-10-22) — RTP 파생 칸은 크레딧, 나무는 다시 그렸다

버들항 v6 는 「손 도트 원본」만으로 이루어진 시트가 아니다. 파이프라인(`scripts/content/lib/city_v6/` 의 city6·terrain·pz·pn·pj·pk)이
`assets/jungle-chipset-v6.png`(옛 숲마을 시트를 다시 칠한 것)에서 벽돌·기와·판자·포석길·광장·흙·나무를 잘라 썼다.
- **EasyRPG RTP retro_Exterior(CC BY 4.0) 파생**은 `beodeul_city` 779칸(옛 784칸 중 jungle 땅 칸 5칸은 새 땅 그림으로 바뀌었다), architecture 94, forms 86, reviewed 54칸이다. 길 오토타일 16변형, 광장, 벽돌, 기와, 판자가 여기에 든다.
  크레딧은 `public/assets/ATTRIBUTION.md` 의 `rtp-derived-sheets` 목록에 있다. 굽기 스크립트는 `scripts/content/rtp-attribution/rtp_check.py` 의 `require_credit` 를 부른다.
  목록에 없는 시트에 RTP 화소가 들어가면 굽기가 멈춘다. 새 버들항 시트를 만들면 목록에 한 줄을 더한다.
- **RTP 가 아니고 출처가 불명확한 것**은 활엽수 다섯(oakA·oakB·bushC·bushD·bushE → `bd-tree-*`), 수관·밑동, `beodeul_ground` 나무 칸, `beodeul_warm_trees`, `beodeul_nature` 활엽 수관 윤곽,
  jungle 땅 칸 7·129·160·302·363·365·393·394·423(`lawn16.png` 포함)이다. 숲마을의 Tibo 편집 식생에서 나왔다. 2026-10-22 에 새 손 도트로 칸 번호를 지키며 제자리 교체했다.
  자세한 감사 결과는 `openwiki/copyright-purge.md` 「정정 (2026-10-22)」에 있다.
- **다시 그린 그림의 원본**은 `scripts/content/beodeul-redraw/` 이다. `draw_trees_a.py`(oakA 64×80·oakB 48×64), `draw_trees_b.py`(bushC·bushE 32×32, bushD 48×48),
  `draw_ground_c.py`(땅 363·365·393·394·423, RTP 풀·흙 칸 2502·23169 를 결로 쓴다)가 `art/` 에 쓴다. 시트에 옮긴 자리는 `placements/city.json`(칸·디자인·틴트·뒤집기·어긋남)이다.
  옮기기는 옛 나무를 정확 화소 대조로 찾아 같은 자리·틴트(orig·tint2·tint3·warm-*)·뒤집기의 새 그림으로 바꾼다. **키트 단위로 조립해서**(아래·위 층 겹쳐) 찾아야 한다 —
  시트의 칸은 키트 안에서 이웃이 아니라서 칸 하나씩 찾으면 이웃 칸과 다른 나무로 맞춰져 수관이 칸 경계에서 잘린다(2026-10-22 실측: river-town 윗줄 나무 왼쪽이 세로로 잘림).
- 이 옮기기 도구는 옛 그림과 대조해야 해서 저장소에 없다(옛 그림을 다시 들이지 않는다). 새 그림을 고치면 `beodeul-redraw/*.py` 를 다시 돌리고, 시트는 지금 그림에서 그 자리만 다시 칠한다.
- `append-beodeul-forest-canopy.py` 는 수관 카탈로그(forestCanopy)가 있으면 **제자리 굽기**가 기본이다. 새 수관 타일을 옛 칸 번호에 헝가리안 배정으로 다시 앉히고,
  칸이 모자라면 가장 비슷한 타일끼리 합친다(2026-10-22: 1961종 → 1942칸, 저장된 맵 자리 12902/13407 이 같은 그림). `beodeul_nature` 는 `ensureBundledTilesets` 가
  기존 프로젝트의 칸 수를 늘리지 않으므로 시트를 늘리지 않는다. 번호를 처음부터 다시 매기려면 `--renumber`(저장된 맵의 숲 칸이 바뀐다).
- **여러 그루가 겹친 묶음은 옮기지 말고 다시 조립한다.** `beodeul_ground` 숲 깊이 4종(woodland north·north-open·west·east)은 나무 본체 세 장
  (`tiledata/beodeul-ground/tree-studies/current-<id>-body.png`)을 카탈로그 `anchors` 자리(`pixelX-8, pixelY`)에 발 순서로 겹친 것이다(HEAD 에서 화소 일치 확인).
  화소 옮기기로 바꾸면 가려진 옛 줄기가 기둥으로 남고 수관이 떠서(2026-10-22 VQA r5 반려) 다음 순서로 다시 만든다:
  `node scripts/content/beodeul-tree-studies.mjs`(새 도시 키트 → 본체·연구 그림) → `node scripts/content/beodeul-tree-palette-studies.mjs` →
  `python3 scripts/content/beodeul-redraw/rebuild_woodland.py`(woodland PNG + ground 시트 칸) → `python3 scripts/content/build-beodeul-warm-trees.py`.
  두 mjs 는 `verify-shots/beodeul-tree-variants`·`beodeul-tree-palette` 폴더가 있어야 끝까지 돈다.
- 따뜻한 황록(warm)은 사용자가 옛 나무에서 고른 **모습**이다. 새 색에 옛 공식(R+24·G−5·B−13)을 그대로 쓰면 겨자색이 되어서,
  `tree-palette-studies/warm-redrawn-lookup.json`(값 구간별 색조·채도·명도 목표를 옛 승인 치환표에서 잰 것)을 palette 스크립트가 먼저 쓴다.
  `build-beodeul-warm-trees.py` 는 기존 카탈로그의 칸 번호를 지킨다(빈 칸이 된 자리는 빈 칸으로 두고, 새로 그림이 생긴 칸만 뒤에 붙인다).
- 나무·덤불 키트의 그림자(`beodeul_nature` shadows)는 키트 알파에서 잰다. 나무 모양이 바뀌면 옛 그림자가 수관 옆 초승달로 남는다(tool-village 40곳, VQA r6 반려).
  `python3 scripts/content/beodeul-redraw/reshadow_trees.py` 가 `build-beodeul-nature.py` 의 `shadow_for()` 로 새 그림자를 같은 칸에 다시 칠한다(여러 키트가 쓰는 칸은 교집합, 나무 아닌 키트와 나눠 쓰는 5칸은 그대로).
- **숲 색 (2026-10-22 후속, 「숲이 바닥 풀과 안 갈린다」)**: 잎 색 단의 정본은 `beodeul-redraw/palette.json` 의 `leaf_ramps` 하나다
  (`append-beodeul-forest-canopy.py` 의 `RAMP` 와 `draw_trees_b.py` 가 이 파일을 읽는다). 옛 oak 단의 넷째 단 (110,160,58) 이 잔디 737 (110,153,67) 과 같은 색이라
  나무가 풀에 묻혔다. oak·elm·lime 을 L* 9~48 의 짙은 몸통(그늘은 청록, 빛 쪽은 황록으로 색조를 돌림) + 밝은 햇빛 단(L*≈66~72)으로 다시 잡았다.
  첫 판(색조를 덜 돌린 차가운 단)은 object-gate 화풍 판정자가 원본 그림(art/)을 「평면 채움·단 대비 약함」으로 봐서 단 사이 색조·밝기 간격을 넓혔다.
  Opus 적대 VQA r1·r2 PASS(`harness-data/object-gate/vqa/beodeul-forest-colour/`), 3/4 관문 7/7, 화풍은 조언 FAIL·REFER 를 위임 허용으로 기록(프로필 미보정). 모양·칸 번호는 그대로다.
  색 단을 바꾸면 `bash scripts/content/beodeul-redraw/rebuild_colours.sh` 하나로 다시 칠한다 — 순서: restyle(자기 칸) → `recolour_city_trees.py`(restyle 밖에 놓인 나무 칸 873개,
  orig·tint2·tint3 를 단별 Lab 차로 따라 옮김, 지금 칠한 단은 `art/city_tree_palettes.json`) → 수관 → 나무 연구 → `warm_lookup.py`(따뜻한 황록은 승인 당시 단별 Lab 색조를 지킨다) →
  팔레트 연구 → woodland → warm. 대비는 `measure_forest_contrast.py`(잔디와 ΔE<12 인 잎 화소 비율: #3223 11~18% → 0~7%),
  옛 계보 재유입은 `old_lineage_check.py`(옛 그림은 git 이력에서만 읽는다, 0 이어야 한다). 비교 그림 http://mdc-server:18301/beodeul-forest-colour.html.
  참고문서 그림(`*-native.png`·농장 장면·variants render)은 다시 굽지 않았다 — 옛 #3223 색으로 남아 있다.
- `build-beodeul-ground.py` 는 낡았다 — 돌리면 ground 시트를 112칸으로 다시 만들고 manifest 5천 줄을 지운다. 나중 덧붙이기 스크립트들이 늘린 시트를 되살리지 못하니 돌리지 마라.
- `tiledata/beodeul-variants/` 의 만들기 스크립트(`_lib-5/bd5.py`)는 옛 워크트리 경로를 박아 두었고, 고쳐 돌려도 지금 코드로는 부품·바닥이 달라진다(구멍).
  그래서 `deep-forest-path`·`wheat-roman-road` 의 `render-1x.png` 는 화소 옮기기 뒤 남은 8×8 대조 칸 19곳을 바로 위 8px 로 덮었다. 참고 그림일 뿐 맵 데이터가 아니다.

## 2026-10-05 건물 반려와 사람의 허용/거절 대기열

사용자는 아래 `beodeul_forms`의 ㄱ자집·여관·대장간·창고 4종을 반려했다. 검사 통과를 미적 승인으로 쓰지 않는다. `beodeulForms.ts`는 새/기존 공용 선택 목록에서 이 4종의 본체·그림자·기초 키트를 제거하며, 기존 저장 지도의 칸·그림·통행은 보존한다. 관련 공용 참고문서는 반려를 명시한 과거 기록이다. 긴 민가와 좁은 이층집의 키트만 남긴다.

사용자가 새 지붕·창문·벽 질감으로 10종 저작과 개별 허용/거절을 요청했다. [beodeul-building-review](harnesses/beodeul-building-review.md) 하네스는 원본 도트 부품과 명시한 좌표로 비공개 후보를 만들고, 독립적인 질감·구조 Visual QA 및 숨긴 반려 표본 검사에 모두 통과한 그림만 공개한다. `http://mdc-server:18317/`에서 갤러리·고정 메모/결정 패널로 검수하고 확대/격자/잔디·기존 집/나무와 비교한다. 새 형태 필터 `?ui=3&new=1`도 제공한다. round 3은 타 게임의 시설 표식·실루엣 원리를 조사해 용도별 간판과 지붕 색·높이·몸체가 다른 10종을 추가하며, 기존 10종과 인간 선택은 보존한다. 결정/메모는 저장소 밖 SQLite에 PNG 해시와 함께 저장한다. 미선택·거절은 다운로드 팩에서 제외한다. 새 후보는 사람 선택 전까지 공용 기본값이나 정본 마을에 넣지 않는다. 원본 시트 보정 계약은 기존 beodeul-architecture 경로를 따른다.

2026-09-28. Python 손 도트 합성 그림이던 버들항 v6(100×100, 16px, 세 단)을 **그림 그대로** 편집 가능한 맵과 공용 번들 타일셋으로 옮겼다.
조수(에디터 AI)가 이 타일셋의 참고문서만 보고 「버들항 비슷한 도시」를 깔 수 있는지도 실제 모델로 시험했다(아래 「조수 시험」).
2026-09-29 라운드 2(v7): 오토타일·새 키트·원본과 다른 예시 배치 둘·배치 자를 더하고 조수를 「원본 복제 금지」 과제로 다시 시험했다(아래 「라운드 2」).
같은 날 라운드 3(v8): 「만들다 만」 결과를 고치려고 블록 키트 41종·길 위계·작업 순서·빈 바닥 자를 더했다(아래 「라운드 3」).

2026-10-04 집 출입 실모델 시험: 실제 편집기 조수가 `stamp_object`의 문 좌표 → `build_hand_interior_room`의 별도 실내 → `create_transfer_pair`의 양방향 출입을 저작했다. SQLite 저장·닫기·재로드 후 전용 `player.html`에서 시작점부터 걸어 입장·실내 이동·퇴장과 착지 후 40프레임 유지까지 5비트 전부 통과했다. 참고 이미지 조회에서 선택 필드 `offset:0`을 거부하던 도구 오류를 수정한 뒤 재실행한 결과다. 한 채에 대한 시험이며 모든 키트의 출입을 보증하지 않는다. 정본 id·폴더·해시·실제 스크린샷은 `verify-shots/assistant-house-entry/README.md`, 조수 호출 원문은 `verify-shots/assistant-beodeul-village/door-entry-fixed/e7d2-house-entry/`.

같은 날 사용자가 직접 도트로 문 열림을 그려 GIF로 보여 달라고 요청했다. `scripts/content/build-beodeul-door.py`가 살림집 원본 문(5743/2333)과 같은 문틀에 왼쪽 경첩·안쪽 열림 16×32 8단계를 찍는다. 공용 `beodeul_door`/`tex_beodeul_door` 시트(8열·16칸), 기본 프로젝트 배선과 기존 프로젝트 참고문서 보충은 `defaults/beodeulDoor.ts`/`defaultAssets.ts`; 참고문서 원본 `tiledata/beodeul-door/README.md` → `prepare-beodeul-door-references.mjs` → `beodeulDoorReferences.json`. GIF는 자산 시안이며 기존 출입 이벤트 재생을 연결하지 않았다. 시안 `public/assets/beodeul-door/house-door.gif`, 확대 `door-detail.gif`. 저장·재로드 및 새/기존 프로젝트 등록 근거 `verify-shots/beodeul-door/storage-proof.json`.

후속 공용 적용(2026-10-04): `apply_beodeul_door_animation({mapId,eventId,frameMs?})`을 조수 레지스트리와 안내에 등록했다.
같은 살림집 문 전용이며 시트 16칸을 현 칩셋에 이식한다. 열기 뒤 원래 transfer, 실내 조건부 auto 이벤트가 야외 문을 복원하고 귀환 뒤 야외 auto 이벤트가 닫기 6→0을 맡는다.
일반 맵 이벤트는 transfer에서 끝나므로 뒤에 명령을 붙이는 초안을 수정했다. SQLite revision 4 저장·재로드, 반복 적용 불변, 실제 게임 렌더 0→7→0과 출입 5비트 확인은 `verify-shots/beodeul-door/applied/README.md`.
밝은 잔디 737 원본을 유지하는 접지·꾸밈 공용팩 `beodeul_ground`(48칸, 15레시피)을 추가했다.
`dress_beodeul_ground({mapId,style:"living"|"natural",seed?})`가 2층 그림자·낙엽·흙, 4층 기초·밑동·풀/꽃·살림 소품을 덧그린다.
집 h101 기초의 벽 줄은 ★로 원래 벽 통행을 따르고 문 열은 완전 투명이다. 수관 3×3 나무 두 종류는 밑동, 기존 줄기 3×4 나무는 아래층 그림자를 보강한다.
다른 집에는 전용 기초를 강제하지 않고 집 곁 소품만 배치한다. 정확한 범위/전체 배열/정상·오류 그림은 `tiledata/beodeul-ground/README.md`와 `CATALOG.md`.
공용 그림·정의·용도 `beodeul-ground-dressing`은 새/기존 프로젝트 양쪽에 등록한다. 채팅/Pi 공통 정책은 `promptPolicies.ts`.
`author_beodeul_town`은 river/coast/city 완성 뒤 같은 도구로 마감하고, desert/snow/swamp는 건너뛴다. 재시공 때 이전 이 팩의 덧그림만 제거하고 다시 마감한다.
기존 맵 꾸미기에는 재시공하지 않는다. 실제 조수가 MD 전 페이지와 이미지 2장을 읽고 적용한 후 SQLite revision 5로 저장·재로드했고 키트 출처·반복 메타데이터 보충 후 revision 6을 재로드했다(맵/문 동일).
기초/뿌리 범위와 통행 보존, 실제 플레이 근거: `verify-shots/beodeul-ground/README.md`.

### 나무 연결 보정과 집 5채 작은 마을 (2026-10-04 후속)

첫 접지 판은 3×3 수관 마지막 줄의 투명 여백과 다음 줄 밑동 사이가 끊겨 보였다.
`bdg-tree-neck`을 source 41에 추가해 수관 마지막 행 가운데에 좁은 줄기와 잎을 겹친다.
기존 source 0~40은 유지하며 현재 팩은 48칸 슬롯·42개 그림·16레시피다. 연결 칸은 ★로 원래 수관 통행을 따른다.
`dress_beodeul_ground`는 이미 꾸민 맵에서도 빠진 밑동·연결만 보충하고 다른 꾸밈을 중복하지 않는다.

### 마을마다 다르게 (2026-10-22)

사용자 지적 「마을 만들어 달라 하면 다 비슷하게 만들어 버리는 게 충격」. 원인 셋(조수 능력 루프 1 의 마을 15장 중 10장이 같은 그림):
1. `houseCount` 모드(`beodeulSmallVillage.ts`)가 **고정 배치**였다 — 집 좌표·길·우물이 상수라 seed 를 바꿔도 같은 세 집. 경로 메모와
   `BEODEUL_GROUND_POLICY_LINE` 이 「작은 마을 = houseCount 40×30」을 시켜 「작은 마을」 요청이 전부 여기로 갔다.
2. 모델이 매번 `seed: 7` 을 보냈다(도구 설명이 「생략하면 7」, 메모가 seed 를 인자 예시에 넣음). 같은 선택 + 같은 seed = 같은 마을.
3. 의도 선언 「새 맵이면 이 크기를 그대로 써라」가 작은 마을을 모두 44×28 로 묶었다. 집은 강가·포구 모두 붉은 기와(CITY_HOUSES)뿐.

고친 것(실험 H7 — AI 는 이름 붙은 선택지, 함수가 조화):
- `houseCount` 는 이제 theme 마을(`buildBeodeulVillage`)의 **살림집 상한**이다. 크기를 생략하면 40×32~44×36. 옛 고정 배치는
  `church:true`(예제 마을+교회, 공동마당 예제의 시작점)에만 남는다.
- `roofs`(river·coast): `red` 붉은 기와 · `slate` 청회색 · `moss` 이끼 초가·너와 · `log` 통나무. 사람이 허용한 건물(`bd-house-rv-*`)에서
  살림집만 골라 주색 80%·둘째(돌벽 작은 집) 20%, 앵커(여관 등)는 강조색으로 남는다. 허용 건물은 그림자(2층)·기초(4층)를 같은 원점에
  모든 키트를 찍은 뒤 빈 칸에만 놓는다. 문은 두 칸 높이라 아랫칸 기준으로 맞춘다. 팔레트 집은 키가 커 좁은 띠에 안 들어가면
  같은 자리에서 더 낮은 집을 한 번 더 본다(붉은 기와 기본 마을의 난수열은 그대로).
  `log` 마을은 높은 곳 건물(landmark)·모이는 곳 건물(anchor)도 통나무 무리 강조 건물(너와 양조장·돌벽집)에서 고른다 — 테마 목록
  (`TIER_LANDMARKS`·`spec.anchors`)을 그대로 쓰면 숲속 통나무 마을에 예배당·원통 망루 집·붉은 기와 광장 여관이 섰다(2026-10-31 이세계 고딩 VQA 고블린 마을).
- `water`(river 만): `river` 강과 다리 · `none` 강 없는 숲 빈터·언덕·성벽 안 마을(큰길이 가로지르고 일터는 타작마당). 생략하면 seed 로 셋에 하나꼴 none,
  riverbank 형태는 늘 river(생략 시 none 확률 0.45). 루프 1 의 숲속·산골·장터·성벽 마을이 모두 「세로 강 + 가운데 다리」 같은 뼈대였다.
- `terrain: "highland"`(river, 요청할 때만): 큰길을 맵 아래쪽(H×0.66)으로 내리고 7칸 간격 등고선 세 단. 세 단째는 오를 길 없이 산 숲(`summit`)으로 덮는다.
  새 맵 높이는 46 이상. 독립 검수 「산골 마을인데 산이 없다」(terraces 두 단은 숲속 마을과 같은 뼈대였다).
- `woods: "dense"`: 숲 덩이 목표 50%·씨앗 길에서 3칸·덩이 반지름 7~14, 밭 둘까지 — 숲속 빈터 마을. 「숲속 마을이 트인 풀밭」 지적.
- 단의 동서 끝(남향 절벽 면만 그리므로 1px 선)은 그 위 두 줄에 숲을 둘러 덮고, 160칸 미만 대지 조각은 아랫단으로 내린다.
- 포구 길가 마을의 작은 부두는 잔교 몸통(`jetty-stem`)을 쓴다 — `jetty-west` 맨 윗줄 뒤가 물빛이라 길 아래 풀 위에서 검은 네모로 보였다.
- 성벽 마을: `walls:true`(또는 이름에 성벽·성곽·성문·요새) — 아래 「마을 성벽」 절. 예전의 「성벽 그림이 없다」 안내는 지웠다.
- seed 를 생략하면 `defaultTownSeed`(시스템 설정의 무작위 오프닝 id·맵 목록·이름의 해시) — 같은 프로젝트 상태면 같은 값, 프로젝트나 맵이
  다르면 다른 값. form·terrain·roofs 를 생략하면 그 seed 로 고른다. 결과 `data.seed`·`data.roofs` 로 재현한다.
- 경로 메모(`beodeulTownRoute.ts`)는 「마을의 정체 한 줄 → theme·form·terrain·roofs·forestType·크기」, 요청이 말하지 않은 선택과 seed 는 보내지 않기.
- 작은 포구에서 생선 시장 좌판이 발(막힌 줄)을 물에 둬 매번 「찍기 실패」하던 것을 자리 고르기에서 거른다(`feetOnWater`).
프로브: `bun scripts/qa/beodeul-village-forms-probe.mts --cases river:scatter:flat:5:42x32:moss:4` (6·7·8·9번째 칸 = roofs·houseCount·water·woods).
결과·전후 비교: http://mdc-server:18301/village-diversity-1.html

공용 참고문서에 `SMALL-VILLAGE.md`의 집 전체 배열과 `small-village-example.json`의 네 층 전체 배열,
실제 표본 그림을 추가했다. 생성은 기본 ground 스크립트 뒤 `bun scripts/content/prepare-beodeul-small-village-references.mts`;
기본 참고문서 재생성도 이미 있는 작은 마을 자료를 보존한다. 용도는 현재 MD 4개·이미지 3개이며 새/기존 프로젝트 공통이다.
실제 편집기 조수가 기존 두 나무를 보정하고 ‘버들쉼터’ 집 5채를 만든 뒤 화면을 보며 녹지를 보강했다.
SQLite revision 7 저장·재로드와 전용 플레이어 8비트(모든 집 문 앞 도보 이동·우물 복귀)의 근거는
`verify-shots/beodeul-small-village/README.md`. 기존 문 이벤트·실내·통행은 보존됐다.

## 마을 성벽 bd-wall (2026-10-22, 3판) — 3/4 성벽 길·성문루·망루·계단·쪽문, 눈·사막 변형, 칸 28,544~29,567

1판(#3250, 88조각, 앞면 두 줄)은 사용자 반려(「너무 허접하다, 3/4 가 적용 안 된 것 같다」, 「애들 장난감 같다」). 3판은 처음부터 다시 그렸다.

- **그림**: `scripts/content/beodeul-wall/wall_art.py` — 규칙 함수가 점을 찍는 코드 손 도트(생성 이미지 없음). 기본 296조각 + 눈 덮인 판 `snow:*` + 사막 사암 판 `desert:*`
  (같은 그림을 색 규칙으로 옮긴다: 사막 = 사암 램프·마른 풀, 눈 = 윗면 판석·톱니 윗면·내민 턱에 눈·고드름, 이끼는 눈 덩이). 색은 모두 버들항 시트 앞 칸에 있는 값 —
  `bake_wall.py` 가 조각마다 시트 팔레트 밖 색이 있으면 굽지 않는다(r8 에 넣은 잠금 검사). 빛은 왼쪽 위.
- **기하(한 칸 16px)**: 가로 성벽(북·남) = 윗면 두 줄(판석 통로 + 흉벽) + 앞면 **네 줄(64px — 단층 집보다 높다)**. 세로 성벽(서·동) = 두 칸 폭 윗면만.
  모서리 2×2. 성문루 4×8 = (왼쪽 위, yw−1)부터 윗면 플랫폼 세 줄 + 앞면 다섯 줄. **망루 3×9** = (왼쪽 위, yw−2)부터 플랫폼 세 줄 + 앞면 여섯 줄 —
  한 줄 앞으로 내미니 높이가 두 줄 더 높아야 윗면이 성벽 흉벽 위로 보인다(r7 판정 「망루가 성벽보다 안 솟는다」). 성문 아치 안은 정확히 통로 두 칸(x 16~47).
  플랫폼 윗면 소품(위에서 본 들창·물레·쇠창살 구덩이·돌 탄환·통·상자·화로)으로 윗면이 바닥으로 읽힌다(관문 「정면 입면」 판정 수리).
  그늘: 망루·성문루·계단 오른쪽 성벽 앞면·통로에 짙은 그늘(9열 네 단, 잡색 돌도 가까운 램프로 붙여 어둡게 — 한두 단은 1배에서 묻혔다, r13), 땅 그림자 12행(r14).
  변형: 망루 셋(tower·tower1·tower2 — 윗면 소품 깃대·화로·탄환과 상자, 앞면 구멍 배치·창이 다르다, r11 「모든 망루가 같은 도장」), 성문루 둘(gate1 = 다른 소품 + 깃발 대신 방패), 목록 순서로 돌려 써서 이웃이 같지 않다. 앞면 변형 여덟(a b c e f g h + 드문 d 물빼기 구멍,
  넓은 물때·금·담쟁이·삭은 켜·갈아 끼운 돌) — 넷이면 긴 앞면이 4칸 주기로 보였다(r8). 칸 경계를 넘는 돌은 모든 변형이 같은 모양.
- **쪽문 문루(r11~r15)**: 세로 성벽을 길이 지나는 곳은 성벽 위로 솟은 네모 문루 — 윗면(사방 흉벽·살인구멍 쇠창살, 톱니 사이로 성벽 통로가 보인다)은 길 위 성벽 두 줄,
  앞면은 **늘 두 줄 이상**(r19 부터 아치 없이 화살 구멍·방패 — 길은 동서로 문루 밑을 지나므로 남쪽 아치는 「성벽 통로로 열린 문, 길은 옆 벽에 막힘」으로 읽혔다)이라 길 한 줄이면 앞면 윗줄이 길 바로 위 성벽 줄에 선다(`*_pgw_*_f2u`). 길 두 줄 = f2u·f2l, 세 줄 이상 = fu·fm…·fl.
  덮개돌만 이은 판(r8)은 「길이 성벽에 박혔다」, 한 줄 앞면(r13)은 「하수구 구멍」, 48px 판을 건너뛴 두 줄(r14)은 「납작한 검은 네모」로 반려됐다. 양옆 땅 길 줄에 터널 입 `mo_w`·`mo_e`(성벽 쪽 문설주 돌 두 열 + 거의 검은 네 열에서 열 열에 걸쳐 옅어짐). 문루는 모서리 망루와 한 줄 이상 띄운다(길 끝 줄 ≤ y1−4). 눈 그늘은 시트 눈밭 그늘 세 푸른 색(b0bcd2·a6bcdc·96aacc), 조립 그림 길은 기후와 상관없이 자갈길.
  열린 성문루 뒤 길 두 칸에 `mo_n`. 옛 끝 마감 `*_endS_*`·`*_endN_*` 는 칸 번호만 지킨다(쓰지 않음, 관문 덮개에서도 뺀다).
- **굽기**: `bake_wall.py` — 시트 꼬리 여덟 행(28,544~29,567). 앞 조각 번호를 지키려고 새 조각은 목록 끝에 덧붙인다(기후 변형은 기본 조각 전부 뒤에 같은 순서).
  `--gate-export DIR` = 관문에 낼 조립 그림 18장(기본·눈·사막 × 둘레·작은 둘레·열린/닫힌 성문루·세로 성벽 토막(좁은 둘레 안 — 따로 내면 「앞면 0행」 3/4 FAIL)·망루; 기후 둘레는 투명 바탕 — 한 색 땅이 「평면 채움」으로 잡혔다),
  `--no-gate` = 관문 영수증 없이 굽기(개발용). 조각 이름 → 칸 번호는 `src/assets/beodeulTownWallPieces.json`.
- **둘레 규칙**: `src/editor/tools/beodeulTownWall.ts` `planTownWallRing` = `bake_wall.py` `plan_ring`(해시 `hsh` 도 같은 값 — 곱셈 뒤 섞기).
  `townWallLayout(W,H,seed)`: x0=1, y0=2, x1=W−2, y1=H−8, 망루 수·간격은 seed 로 고른 틀(남 2·4·2, 북 2·3·2)에 ±2칸. 남쪽 망루 윗면 줄(y1−2)도 집 자리에서 뺀다.
  `stampTownWall(map, plan, biome)` 은 위 조각 3층, 성문 터널·땅 그림자·터널 입 그늘 2층(빈 땅에만). 설원 마을은 snow:, 사막 마을은 desert: 판. 계단은 seed 로 둘(0.1~0.44 · 0.56~0.9) 또는 하나, 자리가 다 막히면 가운데부터 훑어 하나는 둔다.
- **조수**: `author_beodeul_town` `walls:true`(이름에 성벽·성곽·성문·요새면 자동). 평지로, river 테마는 강 없이, 크기 +4×+11(3판 성벽 띠).
  `beodeulVillage.ts` 12d 단계가 둘레 띠를 집·나무 자리에서 빼고, 남·북 성벽을 지나는 길이 없으면 남쪽 길을 하나 낸다(치울 수 있는 소품만 치움).
  결과 `data.walls = {gates, gaps, towers, stairs, blockedRoads, southGateRoad?}`. 경로 메모(`beodeulTownRoute.ts`)도 walls:true 를 가르친다.
- **성문 고르기(조수 시험 r1 뒤 수리)**: `wallGate` S(기본)·N·NS — 그 쪽마다 성문루 하나. 가운데에서 폭 12% 안에 지나는 길이 있으면 그 길,
  없으면 가운데 쪽으로 안쪽 길에서 맵 끝까지 새 길을 낸다. 그 밖에서 성벽을 지나던 길은 성벽 띠에서 끊고 안쪽 줄기를 갈림목까지 지운다.
  서·동 틈은 `wallSideGaps:true` 일 때만. 성문 길은 마을 길망까지 빈 땅 최단 경로로 잇고 길 재료로 칠한다. 입구(`data.entrance`)는 성문 바깥 끝.
  r1(수리 전): 「남쪽에 성문 하나」인데 서·동 틈 셋, 성문이 남동 모서리 곁. r5(수리 뒤): 남쪽 가운데 성문 하나, 옆 틈 0, 문 앞 4/4.
- **조수 시험**: 시드 `scene-lessons-seed.json` 의 `walled-beodeul-town`. 실행 `qa-runs/harnesses/assistant-capability/2026-10-22-beodeul-wall-r1..r5`
  (Claude Code Sonnet 5.5 high **조수 대용**, 실제 입력창 경로, SQLite 저장·재로드 일치). 성문 걷기 영상은 출하 player 에서 r5 저장본을 실제 방향키로
  (`r5/.../gatefilm/gatewalk.mp4`). r3·r4 의 집 수 부족(3~4채)은 위 「집 수·길 토막」에서 넓혀 다시 짓기로 고쳤다.
  3판 다시 그림 뒤 `2026-10-22-beodeul-wall3-r1`: 60×46·집 5·광장·망루 5·계단 2, 문 6곳 도달, 저장·재로드 해시 일치. 출하 player 성문 걷기 `.../attempt-1/gatewalk2/film.mp4`(막힌 걸음 0).
- **3판 검수(r11~r21)**: 새 Opus 적대 VQA 를 판마다 새로 띄워 0 major 까지(r17 PASS 뒤 r18~r20 배치 major 로 다시 FAIL, r21 PASS 8/10 —
  `harness-data/object-gate/vqa/beodeul-town-wall-3e-r21/` 공용 관문 자료). `object-gate review` 18장(gate18): 13 PASS · REFER 4 · FAIL 1(망루 화풍) —
  그 5장은 새 Argon 재검수 전부 PASS. 프로필이 미보정이라 18장 모두 「delegated by user to supervisor 2026-10-23」 위임 허용(근거 파일 경로)으로 기록하고,
  옛 판 허용 6장은 `supersede-holds` 로 물렸다. 굽기는 관문을 켠 채(`--no-gate` 없이) 통과한다. 정식 보정 프로필 영수증은 아니다.
- **참고문서**: 번들 `beodeulCityReferences.json` 용도 `beodeul-town-wall`(출처 `tiledata/beodeul-town-wall/`, 그림 `public/assets/beodeul-town-wall/`,
  생성 `wall_refs.py` — 예시 둘레·정상/오류 그림 4종·좌표 검사 `wrong-layer`·`face-missing`·`wall-gap`·`gate-blocked`).
- **기존 프로젝트 — 이식 칸 옮기기(2026-10-22)**: 예전에는 접목(tileGrafts)이 28,544 이후를 쓰는 프로젝트(대부분)가 성벽을 못 받았다.
  이제 `ensureBeodeulCityTileset(tileset, project)` 가 `localTailRelocation.ts` `relocateLocalTail` 로 사본의 로컬 꼬리
  [사본 번들 끝 B, count) 를 지금 번들 끝 뒤로 통째로 민다(한 줄 폭 배수). 칸 표·이식 목록·애니메이션 띠·킷·오토타일·칸 묶음·팔레트·재료 슬롯·
  카운터·턱·미끄럼, 그 칩셋 맵의 네 층·겹침 스택·두들 묶음·절벽 장식·지형 기록, 그 맵을 겨누는 changeTile(맵·공통 이벤트), 같은 칩셋 지형 도장까지 같은 변환.
  B 앞 칸은 그대로, 비운 [B, E) 를 번들 표가 채운다. 앞으로 번들이 또 자라도 같은 함수가 다시 민다(예약 구간 없음). project 없이 부르면 예전처럼 막는다.
  실제 프로젝트 사본 4개 증명(`scripts/qa/beodeul-graft-relocation-proof.mts`): 모든 맵 화소 동일(정규화 뒤·저장 재로드 뒤), 이식 그림 손실 0,
  성벽 마을 332칸·집 5채, 시프트 128~1024. 시험 `test/beodeulGraftRelocation.test.ts`.
- **집 수·길 토막(2026-10-22)**: 성벽 마을이 요청 집 수보다 적게 앉으면 같은 id 로 +8×+6 씩 두 번까지 넓혀 다시 짓고 가장 나은 크기를 남긴다.
  그래도 모자라면 요약 머리에 「집 N채를 요청했지만 M채만 앉았다」를 정직하게 적는다(성벽 없는 마을도). 형태를 생략해 riverbank 가 나오면
  성벽 마을은 street 로 바꾼다(강이 성벽을 뚫었다). 12d 가 성벽에 끊긴 길 토막을 `analyzeCityForm` 막다른 끝 기준으로 깎는다 —
  성문에서 각 집 문 앞까지 길 경로는 보호하고, 그 경로와 2×2 길 덩이를 이루는 옆 칸도 지킨다(길은 두 칸 폭으로 그려져 한 칸만 남기면 풀밭처럼 보였다 —
  Opus VQA r6). 6개 시험에서 남은 막다른 끝은 집 문 앞에서 끝나는 길과 설원 바위 앞 2칸뿐. 증명 사본의 성벽 마을 그림(seed 7)은 riverbank→street 규칙 전이라 강이 성벽을 지났다 — 지금 코드는 street·강 없음.
  Opus VQA r7(`harness-data/object-gate/vqa/beodeul-town-wall-layout-r7/receipt.json`): 넓혀 다시 짓기·강 없음 통과, 성벽 앞 토막 없음. 남은 것: 갈래길은 원래 한 칸 폭(성벽 없는 마을과 같음),
  남문 새 길(southGateRoad)을 칠할 때 옆 열에 길 가장자리 오토타일이 번져 그 위에 들꽃이 놓인다(seed 7 (23,31)), 사막 성벽 마을 아래쪽 빈 모래 띠.
  설원 오두막(snowfield-hut)에서 문 그림 바로 아래 칸에 장작이 놓이고 문 앞 길이 한 칸 옆에서 시작했다(VQA r6).
- **r7 남은 것 수리(3판 작업)**: ① 성문 길 칠하기(`paveCells`)가 `fill_region` 의 「벽과 1칸 틈 메우기」로 옆 길 아닌 칸까지 길 가장자리를 칠했다 —
  내부 전용 인자 `_exactCells`(스키마에 없음)로 정확한 칸만 칠한다. 걷어 낸 소품이 길 밖으로 걸친 칸은 찍기 전 1층(지운 옛 길 가장자리일 수 있다)
  대신 바닥 재료로 다시 칠한다. ② 모래·눈 성벽 마을은 성벽 안쪽 발치 두세 줄(발치 한 줄은 비움)에 4~8칸마다 작은 덩이를 둔다(빈 덩이 채우기가
  성벽 앞에 거의 닿지 않았다). 빈 화면 몫 계산에서 성벽 띠 칸은 뺀다. ③ 설원 오두막 문은 그림 판정이 2열을 골랐지만 문짝은 1열(x 22~32) —
  `find_pick_doors.py` `DOOR_OVERRIDE` 와 `pick-doors.json`·번들 키트 parts 를 1열로(성벽과 무관, 성벽 없는 마을에도 적용).
- **검수**: 새 Opus 적대 VQA 5판(`harness-data/object-gate/vqa/beodeul-town-wall-r1..r5/receipt.json` — r1 FAIL 회색·매끈·끝 마감, r3 FAIL T자 이음,
  r4·r5 PASS). object-gate 그림 6장은 프로필 미보정이라 AI 판정은 참고(둘레·망루·동쪽 틈 FAIL 화풍/정면 인상, 부품·열린 성문 REFER, 닫힌 성문 PASS)이고,
  Opus VQA 뒤 「delegated by user to supervisor 2026-10-21」 허용을 18323 API 로 기록했다. 3/4 관문 정식 통과(보정 프로필 영수증)는 아니다.
- 화면: http://mdc-server:18301/beodeul-town-wall-1.html

## 왕도 아스텔 조각 bd-capital (2026-10-27) — 칸 33,408~, 마당 꼬리 바로 뒤

- **그림**: `scripts/content/beodeul-capital/capital_art.py`(코드 손 도트, 버들항 시트 색만, 빛 왼쪽 위). **굽기**: `bake_capital.py`(그림 해시마다 관문 확인) · `--gate-export DIR` · `--samples DIR` · `--no-gate`(개발 시험만, 커밋 금지).
- **실은 조각(16 키트, 182칸)**: 파란 원뿔 둥근 성벽 탑 3×11(보통 · 불 켠 창 · 서/동 모서리, 0행 = 성벽 윗면 첫 줄 − 4), 운하 수문 4×4(북 안쪽 면 · 남 바깥 면), 광장 분수 4×4(세 프레임), 포고 단 4×2(바닥 층),
  왕실 깃대 1×3, 벽걸이 깃발 1×2 · 방패 1×1(성벽 앞면 위 4층에 겹친다), 왕실 가로등 1×3 · 쌍등 2×3, 운하 선착 계단 1×3(서·동 둑, 바닥 층), 운하 갑문 6×2(가운데 네 열 바닥 층 + 양쪽 둑 물레). 키트 `bd-capital-*`, 칸 묶음 `beodeul:capital_wall`·`_plaza`·`_canal`.
- **운하 3판(2026-10-27 사용자 「cmp-5 운하가 이상하다」)**: 2판(따뜻한 사암 계단 · 가로 널 갑문 앞면)을 버리고 버들항 원본 화소를 바탕으로 다시 그렸다 — 물·둑 테 = 강·운하 물 오토타일(23,089 · 23,153 · 23,137) 화소,
  계단 = 버들항 돌계단(코 dee0dd · 디딤 c4c6c3 · 챌판 그늘 3e403d 5px 주기 + 단마다 엇갈린 돌 이음), 갑문 밑 = 성벽 밑 둑(원본 렌더 47,61 칸)의 물턱·물줄기·물거품·물결 줄, 널 = 부두 널.
- **관문**: object-gate 영수증(프로필 미보정 — 조언) + 독립 Argon 적대 VQA 한 명(r1 은 숨긴 반려 표본 둘까지 통과시켜 무효, r2 에서 반려 표본·남쪽 수문 방패·쌍등을 떨어뜨림, r3 에서 다시 그린 것 통과) 뒤 18323 위임 허용(`by: "delegated"`, 근거 `harness-data/object-gate/vqa/astel-capital-20261027*.{json,md}`).
  화풍 판정자는 계단·갑문·남쪽 수문을 「평면 채움」으로 fail 했다(버들항 원본 계단도 평면이다) — 조언 영수증이 fail 인 그림을 위임 허용으로 굽는다는 뜻이다.
- **꼬리 사슬**: `bake_wall.py` → `bake_gap.py --from-store` → `bake_theme.py --from-store` → `bake_yard.py` → `bake_capital.py`. 앞 스크립트는 시트를 자기 끝에서 자르므로 `bake_yard.py` 가 끝에서 이 스크립트를 다시 부른다. 마당 꼬리가 33,408 을 넘으면 이 스크립트가 멈춘다.
- **기존 사본**: `ensureBeodeulCityTileset` 이 꼬리 칸 표와 `bd-capital-*` 키트·`beodeul:capital*` 묶음을 더한다. 그 자리(33,408~)에 이식 칸이 있는 사본은 받지 않는다(`capitalBlocked`).
- **성문루 깊이**: `bake_wall.py` 가 성문루 양옆 기둥 칸(cx 0·3, 비통행 ×)에 `foot-dy:N`(성문루 밑동 줄까지의 칸 수, 런타임 `characterDepth.ts`)을 단다. 없으면 기둥이 제 줄로 정렬돼 통로를 지나는 캐릭터가 기둥 위에 그려졌다.
- **견본·증거**: `scripts/content/beodeul-capital/sample-map.mts`(새 프로젝트 번들만으로 34×30 견본 → project.sqlite 저장 → 다시 열어 네 층 대조) · `scripts/qa/runtime/astel-capital.capture.mjs`(전용 플레이어, 카메라 1배) · `tiledata/beodeul-capital/evidence/`.
- 『폴른 스타』 왕도 맵(fs_hub 재건, `fallenAstel.ts`)은 사용자가 버렸다 — 이 묶음은 조각만 싣는다.


## 던전 주제 2 꼬리 bd-pick-dungeon-theme2 (2026-10-27) — 칸 33,664~, 왕도 꼬리 바로 뒤
- **왜**: 던전 주제 꼬리(30,848~33,151)는 뒤에 마당 꼬리가 붙어 자랄 수 없다. 출하된 번호를 옮기면(마당 BASE 이동) 저장된 맵이 깨지므로, 큰 조각은 시트 맨 끝에 새 꼬리로 덧붙인다(덧붙이기 전용, 감독 결정).
- **첫 조각**: 마계 바닥 `other.ground` theme-floors-r12 — 224×160 판석 밭(키트 `bd-pick-dungeon-theme2-otherworld-floor` 14×10) + 벽 밑 그늘 줄(`…-otherworld-floor-wall-shade` 14×1), 154칸(33,664~33,817, 두 행).
  시공기(profiles.ts `floor.field`)는 걷는 바닥을 칸 위치로 감아 깔고(방마다 밭 시작 해시 어긋남), 북쪽이 걷지 못하는 칸은 그늘 줄 같은 열. 오토타일은 없다(가장자리 47 변형을 쓰지 않는다).
- **굽기**: `python3 scripts/content/beodeul-dungeon/bake_theme2.py` (칸 정본 `tiledata/beodeul-dungeon/theme2/`). 꼬리 사슬 끝: `bake_capital.py` 가 끝에서 `bake_theme2.py --from-store` 를 부른다. `bake_theme.py` 는 판석 밭(meta `fieldCols`) 항목을 「넘김」 하고 옛 정의를 지운다(옛 칸은 시트에 남아 옛 맵이 그대로 그린다).
- **기존 사본**: `ensureBeodeulCityTileset` 이 꼬리 칸 표와 `bd-pick-dungeon-theme2-*` 키트를 더한다. 그 자리(33,664~)에 이식 칸이 있는 사본은 받지 않는다(`theme2Blocked`) — 시공기는 옛 주제 바닥 키트로 물러선다.
## 동굴 기물 꼬리 bd-pick-dungeon-cave (2026-10-29) — 칸 33,920~, 주제 2 꼬리 바로 뒤
- **왜**: 사용자 「동굴 오브젝트가 너무 허접하다, 계단도 — object-gen 으로 생성해 봐」(vm5 deepseek jrpg 동굴). 회색 원뿔 석순(묘비처럼 읽힘)·민둥 돌기둥(그루터기)·회색 네모 계단(환기구 창살)·1칸 청록 버섯 띠.
- **그림**: object-gen 정본 흐름(참고 그림 → Opus 그리기 → 숨긴 반려 표본 블라인드 검수 → 다시 그리기 → **Opus picker** 고르기). 작업 폴더 `~/.cache/og-dungeon`(팔레트 = `harness-data/dungeon-chipset/palette.json` 램프, 견본 = 버들항 던전 키트 12 + 나쁜 예 3). 고름 정본 `tiledata/beodeul-dungeon/cave/picks/<항목>.png` + `picks.json`(그림 해시·picker 표·이유). 항목: 석순 1×2 · 석순 무리 2×2 · 수정 무리 1×2 · 뼈 더미 2×2 · 빛 버섯 군락 2×1 · 이끼 바위 2×2 · 부러진 돌기둥 1×2 · 내려가는 계단 2×2(바닥 칸) · 올라가는 계단 2×2(벽 앞면 위층).
  - 끝이 뾰족한 것(석순·수정)은 참고 그림 시점 검사가 윗면 없는 「front」로 12장 모두 떨어뜨려 `--n-refs 0`(참고 그림 없이, object-gen 가는 기둥 `reference:false` 와 같은 길)으로 그렸다. 시점 검사·블라인드 검수·관문은 그대로다.
- **굽기**: `python3 scripts/content/beodeul-dungeon/bake_cave.py import` → `bake_cave.py`(관문 통과만, 칸 정본 `tiledata/beodeul-dungeon/cave/cells.*`). 내려가는 계단은 동굴 바닥 칸(25270) 위에 얹어 아래층 칸으로 굽는다(위층이면 캐릭터가 계단 그림 밑에 그려진다). 올라가는 계단은 role wall(받침 규칙 face). `--no-gate --test-out <저장소 밖>` 은 미리 보기 전용. 꼬리 사슬: `bake_theme2.py` 가 끝에서 `bake_cave.py --from-store` 를 부른다.
- **굽기 뒤 옛 저장본 검사 (2026-10-29):** 시트 끝에 칸을 덧붙이면 번들 이식 칸(시트 끝 바로 뒤)이 밀린다. 첫 기둥 굽기(128칸)가 옛 저장본 전부를 「passability 길이 불일치」로 깨뜨려 통합에서 되돌렸다(21fcdff914). 지금은 번들 차이 되돌리기가 «저장 때 번들»을 다시 만들고 `relocateLocalTail` 이 옮긴다(`openwiki/runtime-project-schema.md` 「시트 끝에 칸을 끼운 번들」). 굽는 칸 수는 128(한 줄)의 배수로 맞추고, 커밋 전에 `npx tsx scripts/content/check-bundle-save-compat.mts ~/z-project/assistant-whole-game/suite/runs` 로 실제 저장본 사본을 연다.
- **관문(2026-10-29)**: 프로필 4d8774b517f41638 미보정 → 조언 영수증뿐, 굽기는 18323 사람·위임 허용이 있어야 한다. 묶음 `dungeon-cave-objectgen-1029`.
- **결과(같은 날 저녁)**: 구워진 것은 **부러진 기둥 하나**(2판 그림 `67822819…`, 사용자 판단 「괜찮았는데」 — 18323 에 위임 허용으로 기록, 근거 `tiledata/beodeul-dungeon/cave/decisions/`). 보스 굴 벽가에만 선다(다른 새 기물 없이도).
  나머지 여덟(석순·석순 무리·수정·계단 둘·뼈·버섯·이끼 바위)은 판당 최대 3번 다시 그렸다(규칙: 무채색 윤곽 금지·틴트 윤곽 잉크 `--outline-ink`·고립 화소 금지·1배 가독성). 던전 화풍 묶음(`object-gate.md` 「던전 기물 화풍 묶음」)으로 관문 조언은 대부분 PASS 가 됐지만, **독립 적대 VQA(Sonnet 5.5 high)** 를 넘은 그림이 없어 옛 조각을 유지한다. 반복된 VQA 사유: 1~2px 잡티, 1배에서 무엇인지 안 읽힘(석순이 바위로, 버섯이 수정으로, 계단이 맨홀로), 옛 조각보다 낫지 않음. 작업 기록 `~/.cache/og-dungeon`(gate/·vqa/·jobs/).
  object-gen 고친 것(별도 저장소 `~/object-gen` f26bc3e): PNG 제출에서 반투명 바닥 그림자 키를 정확한 RGBA 로 받는다 — 이 결함 때문에 바위(이끼 바위)는 그림자를 그릴 수 없어 기계 검사에서 매번 떨어졌다.
- **시공기**: `dress.ts` `CK(...)`·`compose.ts` `CAVE_STAIRS` — 구워져 있고 종류가 cave 일 때만 쓰고, 없으면 옛 조각(바이트 그대로, 14종×18판 해시 대조). 계단: 올라가는 2칸 계단은 평평한 벽 2칸 + 옆 여유 1칸, 내려가는 2×2 계단은 둘레 한 칸까지 바닥인 자리, 이동 칸 = 왼쪽 아래. 기존 사본은 `theme2Blocked` 를 따른다(`BEODEUL_DUNGEON_CAVE_KIT_PREFIX`).
- **배치(같은 날)**: 벽가 이끼·버섯은 둥근 덩이(`blob`, 길쭉해지면 그친다), 물가 버섯은 섞어 두 칸 띄움, 장면(둥지·낙석·야영)끼리 맨해튼 8칸 + 창 둘레 한 칸 비움, 낙석 = 큰 바위 하나 + 석순 + 잔돌 삼각형, 방 안쪽 석순은 두 조각 둔덕, 입구 모닥불은 짐 둘을 네 자리 중에서. 수정은 샘굴·보물 굴, 부러진 돌기둥은 보스 굴에만. 검사 `bun scripts/content/beodeul-dungeon-layout-probe.mts cave 1-24` 로 동굴 70판: 한 줄 띠 16→0~1, 트인 바닥 외톨이 1→0.

## 민가·성당 외장: 원본 보존 보정 (2026-10-04 사용자 정정)

사용자 조건은 모든 집의 기초, 창문 다양화, 문 하나, 집별 벽 콘셉트 하나와 교회다.
측면은 필수가 아니다. 원래 버들항 지붕 면·집 윤곽을 유지한다. 후속 사용자 정정에 따라 기와 변경을 철회하고 원본 픽셀로 복원했다. 지적 대상은 stone 지붕 아래 박공 벽이다.
이전 투영 면 전체 재저작(revision 8)은 사용자가 과도한 변경으로 거부했다.
공용 `beodeul_architecture`는 원본 h101_0/h104_0/h112_0/h109_1/h107_0/cathedral을 조립한 뒤
중복 문 제거, 원본 창틀 안의 창문, 돌벽 색조와 stone 박공 벽/중앙 원형창을 허용 영역에서 고친다. 원본 알파 윤곽과 지붕 면 배치는 유지한다.
성당은 원본 푸른 첨탑·지붕을 쓰고 위층 중복 문만 원본 창문으로 바꾼다.
하네스 `beodeul-architecture build → validate → review`는 원본/보정본/변경 픽셀과 시트 배열을 대조한다.
기계 통과는 시각 합격이 아니며 측면 폭·면적을 합격 조건으로 삼지 않는다.

source는 16px/16열/336칸이며 기존 칸 배정을 유지하고 필요한 원본 조각만 추가한다.
`ensureBeodeulArchitectureTileset`는 기존 source count/통행/우선순위를 갱신한다.
`installBeodeulArchitecture`는 현재 source의 통행·우선순위를 기존 graft에도 반영한다.
`author_beodeul_town({houseCount:5})`는 원본 보존 5종, `church:true`는 폭 54칸으로 성당 마당을 연결한다.
`refine_beodeul_village`는 원본 또는 이전 공용 키트의 정확한 전체 배열만 같은 자리에서 바꾼다.
기존 키트 정의를 설치 전에 보관해 이전 시안을 알아보고, 이벤트 집과 점유된 칸은 보호한다.
길·나무·꾸밈·기존 출입 시험/실내를 보존한다.

공용 ground는 기존 48슬롯을 유지한 112칸/21레시피다. 보정 집도 sourceKit별 원본 기초 레시피를 적용한다.
문 열은 투명하고, ★ 기초는 벽 통행을 유지하며 바쁜 꾸밈 칸을 건너뛴다.
공용 참고문서는 5 MD/5 이미지에 원본 보존 사전·정상/지붕 재칠 오류·5채 표본·전체 네 층/사용 graft를 담는다.
사용 graft만 기록해 문서 120,000자 상한을 지킨다.
저장·재로드·화면 근거는 `verify-shots/beodeul-native-restoration/README.md`.
이전 거부 시안 기록은 `verify-shots/beodeul-building-refinement/README.md`에 보존한다.

## 원본 유지 일광·길 경계·잔디 보정 (2026-10-04)

광원/접지 조사 후 사용자가 적용을 지시했다. 원본 건물·나무·기초/소품 도트와 원점, 두 출입 시험 맵은 보존한다.
공용 source beodeul_ground는 앞의 112칸을 그대로 두고 304칸으로 확장한다. 추가 44레시피는 집 6종/수관 3종의 짧은 일광·접촉 그림자, 4×3 저대비 잔디/흙 변화 3종, 원본 길 오토타일 16종의 연석 대비를 낮춘 변형 2개씩이다.
`harmonize_beodeul_daylight({mapId})`는 기존 맵만 보정한다. 그림자/잔디는 2층 빈칸에 넣고 기존 2층 그림과 높이를 보존한다. 길 보정은 원본 형태와 통행을 유지한 1층 graft이며 원래 길 오토타일 connectTileIds에 연결한다. memberTileIds는 바꾸지 않는다. 반복 적용은 중복하지 않는다.
작은 마을 houseCount 시공은 마지막에 자동 적용하고 큰 기후 마을에는 강제하지 않는다. 공통 조수 프롬프트와 참고문서 읽기 계약에 등록한다. 하네스 build/validate/review, 공용 신규/기존 source 등록과 실제 마을 전후·그림자만 비교·정본 저장·재로드·통행 근거는 verify-shots/beodeul-light-ground. 전체 게이트는 실행하지 않는다.

## 풀밭 737 글자 무늬 제거 r2 (2026-10-31, LEDGER J124)

적대적 VQA 가 버들항 마을마다 「풀밭에 글자 모양 반복 무늬 — 워터마크, 체험판 에셋 같다」를 큰 결함으로 매겼다(마을 바닥이 737 한 칸이라 16px 마다 「Sng」「ULL」이 줄지어 읽힘).
출처는 이 저장소 코드다: `restyle-beodeul-ground.py`(#2981, 2026-10-19)의 `grass_body` 가 흐린 잡음을 문턱으로 잘라 짙은 점을 3~8화소 획으로 무리 지었다. 제3자 그림·참고 이미지·글자 렌더는 없다(라이선스 문제 아님).

- 새 바탕 = `scripts/content/beodeul-foliage/grass-body-r2.json` 의 행 문자열(흩뿌린 점·두 화소 짝 + 세로 2~3화소 풀잎, 8-이웃 무리 최대 3화소이고 3화소는 세로 풀잎만, 같은 간격으로 셋 이상 늘어선 점 최소화, 무늬 화소 59 — r1 67). 첫 안(점만 고르게 흩은 것)은 독립 Opus VQA 가 「점 그물·점선」으로 떨어뜨렸다(`opus-vqa-r1-fail.json`). 같은 네 색(#6e9943 바탕·#618c3b·#7aa34b·#84ab52), 칸 번호 그대로.
- `python3 scripts/content/beodeul-grass-unglyph.py [--dry]` 가 r1 바탕과 **같은 자리·같은 색**인 화소만 r2 로 바꾼다 — 풀밭 변형(548·736~749)과 길·물가·숲 가장자리·둑 칸에 복사된 바탕까지 함께 바뀌어 이음매가 맞는다. 버들항 2,982칸 · beodeul_ground 46칸 · beodeul_nature 78칸. 멱등(두 번째 실행 0화소).
- `restyle-beodeul-ground.py` 의 `grass_body` 도 같은 행 문자열을 읽어 다시 돌려도 r2 가 나온다.
- 학습 그림(`beodeul-ground/palette-standard.png`, `beodeul-massing/street.png`, `beodeul-town-wall/*.png`)에는 옛 바탕이 남아 있다(게임 칩셋 아님).
- 3/4 관문: kind terrain 2장(737 4×4 `e0db0973…` · 변형 15칸 `2f18bb3a…`) AI 조언 PASS(미보정 프로필). 독립 Opus 5.5 적대적 VQA r2 pass(`harness-data/object-gate/vqa/beodeul-grass-unglyph/opus-vqa-r2.json`, 그림 같은 폴더) 뒤 18323 묶음 `beodeul-grass-unglyph-1031` 에 **위임 허용**(`by: delegated`, 사용자 → 감독 2026-10-21 규칙)으로 기록 → `check --context bundle` 통과. 비교 그림 `~/claude-viz/beodeul-grass-fix.html`.

## 기본 타일셋 (2026-09-30)

버들항이 **새 프로젝트의 기본 타일셋**이다. `DEFAULT_TILESET_ID = "beodeul_city"`(`src/project/defaults/constants.ts`, 문자열 리터럴 —
7MB `beodeulCityTileset.json` 을 constants 가 import 하지 않게 하려는 것이라 `DEFAULT_TILESET_NAME` 은 `bundled.ts` 항목 이름과 같아야 한다).

- 새 프로젝트: `createBlankProject` 의 시작 맵 `createBlankMap(..., DEFAULT_TILESET_ID)`, 타일셋 목록 맨 앞이 버들항(`defaultTilesets`, `defaultResourceProfiles` 도 기본 프로필을 앞으로).
- 빈 맵 채움: `createBlankMap`/`blankFillTileFor`는 타일셋 메타데이터 또는 번들별 바닥 번호를 고른다. 버들항의 민무늬 잔디는 737(`BEODEUL_PLAIN_GRASS_TILE`)이다. **`TILE.*` 상수는 합본 마을 칸 번호라 타일셋 간 기본값으로 쓰지 않는다.** 버들항에서 240은 벽이다.
- 합본 마을은 번들에 그대로 남는다. 합본 마을 칸 번호에 의존하는 코드·테스트(`createStarterMap`, `createLogCabinShowcaseMap`, `createFarmingDemoProject`, `scripts/natural-village/build.ts`, 테스트 약 540곳)는 `COMBINED_TOWN_TILESET_ID/NAME/TEXTURE_KEY`(같은 파일)와 `combinedTownTileset()` 를 명시한다. "기본"을 뜻하는 곳만 `DEFAULT_TILESET_*`.
- 기존 프로젝트는 이관하지 않는다. 합본 마을 맵은 그대로 합본 마을 팔레트로 그려진다(`verify-shots/beodeul-default/bd-existing-combined-town.png`).
- 조수(2026-10-01 변경): `defaultOutdoorTilesetId`(`forestHarmony.ts`)는 **프로젝트에 버들항이 있고 모든 맵이 버들항이면(= 새 프로젝트) 버들항**, 그 밖(합본 마을·숲마을 맵이 섞인 기존 프로젝트)은 예전처럼 `forest_harmony` 가 있으면 그것이다. 보는 맵의 계열은 `toolRunner.ts` 60~100행의 계열 규칙이 지킨다. 「마을 만들어 줘」는 버들항 프로젝트에서 `author_beodeul_town` 으로 간다 — 아래 「조수 마을 경로」.
- 계열(2026-10-01): 버들항의 `family` 는 **`"oprn-atlas"`(생성 칩셋)** 이다. 시트 JSON 은 `"easyrpg"` 라 숲마을과 같은 계열로 묶였고, 계열 검사(`toolRunner.rejectTilesetFamilyChange`)가 버들항 맵에서 숲마을 새 맵으로 가는 것을 막지 못했다. `createBeodeulCityTileset` 이 덮어쓰고 `ensureBeodeulCityTileset` 이 옛 사본을 고친다.
- `create_map`(2026-10-01): 타일셋의 정본 메타데이터를 우선해 바닥을 채우고, 버들항은 잔디 737을 쓴다(`plainGrassTileFor`, `defaultMaps.ts`). 예전엔 모든 칩셋에 합본 마을 번호 240을 넣어 다른 타일셋에서 벽·장식처럼 보였다.
- 시작 마을(2026-10-01): 「예제로 시작」(`projectStartSeed.ts`)은 `createBeodeulStarterMap`(`src/editor/content/beodeulStarterMap.ts`) — `author_beodeul_town` 40×30 seed 7(주택가·시장 둘·저택) 뒤 오른쪽 남는 띠를 비우고 첫 띠 아래 길(2줄)을 동쪽 끝까지 잇는다. 첫 구간 뼈대가 (가로-1, 시작 y)에 다음 맵 문을 달기 때문이다. 시작 칸 (3, 13). `createStarterMap` 자체와 샘플 모험(`createDefaultProject`)은 합본 마을 칸 번호로 꾸민 것이라 그대로다. (옛 첫 실행 안내 `firstRunGuide.ts` 는 2026-11-28 제거.)
- 몬스터 수집 도로(2026-10-01): `author_wild_route` 가 버들항 맵도 깐다(`wildRouteBeodeul.ts`) — 합본 마을 경로와 같은 길 계획(`planRouteCorridor`)을 포석·짙은 잎 풀(11628)·버들항 나무 키트로. **버들항엔 키큰 풀이 없어 풀숲은 짙은 잎 풀 대용이다** — 손 도트 키큰 풀을 시트에 더하는 일은 남았다. 이것이 없던 동안(#1789~) 새 프로젝트의 몬스터 수집 첫 구간 뼈대(AI 인터뷰 시작·예제로 시작)는 이 도구에서 멈췄다.
  - 2026-10-06 다시 손봄(「1번 도로가 엉망진창」): 시내 포석 → **`버들항 모랫길`** 오토타일, 잡음 경로의 계단 대각선 → **꺾임 비용 경로**(`routePathStraight`, 방향을 상태에 넣은 다익스트라) + 경유점까지 갔다 되돌아온 막다른 가지 잘라 내기(`pruneLoops`),
    풀숲에 잘려 남은 4칸 이하 모랫길 토막은 풀밭으로. 숲은 2칸 격자 흩뿌림(덤불 점박이) → **숲 벽**(`plantBeodeulForestWall`): 크기로 나눈 나무(3×3 수관·3×4 줄기 나무·2×2 덤불)를
    위에서 아래로 벽돌처럼 엇갈려 붙이고, 아래가 트인 앞줄엔 줄기 나무, 맵 하나에 수관·줄기 한 종씩. (2026-10-24 이후: 아래 「숲 벽은 수관 오토타일」 — composer 가 아니다.) 길섶엔 깊은 숲길 세트 1칸 소품(`dressBeodeulVerge`).
    도구가 맵에 `mapRole: "field"` 를 붙이고, `stamp_object` 는 필드 맵에 마을·항구·농장 소품(bd-house·block·harbour·garden…, bd-pick-fishing-port·riverside-mill·vineyard·walled-market·wheat-roman 등)을 `settlement-prop-on-route` 로 거부한다(`routePropPolicy.ts` — 조수가 1번 도로에 통발·건조대·밀단을 찍었다).
    남은 것: 수관 사이 풀밭 이음매(키트끼리 겹칠 수 없다), 키큰 풀 그림. 계약 `test/wildRouteBeodeul.test.ts`.
- 계열 규칙(`isCombinedTownCompatibleTileset`)은 합본 마을 계열 기준 그대로다.

### 빠른 집·도로 도구 (2026-10-03)

높이 도구의 「집」은 버들항에서 반목조 집 3종(붉은 꽃/초록 창틀/불 켠 창)과 통나무 집 3종(초록/파랑/붉은 문)을 기본 카드로 보여 준다.
`src/editor/beodeulQuickHouse.ts`가 공용 `bd-mpart-*` / `bd-out-*` 부품의 실제 윗층 배열로 조립한다.
근거는 타일 참고문서 「저택·외곽」의 `bd-manor-kits.md` / `bd-outskirts-kits.md`와 부품 그림이다.
드래그 너비는 반목조 최소 7칸/통나무 최소 5칸, 최대 24칸. 반목조 새 집은 `bd-mpart-gable` 원본 5×4 박공을 중앙에 올린 4행 지붕이 기본이다. 「지붕 형태」에서 3행 모임 지붕도 고른다. 통나무 집은 원래 3행 지붕을 쓴다. 층은 2행짜리 띠를 온전히 반복한다(최대 9층).
「지붕만」 모드는 벽 너비/층수를 유지하며 지붕 너비와 반목조 집의 형태를 바꾼다. 기존 생성 집은 지붕에서 끌어 벽·창·문 월드 좌표를 유지한 채 조절한다. 기본 「기존 형태 유지」는 너비만 바꾸며, 명시한 형태 변경은 지붕 높이에 맞춰 스탬프 원점을 옮긴다. 너비는 벽 이상~24칸이다. 옛 kit ID/그림은 유지하고 새 박공 ID에 `_joined_gable`을 붙여 구분한다. 직접 덧칠/다른 배치와 겹친 집은 보호한다.
박공의 양쪽 사선 C칸이 지붕 중앙 M칸과 겹칠 때는 `bd-manor-small` 원본 (3,2)/(7,2)의 합성된 upper 칸을 쓴다. 투명한 박공 C칸만 대입하면 셀 전체의 뒤 지붕을 지워 봉우리 양옆에 구멍이 난다. 좁은 집에서 C칸이 지붕 끝 L/R 안에 있으면 해당 합성 M칸을 끼워 넣지 않는다.
AI `place_terrain_house` / `resize_terrain_house_roof`의 `roofForm: "gable" | "hip"`도 같은 조립기를 쓴다. 지붕 수정 보호는 최종 배치를 재조립해 비교하므로 형태 변경을 허용해도 벽 수정 예외가 생기지 않는다. 근거: `scripts/qa/gabled-roof-audit.mts`, `verify-shots/gabled-roof/SUMMARY.md`.
초록 고스트와 확정은 같은 계획을 쓰며 문 앞까지 빈 평지를 검사한다. 저장된 기존 집은 원래 크기로 고를 수 있다.
아래층은 비워 두어 기존 잔디를 유지하고, 새 그림이나 타일 번호를 만들지 않는다. 숲마을 그림으로 대체하지 않는다.
「도로」는 버들항 길 포석 `beodeul_road_autotile`(몸통 3221)을 먼저 고른다. `TILE.DIRT`나 다른 칩셋의 길 번호를 쓰지 않는다.
실제 새 프로젝트 기본 선택, 3종 크기 드래그, 포석 교차로, 시야 ON/OFF, 출하 플레이어와 SQLite 재로드 증거는 `verify-shots/beodeul-building/`.
계약·조작은 [지형 도구 모음](terrain-design-suite.md#빠른-집과-도로).

### 팔레트 실측 (2026-09-30, 헤드리스 chromium, dev 서버, 1600×900)

| | 버들항(빈 새 프로젝트) | 합본 마을 |
|---|---|---|
| 팔레트 첫 타일 (페이지 부팅 포함, 콜드 dev) | 약 19~20초, 992칸으로 시작 | 약 18~22초, 195칸 |
| 팔레트 DOM `.chipset-tile` | 23,936 (패널 24,036 노드, #app 24,754) | 195 (패널 308, #app 약 1,020) |
| 필터(분류) 전환 | 0.74~2.3초 | 65~126ms |
| 타일 클릭 | 171~525ms | 약 72ms |
| 전체 채움 | 배치 128칸×`setTimeout(0)` 로 약 60초 | 즉시 |

**가상화 적용 후 (2026-10-01, 같은 조건, `perf/palette-virtual`).** `tilePaletteVirtual.ts` 가 보이는 창 + 위아래 18행·좌우 1열만 DOM 에 둔다(칸 수 512 초과인 커스텀 팔레트만; 이하는 예전 전체 렌더).

| | 이전 | 이후 |
|---|---|---|
| 팔레트 DOM `.chipset-tile` / 패널 노드 | 23,936 / 24,036 (측정 4,705~8,545 은 지연 채움 도중) | 969 / 970 |
| 필터(분류) 전환 | 1.1~1.5초 | 42~100ms (`refreshPaletteFilter`: 툴바·보조 패널 재빌드 생략, 목록만 교체) |
| 타일 클릭 | 약 295ms | 39~75ms(부하 잡음 큼) |
| 스크롤 프레임 p50 / p95 | 67ms / 495ms | 약 19ms / 64~80ms — **16ms 목표 미달** |
| 합본 마을 | (기준) | 같은 값(가상화 문턱 미만, 경로 불변) |

스크롤은 유휴 프레임 비용이 칸 수가 아니라 **격자 전체 높이**에 비례했다(헤드리스 소프트웨어 래스터 추정; contain·will-change·content-visibility 무효). 스크롤 중 추가 비용은 칸 추가·제거 시 스타일 재계산이며 행 버퍼를 늘릴수록 줄어든다(1행 360~520ms/s → 18행 약 80~160ms/s). 측정 스크립트·전후 JSON·스크린샷은 `verify-shots/palette-virtual/` (`bench.mjs`, `behavior.mjs`, `pdiff.py`). 기본 화면 픽셀 diff 는 두 타일셋 모두 0.

분류 보정(코드): `tileMeta` 에 role 이 없는 타일셋은 「지형」이 0칸이었다 → 태그(grass·road·plaza·sand·walk·cliff…)로 usage 추정(`tilePaletteFilter.ts inferTerrainUsage`), 버들항 지형 2,482칸. **「물」 10,719칸은 그대로다** — 무늬 없는 일반 물칸 10,591개가 `water` 태그를 다 갖는다(`beodeulCityTileset.json` 데이터). 고치려면 `python3 scripts/content/build-beodeul-city.py --no-render` 로 JSON 을 다시 만들 때 일반 물칸 태그를 `water-plain` 등으로 나눠야 한다(이번엔 재생성하지 않음). 잔디·광장·오토타일 앞쪽 고정 구역은 미구현.

앞쪽 배치: 잔디 737 은 5행, 광장 8~22행. 그러나 길·물·모래 **오토타일 본체는 맨 끝**(길 23015~, 물 23025~23152, 모래 23160~, 179~181행)이고, `지형` 필터는 0칸, `물` 필터는 10,719칸(과대 분류)이다. 구조물 키트 286종은 팔레트 칸이 아니라 `stamp_object`/구조 보조로 찍는다. 후속: 자주 쓰는 칸 고정 구역, 지형 분류 수정, 가상화.

## 무엇이 어디에 있나

| 무엇 | 위치 |
|---|---|
| 그리기 파이프라인 (Python) | `scripts/content/lib/city_v6/` — 입구 `city6.py`, 키트 `city6_kits.py`, 소품 `city6_props.py`, 렌더 `city6_render.py`, 움직임 `city6_anim.py`, 메타 `meta.json`, QA `qa-v6.json`. 출력 폴더는 `CITY6_OUT`(기본 `/tmp/j8city6`). 바탕 칩셋 사본 `assets/jungle-chipset-v6.png`(v6 를 그릴 때의 정글 시트, 뒤에 바뀐 번들 시트와 달라 고정), 잔디·물 견본 `assets/lawn16.png`·`water16.png` — **이제 `/tmp`·홈 폴더를 읽지 않는다**(옛 `addons2.py` 가 `/tmp/j8city` 를 경로 맨 앞에 넣어 모듈 13개가 거기서 읽혔다) |
| 편집기 쪽 추가 출력 | `city6_render.py` 가 같은 실행에서 `city6_ground.png`(물체 전 땅), `city6_grid.json`(점유·단·절벽·물·문·계단·다리·잔교), `city6_objects.json`+`objects/*.png`(물체마다 투명 그림), `city6_houses.json`, `city6_people.json`(주민) 을 더 쓴다. `CITY6_NO_PEOPLE=1` 이면 주민 그림만 빼고 그린다(주민은 이벤트가 된다) |
| 칸 자르기 | `python3 scripts/content/build-beodeul-city.py` (`--no-render` = 렌더 다시 안 함) → `public/assets/beodeul-city/beodeul-city-chipset.png`(v7: 2048×2992, 128열, 23,936칸), `src/assets/beodeulCityTileset.json`, `src/assets/beodeulCitySheet.json`, `tiledata/beodeul-city/map.json` |
| 원본 렌더 사본 | `tiledata/beodeul-city/render/`(주민 없음, 칸을 자른 원본) · `render-full/`(주민 포함 = `/tmp/j8city6/city6.png` 와 화소 0 차이) |
| 타일셋 정의 | `src/project/defaults/beodeulCity.ts` `createBeodeulCityTileset` / `ensureBeodeulCityTileset`(칸 수가 다른 옛 사본의 칸 표·키트·오토타일과 같은 id 번들 용도를 새것으로) / `ensureBeodeulCityReferences`(빠진 용도 추가) |
| 공용 배포 | `src/assets/bundled.ts` 한 줄(`tex_beodeul_city`) + `bundledChipsetGeometry.ts`(128열) → `defaultAssets.ts` `ensureBundledTilesets` 가 새 프로젝트·기존 프로젝트 모두에 만든다. `tilesetHarness/combinedTown.ts` 의 RM2k3 투명 칩 표에서 뺐다(칸 층은 렌더에서 잘랐다) |
| AI 참고문서 | `python3 scripts/content/prepare-beodeul-city-references.py` → `src/assets/beodeulCityReferences.json`(v7: 용도 6 · MD 24 · 그림 44 · JSON 218KB · 그림 3.4MB(128색 팔레트 PNG); v6 는 용도 4 · MD 17 · 그림 21, 그림은 `/assets/beodeul-city/references/*.png` 경로 — 바이트 없음) + MD 사본 `tiledata/beodeul-city/references/*.md` + 변조 검사 결과 `tiledata/beodeul-city/qa-tamper-checks.json` |
| 정본 저장 | `node scripts/content/save-beodeul-city.mjs` → v7 `.oprn-projects/beodeul-city-r2-20260929`(git 밖, 맵 `beodeul_v7`), 증거 `tiledata/beodeul-city/storage-proof-r2.json` (v6: `beodeul-city-20260928`, `storage-proof.json`) |
| 예시 배치·배치 자 | `bun scripts/content/author-beodeul-layouts.mts [--only hilltop\|estuary]`(배치 정의 `scripts/content/lib/beodeul-layout-specs.ts`, 자 `scripts/content/lib/beodeul-metrics.ts`) → `verify-shots/beodeul-layouts/<id>/`(render·recipe·metrics·map·변조 그림 `err-layout-*.png`·`tampers.json`). 배치 하나 약 3분 |
| v7 그림 추가분 | `scripts/content/lib/city_v6/terrain7.py`(오토타일 16변형) · `road_fix7.py`(두 번째 길 감사) · `kits7_common.py`/`kits7_manor.py`/`kits7_outskirts.py` → `tiledata/beodeul-city/kits7/*.json·up.png·lo.png`(저택 40·외곽 55 키트) |
| 재로드 렌더·화소 비교 | `bun scripts/content/render-beodeul-city.mts` → `verify-shots/beodeul-assistant/reloaded-render.png`, `pixel-diff.json`, `diff-*.png` |
| 조수 시험 | `bun scripts/qa/beodeul-assistant-run.mts --project <폴더> --label fresh|existing --map <id> --new 100x100` → `verify-shots/beodeul-assistant-r2/<label>/`(라운드 1 결과는 `verify-shots/beodeul-assistant/`). 빈 폴더면 편집기 「새 프로젝트」와 같은 빈 프로젝트에서 시작 |
| 증거 페이지 | 라운드 1 `~/claude-viz/beodeul-assistant-proof.html`, 라운드 2 `~/claude-viz/r2-beodeul.html`, 라운드 3 `~/claude-viz/r3-beodeul.html` (http://mdc-server:18301/r3-beodeul.html) |
| 블록 키트 (v8) | `build-beodeul-city.py` 의 v8 절(`_Canvas`·`block_*`·`BLOCKS`) → 번들 키트 `bd-block-*` 41종 + 표 `tiledata/beodeul-city/blocks-v8.json`(문 앞 칸·가장자리 출구) |
| 조수 스킬 | `assistant-skills/city-block-assembly/SKILL.md` — 이 브랜치에는 스킬 번들러(`bundle-assistant-skills.mjs`, agent/atlas-policy)가 없어 스킬 본문은 아직 못 읽는다. 대신 **참고문서 `bd-work-order`(번들 소유)와 `author_beodeul_town` 도구 결과·노트가 같은 절차를 조수에게 준다** |

## 칸 자르기 규칙

- 칸마다 **아래층 = 땅 렌더**(포석·판석·물면·절벽·다리 상판·바닥 키트), **윗층 = 최종 그림이 땅과 다른 화소**(집·성·나무·소품·처마·연기·날개·배)를 불투명으로.
- 원본 한 바퀴 24장면(물 8·풍차 8·연기 12·배/분수/깃발 4)을 칸마다 계산해 주기 p(1·2·3·4·6·8·12·24)로 줄이고, p>1 이면 p칸을 이어 붙여 `animationStrips {baseTile, frames:p, fps:8}` 한 줄. 1,699줄. 한 줄은 시트의 한 행 안에 둔다.
- 같은 그림(같은 장면열)·같은 층·같은 통행은 한 칸을 같이 쓴다. 통행은 칸마다 다를 수 있어 키에 넣었다.
- 통행은 Python 점유 격자에서: 길·광장·성벽길·성문·다리·계단·잔교·풀밭(절벽 가장자리 포함) = 걸음, 물·절벽면·담·건물·소품·나무 = 막힘.
  계단은 절벽면 위, 다리는 물 위에 있으므로 계단·다리·성문·성벽길은 먼저 걸음으로 판정한다(이걸 빠뜨려 처음엔 문 앞 72곳 중 다수가 끊겼다).
  윗층 칸은 그 칸이 걸음이면 ★(사람 위에 그려짐, 처마·굴뚝·나무 윗부분), 막힘이면 y 정렬되는 막힌 물체.
- 시트는 오토타일이 없다(원본 자리에서 잘린 칸). 그래서 조수용 재료는 **키트**다: 구역 8(왕성·저택·포룸·성당 언덕·풍차 들·강/다리·서쪽 항구·항구, 두 층 채움), 건물 70(이름 있는 건물 12 포함)·소품 34·나무 8 조각(물체의 투명 그림을 원래 칸 오프셋 그대로 잘라 새 칸으로, 아래층 -1).
  `stamp_object({objectId:'kit:beodeul_city/<id>'})` 로 찍힌다(`sharedDesignCatalog.ts` `kitObjects`). 땅 재료 네 가지(`버들항 풀밭`·`길 포석`·`광장 판석`·`물`)는 오토타일 아닌 면 채우기 그룹이다.
- tileMeta 는 칸 23,936개가 모든 프로젝트에 실리므로 짧게(이름표·한 줄 설명·층·통행) 했다. 번들 JSON 6.5MB.

## 정본 저장·재로드 (2026-09-28)

- project id `ad468208-0287-4f27-a50e-20d10536a0cd`, `.oprn-projects/beodeul-city-20260928`, revision 1. 맵 `beodeul_v6` 100×100, 주민 이벤트 122.
- 재로드 `isDeepStrictEqual` 프로젝트·맵·타일셋 모두 true. 편집기 통행(`isPassable`) 대 Python 점유 격자 10,000칸 중 불일치 0(걸음 2,907칸).
- 재로드 맵을 저장소 렌더러(`scripts/qa-game/render.mts` → `editor/mapTileDraw`, 각 띠 0번 장면)로 그려 비교:
  주민 없는 원본과 **0화소 차이**, 주민 포함 `city6.png` 와 29,508화소(1.15%) 차이 — **전부 주민 122명 그림 상자 안**(상자 밖 0). 주민은 타일이 아니라 NPC 이벤트로 옮겼기 때문이다.
- 기존 프로젝트: 저장된 `saltflat-fields-20260928` 를 읽어 `ensureBundledTilesets` 를 돌리면 `beodeul_city` 와 참고문서 4용도가 생기고, 참고문서를 지운 사본은 4용도가 다시 채워진다.

## 조수 시험 — 「버들항 비슷한 로마풍 항구 도시를 깔아줘」

`scripts/qa/beodeul-assistant-run.mts`: 정본 SQLite 프로젝트를 읽고(편집기 로드처럼 `ensureBundledTilesets`), 100×100 `beodeul_city` 맵을 만든 뒤
Pi 런타임(`runPiAgent`, 채팅 패널과 같은 도구·참고문서 읽기 게이트)을 실제 모델로 한 번 돌리고, 결과를 같은 저장소에 저장·재로드·렌더한다.

- 모델: `klb/claude-opus-5.5`(생각 high). klb 는 번들 모델 목록에 없어 `~/.omp/agent/models.yml` 의 공급자 정의로 모델 객체를 만든다 —
  `piAgentRuntime.ts` `RunPiAgentOptions.model` 을 더했다(없으면 예전처럼 목록에서 정확히 찾는다). 키는 증거에 남기지 않는다.
- 도구 노출: 채팅 패널은 의도 선언(LLM)으로 쓸 만한 도구를 고른 뒤 core + 발견 도구 + 그 도구를 보낸다(`plainTurn.ts` → `buildSessionRegistryTools`).
  헤드리스에서는 선언을 지도 시공용으로 고정했다(33개). 전체 275개(약 600KB)를 매 호출 싣지 않기 위해서다. `find_tools` 로 넓힐 수 있다.
- 결과·도구 호출·판정은 `verify-shots/beodeul-assistant/{fresh,existing}/summary.json`·`trace.json`·`render.png` 와 증거 페이지에 있다.

### 결과 (2026-09-28, 두 번)

| | 새 프로젝트 | 기존 프로젝트(소금 평원 필드 사본) |
|---|---|---|
| project id / 폴더 | `2b631748-…` `.oprn-projects/beodeul-assistant-fresh-20260928` | `dc69bd7c-…` `.oprn-projects/beodeul-assistant-existing-20260928` |
| 시간 · 턴 · 도구 호출(실패) | 24분 · 40 · 178(2) | 24분 · 43 · 171(2) |
| 참고문서 | list 5 · read 27, 4용도 모두(문서·그림 22종) | list 5 · read 23, 4용도 모두(20종) |
| 구역 키트 | 8/8, 모두 원본 원점 | 8/8, 모두 원본 원점 |
| 새로 찍은 건물 · 소품 · 나무 | 23 · 10 · 31 | 27 · 16 · 33 |
| 문 앞 도달(큰길 62,33 에서) | 23/23 | 27/27 |
| 원본과 같은 칸 | 65.1% | 64.8% |
| 구역 밖 물체 칸(원본 1,855) | 1,069 | 1,232 |
| 저장 후 재로드 동일 | true | true (로드 때 `beodeul_city` 가 새로 생김, 기존 맵 5장 그대로) |

판정: 조수는 도구로 참고문서를 읽고 **버들항과 비슷한 도시를 깔았다.** 그러나 절반 이상은 구역 키트를 원본 좌표에 찍은 복사이고,
스스로 설계한 가운데 마을은 원본보다 성기고(물체 칸 58~66%), 길은 오토타일이 없어 포석 대표 칸 사각형이다.
강 윗줄기(33~36열 0~23행, 74칸)는 어느 구역 키트에도 없어 두 결과 모두 빠졌고, 기존 프로젝트 결과는 가운데 운하 72칸을 덮었다.
실패 2회는 두 번 모두 첫 `fill_region` 이 `layer is not defined` 로 죽은 편집기 버그(`constructionTools.ts` 결과 data 의 없는 변수)였다 — 고쳤다.
다음에 고칠 것: 강 전체를 한 키트로, 길 포석·물가에 오토타일, 문서의 「원본 좌표 = 정답」을 「원본은 예시, 새 배치 규칙」으로.

## 라운드 2 (2026-09-29, v7) — 원본이 아닌 도시를 가르치기

라운드 1 조수는 구역 키트를 원본 좌표에 찍어 원본의 65%를 복사했다. 라운드 2 의 목표는 **같은 조각으로 다른 배치**를 깔게 하는 것.

### 무엇을 더했나
- **오토타일 셋**(`terrain7.py`, 16변형 N=1 E=2 S=4 W=8): `버들항 길 포석`(연석 2px) · `버들항 물`(돌 둑, 8장면) · `버들항 모랫길`(잔디 가장자리).
  `edgeConnects`+`outsideConnects` 둘 다 켰다 — 당시 `fill_region` 이 쓰는 `resolveAutotile` 은 뒤의 것만 봤다(2026-11-07 부터는 둘 중 하나면 된다 — `openwiki/editor-ai-tools.md` 「오토타일 재성형은 붓과 한 규칙」).
  맵 가장자리는 이어진 것으로 봐서 길·강이 맵 밖으로 나가는 모양이 된다.
- **강·폭포·다리·항구 키트 10**: 라운드 1 에서 어느 키트에도 없던 윗 강 74칸(`bd-river-upper`), 곧은 강·운하·굽이, 아치 다리, 폭포 둘, 호수 항구(83×15), 항구 광장.
- **귀족 저택 4 + 정원 2 + 부품 34**(`kits7_manor.py`), **성 밖 목조집·우물 광장·장작 + 부품 49**(`kits7_outskirts.py`). 부품 조립표는 `tiledata/beodeul-city/kits7/*.json` 의 `assembly`.
- **잔디 무늬 조각 6**(`bd-ground-lawn-*`): 원본엔 6×6 빈 풀밭이 없어서(빈 칸 738개가 전부 틈) 밝기가 같은 잔디 칸 10종을 고정 난수로 섞어 만든다.
- **구역 키트 가장자리 정리**: 이웃 집·지붕 꼭지를 잘라 내고(그림자 칸은 같은 종류의 그림자 없는 칸으로), 왕성 양 끝 성벽 기둥·저택 옆 강 한 줄 → 잔디, 해자 양 끝은 물 오토타일 막힌 끝.
- **v6 잔결함**: 나무 변형·색조, 빨랫줄 5줄, 밀 색(`wheat7`, 칩셋 색만), 두 번째 길 감사(`road_fix7.py`), 넷째 다리, 잔교를 땅으로.
- **그리기 파이프라인이 /tmp 를 읽던 마지막 구멍**: `pj_demo.py` 가 `sys.path` 맨 앞에 `/tmp/j8city` 를 넣어, 그 뒤 모듈(shapes·pi·pz·roman·sheet2)이 전부 /tmp 사본에서 왔다.
  v7 의 밀·빨래 색 수정이 렌더에 안 들어간 이유가 이것이었다. 고친 뒤 렌더 차이 7,055화소(밀·건초·빨래), 칸 번호는 그대로.
  확인법: `python3 -c "import sys;sys.path.insert(0,'.');import palette;palette.apply();import pv,shapes;print(shapes.__file__)"` (lib/city_v6 에서) → lib 경로여야 한다.

### 예시 배치 둘과 배치 자
`scripts/content/author-beodeul-layouts.mts` 가 편집기 도구만으로 「언덕 위 성읍」(`hilltop`)과 「강어귀 항구」(`estuary`)를 깔고,
`beodeul-metrics.ts` 로 잰다. 둘 다 원본과 같은 칸 0.45%·0.53%, 결함 0, 문 43·52곳 모두 포장 길망 도달.

배우며 찾은 도구 함정:
- `fill_region` 은 칠한 칸 옆 **한 칸 틈**(벽 사이 잔디)을 메운다(요약의 「벽 틈 메움 N칸」). 키트 둘레에 잔디 칸이 있는 포룸·풍차 옆에 거리를 나중에 칠하면
  짧은 길 토막이 생긴다 → 그 거리를 먼저 칠하고 키트를 찍은 뒤, 출구 칸만 다시 칠해 연석을 맞춘다.
- 칸별 이웃 수로 막다른 길을 재면 2칸 폭 거리의 끝(이웃 2)은 안 보인다 → `deadEndStreets`(끝 줄 2~3칸 검사).
- 잔디 무늬 조각은 땅 키트라 「키트가 소유한 칸」에서 뺀다(뺐더니 그 위에 깐 막다른 길이 보였다).
- 변조 4종(문 앞 궤짝 · 막다른 곁길 · 같은 집 셋 · 다리+둑길 빠짐)을 같은 자로 검출해 참고문서의 오류 그림으로 쓴다.

### 참고문서 (v7)
용도 6 · MD 24 · 그림 44. 「도시 한 장 조립」을 「원본은 예시」로 다시 썼고, 「배치 규칙」(구역 키트 17종 출구 칸 표·거리 끝 규칙·집 줄·다리 갑판 행·물),
예시 배치 둘(도구 순서·100×100 역할 격자·렌더), 「자동타일과 강·폭포·다리·항구」, 「귀족 저택과 성 밖 목조 마을」 용도를 더했다.
그림은 128색 팔레트 PNG 그대로 저장한다(RGB 로 되펴 저장하던 것을 바꿔 9.0MB → 3.4MB). 번들 JSON 220KB, 이미지 바이트 없음.
옛 시트(칸 수가 다른) 사본은 `ensureBeodeulCityTileset` 이 칸 표와 **같은 id 의 번들 용도**를 새것으로 바꾼다(칸 번호가 옛 시트 것이라). 저자 용도는 그대로.

### 정본 (v7)
project id `6f86ae29-f2a4-4c06-a396-511f972cea52`, `.oprn-projects/beodeul-city-r2-20260929`, 맵 `beodeul_v7`, revision 2.
재로드 deepEqual 프로젝트·맵·타일셋 true, 통행 불일치 0/10,000(걸음 2,943), 재로드 렌더 대 주민 없는 원본 0화소 차이.

### 조수 재시험 (klb/claude-opus-5.5, 「원본 좌표에 찍지 말고 새로 설계, 예시도 베끼지 말 것」)
`bun scripts/qa/beodeul-assistant-run.mts … --label fresh|existing --map beodeul_like --new 100x100`, 증거 `verify-shots/beodeul-assistant-r2/{fresh,existing}/`.

| | 새 프로젝트 | 기존 프로젝트(소금 평원 필드 사본) |
|---|---|---|
| project id / 폴더 | `ecb372c8-…` `.oprn-projects/beodeul-assistant-r2-fresh` | `dc69bd7c-…` `.oprn-projects/beodeul-assistant-r2-existing` |
| 시간 · 턴 · 도구 호출(실패) | 50분(Pi 실행 상한 3000초에서 멈춤) · 38 · 192(0) | 42분(스스로 끝냄) · 40 · 224(1 — 참고문서 선행 읽기 게이트) |
| 참고문서 | list 7 · read 41 | list 7 · read 29 |
| 원본과 같은 칸 | **0.45%** (라운드 1: 65.1%) | **0.43%** (라운드 1: 64.8%) |
| 예시 배치와 같은 칸(대부분 빈 잔디) | 언덕 위 10.2% · 강어귀 14.4% | 8.0% · 12.8% |
| 구역 키트(원본 원점에 찍음) | 성·저택·포룸·성당·풍차 5/5 + 호수 항구, 원점 일치 0 | 5/5 + 호수 항구, 원점 일치 0 |
| 새 키트 쓴 것 | 저택 1, 목조집 11, 다리 4, 항구 광장 | 저택 1 + 정원 2, 목조집 5, 다리 4, 잔디 무늬 23 |
| 집 · 나무 · 소품 | 40 · 26 · 7 | 53 · 36 · 6 |
| 문 → 육지 / 포장 길망 | 50/50 · 50/50 | 58/58 · 58/58 |
| 막다른 칸 / 막다른 넓은 거리 / 물에 끝남 / 막힌 문 앞 / 같은 조각 일렬 | 1 / 1 / 1 / 0 / 0 | 2 / 1 / 0 / 0 / 0 |
| 저장 후 재로드 | 맵 동일 true, 저장소 두 번 읽기 동일 | 맵 동일 true, 저장소 두 번 읽기 동일 |

「새 프로젝트」는 도중에 키트 가장자리 정리 전 번들(반쪽 이웃 집이 붙은 포룸 등)로 돌았다 — 실행 중에 번들을 고쳤다. 「기존 프로젝트」는 정리 후 번들이다.
프로젝트 전체 deepEqual 은 두 결과 모두 false 로 기록됐다: 실행 결과 객체 대 저장소 재로드의 차이는 기존 프로젝트에서 `database`(actors·classes…)·`system.titleScreen`,
즉 저장소가 옛 데이터를 읽으며 채우는 기본값이다. 맵은 칸까지 같고, 저장소를 두 번 읽은 결과끼리는 deepEqual true·sha 같음.
판정: 원본 복제는 사라졌고(같은 칸 0.4%), 구역 배치·강 흐름·다리·집 줄을 스스로 설계했다. 약점은 격자처럼 고른 거리망, 막다른 길 한두 곳, 강의 꺾임 한 번, 빈 잔디.

## 라운드 3 (2026-09-29, v8) — 블록 키트로 빈 풀밭 없애기

감독 실측: 라운드 2 두 결과 모두 맵의 31~33%가 빈 잔디, 20×15 화면 35개 중 11~16개가 40% 넘게 빔. 같은 폭 바둑판 거리, 블록마다 집 한 줄 + 뒤는 빈 잔디.
원인은 조립 단위가 **집 한 채**였던 것(찍기 96~136번, 시간 상한). 라운드 3 은 단위를 **블록 하나**로 바꿨다.

### 무엇을 더했나
- **블록 키트 41종** `bd-block-<종류>-<가로>x<세로>[-b|-c]`: 주택가·상가(13칸은 집 두 줄 + 6행 뒷골목, 8칸은 한 줄 + 뒷마당),
  시장, 정원 저택(a 작은·b 탑·c 담쟁이), 성 밖 목조, 항구 창고(b 야적장), 성당 앞. 크기 10/14/20 × 8/13/17.
  원본 좌표를 옮기지 않고 조각을 틀에 새로 조립한다(`_row`·`_scatter`·`_topup` — 뒷마당 빈 잔디 20% 이하까지 소품).
  문은 모두 블록 아래 변. 표: 문 앞 칸 x, 블록 안 문 앞(골목), 가장자리 포장 칸 N/S/W/E.
- **빈 바닥 자** `emptinessOf`(beodeul-metrics): `open` = 물건 없는 걷는 비포장 땅(감독 실측에 가장 가깝다), `lawn` = 물건 없는 기본 잔디.
  20×15 화면마다 비율, 40% 초과 수. 라운드 2 를 같은 자로 다시 재면 open 34.7%·11/35, 29.7%·10/35.
  옛 예시 배치도 비어 있었다: 언덕 위 50.0%·24/35, 강어귀 35.7%·16/35 — 조수가 예시에서 빈 도시를 배우고 있었다.
- **블록 반복 자** `blockRepeats`: 같은 줄·열에서 20칸 안의 같은 블록 id, 한 맵 3번 이상.
- **예시 배치 `blocks`**: 대로 4칸 2줄(가장자리 줄에 가로등·가로수) · 거리 2칸 · 골목 1칸 격자, 블록 34개(31종, 이웃 반복 0),
  공원 대각선 거리(3칸 가로 조각을 줄마다 비껴 칠함), 호수 항구 + 부두 길. 빈 바닥 10.8%·0/35, 문 120 모두 길망.
- **참고문서 용도 `beodeul-city-blocks`**(작업 순서·시간 예산, 길 위계·굽은 길, 블록 표, 그림 3). 작업 순서를 새 용도에 둔 이유:
  라운드 3 이전 프로젝트엔 이 용도가 통째로 없으니 `ensureBeodeulCityReferences` 가 빠진 용도로 심는다(있는 번들 용도는 다시 쓰지 않는다).
  같은 칸 수 사본에는 `ensureBeodeulCityTileset` 이 없는 배포 키트만 id 로 덧붙인다(기존 프로젝트 시험에서 블록 키트·용도가 로드 때 붙는 것 확인).
  7용도 · 28문서 · 48그림, JSON 248KB, 그림 4.1MB(이미지 바이트 없음).

### 배우며 찾은 것
- **블록을 찍은 뒤 거리 전체를 다시 칠하면 안 된다.** `fill_region` 의 벽 틈 메움이 블록 가장자리 한 칸 잔디를 모두 길로 만들어 블록에 톱니가 생긴다
  (첫 예시: 막다른 칸 47·넓은 거리 28). 뒷골목 끝 바깥 한 칸만 다시 칠한다.
- `lay_path` 는 한 칸 폭 8방향 선이라 두 줄을 나란히 그어도 계단 두 줄이다. 넓은 굽은 길은 행마다 가로 조각을 비껴 `fill_region`.
- **참고문서 무게가 곧 시간이다.** 첫 라운드 3 시험은 29번 읽고(선행 읽기 게이트가 용도의 그림을 전부 요구, 블록 용도 그림 10장) 턴당 입력 약 13만 토큰,
  22턴 50분 중 30분이 계획 → 블록 0개로 시간 상한(빈 바닥 45%). 블록 용도 그림 10 → 3, 블록 표 역할 배열 삭제, 블록 예시 문서의 100×100 격자 삭제 뒤 다시 돌렸다.
  증거 `verify-shots/beodeul-assistant-r3/fresh-try1/`.

### 조수 재시험 (klb/claude-opus-5.5, 라운드 2 과제 + 「블록 키트로」, 블록 25종 번들)
`bun scripts/qa/beodeul-assistant-run.mts --project … --label fresh|existing --map … --new 100x100`(기본 `--round r3`), 증거 `verify-shots/beodeul-assistant-r3/`, 표 `compare.json`.

| | r2 새 | r2 기존 | **r3 새** | **r3 기존** |
|---|---|---|---|---|
| 시간 | 50분(상한) | 42분 | **42분(스스로 끝냄)** | 50분(상한, 도시는 거의 다 깔림) |
| 도구 호출(찍기/칠하기) | 192(96/32) | 224(136/32) | 189(85/46) | 173(86/42) |
| 블록 키트 | 0 | 0 | 20 | 20 |
| 빈 바닥 open · 40% 넘는 화면 | 34.7% · 11/35 | 29.7% · 10/35 | **15.1% · 0/35** | **14.1% · 0/35** |
| 원본과 같은 칸 | 0.45% | 0.43% | 0.33% | 0.52% |
| 막다른 칸+넓은 거리 / 물에 끝남 | 2 / 1 | 3 / 0 | 0 / 3 | 12 / 0 |
| 같은 블록 가까이 반복 | — | — | 5 | 0 |
| 문 → 길망 | 50/50 | 58/58 | 73/73 | 72/72 |
| project id | `ecb372c8-…` | `dc69bd7c-…` | `0243f842-…` `.oprn-projects/beodeul-assistant-r3-fresh` | `dc69bd7c-…` `.oprn-projects/beodeul-assistant-r3-existing` |

저장 후 재로드 맵 동일(두 결과 모두). 적대적 시각 QA(새 서브에이전트): 빈 풀밭은 해소, 「만들다 만」 느낌이 일부 「복사해 붙인」 느낌으로 바뀜 —
새 프로젝트는 같은 블록이 한 열에 2~4번(시장·저택 교대, 목조 4연속), 기존 프로젝트는 동서 가로수 대로가 생겨 길 위계가 처음으로 보임.
공통으로 남은 것: 성 아래 절벽 조각·성 옆 잔디 테두리, 운하가 항구 앞 난간에서 끊김, 호수 항구 키트의 넓은 수면·짙은 녹색 사각형·막다른 길, 시장 3곳 과다.
QA 뒤 변형 16종·반복 자·반복 금지 규칙(이웃 금지·맵당 2번)·물길/잔디 테두리/나란한 길 규칙을 더했다 — **이 뒤로는 조수를 다시 돌리지 않았다.**

### 정본 (v8)
project id `ad9dadcc-3b40-40ed-93c2-64393550de06`, `.oprn-projects/beodeul-city-r3-20260929`(`BEODEUL_ROUND=r3` 기본), 맵 `beodeul_v7`(맵은 v7 그대로, 타일셋에 블록 키트·새 용도),
revision 1. 재로드 deepEqual 프로젝트·맵·타일셋 true, 통행 불일치 0/10,000, 재로드 렌더 대 주민 없는 원본 0화소 차이. 증명 `tiledata/beodeul-city/storage-proof-r3.json`.

## 다음 방향 (보류 — 이번에는 다시 그리지 않음)

사용자가 다음 판 참고로 준 그림 세 장. 저장소에 두었다.

1. `tiledata/city-refs/noble-manor-forest-house-rmxp.jpg` — **귀족 저택**: 반목조 흰 벽, 붉은 비늘 기와 지붕과 지붕창, 창가 꽃상자,
   좌우 대칭 정형 정원과 자갈 십자 길, 화분 속 사이프러스, 가로등.
2. `tiledata/city-refs/outskirts-wooden-houses.png` — **성 밖 외곽 나무집**: 통나무·널판 집, 가파른 나무 너와 지붕, 모랫길, 우물 있는 자갈 광장.
3. `tiledata/city-refs/itch-structure-ref.jpg` — **조립 구조 참고**(화풍이 아니라 짜임): 저택·빅토리아풍 집을 재사용 부품의 쌓음으로 본다.
   - 부품: 지붕(가파른 모임·망사드 + 평평한 머리, 너와 줄, 밝은 용마루·어두운 처마) / 박공·지붕창 / 층 띠(처마돌림 선반으로 나뉨) /
     모서리·칸 사이 붙임기둥 / 되풀이되는 아치 창 칸 / 기단(주춧돌 줄).
   - 변형은 같은 부품에서: 민짜 / 덩굴(이끼·담쟁이가 지붕 끝·기둥을 타고 흘러내림, 밑동 덤불) / 부서짐.
   - 옆 탑: 둥근·팔각 탑에 원뿔 지붕, 본채에 붙는다.
   - 입구는 따로: 기둥 박공 현관, 꼭지 장식 기둥 사이 앞으로 나온 계단(계단은 걸음, 기둥은 막힘).
   - 낱개 소품: 담쟁이 아치, 낮은 돌 난간·담, 산울타리 덩이, 돌 사당·묘비.
   - 1px 어두운 외곽선, 왼쪽 밝은 면·오른쪽 그늘 면, 지붕 처마·선반 그림자로 깊이.
   → **버들항의 저택·귀족 구역을 이 부품 조립(지붕/박공/층 띠/붙임기둥/창 칸/탑/현관/계단)으로 옮기고 부품마다 덩굴 변형을 둔다.**
   지금 저택은 한 장짜리 그림(`bd-house-manor` 13×11)이라 부품으로 나뉘어 있지 않다.

## 농장 beodeul_farm 2판·3판 (2026-10-14, 1판 2026-10-13 PR #2489 다시 그림) — 경작지 `farmland`·`farmland_watered` · 작물 · 울타리 · 헛간·닭장

농사 런타임(`playSceneFarming.ts`)은 맵 타일셋에서 오토타일 그룹 id `farmland`(또는 `builtin_farmland`)를 찾아 경작한 칸을 그 그림으로 그린다(`farmlandGroupForTileset`).
**물 준 칸은 2판부터 `farmland_watered` 그룹의 같은 마스크 칸으로 그리고 틴트를 얹지 않는다**(`wateredFarmlandGroupForTileset`; 그룹이 없는 타일셋은 예전처럼 마른 흙+틴트).
그룹이 없으면 단색 흙 사각형 폴백이다.

- **그림**: 코드 손 도트 행 문자열 `scripts/content/beodeul-farm/farm_art.py`(16px, 3/4 시점, 버들항에서 뽑은 팔레트 글자). 1판(Sonnet)이 「거칠다」고 반려돼 전부 다시 그렸다:
  흙은 4행 주기 이랑 몸통 + 둑 윤곽 + 남쪽 앞면 2단 + 잔디 그림자, 작물은 칸 밖으로 넘치지 않게 찍는다(`wrap=False`), 울타리는 공용 말뚝(머리 윗면 4행) 하나를 모든 조각이 쓴다.
  세로 줄 가로대는 말뚝 **옆면**에 붙인 위에서 본 띠다(앞면을 덮으면 판정자가 「윗면 0행 기둥」으로 읽었다) — 그래서 서쪽 둘레 `v` 와 동쪽 둘레 `vE` 가 따로 있다.
  문은 가로 울타리와 같은 비례의 **열린 틀**(위 띠장 윗면 2행+앞면 2행·사선 빗장·끝 세로대·아래 띠장, 틈은 투명) — 꽉 막힌 널판은 「정면 입면도」로 FAIL 했다.
  헛간 6×6(기와 지붕·건초 다락 박공·X 빗장 두 짝 문·돌 기초) · 닭장 3×3(널 지붕·문 하나·알 상자·경사판). 생성 이미지·사람·글자 없음.
- **굽기**: `python3 scripts/content/beodeul-farm/bake_farm.py [--gate-export DIR]` — 시트 **꼬리 덧붙이기**(앞 216행 그대로, 뒤 6행), 칸 표·오토타일·칸 묶음·키트 갱신, 멱등.
  **굽기 안에 3/4 관문이 걸려 있다**: 현재 그림 해시의 PASS 영수증이 없는 새 칸은 비워 두고, 이미 번들에 있던 칸(1판 번호)이 막히면 exit 2.
  `bake_picks.py` 가 시트를 다시 자르면 꼬리가 사라지므로 그 끝에서 이 스크립트를 자동으로 다시 부른다(`--dry` 제외).
- **칸 번호**(`BEODEUL_FARM_BASE = 27648`, 총 28,416칸, 1판 번호 그대로 + 덧붙이기):
  마른 흙 27648~27652 / 27776~27780 / 27904~27907 · 물 준 흙 +6열(27654~ … 27913) ·
  작물 28160~28168(밀 싹·자람·익음 / 배추 / 토마토) + **28169 씨 뿌린 이랑** ·
  울타리 28288 가로 · 28289 세로(서쪽 둘레) · 28290 NW · 28291 NE · 28292 SW · 28293 SE · 28294 문 · 28295 서끝 · 28296 동끝 · 28297 세로 북끝 · 28298 세로 남끝 · 28299 홀로 선 말뚝 · **28300 세로(동쪽 둘레 `vE`)** ·
  헛간 27664(6×6, 행 0~5 열 16~21) · 닭장 27672(3×3, 열 24~26). 건물 윗 줄(헛간 3·닭장 1)은 ★ 통과, 아랫줄은 막힘.
- **`farmland` 그룹**: neighborhood 8, 멤버 14칸(몸통·4변·4모서리·외딴 점·오목 모서리 4). 가장자리 바깥은 잔디 737 화소를 구워 넣어 어느 칸 위에도 얹힌다.
  `farmland_watered` 는 같은 윤곽의 팔레트 한 단 어두운 판. 오토타일 id 와 `beodeul:farm*` 칸 묶음(`farmland`·`farmland_watered`·`farm_crops`·`farm_fence`·`farm_buildings`)은 번들 소유.
- **키트**(`bd-farm-*`, 번들 소유): `plot-soil`·`plot-wheat`·`plot-mixed`(4×3) · `plot-cabbage`(5×4) · `plot-tomato`(4×3) · `plot-sowing`(5×4) · `fence-run-4` · `fence-v-3` ·
  **`fenced-plot`(7×6, 둘레 울타리 + 남쪽 문, parts gate)** · **`barn`** · **`coop`**(parts entrance). 흙은 아래층, 작물·울타리·건물은 윗층. `routePropPolicy` 는 필드 맵에 헛간·닭장을 거부한다.
- **기존 프로젝트**: `ensureBeodeulCityTileset` → `extendPickedParts`(꼬리 칸 표) + `mergeShippedFarm`(그룹·묶음) + `mergeShippedKits`(`bd-farm-`). **예외**: 꼬리가 생기기 전에 저장돼 27,648번 이후 칸에 `tileGrafts` 를 이미 쓰는 사본은 농장 칸을 받지 않는다.
- **장면·검사·참고문서**: `npx vite-node --script scripts/content/beodeul-farm/farm_scenes.mts [--out DIR] [--refs]` — 엔진 렌더러로 장면 5개(조각보 밭·농가 마당·과수원과 목장·마을 텃밭·파종)를 그리고
  `checkFarm`(작물이 흙 밖·흙 가장자리 모양 불일치·울타리 틈·문 막힘·문 앞 길 없음·건물이 흙 위·겹침)을 돈다. `--refs` 는 `farm_refs.mts` 로 `public/assets/beodeul-farm/`(아틀라스·장면·오류 그림 4)과
  `tiledata/beodeul-farm/`(사전·실행 순서·예제 배열·오류 예제)을 쓰고 `beodeulCityReferences.json` 의 용도 `beodeul-farm` 을 갱신한다(조작 4종 모두 검출 확인). 장면 증거 `verify-shots/beodeul-farm/`.
- **적대적 시각 QA(한 번, 2026-10-14)**: 장면 5개에서 결함 10건(1폭 길이 너덜함·씨 이랑 안 보임·문짝 너무 어두움·마당 소품 일렬·과수원이 덤불 덩이·닭장 길 없음 등) → 한 번 고쳐 다시 그림. 밀 익음이 밭 옆 가장자리로 2px 넘는 것은 받아들였다.
  `door-unreached` 검사는 이 QA 에서 검사기가 놓친 결함으로 더했다.
- **런타임 확인(LLM 없음)**: `farm_runtime_check.mts` + `farm_runtime_compose.py` — life-full 픽스처의 농장 맵을 버들항으로 바꿔 괭이질 23·심기 23·물 주기(반쪽→전부→반쪽)·하루씩 성장·수확(감자 11)을 실제 런타임 함수로 돌리고,
  스텁 씬에 `renderFarmOverlays` 를 불러 칸마다 기대 마스크의 마른/물 준 칸 번호와 틴트 없음을 대조한다 — 2026-10-14 실측 어긋남 0.
- **3/4 관문(object-gate, 2026-10-14)**: 27항목(흙·물 준 흙 terrain, 작물 10 organic, 울타리 13 frame, 헛간·닭장 structure) **PASS 27/27 — 프로필 `ca6aaa9c55194dc5` 미보정이라 「임시 통과」**.
  세로 울타리는 옆면 띠로 다시 그려 통과, 문은 두 번 FAIL(얇은 기둥 / 꽉 막힌 널판) 뒤 열린 틀로 통과. 실패 영수증도 지우지 않고 남겼다. 프로필이 보정되면 다시 받아야 한다.
- **3판 화풍 정렬(2026-10-14, 사용자 「농장 칩 분위기가 버들항과 너무 다르다」)**: 헛간·닭장을 버들항 민가 문법(테라코타 기와 행마다 한 단씩 내려가는 램프·용마루 막새·처마 밑 회벽 그늘 4단·3폭 목재 보·1단 돌 기초)으로, 울타리는 윤곽 #2a1a0f·말뚝 5폭으로(2폭·1행까지 줄인 판은 3/4 관문 전부 FAIL), 작물은 버들항 텃밭·밀밭 톤으로, 버들항에 없던 색 4개를 없앴다. 새 칸: 반듯한 흙길 오토타일 `beodeul_farm_lane`(27680+마스크, 재료 「버들항 농장 흙길」, 번들 소유 `BEODEUL_FARM_AUTOTILE_IDS`)·풀 무늬 6(27808~27813). 울타리는 낱개 영수증 + 조립 표본 `fence_assembled` 영수증(부품 예외)으로 덮인다. 장면 6 「마을 가장자리」 추가, 비교 `~/claude-viz/farm-style.html`.
- **작물 그림의 한계(남은 일)**: 런타임 작물은 여전히 스프라이트 시트(`FARMING_CROP_SPRITE_ASSETS`)에서 그린다(밀·배추는 그 시트에도 없다). 시트 작물 칸은 맵에 타일로 놓는 용도다.
- **조수**: `create_farm_plot`·`author_beodeul_town` 설명에 「밭 하나 4×3~8×5 직사각형마다 쓰임·울타리·2폭 길, 띠 전체를 흙으로 메우지 말 것, bd-farm 키트, 참고문서 beodeul-farm」을 넣었다. 실제 조수 실행 검증은 아직 없다(할당량) —
  나중 실조수 시험은 「농장 마을」 요청이 울타리 친 밭 여러 개+길+헛간을 내는지, 띠를 흙으로 메우지 않는지 볼 것. 마을 생성기(`authorBeodeulTown`)의 자체 밭은 아직 포도밭+숲 울타리를 쓴다.
  허수아비·우물은 새로 그리지 않았다 — 기존 `bd-pick-wheat-roman-road-scarecrow`·`bd-prop-well_roofed` 를 쓴다.

## 남은 것

- (v7 에서 해결) 땅 재료 오토타일 없음 → 길·물·모랫길 오토타일. v6 잔결함(막다른 길·물띠 줄무늬·일렬 반복·원색 밀밭) → 고침.
- 왕성 키트 아래 절벽 양 끝은 잘린 단면이다(끝 마감 그림 없음). 예시 배치는 나무 무리로 가린다.
- 원본 정본: 북쪽 절벽이 x≈55 에서 풀밭 한가운데서 끝난다(단 차가 동쪽으로 이어지지 않음, v7 적대적 QA 중대 1).
- 바닥 풀밭은 한 가지 칸이라 넓게 비우면 여전히 납작하다(잔디 무늬 조각은 옅다).
- 23,936칸 tileMeta 가 프로젝트마다 실린다(타일셋 JSON 약 7MB).
- (라운드 3) 호수 항구 키트 자체의 결함(짙은 녹색 사각형·안쪽 막다른 길·연꽃 넓은 수면)은 키트 안이라 조수가 고칠 수 없다. 구역 키트의 블록 맞춤판(성·포룸 가장자리를 판석으로 닫은 판)은 아직 없다.
- (라운드 3) 참고문서 선행 읽기 게이트가 용도의 그림·문서를 전부 요구해 물·구역 키트 용도(그림 13·8장)를 건드리면 턴당 입력이 커진다 — 판 하나로 묶는 것이 다음 일.


## 조수 마을 경로 (2026-10-01) — 「마을 만들어 줘」가 버들항으로 안 가던 원인과 수리

원인 세 가지(수리 전): ① 바깥 새 맵 기본이 숲마을(`forestHarmony.ts::defaultOutdoorTilesetId`) ② `author_village` 는 버들항을 `village-tileset-mismatch` 로 거절 ③ 의도 노트·도구 노출·마을 계약(`villageContract.ts`, `plainTurn.ts`)·`formatPiVillageNote`(`executionRoute.ts`)가 전부 `author_village` 한 방 숲 경로로만 몰았고 블록 키트·`check_city_form`·참고문서는 안내하지 않았다.

- 도구 `author_beodeul_town`(`src/editor/tools/authorBeodeulTown.ts`): **`theme:"city"` 일 때** 블록 키트 `bd-block-*`(+`bd-harbour-lake`)를 열·띠로 조립한다(2026-10-01 오후부터 기본 theme 은 마을 문법 `river` — 아래 「마을 문법」 절). `mapId`(기존 버들항 맵은 잔디로 지우고 통째 재조립)·`name`·`id`·`width`·`height`(기본 60×60)·`seed`·`harbour`(폭 83 이상). 원작 배치를 베끼지 않는다. 오프라인 검증 `scripts/qa/beodeul-town-offline.mts`: 빈 바닥 7.5~10.3%, 문 앞 전부 도달, 결함 0.
- `author_village` 는 대상이 버들항이면 `author_beodeul_town` 으로 **되돌려 보낸다**(`authorVillageToolDef.ts::rerouteToBeodeulTown`). 넘길 때 인자 글(이름·groundTheme)에서 theme 을 고른다: 도시·로마·블록 → city, 사막·오아시스 → desert, 설원·겨울 → snow, 늪·습지 → swamp, 항구·포구·바다 → coast, 그 밖 river. 「city」 낱말은 tilesetId `beodeul_city` 에도 있어 보지 않는다.
- 노트: `src/ai/piAgent/beodeulTownRoute.ts::beodeulTownTargetFor` 가 LLM 의도가 `author_village`/`author_beodeul_town` 를 고르고 대상 맵(없으면 프로젝트 바깥 기본)이 버들항일 때만 버들항 노트를 만든다. `executionRoute.ts` 는 이 노트를 `formatPiVillageNote` 보다 먼저 쓰고, `plainTurn.ts`·`villageContract.ts` 는 버들항 마을이면 **마을 계약을 건너뛴다**(12채·강변촌 굳히기 방지).
- 노출: `sessionToolExposure.ts::schemasForIntent` 가 두 마을 도구에 `check_city_form`·`check_reachability` 를 짝지어 노출한다. `TILESET_REFERENCE_WRITERS`(`tilesetReferenceTools.ts`)에 `author_beodeul_town` 포함 → 참고문서 용도를 먼저 읽어야 한다.
- 실모델 시험 `scripts/qa/beodeul-village-plain.mts`(증거 `verify-shots/assistant-beodeul-village/`): 새 프로젝트 「마을 만들어 줘」 → `author_beodeul_town` 1회 → `check_city_form`·`check_reachability` → 소품 `stamp_object`. 기존 합본 마을 프로젝트는 옛 경로 유지.
- 함정: `list_tileset_references` 에 없는 `categoryId` 를 주면 「용도를 찾을 수 없습니다」만 돌려줘 모델이 14번 반복했다 → 가능한 용도 id 를 함께 돌려주도록 수리(`unknownIdMessage`).

## 고른 장소 조각 (2026-10-01) — 변형 20곳에서 사용자가 고른 것을 공용 시트로

버들항 변형 20곳(마을·기후 마을·던전·특수 던전·필드 각 4곳, `tiledata/beodeul-variants/<장소>/`)은 데모 렌더였고 시트에 칸이 없었다.
사용자가 고르기 화면(`scripts/content/beodeul-pick/pick_server.py`, 정본 `~/.local/share/oprn/beodeul-pick/picks.sqlite`)에서 BEFORE/AFTER 를 고른 조각을 **공용 버들항 번들**에 구웠다.

| 단계 | 명령 | 결과 |
|---|---|---|
| 1. 고른 세트 설치 | `python3 scripts/content/beodeul-picks/install_picks.py [--dry]` | `tiledata/beodeul-variants/<장소>/parts/*.png`·`render-1x.png` 를 고른 판으로 바꾼다(옛 사본 지움). `picks.json`(스냅숏) + `MANIFEST.md`(항목별 판정) |
| 2. 굽기 | `python3 scripts/content/beodeul-picks/bake_picks.py [--dry]` | 시트 꼬리 칸 · 키트 `bd-pick-*` · 참고문서 용도 `beodeul-picks-*` · 그림 `public/assets/beodeul-city/references/picks/` |

판정 규칙(설치): `after` → 변형 워크트리(`~/.t3/worktrees/rpg-zzu/beodeul-var<n>`)의 현재 파일, `before` → `before/var<n>/` 사본, 안 고름 → AFTER, `redo`(둘 다 별로) → 뺀다.
`redo` 뒤 다시 그려져(파일 mtime > 고른 시각) 아직 안 고른 것도 뺀다. **var6 은 재작업 중이라 통째로 뺐다.** 2026-10-01 실측: 545항목 = after 338 · 안 고름 151 · before 45 · redo(다시 그림, 재선택 대기) 11.

### 칸·키트
- 칸: 도시 시트 0~23,935 는 그대로, **23,936~27,647**(행 187~215)이 고른 조각 칸. `BEODEUL_CITY_BASE_COUNT = 23936`(`beodeulCity.ts`) / `BASE`(`bake_picks.py`).
  514조각(같은 그림 합쳐 439종) → 3,708칸 사용, 시트 2048×3456. 같은 그림·같은 층·같은 통행 칸은 한 칸을 같이 쓴다.
- **덧붙이기 전용 등록부** `tiledata/beodeul-variants/pick-cells.json` + `pick-cells.png`: 칸마다 (그림 해시·층·우선·통행) 열쇠. 다시 돌려도 같은 열쇠는 같은 번호,
  새 조각은 뒤에 붙고 빠진 조각의 칸도 지우지 않는다 — 그 칸을 찍은 맵이 바뀌지 않게. `build-beodeul-city.py` 로 도시 시트를 다시 자르면 끝에서 `bake_picks.py` 를 자동으로 다시 돌린다
  (도시 칸 수가 23,936 이 아니면 돌리지 않는다 — 그때는 두 BASE 상수를 함께 고친다). `prepare-beodeul-city-references.py` 는 `beodeul-picks-*` 용도를 지우지 않고 보존한다.
- 조각 → 키트 `bd-pick-<장소>-<파일 이름>`(같은 그림이 여러 장소면 첫 장소 id 하나, themes·tags 에 모든 장소). 이름은 `parts.md` 설명의 앞부분(없으면 사전 대체).
  분류 `ai.themes` = village·coast·desert·mine·snow·swamp·dungeon·landmark·volcano·field·forest·mountain + 한글.
- 자리 맞춤: 물체는 **왼쪽 아래**(변형 스크립트 `img(X,Y)` = 왼쪽 아래 칸 규약), 바닥 표본은 왼쪽 위. 칸에 안 맞는 폭·높이는 투명으로 채운다.
- 층·통행(종류는 파일 이름으로 판정, `classify`):

| 종류 | 예 | 층 | 통행 |
|---|---|---|---|
| 물체 | 집·좌판·제단·등대 | 윗층(아래층 -1) | 아래 N줄 막힘(1~2칸 높이·폭 1·나무 = 1줄, 그 밖 = 높이의 절반 이상·최소 2), 위는 ★ |
| 나무 | 전나무·야자·올리브·맹그로브 | 윗층 | 밑동 1줄 막힘, 수관 ★ |
| 바닥 표본 | `ground-*`·`floor_*`·모자이크·깔개 | 불투명 = 아래층, 투명 낀 칸 = 윗층(우선 lower) | 걸음 |
| 물·용암 | `water_*`·`ground-water/hot/bog/tail`·용암 | 아래층 | 막힘. 용암 2종은 칸마다 4장면 띠(fps 4) |
| 벽·절벽·천장 | `face_*`·`ground-cliff/tcliff`·`ceiling*` | 아래층 | 막힘 |
| 걸음 구조물 | 잔교·널다리·다리·계단·나선 계단 | 불투명 = 아래층, 투명 낀 칸 = 윗층 우선 lower(사람 아래, 통행 표시 `o`) | 걸음 |
| 바닥 소품 | 헤더·고사리·들꽃·자갈·뼈·조개 | 윗층 우선 lower | 걸음 |

  우선 lower 윗층 칸은 `characterDepth.mapUpperTileDepth` 에서 `o` 로 하층 깊이에 그려진다(★ 는 사람 위). 당시 문 칸 위치는 키트에 없었다. 현재 입구가 있는 키트는 `entrances` 메타데이터를 갖고 `stamp_object`가 절대 좌표를 반환한다(2026-10-04 확인). 문 이벤트는 별도로 연결한다.

### 기존 프로젝트
`ensureBeodeulCityTileset` 은 칸 수가 23,936 이상인 도시 시트 사본(`beodeul_road_autotile` 있음)을 갈아엎지 않고 **꼬리만 덧붙인다**:
23,936번 뒤 칸 표(통행·우선·terrain·tileMeta)와 그 구간 애니메이션 띠를 번들 것으로, `bd-pick-*` 키트는 번들 것으로 바꾸거나 더하고(번들에서 빠진 것은 뺀다), 다른 키트·그룹·앞 칸은 그대로.
번들보다 꼬리가 긴(더 새 빌드가 저장한) 사본은 줄이지 않는다. 용도는 `ensureBeodeulCityReferences` 가 빠진 `beodeul-picks-*` 를 더한다(문서·그림 id 가 `bd-` 라 번들 소유).
회귀 계약 `test/beodeulPickedParts.test.ts`(이 브랜치에서는 실행하지 않았다).

### 참고문서 (조수)
용도 5 — `beodeul-picks-village`(포구·방앗간·포도원·장터) · `climate-village`(사막·광산·설원·늪) · `dungeon`(하수도·카타콤·바다 동굴·신전) · `special`(곶 등대·난파선·화산 동굴·마법사의 탑) · `field`(해안 절벽길·숲길·산길·밀밭).
각 용도: 안내 문서(작업 순서 7단계·층/통행 규칙·검사 범위·없는 소재) + 장소마다 문서(plan.md 앞부분·조각 표·키트별 역할 글자와 아래층/윗층 전체 배열) + 그림 `<장소>-map`(고른 맵 렌더 — **Python 데모 렌더, 엔진 출력 아님**, render 가 redo 면 뺀다) · `<장소>-parts`(시트 칸으로 그린 키트 판, 번호 = 표 번호).
마을 용도에만 오류 그림 `err-layer`(윗부분 칸을 아래층에 칠해 투명 부분이 검게 빈 것 / 정답). 25문서 · 41그림, 문서 17만 자, 그림 5.6MB(긴 변 ≤820px·128색, 번들 JSON 에는 경로만).
MD 사본 `tiledata/beodeul-city/references/bd-pick-doc-*.md`.
조수 안내: 시스템 프롬프트(`systemPrompt.ts` 버들항 줄)와 `author_beodeul_town` 설명에 「로마풍 도시가 아닌 장소는 `bd-pick-*` 키트를 `stamp_object` 로」를 더했다. 조수 실모델 시험은 이번에 하지 않았다.

### 화면 증거
`verify-shots/beodeul-picked-parts/`(`drive.mjs`, `report.json`): 새 프로젝트(`?blankProject=1`) — 칸 27,648 · 키트 725(고른 439) · 용도 5, 「내 구조물」 선반에서 키트 3개를 찍음.
기존 프로젝트 — 고른 조각 전 사본(23,936칸, 키트 287, 옛 키트로 그린 맵, 저자 키트 1)을 `store.loadFallbackProject`(로드 정규화)로 열면 27,648칸 · 키트 726 · 용도 5, 맵 칸과 앞 칸 통행은 그대로, 저자 키트 유지 → 키트 3개를 찍음.

### 남은 것
- var2·var4(재선택 대기 11항목)·var6(재작업 중)이 끝나면 `install_picks.py` → `bake_picks.py` 를 다시 돌린다(칸 번호는 등록부가 지킨다).
- 현재 입구 메타데이터는 `stamp_object` 결과의 `entrances`로 조회한다(2026-10-04 확인). 실내 연결은 별도 출입 이벤트가 필요하다. 큰 건물의 박공별 통행 세부와 막힘 줄 수는 크기 규칙으로 정했다(그림마다 손으로 맞춘 것이 아니다).
- 땅 표본은 오토타일이 아니다(이어 찍는 2×2·3×3 표본). 조수가 이 키트로 장소를 까는 실모델 시험은 아직 없다.

## 마을 문법 (2026-10-01 오후) — 「마을 만들어 줘」가 바둑판이 아니라 고른 변형 마을처럼

r1 시험(`verify-shots/assistant-beodeul-village/r1/fresh`)은 「마을」에 블록 격자 도시(60×59)를 깔았다. 사용자가 고른 변형 넷(포구·방앗간·포도원·장터)의 배치 문법을
`author_beodeul_town` 이 직접 짓게 했다 — `src/editor/tools/beodeulVillage.ts::buildBeodeulVillage`, `theme`: `river`(기본)·`coast`·`desert`·`snow`·`swamp`, `city` = 종전 블록 격자.

- 순서·수치 정본은 참고문서 `bd-pick-doc-village-grammar`(`tiledata/beodeul-city/references/bd-pick-doc-village-grammar.md`) — 물 앞섬 → 굽은 큰길(폭 2, 12~16칸마다 smoothstep 열쇠점, 이웃 높이 차 ≤ 거리/6, 다리 앞뒤 곧게 + `bd-bridge-arch`) → 뒷길·이음길 고리 → 큰길 남쪽 광장(판석 46칸 안팎)과 맞은편 앵커 → 길 북쪽 띠에 문이 길을 보는 집(물러앉음 0/1, 간격 1·2·마당) + 이음길 양옆 집 → 일터 덩이 → 집 옆 살림 → 밭·숲 덩이 → 큰 빈 덩이에만 덤불·풀꽃 → 한 칸 혹 정리(`analyzeCityForm` 같은 계산)·문 앞 BFS.
- 계획 격자(`occ`)와 실제 덮임(`cover`, 키트 투명 귀퉁이 제외)을 따로 든다. 길·물·광장을 모두 정한 뒤 칠하고(길 → 광장 → 물 순서 — `fill_region` 이 「벽」과 1칸 틈을 메우므로 물이 먼저면 물가에 혹이 생긴다), 그다음 찍는다.
- 집·앵커는 `appendStructurePlacement` 로 `map.structurePlacements` 에 남긴다 → `check_city_form` 이 키트 `parts.entrance` 로 문 앞을 알고 막다른 길로 세지 않는다. 고른 조각 건물 67종의 문 칸은 `scripts/content/beodeul-picks/find_pick_doors.py`(그림 맨 아래 띠에서 벽 색과 가장 다른 칸, 신호가 약한 통나무 벽은 가운데) → `tiledata/beodeul-variants/pick-doors.json` → 번들 키트 `parts`. `bake_picks.py` 가 다시 구울 때 붙인다.
- 고른 조각 바닥 표본 중 `ground-road/path` 는 태그 `road`, `ground-plaza/deck` 는 `plaza`(floor 유지) — 기후 마을의 길·광장을 도시 형태 자와 빈 바닥 지표(`beodeul-metrics.ts::emptinessOf`, 태그로도 「지은 칸」)가 읽는다.
- `cityForm.ts` 운하 판정: 축 길이 60% 미만만 걸치는 물(바닷가 띠·연못)은 운하로 보지 않는다(포구·사막에 「운하가 곧다」 거짓 경고가 났다).
- 시작 맵(`beodeulStarterMap.ts`)은 블록 격자의 columns/bands 를 쓰므로 `theme:"city"` 를 명시한다.
- 조수: 노트(`beodeulTownRoute.ts`)·시스템 프롬프트가 말에서 theme 을 고르게 하고, 36×30 보다 작은 빈 시작 맵(새 프로젝트 20×15)이면 mapId 대신 새 맵을 만들게 한다.
- 참고문서 `read_tileset_reference`·`list_tileset_references` 는 빈 문자열 id 를 없는 것으로 본다(엄격 스키마 모델이 `imageId:""` 를 채워 보내 12번 실패하고 멈췄다).

검증(LLM 없음): `bun scripts/qa/beodeul-village-offline.mts [--2x] [theme:seed[:WxH] …]` → `verify-shots/assistant-beodeul-village/offline-village/`.
5 theme × seed 3·11·29 + 88×56: 문 앞 도달 전부, `check_city_form` 경고 0, 20×15 화면 빈 바닥 최대 river 0.33·coast 0.33·swamp 0.37·desert 0.46·snow 0.60(얼음 못이 걸음 바닥으로 세어짐).
실모델(`scripts/qa/beodeul-village-plain.mts --round r2`, opencodex/gpt-6-astra, 「버들항 느낌으로 강가 마을 하나 만들어 줘」): `author_beodeul_town` theme river 88×56 1회 → `check_city_form` 이상 없음 → 도달 전부. 증거 `verify-shots/assistant-beodeul-village/r2/`(attempt1 = 빈 id 실패, attempt2 = 곧은 길 경고 2건 → 수리 전).

남은 약점:
- 집은 늘 길의 북쪽에만 선다(문이 남쪽). 큰 맵(88×56)은 남쪽 3분의 1이 밭·숲으로 남는다 — 뒷길을 한 줄 더 내는 일은 하지 않았다.
- 늪 집은 기둥 위가 아니라 진흙 섬에 선다. 설원은 얼음 못 화면이 빈 바닥 40% 를 넘는다. 바닥 표본은 오토타일이 아니라 경계가 칸 단위로 각지다.
- 조수는 문법 문서를 읽지 않고 도구를 바로 불렀다(도구가 문법을 지니므로 결과는 같다). 마을 이름·NPC·출입구 이벤트는 짓지 않는다.
- 버들항 던전·필드 문법 도구는 없다(던전은 참고문서 beodeul-picks-dungeon 을 읽고 키트를 찍는다, 필드 길은 `author_wild_route` 의 버들항 시공).

### 마을 형태 넷 + 이어진 밭 울타리 (2026-10-11)

위 문법은 늘 「굽은 큰길 → 큰길 위 광장 → 그 북쪽 앵커」 한 구도였다. 마을 실험(`~/exp-chunks`, 보고서 village-forms.html)에서 이것이
설정문·취향 문서·견본에서 온 고정관념으로 확인돼 `author_beodeul_town` 에 **`form`** 을 더했다(`beodeulVillage.ts` 머리 주석·`resolveVillageForm`).

| form | 뼈대 | 앵커(「모이는 곳」 `data.gathering`) |
|---|---|---|
| `plaza` | 위 문법 그대로 | 큰길 위 광장 |
| `street` | 큰길·뒷길 고리, 광장 단계 없음 | 다리 머리 / 포구 길 어귀 / 못으로 드는 어귀 / 마을 어귀 — 문 맞은편 판석 어귀(blob 2.6×1.4)+우물 |
| `riverbank`(river 만) | 강을 늘 서쪽(0.2W)에 두고 동쪽 둑에 남북 둑길(폭 2)·뒷길·위아래 이음길 고리, 가운데 들길이 동쪽 끝까지(입구) | 들길이 둑길과 만나는 어귀 |
| `scatter` | 오솔길 폭 1(풀밭 마을은 `버들항 모랫길`), 갈래길 2~3개, 집 간격 4~8, 뒷길 없음 | 오솔길 갈림길 |

- form 을 빼면 **본 시공과 따로 뽑은 난수**로 고른다(`DEFAULT_FORMS`). 2026-10-11 후속부터 기본 후보에 plaza 가 없다(river: street·riverbank·scatter, 나머지: street·scatter) — 「중심 광장을 기본으로 삼지 말 것」인데 늪 seed 7 이 광장으로 나왔다(조수 실입력창 검수). 장터는 form:"plaza" 로 명시한다. 그래서 form 을 뺀 예전 seed 는 형태가 바뀔 수 있다.
- riverbank 에서 강은 서쪽(0.2W)이다. 방앗간·물레방아는 서쪽 둑에 서고, 바퀴 곁 널다리와 들길 근처 나루(아래 절)로 건넌다.
- 흩어진 마을의 갈래길은 끝을 정하지 않고 길게 깐 뒤, 막다른 칸 깎기를 남은 것이 없을 때까지 돌려 마지막 집 문 앞에서 멈추게 한다(광장 마을은 예전처럼 6번).
- **밭 울타리**: 풀밭 마을(바닥이 재료인 river·coast)의 밭 둘레 1칸과 흩어진 마을 텃밭(4~5×3, 밭두렁 `bd-pick-wizard-tower-bed-*`·배추 상자)에
  공용 기초 칩셋 `beodeul_ground` 의 `bdg-woodland-fence-horizontal/vertical/corner` 를 `translateTiles` 로 옮겨 층 3에 잇는다(`beodeulVegetationTools.ts` 공동마당과 같은 방식, 통행·우선순위 복사).
  조각이 셋뿐이라 위 모서리는 가로 조각, 아래 모서리만 모서리 조각. 문 한 칸(밭은 길에 가장 가까운 변, 텃밭은 집 문에 가까운 변)은 비우고 계획 격자에서 PROP 로 막아 나무가 앉지 않게 한다. 울타리 두른 밭은 모서리를 깎지 않는다.
- 조수 쪽: 도구 설명이 「form 은 마을이 왜 여기 생겼나에서, 광장은 장터일 때만」을 말하고, 참고문서 `bd-pick-doc-village-grammar` 1절 「이 순서를 바꾸지 않는다」를 형태 표로 바꿨다(그림 `grammar-forms-river-7` = 같은 seed 네 형태).
- 프로브(LLM 없음): `bun scripts/qa/beodeul-village-forms-probe.mts [--seeds 3,7,11] [--themes …] [--forms …] [--out …]` — 48판 모두 문 앞 도달·막다른 칸 0·경고 0. 시트 http://mdc-server:18301/village-forms-editor.html.
- 남은 약점: ~~포구 street 는 광장만 빠진 plaza 와 비슷하다~~(아래 절에서 물가 큰길로 수리). 흩어진 포구는 물가 길·포구 길 고리가 남아 덜 흩어진다. 울타리 조각이 숲 계열 하나라 모래·눈·늪 마을엔 두르지 않는다. 형태를 고르는 판단은 조수 몫이다.

### 그림자·자연 물가·놓기 규칙·지형 (2026-10-11 사용자 8가지 지적 + 「지형 먼저」)

지적: 나무·수풀·선인장에 그림자가 없어 공간감이 없다 · 집 밑 접지면이 어색하다 · 물레방아 같은 건 「물 위에만」 같은 **규칙**을 AI 가 반드시 따라야 한다 ·
다리 아랫부분이 투명한 것처럼 보인다 · 물이 성 안 공사한 물길(돌 둑)이라 바다·강엔 흙 둑이어야 한다 · 오아시스 풀밭 가장자리가 네모 · 밀도가 너무 높다 · 높이가 바뀌는 곳이 없다.

- **자연 덧그림 팩 `beodeul_nature`**(공용 번들, `public/assets/beodeul-nature/chipset.png` 16열 · 목록 `src/assets/beodeulNatureCatalog.json` ·
  정의 `src/project/defaults/beodeulNature.ts` · 생성 `python3 scripts/content/build-beodeul-nature.py`). 모두 투명 2층 덧그림, 1층 바닥은 그대로.
  - 그림자 264종: 키트 그림을 합성해 알파로 모양을 잰다. 밑이 좁은 것(나무·야자·선인장)은 밑동 타원(속+바깥 두 단, 오른쪽 아래로),
    밑이 넓은 것(집·소품·바위)은 아래 65% 를 (3~4,2~3)·(6~7,4~6)px 비낀 그림자 + 밑변 접지 2px. 첫 판 2px 비낌은 물체 테두리에 묻혀 안 보였다.
    집(입구 부품이 있는 키트)은 밑동에 밟힌 흙 띠 2~3px 를 그림자와 미리 섞어 둔다(`soilTiles`).
  - 물가: 8이웃 비트(북서1 북2 북동4 서8 동16 남서32 남64 남동128) 256가지 → `bankGrass`(잔디 둑: 짙은 풀 1px·흙 3px·젖은 흙·물가 그늘·얕은 물빛),
    `bankLawn`(오아시스 못), `bankSnow`(얼음 못 눈 둑), `bankBog`(늪 물 이끼 둑), `bankMud`(이끼 늪 칸에 진흙 둑). `edgeLawn` = 모래 위 풀밭 가장자리(4±1.8px 굽이).
    모서리는 거리 장(`rounded_depth`)이라 둥글고, 굽이는 16px 주기라 이웃 칸과 이어진다.
- 마을 시공기 12b 단계(`beodeulVillage.ts`): 강·포구는 운하 오토타일을 몸통 물 23152 한 가지로 펴고(`flattenWater`) 물 칸에 둑 덧그림, 사막 못은 둘레를
  모래 그대로 두고 풀밭 덧그림(바깥 고리 blob wobble 0.22, 모래에 닿거나 물 이웃 ≤1 인 물 칸은 풀밭으로), 설원·늪도 위 표. 그다음 찍은 키트마다 그림자 —
  2층이 빈 칸만(길·광장 칸은 2층이 길 가장자리라 그림자가 없다).
  **팩의 칸은 모두 ★(통행 + 상위)** — 통행은 위층부터 ★·빈칸을 건너뛰고 처음 만난 타일이 정하므로, ○ 로 두면 2층 둑이 1층 물의 × 를 덮어 물 위를 걷는다
  (첫 판에서 그랬다. `editor-ai-tools.md` 「나무 밑 그림자」 와 같은 함정). 2층은 캐릭터 밑 묶음이라 상위여도 인물 아래에 그린다. 같은 칸 번호를 4층에 쓰면 인물 위에 그려지므로 4층엔 두지 않는다.
- **키트 놓기 규칙** `src/project/kitPlacementRules.ts` — `stamp_object` 가 찍기 전에 1층 칸 뜻(태그 water / 이름 「얼음」)으로 검사해 어기면
  `ToolError(code "kit-placement-rule")`. 조수·마을 시공기·사람이 모두 이 도구를 지나므로 프롬프트가 아니라 실행기가 지킨다.
  물레방아 = 바퀴 밑 줄에 물·뭍 둘 다 · 배·물새·수련 = 전부 물 · 엎은 배 = 뭍 · 얼음 배·구멍·낚시 줄 = 얼음 · 잔교 몸통 60%/머리 80% 물 · 말뚝 밑 줄 물 ·
  생선 시장 밑 줄에 물 하나 이상 · 다리 = 바닥 가운데 줄 절반 이상 물. 표에 없는 키트라도 입구가 있는 건물은 물 칸에 못 짓는다(기둥 집·생선 시장·물레방아·등대 예외).
  맵에 높이 단(relief)이 있으면 `checkReliefPlacement` 도 본다 — 두 단 걸침·경사로 칸·남쪽 높은 칸 가림 거절(`code "relief-placement-rule"`, 바닥 칠·그림자·다리 예외). `editor-ai-tools.md` 「stamp_object 높이 단 규칙」.
- 다리: 옛 `bd-bridge-arch` 는 아래 두 줄이 운하 돌 둑 그림이라 자연 물가 위에서 투명한 판처럼 보였다 → 흩어진 마을은 `riverside-mill-plank-footbridge`,
  그 밖은 `mountain-pass-stone-bridge`. 다리 키트는 5칸, 강은 4칸이라 오른쪽 한 칸이 풀밭에 떠 아치 밑이 풀이었다 →
  `widenForBridge` 가 다리 자리 앞뒤(난간 위 한 줄 ~ 아치 아래 한 줄, 6줄)를 5칸 폭 물로 넓혀 다리 양 끝이 양쪽 둑에 얹힌다(물가 둑 덧그림이 넓어진 모서리를 둥글게 만든다).
  돌다리 상판(가운데 두 줄)은 큰 마름돌 벽면 그림이라 길이 벽에 막힌 것처럼 보였다(2026-10-28 장부 120) → 찍은 뒤 상판 두 줄과 양 끝 길 마감 칸을 그 줄의 큰길 포석으로 바꾼다(뒷난간·앞난간·아치 줄은 그대로). 길이 다리 위로 이어져 읽힌다.
- **물레방아는 방앗간과 짝**(사용자 「옆에 짝이 맞는 건물이 필요」): 바퀴 그림은 왼쪽 위 굴대 들보가 왼쪽으로 뻗는다(원본 강가 방앗간도 들보가 왼쪽 뭍 기계에 닿는다).
  그래서 바퀴는 강 **서쪽** 둑에 걸치고(밑 줄 왼쪽 한 칸 뭍·오른쪽 물, `claimKeepingWater` 로 물을 덮어쓰지 않음) 방앗간 `bd-house-h109_0` 오른쪽 벽을 바퀴 왼쪽 열에 붙인다
  (방앗간 밑줄 = 바퀴 셋째 줄 → 들보가 벽 아래쪽에 닿는다). 방앗간 문 앞 길이 길망에 닿지 않으면 바퀴를 놓지 않고 동쪽 둑에 방앗간만 둔다 — 들보가 허공을 가리키는 바퀴는 없다.
  물가 띠 마을은 서쪽 둑이 나루로만 이어지므로 바퀴 곁에 널다리(5×4, 강 4칸 + 동쪽 둑 1칸)를 놓고 양 끝을 길에 잇는다(`data.millBridge`). 나루는 방앗간을 먼저 이을 수 있게 방앗간보다 먼저 내되, 널다리 줄과 10줄 이상 떨어진 줄을 고른다(붙어 있으면 나루가 쓸모없어 보인다). 물레방아·방앗간은 강 골(0단) 안 서쪽 8칸에 앉는다. 자연 물이면 바퀴 밑 줄 물보라 막대(운하용)를 지운다.
- 물가 띠 마을 **나루**: 들길 근처 줄에서 강 양쪽 둑으로 길을 내고 동쪽 둑에 나룻배·계류 말뚝(`data.ferry`). 서쪽 둑 들길은 길망에서 떨어져 있지만
  물에 닿는 길이라 `check_city_form` 의 떨어진 길(`isolated`)에서 뺀다(`cityForm.ts` `reachesWater`).
- 포구 street: 큰길이 물가를 따라 굽고 모이는 곳은 「잔교 앞 물가 큰길」. 그래도 「광장 마을에서 광장만 뺀 모양」이라는 지적이 남아 아래 후속 절에서 일하는 물가부터 정하게 바꿨다.
- 밀도: 숲 덩이 시도 40→30·크기 3~6→3~5, 화면(20×15)당 빈 바닥 상한 46%→58%(모래·눈 62%→74%), 덩이 풀꽃 2~4→1~2, `dress_beodeul_ground` 풀꽃 점 잔디 3.5%→1.6%·간격 5×3.
  그림자가 생겨 덜 채워도 땅이 평평해 보이지 않는다. 사막 나무는 야자 위주(「palm palm cactus」).
- **지형 먼저(terrain, 2026-10-11 사용자 「지형을 먼저 기획하고 그 위에 마을을 — 지금은 순서가 반대, 경사로도 어색」):** 옛 12c(다 지은 뒤 남은 가장자리를 올리고 2칸 계단을 떨굼)를 지웠다.
  0단계 `beodeulTerrain.ts planVillageTerrain` 이 물 자리 직후 단 높이를 정하고(선택지 `terrain` = terraces·hillside·basin·flat, 생략 시 seed), 뒷단계가 따른다:
  북쪽 뒷길은 등고선(`northSeam`)을 따라가되 절벽 끝과 풀밭 한 줄(`RIM_GAP`)을 띄우고(사용자 「절벽 위에 길이 바로 깔리면 어색」) 골(`coves`)을 건너지 않는다, 등고선에 걸린 다른 동서 길은 남쪽 한 줄을 길 높이로 올린다(프로브 `rim` = 절벽 끝 위 길 칸, 0) · 3b 에서 길이 단을 건너는 곳마다 낮은 쪽 2칸에 매끈한 경사로(ramps 1~4, 곧은 단면 4칸 = 층계참·경사로 2·층계참, 옆구리 길 금지, 굽은 곳이면 높은 쪽 길 칸을 깎아 최대 6칸 민다) ·
  `fits` 가 발자국 한 단·가림 규칙(남쪽 k줄 ≤ L+k−1)·문 앞 같은 단을 본다(광장·앵커·물레방아·밭·울타리·나무·소품 모두) · `linkToRoad` 는 `reliefAllowsStep` 로만 넓힌다 · 막다른 길을 깎아 아무 데도 안 오르는 경사로는 표시를 지운다.
  모양 규칙의 이유: 3/4 렌더는 **남쪽을 보는 절벽 면만** 그린다. 첫 판(강 골짜기 = 남북 등고선, 분지 = 오아시스 고리, 강 골 = 물굽이 따라 사선)은 단 가장자리가 가는 선·1칸 계단으로 보여 「지형과 길이 이상하게 이어진다」는 지적을 받았다 → 등고선은 동서·한 줄 꺾임, 골은 곧은 세로 기둥만.
  `m.relief` 는 찍기가 끝난 뒤(칠하기·찍기 도구가 높이를 모른다) 넣는다. `data.terrain`, `data.relief = {terrain, note, levels, ramps, cuts, fails, straddle, rampsOffRoad}`. 계단 코드(5~8)는 쓰지 않는다.
- **남은 점 정리 (같은 날):** 늪 `ridge`(마른 둔덕 — 늪 단계가 높은 단 칸을 물로 바꾸지 않는다) · 골 가장자리 덤불 띠(옆 절벽 면은 r3 사용자 결정으로 그리지 않으므로 선 양쪽에 덤불·나무) ·
  앵커: 자리 ±16칸(2026-10-11 ±10 → ±16, 물가 띠 계단식 88×56 seed 11 은 ±10 안이 다 단 경계)·1~2칸 물러앉힘(문 앞 토막 길), 낮은 맵(포구 큰길 y≈15)은 뒷길을 더 올려 큰길 북쪽 띠를 9줄로, 모이는 곳은 길이 곧은 자리로 · 폭 2 길이 한 줄씩 왔다 갔다 하면 겹친 줄이 곧게 이어지므로 등고선은 한 방향으로 꺾어 가다 끝에서 돌아서고(10~13칸), 포구 물가 큰길은 물가에서 3·4·5·4칸.
  프로브 128판(늪 ridge 포함): 경고 0, 미도달·막다른 길·걸침·계단·절벽 끝 길 0, 곧은 길은 평지 강가 88×56 의 45칸(한도)만.
- **울타리 마감**: 밭·텃밭 울타리는 `beodeul_nature.fence` 조각(공용 숲 울타리 643·644 화소로 `build-beodeul-nature.py` 가 만든 모서리 tl·tr·bl·br — 후속 절에서 둥근 모서리로 바꿈, 문 옆 끝 endW·endE·endN·endS)을 쓴다. 옛 셋(가로·세로·T)은 위 모서리 난간이 반 칸 삐져나가고 세로와 5px 끊겼다(사용자 「외곽 마감이 별로, 이어져 있다는 느낌이 안 든다」). 문은 모서리 옆 칸을 피한다. 저장된 프로젝트의 옛 팩이 짧으면 시공기가 팩을 새로 만든다(이식 원본일 뿐).
- 프로브: `bun scripts/qa/beodeul-village-forms-probe.mts [--terrains terraces,flat]` 가 theme × form × terrain × seed 로 짓고 `stairs`(0이어야)·`straddle`(두 단 걸친 키트, 0)·`offRoad`(길 아닌 경사로, 0)·`rfail`(못 놓은 건널목)·문 앞 도달을 찍는다. 2026-10-11: 기본 크기 87판 + 88×56 29판 모두 stairs·straddle·offRoad·rfail·미도달 0.

### 높은 단 오르막·고립 방지·포구 길가·둥근 울타리 (2026-10-11 후속)

- **실측부터:** 기본 크기(56×44 안팎)에서는 2단이 한 판도 생기지 않는다(2단은 `s2 = 첫 등고선 − 11 ≥ 4` 일 때만 — 큰길이 y≈27 넘어야). 88×56 seed 7 에서 포구 길가·사막 basin·설원 hillside 에 2단(4~12줄)이 생겼고 오를 길이 없어 거기 밭 울타리 문까지 못 갔다.
  더 큰 문제는 **1단 자체의 고립**이었다: scatter(모든 theme)·포구 plaza 는 북쪽 뒷길이 없어 경사로 0곳, 1단 전부가 입구에서 안 닿았다(문 앞 BFS 는 doorFronts 만 세서 경고 0). 강 마을은 골 너머 작은 대지가 고립됐다. 울타리 문은 평지에서도 문 바로 밖에 나무가 앉거나 이웃 밭 울타리 사이 골에 갇혀 판마다 1~5개가 못 닿았다.
- **3a 단 위로 오르는 길**(`beodeulVillage.ts` 「3a.」): 같은 단 4-이웃 덩이마다 길(갈래길 제외)이 하나도 없으면 바로 아랫단 동서 길에서 곧은 오르막(폭 1)을 북쪽으로 내고, 단 위에서는 절벽 끝과 풀밭 한 줄을 띄워 등고선을 따라 윗길(`hStreetFn`)을 **맵 가장자리까지** 낸다(마을 밖으로 이어지는 밭길·숲길·고갯길 — 막다른 길이 아니다). 양쪽 끝이 골이면 오르막 둘로 고리. 경사로는 3b 가 그대로 놓는다(곧은 단면 4칸, 옆구리 길 금지 — 오르막 양옆 열에 다른 길이 있는 자리는 고르지 않는다). 오르막 자리는 단 가장자리·아랫길이 앞뒤 2칸 곧은 열만. 풀밭 마을의 윗길·오르막은 모랫길(`trackCells`).
  **오를 길을 낼 수 없는 덩이는 아랫단으로 내린다**(좁은 조각·후보 없음) — 아직 길·물만 있을 때라 키트가 두 단에 걸칠 일이 없다. 내린 덩이가 다른 단과 합쳐질 수 있어 바뀐 것이 없을 때까지 다시 센다. `data.relief.lowered`·`climbs`, `data.upper[] = {level, lanes, path, to, use, lookout, reach}`.
- **단 위의 쓰임**(억지로 채우지 않는다): 풀밭 마을은 그 단 안에서 먼저 밭 두 번까지(`use: 밭`), 그 밖 theme 은 윗길 양옆 숲·덤불 덩이 셋까지(`숲길`/사막 `덤불 언덕`), 오르막 머리 절벽 끝에 전망 의자(풀밭 `bd-prop-bench_wood`, 설원 `snowfield-bench` — 없는 theme 은 두지 않는다).
- **울타리 문 = 걸어갈 수 있는 자리만**: `planFence` 가 길에 가까운 변부터, 문 바깥 칸에서 길까지 실제로(단은 경사로로만, 흩어진 마을 갈래길 끝 토막·그 경사로는 믿지 않음) 걸어갈 수 있는 자리를 고르고 그 걸음 자리를 `CLEAR`(바탕 그대로, 나무·소품·밭이 앉지 않음)로 비운다. 문을 못 잡는 밭은 두지 않는다(풀밭 마을). 포도밭 키트(`vineyard-vine-field`)는 제 울타리를 가진 작은 밭이라 울타리 밭 안에 넣으면 울타리가 겹치고 안이 ㄱ자로 비어 풀밭 마을에서는 쓰지 않는다.
- **갇힌 빈터 열기**(13 앞): 높은 단 위 걸을 수 있는 칸이 집 뒤·나무 사이·절벽 끝 띠에 갇히면, 닿는 칸에서 그 빈터까지 **걷어 낼 찍기(기록하지 않는 나무·덤불·풀꽃·소품)를 가장 적게 지나는 길**(0-1 BFS)을 찾아 그 찍기들을 되돌린다(찍기 전 네 층을 남겨 두었다가 복원, 그 그림자도 지움). 울타리 안 칸(밭·텃밭)은 문으로 드는 울타리 안이라 세지 않는다. `data.opened`. 집·울타리·앵커는 걷어 내지 않는다.
  평지도 같다(2026-10-28 jrpg 버들마을: 밀밭 울타리·허수아비·측백나무가 북쪽 초원의 유일한 입구를 막아 초원이 통째로 갇혔다). 단이 없는 맵에서도 돌고, 단 위가 아니면 입구에서 못 닿는 걸을 수 있는 덩이가 여섯 칸 이상일 때만 연다(숲 가장자리 나무 틈 한두 칸 때문에 숲을 갉지 않게). 울타리 안·집 상자·물 칸은 세지 않는다.
  떠 있는 소품·광장 조각·둘째 문(2026-10-29 야외 VQA: 풀밭 한가운데 화단, 돌바닥 조각만 남은 광장 파편, ㄱ자 건물 둘째 문 앞 길 없음):
  화분·화단·장작더미(`WALL_HUG`)는 집 벽에 바로 붙일 수 있을 때만 놓고 마당 흩뿌림에서 뺀다. 광장 모양이 아닌 마을에서 광장 칸+광장 소품 덩이가 8칸 미만이면 그 덩이와 소품을 빈 땅으로 돌린다.
  건물 그림의 문 칸(이름표 판정은 `eventReach.isDoorArtLabel` 과 같음) 중 등록된 문이 아닌 것도 문 앞에서 6걸음 안 길·광장까지 1칸 길을 낸다(밭·건물·물은 피하고, 못 이으면 그대로).
  덩이 배치(2026-10-28 생활·jrpg 마을: 측백·덤불이 맵 가장자리와 길가를 따라 한 줄로, 빈 땅에는 낱개로 점박이처럼 흩어졌다): 낱 나무 덩이와 채움 덤불(`tuft`)은 둘째 그루부터 이미 선 그루 바로 곁(`clumpNext` — 옆이면 위아래로 한 칸 어긋나게, 아니면 앞뒤로 겹쳐)에만 붙여 키운다. 채움은 늘 20×15 온 창으로 재고(맵 끝 자투리 띠를 따로 채우느라 가장자리에 한 줄이 섰다) 처음 150번은 이미 있는 덩이(나무·소품·숲·집) 세 칸 안에서만 자리를 고른다.
- **포구 길가(theme coast form street)** — 「광장 마을에서 광장만 뺀 모양」 지적. 출력을 다르게 강제하지 않고 입력(왜 여기)에서: 포구 길가 마을은 배를 댈 물가 때문에 생겼다. 해안선을 7칸 평균으로 보고 가운데 띠(0.38~0.62W)에서 물이 가장 깊이 파고든 만에 **큰 잔교·생선 시장·모이는 곳**, 거기서 양쪽으로 11~17칸마다 한 자리 — 그 구간에 만이 뚜렷하면 **작은 부두**(`jetty-west` + 거룻배·계류 말뚝), 아니면 가장 넓은 모래톱에 **그물 말림터**(시렁·그물대·엎은 배·통발을 물가 바로 위 한 줄로). 큰길 열쇠점은 그 자리들이다: 만·잔교는 물가에서 3칸(부두가 길에서 바로 뻗는다), 말림터는 6칸·이웃보다 2줄 이상 안쪽(큰길이 말림터를 돌아 안쪽으로 휜다). 폭 2 길의 한 줄이 40칸 넘게 곧으면 그 사이에 열쇠점을 넣어 안쪽으로 휜다(seed 42 64×40 의 64칸 곧은 길). 집은 큰길 북쪽 한 줄이 바다를 본다. 뒷길은 잔교 **한쪽**(넓은 쪽)에 짧은 고리 하나(폭 1, 양 끝 이음길) — 잔교·앵커를 감싸면 가운데를 두른 네모가 된다. 이음길은 부두·잔교 열에서 4칸 넘게 비켜 큰길을 건너는 십자 길을 만들지 않는다. 모이는 곳은 판석 어귀 대신 잔교 곁 물가 소품 두셋. 결과 `data.work`(말림터), 요약의 앵커에 생선 시장.
- **둥근 울타리 모서리**(사용자 「울타리는 네모보다 모서리가 둥근 사각형 느낌으로」): `build-beodeul-nature.py` `ROUND_CORNER` — 643·644 의 실제 화소 색(기둥 A·B·C, 가로 난간 D·E, 세로 난간 F·G, 판 H·I)으로 손으로 고른 행 문자열. 가로 조각과 만나는 쪽은 난간 두 줄(5~7·10~12줄), 세로 조각과 만나는 쪽은 6~8열. 3/4: 땅 위 반지름 7칸 남짓 사분원을 난간 높이(위 −7, 아래 −2)만큼 올린 곡선이라 위 모서리는 칸 아래쪽, 아래 모서리는 칸 위쪽으로 휜다. 빛은 누운 곳은 윗줄, 선 곳은 왼쪽 열. 칸 번호는 그대로(1529~1532)라 저장된 프로젝트도 새 그림을 쓴다. 울타리 밭은 네 귀퉁이 칸을 풀로 남긴다(둥근 곡선과 맞춤). 비교 그림 http://mdc-server:18301/village-terrain-next.html.
- **지형 도입으로 바뀐 것**: 같은 seed 라도 2026-10-11 지형 도입(과 이 후속의 기본 형태·포구 길가) 이후 예전과 다른 마을이 나온다. 이미 지은 마을 맵은 그대로다 — 지형을 넣으려면 다시 지어야 한다(맵 전체를 다시 깔아 손으로 고친 부분은 사라진다). **마을 집이 이미 선 맵에 같은 mapId 로 덮어 짓기는 완성된 집 보호(`houseProtection.ts`, 키트 집은 `structurePlacements` 로 보호된다)에 걸려 조수 경로(runTool)에서 거절된다** — 실측: 같은 mapId 재시공 → 「완성된 집의 보호 영역은 AI가 변경할 수 없습니다」, `remove_map` 뒤 같은 id 로 새로 짓기 → 성공. 그래서 안내는 「remove_map 으로 지우고 같은 id 로 새로 짓는다」(편집기에서는 맵 파괴 승인을 거친다, 그 맵의 이벤트도 사라진다). 도구 설명과 결과 요약에도 적었다. 시공 시작에 그 맵의 옛 `map.relief` 를 지운다(높이를 아는 `stamp_object`(#2420)가 옛 높이로 키트를 거절하지 않게, 새 relief 는 12c) — 프로브 `--rebuild` 가 집 보호 기록만 걷은 「relief 가 남은 맵」에 다시 지어 stampFailed 0 을 본다. 요청 지형이 theme 에 없으면(예: desert 에 terraces) 요약 **맨 앞**에 「요청한 지형 X 는 이 테마에서 못 쓴다 → Y 로 지었다(가능: …)」, `data.requestedTerrain`·`terrainSwapped` (경고에만 두었더니 모델이 「계단식 비탈을 구현했다」고 거짓 보고했다).
- 프로브 새 열: `upMiss`(높은 단 걸을 수 있는 칸 중 입구에서 못 닿는 칸, 울타리 안·집/앵커 키트 사각형 안 투명 귀퉁이 칸 제외 — 0, 못 닿는 칸 앞 8개는 `data.upperLost`·프로브 `lost`), `gateMiss`(못 닿는 울타리 문 — 0), `reach1`·`reach2`(%), `gate2`, `up2`(=data.upper), `--cases theme:form:terrain:seed[:WxH]`, `longest`(가장 긴 곧은 길).
- **곧은 길 45칸 미만(2026-10-11 후속)**: 폭 2 길은 한 줄만 어긋나면 윗줄·아랫줄이 이어져 곧은 줄로 남고, 열쇠점 높이 차는 `easeKeys` 가 가로 거리 1/6 로 묶는다. ① 포구 광장·흩어진 마을의 물가 길은 이웃 열쇠점이 같은 높이(물가가 한 칸 물러나 -3/-4 번갈이가 상쇄)면 한 칸 더 올린다(88×56 seed 11 곧은 물가 길 47~51 → 36 이하). ② 강가 큰길은 다리 앞뒤 곧은 끝 바로 옆 열쇠점을 12칸 거리·높이 차 amp(2)로 둔다(`wavy(..., tight)`, 88×56 seed 7 의 45칸 → 37). 집 키트 사각형 안 투명 귀퉁이(박공 지붕 위 모서리)는 지붕 그림에 속해 단 위 땅으로 세지 않는다(포구 길가 88×56 seed 11 — 오르막 바로 옆 지붕 귀퉁이 한 칸이 절벽·경사로 옆구리·지붕에 둘러싸였다).
- 프로브 288판(5 theme × 형태 × 지형 × seed 3·7·11 × 기본·88×56·64×40) + `--rebuild` seed 7 32판: unreached·dead·iso·fail·rfail·straddle·offRoad·rim·stairs·upMiss·gateMiss·warn 모두 0, 가장 긴 곧은 길 44. `cut`(길이 언덕을 깎은 칸, 오류 아님)은 25칸. 시트 http://mdc-server:18301/village-terrain-next.html.
  PROBE_RESULT_PLACEHOLDER
- 남은 것: 게임 화면 위쪽 검은 띠(`playSceneCamera.ts` `reliefTopOverhangPx`)·경사로 옆 1px 세로선·경사면 명암은 렌더러 쪽 일이다(다른 작업). 포구 길가의 등대는 큰길이 동쪽 곶까지 지나 자리가 없어 대개 빠진다. 윗길이 얇은 2단(4~5줄)에서는 맵 윗가장자리 바로 아래를 지나 단 위가 거의 길로만 보인다.

### 지형 먼저 — 마을 짓기의 기본 순서 (2026-10-29)

- **왜:** 사용자 「마을을 만드는 게 불만이 많다. 높이를 우선 만들고 그 뒤에 마을을 만드는 방식은 어떤가?」 → 방향 지시 「높이 먼저를 옵션이 아니라 기본 순서로. 스타크래프트 맵처럼 지형을 먼저 깔고 마을은 그 지형에 맞춰 자란다(인류사처럼)」.
  옛 순서는 물·큰길(yMainBase) → `planVillageTerrain` 이 길에 맞춰 단을 깎았다(높이가 길에 끌려간다).
  근거: runs/vm*-1029 판정자·VQA 결점 중 마을 화면 322건 — 길 모양 80 · 풀 워터마크 79 · 높이·절벽 39 · 빈 땅 31 · 반복 29 · 집 배치 25 · 물·다리 22 · 떠 있는 소품 15.
- **기본:** `author_beodeul_town` 은 성벽 마을·`landform: "flat"`·`terrain: "flat"` 이 아니면 지형 먼저로 짓는다. landform 을 안 주면 terrain(terraces·hillside·highland)이나 테마(`defaultLandform`: 사막 plateau/hill/terraces, 강가 terraces/hill/slope/plateau, 바닷가·늪 terraces/hill, 설원 slope/terraces)로 seed 가 고른다. riverbank 형태는 street 로 바꾼다(경고).
  평지(`landform: "flat"`)라도 강가 마을(성벽·riverbank 아님)이면 옛 「세로 강+다리+가로 큰길」 경로로 가지 않는다 — 단 없는 지형 먼저 계획(높이 0)으로 강이 마을 남쪽 집 띠 바로 아래를 동서로 흐르고 마을이 그 둑에 앉는다(결과 data `landform: flat, settle: low`). 맵 반복 조사(마을 24장 중 19장이 그 한 구도)와 b5 argon 「flat·river」 판이 근거.
  인자: `landform`(terraces·hill·slope·plateau·flat)·`settle`(middle·low)·`tiers`(마을 단 위 겹 1~4)·`high`(north·center·west·east). 결과 data 에 그대로 남는다. 기본 맵 높이 +8줄(낮은 단·마을 단 19~23줄·높은 단이 세로로 쌓인다), 빈 시작 맵도 그만큼 넓힌다.
- **지형 설계는 모델이 한다(방 설계와 같은 원칙):** v2 `make_place` 가 마을인데 `hints.landform` 이 없거나, 성벽 없는 river 테마인데 `hints.water`(river·none)가 없으면 한 번 「아직 짓지 않았다(실패 아님)」로 되돌려 보낸다(`V2Session.terrainBounced`, 장소 이름당 한 번). 마을 카드·`HINTS_SCHEMA` 에 landform·settle·tiers·high. 요청 낱말(고원·산골·언덕·계단식·평지)은 landform 으로 먼저 옮긴다. 모델이 `form` 에 땅 모양 낱말을 넣으면 terrain 으로 옮긴다.
  마을 카드(`VILLAGE_CARD`)는 river 를 기본처럼 적지 않는다 — theme river = 「풀밭 들 마을, 강이 있는지는 water 로 따로」. 물 유무·형태는 모델이 땅 설계로 정한다(강가·늪이면 settle low 권장).
  **seed 는 모델 입력에서 뺐다**(`HINTS_SCHEMA`·`KNOWN_HINTS`·edit_place patch): terra 가 모든 칸을 0·1 로 채워 seed 가 고정되면 무작위가 꺼져 같은 요청이 같은 맵이 됐다. 무작위는 make_place salt(요청·판마다 새로)가 정한다. 모델이 seed 를 보내도 조용히 버린다.
  모델이 지어낸 `mapId`(타일셋 id `beodeul_city`·`map_hill_village` 등 프로젝트에 없는 맵)는 버리고 새 맵에 짓는다 — b5 실조수 6판 중 3판이 「맵이 없습니다」로 첫 호출을 잃었다.
  함수는 단 경계·계단·도달성·물 흐름만 맞추고 정착지를 지형에 맞춰 앉힌다.
- **높은 땅이 낮아 보였던 원인:** 렌더러는 문제 없다 — relief 는 한 단 = 절벽면 한 칸(`relief/screen.ts`)으로 여러 단을 그대로 쌓는다. 생성기가 3b 에서 이웃 높이 차 2 이상을 모두 1 로 깎았고 3a 오르막도 L−1 만 가정해, 어떤 지형이든 절벽은 한 칸 띠였다.
  고친 것: 마을 단 위 단 = 마을 단 + 2(두 칸 절벽면). 3a `maxStep = 2`, 3b 는 높이 차만큼 계단 비행(`dl+1` 칸, 계단 코드 5~8 — 칩셋 스타일의 기존 그림: 잔디 = 통나무 계단 `carvedStairs`, 설원·황무지 = 매끈한 비탈 `smoothStairs`; 2026-11-04 부터는 절벽을 깎은 계단 — 북쪽 오르막 한 줄·남쪽 오르막 단 차 + 2줄, `relief-terrain.md` 「조수 빌더」). 경사로 정리 DV 는 `((code−1)%4)+1` 로 계단 코드도 방향을 읽는다(전엔 계단 코드에서 런타임 오류).
- **지형 모양(`beodeulHeightFirst.ts planHeightFirst`):** 물보다 먼저 동서 등고선(`meander` — 5~9열마다 한 줄씩 굽는 계단꼴, 기준 줄 ±2~3)으로 낮은 단(강이면 0.3H 이상)·마을 단·위 단을 짓는다. high west/east 는 위 단이 4줄까지 기운다. hill = `bulge` 로 겹마다 좁아지는 언덕, plateau = 두 단 더 높은 고원(꼭대기에 외길 + 집 한 채, `topStreets`), slope = 6~7줄 간격 겹(highland 숲, `summitFrom`), terraces = 8줄 간격 겹. 옆면은 대각으로 휘어 맵 가장자리로 내려간다(단 끝 가는 남북 선 없음).
  강은 남쪽 낮은 단에서 동서로(`riverY`, 9~12열마다 굽이, 폭 3). `carveHeightFirstWater` 는 못 상자를 못 가운데 높이로 고르고 물 둘레 2칸을 0 으로 둔다(골 없음 — 남북 골이 단을 160칸 미만 조각으로 잘라 내려앉혔다).
  흩어진 마을 갈래는 마을 단 안에서만 뻗는다. 집 수는 그 단 폭에 맞춰 크기를 키워 다시 짓는다(성벽 마을과 같은 고리).
- **마을이 지형에 맞춰 자란다(ab10, 2026-10-29 판정자 지적 「곧은 절벽 띠·빈 단·강이 마을과 떨어짐·집 한 줄」):**
  절벽은 맵 폭 직선이 아니다 — 마을 단 바로 위 단(slope 제외)은 맵 폭 58~78% 에서 한쪽(또는 양쪽) 끝이 2열마다 한 줄씩 올라 맵 위 끝으로 사라진다(`fade`·`aboveSpan`), 계단식 위 겹은 5~9열 좁은 혀. 큰길은 사라지기 전 등고선(`core`)을 따른다. 사라지는 끝(`cliffEnds`)에는 숲 덩이를 먼저 심는다(곶 끝이 숲으로 사라짐).
  high·tiers 를 모델이 안 주면 seed 가 고른다(늘 north·같은 겹이면 같은 땅이었다). 북쪽 뒷길은 위 단 범위 안으로 자른다.
  단마다 집: 위 단으로 오르는 길(`Climb.street`)과 꼭대기 길에 집을 붙이고, 가장 높은 단 길 첫 자리에 랜드마크(`TIER_LANDMARKS` — 강가: 탑집·예배당·저택, 사막: 오아시스 신전·사당, 설원: 설원 회관·목욕간, 늪: 수상 사당·회관), 아랫길(마을 단 남쪽, 강 없는 깊은 띠)에는 곳간·창고(`LOW_WORKS`) — `lineLandmark` 는 집 수에 세지 않는다. 집 줄은 등고선을 따라 휜다.
  강은 마을과 붙는다: 강가·늪 마을은 기본 settle low(물가 단). 강 윗줄은 큰길 남쪽 집 띠 바로 아래(`mainY+11`), 열쇠점은 그 줄에서 두 줄 넘게 멀어지지 않는다. 늪은 tiers 1. 못은 남쪽 띠로(북쪽 집 띠를 먹어 사막 오아시스가 집 1채였다).
  **나루(남북 건넘):** 큰길과 강 사이에 「물가 길」(강 윗줄 −2)을 깔고, 곧은 열 5칸이 나는 연결길 열에서 「나루 길」을 맵 아래까지 내린다. 강 칸은 KEEP 으로 잡고 12b 뒤·12c 앞에서 낚시 포구 서쪽 잔교 키트(`bd-pick-fishing-port-jetty-west` 1×10)의 걸을 수 있는 널판 1층 타일을 깔고 2~4층을 비운다 — 새 그림 없는 남북 널다리. 옆에 늪 나룻배(`bd-pick-swamp-stilt-rowboat`)를 맨다. 결과 data `ford: {x, y, stones}`. 처음엔 깊은 숲 징검돌(2층 장식 27566~27568)이었는데 런타임이 장식 2층을 그리지 않아 바꿨다.
  모이는 곳은 땅에서 나온다: 광장 형태가 아니면 나루 길목(「나루(널다리)로 내려가는 길목」), 없으면 가장 낮은 오르막 어귀(「윗단으로 오르는 계단 어귀」).
- **ab10 약점 수리(ab11, 2026-10-29):**
  사라지는 옆면(`fade`·언덕 `bulge`)은 `riseProfile` 로 오른다 — 평균 per 열에 한 줄이지만 한 열에 0~2줄씩 들쭉날쭉, 가끔 2~4열 쉬어 자로 그은 계단꼴이 아니다.
  맨 윗단은 그 테마의 가장 작은 높은 곳 건물(`TIER_LANDMARKS` 중 면적 최소, `planHeightFirst(..., need)`)에 맞춘다: 언덕 겹 꼭대기 폭 ≥ 건물 폭+6·깊이 ≥ 건물 높이+3(못 맞추면 겹을 쌓지 않는다), 고원 꼭대기도 같고, 언덕·고원은 마을 단·낮은 단을 줄이거나(가운데 단) 마을을 남쪽으로 내려(맨 아래 단) 그 자리를 낸다. 작은 꼭대기는 시공기가 어차피 160칸 미만으로 내려앉혔다(ab10 언덕 꼭대기 105~135칸).
  산비탈 첫 겹(사는 단)은 모든 열에서 건물 높이+3(최소 7, 산 숲 7줄은 남김), 계단식 겹 사이 띠는 어느 열에서나 7줄(`Math.min(c(x), prev(x) − gap)`).
  높은 곳 건물은 가장 높은 단 길부터 자리가 나는 단에, 없으면 위 단을 따라가는 북쪽 뒷길에 앉힌다.
  오르막 자리(3a `laneAt`): 곧은 다섯 열이 없으면(지형 먼저 한정) 세 열로 한 번 더 찾는다 — 사막 언덕 885칸이 통째로 내려앉았다. 옆 2~4열에 이미 단을 건너는 남북 길이 있으면 그 자리는 버린다(붙은 계단 둘, b6 terra).
  흩어진 마을(scatter)도 지형 먼저 낮은 단이 있으면 아랫길·이음길을 낸다(사막 오아시스 낮은 단 밭이 아무 길에도 안 닿았다).
  늪 물가는 길에서의 거리 + 5칸 격자 값 잡음(±2.6)으로 들쭉날쭉하고, 길에서 7칸 넘는 넓은 물 안에 진흙 둔덕 섬이 선다.
  못 닿는 높은 단 칸 중 산 숲·숲 덩이는 결과 data `levelReach[L].wild` 로 따로 센다(의도, 결함 아님). 프로브 `upMiss` 10판 합 418 → 122, `upWild` 229.
  모이는 곳 이름: 못 마을은 테마별(사막 「못(오아시스)」, 설원 「얼어붙은 못가」, 그 밖 「못가」).
  ab11 A 3 · B 17(1·2·3·4·5·6·9·10 두 판 모두 B, 8 갈림, 7 사막 두 판 모두 A). 남은 지적: 사막 — 오아시스 못이 작게 둘로 쪼개지고 낮은 단 절벽에 잘림, 절벽 두 줄이 마을을 가르고 계단이 막대처럼 보임; 늪 — 지그재그 절벽, 절벽 끝에 붙은 풀 조각, 말뚝집·잔교 같은 수상 마을 요소가 없음; 산촌 — 아래 풀밭이 비고 강이 맵 맨 아래.
  다양성 프로브: `bun scripts/qa/village-variety-probe.mts --out <dir>` — 같은 요청 10개 × 3판(salt = 요청 이름·판 번호 해시) → `<n>-<k>.png`·`fp.json`; 지문 비교(통행 24×24·흑백 32×32·키트 분포, suite/mapvqa 와 같은 잣대)는 작업 스크립트 `/tmp/vh/variety.py`. 결과: 똑같은 판 0, 요청 안 통행 0.56~0.74·그림 0.05~0.70(바닷가 0.70 이 가장 비슷), 요청 사이 그림 평균 0.08 — mapvqa 「같은 배치」(통행 ≥ 0.9·그림 ≥ 0.8)에 걸리는 쌍 없음.
- **A/B(모델 없이 villageArgs 같은 인자, Sonnet 5.5 블라인드 적대 판정 좌우 바꿔 20판):** ab6(첫 판) A 옛 순서 11 · B 9 → ab9(위 수리 뒤) 10 · 10 → **ab10(「지형에 맞춰 자란다」 뒤) A 4 · B 16** (평균 A/B: 자연스러움 5.0/5.8, 길이 땅을 따름 5.0/5.7, 빈 땅 4.3/4.8, 반복 4.7/5.4, 요청 읽힘 4.8/6.3). ab10 남은 B 지적: 사라지는 절벽 끝이 기계적 계단 꼴(8·9), 산촌 집 한 줄·두 절벽 사이 빈 띠(3), 사막 남쪽 띠에 길·건널 곳 없음, 늪 물이 아직 네모에 가깝다. 아래는 ab9 기록.
  B 가 꾸준히 낫다: 2 언덕 강마을. A 가 꾸준히 낫다: 3 산촌·7 사막 오아시스·8 늪. 판정자가 B 에 반복 지적: 맵 폭 전체를 곧게 가로지르는 절벽 띠·위아래 단이 빈 땅·맨 아래 강이 마을과 떨어짐(나루·다리 없음)·집 한 줄·가장자리 잘린 집·늪의 네모 물·네모 풀.
  게임 화면(qa:runtime `relief-village`, 픽스처 `scripts/qa/runtime/village-terrain-first-fixture.mts`)에서 두 칸 절벽·통나무/돌 계단·고원 위 집이 보인다.
  실조수(입력창 v2, /tmp/vh/live.sh): argon·gemini-3.8-flash·gpt-6.1-terra 모두 마을 카드를 읽고 첫 make_place 에 landform 을 넣었다(되돌려 보내기 0회). argon 언덕 → hill·tiers 2(50×40, 단 0·1·3), argon 눈 산골 → slope(56×52, 단 0·1·3·4), flash 언덕 → hill·tiers 2(38×48, 단 0·1·3). 실패 둘을 고쳤다: terra 가 스키마 칸을 ""·0 으로 다 채워 width·height 0 이 최소 36×30 으로 잘림(위 단 없음) → v2 가 ""·0 칸을 버린다(고친 뒤 같은 인자로 50×40, 단 0·1·3). flash 가 form 에 hillside → terrain 으로 옮긴다. 되돌려 보내기는 mapId(빈 시작 맵)가 있어도 건다. flash 강가 두 판은 제공자 오류로 도구 0회(지형과 무관).
  페이지 http://mdc-server:18301/village-height-first-1029.html
- **새 그림이 있으면 좋을 것(보고만, 그리지 않음):** 난간 있는 남북 강 다리 키트(번들 다리는 동서 5×4 `bd-pick-mountain-pass-stone-bridge`·`bd-pick-riverside-mill-plank-footbridge` 뿐 — 지금은 잔교 널판 한 칸 폭 널다리로 조립한다), 고원 위 망루·작은 성채(`bd-capital-round-tower` 3×11 은 너무 크다 — 지금은 보통 집).
- 프로브: `bun scripts/qa/village-height-first-ab.mts --out <dir> [--only 1,3] [--sides B]` → `<n>-A|B.png`·`report.json`(A 는 이제 이 체크아웃에서 옛 순서로 다시 못 짓는다 — ab6 A 를 재사용).

### 코드 지형 + 조수 배치 + 칩셋 계단 (2026-10-30)

- **왜:** 사용자 「지형은 코드가 생성한다(약간 무작위). 지금 지형이 너무 밋밋하다 … 그 지형 위에 마을 배치는 LLM 조수가 한다 … 경사로를 전부 계단으로」. 띠 지형(위 「지형 먼저」)은 등고선 띠 몇 줄이라 어느 요청이든 비슷했다.
- **땅(`beodeulTerrainGen.ts generateCodeTerrain`)** — 높이맵 → 단 양자화 → 물·숲, 씨앗마다 다르게:
  1. 높이: 기울기 잡음 fBm 을 fBm 으로 한 번 비튼다(domain warping, Quilez) + ridged 잡음 + 요청 성격 힌트(hill 혹·slope/terraces 기울기·plateau 메사·flat). **잡음은 가로로 1.8배 늘인다**, 서·동이 높아도 북쪽으로 함께 오른다, 혹은 동서로 긴 타원 — 3/4 탑뷰에서 높이는 남쪽을 보는 절벽으로만 두껍게 그려지고 남북 경계는 가는 선이 되기 때문(ab12 판정 「풀밭 위 다각형 윤곽선」).
  2. 침식: priority-flood(Barnes)로 웅덩이를 채우고 D8 흐름 누적 → stream-power 침식(Cordonnier 2016 계열) + 열 침식(talus, Musgrave 1989) 몇 번.
  3. 물: 강은 높은 쪽 가장자리의 낮은 칸에서 흐름 길(가장 낮은 이웃)로 다른 가장자리까지, 굽이를 더하고(`meanderPath`) 강바닥을 하류로 낮춘다. 바다는 높은 쪽 반대 가장자리에서 낮은 땅 24% 분위까지, 못·오아시스·늪은 채운 웅덩이 깊이(없으면 낮은 안쪽에 일그러진 분지).
  4. 단: 물 아닌 땅 높이의 분위수 문턱(성격마다 2~3개, 힌트 tiers 로 더)으로 자른다 — 자르기 전 낮은 주파수 잡음을 더해 등고선을 그대로 따르지 않게.
  5. 다듬기(2판에서 옆 경계 비스듬히 깎기는 걷고 히스테리시스·끊긴 조각으로 바꿈 — 아래 「코드 지형 2판」): 8이웃 다수결 4번 → 가로 7칸 다수결 → **옆 경계 비스듬히**(두 줄 넘게 곧게 내려가는 동·서 경계를 아래 칸부터 깎아 사선 계단으로, 칸 해시로 셋 중 하나는 남겨 가파르기가 들쭉날쭉) → 작은 조각(맵의 4.5%·80칸 미만) 합치기 → 움푹 팬 단(둘레가 모두 높고 가장자리·물에 안 닿는) 메우기 → 이웃 단 차 1 → `tidyLevels` → **단 하나 = 두 칸 절벽**(평지 성격 빼고 단 번호 ×2; ab13 판정 「절벽이 1px 선」).
  6. 숲 어울림(흐름 누적·높이·잡음)·단 덩이 요약(넓이·한가운데)·강 건널 자리.
- **광장은 청한 마을에만 (2026-11-14, 오너 «마을 중앙에 항상 광장을 배치하는 이유는 도대체 뭐지»):** 코드 지형 길(성벽 없는 마을 전부 — 2026-10-30부터)은 `layout.gather.plaza` 를 적지 않으면 true 로 읽었고(`parseLayout` · `autoLayout` · 시공기 세 곳), 형태를 `plaza 아니면 street` 로 덮어써 `form` 인자도 버렸다 — 2026-10-11 「중심 광장을 기본으로 삼지 말 것」(`DEFAULT_FORMS` 에 plaza 없음)이 이 길에서 풀려 있었다. 모델 없는 프로브 30판(요청 10 × 씨앗 3)이 30판 모두 광장 마을이었고, 은행의 조수 마을 8판 가운데 `plaza:false` 를 적은 3판만 광장이 없었다. 자동 배치는 모이는 곳을 «가장 넓은 낮은 터의 한가운데» 에 두었다.
  - 지금: 판석 광장은 `gather.plaza === true` 이거나, 그 값을 안 적고 `form: "plaza"`(요청에 광장·장터·market 이 있을 때 `villageArgs` 가 넣는다)일 때만. 나머지는 길가 마을 — 모이는 곳에 우물 하나와 곁들이 하나가 맨땅에 선다(전에는 «판석 위» 조건 때문에 광장 없는 코드 지형 마을에 우물이 한 번도 서지 않았다 — 은행 lay-base-village 에서 조수가 우물을 손으로 두 번 세웠다).
  - 자동 배치의 모이는 곳: 물이 있으면 물가(그대로), 없으면 터 한가운데가 아니라 큰길이 드는 가장자리 쪽으로 절반쯤(씨앗이 고른 쪽). 집 고리는 터 한가운데 둘레 그대로.
  - 모델이 읽는 글: `gather` 설명(placeSchema·마을 카드·`villageLayoutGuide`·author_beodeul_town 스키마)에서 «(square, well)» 을 걷고 «모일 까닭이 있는 자리(다리·나루 머리, 계단 어귀, 큰길 어귀, 여관 앞) — 맵 한가운데가 아니다 · plaza:true 는 장터·교역 마을만» 으로.
  - 프로브 30판 전/후(`village-code-terrain-probe.mts`, salt 0·1·2): 광장 마을 30 → 3(광장을 청한 «강가 장터 마을» 셋), 집 119 → 120, 못 닿은 문 3 → 1, 못 놓은 자리 7 → 3, 막다른 칸 82 → 83, **윗단 못 가는 칸 945 → 1069**(11판 늘고 9판 줄었다 — 광장이 비켜난 자리로 집·길이 달리 앉아 단마다 계단이 달라진다; 길이 안 닿는 좁은 단은 전에도 있던 일이다). 시험 `test/houseSets.test.ts` 「광장을 청하지 않은 마을…」.
- **배치(조수):** v2 `make_place` 마을은 코드 지형이면(성벽 없음·`terrainGen` ≠ bands) 첫 호출을 짓지 않고 땅 미리보기 PNG(8px/칸, 5·10칸 눈금, 단 번호·물·건널 자리, `beodeulTerrainPreview.ts`)와 `describeCodeTerrain` 요약을 돌려준다(`V2Session.villageTerrain`, 모양 힌트가 바뀌면 3번까지 다시). 모델이 `hints.layout`(gather{x,y[,plaza]}·landmark·anchor·work·houses[]·fields[]·exits[])을 넣어 다시 부르면 같은 terrainSeed·크기로 짓는다. landform·water·high·tiers 는 「요청 성격 힌트」일 뿐이다.
  스키마 칸을 0 으로 다 채우는 모델(terra)의 `{x:0,y:0}` 자리·빈 배열·`terrainSeed 0` 은 「안 줬다」(`cleanLayoutHint`) — 실조수 c1 terra 가 빈 layout 으로 집 0채를 지었다. 조수가 자리를 주면 집 수 부족으로 맵을 넓혀 다시 짓지 않는다(땅이 바뀌어 자리가 어긋난다).
- **함수는 검사만(`beodeulCodeLayout.ts`·`buildBeodeulVillage` codePlan):** 모이는 곳을 먼저 가장 가까운 빈 칸에 잡고 광장 자리(5.5×3.5 타원, 광장 없으면 2.5)를 비워 둔 뒤, 높은 곳 건물·큰 건물·일터·집을 고른 자리에서 9칸 안 가장 가까운 「한 단 평지·문 앞 같은 단」 자리로 옮겨 앉힌다(옮긴 거리·못 놓은 자리를 보고). 길은 `routePath` — 방향·곧게 온 걸음·남은 곧은 걸음을 상태로 둔 다익스트라: 단은 **남북으로만**(동서 계단 조각이 칩셋에 없다) 곧게 3칸(두 단이면 4칸) 온 뒤 건너고 건넌 뒤에도 같은 만큼 곧게, 물(널다리) 칸에서는 단을 안 바꾼다, 한 칸 만에 또 꺾지 않는다(머리핀 U자 금지), 건넌 뒤 곧은 구간을 다 걷기 전엔 길망에 닿은 것으로 치지 않는다. 큰길(폭 2)은 모이는 곳 → 가장자리, 골목(폭 1)은 문 앞 → 길망, 길이 안 닿는 넓은 단(140칸↑)에는 들길. 못 낸 길은 그 집을 빼고 보고한다. 포구는 일터 가까운 남향 물가에 잔교(낚시 포구 잔교 몸통+머리 키트), 흩어진 농가(scatter)는 길을 모두 흙 들길로.
- **계단(새 그림 없음, 칩셋 화소 그대로·칸 수 불변):** 3b 가 길이 단을 건너는 곳마다 계단 코드(5~8)를 놓고, 12c 에서 남북 계단 칸의 1층을 칩셋 계단 조각 타일로 바꾸고 2~4층을 비운다. relief 양식은 `*-steps`(`smoothStairs`, 경사로 높이만 잇고 칸 타일을 그대로 그린다). `rampArt.json` 의 `*-steps` 도트(`scripts/content/build-village-stair-art.mts`, bd-mpart-stairs 가운데 열을 떼어 사막·늪은 밝기 순위 재색칠)는 바닥 타일이 없는 맵의 대체.

| 단 높이 | 계단 칸 수 | 남향·북향(남북으로 오름), 폭 1 | 폭 2(큰길) | 폭 3 이상 | 동서(옆으로 오름) |
|---|---|---|---|---|---|
| 1단(두 칸 절벽 아님 — 평지 성격·띠 지형) | 2칸 | `bd-capital-quay-steps-w` 0줄(양옆 볼돌) 되풀이 | 서 칸 `-w` 0줄 + 동 칸 `-e` 0줄 | `bd-mpart-stairs` 1·2·3열, 아래부터 1줄·0줄 번갈아 | 칩셋에 조각 없음 — 코드 지형 길은 동서로 단을 안 건넌다(띠 지형 옛 경로는 매끈한 비탈) |
| 2단(코드 지형 기본) | 3칸 | 같음 | 같음 | 같음 | 같음 |

  quay-steps 의 1·2줄은 물이 비쳐 쓰지 않는다. `bd-wall-stairs`(벽 따라 사선)·사막 오아시스 n2 집의 바깥 계단은 떼어 쓸 수 없다.
- **검증:** 같은 10요청, A = 띠 지형(ab11 B, a9a8cfeccf 계열), B = 코드 지형 + gpt-6.1-terra 가 미리보기를 보고 고른 layout(`scripts/qa/village-model-layout.mts` → `scripts/qa/village-code-terrain-probe.mts --layouts`). 블라인드 적대 판정 좌우 바꿔 20판:
  ab12(Sonnet, 첫 판) A 12 · B 8 → ab13(Sonnet, 비스듬한 옆·광장 자리) A 11 · B 9 → ab14(**Opus 5.5 medium**, 두 칸 절벽·들쭉날쭉 사선) A 9 · **B 11** → ab15(Opus, 포구 잔교·농가 흙 들길) A 9 · **B 11** — 두 판 모두 B: 언덕·산촌·눈 산마을·사막 오아시스·늪, 두 판 모두 A: 강가 시골·포구·장터, 갈림: 다랑이·들판 농가. 평균 A/B: 자연스러움 5.0/4.3, 길이 땅을 따름 5.2/5.0, 집터 6.0/5.7, 빈 땅 4.5/4.5, 반복 4.6/5.3, 요청 읽힘 5.5/5.7.
  같은 요청 ×3(terrainSeed salt 0·1000·2000) 지문: 그림 흑백 32×32 코사인 0.01~0.42(포구 0.42 가 가장 비슷), 단 격자 0.68~0.92 — 똑같은 판 0.
  실조수(입력창 v2, `/tmp/vh/live.sh`, 판 c2 b3b6d7e6cc): opus-5.5-medium·gpt-6.1-terra × 강가·언덕·사막 오아시스 6판 모두 첫 make_place 에서 땅 그림을 받고 다음 호출에 layout 을 넣어 지었다(집 opus 6·6·8채, terra 4·4·4채, 4~7분). 앞 판 c1 terra 는 스키마를 0 으로 채운 layout 으로 미리보기를 건너뛰어 집 0채 → `cleanLayoutHint` 로 고쳤다.
  게임 화면: `bun scripts/qa/runtime/village-terrain-first-fixture.mts --out .omo/runtime-qa/village-code-terrain.json`(이 픽스처는 이제 코드 지형·자동 배치로 짓는다) → netns 안에서 `RELIEF_VILLAGE_POINTS=… npm run qa:runtime -- --scenario relief-village …` — 계단 발치·낮은 단 10비트 통과(부팅 비트는 부하로 30초 초과), 칩셋 계단·두 칸 절벽이 실제 플레이어에 그려진다(`verify-shots/village-code-terrain/`).
  남은 지적: 긴 사선 절벽 띠가 아직 인공적, 늪이 수상 마을로 안 읽힘, 조수가 집 자리를 너무 붙여 고르면 못 놓은 집이 많다(보고는 된다).

### 코드 지형 2판: 끊긴 절벽·낮은 기본 땅·늪 널판·어촌 물가·빈 단 쓰임 (2026-10-30)

- **절벽(`generateCodeTerrain`):** 잡음 가로 늘임 1.8 → **2.6**, 서·동이 높은 땅은 기울기를 `(1-y)·(0.55+0.45·x)` 로(대각 기울기가 사선 띠를 만들었다). 기울기에 반 크기 「혀」 잡음(slope·terraces·hill 0.6, plateau 0.25)을 더해 높은 땅이 혀 몇 개로 내려온다.
  단 자르기는 **히스테리시스**(문턱 t±0.025: t+δ 칸에서 출발해 t−δ 칸으로만 번진다 — 등고선 근처 톱니·외딴 섬이 덜 생긴다). **옆 경계 비스듬히 깎기는 걷었다**(긴 45° 계단 띠의 원인).
  다듬기 뒤 **끊긴 절벽 조각**: 열을 7~13칸 토막으로 나눠 토막마다 단 격자를 위·아래로 1~3칸 밀고(활처럼 한 번 휨) 물 곁은 건드리지 않는다 → 긴 절벽이 엇갈린 짧은 조각이 된다. 그 뒤 한두 칸 폭 기둥·턱을 이웃 단으로 지운다.
  10칸 넘는 남향 절벽은 9칸마다 `cliffBreaks` 를 남기고, 시공기가 그 위·아래에 숲 덩이를 세워 띠를 끊어 보이게 한다. 침식 K 0.9 → 1.4(평지 제외). 평지 성격도 단 ×2(둔덕 하나 = 두 칸 절벽), 늪은 단 없음.
- **땅 낱말 없는 요청은 낮게(`codeTerrainFor`):** landform·terrain·high 가 없으면 늪·포구·광장(form plaza) 마을은 flat(뒤쪽 둔덕 하나), 그 밖 강가 마을은 hill 한 단. ab15 에서 「평범한 강가 시골」·「포구」·「장터」에 세 단 땅이 깔려 띠 지형에 졌다. 프로브 10요청도 땅 낱말이 없는 1·4·8·9·10 은 landform 을 강제하지 않는다.
- **늪 수상 마을(새 그림 없음, `bd-pick-swamp-stilt-ground-deck` 표본):** 늪 물은 낮은 땅 46%(물길로 이어진 큰 늪 + 진흙 섬). codePlan 에서 늪 물 칸(`onBog`)에도 집을 앉히고 집 둘레 한 칸까지 널판 마루(`swampDeck`, CLEAR), 길은 물을 건너는 널길(비용 +0.6)로 — 12 단계에서 광장과 같은 deck 표본으로 칠하고, 늪 둑 덧그림은 마루 곁 물에 두지 않는다(마루가 물 위에 바로 선다).
- **어촌 물가:** 포구(coast)와 강가 어촌(`fishing: true` — v2 `villageArgs` 가 「어촌·어부·고깃배」에서 켠다)은 모이는 곳·일터에 가까운 물가(물에서 두 칸, 같은 단) 여섯 자리에 그물 말림대·통발·엎어 둔 배·생선 상자·계류 말뚝, 물가에 붙여 맨 나룻배 셋. 키트 잔교(몸통 10줄+머리 4줄)가 안 들어가는 얕은 포구는 널판 칸을 직접 깐 폭 2 짧은 잔교(3~6칸, `pierStones`, 끝 말뚝)를 낸다.
  「강가 어촌」처럼 강 낱말이 있고 바다 낱말이 없으면 어촌 낱말로 coast(바다)를 고르지 않는다(`pickTheme`). 자동 배치(`autoLayout(..., nearWater)`)는 강가·포구·어촌이면 물에 가까운 터에 모이는 곳을 둔다(물에서 5칸쯤).
- **널다리 양끝 도달(씬 벤치 terra 「판자가 물가에서 한 칸 떨어져 못 건넌다」):** 13 단계에서 널다리 줄마다 진행 방향 양끝 바깥 칸을 걸어 보고, 물이면 널판을 4칸까지 이어 깔고, 빈 땅을 위층(둑 덧그림·그림자)만 막으면 위층을 걷는다. 못 이으면 경고 「널다리 끝이 뭍에 닿지 않는다」.
- **빈 단의 쓰임은 조수가:** layout 에 `forests[{x,y}]`(숲 덩이 씨앗 — 숲 어울림 거르기 없이), `pastures[{x,y}]`(풀밭 마을: `planFence` 울타리 + 양 2~4·짚가리, 안은 CLEAR) 를 더했다. 미리보기 답과 프로브는 같은 지침 `villageLayoutGuide(theme, fishing)` 를 읽는다(늪은 물 위에 짓기, 어촌은 물가 6칸 안, 강가 마을은 모이는 곳을 강 10칸 안, 빈 단은 밭·숲·목초지로).
- **집 자리 실패:** large 팔레트가 9×9·6×11 집만 뽑으면 좁은 단에 하나도 못 앉았다(다랑이 8채 중 1채) — 처음 여섯 후보 뒤에 가장 작은 집 셋(테마 기본 집 포함)을 붙인다.
- **주민:** v2 `make_place` 마을 결과에 요청문이 「주민·마을 사람·NPC」를 말하는데 그 맵 이벤트가 둘 미만이면 「add_people 로 둘 이상」 경고를 붙인다(씬 벤치 「주민 몇 명」 요청에 NPC 0명).
- **그림 필요(보고만):** 동서로 오르는 계단 조각(옆으로 오르는 돌계단·흙 계단)이 칩셋에 없다 — 길 찾기는 단을 남북으로만 건넌다. 남북 방향 단 경계는 relief 렌더러가 얇은 선으로 그려 판정자가 「떠 있는 판·이상한 선」으로 짚는다(옆면 그림이 없다).
- **검증(같은 10요청, A = ab11 띠 지형, B = 코드 지형 + gpt-6.1-terra layout, 좌우 바꿔 20판씩, Opus 5.5 medium + Sonnet 5.5 high):** ab16(code-r8) Opus A 11·B 9, Sonnet A 12·B 8 → ab17(얕은 바다 널판 잔교) Opus 10·10, Sonnet 14·6 → ab18(조각 기둥 제거·terra 새 배치) Opus A 5·**B 15**, Sonnet A 7·**B 13**. ab18 두 판정자 모두 B: 언덕·산촌·다랑이·눈 산마을·사막·늪. 모두 A: 강가 시골·들판 농가. 포구·장터는 갈림. 빈 땅 점수 Opus 4.0→5.7, Sonnet 4.0→5.3. 뒤이은 1·10번 재판(ab19: 널다리 방향 수정·흩어진 농가 지침) 8판 중 B 1판 — 강가 시골은 남북 절벽 토막과 반복 집, 들판은 평지 요청에도 남은 단·사다리처럼 보이는 계단·밭 없음이 여전히 진다.
- **평지 요청 = 동서 띠 하나(`bands`):** 땅 모양 낱말이 없고 단 수 힌트도 없는 강·평지 요청(강가 시골·들판·포구·장터, 늪 제외)은 잡음 덩이 단을 버리고 북쪽에 맵 폭 전체를 가로지르는 띠 하나만 둔다(`codeTerrainFor` → `generateCodeTerrain({ bands: true })`). 띠 아래 경계는 H×0.27 언저리에서 7~13열 토막마다 1~2줄만 어긋난다. 물이 띠 자리에 들어오면 물 위 3칸까지 올리고, 3줄이 안 남는 열이 생기면(남북으로 흐르는 강) 단 없이 평지다. 그래서 남북 단 경계 토막이 없고 계단은 길이 띠를 건너는 곳에만 선다. ab20(1·4·9·10번만, 판정자마다 8판): Opus B 4·A 4(ab18 같은 넷 B 3), Sonnet B 4·A 4(ab18 B 1). 새 지적은 「맵 전폭을 자로 그은 직선 절벽」·「사다리처럼 보이는 계단」·같은 작은 집 반복이다.
- **모델이 붙인 단 힌트 버리기(v2 `villageArgs`):** 실조수(05965a4d9a)에서 opus 가 「강가 시골」에 landform flat, terra 가 「강가 장터」에 landform terraces·tiers 2 를 스스로 붙여 띠를 비껴갔다(둔덕 덩이·강 협곡 남북 절벽). river·coast·무테마 마을의 명세 이름·특징·구역에 땅 모양 낱말이 없으면 landform·terrain·tiers·high·settle 힌트를 버리고 경고한다. 평지(낱말·기본 모두, 늪 제외)도 같은 동서 띠다. 고친 뒤 실조수 두 판(opus 강가 시골·terra 강가 장터)은 남북 강이 띠 자리를 가로질러 단 없는 평지·계단 0으로 지어졌다.
- **통합:** 이 변경은 통합 머리 0ba7f987fa(던전 설계·실내 설계) 위로 다시 얹었다 — `verbs.ts` 의 make_place 경고 줄은 설계 방 메모(`designed.notes`)와 주민 경고를 함께 남긴다.

### 코드 지형 3판: 굽은 띠·넓은 돌계단·집 크기 고르기·과수원·길가 소품·집 보호 다시 짓기 (2026-10-30)

- **굽은 동서 띠:** 평지 띠 아래 경계를 큰 물결(±4.5줄, 11열 주기)+잔물결(±1.5줄)로 굽히고 열마다 1줄까지·같은 줄 3열 이상으로 다듬는다. 물이 띠 자리를 지나는 열은 끊긴 곳이 되고(예전엔 띠를 통째로 없앴다), 가로 70칸 이상 맵만 일부러 한 곳을 더 끊는다. 끊긴 곳 어깨는 열마다 2줄씩 내려가고 어깨 안팎에 숲 씨앗(`bandGaps` → `cliffBreaks`)을 둔다. 8열 미만 띠 토막은 지운다. 좁은 맵에서 둘씩 끊으면 마주 보는 어깨가 V자 도랑으로 보였다(r12).
- **작은 단 조각 합치기:** 꺾기·기둥 지우기 뒤 넓이 `max(40, W·H·2%)` 미만 단 조각은 이웃 단으로(사막 r11: 못 곁 6×2 띠에 모이는 곳이 앉아 길이 하나도 안 났다).
- **계단:** 선착 계단 윗칸(양옆 볼돌 기둥)을 세로로 되풀이하면 사다리·철로로 읽혔다 → 폭과 상관없이 `bd-mpart-stairs`(폭 1 = 가운데 열, 폭 2 이상 = 왼끝 1열·오른끝 3열 + 가운데 2열(0·4열은 빈 칸)). 단을 오르는 한 칸 폭 남북 길 토막은 옆 칸이 같은 높이 빈 땅이면 두 칸으로 넓힌다(계단 폭 = 그 토막 길 폭).
- **집 크기 고르기:** `layout.houses[].kind`(small 폭 ≤4 · medium 5~6 · large ≥7). 덜 쓴 크기 무리 → 덜 쓴 그림 순으로 고른다(예전엔 직전 두 채만 피해 같은 그림이 서너 번). 지은 뒤 「같은 집 그림 반복」·「N채 중 M채가 small」을 배치 검사 줄로 조수에게 돌려준다.
- **과수원·길가 소품:** `layout.orchards`(둥근 나무 3×3 를 4칸 간격 3열×2줄 → 2열×1줄까지 줄이며 준 자리에서 8칸 안을 찾는다, 길까지 걸어갈 수 있으면 울타리), `layout.props`(가까운 길 옆 빈 칸에 수레·상자·건초·장작·이정표·벤치 2~3개). 코드가 빈 땅을 골라 채우지 않고 조수가 준 자리만 쓴다. v2 `make_place` 스키마의 layout 에 forests·pastures·orchards·props·houses[].kind 를 넣었다(전엔 forests·pastures 도 스키마에 없었다).
- **집 보호와 다시 짓기:** 집이 선 마을 맵은 `edit_place`(같은 맵 다시 짓기)가 「완성된 집의 보호 영역」으로 거절된다. 같은 id 로 지우고 다시 지어도 적용 단계 보호 검사(`applyChangesetToStore` → `assertHouseProtection`)가 옛 집 칸을 비교해 거절하고, 시작 맵은 지울 수도 없었다(실조수 terra 「강가 장터」: 비평가가 고칠 곳을 짚었는데 edit_place 두 번 모두 거절). 이제 v2 마을 빌더는 그 맵에 이벤트가 없고 다른 맵의 문이 이어지지 않으면 새 id(`<id>_r2`)로 다시 짓고, 시작 맵이었으면 시작을 새 맵으로 옮긴 뒤 옛 맵을 지운다(맵째 지운 집은 보호 대상이 아니다). 이어진 맵·이벤트가 있는 맵은 그대로 두고 집 밖 칸을 고치는 도구를 알려 준다.
- **요청의 방향 출구(`spec.exits`):** `villageArgs` 가 `spec.exits`(「서쪽 길 끝 동굴」)를 `layout.exits` 앞에 합친다(최대 3). 출구만 든 layout 은 「자리를 준 layout」이 아니어서 자동 배치에 그 출구만 더한다(`authorBeodeulTown` `layoutGiven`·`beodeulVillage` codePlan `given` 은 gather/houses/landmark/anchor 중 하나가 있어야 참). 큰길은 `routePath` 로 그 가장자리 줄/열까지 가고 강은 얕은 여울(물 비용 1)로 건너 널다리가 된다. 전에는 서쪽이 강인 마을에 서쪽 길이 없어 던전 문이 강 동쪽 풀밭에 그림 없이 섰다(dd1030g terra).
- **미리본 땅 = 지은 땅:** v2 마을 빌더 `build()` 가 salt%3==0 이면 `terrain: terraces` 를 덧붙였는데, 코드 지형 미리보기(`villageArgs` 만으로 `codeTerrainFor`)에는 없어서 셋에 하나꼴로 지은 땅이 미리본 땅과 달랐고 평지 요청에 세 단 협곡이 깔렸다(실조수 opus 「강가의 평범한 시골 마을」: 미리본 동서 강 → 서쪽 협곡·단 0/2/4). 코드 지형 마을(`usesCodeTerrain`)에는 덧붙이지 않는다.
- **집 크기 요청이 실제로 먹게:** `place()` 는 고리 거리가 바깥 반복이라 거리 0 에 맞는 작은 대체 집이 거리 1 의 보통 집을 이겼다(medium·large 요청 6채가 모두 폭 4). kind 가 있으면 그 크기 무리만으로 4칸 안을 먼저 찾고, 없을 때만 작은 집까지 넣어 9칸까지 찾는다. 지붕을 정하지 않았고 요청한 크기 그림이 씨앗으로 고른 지붕 무리에 없으면 붉은 기와로 바꾸고, 지붕을 정해 그 크기가 없으면 요약에 「요청한 집 크기 … 그림이 이 지붕 무리에 없어」를 알린다(틀린 「kind 를 섞어라」 대신).
- **검증:** 같은 10요청을 A = ab18 띠 지형과 맞대어 판정자마다 좌우 바꿔 20판. 4판 첫 시도 ab21 은 Opus 9:11·Sonnet 9:11(2칸 계단이 빈 0·4열로 그려져 「계단 없이 절벽을 건넌다」), 계단 열 고친 ab22(r14) Opus 4:16·Sonnet 7:13, 집 크기 고친 ab23(r15, 같은 모델 배치) Opus 5:15·Sonnet 6:14. 실조수(opus·terra, 입력창 v2) b26: 강가 시골이 미리본 땅 그대로·집 크기 섞임, 「서쪽 길 끝 동굴」 요청에 서쪽 큰길이 가장자리까지 닿음(동굴 자체는 모델이 그리기 카드로 미룸). 남은 지적: 언덕·산촌·다랑이·설원의 계단식 사선 절벽, 띠 끝 어깨의 사선 절벽, 단 경계 없는 곳의 얇은 윤곽선, 북쪽 출구가 서쪽 가장자리 열을 타고 구석으로 나가는 판. 그림: http://mdc-server:18301/village-height-first-1029.html 「4판」.

## 작은 마을 길·마당 구도 보정 (2026-10-04)

`naturalize_beodeul_hamlet({mapId})`는 공용 소규모 집 3~5채의 전체 배열/원점을 먼저 확인하고 원본 집·나무·출입을 보존한 채 큰길/광장과 흙 접근로/마당을 구분한다. 옛 순환 포석 샛길과 흩어진 작은 풀 장식은 정리한다. 텃밭·빨래 마당·식생 군락은 빈 칸과 문 앞 도달성을 확인하고 배치한다. 임의 배치 마을/높이 있는 맵에는 사용하지 않는다. 새 houseCount 시공은 이 구도 후 일광을 자동 적용한다. 공용 source beodeul_ground 368칸(기존304 불변), 문서 tiledata/beodeul-ground/HAMLET.md, 정상/오류 및 full 네 층 예제는 참고문서 beodeul-ground-dressing. SQLite와 플레이어 근거 verify-shots/beodeul-lived-village.


## 우물 공동마당으로 원본 마을 재배치 (2026-10-04)

`compose_beodeul_courtyard_village({mapId})`는 인식된 54×30 예제의 원본 민가 5채+교회를 그대로 옮겨 54×34 공동마당 마을로 만든다. 북쪽 세 집은 우물·빨래 마당을 공유하고 남쪽 두 집은 숲/텃밭 가장자리에 둔다. 교회 길과 외곽 숲 입구를 연결한다. 이벤트/높이/다른 맵의 전이 도착점이 없는 예제만 허용하며 기존 배치 변경을 명시적으로 요청했을 때 사용한다. 단순 꾸밈에는 사용하지 않는다. 원본 건물 전체 배열, 시작점(18,17), 다른 두 출입 시험 맵을 보존. 공유 참고문서 COURTYARD.md + courtyard-example.json 전체 네 층/graft 규칙 + 실제 PNG를 새/기존 city·ground 양쪽에 배포한다. 재생성은 scripts/content/prepare-beodeul-courtyard-references.mts, 근거 verify-shots/beodeul-shared-village. 이 도구는 출입 이벤트를 새로 만들지 않는다.


## 공동마당 식생·울타리/돌벽 보정 (2026-10-04)

refine_beodeul_courtyard_vegetation({mapId})는 인식된 54×34 예제의 건물/나무 전체 배열을 확인하고 집·길·마당·시작점을 유지하며 흩어진 나무/덤불을 수관이 앞뒤로 겹친 공용 숲 8덩어리로 교체한다. 높이 있는 풀은 숲 밑동에만 겹치고 줄기의 X를 상속하는 ★다. 짧은 문틈 울타리 두 조각을 제거하고 실제 텃밭 3변을 연속 레일/수직선/모서리로 연결한다. 북쪽은 큰길에서 들어오는 면이다. stone 박공은 정면 돌벽과 같은 원본 질감으로 통일한다. 원본 지붕/알파/창문/문 개수/집 위치를 유지한다. 이벤트/높이/다른 이벤트의 전이 도착점/수정된 나무·별도 지형/기물은 거부, 반복은 no-op. source WOODLAND.md, build 하네스가 이전368칸을 보존한다. 공용 문서/정확한 4층 예제/전체 graft 규칙은 새·기존 city/ground 모두 배포하며 각 MD 12만자 이하로 분리한다. 전용 player.html과 SQLite 재로드 근거 verify-shots/beodeul-depth-fix.


### 코드 지형 5판 일부: 과수원 울타리 없음·출구는 가장자리 가운데 (2026-10-30)

- **과수원:** 울타리를 두르지 않고 줄지은 둥근 나무 사이에 사과 상자(`bd-prop-crate_apple`) 한두 개 — 4판 ab23 판정 「울타리 안에 나무만 있어 쓸모없음」(나무를 가둔 빈 우리로 읽혔다).
- **출구:** 큰길은 요청 방향 가장자리의 가운데 60%(양끝 20% 밖)를 먼저 찾고, 길이 없을 때만 가장자리 전체로 — 4판 출구 시험 셋째 판에서 북쪽 출구가 서쪽 가장자리 열을 타고 (0,0) 구석으로 나갔다. 고친 뒤 같은 판은 (33,0) 에서 나간다.
- 지형 띠 변경(비평지 동서 띠 쌓기)은 같은 10요청 맞대기에서 4판을 못 이겨 함께 넣지 않았다 — 4판 지형 유지.

### 마을·붓 숲 = 이어진 수관 오토타일 (2026-10-22, 「숲 오토타일을 제대로 적용해야 함」)

- 사용자가 village-diversity-1 마을들을 보고 지적했다. 강가·해안 마을 숲(아래 woodland 보정의 composer)이 짙은 풀 위에 낱 나무로 서서,
  숲 덩이가 아니라 듬성듬성한 과수원·네모 짙은 풀 판으로 읽혔다. 단 경계에서 짙은 풀이 곧게 잘렸고, 산골 숲도 띄엄띄엄했다.
- `author_beodeul_town` 의 모든 숲(둘레 숲·`woods: dense`·`terrain: highland` 산마루)은 설원과 같은 **이어진 수관 오토타일**
  (`BEODEUL_NATURE.forestCanopy`, `append-beodeul-forest-canopy.py`)로 덮는다. 정본은 `src/editor/tools/beodeulForest.ts`:
  - `shapeBeodeulCanopyMask` 는 칸을 다듬는다. 이웃 셋 이상이 숲인 칸과 오목한 ㄱ자 홈(첫 바퀴만, 붓은 끔)을 메우고,
    2×2 덩이에 못 드는 칸, 마을 16칸(설원 12칸)·붓 9칸 미만 덩이, 평균 두께가 minExtent 미만인 띠(단 사이 산울타리)를 지운다.
    덩이 크기 기준은 동·서·남 맵 끝에 걸친 덩이만 절반으로 봐 준다(북쪽 끝 작은 덩이는 맵 위에 뜬 조각으로 읽힌다).
  - 산골(highland) 마을은 그 전에 3칸 격자 값 잡음으로 숲 가장자리를 0~2칸 깎는다(작은 숲 덩이·숲속 빈터에 쓰면 숲이 너무 줄었다). 4칸 이하 닫힌 구멍은 메운다.
    다듬기 뒤 5칸 이상 곧게 남은 변(한 칸 계단은 같은 변으로 이어 본다)에는 5~8칸마다 너비 2~3·깊이 1~2칸(7칸 이상 변은 2칸) 홈을 판다. 10칸 미만 변의 홈은 가운데 근처에 둔다. 깎은 칸·홈은 다듬기의 「이웃 셋 메우기」가 다시 메우지 못한다 —
    메우게 두면 길 간격 끝까지 도로 차서 곧은 빈터 벽으로 돌아갔다(VQA r6~r8).
  - 숲 남쪽 끝 줄(2층) 칸의 동·서 이웃이 다른 단이면 그 칸을 뺀다(최대 3번) — 2층은 단 동서 끝 1px 선보다 먼저 그려져 수관이 선에 썰렸다.
  - 48칸 미만 덩이에는 홈을 파지 않고, 100칸 미만 덩이 중 속 칸(8이웃이 모두 숲) 비율이 15% 미만인 뼈대 덩이는 지운다 — 2~3줄 가지가 얽힌 덩이는 수관이 끊긴 낱 나무 조각으로 읽혔다.
  - 수관은 같은 높이(relief `lv`) 칸끼리만 잇는다. 단 경계를 가로질러 이으면 단마다 들림이 달라 수관이 가로로 썰려 보인다.
    예전 「단 동서 끝 덮개」(단 끝 1px 선을 숲으로 가리기)는 이 썰림을 만들어 없앴다.
  - `planBeodeulCanopy` 는 이웃 비트·P×P 위상으로 수관 칸을 고른다. 숲 남쪽 바로 아래 칸에는 숲 그늘(이끼 치마)을 깐다.
  - `writeBeodeulCanopy` 는 nature 칸을 대상 칩셋으로 옮긴다.
- 맵 밖은 동·서·남으로만 숲이다. 북쪽 맵 밖을 숲으로 보면 맨 윗줄에 덩이 아래 반쪽(뒤집힌 듯한 꼭대기, 줄기만 남은 줄)이 그려졌다.
- 남쪽도 숲인 수관 칸은 **3층**, 숲 남쪽 끝 줄은 2층이다. 2층은 relief 의 동서 끝 1px 선(over 띠)보다 먼저 그려져 그 선이 숲을 세로로 갈랐다.
  남쪽이 숲인 칸 앞에는 인물이 설 수 없어 3층 상위여도 머리를 가리지 않는다.
- 숲은 길에서 2~4칸 띄운다. 거리는 값 잡음(숲속 빈터·산골 3칸 격자, 그 밖 4칸 격자)으로 물결친다. 늘 2칸이면 곧은 길 옆 숲이 자로 그은 벽이 된다.
- 침엽·혼효 마을은 숲 덩이 남·동·서 바로 바깥에 그 마을 나무(전나무·측백)를 띄엄띄엄 세운다. 낱 나무는 자기 칸과 좌우 한 칸이 모두 같은 높이일 때만 선다(단 선에 썰린 나무 방지). **남은 것:** 수관 오토타일은 leaf(활엽+전나무 약 30%)·snow 두 벌뿐이라
  `forestType: conifer` 숲 덩이 속은 여전히 활엽이 많다. 침엽 수관 한 벌을 굽는 일은 새 그림이라 3/4 관문(object-gate)을 거쳐야 한다.
- 붓 경로: `place_props` 를 버들항 맵에서 material 나무·숲·활엽수·침엽수, density dense·impassable 로 부르면 `plantBeodeulCanopyArea` 가 같은 수관으로 area 안 둥근 덩이를 깐다.
  dense 는 각도 물결 타원, impassable 은 더 꽉 찬 물결 타원이고(초타원은 area 상자에 잘려 상자로 읽혔다), 길·집·물·2~4층에 무엇이 있는 칸은 건너뛴다. 예전에는 「count 가 필요」로 실패했다.
- `author_wild_route` 도로 숲 벽·이야기 산책·공동마당은 아래 composer 그대로다(이번 변경 밖).
- 수관 그림 자체의 성질: 덩이 속 수관 사이 어두운 그늘과 가장자리 수관 사이 작은 검은 틈은 원본 수관 칸 그림이다(배치 결함 아님). 칸별 지표로 골라내려 했으나 구별이 안 됐다.
- 프로브: `bun scripts/qa/beodeul-village-forest-probe.mts --out <dir>` 는 village-diversity 8건 인자로 LLM 없이 다시 짓는다. 비교 그림 http://mdc-server:18301/village-forest-1.html

### woodland 보정 (2026-10-20)

- 붓으로 까는 버들항 숲은 나무 composer(`src/project/defaults/treeComposer.ts` `composeTreesInMask`, #3058 jp 숲 r4 와 같은 규칙)로 짠다:
  도로 숲 벽 `plantBeodeulForestWall`(author_wild_route·이야기 산책), 강가·해안 마을 숲 덩이(`buildBeodeulVillage` leaf). 원본 줄기 나무 4종만 쓰고(`src/assets/beodeulForestComposer.json`, 빌더 `scripts/content/build-beodeul-forest-composer.py`)
  칸마다 앞 나무부터 4·3·2층에 쌓는다. 예전 3칸 격자 3×3 수관(반복·풀밭 틈·떠 있는 수관)과 leaf 수관 오토타일(칸 경계로 곧게 잘린 숲 가장자리)을 대신한다. 설원 수관은 그대로.
- **숲 벽은 수관 오토타일 (2026-10-24)**: `plantBeodeulForestWall`(author_wild_route·이야기 산책·폴른 스타 속삭이는 숲)은 위 composer 가 아니라 마을 숲과 같은 `shapeBeodeulCanopyMask` → `planBeodeulCanopy`(leaf) → `writeBeodeulCanopy`(#3259, 마을 기준 minComponent 16·minExtent 4·minInterior 0.15·block 2)로 칠한다. 후보 칸 = `reserved`(길 반경 1·출구 반경 2·이벤트 반경 1·공터) 밖의 빈 민무늬 풀. 시그니처의 rng·stamp·forestType·family 는 호출부 호환용으로 남아 쓰이지 않는다.
- **폴른 스타 숲 여섯 맵 (2026-10-24 r2)**: 숲은 왕도 **북쪽**이다(성문은 광장 북쪽). `src/project/flagship/fallen/forestMaps.ts`(잇기·표지·보상) + `forestSpecs.ts`(땅 모양) + `woodland.ts`(칠하기). 어귀(남쪽 성문에서 들어와 갈림목) → 북서 가시덤불 샛길(서쪽 곁길 끝 상자) / 북동 옛 수로(굽은 개울·돌다리, 동쪽 곁길 → 사냥꾼 쉼터) → 둘 다 북쪽 별지기 사당 터(조우 없음·회복 세이브 `place_savepoint heal`·공물 상자) → 북쪽 깊은 숲(원래 숲 맵, 30×36, 추락지 `DEEP_KEEP` 바닥·장식은 그대로). 맵은 30×40·40×30 안팎. r1 의 두 칸 꺾은선 + 수관 오토타일은 「미로 같다」고 반려됐다 — r2 는 사용자가 비교 페이지(forest-autotiles)에서 고른 **B1 woodland 활엽 composer**(`composeBeodeulForest broadleaf`, #3122)로 나무를 세운다. `woodland.ts`: 길은 Catmull-Rom 곡선·폭 2~4칸 물결, 숲 덩이 가장자리는 잡음만큼 들쭉날쭉 물러나고(길섶 0.8~2칸), 빈터 = 잡음 타원, 나무 섬, 개울은 운하 물 칸 + beodeul_nature 풀 둑(던전 숲과 같은 bankGrass 표), 나무 사이 한 칸 틈 끝 2×2 주머니(`nooks`)에 숨은 물건(투명 조사 이벤트 + 버섯 한 포기 표시). 모랫길은 `fill_region` 정의를 바로 부른다(실행기를 거치면 맵 한 장 40초 → 1초). 가장자리 줄은 문 두 칸만 트인다. 짐승·조우는 구역 트룹(#3335 `FS_AREA_ENCOUNTERS` 와 같은 id)을 먼저 쓴다. 미리보기: `scripts/content/fallen-woodland-preview.mts`(데모 없이 다섯 장, 통행 격자). 재로드 검증: `scripts/content/fallen-forest-verify.mts`. 칠하기 방식 비교: `scripts/content/forest-autotile-compare.mts`.
- **폴른 스타 마을은 스냅숏으로 고정 (2026-10-29)**: 왕도 아스텔 `fs_hub`·새벽샘 `fs2_dawnwell_before`·서리나루 `fs2_frostford` 는 chrono-bell 빌드 동안 `author_beodeul_town` 대신 `src/project/flagship/fallen/frozenTowns.json`(약 350KB, #3900 직전 48d969d423 의 생성기 출력 — 맵·반환 data·beodeul_city 꼬리 덧붙임 칸·맵 나무)을 깐다(`frozenTowns.ts` `withFrozenTowns`). #3900 의 마을 나무 덩이·덤불 변경이 같은 시드에서 다른 배치를 내 2막 고정 좌표(HUB_ARRIVE (52,25) 등)가 덤불에 묻혀 굽기가 깨졌기 때문이다. 기록에 없는 id 는 생성기를 그대로 부르고, 같은 id 인데 인자가 다르면 멈춘다. 번들 칩셋 칸 수가 늘면 덧붙인 칸 번호를 지금 꼬리로 옮긴다. 2막 `hubNight` 첫 줄 `assertTownAnchors` 가 고정 좌표 통행을 확인해 분명한 문구로 멈춘다. 의도적 갱신만: `scripts/content/fallen/snapshot-towns.mts --out … [--ids …] [--merge] [--maps-out …]`(어느 체크아웃에서나 돈다 — 옛 커밋 워크트리에서 그 파일을 절대경로로 부른다). 생성기를 고쳐도 데모는 안 바뀌므로, 데모에 개선을 들이려면 다시 뽑고 2막 좌표를 함께 옮긴다.
- composer 는 hold 칸 밖을 쓰지 않는다 — 같은 bd-tree 칸 번호로 따로 찍은 낱 나무·덤불을 지우던 함정(그림자만 남음)을 막는다. 마을에서는 composer 나무도 nature 밑동 그림자를 받는다.
- `bdg-woodland-fence-*` 는 원본 밭 울타리 칸 화소 복사로 바뀌었고 남동·북서·북동 모서리와 동쪽 세로가 늘었다(643~649, `scripts/content/build-beodeul-woodland-fence.py`). 공동마당 보정은 남서/남동 모서리와 서/동변을 따로 쓴다.
- r2(같은 날): 접지 — #3058 r6 `TreeComposerGround` 를 버들항 원본 숲 그늘 색(α65/α115 두 단)으로 채운다(`scripts/content/build-beodeul-forest-ground.py`, 공용 기초 칩셋 `bdg-forest-ground-*` 192칸 → 런타임 이식). 숲 종류 `forestType`(broadleaf·conifer·mixed)을 `author_wild_route`·`author_beodeul_town` 에 더했다. 침엽은 원본 해안 절벽길 전나무·도시 숲 측백 칸 그대로(새 그림 없음). 입구 `src/editor/tools/beodeulForest.ts` `composeBeodeulForest`. treeComposer.ts 는 #3058 2c72aeed32 와 같고 `composeTreesInMask` 의 `write` 인자만 더했다(#3058 에 넘길 것). 감사 렌더 숲 종류는 `BW_TYPES=broadleaf,conifer,mixed`.
- r3(2026-10-21, 독립 검수 1차 FAIL 6 대응): 밑동을 composer 격자 대신 `planBeodeulForest`(`beodeulForest.ts`)가 해시 순으로 고르고 `composeTreesPlaced`(treeComposer.ts 에 덧붙인 입구 — 밑동 목록·그늘 덮개를 받는다, #3058 에 넘길 것)로 쌓는다. 맵 밖으로 보이는 칸이 나가는 나무·칸당 층 수를 넘는 겹침은 심지 않는다. 숲 속 바닥은 그늘 덩이. 그늘 칸은 단색 덩이+낱점으로 다시 그렸다. **그늘 칸 71장은 새 그림이라 18323 사람 허용 대기**(`beodeul-forest-ground-r3`), 빌더는 허용 전 `--draft` 로만 굽는다. 공동마당 숲도 composer, 침엽·혼효 마을은 낱 나무도 침엽 계열·숲 덩이 크게.
- r4(2026-10-21, 사용자 승인 B): 숲 덩이 한 톤 — 가장자리(깊이 ≤1)만 밝은 연두 나무, 속은 원본 짙은 초록 T3·덤불, 큰 4×5 와 작은 나무 섞기. 숲 장면(도로 숲 벽) 바닥 잔디만 채도 ×0.84(`bdg-woodland-grass`). 2차 검수 N2(윗줄 측백 같은 높이)·N4(전나무 꼭대기가 줄기에 꽂힘) 수정.
- r5(같은 날, 사용자 정정): **나무 밑 땅 = 원본 「짙은 풀」 오토타일.** 원본 도시는 나무 밑을 짙은 결(원본 칸 11628) 둥근 디더 덩이로 칠했는데 칩셋에 가장자리가 없어 도로 도구가 11628 을 네모 판으로 깔았다.
  `ensureBeodeulDarkGrass`(`beodeulForest.ts`)가 대상 칩셋에 오토타일 그룹 `beodeul_dark_grass`(_woodland)를 단다 — 속은 원본 칸, 가장자리 46모양×바탕 2벌은 원본 화소 조합(beodeul_ground 651~742).
  코드가 그린 숲 바닥 그늘·둘레 땅 그늘 칸(r2~r4)은 모두 지웠다. `author_wild_route` 의 조우 풀숲은 `isDeclaredMonsterGame` 일 때만 깐다(일반 RPG 는 맵 전체 조우). 자세한 규칙 `tiledata/beodeul-ground/WOODLAND.md`.
- r9(같은 날, 사용자 위임 허용): 독립 Opus 적대 VQA 가 한 칸 폭 띠·외딴 칸을 1~3판 내리 불합격시켰다(끊긴 점 사슬·구슬·풀포기). **짙은 풀은 2×2 덩이에서만 보이고** 외딴 칸·한 칸 폭 띠는 바탕 잔디, 덩이는 한 칸 폭 이음매에서 물러난다. 4판 93/93 통과 → 18323 묶음 `beodeul-dark-grass-r9` 허용(감독, 사용자 위임) → 실제 굽기. 잔디 결의 글자 같은 반복 무늬는 원본 737 의 것이고 650 은 그 복사본이다(이번 변경이 만든 것 아님).
- 감사 렌더: `bun scripts/qa/beodeul-woodlands-audit.mts <dir> <tag>`(도로 숲 벽·공동마당·강가 마을·닫힌 울타리를 실제 도구로 짓고 renderMapPng, 높이 맵 pad 띠는 잘라 낸다 — 게임 화면 밖이다. 끝에 잘림 검사 `clip-check`).
- 남은 것: 공동마당 밝은 잔디 사각 패치(마당 설계), 강가 마을 예제(river-town)의 남쪽 숲 조각 반복, 도로 풀숲(조우 칸)의 네모 판 — 풀숲 가장자리를 깎으면 조우 로케이션 사각형과 보이는 풀숲이 어긋나므로 가장자리 그림(새 그림·관문)이 필요하다. 풀 군락 fringe 는 PIL 도형 그림이라 원본 결이 아니다 — 새 그림은 하네스·3/4 관문을 거쳐야 한다.
## 기와 복원 · stone 박공 벽/중앙 창 (2026-10-04 사용자 정정)

revision 16 기와 변경은 사용자 지적을 오해한 것이며 철회했다. 민가 5종/성당의 기와를 원본 픽셀로 복원했다. stone 지붕 아래 삼각형 벽의 일부 회벽 색만 덮던 보정 때문에 기존 목재 기둥/사각창이 남아 새 창과 겹쳤다. gable.py는 전체 박공 벽과 계단형 가장자리만 같은 돌 질감으로 채우고 원형창 하나를 중앙 (31,53)에 둔다. 원래 지붕/문/하단 벽/위치/통행/맵은 유지한다. 원본 기와 픽셀 대조, revision 15 대비 stone 박공 밖 픽셀 불변, 공용 참고문서와 새/기존 프로젝트, 실제 저장·재로드/화면은 verify-shots/beodeul-gable-fix.


## 물굽이 조밀한 마을 표본 (2026-10-04)

사용자가 제공한 구도 그림을 큰길/골목/공유 마당/물길로 나뉜 구역 관계로 옮겼다. 새 맵 `map_beodeul_river_town`(버들 물굽이 마을, 76×70)에 민가/회관/주막/대장간/교회 41동과 원본 아치 다리 3개를 배치한다. `scripts/content/lib/beodeul-river-town.mts::buildBeodeulRiverTown`은 물 예약, 원본 전체 건물, 길과 접근로, named 물 오토타일, 전체 다리, 숲/기물, 공용 기초/접점 그림자 순서로 만든다. 원본 기와와 이전 stone 박공 보정을 사용한다. 기존 맵은 바꾸지 않는다. 출입 이벤트/실내/NPC는 이 외장 표본에 포함하지 않는다.

공용 학습 정본 `tiledata/beodeul-ground/RIVER-TOWN.md`, `river-town-example.json`, 전체 네 층 배열/사용 키트/전체 source graft 규칙/실제 정상·갑판 누락 오류 그림을 `prepare-beodeul-river-town-references.mts`가 번들 `beodeulGroundReferences.json`에 넣는다. 기본 ground 참고문서 생성기도 fragment를 보존한다. 새/기존 city·ground 모두 같은 지침을 받는다. 저장은 `scripts/qa/beodeul-river-town-proof.mts`가 기존 맵 불변·41개 실제 문앞/6개 다리 둑의 저작된 길만 사용하는 canMove를 확인한 뒤 SQLite 저장 후 별도 프로세스 `scripts/qa/beodeul-river-town-reload.mts`에서 재로드해 새·기존 맵 전체 층/이벤트와 공용 참고문서를 대조한다(저장 캐시와 재로드 snapshot을 동시에 보유하지 않는다). 전용 player.html은 세 다리를 지나 회관·교회·공방과 우물 복귀를 확인한다. 근거 `verify-shots/beodeul-river-town/`.

## 색 역할 정리 · 따뜻한 황록 확정 (2026-10-05)

사용자는 집 옆에서 형태/뿌리/그림자를 고정한 색상만의 비교 중 warm(따뜻한 황록)을 선택했다. `tiledata/beodeul-ground/PALETTE-STANDARD.md`, `palette-standard/standard.json`은 나뭇잎의 전체 RGBA 치환표와 기존 밝은 잔디737/기와·목재/건물별 벽 역할을 묶는다. 일부 대표색은 실제 픽셀 분포의 표본이며 모든 그림을 세 색으로 줄이는 제한이 아니다. 기존 기와·윤곽·3/4 시점은 원본 기준이다. 현재는 확정 색과 조수 지침 등록이며 게임 아틀라스 자체를 바꾸는 단계는 아니다.

`prepare-beodeul-palette-standard.mjs`가 공용 source 전체/색 사전/정상·palette-scope-leak 실제 변조를 `beodeulGroundReferences.json`으로 배포한다. 기본 참고문서 재생성도 fragment를 보존한다. 새 city/ground와 기존 프로젝트 두 타일셋을 확인하며 정본 저장/별도 재로드 근거는 `verify-shots/beodeul-palette-standard/`. 맵/출입/시작점/통행은 유지한다. 후속 그림 보정은 tree body 영역만 정확한 사전으로 치환하고 공용 아틀라스와 생성 코드·조립/통행 검수·정본 저장을 함께 수행해야 한다.

## 황록 마을 50×50 · 실제 선택 색 적용 (2026-10-05)

`buildBeodeulVillage50` (`scripts/content/lib/beodeul-village50.mts`)는 별도 맵 `map_beodeul_village50`에 민가·회관·주막·대장간·교회 18동, 두 아치 다리, 우물 마당과 공유 흙마당을 저작한다. 기존 기와·윤곽·stone 박공을 그대로 조립한다. 포석 길은 교회 앞에서 굽어 남쪽 다리로 이어지고, 좁은 접근로가 실제 문 앞을 연결한다. 나무 수관은 일부 길 위로 드리울 수 있지만 밑동의 blockingCells는 길·문 앞 여유를 막지 않는다. 전체 나무·그림자가 지도 안에 들어올 때만 배치한다.

선택한 warm 나무를 공용 `beodeul_warm_trees` / `tex_beodeul_warm_trees` (16px·8열·328칸)로 배포했다. `build-beodeul-warm-trees.py`는 색 비교 시안과 정확히 같은 3종 본체 및 기존 숲 4종의 RGBA 치환표를 패킹한다. 알파·줄기·뿌리·숲 겹침·그림자·원본 잔디/건물 시트는 보존한다. `bundled.ts`·공통 기하·`defaultAssets.ts`가 새/기존 프로젝트에 등록하며 참고문서 owner는 `beodeul_city`다.

학습 정본 `tiledata/beodeul-ground/VILLAGE50.md`, `village50-example.json`, `warm-trees-catalog.json`; `prepare-beodeul-village50-references.mts`가 전체 네 층·사용 키트·모든 graft 통행/우선순위·정상/갑판 누락 오류 그림을 공용 city/ground 참고문서에 넣는다. 기본 참고문서 재생성도 fragment를 보존한다. 저장 시 참고문서만 병합하며 일반 ground ensure의 우선순위 갱신을 별도로 호출하지 않는다. 모든 기존 맵을 대조하고 18개 문 앞·네 다리 둑까지 저작된 길만 쓰는 canMove 경로를 확인한다. SQLite 저장·별도 재로드, 전용 player.html 도보 검수, 실제 그림 근거는 `verify-shots/beodeul-village50/`. 이 맵은 외장/길 표본이며 새 실내·전이 이벤트는 포함하지 않는다.

### 포석길 끊김 정정 (2026-10-05)

남쪽 포석길의 스케치가 (15,41)의 민가와 겹쳐 지워졌다. 기존 검사는 교회에서 북쪽 다리를 돌아 남쪽 다리로 갈 수 있어 통과했으며 남쪽 포석길 자체의 단절을 놓쳤다. `repairBeodeulVillage50Roads`는 교회 앞 (9,44)→남쪽 다리 서쪽 (22,37)을 y≥37의 건물 전체 영역을 피하는 실제 자유 지면 경로로 잇고, **포석만 사용하는 canMove**로 다시 확인한다. 실제 기존 맵 보정은 1층 지면만 변경하고 건물·나무·소품·그림자·이벤트를 대조한다. 흙/포석/다리 갑판은 같은 road union으로 N/E/S/W 마스크를 계산해 재료 접점의 잔디 틈도 제거한다. 공용 예제/전체 배열/정확한 수정 좌표와 재로드·실제 도보 근거를 함께 갱신한다 (`verify-shots/beodeul-village50-road-fix/`).

## RPG 시설과 생활 역할 (2026-10-05)

`src/assets/beodeulFacilitiesPlans.ts`의 32개 시설 조립안을 `beodeulFacilities.ts`가 `bd-facility-*` 구조물 키트로 합성한다. 여관/주막/장비점/약초·연금/예배당/길드/치안/회관/은행/마구간/나루/창고/생산/학자·특별한 민가를 포함한다. 기존 승인 건물을 전체 배열로 복사하고 작업 마당 소품을 조립하며 기와·벽·윤곽 픽셀을 재저작하지 않는다. 같은 원본 건물을 사용하는 역할이 있다. `createBeodeulCityTileset`와 `ensureBundledTilesets`의 기존 city 경로에 배선하여 새/기존 프로젝트 모두 키트를 받는다. 건물 보정 시트는 `translateTiles`로 기존 graft를 재사용하며 source 통행·우선순위를 유지한다. 반복 적용은 no-op이다.

공용 참고문서 owner는 city의 `beodeul-facilities`. 정본 `tiledata/beodeul-facilities/`와 준비기 `scripts/content/prepare-beodeul-facilities-references.mts`, 번들 `src/assets/beodeulFacilitiesReferences.json`, 정적 그림 `public/assets/beodeul-facilities/`다. 문서 17쪽에 32개 완전한 source 키트/입구/실제 통행표·네 층 표본·전체 마을 네 층·source 이식표를 제공한다. 그림은 실제 엔진 조립 8개 도안 판/마을/blocked-facility-entrance 변조를 담는다. 원본 그림을 새로 그린 시설이나 판매/회복/은행/의뢰 시스템으로 설명하지 않는다. 실내와 시설 기능은 별도 저작이다.

`dressBeodeulVillageFacilities`는 저장된 50×50의 기존 18동을 유지하고 약초사 집(3,6), 발명가 집(42,7), 술집(28,20), 항구 창고(14,30), 나루터 사무소(28,39)를 기물과 작업 마당으로 구분한다. 나루터 널판 3×3은 (25,46)에 놓아 물가 경계칸까지 실제로 덮는다. (28,47) 육지→(27,47)→(26,47) 잔교가 canMove로 이어져야 한다. 건물·나무·기존 소품/그림자/이벤트, 이전 네 맵과 기존 칸 통행을 대조한다. 모든 18개 문 앞/다리 둑, 남쪽 포석만의 연결, 다섯 시설/잔교 실제 player.html 도보와 SQLite API 저장·별도 프로세스 재로드 근거는 `verify-shots/beodeul-facilities/`에 남긴다.

## 서로 다른 건축 구조의 강변 마을 (2026-10-05 초안 기록 · 4종 반려)

소품 교체 32종에서 실제 몸체/지붕 6계열로 확장했다. `beodeul_forms`(tex_beodeul_forms, 16px/16열/544칸)는 가로 긴 민가·좁은 2층·ㄱ자 별채·현관/다락창 여관·낮은 작업장/굴뚝 대장간·하역 차양 창고를 보유한다. 원본 city/기존 보정 건물은 보존한다. `beodeul-architecture build|validate|review`의 forms.py가 조립/검사/검수 판을 담당한다.

공용 배선은 bundled.ts/geometry/defaultAssets/createBeodeulCityTileset/ensureBundledTilesets와 `beodeulForms.ts`다. source 본체6/그림자6/기초6 도장을 city에 translateTiles로 이식하며 새·기존 프로젝트 양쪽에서 참고문서 `beodeul-forms`를 갖는다. 그림자2층→본체3층→기초4층을 같은 원점에 놓고 각각의 벽 접점을 따른다. 기초/그림자의 통행 ★가 벽 X를 덮지 않는다. 길1층은 별도로 연결한다. 조수는 같은 실루엣3개를 나란히 놓지 않고 폭/높이/용마루/별채가 다른 몸체를 조합한다.

새 지도 `map_beodeul_forms_village`는 50×50/16동/아치 다리2개다. 이전 다섯 지도와 기존 사용 칸의 통행을 보존한다. 전체16개 문앞과 다리 둑까지 실제 canMove 도로 경로를 확인한다. 여관 입구(35,13)를 anvil로 막은 실제 변조는 true→false로 검출한다. 50×50 재현 `scripts/content/lib/beodeul-forms-village.mts`, 자료 준비 `prepare-beodeul-forms-references.mts`, 정본 API 저장·별도 프로세스 재로드·전용 player.html 화면 `verify-shots/beodeul-forms/`. 외장 저작이며 실내/거래/문 전이 이벤트를 추가한 것은 아니다.

## 던전 층: 받침 규칙 + `author_beodeul_dungeon` (2026-10-14, 사용자 스크린샷 · field-enemy fe1)

**증상:** 「필드에 몬스터가 돌아다니는 던전 층을 만들어 줘」(Argon medium, 48×38)가 25분 시간 초과로 끝났을 때 맵에 횃불·화로·통·상자·기둥이 검은 허공에 뜨고, 벽·바닥 조각이 잘려 서 있고, 상자 이벤트가 천장 칸에 놓였다. trace: `stamp_object` 112번(호출당 ≈4초) + `paint_tiles` 67번(≈3초) ≈ 도구 시간 11분, `run_lint` 0건.

**원인(모델 탓이 아니다):**
1. 참고문서 `bd-pick-doc-dungeon-guide` 의 공식 절차가 「키트를 `stamp_object` 로 한 개씩 절대 좌표로」였다. 던전 시공기가 없었다 — 좌표 계산 전부가 모델 몫.
2. `checkKitPlacement` 는 겹침·경계만 봤고 「이 칸 밑이 바닥인가」를 보지 않았다. 찍기가 항상 성공하니 같은 일을 계속 시킬 이유가 생겼고, 거절 → 재시도 루프가 아니라 **성공한 호출이 200번**이었다(장식이 목표라 끝이 없다).
3. 허공을 `paint_tiles` 로 다시 칠하면 이미 찍은 물체가 허공에 남는다. 시작 위치 무결성 때문에 작은 허공 사각형도 많이 칠했다.
4. `projectLint`·`check_reachability` 는 「바닥 위 물체」·「천장 칸 이벤트」를 안 봐서 0건으로 통과.

**수리:**
- `src/project/groundSupport.ts` — 던전 테마 키트(`ai.themes` 에 dungeon)만 대상. 규칙: 천장(허공) 위 금지 · 서는 물체의 맨 아랫줄이 벽이면 금지 · 벽걸이(`torch-wall|banner|niche|chains|sconce`)는 벽 칸에만 · 문·아치 바로 남쪽은 바닥 · 벽 앞면 바로 남쪽이 천장/빈 칸이면 거절. 훅 둘: `kitPlacementRules.checkKitPlacement`(stamp_object 가 어기면 칸·이유·가까운 올바른 자리 3곳을 돌려주고 거절), `projectLint.checkGroundSupport`(코드 `ground-support`, 칸 단위 error + 허공 향한 벽 warning, 천장 칸 이벤트 error — 커밋 게이트가 기준선 대비 새 오류만 막으므로 paint_tiles 가 물체 밑을 지우는 길도 막힌다).
- `src/editor/dungeonKit/beodeul/compose.ts`(옛 `src/editor/beodeulDungeon/`) + `src/editor/tools/dungeonTools.ts`(옛 beodeulDungeonTools.ts, 현재 도구 이름 `author_dungeon`, 옛 이름은 별칭) — 도구 `author_beodeul_dungeon({rooms:[{kind,w,h,from,dir}]})`. 방 목록 → 배치(통로 4칸·바닥 3줄 폭) → 바닥 마스크 → 천장 → 벽 앞면(바닥 북쪽 변 위 3줄만) → 마스크에서 장식 유도(방 종류별). 끝나면 위 받침 규칙으로 자기 결과를 검사하고, 입구에서 모든 방이 걸어 닿는지 BFS 로 본 뒤에만 맵을 만든다(어기면 맵 안 만들고 거부). 결과 `data.rooms[].spots` 가 이벤트·적·상자를 둘 수 있는 빈 바닥 칸이고 `stairsUp.front`/`stairsDown` 이 이동 지점이다. 빈 시작 맵이면 방 배치 크기로 넓혀 그 자리에 짓고 시작 위치를 입구로 옮긴다.
- 안내: 참고문서 던전 절(md + `src/assets/beodeulCityReferences.json` 베이크본), `intentDeclaration`·`sessionToolExposure`·`toolCapabilityIndex`·도구 설명이 던전 층은 이 도구 하나로 가라고 한다.
- 시험 케이스: `harness-data/space-craft/seed.json` 의 `dungeon-fe1`(원 요청 그대로)·`dungeon-stone`·`dungeon-crypt`.

**한계:** 구조는 일렬 방+통로 그래프다(ㄱ자·갈림길 방·물 구역 없음). 방 안 장식은 종류별 규칙형이라 같은 종류 방은 비슷하다. 이벤트(적·상자·이동)는 조수가 spots 에 직접 둔다. 필드 적 시스템 쪽 도구는 건드리지 않았다.

**실조수 재시험(2026-10-14, Argon medium, 같은 요청 「필드에 몬스터가 돌아다니는 던전 층을 만들어 줘」, `space-craft` 케이스 `dungeon-fe1`):**
수리 전(origin/main) 15분 하네스 한도에서 미완결(stamp_object 65·paint_tiles 5·upsert_troop 8 …), 수리 후 3분 11초·도구 호출 28번(author_beodeul_dungeon 1번)·받침 없는 물체 0·전부 도달·lint error 0. 정본 저장·재로드 sha256 일치(테스트 프로젝트 0376c4e4-a5d7-4702-88cf-b8cae5523ff0). 중간 시행에서 두 가지를 더 고쳤다 — (1) 의도 노트가 `space=interior` 라서 조수가 손 도트 실내 도구를 찾으며 7분을 읽기만 함 → 던전 선언이면 전용 노트, (2) 배치 품질 권고(빈 바닥 ≤30%)가 던전 큰 홀을 「빈 방」으로 보고 조수가 `clear_map` 을 불렀음(응답 없이 15분 멈춤 — 승인 대기로 보이며 별도 조사 필요) → 방마다 `composed-layout` 이름표(`dungeon-room`)를 달아 권고에서 뺐다. 증거: `~/claude-viz/dungeon-place-fix.html`.

### 던전 시공기 2판 — 적대 시각 QA 뒤 한 번 고침 (2026-10-14 같은 날)

사용자: 「던전은 수리 후에도 문제가 있는듯」. 1판 출력(받침은 맞음)을 원 해상도 4분면으로 다시 본 결함과 원인:

| 결함 | 원인(코드) | 2판 |
|---|---|---|
| 바닥 가장자리가 검은 허공에 그대로 잘림(앞 턱·옆벽·벽 윗면 없음) — 방이 종이 오린 것처럼 보임 | 천장을 3×3 견본 키트 `bd-pick-aqueduct-sewer-ceiling` 의 가운데 칸(테두리 없는 허공) 하나로만 깔았다. 그 키트는 변형 렌더의 견본일 뿐 47 모양 오토타일이 아니다 | 천장 오토타일 `beodeul_dungeon_ceiling`(+결 2 `_b`) — 변형 던전 렌더와 **같은 함수**(`tiledata/beodeul-variants/_lib3/dlib.py::ceiling`, 벽 두께 띠 8px)로 자른 모양을 시트 꼬리 28,416~ 한 행에 굽고(`scripts/content/beodeul-dungeon/bake_dungeon_ceiling.py`, 실제로 나오는 22 모양 × 결 2 + 허공 결 2 = 46칸, 나머지 마스크는 가까운 모양으로 접음), 시공기가 방·통로 바깥 모든 칸을 이 그룹으로 깐다 |
| 방 사이 통로 위 벽 토막·높이 다른 벽이 이음 없이 만남 | 위와 같음(벽 윗면 띠가 없어 높이 차가 잘린 조각으로 보임) + 세로 통로 입구가 방 모서리 1칸 안쪽까지 허용돼 1칸 벽 토막이 섬 | 띠가 단차를 잇는다. 통로 입구 양옆에 벽 3칸(좁은 방 2칸) 이상, 세로 통로는 5칸 우선(앞면 3줄 위 천장 2줄), 벽 앞면 위에 천장이 한 줄도 없으면 내부 오류 `stranded-wall` |
| 가로 한 줄 사슬(99×28), 큰 홀 가운데가 빔, 같은 종류 방이 판박이 | 방향 후보가 N·W·E 뿐이고 들어온 문을 N 으로 잘못 기록(`opposite(N)=N`) — 허브 방에서 북쪽 갈래가 막혀 castle6 같은 목록은 `layout-failed`. 장식은 방 종류마다 고정 좌표 | N·S·W·E + 바운딩 상자가 4:3(또는 `width/height` 비)에 가까운 자리 점수, from 생략 시 직전 세 방 중에서 부모 고르기, 자리 없으면 다른 방에 붙이고 알림, 고리 통로 1~2개. 크기 ±1~2 흔들기·모서리 모따기·감방 칸막이(폭 3 감방) |
| 횃불 5칸 간격·기둥 쌍 대칭, 장식 드묾 | `(x - r.x) % 5 === 1` 같은 고정 간격, 문 앞 줄(lane)을 방 전체 띠로 비워 큰 홀 가운데가 빔 | 벽걸이는 최소 2·평균 gap 흔들기, 바닥 물건은 종류별 가중 무작위·구석 우선 모둠(같은 방 안만), 줄 비우기 대신 **물건을 놓을 때마다 입구·문 칸 BFS 로 길이 끊기면 되돌림**. 묘실은 뼈 낀 바닥, 감방 칸은 감방 바닥, 통로에 배수 창살 |
| 계단·아치가 벽 끝 마구리 칸·통로 바로 옆에 반쯤 걸림 | 계단 칸 고르기가 「벽 앞면이고 문 앞 줄이 아님」만 봤다 | 계단은 좌우 두 칸까지 같은 높이 벽(b=1·b=0)인 칸, 가운데 쪽. 벽걸이도 양옆이 같은 줄 벽인 칸만. 내려가는 계단은 여덟 이웃이 바닥인 안쪽 칸, 문에서 먼 칸 |
| 서사 앵커 없음 | — | `data.anchors`: boss(kind boss, 없으면 입구·보물 방 아닌 가장 깊은 방) · treasure(vault) · gate(보물 방(없으면 보스방)으로 드는 통로 가운데 칸 — 잠긴 문 이벤트 자리). `rooms` 생략 + `size`(small 4·medium 6·large 9) 또는 `width/height` 로 방 구성을 코드가 정한다 |

- 훑기(엔진 출력, 900판 크기만 + 400판 무작위 방 목록): 실패 0, 받침 없는 물체 0, 전부 도달(시공기 내부 검사). 쓰이는 천장 모양은 22개.
- 3/4 관문: 천장 칸은 그 칸을 화소 그대로 품은 **시공기 실제 출력 층 그림**(표본 `tiledata/beodeul-dungeon/gate-samples/*.json`, 결마다 한 장)으로 받는다. `object-gate review` 4/4 PASS — 판정 프로필 `ca6aaa9c55194dc5` 미보정이라 **임시 통과**. 표본 JSON 을 다시 만들면 영수증도 다시 받는다.
- 굽기 순서: `bake_picks.py` → `bake_farm.py` → (끝에서 자동) `bake_dungeon_ceiling.py`. 덧붙이기 전용, 앞 칸 그림·표는 그대로(검증: 옛 시트와 새 시트 앞 3552px 차이 없음).
- 기존 사본: `ensureBeodeulCityTileset` 이 꼬리를 28,544 까지 늘리고 두 오토타일과 칸 묶음 `beodeul:dungeon_ceiling` 을 더한다. 그 자리(28,416~)에 이식 칸(`tileGrafts`)이 있는 사본은 농장 끝까지만 받고, 시공기는 테두리 없는 허공으로 물러서며 경고를 낸다.
- 실조수(2026-10-14, Google gemini-4-argon medium, `space-craft` 케이스 `dungeon-fe1`): 3분 30초·호출 33·`author_beodeul_dungeon` 1번(방 6개, 55×42)·전부 도달·lint error 0, 조수가 놓은 이벤트 7개 모두 걷는 바닥·위층 빈 칸. 정본 저장·재로드 sha256 일치(테스트 프로젝트 eaf1557a-d401-4cfc-803f-c37dedbc908b, `afd73076…5b9414`). 새 케이스 `dungeon-plain`(「던전 하나 만들어줘」)은 Argon 요청 한도 초과(429)로 두 번 다 도구 호출 없이 끝나 **미검증**.
- 표본·렌더: `bun scripts/content/beodeul-dungeon-samples.mts <dir>` → `python3 scripts/content/render-beodeul-dungeon-samples.py <dir> [--marks] [--rim]`(--rim = 굽기 전 미리 보기).
- **남은 한계(정직):** 바닥은 여전히 2×2 무늬 한 종류(금·이끼 변형 칸이 없음 — 새 그림이 필요), 물·높이 차·계단식 구역 없음, 큰 홀 기둥은 반듯한 열주, 보스방 가운데는 싸울 자리로 비움, 칸막이 위 천장 띠는 가는 선으로 보임, 세로 통로가 4칸으로 밀리면 두 방 사이 벽이 한 줄 띠. 증거·전후 비교: `~/claude-viz/dungeon-qa.html`.



### 던전 시공기 3판 — 종류(`type`) 8가지 (2026-10-14, 사용자: 「던전 종류가 좀 다양해야 할 것 같다」)

2판까지는 지하묘지·성(`catacomb|castle`) 두 가지뿐이라 전부 회색 석벽 지하 묘지였다. 3판은 **배치 문법이 다른** 종류를 더했다 — 팔레트만 바꾼 것이 아니다. 도구 인자는 `type`(옛 `style` 은 별칭). 코드: `src/editor/beodeulDungeon/{profiles,grid,layouts,dress,errors}.ts` + `compose.ts`(조립), 도구 설명·낱말 표는 `beodeulDungeonTools.ts`·`intentDeclaration.ts`·`toolCapabilityIndex.ts`.

| type | 문법 | 한 줄 | 액체 |
|---|---|---|---|
| catacomb / castle | rooms | 방+통로 나무(옛 그대로, 출력 불변) | - |
| labyrinth | maze | 3칸 폭 통로 미로(깊이 우선+고리), 한가운데 3×2 보스 덩어리, 막다른 길 보물 | - |
| sewer | rooms | 수로 방(양옆 보행로+다리), 저수조(섬), 펌프실 | 물 |
| cave | blob | 타원 방+넓은 굽은 통로, 지하 호수·웅덩이, 석순·버섯·덩굴·보트, 맵을 내용 크기로 잘라냄. 벽가 석순은 `edgeClumps` 로 2~3개 덩이(석순·바위 기둥 섞고 줄 어긋나게, 덩이끼리 5칸) — 낱개를 벽가에 고르게 띄우면 「같은 석순 일렬 복붙」으로 읽혔다. 물가 계류 말뚝은 배 곁 하나만, 통나무는 안 놓는다 | 물 |
| temple | rooms | 현관→열주 신랑→제단 성소 + 곁방 좌우 대칭(shift 0), 무너진 구역·덩굴 | - |
| mine | rooms | 수평 주 갱도(판자 길) + 갈래 갱·채굴장(광석·광차·램프)·적재장, 갈색 흙 바닥 | - |
| volcano | blob | 용암 못·강, 재 바닥·흑요석 뾰족돌·열 구멍·대장간 방 | 용암 |

- **액체는 막힌 칸이다.** 마스크 `Grid.liquid` 는 열린 칸(천장 안 깔림)이지만 통행에서는 `water`(canMove 가 solid) · 용암(막힘 키트)이다. 길이 액체에 갈라지면 `bridgeComponents` 가 가장 짧은 액체 경로를 다리(1×1 통행 조각)로 바꿔 잇고, 못 잇는 조각은 `pruneUnreachable` 이 막는다. 벽 두께 규칙(`fixThickness`)과 연결이 서로를 깨뜨릴 수 있어 `settle` 이 고정점까지 돈다. 수로 방 양끝 두 칸은 보행로로 남긴다(물↔벽 `tileset-palette-boundary` 경고 방지).
- **받침 규칙(#2563) 유지·확장.** `groundSupport.ts`: 벽걸이 정규식에 `vines|hanging-chain`, 액체 위에 서도 되는 물체 `boat|dock|driftwood|fish-net|bridge|lily|raft` 만, 그 밖의 물체가 액체 칸 위에 있으면 `supportProblems`·`ground-support` lint 가 오류. 비던전 테마 키트(채굴 계곡)는 `put()` 이 자체 받침 검사.
- **방 종류가 늘었다**: channel cistern pump(하수도) · cavern lake grotto forge(동굴·화산) · nave(신전) · junction stope depot(광산·미궁). 그 종류에 없는 방 종류를 주면 경고하고 가까운 종류로 접는다. `rooms` 를 주지 않으면 종류별 계획기(`planSewer/planTemple/planMine`)가 구성한다. 미궁·동굴·화산은 방 목록을 무시하고(경고) 크기(`size`/`width×height`)만 쓴다.
- **종류 추정**: `inferDungeonType`(낱말: 광산·갱도→mine, 화산·용암→volcano, 하수도·수로→sewer, 미궁·미로→labyrinth, 신전·유적→temple, 동굴→cave, 성채→castle, 그 밖→catacomb). 「하수도 미로」는 sewer. 도구 설명·`intentDeclaration`·`toolCapabilityIndex` 에 같은 표. 얼음 요청은 cave 로 대신하고 `iceRequested` 로 알린다.
- **검증(엔진 출력)**: 8종 × 시드 3·7·12 = 24판 — 도구 ok, `check_reachability` 전부 도달(spots·계단·문 앞), `check_terrain_access`, `run_lint` error 0. 액체 칸을 목표로 주면 실제 `canMove` 가 0/6 거부(음성 시험). 종류 8 × 시드 40 × 크기 3 = 960판 훑기: 실패·가지치기 경고·계단/보스 누락 0, 방 목록 무작위 500판(rooms 문법) 전부 ok.
- **조수 대용 실경로(Claude Sonnet 5.5 high 역할극 — Argon 사용 불가)**: `scripts/oprn-tools.mjs` 로 find_tools → 도구 → place_field_enemy → check_reachability → run_lint 를 실제 실행기·저장·재로드까지. 「광산 던전 만들어 줘」→mine 76×43, 「화산 동굴」→volcano 82×61, 「하수도 미로」→sewer(조수가 고름) 62×67. 정본 저장·재로드: `scripts/oprn-store.mjs init/import-json/export-json` 로 SQLite 폴더에 저장 후 내보내 맵 JSON 일치 확인(A 프로젝트 a66a9f7b-ffed-4060-80b7-39353fe42021 sha256 0fca1e40…, B 14b909cd-b62b-443b-bc2c-6580e29cba29 7f49dc2c…, C ebbeaeec-c849-4e8c-ba76-8548466ac7ae 8c1413c5…). 실제 에디터 조수·Argon 경로는 **미검증**.
- **역할극에서 나온 마찰(미수정, 도구 쪽 별건)**: `place_field_enemy` 는 `required` 에 없는데 troopId 나 graphic 이 없으면 거절한다. 기본 부대(`troop_golem_guard`·박쥐 선두)는 필드용으로 거절돼 조수가 `upsert_troop` 으로 슬라임·오크 계열 부대를 만들어야 했다. 거절 메시지의 허용 목록이 잘린다. `run_lint` 상세는 `data.issues`.
- **없는 그림(MISSING, `profiles.ts`)** — 이번에 한 장도 새로 그리지 않았다(그래서 3/4 관문 해당 없음, 영수증 0). 목록: 광산 — 선로 타일(가로·세로·모서리·T), 갱목 지지대(벽 걸이 1×2·바닥 기둥 1×2), 광맥 벽 앞면 변형, 채굴장 벽 광석 장식. 화산 — 현무암·재 바닥 2×2 변형 3종, 현무암 벽 앞면 3h/2h, 용암 가장자리 식은 껍질 오토타일. 동굴 — 갈색 테두리 동굴 천장 오토타일(지금은 회색 석벽 띠), 종유석 천장 늘어짐. 얼음 동굴 — 전부(beodeul_city 에 없음). 선로·광차(`props.cart` RAIL/RAIL_END/CART)와 용암 가장자리(`edges.lava`)는 `dungeon-chipset` 하네스에 **후보만 있고 사람이 안 골랐다** — 고른 뒤 굽기는 별도 단계. 후속은 Opus tile-artist 몫.
- **남은 결함(정직)**: 광산은 석재 통로+주황 판자 길이라 선로·갱목이 없어 「광산」 느낌이 약하다. 화산은 용암이 가장자리 그림 없이 평평하고 벽은 성 벽돌, 바닥은 보랏빛 재색. 미궁은 바닥이 단조롭다. 동굴·화산에서 방 끝 코너에 천장 1칸 검은 점이 남는 곳이 있다(벽 앞면 양옆). 하수도 다리는 두꺼운 돌 띠로 보인다. 증거·점수: `~/claude-viz/dungeon-types.html`.


### 던전 시공기 4판 — 장르 × 칩셋 어댑터 (2026-10-15, 사용자: 「던전을 장르별로 — 포켓몬풍 / 일반 RPG / 그 밖」)

**구조(세 층, `src/editor/dungeonKit/`).**
1. **칩셋 몰라도 되는 층:** `types.ts`(종류·사양) · `grammar.ts`(종류별 배치 문법 표, `inferDungeonType`) · `mask.ts`(`buildMask` → 열린 칸·방 번호·액체·다리·문 앞 보호) · `layouts.ts`(`layoutRooms/layoutMaze(thin)/layoutBlob`). 어떤 그림을 쓰는지 모른다.
2. **어댑터(칩셋마다 하나):** `beodeul/`(compose·profiles·dress, 기존 그대로) · `monster/monsterAdapter.ts`(몬스터 키트: `monster_overworld`·`monster_dungeon` 의 기존 조각만 칠한다). 나머지 칩셋(고딕·조선·마법 학교·해적·선사·사막동양·그 밖)은 `capabilities.ts` 능력표에 **stub** 으로만 있고 **거절**한다.
3. **장르 프리셋(`genres.ts`):** `pokemon` = 짧은 던전(방 2~4, 야생 조우 구역 전체가 걸을 때 확률로 조우, 시선 3~4칸 트레이너 한두 명, 선택 보스, 깊은 방 구멍→입구 지름길, 보물 방·잠긴 문 없음) · `rpg` = 긴 던전(medium 이상, 방 여럿, 곁방 상자, 필드 적, 보물 방 앞 잠긴 문+열쇠 방, 보스). 프리셋은 배치 인자와 **채우기 계획**(`planPopulation` → `data.population`)을 정한다. 이벤트 자체는 조수가 기존 도구로 놓는다.

**라우팅(`route.ts`).** ① 기존 맵을 지으면 그 맵의 칩셋이 어댑터를 정한다 ② 새 맵이면 프로젝트 장르(`system.genre==="monster-collect"` → pokemon) 또는 이미 있는 맵들의 어댑터 다수결 ③ 요청의 `genre` 인자는 **배치 프리셋만** 바꾸고 그림체 계열은 바꾸지 않는다(칩셋 계열 지키기) ④ 어댑터가 그 종류를 못 지으면 `DungeonComposeError(type-unsupported-by-tileset)` + 가장 가까운 지원 종류를 권한다. 조용한 팔레트 바꿔치기는 없다.

| 어댑터 | 짓는 종류 | 못 짓는 종류(이유) |
|---|---|---|
| beodeul | catacomb castle labyrinth sewer cave temple mine volcano | ice(얼음 그림 없음) |
| monster | cave · cave:wet · volcano · ice · labyrinth · temple | catacomb castle sewer mine(지하묘지 벽·수로·선로 그림 없음) |
| stub 7곳 | 없음(거절) | 이미 있는 재료·모자란 그림을 거절 문구가 같이 알려 준다 |

**`build_monster_game` 은 이 길을 안 탄다.** 고정 템플릿·`markers.json` 앵커 맵이라 건드리면 autoplay 엔딩이 깨질 수 있다. 몬스터 어댑터는 자유 경로(`author_dungeon`)에서만 쓴다(`openwiki/monster-expedition.md` 「던전 어댑터」).

**4판의 고침(beodeul 만, 새 그림 0장).** 적대 시각 QA 결함 → 원인 → 수리:
- 동굴·광산·화산 바닥에서 2×2 무늬 반복이 격자로 보임 → `FloorSpec.mix`: 무늬 키트에서 칸마다 무작위 한 칸을 뽑는다(결·색은 그대로).
- 동굴 통로에 하수구 창살이 박힘(성 지하 규칙을 공유) → `dressCorridor` 가 동굴·화산 통로는 잔돌·불씨만.
- 광산에 선로·갱목이 없다 → 새 그림 없이 기존 조각으로: 판자 줄 위 광차(`cart-h`), 갱목 틀 대용 선반 조각(`rack`) 쌍, 램프, 세로 통로엔 통. **선로·갱목 그림은 여전히 없다.**
- 화산 바닥이 보랏빛 재색 한 장 + 모래색 얼룩 → 얼룩을 같은 계열 갈색(광산 땅 키트)으로, 용암 못 가장자리 계단식은 이웃 다수결 두 번으로 완화.
- 안 바뀐 것: 천장 회색 윤곽선(오토타일 그림), 벽 앞면(성 벽돌 / 회색 석재), 화산 벽. 그림이 필요하다.

**검증:** `bun scripts/content/dungeon-proof.mts <dir>` — 종류 × 어댑터 × 장르 × 시드를 `author_dungeon` 으로 실제 시공하고 `run_lint`·`check_reachability`·`check_terrain_access` 를 같이 돌려 PNG(원 해상도)와 `proof.json` 을 쓴다(2026-10-15: 42판, lint error 0, 전부 도달, check_terrain_access 전부 true). 기존 beodeul 24판 sha1 기준선: 안 건드린 5종은 전부 동일, 고친 동굴·광산·화산만 의도적으로 바뀜.

**조수 던전 시험 후 고친 것(2026-10-22, assistant-dungeons, 기준 시험 9건 Opus 적대 VQA 평균 4.5):**
- **죽은 계단** — 8맵 전부 계단이 장식뿐이었다. 이제 1층 바깥 계단은 `entrance` 를 줄 때만 그리고(`entryStair:"none"`), 마지막 층에는 내려가는 계단을 그리지 않는다(`exitStair:"none"`).
- **여러 층** — `floors`(1~5)·`direction`(down 지하 / up 탑). 층마다 맵을 짓고 계단 칸에 이동 이벤트(`ev_<map>_stair_next/back`, 걷는 계단 priority below, 문 same)를 직접 깐다. 도착은 상대 계단 앞 칸, 계단을 등진다(계단 계약 `stairContracts.json`). 탑은 1층 입구 = 나무 문, 위층 입구 = 바닥 내려가는 계단, 깊은 방 북벽 = 오르는 계단, 꼭대기 층 = 큰 홀 → 보스방 + 보물 방(`towerRooms`, 감방·묘실 없음). 조립기 `compose.ts` 의 `entryStair`/`exitStair`/`sideDoor`. **층 계단은 반드시 놓는다(2026-10-30):** 내려가는 계단은 장식이 끝난 뒤 깊은 방에 놓는데, 보스방이 옥좌·제단으로 차면 후보가 0이 되어 말없이 빠졌다(성 2층 시드 4·9·11 = `links: []`, 1층 `exitStair: null`). 이제 `holeSomewhere` 가 깊은 방 안쪽 → 둘레 조건 없는 칸 → 다른 방(깊은 순, 입구 방 끝)을 차례로 보고, 올라가는 계단(탑)도 깊은 방 북벽이 없으면 다른 방 북벽에서 찾는다. 그래도 없으면 경고를 남긴다. 프로브: `bun scripts/content/dungeon-floor-link-probe.mts castle,cave 40`.
- **빈 방** — `populate`(rpg 기본 켜짐): 계획 자리의 순찰 적(≤4), 상자 2(보물 방 먼저 — 같은 그림 3개부터 린트 경고), 마지막 층 보스(도망 불가)·보스 앞 방 회복 세이브, 그 아래층 층 수문장. `troops:{field,midBoss,boss}` 로 요청한 적을 넘긴다. 도구가 그림을 스스로 고르므로 `choosesOwnGraphic`(없으면 Pi 의 그림 선택 검사가 세 번 거부했다). `expand_jrpg_campaign_volume`·`author_jrpg_chapter` 는 자기 채우기가 있어 `populate:false` 로 부른다.
- **물에 잠긴 신전** — `flooded:true`: 큰 방(입구·보물 방 제외) 바닥 대부분을 물로, 굽이치는 3칸 둑길(긴 축 + 큰 방은 가로 축)을 남긴다(`mask.ts carveFlood`). 조수가 `fill_region` 으로 네모 웅덩이를 칠하던 것을 대신한다.
- **레버 퍼즐** — `puzzle:"lever"`: 보물 방(없으면 보스방) 통로 칸에 쇠창살(object1#5), 먼 곁방에 레버(object2#0), 스위치 `sw_<map>_lever`. 손 도트 실내 퍼즐 방(다른 화풍)을 따로 잇던 것을 대신한다.
- **작은 동굴** — `size:"small"` 동굴은 56×44 상자·방 3개(옛 64×49·방 4), 입구 굴은 네모가 아니라 잡음 타원. 기본 시드는 7 고정이 아니라 맵 id·이름·맵 수에서 뽑는다(시드를 안 준 던전이 전부 같았다).
- **흐르는 용암** — 화산은 용암 못끼리(없으면 가장 가까운 일반 방까지) 바닥을 따라가는 BFS 최단 길 위에 폭 1~2 용암 줄기를 판다(보스·보물·입구 방 제외, 좁은 목은 settle 이 다리). 용암 가장자리 그림은 여전히 없다.
- **소굴** — `lair:true`(버들항 cave): 호수·웅덩이 없이 마른 굴, 큰 방엔 천막(desert-oasis-tent), 모닥불 둘레 자루·궤짝·가죽 걸이, 벽가 통·뼈 무더기, 이끼 수정 대신(`dress.ts lairCamp`). 「고블린 굴」이 수정 동굴로 읽히던 것.
- **2026-10-23 2·3차(같은 요청 다시, Opus 적대 VQA):**
  - 채운 뒤 `data.population` 의 계획 후보(적·상자 7자리)를 지우고 `data.placed` 에 실제 수만 남긴다. 요약 끝에 「실제로 놓인 수 … 이 수와 좌표만 말한다」를 붙인다. 조수가 계획 자리 수를 「상자 7개」로 답했고, `lockedGate` 문장을 「열쇠로 여는 잠긴 문」으로 지어냈다(레버 퍼즐이 아니면 그 문장도 뺀다).
  - 생성 몬스터 필드 심볼(`generated-enemy-*`)은 헤드리스 렌더(`scripts/qa-game/render.mts`)에서도 그린다. 게임에서는 보였지만 측정 그림에서는 투명했다.
  - 홀 벽의 장식 아치(열린·쇠창살 둘 다)를 뺐다. 「어디로도 안 가는 문」으로 읽혔다.
  - 큰 방 기본 크기를 한 단 줄였다: 홀 13×8, 보스 13×9, 묘실 11×7, 감방 10×6, 입구 10×6, 탑 층 13×9.
  - 홀 가운데 줄에 화로 한 쌍과 잔해 무더기를 두고, 보스방 가운데에 의식 원(`temple-ruins-mosaic-medallion-5x5`)을 깐다.
  - 바닥 그림(의식 원처럼 1층에만 그린 키트) 칸은 `decal` 로 표시하고, 내려가는 계단 자리 후보에서 그 칸을 세 칸 사방으로 건드리는 자리를 뒤로 미룬다(그 자리뿐이면 그래도 놓는다). 지하묘지 2층에서 계단이 의식 원 한가운데에 박혔다(2026-10-28).
  - 방 크기는 내용에 맞춰 줄인다(2026-10-28 장부: 지하묘지 홀 63~68%·동굴 67% 빈 바닥). 방마다 놓는 기물 수는 거의 고정이라 큰 방은 맨바닥만 늘었다 — `layoutRooms.ts` 기본 크기를 한 단 더 줄였다(입구 9×5·홀 11×7·묘실 9×6·감옥 8×5·제단 10×7·보스 11×8·창고/보물 8×5, 바퀴살 가운데 방 12~13×8~9). 홀 11×7·보스 11×8 은 기둥 줄·제단 줄 분기(`r.w>=11`·`r.h>=7/8`)가 들어가는 최소다. 동굴(blob) 방 반지름 5~8→4~6, 호수 방 10×7→9×6. 재생 실측: 동굴 67→62%, 지하묘지는 맵이 더 조밀해졌으나 수치는 65~66%(넓은 통로 띠가 자에 그대로 잡힌다) — 수치보다 그림으로 본다.
  - 물에 잠긴 방은 벽 앞 한 줄만 마른 턱으로 남긴다.
  - 레버 퍼즐의 쇠창살은 통로 폭 전체를 막는다. 3칸 통로 가운데 한 칸만 막으면 옆으로 지나갔다. 창살 칸들은 이름 「쇠창살」 하나라 린트의 「같은 그림 조사물」에 걸리지 않는다. 레버는 그 방 북쪽 벽 앞 칸으로 옮기고, 「한 칸 레버가 정상」이라고 알린다. 조수가 「레버가 안 보인다」며 던전을 세 번 다시 짓고 실내 칩셋 레버를 찍었다.
  - `rebuild:true`: 이 도구가 지은 던전 맵(`mapRole: dungeon`)을 같은 mapId 에서 다시 짓는다. 거절되자 조수가 새 맵을 또 만들어 같은 이름 던전 두 장이 남았다.
  - 동굴의 닫힌 작은 벽 덩어리(넓이 30 이하)는 바닥으로 메운다(`fillWallIslands`). 「벽돌 기둥 위 검은 구멍」으로 그려졌다.
  - 용암 줄기는 잡음 비용 최단 길로 굽이친다.
  - 「던전」이라고 부른 지하 묘지·카타콤은 `author_dungeon` 이다. 고딕 납골당 방 여러 장을 `create_transfer_pair` 로 잇던 경로를 막았다(`intentDeclaration`·`gothicPlaceTools`·`toolCapabilityIndex`).
  - 남은 가장 큰 감점은 방 사이·바깥의 검은 허공(맵의 40~60%)이다. 허공을 채울 동굴 천장 바위 결 그림이 없고, 용암·물 가장자리 전이, 탑 전용 조각, 버들항 화풍 문·레버도 없다. 모두 사람 선택이 필요한 그림이라 코드로 메우지 않았다.
- **2026-10-23 assistant-dungeons-2(허공·출구·주제·판정 고정, 같은 9요청 다시, Sonnet 5.5 high 조수 대용):**
  - 「공간이 남으면 맵이 너무 큰 것」: 방+통로 문법은 통로 길이를 남북 4~5·동서 2~4로 줄이고 소금 16개 배치 중 허공 점수가 가장 낮은 판을 고른다(`layoutRooms.ts layoutDungeon`). 신전 계획도 한 단 작게(`grammar.ts planTemple`).
  - 덩이(동굴·화산·소굴)는 방마다 후보 160자리 중 덩이 바깥 상자가 가장 덜 커지는 자리를 고르고, 소금 16판을 **잘라 낸 판의 허공 + 플레이어 카메라(20×15) 최악 창의 절반**으로 점수 매긴다(`layouts.ts blobVoidScore`). 방은 입구 굴 옆까지 내려올 수 있고(`yHi = entY + 2`), 입구 굴 북쪽 벽 세 줄은 목 세 칸만 남기고 지킨다(계단·출구 자리).
  - 허공을 칠할 바위 결 그림은 없다(확인한 것: `bd-pick-sea-cave-ceiling-cave` 3×3 비오토타일, `aqueduct-sewer-ceiling`, `mining-valley-ground-rock/cliff`는 바닥·절벽 결). 천장 오토타일이 곧 벽 윗면 채움이다. 그림 없는 천장 모양(약 101개)이 검은 칸(255)으로 접혀 「벽 속 검은 네모 구멍」이 되던 것은 가장 가까운 그려진 모양으로 바꾼다(`compose.ts ceilingTile`).
  - 앵커: 입구 방 계단 앞 기둥 한 쌍(방 문법), 동굴·화산 입구 굴의 야영 흔적(모닥불+자루·궤짝, `dress.ts entranceCamp`), 동굴 보스방 북벽 앞 뼈 더미 제단 / 소굴은 붉은 깃발 한 쌍 사이 약탈품 더미(우두머리 자리, `chief-seat`). 동굴 보스방 반지름 7×5(옛 8×6).
  - 출구: 1층 입구 계단은 늘 바깥 출구다. 요청이 온 맵(`sourceMapId`, 비우면 실행기가 보고 있던 맵으로 채움 — `fillsCurrentMapIdAs`)이 실제 맵이면 그 맵과 잇고, 비었거나 자기 자신이면 자리표시 이벤트 `ev_<map>_exit_placeholder`(「아직은 나갈 수 없다」)를 둔다. `link_world_entrance` 가 잇는 순간 자리표시는 지워진다(`dungeonLinkTools.linkEntranceInDraft`).
  - 바깥 문 자리(2026-10-28 jrpg 버들마을: 시작점에서 가장 가까운 칸이 밀밭 울타리 바로 아래라 갱구가 밭을 덮었다): 정본 하나 `dungeonLinkTools.pickDungeonGateSpot` 가 고른다 — author_dungeon 기본 출구(`attachDefaultExit`, 시작점과 가까운 순)와 조수 v2 자동 연결(`transferSpot.dungeonGateSpot`, 요청 쪽 가장자리 먼저)이 같이 쓴다. 걸어 닿는 칸만, 순서: ① 갱구(3×4) 자리가 모두 걸을 수 있는 바탕 땅(가장 흔한 바닥, 길·광장·물 아님)이고 완성된 집 보호 칸·이벤트 곁이 아니며(`caveMouthSpotClear`) 길 곁인 칸 ② 갱구 자리만 맞는 칸 ③ 맵 가장자리 길 끝 ④ 가장자리. 못 찾으면 옛 규칙. `caveMouth` 는 자리가 맞지 않으면 갱구를 찍지 않는다(밭 한가운데 굴, 또는 집 보호 칸을 덮어 던전 짓기 전체가 커밋에서 거절되던 것).
  - 문 앞 갱구가 시작 주머니를 막지 않는다(2026-10-29 야외 vm1 flash: 시작점 북쪽 3×4 갱구가 유일한 길을 덮어 시작 칸이 갇혔고, 이어 붙이기가 실패해도 갱구는 남았다): `caveMouthSpotClear` 는 갱구 자리를 막았을 때 플레이어 시작점에서 닿는 칸이 하나라도 줄면 거절한다(`mouthCutsWalk`). `linkEntranceInDraft` 는 갱구를 찍기 전 맵을 떠 두고, 잇기가 실패하면 되돌린다.
  - 갱구를 세운 출입구는 그 문 앞 칸 그대로 잇는다(2026-11-13 명세 은행 jrpg-w2, 겉모습 «둘레 숲 벽» 포구): `linkEntranceInDraft` 가 갱구를 찍은 뒤 연결 도구에 `exact` 없이 넘겨, 문 앞 착지가 주머니 칸이면 출입구만 두어 칸 옆 맨땅으로 옮겨지고 갱구는 문 없는 그림으로 남았다(끝맺음 관문 «굴 입구 그림이 없다» · 그 갱구 문에 «들어갈 수 없는 입구» 가 붙음). 지금은 `exact` 로 잇고, 그 칸 그대로 못 이으면 **갱구를 걷고** 예전처럼 가까운 칸으로 잇는다 — 맨땅 출입구는 끝맺음 `dressBareCaveGates` 가 닿는 자리에 갱구를 세우고 출입구를 그 문으로 옮긴다.
  - 물 위 다리 조각·상자 자리·동굴 구역 목적(2026-10-29 야외 vm2 flash 동굴: 물 한가운데 나무 문짝, 물길 옆에 뜬 상자, 넓은 빈 바닥):
    물을 건너지 않는 다리 칸(양옆·위아래가 물이 아니고, 다른 다리 칸과 이어진 채 물에 닿지도 않는 칸)은 지운다(`compose.ts`). 다리 그림이 물 한복판의 판자 한 장으로 읽혔다.
    방마다 `chestSpots`(북쪽이 벽인 칸, 동·서·남이 같은 방 바닥, 1칸 안에 물·다리 없음, 3칸 간격, 최대 4)를 계산해 상자는 이 자리를 먼저 쓴다(`genres.ts planPopulation`, `dungeonTools.routeExtra`, v2 `topUp` 깊은 상자).
    동굴(`dressCave` 뒤 `cavePurpose`): 넓이 120 넘는 동굴·굴·보스방에 5×5 빈 자리마다 목적 한 덩이 — 괴물 둥지(기둥+뼈 더미+해골+뼈), 호수 방 탐험가 야영(모닥불·자루·궤짝·짚 침대), 보스방·둥지 두 개 뒤는 낙석(큰 바위 하나·석순·잔돌 삼각형 — 2026-10-29 기둥 둘을 같은 줄에 세우던 것을 바꿈). 장면끼리 8칸, 창 둘레 한 칸은 비어 있어야 한다. 종류마다 맵당 2개까지(같은 덩이 반복 방지). 소굴(`lair`)과 입구 방은 건너뛴다.
    호수 방 배는 맨 물가에 계류 말뚝을 같이 세울 수 있을 때만 남긴다(못 세우면 배를 되돌린다) — 말뚝 없는 배가 물 위의 나무 문짝으로 읽혔다.
    동굴 통로 굴착 반지름 1.6+0.9·잡음 → 1.3+0.6·잡음(`layouts.ts`) — 넓은 통로 띠가 빈 바닥으로 읽혔다. 6종류×2크기×씨앗 6 = 72판 모두 짓기 성공.
  - 탑: 층마다 둥근(`shape:"round"`, 모서리 깎기 k=min(w,h)/3) 좁은 방 2~3개, 1층 입구는 북벽이 평평한 반원(`apse`) 방, 내려가는 구멍은 벽 옆 칸. 
  - 물·용암: 잠긴 방은 겹친 둥근 덩이(메타볼, 안쪽 넓이의 7할)로 채운다. 먼저 벽까지 물을 채워 보고, 방의 문턱들이 한 마른 덩이에 남으면 받는다(문 없는 마른 주머니는 물로 채움). 갈리면 벽가 길 1칸·2칸으로 물러난다 — 다리 칸이 물속 가짜 계단으로 읽혔고(dg2-r7 M3), 늘 두른 마른 회랑은 「가운데 장식 못」이었다(M6) — 이 단계 바닥 마스크는 벽 앞면 3줄을 품으므로 그 아래부터 잰다(못이 북벽에 붙어 곧은 윗변이 「돌 테 수조」였다). 잠긴 신전은 본당 19×16·예배실 12×12, 용암 못은 흔들림 ≤0.15 타원, 화산의 작은 웅덩이는 없앴다(가장자리 그림이 없어 네모 도장으로 읽혔다). 줄기는 새 용암 8칸 이상일 때만, 먼 방 먼저. 물 그림은 돌 둑 운하 오토타일(`beodeul_canal_lake_47`) 하나뿐이라 자연 물가는 그림이 필요하다.
  - 주제 보스: `dungeonThemeTroops.ts` 가 이름 낱말·소굴·잠김·탑·종류로 주제(고블린·언데드·탑·화산·물·신전·동굴…)를 정하고 기본 DB 적 그림을 빌려 `troop_dg_<주제>_<역할>` 을 만든다(능력치는 원래 고르던 그룹 세기에 비례). 모든 보스가 붉은 드래곤이던 것.
  - 상자: 보물 방 하나 + 보스로 가는 길 위 방 하나(조상 방 사슬). 두 상자가 모두 보스방 뒤에 있던 것.
  - 결과(Opus 새 판정, 고정 지침): 옛 판 4.5~5.5 → 8요청 모두 7.0·major 0(얼음 동굴은 그림 없음 → 조수가 칩셋 변경을 묻는 것이 정답). 최악 화면 허공 72~97% → 25~49%. 남은 minor 는 그림 한정(용암 가장자리·자연 물가·레버/쇠창살)과 출구 「연결 대기」.
  - 측정: `scripts/qa/dungeons/space.mts`(깊은 허공·맨바닥·가장 큰 빈 직사각형·플레이어 카메라 최악 창), `space-run.mts <run-dir...>` 이 run 폴더마다 `space.json` 을 쓴다. 판정 지침은 고정 문서 `harness-data/space-craft/dungeon-vqa-brief.md`(major 목록 M1~M10을 매 판 같게, 출구 없음 = blocker, 자리표시 출구 = minor).
- 증명: `bun scripts/qa/dungeons/proof.mts <dir>`(레지스트리 경로라 중첩 도구까지 돈다), 걷기 영상 경로 `scripts/qa/dungeons/walk-route.mts` + `scripts/qa/runtime/dungeon-walk.scenario.mjs`.

**없는 그림(다음 타일 작업자 몫, `capabilities.ts` `missingArt` 가 정본):**
- beodeul: 선로 타일(가로·세로·모서리·T) / 갱목 지지대(벽 걸이 1×2·바닥 기둥 1×2) / 광석 박힌 벽·바닥 / 현무암·재 바닥 변형 · 현무암 벽 앞면 3h/2h · 용암 식은 껍질 가장자리 / 갈색 테두리 동굴 천장 오토타일 / 얼음 동굴 일체.
- monster: catacomb·castle·sewer·mine 일체 / 마른 동굴 안 물·용암 조각 / 유적 신전 안쪽 칸막이 / 화산 제단·보스 연출 / 얼음 판 퍼즐 문.
- stub 칩셋: 고딕(지하 벽·석관·감방) · 조선(동굴 벽 앞면·천장·바닥) · 마법 학교(지하 감옥 오토타일) · 해적(동굴 천장·물웅덩이) · 선사(동굴 일체·용암) · 사막동양(지하 무덤 일체) · 그 밖(던전 조각 일체).

## 마당 바닥 오토타일 (2026-10-23, village-art)

- **오토타일 셋:** `beodeul_yard_cobble`(자갈) · `beodeul_yard_dirt`(다진 흙) · `beodeul_yard_flag`(판석).
  - 위치: 시트 줄 259, `BEODEUL_YARD_BASE` = 33152, 칸 33152~33222(던전 주제 꼬리 30,848~33,151 바로 뒤). 2026-10-24 main 의 던전 gap(29,568~)·주제(30,848~) 꼬리와 겹쳐 29,568 에서 옮겼다(이전 판의 마당 칸 번호는 main 에 나간 적이 없다).
  - 한 면은 21칸이다: 몸 8, 변 4, 모서리 4, 외딴 1, 안쪽 모서리 4. 자갈·판석은 변 칸이 둘씩 있다.
- **굽기:** 시트 순서 성벽(`bake_wall.py`) → 던전 gap(`bake_gap.py --from-store`) → 던전 주제(`bake_theme.py`) → 마당(`bake_yard.py`). `bake_theme.py` 가 끝에서 `bake_yard.py` 를 잇는다. 마당 꼬리는 두 행 33,152~33,407(마당 셋 71칸, 포도나무 줄 16칸 33,223~, 판석→흙 가장자리 129칸 33,239~), 시트 33,408칸.
- **이식 칸 이동:** 기존 사본의 이식 칸은 `relocateLocalTail` 이 새 번들 끝(`beodeulCitySheet.count`) 뒤로 민다. 증명: `scripts/qa/beodeul-graft-relocation-proof.mts`(옛 증명 28800→29696 은 마당이 29,568 이던 판의 기록이다).
  - 증명: `scripts/qa/beodeul-graft-relocation-proof.mts`. 기존 프로젝트 사본으로 이동 후 모든 맵이 화소까지 같음을 보였다.
- **배선:** `src/project/defaults/beodeulCity.ts` 의 `mergeShippedFarm(…, withYard)` · `mergeShippedKits(…, withYard)`.
  - 타일 묶음은 `beodeul:yard_*`, 견본 킷은 `bd-yard-*-sample` 이다.
- **쓰는 곳:** `dress_village_quarter` 의 temple-ruins(판석) · mining · vineyard(다진 흙) 마당. `author_beodeul_town({quarter})` 가 빌더 `yard` 옵션으로 마당 자리를 먼저 비운다(다른 마을은 옵션이 없어 그대로). 규칙은 `openwiki/editor-ai-tools.md` 「마을 종류 표」 절에 있다.
- **검수 증거:** `tiledata/beodeul-yard/_gate/`

## 이야기 기물 꼬리 bd-obj (2026-11-12) — 칸 34,944~34,998, 옛 상수도 꼬리 바로 뒤 (같은 꼬리의 34,999~ 는 아래 「기물 종류별 변형」)

게임들이 바랐는데 그림이 없던 물건 16종(조수 실행의 «없는 그림» 장부): 샘 2×2 · 동굴 입구 3×3 · 빛나는 파편 1×1 · 유적 입구 3×3 · 야영 천막 2×2 · 가축 우리 3×3 ·
늪 널빤지 길 넷(가로·세로·모퉁이 서→남·동쪽 끝, 1×1) · 곡괭이·채굴 도구 1×2 · 게시판 2×2 · 쪽지 1×1 · 봉인 제단 2×2 · 무너진 기둥 1×2 · 기록부 1×2.

- **그림 = 3/4 관문 미통과 — 오너 면제(fable-oneshot-2026-11-12).** Claude Fable 5.2 medium 한 방 그림(색은 버들항 시트에서 뽑은 팔레트)이고 관문 판정을 받지 않았다. 오너가 «다 맘에 들고 공용 번들에 반영» 으로 넣기로 했다(`openwiki/harnesses/object-gate.md` 「오너 면제」). 면제는 그림 화소 해시 + 종류에 묶인다 — `tiledata/beodeul-objects/pieces/<id>.png` 를 한 화소라도 바꾸면 굽기가 멈춘다. 스토어 출구는 막힌다.
- **정본**: `tiledata/beodeul-objects/pieces/*.png`(16장) · `spec.json`(id·관문 종류·크기·놓는 방식·막힌 칸·낱말·입구 부품·규칙) · `catalog.json`(굽기가 쓴다: 칸 번호·해시).
- **굽기**: `python3 scripts/content/beodeul-objects/bake.py [--dry]` — 그림마다 `object_gate.require_all(context="bundle")`(초안·임시 통과 길 없음), 시트 한 줄(128칸)을 덧붙이고 `beodeulCityTileset.json` 에 칸 표와 킷 `bd-obj-<id>` 를 쓴다. 멱등(다시 돌려도 같은 바이트). 칸 번호는 덧붙이기 전용 — 새 항목은 `spec.json` 끝에(순서 바꾸기·빼기는 굽기가 멈춘다). 꼬리 사슬: `bake_waterworks.py` 가 끝에서 이것을 다시 부른다.
- **칸 표**: 서 있는 기물(spec place prop·tall)은 막힌 칸 = 막힘·priority lower, 나머지 칸 = ★(priority upper, 사람 위·걸음). 바닥 그림(decal: 널빤지 길·쪽지)은 priority lower·걸음이고 **3층(upperTiles)** 에 놓인다 — ★ 아닌 맨 위 층이 통행을 정하므로 물 칸 위에 놓으면 그 칸을 걸을 수 있다(널빤지 길이 물을 건넌다). 놓기 도구의 발밑 검사는 이름에 «널다리» 가 든 킷을 면제한다.
- **킷**: `learnedFrom: "pack-preset"`(조수 `list_tileset_objects`·`stamp_tileset_object`, v2 `place_object`), `ai.tags` = 놓는 방식 + 「주제 소품」(빈 땅 채우기 `openGroundProps` 가 흩지 않는다 — 이름을 대야만 놓인다) + 갈래 + **게임이 바란 낱말들**. 동굴 입구·유적 입구는 `parts` 에 `entrance` (1,2) 와 `ai.access` (1,3) — v2 `buildingEntrances` 가 입구로 읽는다.
- **낱말 → 킷 (조수)**: v2 `draw_object({what})` → `generate_missing_object` 의 «이미 있는 기물» 검사(`existingMatches`)가 킷을 이른다 → `place_object`. 낱말 목록은 코드에 없다 — 킷 이름·태그가 답한다. 이 일로 그 검사를 고쳤다(`openwiki/editor-ai-tools.md` 「없는 기물 그리기」): 태그가 이름과 같으면 맞음(한 글자 «샘» 도), 맞는 정도 순(같은 이름 > 이름 전체 포함 > 끝 낱말만), 끝 낱말이 지형(«판자 길» 의 길)이어도 킷이 그 이름을 태그로 달았으면 그 킷을 이른다.
  «동굴 입구·던전 입구» 는 이 실행에서 던전을 아직 짓지 않았으면 v2 가 장소(`make_place`)로 돌려보낸다(설계) — 던전을 지은 뒤에는 이 킷을 이른다.
- **기존 사본**: `ensureBeodeulCityTileset` → `relocateLocalTail`(이식 꼬리를 128 뒤로) + `extendPickedParts`(칸 표) + `mergeShippedKits`(`bd-obj-` 는 번들 소유 접두사). 주제 2 꼬리를 못 받는 사본(프로젝트 없이 부른 경우)은 이 킷·참고문서도 받지 않는다. 참고문서는 `ensureBeodeulCityReferences`(칸이 있을 때만).
- **옛 저장본 검사**: `npx tsx scripts/content/check-bundle-save-compat.mts ~/z-project/assistant-fable-runs --limit 40` — 저장본 40개 중 열리던 38개 모두 통과(나머지 2개는 굽기 전에도 「folded project row … sha256」 으로 안 열린다).
  이 검사가 **공방 칸 번호 충돌**을 잡았다(저장본 r1-fantasy, 맵 한 칸이 나무 → 공방 그림): 시트가 128칸 자라 이식 꼬리가 밀리면, 떼어 둔 공방 칸의 옛 번호 자리에 다른 이식 칸이 앉고, 다시 붙일 때 «옛 번호 → 새 번호» 가 그 칸까지 바꿨다. `detachWorkshopTiles(tileset, project)` 가 떼는 동안 맵의 공방 칸을 보관 번호로 비켜 두게 고쳤다(`openwiki/harnesses/map-objects.md` 「번호 이주」).
- **참고문서**: 번들 `beodeulCityReferences.json` 용도 `beodeul-objects`(생성 `bun scripts/content/prepare-beodeul-objects-references.mts`, 출처 `tiledata/beodeul-objects/`, 그림 `public/assets/beodeul-object-references/`) — 킷 사전·실행 순서·16종을 모두 쓴 22×15 조립 예제의 네 층 배열(실제 놓기 도구 출력)·정상/오류 그림 4종(`wrong-layer`·`walk-blocked`·`entrance-blocked`·`kit-incomplete`, 실제로 변조해 검출)·검사 범위.
- **탐침(모델 없음)**: `bun scripts/content/beodeul-objects/probe.mts <저장된 프로젝트 폴더> <outDir> [맵 id]` — 새 프로젝트·기존 저장본 사본(정규화 → 저장 → 다시 열기, 맵 그림 지문 동일), 낱말마다 `list_tileset_objects`·v2 `draw_object` 가 무엇을 이르는지, v2 `place_object` 로 16종 놓기(막힌 칸이 선언과 같은지·입구 판독), 1배 합성 그림.
- **남은 것 / 하지 않은 것**: 널빤지 길 모퉁이·끝은 한 방향뿐이다. 마을 bbox 목록(`bboxVillageCatalog`)과 빈 땅 채우기에는 실리지 않는다(이름으로 부를 때만 놓인다). 동굴 입구는 들판 한가운데 서면 돌 움집처럼 보인다 — 절벽·숲 가장자리에 붙여야 한다. 그림에 바닥 그림자가 없다(버들항 나무·집은 있다). 이야기마다 다른 이름(«잠든 별», «수로 지도»)은 킷 낱말에 없으면 닿지 않는다.

## 기물 종류별 변형 bd-obj (2026-11-12) — 칸 34,999~35,113, 같은 종류·다른 그림 50종

오너(2026-11-12): «근데 보고있으면 모든 게임을 비슷하게 생성하니 동일 카테고리의 오브젝트들을 다양하게 생성하는 게 좀 필요할듯. 버들항부터 해봐».
재 보니(모델 없음, `scripts/content/beodeul-variety/measure.mts` — 저장된 조수 게임 11편): 마을·들 기물 46종류 가운데 우물·벤치·이정표·제단·모닥불·화로·계선주 등은 **그림이 한 장**이라 어느 게임에서나 같은 그림이었다(게임 사이 같은 그림 90%).
그래서 놓임이 많고 그림이 하나뿐인 20종류에 모양·재질이 다른 그림을 더했다. **건물·바닥 타일은 건드리지 않았다.**

| 원본 킷 | 변형 (`bd-obj-…`) |
|---|---|
| `bd-prop-well_roofed` 지붕 우물 2×2 | well-windlass(두레박 틀) · well-pump(손 펌프와 돌 물통) · well-spout(사자 물구멍 돌 수조) |
| `bd-prop-bench_wood` 나무 벤치 2×1 | bench-stone(돌) · bench-log(반쪽 통나무) · bench-trestle(널 벤치와 방석) |
| `bd-out-signpost` 이정표 1×2 | sign-hanging(걸이 간판 기둥) · sign-milestone(돌 이정표) · sign-cairn(돌무지와 깃대) |
| `bd-prop-crate_apple` 사과 상자 1×1 | crate-closed(닫힌 상자) · crate-basket(감자 바구니) · crate-sack(곡식 자루) |
| `bd-prop-fish_barrel` 생선 통 1×1 | barrel-closed(닫힌 통) · barrel-tub(물 함지) · barrel-amphora(받침 항아리) |
| `bd-pick-deep-forest-path-campfire` 모닥불 1×1 | fire-tripod(삼발이 솥) · fire-pit(돌 두른 화덕) · fire-spit(꼬치 굽는 불) |
| `bd-pick-riverside-mill-haystack` 짚가리 2×3 | hay-rack(건초 말림 걸대) · hay-loaf(사다리 걸친 네모 낟가리) |
| `bd-out-woodpile` 장작더미 2×1 | wood-block(모탕과 도끼) · wood-faggots(나뭇단 세 묶음) |
| `bd-prop-lamp_crook` 가로등 1×3 | lamp-lantern(기둥 위 네모 등) · lamp-cresset(쇠 화롯불 기둥) · lamp-stone(돌기둥 등) |
| `bd-prop-veg_cart` 채소 수레 2×2 | cart-barrow(외바퀴 수레) · cart-barrels(통 실은 수레) · cart-hay(건초 수레) |
| `bd-pick-castle-catacombs-altar-stone` 돌 제단 2×2 | altar-moss(이끼 낀 자연석) · altar-dark(촛불 놓인 검은 돌) · altar-wood(나무 제사상) |
| `bd-pick-aqueduct-sewer-brazier` 화로 1×1 | brazier-basket(세 발 쇠 불바구니) · brazier-bowl(돌 받침 불 대접) · brazier-pot(질화로) |
| `bd-prop-mooring_bollard` 계선주 1×1 | bollard-post(밧줄 감은 나무 말뚝) · bollard-stone(쇠고리 돌 말뚝) |
| `bd-prop-laundry_rack` 빨래 건조대 2×2 | laundry-horse(접이식 빨래 걸이) · laundry-tub(빨래 함지와 빨래판) · laundry-quilt(이불 넌 장대) |
| `bd-prop-door_pots` 문가 화분 1×1 | pots-halfbarrel(반 통 화분) · pots-urn(담쟁이 돌 항아리) |
| `bd-prop-flowerbox_long` 긴 꽃상자 2×1 | box-trough(돌 구유 화분) · box-wattle(욋가지 채소 화단) |
| `bd-prop-flowerbed` 꽃밭 2×1 | bed-rocks(돌 두른 꽃밭) · bed-herbs(허브 이랑) |
| `bd-pick-wheat-roman-road-scarecrow` 허수아비 1×2 | scare-sack(자루 머리) · scare-pot(솥 쓴 막대) |
| `bd-prop-sandwich_board` 입간판 1×1 | board-easel(이젤 간판) · board-crate(상자에 기댄 석판) |
| `bd-prop-goods_pile` 짐 더미 2×2 | pile-amphorae(항아리 받침대와 자루) |

- **그림 = 3/4 관문 미통과 — 오너 면제(fable-variety-beodeul-2026-11-12).** Claude Fable 5.2 medium 한 방(그림마다 호출 하나, 주인공 24×32 와 원본 조각을 참고 그림으로, 호출 57 · $4.75 / 상한 $15).
  색은 버들항 기물 178킷이 이미 쓰는 748색에 코드로 붙였다(OKLab 최근접). 55장을 그려 **1배에서 그 종류로 안 읽히는 5장을 뺐다**(well-timber · crate-stack · wood-sawhorse · bollard-cleat · pile-tarp).
  깨져 돌아온 2장(altar-wood 답 못 읽음 · crate-stack 위 잘림)만 결함을 적어 한 번 더 불렀다. 코드로 손댄 그림 2장: hay-rack 의 걸대 끝 · hay-loaf 의 쇠스랑을 2화소 내렸다(원본 짚가리가 비운 윗줄 칸에 삐져나오지 않게).
  오너 말씀(상시): «구워도 되고 앞으로는 전부 오너 면제다 (FABLE 5.2 는 한번에 다 잘만든다)» — 면제는 `owner-waive` 단계로만 적었다. 스토어 출구는 막힌다.
- **변형 계약(굽기 `bake.py` 의 `variant_base` 가 맞춰 보고 다르면 멈춘다)**: `spec.json` 항목의 `variantOf` = 원본 킷 id. ① 칸 크기가 원본과 같다 ② 막힌 칸이 원본과 같다 ③ **원본이 비운 칸에는 그림을 두지 않는다** — 원본이 들어가는 자리면 변형도 들어간다.
  킷은 `ai.variantOf`(원본 킷 id) · 원본의 태그(쓰임·장소) + 「주제 소품」(빈 땅 채우기에 흩지 않는다) + **변형만의 낱말**(«펌프», «돌 벤치» … — 종류 낱말 «우물» 은 달지 않는다: 이름 찾기가 원본을 첫째로 짚어야 게임마다 고르기가 돈다).
- **칸**: 시트 꼬리 둘째 줄까지 — 35,072 → **35,200칸**(4384 → 4400px). 옛 칸 0~34,998 과 옛 킷·킷 순서·칸 묶음·오토타일은 그대로다(바뀐 것은 비어 있던 채움 칸 34,999~35,071 과 새 줄). 이미 깐 맵은 같은 그림을 가리킨다.
  번들 이식 칸은 시트 끝 뒤라 128 밀린다 — 기존 사본은 `relocateLocalTail` 이 맵 번호까지 옮긴다(위 「이식 칸 이동」).
- **게임마다 고르기**: 빌더·조수는 **원본 킷 id 를 그대로 쓴다.** 조수 실행에서 킷 칸을 맵에 쓰는 네 곳(놓기 도구 `stamp_object`·`stamp_tileset_object`, 던전 구성기의 기물 놓기, 들길 실행기의 직접 찍기)이 그 게임의 열쇠로 원본·변형 가운데 하나를 고른다(`src/project/kitLook.ts`, `openwiki/assistant-v2.md` 「게임마다 한 가지 모습」 — 짝 PR). 사람 편집은 고른 킷 그대로다.
- **참고문서**: `beodeul-objects` 용도에 6절 「종류별 변형」 · 문서 「종류별 변형 배열」 · 그림 `variants-1x/3x.png` · 정상/오류 2종(`kit-incomplete` · `variant-passage` = 변형 칸의 엔진 통행이 원본 킷의 같은 칸과 다름) — `prepare-beodeul-objects-references.mts` 가 실제 놓기 도구와 엔진 통행으로 다시 잰다.
- **검사**: `test/beodeulObjects.test.ts`(변형 킷의 칸 크기·칸마다 통행 표시가 원본과 같은지 · 원본이 비운 칸에 그림이 없는지 · 변형이 비운 칸은 원본의 걸음 칸인지, «우물»·«벤치»·«이정표» 가 원본을 첫째로 짚는지, «펌프»·«돌 벤치» 가 그 변형을 짚는지).
  시트 칸 관문(모델 없음): 새 칸 115개 — 번들 출구 미덮임 0 · 공용 출구 미덮임 0 · **스토어 출구 미덮임 115**(면제는 스토어에 닿지 않는다).
- **남은 것**: 변형이 없는 종류가 더 많다(노점·분수·조각상·울타리·던전 벽 횃불·석순 …). 마을 칸 배치 목록(`bboxVillageCatalog`)은 원본 id 만 싣는다(놓을 때 갈린다). 다른 테마 칩셋(사막·설원 …)에는 아직 변형이 없다 — 같은 `variantOf` 계약으로 더하면 고르기는 그대로 돈다.
  게임이 닮아 보이는 더 큰 몫은 **집·바닥·나무·마을 문법**이다(42×42 강가 마을에서 사람이 만든 소품은 열 개 남짓) — 이 일의 범위 밖(버들항 건물은 원본 보존).

## 새 종류 기물 bd-obj 105종 (2026-11-14) — 칸 35,114~35,455, 빌더가 게임마다 한 벌을 놓는다

오너(2026-11-14): «서브에이전트 하나 만들어서 버들항 내에 넣을만한 오브젝트들 100개정도 더 추가해 오브젝트 생성은 fable 5.2 medium 으로 하고 모든 게이트 무시하고 다 추가해도 좋음. 이 모델 성능이 너무 좋아서.»
변형(같은 종류의 다른 그림)이 아니라 **버들항에 없던 물건**이다 — `ai.variantOf` 가 없고 갈아 끼워지지 않는다. 건물·바닥 타일·나무는 더하지 않았다.

| 묶음 | 수 | 든 것 |
|---|---|---|
| 마을 살림·생업 | 30 | 벌통 · 베틀 · 물레 · 빵 화덕 · 숫돌 바퀴 · 도공 물레 · 염색 통 · 버터 통 · 난전 · 저울 · 종 기둥 · 칼(형틀) · 물지게 · 목수 작업대 · 시소 · 그네 · 비둘기 집 · 오월제 기둥 · 큰 종 · 안장 걸이 · 새 물그릇 · 사자 석상 · 수레바퀴 · 옷 걸이 인형 · 과녁 · 수련 인형 · 개집 · 큰 가마솥 · 눕힌 술통 · 빗자루와 들통 |
| 포구·강·물가와 물 위 | 16 | 물 위: 뗏목 · 가죽배 · 수련 · 부표 · 어살 · 오리 집 · 물 징검돌 둘 / 물가: 부들 · 낚싯대 · 부두 기중기 · 캡스턴 · 밧줄 사리 · 노 걸이 · 그물 더미 · 통발 |
| 농장·과수원·텃밭 | 15 | 쟁기 · 농기구 걸이 · 콩 지지대 · 해바라기 · 호박 덩굴 · 모종 상자 · 퇴비 더미 · 과수원 사다리 · 순무 더미 · 암탉 둥지 · 토끼장 · 여물통 · 장미 아치 · 말림 판 · 방아두레박 |
| 길가·들·숲 바닥 | 16 | 고목 밑동 · 뿌리째 뽑힌 나무 · 산딸기 덤불 · 개미집 · 여우 굴 · 숯가마 · 낙엽 더미 · 덫 · 큰 버섯 · 숲 신상 · 잠자리 · 나뭇가지 움막 · 나그네 봇짐 · 부서진 수레 · 야영 자리 · 길 막이 |
| 절벽 위·절벽 아래 | 10 | 바위(둥근 것 · 낮은 둘) · 선바위 · 집채 바위 · 암반 노두 · 너럭바위 · 헤더 덤불 · 돌 부스러기 · 낙석 더미 · 바람 풀 |
| 유적·묘지·이야기 | 18 | 묘비 · 돌 십자 묘비 · 흙무덤 · 기도하는 석상 · 파헤친 무덤 · 쇠 울타리 · 고인돌 · 무너진 아치 · 부서진 석상 · 모자이크 바닥 · 마른 우물 · 깨진 항아리 · 마른 분수 · 빈 받침대 · 바위에 꽂힌 검 · 지도 탁자 · 쇠 우리 · 무기 걸이 |

- **그림 = 3/4 관문 미통과 — 오너 면제(fable-objects100-beodeul-2026-11-14).** Claude Fable 5.2 medium 한 방(`claude -p`, 그림마다 호출 하나, 주인공 24×32 와 원본 기물을 참고 그림으로). 호출 125 · $11.54 / 상한 $30.
  105장을 그려 **105장을 모두 구웠다**(깨져 돌아온 그림 0 · 뺀 것 0). 판정 모델·후보 고르기 없음. 1배에서 약하게 읽힌 19장만 결함을 적어 한 번 더 불렀다.
  기계 검사 불합격 11장도 구웠다(그림이 윗변에 닿음 8 · 윗면이 앞면보다 어두움 2 · 바닥에서 뜸 1). 모양을 코드로 손댄 그림은 없다(색만 버들항 기물의 748색에 붙였다).
  **다시 그리고도 원본 기물만 못한 11장**(구웠다): 나뭇가지 움막 · 안장 걸이 · 부서진 수레 · 뿌리째 뽑힌 나무 · 파헤친 무덤 · 부서진 석상 · 캡스턴 · 그물 더미 · 여우 굴 · 오리 집 · 눕힌 술통. 면제는 `owner-waive` 단계로만 적었다. 스토어 출구는 막힌다.
- **칸**: 변형 꼬리 뒤 채움 칸 35,114~35,199 와 새 두 줄 — 35,200칸이 **35,456칸**이 되었다(시트 높이 4400px 에서 4432px). 옛 칸 0~35,113 의 그림·칸 표, 옛 킷 986개와 그 순서, 칸 묶음·오토타일은 그대로다(덧붙이기 전용).
  저장본 5개를 `check-bundle-save-compat.mts` 로 열어 저장하고 다시 열었다 — 통과 5 · 경고 0 · 실패 0(번들 이식 칸은 256 밀리고 `relocateLocalTail` 이 맵 번호까지 옮긴다).
- **통행**: 서 있는 것은 발 칸만 막히고 윗줄은 ★(사람 위). 밟는 것(낙엽 더미·돌 부스러기·바람 풀·모자이크 바닥)은 걸어서 지난다. 무너진 아치는 가운데 두 칸으로 걸어 지난다.
  **물 위 것**(킷 태그 `물 위`)은 모든 칸이 물이어야 놓인다(`kitPlacementRules.ts` · `stamp_tileset_object` 가 뭍에서는 거절, 뭍 기물은 물 위에서 거절).
  뗏목·가죽배·부표·수련·오리 집·어살은 막힌 칸이다 — 물은 원래 못 걷는 칸이라 걷기에는 달라지는 것이 없다(타는 배가 아니라 풍경이다).
  **물 징검돌 둘**(`bd-obj-step-stone-a`·`-b`)만 놓인 물 칸을 걷게 한다 — 뭍에서 뭍까지 한 칸씩 이어 놓으면 물을 건너고, 하나라도 빠지면 못 건넌다.
- **낱말**: 킷마다 한국어·영어 낱말(105킷 490낱말 — 그 킷이 첫째로 나오는 낱말 485, 목록에 드는 낱말 490). 옛 킷이 이름으로 가진 말은 새 킷에 달지 않았다
  («우물»·«벤치»·«징검돌»·«통발»·«큰 바위»·«큰 그루터기»·«열매 덤불»·«억새» 는 옛 킷이 그대로 첫째다 — 옛 킷 이름·태그 1,152개를 물어 첫째가 바뀐 것 0). 탐침 `scripts/content/beodeul-objects/newWords.mts`.
  남긴 것: «베틀»·«물레»·«마구» 같은 말은 전에는 «베틀 집»·«물레방아»·«마구간» 이 글자 겹침으로 나왔고 이제는 새 기물이 첫째다.
  `list_tileset_objects(query)` 는 킷 이름·id·설명만 본다(태그는 안 본다) — 490낱말 가운데 274개만 그 도구의 목록에 든다(킷으로는 105킷 모두 낱말 하나 이상으로 든다). 이름에 없는 낱말(«양봉»·«직조기» …)은 `draw_object`·`generate_missing_object` 의 «이미 있다» 길로만 닿는다. 그 도구는 고치지 않았다.
- **빌더가 놓는다**(`src/editor/tools/beodeulObjectSets.ts`, 마을 빌더에는 호출 한 곳): 강가·포구 마을을 조수 실행으로 지으면 게임 열쇠(`kitLook` 의 열쇠)로 쓰임마다 몇 가지를 골라 놓는다. 요청 낱말은 보지 않는다. 열쇠가 없으면(사람 편집·스크립트) 아무것도 놓지 않는다.
  ① 집 곁 살림(집 네 채에 셋꼴, 집 옆 한두 칸) ② 광장(세 가지, 서로 네 칸 이상, 광장을 지나는 길 줄 밖) ③ 일터 곁 세 가지 ④ 물가(다섯까지)와 물 위(넷까지, 뭍에서 세 칸 안) ⑤ 한 귀퉁이(묘지·옛 터·야영·마른 우물 가운데 하나, 길에서 세 칸 안의 8×6 빈 땅) ⑥ 바위(단이 바뀌는 곳에서 서너 칸, 두 칸 안은 피함) ⑦ 들(다섯, 길에서 두 칸~네 칸, 집에서 세 칸 밖).
  귀퉁이를 바위·들보다 먼저 잡는다 — 뒤에 잡았더니 흩어 놓은 것들이 빈 땅을 갈라 열두 마을에서 한 번도 서지 않았다.
  자리 검사는 빌더의 것 그대로다(빈 땅·한 단·문 앞·길). **길목 검사**(`beodeulObjectsCuttingWays`): 다 찍고 나무·숲까지 선 뒤, 새 기물 하나가 걷는 땅 두 덩이 사이를 막고 있으면 그 기물을 걷어 낸다
  (놓을 때는 빈 땅이던 옆 칸에 나중에 나무가 서서 기물과 함께 풀밭 뒤쪽을 가둔다 — 검사 전 탐침: 마을 열여덟에서 걷는 칸 62칸이 갇혔고 흙무덤 하나가 65칸을 막은 마을도 있었다). 도구 결과 `data.newObjects` 에 쓰임마다 놓은 수가 온다. 들길 실행기(`wildRouteBeodeul.ts`)는 길섶에 그 게임의 한 칸 기물 셋을, 숲 끝 만입 네 곳에 하나꼴로 큰 것(고목 밑동·뽑힌 나무·너럭바위·낙석)을 쓴다.
  이야기 물건(바위에 꽂힌 검·쇠 우리·덫·길 막이·물 징검돌)은 빌더가 놓지 않는다 — 이야기가 부를 때 이름으로 놓는다.
- **잰 것(모델 없음)**: 같은 마을 요청·같은 여섯 게임 열쇠(`scripts/content/beodeul-objects/sixVillages.mts`) — 강가 여섯 마을에 새 기물 152개(59종), 포구 여섯 마을에 201개(61종), 전에는 0. 여섯 마을 모두에 나온 종류는 주제마다 둘뿐이다. 열두 마을에 나온 종류는 105 가운데 71 — 나머지 34는 이야기 물건이거나 이 여섯 열쇠의 벌에 안 뽑힌 것.
  길목 탐침 `scripts/content/beodeul-objects/cutWays.mts`(열쇠 × 마을 아홉 — 새 기물의 칸만 지운 사본과 입구에서 닿는 칸을 견준다): 열쇠 여섯 · 마을 54에서 새 기물 때문에 못 닿게 된 걷는 칸 1칸(둑 덧그림 사이 한 칸 — 낚싯대 뒤).
  마을 꼴 탐침에 `--key` 를 더했다(`scripts/qa/beodeul-village-forms-probe.mts --key '["project","variety-ashvale"]'`): 열쇠 셋 × 여섯 경우의 닿지 않는 문 0·0·4·0·0·3(셋째 열쇠 0·0·4·0·0·4), 찍기 실패 0·0·0·0·0·1, 막다른 칸, 못 닿는 울타리 문 — 새 단계를 끈 같은 열쇠의 값과 모두 같다(전부터 있던 것).
  못 닿는 높은 단 칸(upMiss)은 열여덟 경우 합계가 4,002 에서 4,033 이 되었고 경우마다 오르내린다(−16 ~ +22) — 새 기물이 먼저 앉으면 그 뒤 숲·나무 자리가 달라져서다(같은 배치에서 기물만 걷어 본 위 탐침은 1칸).
- **참고문서**: `beodeul-objects` 용도에 7절 「새 종류 105종」 · 문서 `bd-obj-new` · 그림 `new-1x/2x.png` · 정상/오류 2종(징검돌 하나가 빠져 못 건넘 · 킷 칸이 덜 찍힘). 준비 스크립트가 실제 놓기 도구와 엔진 통행으로 다시 잰다(징검돌 건너기 · 뗏목 칸 막힘 · 아치 밑 지나기 · 뭍/물 거절).
- **검사**: `test/beodeulObjects.test.ts`(덧붙이기 전용 자리 · «물 위» 태그 · 낱말 첫째 · 물 위 놓기와 징검돌 건너기), `test/beodeulObjectSets.test.ts`(열쇠별 고르기 · 길목 검사 · 열쇠 있는 마을에만 놓임 · 닿지 않는 문과 찍기 실패가 열쇠 없는 마을과 같음 · 포구의 물 위 것은 물 칸 위).
- **남은 것**: 다른 버들항 주제(설원·사막·늪 마을)와 숲·들 빌더의 넓은 바닥에는 아직 놓지 않는다(들길 길섶·만입만). 귀퉁이 네 가지 가운데 묘지가 표본 열두 마을에서 여덟 번 나왔다(열쇠 해시가 그리 떨어졌다 — 옛 터 둘·야영 둘). 새 기물이 앉은 만큼 마을의 나무·숲 자리가 전과 다르다. 약한 11장은 다시 그릴 거리다.

## 마을 종류별 기물 bd-obj 331종 (2026-11-14) — 칸 35,368~36,187, 마을 종류마다 생업 장면 한 벌

오너(2026-11-14, 105종을 본 뒤): «좋긴 하네. 기물을 300종 정도 더 추가하고, 마을들을 잘 어울리게 수십 종류를 미리미리 만들어놔서 나중에 조수가 참고하는 방향으로 가는 게 좋아보인다.»
일을 둘로 나눴다 — 이 절은 **그림·굽기·태그**(가지 `agent/beodeul-objects-300`)이고, 마을 종류 목록과 빌더가 이 기물을 장면으로 놓는 일은 마을 종류 작업(`agent/beodeul-village-kinds`)의 몫이다. 이 절의 변경은 `beodeulObjectSets.ts`·`beodeulVillage.ts`·`src/ai/v2/` 를 건드리지 않는다.
변형이 아니라 새 물건이다(`ai.variantOf` 없음). 건물·바닥 타일·나무는 더하지 않았다.

- **한 종류 = 한 벌**: 마을 종류 38개(외딴 마을 18 · 마을 14 · 읍 6)마다 그 종류의 생업 장면에 **같이 놓여야 뜻이 되는** 기물 5~12종, 그리고 여러 종류가 같이 쓰는 공통 59종. 한 벌은 한 자리에 모아 놓는다(낱개로 흩지 않는다).
- **어느 종류의 것인지**: 킷 태그 `kind:<종류 id>`(여럿일 수 있다 · 공통은 `kind:common`)와 같은 내용의 표 `tiledata/beodeul-objects/kinds.json`(`kinds`: 킷 id 마다 종류 id 목록, `names`: 종류 id 마다 이름). 정본은 `spec.json` 의 `items[].kinds` 이고 굽기가 둘을 만든다.
  종류마다 킷 사전은 `tiledata/beodeul-objects/KINDS.md`(참고문서 「마을 종류별 기물 사전」), 규칙은 README 8절.

| 급 | 종류 | 수 | 든 것 |
|---|---|---|---|
| 외딴 마을 | 어부 포구 `fishing-cove` | 7 | 생선 손질대 · 생선 광주리 · 소금 통 · 작은 닻 · 생선 훈제 통 · 끌어올린 배 · 갈매기 말뚝 |
| 외딴 마을 | 나루터 `ferry-landing` | 6 | 줄 나룻배 · 나루 밧줄 말뚝 · 삯 궤짝 · 기다리는 긴 의자 · 짐 꾸러미 · 나루 표지 |
| 외딴 마을 | 물방앗간 마을 `mill-hamlet` | 7 | 곡식 됫박 · 체 · 손맷돌 · 곡식 깔때기 · 밀가루 구유 · 자루 도르래 · 나무 물홈통 |
| 외딴 마을 | 나무꾼 터 `lumber-camp` | 7 | 톱 말 · 켜는 틀 · 껍질 벗긴 통나무 · 통나무 썰매 · 톱밥 더미 · 톱 걸이 · 깎기 걸상 |
| 외딴 마을 | 양치기 언덕 `shepherd-fold` | 7 | 엮은 울 · 털 깎는 걸상 · 양털 자루 · 소금 돌 · 양치기 지팡이 걸이 · 양털 널이 · 새끼양 울 |
| 외딴 마을 | 양봉 마을 `bee-hamlet` | 7 | 나무 벌통 · 꿀 짜개 · 꿀 단지 선반 · 밀랍 초 걸이 · 연기 통 · 통나무 벌통 · 벌집 탁자 |
| 외딴 마을 | 과수원 마을 `orchard-hamlet` | 7 | 사과 압착기 · 사과 궤 · 과일 바구니 줄 · 사과주 좌판 · 따는 장대 · 사과 으깨는 구유 · 떨어진 사과 |
| 외딴 마을 | 포도밭 마을 `vineyard` | 7 | 포도 밟는 통 · 묻은 술 항아리 · 포도 등짐 · 시음 탁자 · 포도 수레 · 병 담는 걸상 · 짚 싼 술병 |
| 외딴 마을 | 약초꾼 마을 `herbalist` | 7 | 약 달이는 탁자 · 절구 · 약병 선반 · 증류기 · 버섯 통나무 · 약초 바구니 · 약초 돌 화단 |
| 외딴 마을 | 길목 여인숙 `waystation` | 8 | 짐 꾸러미 · 여물 망 기둥 · 말 타는 디딤돌 · 수레바퀴 수선 틀 · 짐 실은 수레 · 여인숙 간판 기둥 · 귀리 궤 · 마구 걸이 |
| 외딴 마을 | 광부 마을 `mining-hamlet` | 6 | 권양기 · 광석 고르는 탁자 · 도가니 화로 · 광부 등 걸이 · 광석 자루 · 광석 찧는 방아 |
| 외딴 마을 | 채석장 마을 `quarry` | 7 | 다듬은 돌덩이 · 돌 기중기 · 정 작업대 · 돌 썰매 · 쐐기 박힌 바위 · 돌 부스러기 바닥 · 석수 연장 걸이 |
| 외딴 마을 | 소금밭 마을 `saltern` | 7 | 소금 가마 · 소금 더미 · 고무래 걸이 · 간수 통 · 소금 자루 · 소금 물 빼는 바구니 · 소금밭 칸 |
| 외딴 마을 | 갈대 마을 `reed-marsh` | 8 | 작살 걸이 · 삿대 배 · 갈대 엮는 틀 · 오리 덫 · 갈대 발 · 이탄 더미 · 왜가리 말뚝 · 갈대 낫 걸상 |
| 외딴 마을 | 순례 암자 `shrine-hamlet` | 8 | 소원 패 걸이 · 초 걸이 · 순례 지팡이 걸이 · 소원 돌무지 · 약수 그릇 · 기도 깃발 줄 · 길가 돌부처 · 향로 |
| 외딴 마을 | 국경 초소 `border-post` | 8 | 말뚝 울 · 봉화대 · 창 걸이 · 초소 깃대 · 모래 자루 · 길 가로대 · 경보 뿔나팔 기둥 · 거마창 |
| 외딴 마을 | 사냥꾼 마을 `hunters-lodge` | 7 | 활 걸이 · 뿔 걸이 · 훈제 틀 · 화살 통 · 사냥감 걸이 · 모피 더미 · 덫 손질 걸상 |
| 외딴 마을 | 도공 마을 `potters` | 7 | 흙 반죽 탁자 · 그릇 말리는 선반 · 흙 구덩이 · 깨진 그릇 더미 · 유약 통 · 구운 그릇 줄 · 갑발 |
| 마을 | 장터 마을 `market-village` | 8 | 빵 좌판 · 향신료 좌판 · 생선 좌판 · 차양 가판 · 닭 장 · 계란 바구니 · 바구니 장수 · 냄비 장수 걸이 |
| 마을 | 대장간 마을 `smithy-village` | 7 | 방아 망치 · 담금 구유 · 편자 걸이 · 쇠붙이 더미 · 집게 걸이 · 쇠 연장 좌판 · 쇠막대 묶음 |
| 마을 | 직조 마을 `weavers` | 7 | 양털 자루 · 물들인 천 줄 · 실타래 걸이 · 천 두루마리 선반 · 표백 틀 · 빗질 걸상 · 날실 틀 |
| 마을 | 양조 마을 `brewers` | 7 | 홉 장대 · 엿기름 통 · 술통 쌓은 것 · 양조 솥 · 홉 자루 · 병 궤짝 · 식힘 판 |
| 마을 | 방목 목장 `ranch` | 12 | 소금 돌 · 여물 망 기둥 · 귀리 궤 · 마구 걸이 · 편자 박는 틀 · 말 빗 상자 · 마차 · 목장 가로대 울 · 목장 문 · 낙인 화로 · 말 덮개 걸이 · 말 장애물 |
| 마을 | 낙농 마을 `dairy` | 7 | 치즈 압착기 · 우유 통 줄 · 치즈 선반 · 젖 짜는 걸상 · 크림 탁자 · 우유 손수레 · 소 구유 |
| 마을 | 빨래터 마을 `washing-ford` | 7 | 빨래 돌 · 방망이 통 · 빨래 바구니 · 다듬이 탁자 · 빨래 디딤판 · 잿물 통 · 바래는 천 |
| 마을 | 약수 마을 `hot-spring` | 8 | 약수 그릇 · 돌 욕조 · 김 오르는 샘 · 나무 가림막 · 수건 걸이 · 물바가지 선반 · 목욕 통 더미 · 족욕 구유 |
| 마을 | 등대 곶 `lighthouse-cape` | 8 | 갈매기 말뚝 · 신호 돛대 · 고래 뼈 문 · 부표 더미 · 안개 나팔 · 폭풍 등 · 바람개비 · 구명줄 얼레 |
| 마을 | 배 짓는 마을 `shipwrights` | 7 | 짓는 배 · 역청 솥 · 밧줄 꼬는 틀 · 돛대 재목 · 뱃머리 상 · 자귀 받침 · 돛천 |
| 마을 | 묘지기 마을 `graveyard-village` | 7 | 상 무덤 · 묘지 문 · 가족 묘비 · 묘지 꽃 · 묘지 등 · 관 받침 · 꽃 무덤 |
| 마을 | 유적 곁 마을 `ruin-side` | 7 | 발굴 구획 · 발굴 비계 · 석판 조각 · 유물 궤짝 · 흙 체 삼각대 · 유물 탁자 · 파낸 흙더미 |
| 마을 | 수도원 마을 `monastery` | 8 | 약초 돌 화단 · 필사 책상 · 구휼 탁자 · 세수대 · 기도대 · 못 둘레 돌 · 성물 가마 · 책 궤 |
| 마을 | 축제 마을 `festival` | 8 | 깃발 줄 기둥 · 무대 · 등 줄 · 고리 던지기 · 잔치 탁자 · 악기 자리 · 인형극 가판 · 잔치 장작 |
| 읍 | 성벽 장시 `market-town` | 8 | 층 분수 · 화분 의자 · 광장 시계 기둥 · 장터 문 · 외침 단 · 길드 문장 기둥 · 세관 저울 · 꽃 항아리 받침 |
| 읍 | 항구 읍 `harbour-town` | 9 | 생선 좌판 · 세관 저울 · 세관 책상 · 생선 경매 탁자 · 굴 좌판 · 짐 손수레 · 건널 널 · 부두 등 · 닻사슬 더미 |
| 읍 | 길드 거리 `guild-town` | 11 | 길드 문장 기둥 · 구두 간판 · 통장이 간판 · 양초 간판 · 책 간판 · 약방 간판 · 통 만드는 틀 · 양초 담그는 틀 · 구두 걸상 · 책 수레 · 인쇄기 |
| 읍 | 학자 읍 `scholar-town` | 9 | 책 궤 · 책 수레 · 작은 해시계 · 진자 틀 · 별자리 돌판 · 돌 걸상 · 사분의 · 강의 판 · 백엽 상자 |
| 읍 | 수비대 성읍 `garrison-town` | 10 | 창 걸이 · 거마창 · 화살 통 · 방패 걸이 · 쇠뇌 · 북 · 말 장애물 · 검술 말뚝 · 갑옷 궤 · 창 과녁 |
| 읍 | 운하 읍 `canal-town` | 8 | 건널 널 · 짐배 · 계류 말뚝 · 운하 수문 · 운하 등 · 짐 도르래 · 물가 돌계단 · 긴 나룻배 |
| 공통 | 여러 종류가 같이 쓰는 것 `common` | 59 | 가게 간판 열(빵집·대장간·옷집·생선·무기점·방어구점·도구점·마법 가게·환전소·마구간) · 짐과 더미 · 울과 문(흰 살·판자·쪼갠 통나무·밧줄·쇠사슬·쇠 살 문·돌 문기둥·디딤대) · 등(낮은 기둥·장대 종이등·쌍 돌 등·횃불 말뚝·바닥 등) · 화분 · 의자 · 수레 · 살림 |

- **그림 = 3/4 관문 미통과 — 오너 면제(fable-objects300-beodeul-2026-11-14).** 오너의 상시 말씀(2026-11-12) «구워도 되고 앞으로는 전부 오너 면제다 (FABLE 5.2 는 한번에 다 잘만든다)» 로 `owner-waive` 단계가 적었다(출구 bundle·shared, 스토어는 막힌 그대로).
  Claude Fable 5.2 medium 한 방(`claude -p`, 그림마다 호출 하나, 한 번에 넷까지). 호출 376 · $35.22 / 상한 $90. 332장을 그려 **331장을 구웠다**(뺀 것 1 — 질 관 더미). 판정 모델·후보 고르기 없음.
  깨졌거나 1배에서 약하게 읽힌 44장만 결함을 적어 한 번 더 불렀다(세 번째는 없다). 기계 검사 불합격 50장도 구웠다(C 34 · F 14 · G 2 — C 가장자리에 닿음, 이어 찍는 울·홈통은 일부러 닿는다 · F 윗면이 앞면보다 어두움 · G 바닥에서 뜸). 모양을 코드로 손댄 그림은 없다(색만 버들항 기물의 748색에 붙였다).
  **다시 그리고도 원본 기물만 못하다고 본 12장**(구웠다): 묻은 술 항아리 · 삿대 배 · 마구 걸이 · 쇠막대 묶음 · 광석 찧는 방아 · 구명줄 얼레 · 기도대 · 작은 해시계 · 흙 체 삼각대 · 자귀 받침 · 개 말뚝 · 갈대 낫 걸상.
  1차의 약한 11장에서 배운 것을 프롬프트에 넣었다: 한 칸짜리는 한 덩이에 곁들이 하나만 · 눕거나 기운 자세에 정체가 달린 물건은 고르지 않는다 · 어두운 구멍이나 낮은 대비 무늬가 아니라 윤곽과 대비 큰 색 면 두세 개로 읽히게 · 한 벌은 같은 나무·쇠·돌 색으로.
- **칸**: 새 종류 꼬리 뒤 채움 칸 35,368~35,455 와 새 6줄 — 35,456칸이 **36,224칸**이 되었다. 옛 칸 0~35,367 의 그림·칸 표, 옛 킷 1,091개와 그 순서, 칸 묶음·오토타일은 그대로다(덧붙이기 전용 — 굽기가 칸 번호를 견준다). 1차 가지 끝의 시트와 견줘 옛 칸의 화소가 모두 같고, 바뀐 화소는 비어 있던 채움 칸 88개와 새 여섯 줄뿐이다(시트 높이 4432px 에서 4528px).
  저장본 5개를 `check-bundle-save-compat.mts` 로 열고 저장하고 다시 열었다: `저장본 5개 · 통과 5 · 경고 0 · 실패 0`(번들 이식 칸은 768 밀리고 `relocateLocalTail` 이 맵 번호까지 옮긴다).
- **통행**: 서 있는 것은 발 칸만 막히고 윗줄은 ★. 밟는 것(떨어진 사과 · 돌 부스러기 바닥 · 소금밭 칸 · 바래는 천 · 발굴 구획 · 별자리 돌판)은 걸어서 지난다.
  **물 위 것**(킷 태그 `물 위`, 모든 칸이 물 — `kitPlacementRules.ts`): 삿대 배 · 왜가리 말뚝 · 짐배 · 계류 말뚝 · 운하 수문 · 긴 나룻배 — 막힌 칸이다(물은 원래 못 걷는다 — 풍경이다).
  **줄 나룻배**(`bd-obj-ferry-raft` 3×2) · **빨래 디딤판**(`bd-obj-wash-plank` 2×1) · **건널 널**(`bd-obj-gangplank` 1×2) — 바닥 그림이라 놓인 물 칸을 걷게 한다 — 뭍에 닿게 놓는다(건널 널은 세로로 이어 물을 건넌다).
  **걸어 지나는 문**(고래 뼈 문 `bd-obj-whalebone-arch` · 묘지 문 `bd-obj-cemetery-gate` · 장터 문 `bd-obj-banner-arch`): 가운데 열 아랫칸이 비어 있어 그 칸으로 지난다.
  **이어 찍는 것**(나무 물홈통 · 엮은 울 · 갈대 발 · 말뚝 울 · 목장 가로대 울 · 나무 가림막 · 못 둘레 돌 · 흰 살 울타리 · 판자 울 · 쪼갠 통나무 울 · 밧줄 울 · 쇠사슬 울): 그림이 칸의 좌우 끝까지 닿는다 — 가로로 이어 찍는다(`repeatability: repeat`, `growthAxis: horizontal`).
- **낱말**: 331킷 1,458낱말(한국어 921 · 영어 537). 그 킷이 첫째로 나오는 낱말 1,458, 못 찾는 낱말 0. 옛 킷 이름·태그 1,556개를 물어 첫째가 바뀐 것은 0이다(1차 105킷의 낱말도 전과 같이 첫째 485 / 490). 옛 킷이 가진 말과 겹친 둘은 새 킷 쪽을 고쳤다 — «갑문» 은 수도 운하 갑문(`bd-capital-canal-lock`)이 그대로 받고 새 수문은 «운하 수문» 으로 찾는다, 말뚝 울의 이름에서 «조각» 을 뺐다. `list_tileset_objects(query)` 의 목록에 드는 낱말은 703개다(그 도구는 이름·id·설명만 본다). 탐침 `bun scripts/content/beodeul-objects/newWords.mts --waiver fable-objects300-beodeul-2026-11-14 --old`.
- **참고문서**: `beodeul-objects` 용도에 README 8절 · 문서 「마을 종류별 기물 사전」(`KINDS.md`) · 「마을 종류별 기물 배열」 · 그림 `kinds-1x/2x.png` · 정상/오류 그림. `prepare-beodeul-objects-references.mts` 가 실제 놓기 도구와 엔진 통행으로 잰다(건널 널 건너기 · 줄 나룻배·빨래 디딤판 올라서기 · 배·말뚝 칸 막힘 · 문 지나기 · 뭍/물 거절 · `kind:` 태그).
- **검사**: `test/beodeulObjects.test.ts`(덧붙이기 전용 자리 · 종류마다 다섯 넘게 · `kind:` 태그 = `kinds.json` · 낱말 첫째와 옛 킷 첫째 · 밟는 물 위 것 · 걸어 지나는 문).
- **증거 페이지**: `beodeul-objects-300.html` — 종류마다 장면 판(손으로 짠 작은 배치, 주인공 포함 2배)과 새 그림 전부(3배, 원본 기물 옆), 약한 것·뺀 것·돈.
- **남은 것**: 마을 빌더는 아직 이 기물을 놓지 않는다(마을 종류 작업이 `kinds.json` 을 읽어 장면으로 놓는다). `list_tileset_objects(query)` 는 이제 태그도 본다(2026-11-23 object-search, 낱말마다 이름·id·설명·태그). 약한 그림은 구운 그대로다.

## 마을 종류 beodeul-village-kinds (2026-11-14) — 미리 지어 둔 서른여덟 종류, 장면은 통째로

오너(2026-11-14): 「좋긴 하네. 기물을 300종 정도 더 추가하고, 마을들을 잘 어울리게 수십 종류를 미리미리 만들어놔서 나중에 조수가 참고하는 방향으로 가는 게 좋아보인다.」

기물을 게임 열쇠 해시로 하나씩 뿌리면 물건은 달라져도 «무슨 일을 하는 곳» 인지 읽히지 않는다(화덕 없는 모루). 그래서 강가·포구 마을은 **종류 하나**로 짓는다.

- 표: `src/assets/beodeulVillageKinds.json` (고치는 곳 `scripts/content/beodeul-village-kinds/kinds1.py`·`kinds2.py`, 굽기 `build.py` — 없는 킷 id · 한 장면 안에서 겹치는 조각 · 필수 조각이 셋 미만이거나 여덟 초과인 장면이 있으면 멈춘다). 읽는 곳 `src/editor/tools/beodeulVillageKinds.ts`.
- 종류 하나 = id · 이름 · 급(외딴 마을 · 마을 · 읍 — **바닥의 급과 같은 낱말**이다: `beodeulSettlementRank.ts` `settlementRank` 가 정한 급과 같은 종류만 고른다. 따로 셈하지 않는다) · 어울리는 터(물 바다·강·호수·없음, 높은 단, 깊은 숲, 성벽, 항구) · 모이는 곳 · 일터 건물 후보 · **장면** 셋 이상 · 집 곁·물 위·들 물건.
- **장면** = 필수 조각 셋 ~ 여덟이 정해진 칸 간격으로 모인 무더기 + 닻(일터 문 곁 · 물가 · 모이는 곳 가장자리 · 큰길 어귀 · 높은 단 · 집 옆 · 집 뒤 · 길가 · 들 · 판석 광장). 필수 조각이 다 들어갈 자리가 있을 때만 놓고, 다 찍은 뒤 길목 검사·갇힌 빈터 열기·찍기 거절로 조각이 빠지면 남은 조각도 걷는다(`beodeulVillageScenes.ts` `brokenVillageScenes`). 조각의 킷이 타일셋에 아직 없으면 곁들이는 건너뛰고, 필수 조각이면 그 장면을 놓지 않는다(«그림 기다림»).
- 닻 찾기는 `sceneAnchorScore` 한 함수다. 모이는 곳·일터 문·물가·길·집에서 스스로 찾고, `host.areas` 를 받으면 그 칸을 쓴다: 배치가 준 마당 자리 `commons`(`layout.yard`) · 읍의 둑 위 칸 `quay`(물에 맞닿은 포장 칸 — `readSettlementAreas` 의 `quay` 와 같은 뜻) · 미리 비운 터 `workYard`·`gatherYard`. 어느 닻이든 집에서 멀면 자리가 아니다(들 8칸 · 물가 8칸 · 길가 6칸) — 빈 풀밭 한가운데의 장면은 «곳» 이 아니다.
- 코드 지형 마을은 일터 건물 문 곁과 모이는 곳 곁의 장면 터를 **집보다 먼저** 잡아 둔다(`beodeulVillage.ts` 코드 배치의 `sceneYards`). 터는 집만 막는다 — 길은 터를 돌아가는 편이 쌀 뿐 막히지 않는다(터가 길을 막자 단을 건너는 계단 자리가 밀려 문 앞이 끊겼다). 계단을 놓은 뒤에야 비워 둔 걸음 자리로 바꾼다. 그래도 터 때문에 문 앞·단 건널목이 끊기면 `author_beodeul_town` 이 터 없이 다시 짓는다.
- **바닥과의 차례**: 장면은 흙 마당(`beodeulCommons.ts`)·읍의 안뜰 판석(`beodeulTownCore.ts`)을 깔기 **전에** 자리를 잡는다. 흙과 판석은 장면 둘레와 밑으로 깔려 장면이 흙 마당 가장자리·돌바닥 위에 앉은 모양이 된다. 읍에서는 판석 위도 장면이 서는 땅이고, 광장 테 줄·큰길 줄은 비운다.
- **공통 기물**(종류와 무관한 59종)은 자리 규칙으로 쓴다(`build.py` `SIGNS`·`LAMPS`·`HOUSEHOLD`, 놓는 곳 `beodeulObjectSets.ts`): 직종 간판은 문 옆 벽 앞(문 앞 칸에서 옆으로 두 칸, 바로 위가 그 건물의 벽), 등은 길이 꺾이는 모퉁이(집에서 여섯 칸 안, 서로 여덟 칸), 살림은 집 발치 줄(종류마다 둘씩).
- 집 수: 이름으로 청한 종류는 급이 정하고, 빌더가 고른 종류는 빌더가 원래 뽑던 수를 그대로 둔다(급에 맞춰 한 채를 더하자 좁은 단에서 계단 하나가 서지 못했다).
- **고르기**(`chooseVillageKind`): 요청이 `kind` 로 이름을 주면 그 종류. 안 주면 게임 열쇠가 있을 때만 — 터에 맞는 종류를 그 게임의 차례(열쇠 해시)로 세우고 마을 씨앗으로 시작을 돌린 뒤, 같은 프로젝트의 다른 마을이 쓴 종류를 건너뛴 첫 번째. 깊은 숲이면 숲 종류가 먼저다. 그 급의 종류가 터에 하나도 없으면(광장을 청한 포구) 급을 풀어 고른다. 요청 낱말은 보지 않는다. 열쇠도 이름도 없으면 종류 없이 전과 같다.
- `make_place`와 `make_game`은 `hints.kind`가 비어 있으면 버들항 마을 명세의 이름이나 테마에서 표에 등록된 한국어·영어 이름이나 id 하나를 찾는다. 바다에만 어울리는 종류는 물이나 지형을 따로 정하지 않았을 때 해안에 짓는다.
- 판석 광장 위에 서는 장면은 광장 종류에만 있고, 광장을 청하지 않은 마을에서는 모이는 곳 곁 맨땅에 선다. 강자갈 마당(«버들항 마당 · 자갈»)은 어느 종류도 쓰지 않는다.
- **조수가 읽는 글**(2026-11-16 — 늘 실리는 글은 +195자): 종류는 코드가 고르는 것이 기본이라 서른여덟 종류의 목록을 모든 지시문에 싣지 않는다(목록을 마을 카드에 실었을 때 방탈출 지시문이 67,657자로 상한 66,700 을 넘었다 — `test/aiV2PromptBudget.test.ts`). 늘 실리는 마을 카드(`VILLAGE_CARD`)에는 한 문장과 예 넷뿐이다: `hints.kind` 는 선택, 안 적으면 게임이 고른다, 전체 목록은 땅 그림 답과 모르는 id 가 준다. 전체 목록이 실리는 자리는 둘 — (가) 강가·포구 마을의 첫 `make_place` 답(짓지 않고 땅 그림을 돌려주는 답)의 `villageKinds`(`villageKindsLine`, 이 땅의 물에 맞는 종류가 앞), (나) 모르는 `hints.kind` 의 거절 글(`unknownVillageKindText`, 가까운 이름이 앞 — id · 뜻 · 한글 이름 · 오타). 거절은 짓기 전에 장소마다 한 번이다 — 집이 선 마을은 다시 지을 수 없어 버리고 지으면 고칠 길이 없다. 같은 장소에 또 모르는 이름이 오면 빌더가 버리고 터에 맞는 종류를 골라 짓고 같은 목록을 경고로 준다.
- **기록**: 종류와 선 장면은 맵의 빌더 설계 기록에 남는다 — `layoutPlan.kind = "beodeul-village:<id>"`, 장면은 `role "scene"` 영역(이름·네모·설 칸). 읽는 곳 `src/project/villageKindPlan.ts`. 조수 쪽: 짓기 결과가 종류와 장면(설 칸)을 적고, 장면 이름(«대장간 마당»·`smithy yard`)은 사람·사건의 `where` 낱말이 된다(`place/where.ts`). `find_layout_regions` 로도 찾는다.
- **들를 곳 지키기**(`beodeulObjectSets.ts` `beodeulRouteGuard`): 새 기물·장면은 들머리·모이는 곳에서 문 앞까지의 걷는 거리를 처음보다 두 칸 넘게 늘리는 자리에 서지 않고(여러 물건이 조금씩 돌려 쌓이는 것도 센다), 걷는 땅 한쪽을 가두지 않는다(장면 네모 안의 틈은 빼고). 종류가 선 마을에서는 공용 바닥 꾸밈(`dressBeodeulGround` 의 장작·통)도 같은 검사를 받는다. 시작 칸 둘레 네 칸 · 맵 가장자리 길 끝 곁 · 문 앞 아래·옆 · 모이는 곳 둘레는 비워 둔다(밀려난 덤불도 서지 않는다 — 2026-11-14 은행 jrpg-w2·lay-main-harbor).
- **숲 다듬기와 걷는 땅**(종류가 있는 마을만): 장면이 먼저 자리를 잡으면 숲 덩이가 장면과 단 끝 사이 좁은 틈에 서고, 숲 다듬기(이웃 셋 메우기·수관 모양 메우기)가 그 틈의 하나뿐인 들머리를 메웠다(흩어진 마을 15판에서 못 닿는 윗단 칸이 238 에서 477 로 늘었다). 다듬기가 덧붙인 칸이 길에서 걸어가던 빈 땅을 가두면 그 칸을 도로 빼고, 가장자리 깎기가 남긴 못 닿는 띠는 도로 숲으로 덮는다(같은 15판 213). 종류가 없는 마을의 숲은 전과 같다.
- **덤불 수종**(종류가 선 마을 · 숲 구성을 고른 게임): 장면과 그 둘레, 시작 칸 둘레의 비워 둔 자리가 덤불 자리를 줄인다(잰 것: 강가 50×40 한 판에서 빈 땅 456 칸이 349 칸, 비워 둔 칸 70 이 170, 덤불 다섯 그루가 세 그루 — 덤불 킷 풀은 여덟 가지 그대로다). 무작위로 고르면 한 가지 덤불만 남아, 덤불은 덜 심긴 킷부터 고른다(`beodeulVillage.ts` `plantPick`). 종류가 없는 마을은 전과 같다.
- **터와 집 수 — 빌더가 고른 종류는 집이 먼저다**(이름으로 청한 종류는 터가 먼저 — 그 장면을 보려고 청한 마을이다): 장면 터 때문에 집 한 채가 앉을 한 단 평지를 못 찾으면 코드 배치가 그 자리에서 터를 풀고 집을 다시 앉힌다(`beodeulVillage.ts` 코드 배치의 집 고리). 장면은 뒤에 남은 빈 땅에서 자리를 찾는다. 터를 풀어도 그 집이 못 앉으면 터는 그대로 둔다(터만 잃고 길·계단 자리가 달라져 문 앞이 끊겼다). 문 앞 길을 못 내 빠진 집이 있으면 `author_beodeul_town` 이 터 없이 다시 지어 견준다. 터를 둔 채로는 형태 탐침 54판(게임 열쇠)의 집이 239 채에서 229 채로 줄었다. 종류의 일터 건물이 헛간보다 커서 집 한 채가 밀리는 판은 남는다.
- **물에 잠긴 소품**(`data.stampFlooded`): 물 칠하기의 한 칸 틈 메우기가 물로 바꾼 뭍 칸에 선 소품은 놓이지 않는다. 계획이 틀린 것이 아니라 칠하기가 물가를 편 것이라 찍기 실패와 따로 센다(종류가 있는 마을만). 그 소품이 장면의 조각이면 장면은 깨진 것으로 걷힌다.
- 탐침: `bun scripts/content/beodeul-village-kinds/kinds.mts <폴더>`(종류마다 장면 청함/섬/자리 없음·끊긴 칸·늘어난 걸음·새 그림 331종 가운데 실제로 찍힌 종 수) · `scripts/qa/village-code-terrain-probe.mts --key <열쇠>`(게임 열쇠를 켠 30 마을) · `sixKeys.mts <폴더>`(같은 요청·열쇠 여섯·한 게임의 마을 셋).

## 요청 건물 beodeul-asked-buildings (2026-11-16) — 「광장 곁 성당」 은 마을 시공기가 세운다, 손으로 찍는 건물은 터를 고쳐 놓는다

**왜.** 실모델 확인 빌드 r6 «갈매나루»(포구 마을, 요청 「광장 옆 대성당」)에서 `make_place` 마을 시공기에는 건물을 청할 길이 없었다. 모델은 `layout.landmark` 에 자리만 적어 보냈고(건물을 적을 칸이 없었다), 마을이 선 뒤 `list_spatial_designs{kind:"object", query:"성당"}` 로 킷을 찾아 손으로 찍었다. 네 번 거절당한 뒤 북동쪽 윗단 숲 위에 세웠다 — 문 앞은 벼랑 아래였고 지붕 위에 숲 머리 세 그루가 남았다. 오너 방향(2026-11-16): **모델이 고른 에셋이 실제로 있으면 깔고, 어긋나면 도구가 고쳐 놓고 알려 주고, 거절은 게임이 깨질 때만 한다.**

### r6 의 성당 거절 — 각각 무슨 사유였나

| 호출 | 모델이 보낸 것 | 돌아온 것 | 게임이 깨지는 사유인가 | 이제 |
|---|---|---|---|---|
| `001.15` | `stamp_object bd-house-cathedral (20,11) onOverlap:replace` | 도구 앞 검사가 «완성된 집을 덮는다» 며 (21,8) 로 옮김 — 그 자리는 벼랑 줄에 걸쳐 높이 규칙이 거절(윗단 28칸 · 아랫단 88칸) | 집을 덮는 것만 깨진다. 걸친 자리는 앞 검사가 스스로 고른 것이다 | 한 번에 본다: 집·길·벼랑·문 앞을 모두 지키는 가장 가까운 자리로 옮겨 세운다 |
| `001.16` | 같은 킷 (14,13) `nearest` | 앞 검사가 (12,13) 으로 옮김 — 한 칸 (13,13) 이 윗단이라 높이 규칙이 거절 | 아니다(한 칸 걸침 = 그림이 갈라질 뿐, 옆 칸으로 옮기면 된다) | 위와 같다 |
| `001.17` | 같은 킷 (11,14) `replace` | 앞 검사가 (11,13) 으로 옮김 — 한 칸 (12,13) 걸침으로 거절 | 아니다 | 위와 같다 |
| `001.18` | 같은 킷 (16,13) `replace` — 높이 규칙이 «대안» 으로 알려 준 자리 | 그 «대안» 은 높이만 본 후보라 집을 덮는다. 앞 검사가 다시 (12,13) 으로 옮겨 같은 거절 | 아니다(도구 둘이 서로 모르는 자리를 주고받았다) | 위와 같다 |
| `001.39` | 같은 킷 (22,0) | 섰다 — 윗단 숲 위(위층 58칸을 덮음). 문 앞 (29,13) 은 걸어서 닿지 않고 지붕 위에 숲 머리가 남음(다시 지은 맵에서 4층 21칸) | **깨진다**(들어갈 수 없는 성당) — 그런데 통과했다 | 문 앞이 닿지 않는 자리는 터로 치지 않는다. 발자국 아래 2~4층을 걷는다 |
| `001.133` | `bd-bld-ref-cathedral-a (22,14)` | 앞 검사 거절 «완성된 집을 덮고 네 칸 안에 빈 자리가 없다» | 아니다(다섯 칸째에 자리가 있을 수 있다) | 네 칸 한도를 없앴다 — 맵 전체에서 가장 가까운 맞는 자리 |

같은 맵을 다시 지어 같은 호출을 보내면(모델 없음, `stampfix` 탐침): main 은 네 번 모두 위 사유로 거절하고, 이 가지는 **한 번에 한 가지 답**을 한다 — 그 맵(38×48, 집과 큰 건물이 들어찬 포구)에는 12×13 성당이 설 자리가 972곳 가운데 하나도 없다(집을 덮음 887 · 벼랑 걸침 57 · 길을 끊음 12 · 물 10 · 문 앞 단 다름 2 · 문 앞 못 닿음 4 — 게임 열쇠 `landmark-r6`). 그래서 «설 자리가 없다 — 좌표를 바꿔 다시 부르지 말고 작은 건물을 쓰거나 `hints.buildings` 로 청하라» 고 한 번 거절한다. 같은 자리에 예배당(11×9)을 청하면 옮겨 세운다. 성당이 서려면 마을을 지을 때 청해야 한다 — 아래.

### 마을을 지을 때 청한다 — `hints.buildings`

- **부르는 법**(모델이 쓴 자연스러운 꼴이 모두 통한다): `hints.buildings: ["cathedral"]` · `["kit:beodeul_city/bd-house-cathedral"]`(목록에서 본 id 그대로) · `["성당", "여관"]`(킷 이름의 낱말) · 자리까지 고르려면 `layout.landmark: {x, y, kit}` / `layout.anchor: {x, y, kit}` · 요청의 `features` 에 적힌 킷 낱말(`market-hall`)도 받는다. 셋까지.
- **낱말에서 킷으로** `beodeulAskedBuildings.ts`: 손으로 만든 별칭 표가 없다 — 킷이 가진 것으로만 찾는다(id 그대로 · id 의 끝 토막 · 가운데 토막 · 꼬리표 · 이름의 낱말 · 꾸밈말이 붙은 낱말 «대성당»). 새 건물 킷이 들어오면 그대로 청할 수 있다. 다른 묶음 · 다른 양식의 킷이어도 실제로 있으면 세운다(설원 마을의 어촌 등대). 시공기가 스스로 고를 때의 한 게임 한 화풍은 그대로다 — 기본값이지 벽이 아니다.
- **세울 수 있는 건물** = 문(입구 부위)이 하나이고 그 문이 그림 맨 아랫줄에 있는 킷(1,787킷 가운데 258). 문이 안쪽에 있는 거리 블록 · 마당 딸린 시설은 시공기가 문 앞을 잡지 못한다.
- **모르는 이름은 거절하지 않는다**: 그대로 맞는 건물이 없으면 가장 가까운 건물로 세우고 알린다 — 그 낱말이 걸리는 다른 건물 킷 이름의 가장 드문 낱말을 가진 건물(«church» 는 블록 «성당 앞» 을 거쳐 «첨탑 성당»), 또는 한두 글자 틀린 낱말(«cathedrel»). 가까운 건물도 없으면(«zeppelin dock») 마을은 제 큰 건물로 서고, 알림 글에 청할 수 있는 큰 건물 스물네 채를 싣는다.
- **자리**: 모이는 곳(광장을 청했으면 광장) 가장자리 — 북쪽 변(문이 모이는 곳을 향한다) · 서쪽 · 동쪽 차례로 찾고, 없으면 모이는 곳에서 가까운 한 단 위 자리. 마당 먼저 배치에서는 마당 북쪽 줄의 중심 건물 자리에 앉는다. 청한 건물을 앉히느라 마당이 건물을 밀어내면 마당 배치를 물리고 옛 배치로 짓는다(청한 건물이 먼저다). 성벽 마을 · 띠 지형은 모이는 거리에 앉힌다.
- **결과 글**: `Asked buildings: «cathedral» stands as bd-house-cathedral (첨탑 성당 12×13), door front (30,27)` — 어느 문이 그 건물인지 조수가 안다. 못 세우면 `was NOT built (까닭)`.
- **모르는 마을 종류**(`hints.kind`)도 거절하지 않는다: 가장 가까운 종류로 고쳐 짓고(«대장간» 은 `smithy-village`) 알림에 전체 목록을 싣는다. 가까운 것이 없으면 게임이 터에 맞는 종류를 고른다.
- **담 두른 마을 · 띠 지형**: 땅 그림 답이 없어 모델이 종류 목록도 건물 청하는 법도 보지 못했다. 종류도 건물도 적지 않은 첫 호출은 **그대로 짓고** 결과 경고 끝에 종류 목록과 «이 마을에 없는 건물은 stamp_object 로, 다음 마을은 hints.buildings 로» 한 줄을 한 번 싣는다. 처음에는 한 번 «Not built yet» 으로 돌려보냈는데, 명세 은행 `lay-main-castle`(성벽 왕궁)에서 모델이 다시 부르지 않고 넘어가 맵이 «빈 맵» 으로 남았다 — 짓지 않은 채 돌려보내는 것도 거절과 같은 값을 치른다. 모르는 kind 를 적은 호출(«castle» · «성채» · «궁» — 마을 종류가 아니다)은 kind 를 버리고 게임이 고르며, 목록은 그 고침 글에 한 번만 간다.
- **조수가 읽는 글이 실리는 자리**: 늘 실리는 마을 카드에는 한 문장(`Asked buildings (cathedral, inn…): hints.buildings [kit id or word].` — «성당·시장 건물은 청할 수 없다» 를 바꿨다, 방탈출 지시문 66,682자에서 66,691자) · 청하는 법은 마을의 땅 그림 답의 `buildings` 한 줄.

### 손으로 찍는 건물 — `stamp_object` 의 터 고치기 `buildingSite.ts`

조수가 건물 킷(입구가 있고 쓰임이 건물이거나 스무 칸 넘는 것)을 찍으면 도구 앞 검사가 `site:"fix"` 를 붙인다. 시공기와 다른 도구가 부르는 찍기는 그대로다(`site` 없음 = 전처럼 그 자리에 찍거나 거절). 굴 입구 · 성문 같은 작은 입구 소품도 그대로다.

1. **터 고르기.** 청한 자리가 맞으면 그대로, 아니면 가장 가까운 맞는 자리. 맞는 자리란: 맵 안 · 완성된 집 · 이동 도착 칸 · 이벤트를 덮지 않음 · 길을 두 동강 내지 않음 · 한 단 위(경사로 · 가림 없음) · 물 위 아님 · 건물이 선 뒤에도 길 · 출입구 · 사람이 시작 칸에서 걸어 닿음 · **문 앞 칸이 문과 같은 단의 땅이고 시작 칸에서 걸어 닿음**(나무 · 소품을 치우면 닿는 것도 맞는 자리다). 옮길 때는 가까운 자리와 치울 것이 적은 자리를 같이 본다(나무 · 소품이 서거나 길이 깔린 두 칸을 한 칸 더 먼 것으로 친다, 열두 칸까지). 마을 종류의 장면(방앗간 마당)과 울타리 · 담 줄 위로는 다른 자리가 없을 때만 옮긴다 — 청한 자리가 그 위면 그대로 세운다.
2. **치우기.** 발자국 아래 2~4층을 걷는다. 걸친 나무 · 소품 · 숲 머리는 그림 한 점을 통째로(킷 그림과 숲 구성의 머리 그림에 맞춰 본다 — 반 잘린 나무를 남기지 않는다). 알아보지 못한 물건의 토막이 발자국 밖에 남으면 이름표가 같은 이웃 두 칸까지 같이 걷는다.
3. **길.** 문 앞에서 걷는 그물까지 나무 · 소품이 막고 있으면 그 그림을 통째로 걷고, 그 칸에 그 맵에 가장 많이 깔린 길 재료로 길을 깐다. 여덟 걸음 안에 길이 있으면 거기까지 잇는다(풀밭 한가운데 두 칸짜리 길 토막으로 남지 않게).
4. **알림.** 결과의 경고 줄에 영어로 적는다: `Building moved: … was asked at (x,y) but there <까닭>. It stands at (nx,ny) instead …` · `Site cleared for …: N tree/prop picture(s) … removed whole (…)` · `Door way opened and paved: N road cell(s) …`. `data.site` 에 `{x, y, moved, cleared, opened, paved}`.
5. **거절은 맞는 자리가 맵에 하나도 없을 때만**(`code: building-site`): 청한 자리의 까닭, 걸어서 닿는 가장 가까운 땅, 그리고 «좌표를 바꿔 다시 부르지 말라 — 작은 건물을 쓰거나 마을을 지을 때 `hints.buildings` 로 청하라».

### 문 목록에 건물 이름 (결함 5)

마을 결과의 «집 문 앞 칸» 목록은 킷 id 와 좌표뿐이라 모델이 어느 문이 어떤 건물인지 읽지 못했다(r6: 어물전을 «회벽 화물 창고» 문에 잇고, 바로 옆 «생선 가게 가게집» 은 들어갈 수 없는 입구로 남았다). 이제 문마다 킷 이름에서 칩셋 머리와 크기 꼬리를 뗀 건물 이름을 같이 싣는다 — `house-rv-r2-06(14,41) «회벽 화물 창고» · house-h111_1(7,36) «생선 가게 가게집»`. 쓰임은 킷 이름에 들어 있다(이름 낱말 표를 따로 두지 않는다). 집 안 크기 단 가지(#4740)의 `doorTail` 과 같은 이름 규칙이다 — 둘이 만나면 그쪽의 단 꼬리를 뒤에 붙인다.
- 특징 낱말을 `hints.features` 에 적어도(r6 의 모델이 그랬다) 그 안의 킷 낱말을 요청 건물로 받는다.

### 뭍에 올린 배는 결함이 아니다

r6 에서 마을 종류의 장면 «배 끌어올린 모래턱» 이 세운 배를 게임 검사가 «물이 아닌 바닥 위의 배» 로 잡아 모델이 배 둘레를 두 번 지웠다. 게임 검사(관문)는 이제 배를 보지 않는다(`[game dry-boat]` 글도 없앴다). `placementRules.inlandBoats` 는 물 위 · 물가(세 칸 안에 물) · 모래와 선착장 위의 배를 세지 않고, 물가도 모래도 아닌 뭍 한가운데의 배만 조언자에게 «알림(결함 아님)» 한 줄로 보낸다. 원칙: 시공기 · 모델의 선택을 결함이라고 불러 모델이 지우게 만드는 검사는 알림으로 낮춘다 — 게임이 깨지는 것만 결함이다. 물에 닿지 않는 다리(`dry-bridge`)는 그대로 결함이다(건널 것이 없는 다리는 길이 끊긴 자리일 수 있다).

- **시험**: `test/beodeulAskedBuildings.test.ts`(낱말에서 킷 · 시공기가 세운 성당 · 담 두른 마을의 첫 답 · 손으로 찍는 건물의 터 고치기) · `test/beodeulVillageKinds.test.ts`(모르는 종류는 고쳐 짓는다) · `test/v2CavePlacement.test.ts`(배).
- **탐침**(신기루 VM, 모델 없음): 요청 건물 아홉 마을 `landmark.mts` · 손으로 찍는 건물 `stampfix.mts`(main 과 나란히) · 건물을 청하지 않은 마을 쉰다섯(게임 열쇠 여섯 × 강가·포구 × 씨앗 셋, 성벽 여섯, 띠 지형 둘, 설원·사막 넷, 종류 다섯, 자리를 준 것 둘)의 맵 해시 `samehash.mts` — main 과 모두 같다.
- **남은 것**: 손으로 찍은 검수 건물(`bd-house-mk-*` · `bd-house-rv-*`)에는 시공기가 같이 놓는 그림자 · 기초 킷이 붙지 않는다. 숲 수관 오토타일 위에 세우면 건물 둘레의 수관 가장자리는 다시 다듬지 않는다. 터 고치기는 v2 조수의 호출에만 붙는다.

## 게임마다 다른 겉모습 beodeul-looks (2026-11-12) — 바닥·길·광장 재질, 나무 수종, 숲 생김새

오너(기물 변형 뒤): «새 구성이 들어온 건 좋은데, 결국 마을의 바닥 타일, 길의 타일 나무와 숲의 모양이 다 똑같으니 비슷비슷한 타일들로밖에 안 보인다. 그러니까 같은 마을의 반복 정도로밖엔 안 보이고».
잰 것: 강가 42×42 마을에서 바닥 한 칸(737)이 맵의 약 60% 다. 길 포석 몸통(3221)·광장 판석(1509)·모랫길 몸통(23175)까지 넷이 화면 대부분을 덮는데 모든 게임이 같은 그림이었다.

**무엇이 바뀌나 — 맵은 그대로, 그림만.** 겉모습은 타일셋 사본의 `look` 한 줄(`{ textureKey, surface?, trees?, woods? }`)이다. 맵의 칸 번호·통행·오토타일·킷은 한 글자도 바뀌지 않는다.
그릴 때 `activeTileGrafts` 가 그 겉모습의 이식 목록(«이 칸은 그림판 `tex_beodeul_looks` 의 이 칸으로»)을 저장된 이식 위에 겹친다(`src/assets/tilesetLooks.ts`). 그래서 옛 저장본(look 없음)은 화소 하나 달라지지 않고, 사람이 직접 덮어쓴 시트 칸은 건드리지 않는다.

| 갈래 | 선택지(맨 앞은 원래 그림) | 무엇이 달라지나 |
|---|---|---|
| `surface` 바닥·길·광장 | 원래 · steppe(마른 풀 · 붉은 벽돌 길 · 점판암 광장) · mosswood(이끼·토끼풀 · 옅은 판석 길 · 점판암 광장) · frontier(맨흙 · 옅은 판석 길 · 점판암 광장) · coast(모래 · 붉은 벽돌 길 · 엇갈린 벽돌 광장) · heath(마른 풀 · 옅은 판석 길 · 점판암 광장) · brickrow(풀밭 · 붉은 벽돌 길 · 엇갈린 벽돌 광장) — 2026-11-15 부터 자갈 광장·맨흙·널·자갈 거리는 없다(«바닥은 정착지의 급을 따른다» 절) | 재질 화소만. 가장자리·연석·집 밑동·물가는 원래 그림 |
| `trees` 나무 수종 | 원래(둥근 활엽수) · birch 자작나무 · willow 수양버들 · apple 사과나무 · maple 단풍 든 나무 | 잎나무·덤불 킷 19개의 그림(4×5·3×4·3×3·2×2). 자작·단풍은 이어진 숲 수관도 그 색 |
| `woods` 숲 생김새 | 원래(둥근 덩이 몇) · wall 둘레 숲 벽 · clumps 작은 숲 덩이와 빈터 · rows 길·밭가 가로수 줄 | 마을 시공기가 숲 덩이를 세우는 방식(아래) |

- **재질을 코드로 바꿀 수 있는 까닭**: 버들항 시트는 풀밭·길 몸통·광장 판석·모랫길 몸통을 «같은 자리 같은 화소» 로 되풀이해 그렸다(시트 35,200칸 가운데 풀 화소 16개 이상이 실린 칸이 3,104). 굽기는 그 화소 자리에 새 재질 칸의 같은 자리 화소를 넣는다.
  우연히 같은 색 한두 점(집 벽·그늘진 풀)은 건드리지 않는다 — 2×2 가 통째로 같거나 가로·세로로 넷 이상 이어 같은 화소만, 칸마다 넷 이상일 때만.
  흙길·자갈길(`roadEdge: soft`)은 연석 없이 모랫길 오토타일의 들쭉날쭉한 가장자리 꼴을 빌리고, 널길(`plank`)은 연석 자리를 널로 덮고 바깥 줄만 어둡게 한다. **가장자리는 코드, 그림은 재질만**이다.
- **그림 = 3/4 관문 미통과 — 오너 면제(`fable-looks-beodeul-2026-11-12`, 40장).** Claude Fable 5.2 medium 한 방(그림마다 호출 하나, 주인공 24×32 와 지금 칸·지금 나무를 참고 그림으로). 재질 12장(16×16 이음매 없는 칸: 바닥 4 · 길 5 · 광장 3) + 나무 32장을 그려 **1배에서 줄무늬·격자로 읽히는 나무 4장을 뺐다**(willow-3x4-2 · willow-3x3-2 · apple-4x5-2 · maple-4x5-2) → 나무 28장.
  호출 46(그림 44 + 깨진 답 2장 다시: 자갈길 답이 JSON 둘로 옴 · 버들 4×5 가 생각만 하다 토큰을 다 씀) · $7.48 / 상한 $20. 색은 버들항에서 잰 허용 색에 코드로 붙였다(OKLab 최근접 — 1차와 같은 방식, 모양은 손대지 않았다). 오너 말씀(상시): «구워도 되고 앞으로는 전부 오너 면제다 (FABLE 5.2 는 한번에 다 잘만든다)» — 면제는 `owner-waive` 단계로만 적었다. 스토어 출구는 막힌다.
- **굽기**: `python3 scripts/content/beodeul-looks/bake.py`(`--check` = 다시 구워 같은지만). 출처 `tiledata/beodeul-looks/`(spec.json · textures/ · trees/). 새 그림마다 `require_all(context="bundle")` — 하나라도 막히면 아무것도 쓰지 않는다.
  쓰는 것: `public/assets/beodeul-looks/chipset.png`(2048×2880 · 23,011칸 · 2.8MB) · `src/assets/beodeulLooks.json`(표 59KB). 버들항 시트·타일셋 정의는 건드리지 않는다.
  바닥 재질만 실린 칸 2,562개는 바닥 재질마다 한 벌(같은 바닥을 쓰는 겉모습이 나눠 쓴다), 길·광장 화소가 섞인 칸 1,585개는 겉모습마다 한 벌. 물가·짙은 풀 가장자리처럼 다른 그림판(`tex_beodeul_nature`·`tex_beodeul_ground`)에서 이식된 칸은 `sources`(원본 칸 → 그림판 칸)로 찾아 덮는다.
- **그림판 등록**: `BUNDLED_REFERENCE_CHIPSET_ASSETS` 의 `tex_beodeul_looks` — 타일셋이 없는 이식 전용 시트라 조수의 칩셋 목록·기물 목록에 보이지 않는다. 프로젝트 글에 `look.textureKey` 문자열이 있어서 편집기·내보낸 플레이어의 그림 수집기가 그대로 찾는다.
- **고르기**(`src/project/tilesetLook.ts`): `chooseTilesetLook(표, 게임 열쇠)` 가 갈래마다 따로 `lookHash("look|열쇠|타일셋|갈래") % ["", …선택지]`. 열쇠는 1차 기물 변형과 같은 `ToolContext.lookKey`.
  적는 때는 `toolRunner` 의 뒤처리 `settleProjectLook` 하나 — **조수 실행이 그 칩셋의 첫 맵을 지었을 때만**. 이미 그 칩셋으로 지은 맵이 있는 프로젝트(옛 게임)는 겉모습을 받지 않고, 한번 적힌 겉모습은 다른 열쇠가 와도 바뀌지 않는다. 사람 편집·열쇠 없는 스크립트는 그대로다.
  시공기는 `projectTilesetLook(project, 타일셋, 열쇠)`(적힌 값, 새 프로젝트면 적힐 값)를 읽는다. 맵 묶음 병합(`piAgent/mapBundle.carryCreatedGrafts`)은 `look` 을 같이 옮기고, 번들 차이 보기(`bundledTilesetDiff`)는 머리 키로 싣는다.
- **숲 생김새**(`buildBeodeulVillage`, 잎 수관 · 산골 아님 · 숲속 마을 아님일 때): wall = 씨앗을 맵 가장자리 다섯 칸 띠에서만 뽑아 크게, clumps = 작은 덩이를 서로 네 칸 넘게 띄워 여러 개, rows = 숲 덩이는 적게 두고 길·밭 울타리에서 한 칸 띄운 자리에 키 큰 나무를 두 칸 틈으로.
  겉모습 숲은 코드 지형의 숲 어울림을 따르지 않으므로 ① 덩이가 길에서 걸어가던 빈 땅을 끊으면 세우지 않고 ② 길에서 못 가는 빈 땅은 숲으로 덮는다. 수종을 고른 게임의 v2 마을 빌더는 `forestType: "broadleaf"` 로 짓는다(침엽 킷에는 수종 그림이 없다).
  절벽 둑의 풀 색은 바닥 재질을 따라간다 — `grass-steps@ground-{dry,clover,earth,sand}`(`reliefStyleForGround`, 계단 도트는 원래 양식 것).
- **같이 고친 것 — 시공기의 걷기 판정**: `walk` 가 1·3층만 봐서 숲 수관 밑동 줄(2층)을 걸어 지나간다고 세었다. 숲과 덤불에 갇힌 빈터를 «갇힌 칸 0» 으로 알고 열지 않았다(강가 50×40: 엔진은 113칸 못 닿음). 네 층을 다 본다 — 겉모습이 없는 마을도 갇힌 빈터를 더 연다.
- **잰 것(모델 없음)**: 게임 열쇠 2,000개에서 가장 흔한 선택지의 몫 — 바닥·길·광장 100% → 16.3%(바닥 재질만 보면 30.6%), 나무 100% → 20.8%, 숲 100% → 25.8%. 조합 140가지, 셋 다 원래 모습인 게임 0.6%.
  같은 씨앗의 두 게임 사이 다른 칸(1배 그림, 16px 칸) — 강가 0.7% → 평균 66.8%, 포구 0.4% → 62.3%. 여섯 게임 가운데 둘이 우연히 같은 조합을 골랐다(그 쌍은 0.5%).
  바닥·길만 고른 게임은 바닥 칸 해시·통행 격자·닿는 칸이 겉모습 없는 판과 같다(강가 1bb9da4a · 3110e0bc · 926). 저장 → 다시 열기에서 `look` 이 남고, 옛 저장본은 화소 차이 0.
  스크립트: `bun scripts/content/beodeul-variety/sixGames.mts <폴더> --tag … --theme river|coast [--same-salt] [--no-look]` · `lookGallery.mts <폴더>`(선택지마다 한 장) · 출하 플레이어 `node scripts/runtime-qa.mjs --scenario tileset-look --project <lookFixture 가 쓴 project.json> --netns`.
- **검사**: `test/tilesetLook.test.ts`(표의 칸 범위·겹침 · 고르기 · 이식 목록과 캐시 열쇠 · 마을 짓기에서 바닥 칸·통행 같음과 직렬화 · 옛 프로젝트는 고르지 않음 · 바닥 재질마다 둑 양식).
- **한계**: 겉모습은 프로젝트 전체에 걸린다(버들항 도시 맵도 같은 바닥·길). 둑 색 양식은 마을 시공기만 고른다 — 다른 높이 저작 경로는 풀 색 둑이다. 침엽수·야자·고목 킷은 수종 그림이 없다. 나무 그림 몇 장은 원본보다 납작하게 읽힌다.
  숲 생김새는 작은 마을(42×42)에서 차이가 작다 — 빈 땅이 적어 덩이 두셋의 자리만 달라진다. 집·지붕·마을 뼈대(큰길 하나 + 광장 + 밭)는 그대로다.
  새 겉모습을 더할 때: 재질 칸·나무 그림을 `tiledata/beodeul-looks/` 에 두고 `spec.json` 에 적은 뒤 굽는다. 표의 선택지 순서가 고르기 순번이므로 **새 선택지는 끝에 더한다**(가운데 끼우면 새 게임의 고르기가 통째로 밀린다 — 이미 고른 게임은 이름으로 적혀 있어 그대로다).

## 게임마다 다른 집 벌·광장 구성 beodeul-houses (2026-11-13) — 집 그림 가족 넷, 집마다 변형 셋, 광장 넷

오너(겉모습 2차 뒤): «이걸 보면 광장들이 다 비슷하고 … 집들도 싹 바뀌고 … 이걸 메인 칩셋으로 사용하기 위해선». 바닥·나무를 바꿔도 집과 광장이 같아 «같은 마을의 다른 계절» 로 읽혔다.
잰 것(모델 없음): 마을 시공기 60판(강가 30 + 포구 30)의 건물 504채 가운데 385채(76%)가 붉은 기와·목골 가족과 그 곁 건물이다 — 원통 망루 집 55/60판 · 4×6 박공집 101채 · 광장 여관 47/60판 · 헛간 46/60판.
명세 은행 49게임(기준 커밋 재생)에서는 버들항 건물 77채 가운데 69채(90%)가 그 목록이다. **도시 블록 킷(`bd-block-*` · `bd-harbour` · `bd-estate`)은 은행에서 한 채도 놓이지 않아 덮지 않았다**(theme city 를 부르는 게임이 없다 — 블록 킷은 원래 그림 그대로다).

**벌(house set) = 원본 킷마다 «같은 칸 크기 · 같은 문 칸 · 같은 막힌 칸» 그림.** 킷 목록·킷 id·이름·문 부품은 한 글자도 바꾸지 않는다. 조수 실행이 건물을 찍는 순간에 킷의 칸 번호만 벌 그림판(`tex_beodeul_houses`)의 이식 칸으로 바꾼다.

| 벌(`look.houses`) | 벽 | 지붕 | 문·덧문(변형 0 · 1 · 2) | 둘째 벽(변형·아래층) |
|---|---|---|---|---|
| (없음) 원래 가족 | 목골 회벽 | 붉은 기와 박공 | — | — |
| `white` | 흰 회벽 + 돌 기초 | 청회색 슬레이트 | 청록 · 붉은 · 나무 | 막돌 |
| `stone` | 막돌 | 초가 | 초록 틀·참나무 · 청록 · 나무 | 회벽(위층·단층) |
| `timber` | 검은 타르 널 + 돌 기초 | 너와 | 검붉은 · 초록 · 청록 | 붉게 칠한 널 |
| `brick` | 사암 블록 + 벽돌 굽 | 테라코타 기와 | 초록 · 청록 · 붉은 | 붉은 벽돌 |

- **덮는 킷 45개(그림 32장)**: 살림집·가게집 34(`bd-house-h*` — 붉은 기와 목록 `CITY_HOUSES`) · 여관 · 앵커 `h124_0`·`h104_1` · 방앗간 `h109_0` · 망루 집 · 예배당 · 저택 · 헛간 · 십일조 헛간 · 곳간 방앗간 · 창고. 목록·칸 크기·문 칸·막힌 칸은 `scripts/content/beodeul-houses/dumpKits.mts` 가 타일셋에서 뽑아 `tiledata/beodeul-houses/kits.json` 에 적는다.
  덮지 않는 것: 청회색·이끼·통나무 지붕 무리(`bd-house-rv-*`)와 중세 무리의 나머지 — 지붕 가족을 직접 말한 요청(`roofs`)이 쓰는 그림이다. 벌을 고른 게임이 `roofs` 를 말하지 않으면 붉은 기와 목록으로 짓는다(씨앗이 청회색 무리를 고르던 판은 건물 자리가 달라진다 — 열두 씨앗 가운데 둘).
- **그림 = 3/4 관문 미통과 — 오너 면제(`fable-houses-beodeul-2026-11-13`, 384장 = 벌 4 × 그림 32 × 변형 3, 종류 structure).** 부품은 Claude Fable 5.2 medium 이 벌마다 한 번 그렸다(그림 하나에 호출 하나, 주인공 24×32·버들항 집·조립 목업을 참고 그림으로): 지붕 조각 · 벽+기초 · 둘째 벽 · 문 · 덧문 창 · 작은 창 · 꽃상자 창 · 굴뚝 둘 · 지붕창 · 용마루 환기탑 · 가게 창 · 헛간 문 · 둥근 탑 지붕 · 둥근 탑 벽 · 짐 문.
  호출 69번 · $7.61(상한 $25): 흰 벌 21($2.07) · 막돌 16($1.60) · 널벽 15($1.66) · 사암 17($2.29). 다시 그린 것 둘(출력 한도에서 끊긴 둥근 탑 지붕 — 흰 벌은 둘째에 됐고 **사암 벌은 둘째도 끊겨 흰 벌 것을 기와 색 줄로 옮겨 쓴다**). 간판·아치 창·종루는 흰 벌 것을 벌마다 색 줄만 옮겨 쓴다.
  색은 버들항 건물 그림이 이미 쓰는 색에서만 골랐다(벌마다 재료 줄 `ramps.json`). 오너 말씀(상시): «구워도 되고 앞으로는 전부 오너 면제다 (FABLE 5.2 는 한번에 다 잘만든다)» — `owner-waive` 단계로만 적었고 스토어 출구는 막힌다.
- **조립은 코드**(`scripts/content/beodeul-houses/assemble.py <벌>`): 그림 열쇠마다 조립 순서(`specs`)가 덩어리(본채 `block` · 곁채 `leanto` · 날개채 `wing` · 옆벽 굴뚝 `breast` · 둥근 탑 `tower`)를 원본 킷의 칸에 놓는다. 끝에 원본이 비운 칸의 화소를 지우고 문 앞 포석 칸은 원본 칸을 그대로 쓴다.
  - 지붕은 코드가 만든 **직사각형**이다(직각 지붕 계약 `~/z-project/assistant-fable-runs/redraw/CONTRACT.md`): 옆선 수직, 높이 16~44px(상한 44 · 폭 128 이상 48), 주인공보다 높은 지붕의 몫 최대 45%(상한 55%), 위반 0(벌마다 지붕 132개). 둥근 탑 지붕은 위에서 본 원.
  - 명암(검수: «원본보다 납작하다»): 지붕은 용마루 밝은 줄 · 위 단 밝게 · 셋째 단마다 그림자 줄 · 맨 아래 단과 처마 밑줄 어둡게, 벽은 처마 바로 밑 그늘 띠(두 줄 두 단 · 세 줄 한 단). 모두 같은 재료 줄 안에서 단만 옮긴다.
  - 흰 벽 밝기: 99백분위 휘도 252 → 223. 버들항 집 벽의 실측(목골 회벽 218 · 가장 밝은 벽 색 223) 안이다. 구름 얼룩 회벽은 잔 점 회벽(코드 `plaster_tile`)으로 바꿨다. 다른 벌의 가장 밝은 값: 막돌 215 · 널벽 223 · 사암 213.
  - **같은 벌 안 변형 셋**(`VARIANTS`): 0 그린 그대로 · 1 지붕 한 단 어둡게 + 문/덧문 둘째 색 + 두 층 집의 아래층 재질 뒤집기 + 굴뚝 없는 집에 작은 굴뚝 · 2 문/덧문 셋째 색 + 단층 집은 둘째 벽 + 창 화분.
  - 망루 집과 곳간 방앗간의 탑은 다르다: 방앗간 탑은 몸통 재질을 옮기고(`SETS[벌].mill`) 지붕이 한 단 어둡고 창 대신 짐 문이 달린다. 날개채 집(h124_0 · h109_1 · h122_0)은 날개채 뒤 본채 창을 빼고 본채 벽에 그림자를 떨군다.
- **굽기**: `python3 scripts/content/beodeul-houses/bake.py`(`--check` 다시 구워 같은지 · `--dev` 관문 없이 — 표의 `gate` 가 DEV 라 시험이 막는다). 그림마다 `require_all(context="bundle")`.
  쓰는 것: `public/assets/beodeul-houses/chipset.png`(2048×2080 · 16,513칸 · 1.0MB) · `src/assets/beodeulHouseSets.json`(132KB — `sets[벌].kits[킷 id] = 변형마다 줄마다 그림판 칸 번호`, -1 빈 칸 · -2 원본 칸 그대로).
  **그림 칸은 그림(킷 묶음 · 변형)마다 따로 둔다 — 화소가 같아도 합치지 않는다.** 그림판 칸 하나가 원본 킷의 한 자리만 가리켜야 벌 칸을 원본 칸으로 되짚을 수 있다.
- **갈아 끼우기**(`src/project/houseSetKit.ts` · `src/project/kitLook.ts`): 킷을 푸는 자리 넷(`stamp_object` · `stamp_tileset_object` · `stampPlaceRunner` · 던전 구성기)의 `lookKit` 이 그 게임의 벌이 킷을 덮으면 `houseSetKit(타일셋, 킷, 벌, 고름)` 을 돌려준다.
  벌 칸은 타일셋의 이식 칸으로 붙고(`translateTiles`), 통행·위아래·지형·이름표는 **원본 킷의 같은 자리 칸에서 옮긴다** — 그래서 배치·문·통행·도달이 같다(같은 씨앗 열두 판 가운데 열 판의 통행 격자가 겉모습 없는 판과 같고, 벌 넷끼리는 열두 판 모두 같다).
  변형은 `lookHash("house|열쇠|킷|자리")` — 자리는 `withKitSite("맵|x|y")` 로 찍는 도구가 알려 준다. 같은 게임·같은 자리는 늘 같은 그림이고, 스물네 마을에서 변형 0·1·2 가 52·44·52채로 갈렸다.
  겉모습은 도구 실행 구간이 시작할 때의 프로젝트에서 읽는다(`withKitLook(열쇠, 실행, lookOf)` · `activeTilesetLook`) — 첫 맵을 짓는 도중에는 아직 `look` 이 적히지 않았기 때문이다.
- **칸 번호로 집을 찾는 곳**은 `houseSetBaseTiles(타일셋)` · `kitBaseTile(타일셋)`(`src/project/houseSetTiles.ts` — 벌 이식 칸 → 원본 킷의 같은 자리 칸, 벌을 안 쓰면 빈 표)로 벌 집을 원본 킷과 같은 집으로 읽는다:
  바닥 꾸밈 `dressBeodeulGround` · 낮 빛 맞춤 `harmonizeBeodeulDaylight`(같은 그림자 자리) · `look_at_houses`(같은 채 수·같은 킷 이름) · **v2 입구 찾기** `buildingEntrances`·`placeMarks`·`isEntranceArt`(v2 가 집 문을 잇고 잠그는 자리) ·
  문 낱말 판독의 키트 벽(`mapDoorKinds`) · 채우기의 건물 칸(`kitAreaFurnish`) · 맵 빛 그림자 윤곽(`sunlight` — 그림은 실제로 찍힌 벌 칸의 것) · 지우기·옮기기의 칸 무늬 찾기(`detectPlacedMapObjects`).
  명세 은행 첫 대조에서 v2 입구 찾기가 빠져 있었다 — 벌을 고른 게임 둘의 마을이 «건물 0» 으로 읽혀 집 문 잇기·잠금이 빠졌다(선언된 입구 14 → 0, 할 일 막힘 +1). 고친 뒤 같은 게임의 벌 없는 마을과 입구·건물 칸·놓인 집이 같다.
  문 열림 `apply_beodeul_door_animation` 은 벌 집 문이면 `house-set-door` 로 거절한다 — 공용 열림 시트 8단계는 원본 문 그림에만 맞아 덮으면 벽·문 색이 어긋난다.
- **광장 구성**(`look.plaza`, `beodeulVillage.ts` `PLAZA_LOOKS` — 강가·포구 주제만): 원래(타원 판석 · 우물 · 좌판) · `round` 둥근 광장 + 분수 · `market` 긴 장터 거리 + 기념 원주 + 좌판 줄 · `green` 큰 나무 아래 쉼터(벤치·화단·게시판) · `statue` 네모 광장 + 석상 + 화분·생울타리.
  새 그림은 없다(버들항 기물과 1차 변형). 우물은 어느 구성에서나 하나 남고(가운데가 아니면 광장 가장자리), 광장 가운데 좌표(`data.plaza`)·큰길이 광장을 지나는 줄·문 앞 칸 보고는 그대로다.
  가운데 기물(원주·석상·큰 나무)의 머리 칸은 «뒤로 걸어 지나는» 칸이다 — v2 의 사람 자리 고르기는 그런 칸을 피한다(`place/where.ts` `coverCost`, 명세 은행 둘째 대조: 원주 머리 밑에 선 주민이 가려지고 끝맺음이 옮기며 출구 마감을 한 번 더 썼다).
- **모델이 읽는 것**: 프롬프트·도구 설명·기물 목록·칩셋 목록 그대로(골든 «같다 (157 요청)»). 달라지는 글은 둘이다 — ① 마을 도구 결과의 지붕 이름 자리(`지붕 붉은 기와(roofs red)` → `지붕 <벌 이름>(roofs red)`, +6~17자 · 결과 data 는 같다) ② 벌 집 문에 문 열림 도구를 불렀을 때의 거절 글(영어 한 문단).
- **옛 저장본**: 겉모습이 없는 프로젝트·사람 편집·열쇠 없는 실행은 원본 칸 그대로다. 1차 전 저장본 · 기준 커밋으로 지은 겉모습 게임 둘(강가·포구)을 지금 번들로 열어 1배 그림의 다른 화소 0. 벌 게임을 저장 → 다시 열기에서 `look`(houses·plaza 포함)이 남고 다른 화소 0.
- **뼈대의 몫**(같은 씨앗 여섯 게임에서 한 화소도 다르지 않은 칸): 강가 24.0% → 9.2% · 포구 29.2% → 22.6%. 두 게임 사이 다른 칸 평균: 강가 66.8% → 83.3% · 포구 62.3% → 71.2%. 남은 것은 건물 자리·큰길·강·밭 배치다(씨앗이 정한다).
- **검사**: `test/houseSets.test.ts`(표 · 갈아 끼운 킷 · 집마다 변형 · 마을에서 자리·통행 같음과 도구 인식 · 지붕을 말한 요청 · 문 거절 · 광장 구성) · `test/tilesetLook.test.ts`(갈래 다섯).
- **한계**: 벌은 프로젝트 전체에 걸린다(그 게임의 모든 버들항 맵). 도시 블록 킷·청회색/이끼/통나무 지붕 무리·성당·성은 원래 그림이다. 벌 집에는 문 열림 그림이 없다. 날개채 집의 지붕 이음은 «본채 앞 낮은 지붕» 꼴이다(따로 그린 그림이 아니다).
  광장 구성은 강가·포구 주제만이고 여관이 광장 북쪽에 서는 문법은 그대로다. 변형은 색·재질·소품 차이라 집의 윤곽은 같다.
  새 벌을 더할 때: `tiledata/beodeul-houses/<벌>/parts/` 에 부품과 `ramps.json` 을 두고 `assemble.py` 의 `SETS` 에 재료 규칙을 적은 뒤 조립 → `spec.json` · `tiledata/beodeul-looks/spec.json` 의 `houses` **끝에** 더하고 두 굽기를 돌린다.

## 게임마다 다른 숲·바닥 beodeul-stands (2026-11-13) — 숲 구성 20 · 숲 바닥 · 풀밭 얼룩 · 숲 생김새 아홉

오너(3차 쪽을 보고): «이거 보는데, 나무랑 땅 타일도 좀 다양하게 해야할듯. 특히 숲쪽....».
잰 것(모델 없음, 여섯 게임 × 강가·포구 + 같은 씨앗의 숲 생김새 넷 = 16판, `scripts/content/beodeul-variety/forestFacts.mts` · `forestMeasure.py`):
게임 12판에서 한 맵에 놓인 나무 그림은 평균 6.8가지였지만 세 칸 넘는 나무는 12판을 통틀어 22그루뿐이었다 — 숲은 «이어진 숲 수관 한 장 + 두 칸 덤불» 이었고,
가장 많은 그림 하나가 숲 넓이의 43%(많은 판은 60%)를 덮었다. 걷는 바닥의 그림은 모든 판에서 한 가지(1.00)였고, 숲 생김새 넷은 같은 씨앗에서 숲 칸이 324~393칸으로 거의 같았다.

**무엇이 바뀌나.** 겉모습 한 줄에 갈래 둘이 뒤에 붙는다(`TILESET_LOOK_PARTS` 끝): `look.stand`(숲 구성) · `look.meadow`(풀밭 얼룩). 그림판은 둘째 시트
`tex_beodeul_stands`(`public/assets/beodeul-stands/chipset.png`, 표 `src/assets/beodeulStands.json`, 읽기 `src/assets/tilesetStands.ts`)이고, 고른 게임은 `look.standKey` 에 그 열쇠를 적는다.
둘 다 없는 게임(옛 게임 · 숲 구성 없이 저장된 3차까지의 게임)은 한 글자도 달라지지 않는다(23판의 네 층·통행·이식·1배 그림 해시가 같다).

| 것 | 내용 | 어디서 |
| --- | --- | --- |
| 숲 구성 `stand` 20 | 주 수종 · 곁 수종 둘 · 드문 강조 나무(고목·꽃나무·큰 나무) · 물가 나무 · 덤불 넷 안팎 · 숲 바닥 재질 · 밑풀 킷 목록. 나무 킷 19개(4×5 셋 · 3×4 넷 · 3×3 넷 · 2×2 여덟)에 수종 그림을 나눠 덮는다 — 칸 번호·통행·킷 이름은 그대로 | 그림은 `tilesetLookGrafts`(stand 를 고르면 `trees` 는 겹치지 않는다), 역할별 킷은 `stand.kits` |
| 수종 | 새로 그린 열둘(우산소나무·사이프러스·올리브·참나무·포플러·밤나무·오렌지·무화과(작은 2×2 만 — 3×3 은 잎이 창살로 읽혀 뺐다)·구리빛 너도밤나무·전나무·아몬드 꽃나무·고목)과 덤불 여섯(금작화·도금양·협죽도·노간주·산딸기·큰 고사리) + 2차의 넷(자작·버들·사과·단풍) + 원래 둥근 활엽수 | `tiledata/beodeul-stands/trees` · `tiledata/beodeul-looks/trees` |
| 이어진 숲 수관 | `append-beodeul-forest-canopy.py` 의 짓는 함수(`build_slots`·`canopy_tile`·`shade_tile`)를 그대로 불러, 수관 그림만 그 숲 구성의 수종(주 수종 둘·곁 수종 하나 무리 + 다른 곁 수종 무리)으로 바꿔 다시 짓는다. 같은 씨앗·같은 칸 번호 — 맵은 그대로고 그림만 겹친다(`sources`). 눈에 띄는 곁 수종(꽃나무·단풍 — `flora.loud`)은 수관에 넣지 않는다(여섯 칸 주기로 밝은 수관이 격자를 이뤘다). 숲 남쪽 끝 줄 밑동 사이의 하층 덤불·고사리는 그 숲 바닥의 한 칸 풀·덤불 그림이다(전에는 어느 숲이든 같은 연두 덤불). 그늘 칸을 숲 바닥에 얹은 그림(`shade`)은 따로 굽고 둘레가 모두 숲 바닥인 칸에만 쓴다 | `bake_stands.py` `Canopy` |
| 숲 바닥 6 · 풀밭 얼룩 6 | 낙엽·솔잎·이끼·뿌리 드러난 맨흙·그늘진 풀·볕에 마른 흙 / 들꽃·키 큰 풀·토끼풀·마른 풀·맨흙·짙은 풀. 재질마다 «꼭짓점 넷의 안팎» 15꼴 × 두 벌(가장자리는 코드가 들쭉날쭉하게 깎는다) + 숲 바닥은 나무·밑풀 그림자를 얹은 벌 | `overlays` → `editor/tools/beodeulGroundCover.ts` |
| 풀밭 얼룩 `meadow` 6 | 한 맵의 열린 바닥에 섞는 재질 셋씩. 문 앞·우물 곁은 맨흙(닳은 땅), 물가는 키 큰 풀, 길가는 마른 풀 띠. 바닥 겉모습과 같은 재질·모래와 맨흙 위의 짙은 풀·들꽃은 깔지 않는다 | `meadows` · `worn` · `verge` |
| 숲 생김새 `woods` +5 | `deep`(빈 땅이 가장 많은 한쪽 변을 덮는 깊은 숲) · `groves`(수관 숲은 조금, 나무 덩이를 많이) · `riverside`(물에서 여섯 칸 안) · `orchards`(과일나무 줄 세 뙈기) · `windbreaks`(밭 울타리 곁 방풍림). 뒤에 덧붙였다 | `beodeulVillage.ts` 숲 덩이 단계 |
| 바닥 겉모습 +1 | `terra`(붉은 흙 바닥 · 옅은 판석 길 · 엇갈린 벽돌 광장 — 처음에는 자갈 광장) — 그림판 높이 한도(4096px) 때문에 하나만. 짙은 풀 바닥(`ground-lush`)은 얼룩으로만 쓴다 | `beodeul-looks/spec.json` |

**시공기가 하는 일(숲 구성을 고른 게임만).** ① 나무·덤불 목록을 역할별 킷으로 바꾼다(주 수종 킷 네 번 · 곁 수종 두 번 · 강조 한 번씩 넣어 뽑는다).
② **빈 칸을 모두 훑어 큰 나무가 서는 자리에 세운다** — 마을의 빈 땅은 길·밭·집 사이 좁은 띠라 아무 칸이나 찍으면 세 칸 넘는 나무가 서지 못했다(2,000칸 마을에 3×3 자리 25~70곳, 아무 칸 149번 시도에 0그루).
③ 선 나무 곁에 한두 그루를 붙여 덩이로 키운다. ④ 물에서 두 칸 떨어진 자리에 물가 나무, 물 곁에 갈대. ⑤ 주 수종이 과일나무인 숲 구성이면 씨앗의 셋에 하나는 과수원 한 뙈기(숲 생김새가 `orchards` 면 세 뙈기), 셋에 하나는 밭가 방풍림(숲 생김새가 그것이면 늘).
⑥ 숲 가장자리와 나무 덩이 곁에 그 숲 바닥에 맞는 밑풀(고사리·버섯·그루터기·통나무·바위·들꽃) — 이미 있는 킷이다. ⑦ 남은 빈 땅 채우기도 덩이로(나무·덤불 3~6).
그래서 한 맵이 숲 꼴을 둘 넘게 쓴다(수관 숲 + 나무 덩이 + 물가 줄 + 과수원이나 방풍림).

**바닥 덧그림(`layBeodeulGroundCover`).** 다 지은 맵에 마지막으로 2층(`lowerOverlayTiles`) 투명 칸을 깐다. 덧그림 칸은 ★(통행 + 상위)라 통행 판정에서 건너뛴다 —
**1층 칸·걷는 칸은 그대로다**(시험: 덧그림을 걷어 내도 통행 격자가 같다). 숲 바닥은 숲 수관 칸과 «7×7 창에 큰 나무 칸이 열여섯 넘는» 나무 덩이 둘레 한두 칸에만 깐다
(홀로 선 나무 밑에 깔면 풀밭이 얼룩덜룩한 흙판이 된다). 2층이 이미 찬 칸(물가 둑·집 그림자)은 건너뛰고, 숲 바닥만 나무·밑풀 그림자 칸을 «그림자를 얹은 바닥 칸» 으로 바꾼다.
덩이는 높이 단을 넘지 않고 이벤트 칸·경사로는 비운다. 숲길(`paintBeodeulWildRoute`)에도 깐다. 난수는 칸 좌표·씨앗 해시뿐이다.

**칸 번호·층을 읽는 곳.** 나무는 킷 id(`bd-tree-…`)와 칸 태그 `tree` 로 읽는다 — 숲 구성은 둘 다 그대로라 지우기·옮기기·그림자·낮 빛·마당 도구가 예전처럼 알아본다.
2층을 읽는 곳 가운데 고친 것은 하나다: 마당 도구(`villageQuarterTool`)의 «걷어도 되는 칸» 에 `tex_beodeul_stands` 이식 칸을 더했다(안 그러면 얼룩 위에 마당이 서지 못한다).
마을 뒤에 도는 `dressBeodeulGround`(기초·장작·통·풀포기)는 덧그림 칸을 **빈 칸으로 읽는다** — 처음에는 «2층이 찬 칸» 으로 읽어 얼룩 위의 장작 한 무더기를 건너뛰었고,
얼룩만 고른 게임의 통행 격자가 열쇠 없는 판과 두 칸 달랐다(`ci-vitest-files` 의 `tilesetLook` 시험이 잡았다). 지금은 얼룩만 고른 게임 다섯 × 씨앗 셋의 통행 격자·1층 칸이 열쇠 없는 판과 같다.
얼룩 위에 놓일 2층 꾸밈(낙엽·밑동 그늘·닳은 흙)만 얼룩에 자리를 내준다(놓지 않되 놓은 것으로 세어 뒤따르는 자리 고르기가 같다). 덧그림 이름표는 «숲 바닥 덧그림(…)» · «풀밭 바닥 덧그림(…)» 이다 —
v2 의 자리 낱말 찾기(`place/where.ts`)는 2층 이름표도 보므로 «숲» 을 찾는 사람은 숲 바닥 칸(걷는 칸)에 설 수 있다.

**잰 것(같은 게임 12판의 전 → 후 평균).** 나무 그림 6.8 → 13.0가지 · 나무 크기 2.5 → 3.7가지 · 가장 많은 그림의 몫 0.43 → 0.31(수관 덩이는 전·후 모두 한 그림으로 센다) ·
걷는 바닥 재질 1.0 → 5.4가지 · 가장 많은 바닥 그림의 몫 1.00 → 0.61 · 숲 바닥 0 → 347칸 · 숲 100칸당 밑풀 15.4 → 18.7. 놓인 나무 킷 수는 75.6 → 52.0으로 줄었다(두 칸 덤불 여럿 대신 큰 나무).
숲 생김새는 여전히 좁은 마을에서 숲 칸이 크게 갈리지 않는다(같은 씨앗 50×40: 수관 40~153칸) — 빈 땅이 맵의 3할이라 숲이 설 자리가 적다.

**굽기·관문.** `python3 scripts/content/beodeul-looks/bake_stands.py`(`--check` 는 다시 구워 같은지만) — 새 그림마다 `require_all(context="bundle")`.
그림 85장(나무 69 — 수종·덤불 34 + 같은 수종·같은 크기의 «다른 개체» 35 · 재질 10 · 한 칸 풀·덤불 띠 6)은 Claude Fable 5.2 medium 한 방이고 **3/4 관문 미통과 — 오너 면제**(묶음 `fable-forest-beodeul-2026-11-13`, bundle·shared) — 스토어에는 닿지 않는다.
모양을 코드로 손댄 그림은 없다(색만 허용 색에 붙였다). 그리기 55호출 $9.05(다시 그린 것 9 — 가장자리에 닿음·줄무늬 수관·끊긴 답. 밤나무 큰 그림은 두 번째도 끊겨 첫 그림을 쓰지 않고 뺐고, 무화과 3×3 은 다시 그린 것도 창살로 읽혀 뺐다 — 그 그림을 주 수종으로 쓰던 숲 구성은 올리브·오렌지 비탈 `sunnyslope` 로 바꿨다).

**알려진 한계.** ① 좁은 수종(사이프러스·포플러·전나무)을 넓은 킷 칸에 덮으면 그림 옆 빈 칸도 막힌 칸이다(통행은 킷 칸이 정한다). ② 숲 바닥 가장자리 칸의 그림자 칸은 풀 빛 그대로다(곧은 가장자리는 아래 「숲 맵」 절에서 풀었다). ③ 자연 덧그림이 닮은 수관 칸끼리 번호를 나눠 쓰던 자리(숲 구성마다 100~990 자리, 흔한 꼴은 9~62)는 이웃 꼴의 그림이 보인다 — 흔한 꼴부터 제 그림을 준다.
④ 과수원은 일부러 줄을 맞춘다(같은 그림이 격자로 선다) — 주 수종이 과일나무인 숲 구성(`orchard`)에만 선다. ⑤ 사막·설원·늪 마을과 침엽·혼효를 청한 마을은 숲 구성을 쓰지 않는다(얼룩도 풀밭 칸에만 깔린다).

### 풀 결 `look.grain` (2026-11-14) — 기본 풀 바닥(737)의 변형

오너: 「기본 바닥타일인 풀 타일들도 좀 다양하게 배치할 수 있게끔 해라」 · 「무작위처럼 깔린 것도 맘에 안 들어」. 마을 한 장의 열린 풀 칸은 전부 737 한 칸이었다.

- **무엇.** 겉모습 갈래 `grain`(섞음 넷: `tufted`·`flowery`·`drift`·`stony`, `tiledata/beodeul-stands/spec.json` 의 `grain.mixes`). 새 게임은 늘 하나를 받는다(원래 모습 선택지 없음). `look.grain` 이 없는 게임(옛 게임)에는 한 칸도 깔리지 않는다 — 옛 저장은 화소 그대로다.
- **칸.** 둘째 그림판 꼬리(18,304~)에 바닥 재질 여섯(원래 풀밭 + 바닥 겉모습 다섯)마다: 잔풀 결(같은 화소를 옮긴 통칸 넷) · 우거진 풀/옅은 결(꼭짓점 15꼴 두 벌 + 속 칸 셋 + 속 칸에 얹은 풀 무늬) · 풀 무늬 여섯 종류(원본 시트 27808~27813 의 화소에서 풀밭 색과 여섯 칸에 공통인 밑바탕 점을 뺀 것). 새로 그린 그림은 없다. 굽기 `scripts/content/beodeul-looks/bake_stands.py`(`grain_cells`), 표 `beodeulStands.json` 의 `grains`·`grain`·`grainLabels`.
- **어디에.** 2층 덧그림뿐이다 — 1층 737·3층·이벤트·통행은 그대로라 «풀밭인가» 를 737 로 읽는 도구·검사가 그대로 읽는다. 흩뿌리지 않는다: 우거진 풀은 나무 줄·물가·울타리·바위·절벽 발치를 따라, 옅은 결은 길·광장 곁과 절벽 위 끝을 따라 구간구간 띠로, 풀 무늬는 그 곁의 반지름 한두 칸 무리로(한 무리는 거의 한 종류) 선다. 언덕 뒤(남쪽이 높은 경계) 두 줄은 비운다 — 뒤 비탈이 옆 풀밭과 어긋나지 않게. 2층이 이미 찬 칸·경사로·이벤트 칸·완성된 집 자리에는 깔지 않는다. `editor/tools/beodeulGrassGrain.ts`.
- **언제.** `author_beodeul_town` 이 땅 꾸미기·낮 빛 맞춤을 끝낸 뒤 마지막에(`layBeodeulGrassGrainForLook`). 난수는 칸 좌표·씨앗 해시뿐이라 결을 깔아도 나머지 배치가 달라지지 않는다.
- **도구.** `lay_beodeul_grass({mapId, kind, area?, mix?, seed?})` — `mix`(게임의 섞음, 맵 전체) · `tall`·`pale`·`tufts`·`flowers`·`clover`·`pebbles`(area 안 덩이 하나) · `clear`. v2 에서는 풀에만 있고 꾸미기 카드가 이름을 알려 준다.
- **결은 바닥의 한 부분.** 바닥을 바꾸는 도구(실행기 `compactTouchedMapLayers`)·사람 연필(`setTileSafe`)·실행 중 이벤트(`applyRuntimeMapOverrides`)가 그 칸의 결을 같이 걷는다. 판정(`gameShownChecks`·`discoverability`)·빈 땅 찾기(`quickHouse`·`selectionVillage`)는 결을 바닥으로 읽는다.
- 근거 쪽: `http://mdc2:18301/beodeul-grass-variety.html`. 시험 `test/beodeulGrassGrain.test.ts`.

### 나무 그림 전부 다시 그리기 (2026-11-14, 5차) — 기준작 = 원래 나무 킷 19개

오너 판정(2026-11-14): «나무들의 퀄리티가 너무 제각각이라서 마음에 안 들어. 베스트는 "원래 나무 킷 19개" 정돈데, 그 수준에 맞게끔 싹 갈아엎어줘». 섞인 숲 구조는 그대로 두고
**2차·4차·4차 b 의 나무·덤불 그림 97장과 한 칸 풀·덤불 띠 6장을 전부 다시 그렸다**(파일 이름·캔버스·킷·통행은 그대로 — 타입스크립트는 바뀌지 않는다). **3/4 관문 미통과 — 오너 면제**(묶음 둘을 `--replace` 로 다시 적었다).

- **기준작에서 잰 것**: 19장이 쓰는 색은 24색뿐(잎 여섯 단 `#071d1b #063328 #104c2f #296535 #497f3c #94b353` + 드문 `#8cbf5f`, 나무껍질 넷 `#2e2016 #4c3620 #70502e #967042`). 수관은 5~10 px 잎 뭉치가 겹겹이 쌓이고,
  뭉치 사이는 어두운 선이 아니라 명암 단과 점묘로 갈린다. 윤곽은 톱니처럼 불규칙하고, 빛은 왼쪽 위, 줄기는 굵고 뿌리가 옆으로 퍼진다. 앞 판의 그림은 매끈한 «방울» 수관·가는 줄기·단순한 윤곽이라 옆에 놓으면 떨어졌다.
- **그린 쪽**: Claude Fable 5.2 medium 일꾼 셋이 저장소 밖에서 코드 도트로 그렸다(생성 이미지·흐림·축소 없음, 계약 `STYLE.md`). 활엽수(참나무·밤나무·너도밤나무·사과·단풍)는 원래 킷의 수관 조각을 다시 배치하고 색을 옮겼고,
  침엽·버들·포플러·고목과 올리브·오렌지·무화과·꽃나무·자작·덤불은 뭉치 찍기로 그렸다. 수종마다 첫 그림을 원래 킷 옆 2배·4배로 감독이 보고 넘겼다.
- **색**: 수종마다 잎 여섯 단(어두운 끝은 원래 값, 가장 밝은 단은 `#94b353` 을 넘지 않는다 — 꽃나무만 예외)과 줄기 넷을 `spec.json` `flora[수종].ramp`·`trunk`(밝은 → 어두운)에 적었다. 이어진 숲 수관·솟은 머리는 이 그림에서 다시 지어진다.
  2차의 `species.birch|maple.canopy` 도 새 단으로 바꿨다.
- **남은 약점**(감독이 본 것): 구리빛 너도밤나무·단풍은 원래 킷에서 가장 멀다(색이 세다), 무화과는 성긴 묘목으로 읽힌다, 3×3 원래 킷은 줄기 없는 큰 덤불이라 새 3×3 나무의 수관이 그보다 작다.
- 그림 원본·도구: `~/z-project/assistant-fable-runs/redraw/beodeul-variety/r5/`(`STYLE.md`, 일꾼별 `a|b|c/` — 그리기 코드·시트·`flora.json`·`REPORT.md`), 재고 `../TREE-INVENTORY.md`.

### 숲 맵에서 도장 없애기 (2026-11-13, 4차 뒤)

4차 표본은 모두 마을이었다 — 숲은 맵 구석 한 덩이. 오너는 «특히 숲쪽» 이라 했으니 **숲이 맵의 대부분인 맵**을 여섯 게임으로 지어 1배·3배로 봤다
(`scripts/content/beodeul-variety/forestMaps.mts`: 숲 도로 `author_wild_route` 40×30 · 숲길 `author_forest_route` 의 forest/edge/field 32×40 · 숲 생김새 `deep` 마을. `--project` 는 그 맵이 시작 맵인 프로젝트를 남겨
플레이어에서 본다 — `scripts/qa/runtime/beodeul-forest-look.scenario.mjs`). 거기서 드러난 것과 고친 것:

| 드러난 것 | 까닭 | 고친 것 |
| --- | --- | --- |
| 숲길(나무 composer)의 나무가 조각나 있었다 — 2차의 수종(`trees`) 게임도 | composer 는 그림마다 칸의 «덮개 값» 으로 겹침·층을 정하는데 겉모습이 그림을 바꿔도 원래 활엽수의 값을 썼고, 줄기 칸을 원래 줄기 그림으로 다시 바꿨다 | 그림판이 킷마다 덮개 값을 굽는다(`stand.cover` · `parts.trees.options[].cover`). `beodeulForest.ts` `withLookPictures` 가 그 값과 킷 칸을 쓰고 줄기 다시 그리기를 건너뛴다 |
| 숲 도로에 숲 바닥이 한 칸도 없었다 | 숲 도로는 풀을 «숲 장면 잔디» 칸으로 바꾸는데 덧그림이 그 칸 번호를 다른 표에서 읽어 −1 이었다. 겉모습도 «방금 칠한 맵이 있는 프로젝트» 로 다시 골라 없음이 됐다 | `beodeulGroundCover.ts` 가 `beodeulForestComposer.json` 에서 읽고, 숲 도로·숲길은 `activeTilesetLook`(도구가 시작할 때의 겉모습)을 쓴다 |
| 이어진 숲 수관이 여섯 칸마다 되풀이 | 수관 오토타일은 96×96 그림 한 장을 칸으로 자른 것 | **나무 머리로 덮는다**(`raiseBeodeulCrowns`): 그 숲 구성의 수종 그림에서 줄기를 잘라 낸 «머리»(`stand.crowns`)를 세 칸 × 두 칸 구역마다 자리 해시로 골라 4층에 얹는다. 주 수종이 절반 남짓, 가까운 구역과 같은 그림은 피하고, 눈에 띄는 곁 수종과 네 칸 폭 큰 머리는 스무 구역에 하나꼴로 서로 떨어뜨린다. 머리의 모든 칸이 «숲이고 남쪽 두 칸도 숲» 일 때만 — 걷는 칸과 주인공 머리를 덮지 않는다 |
| 숲 남쪽 끝 줄(밑동 줄)이 여섯 칸 주기 | 위와 같다 | **앞줄 나무**(`plantFrontTrees`): 그 숲 구성의 나무 킷을 자리 해시로 골라 밑동을 끝 줄(3층, 상위 아님)에 두고 윗줄은 4층. 열에 넷은 비운다 |
| 같은 나무 그림이 한 맵에 수십 번 | 수종·크기마다 그림이 한 장 | **다른 개체 그림 35장**(주·곁 수종의 3×3 둘째·셋째, 3×4 둘째, 2×2 둘째 — 수관 윤곽·기울기가 다르다. 2차의 버들도 3×4·3×3 둘째 그림을 받았다). 킷 칸에 덮지 않고 «그 킷의 다른 그림» 으로 찍는다(`project/standKit.ts` `standVariantKit` — 킷 id·통행·위아래는 원본 그대로, 칸만 숲 그림판 이식 칸). 놓기 도구는 `lookKit` 이 자리 해시로, 마을 시공기는 일곱 칸 안의 같은 킷과 다른 그림으로 고른다. 도구는 `houseSetBaseTiles`/`kitBaseTile` 로 변형 칸을 원본 킷 칸으로 되읽는다. **발자국도 원본 그대로다**: 변형 그림이 비운 칸이라도 원본 킷에서 막힌 칸이면 굽기가 빈 그림 칸을 하나 둔다(`bake_stands.py` `variant_cells`) — 처음에는 비워 둬 그림 167장 가운데 66장의 82칸(주로 나무 왼쪽 아래 칸)이 걷는 칸이 됐고, 숲 구성 게임만 던전 장치·적 자리가 달라졌다 |
| 숲길의 나무 열에 여섯이 같은 3×4 킷 | 그 꼴의 그림이 주 수종 한 킷뿐 | 주·곁 수종의 3×3 그림도 윗줄을 비워 3×4 자리에 선다. 강조 나무·물가 나무(주·곁 수종이 아닐 때)·눈에 띄는 곁 수종은 숲 덩이에서 빼거나 꼴마다 한 그림만 남긴다. 숲길 표본에서 가장 많은 그림 한 장이 선 횟수 64 → 13(나무 157그루), 그림 가짓수 17 → 22~29 |
| 걸어 넘는 한 칸 풀·덤불이 게임마다 같은 그림 | 고사리·헤더 덤불·들꽃 킷 열두 개가 원본 그림 | 숲 바닥 종류마다 여섯 그림 띠(`tiledata/beodeul-stands/small/`, `stand.small`) — 그 킷들의 그림을 덮는다 |
| 숲 끝이 길과 나란한 곧은 선(숲 도로) | 숲 칸이 «길 둘레 한 칸을 뺀 전부» | 숲 구성을 고른 게임만: 끝에 닿은 두 칸 × 두 칸 덩이를 자리 해시로 열에 넷쯤 덜어 내고(맵 끝 두 칸은 그대로) 수관 모양 규칙으로 다시 다듬는다. 덜어 낸 자리에 그 숲 구성의 덤불(막힘)과 한 칸 풀. **걷는 칸이 조금 늘어난다**(전에 걷던 칸은 그대로) |
| 숲 바닥이 길·절벽을 따라 자로 그은 선, 네모난 덩이, 맵 끝의 띠 | 덩이 둘레를 고르게 한두 칸 번지게 했다 | 덧그림을 못 까는 칸에 붙은 가장자리 칸은 반쯤 비우고, 볼록한 모서리 칸을 두 번 깎고, 맵 끝 줄의 풀밭 칸·맨 윗줄의 수관 칸에는 깔지 않는다. 풀밭 얼룩은 아홉 칸 물결로 드물고 크게, 마른 풀은 짙은 풀·붉은 흙 위에 깔지 않는다 |
| 여섯 게임 가운데 둘이 같은 숲 구성 | 게임끼리 서로를 모른다(열쇠 해시뿐) | **퍼뜨려 고르기**: `chooseTilesetLook(table, key, taken)` — 같은 사람의 다른 게임들이 이미 쓴 겉모습을 주면 갈래마다 가장 덜 쓴 선택지 안에서, 숲 구성은 다른 게임이 안 쓴 주 수종을 먼저 고른다. 편집기는 조수 요청을 보낼 때 이 기기의 기록(`src/ai/piAgent/gameLooks.ts`, localStorage, 스물네 게임)을 `lookTaken` 으로 싣는다. 기록이 없으면 전과 같다 |
| «깊은 숲»(던전 주제 forest — 청사진 장소 종류 `deep-forest`)은 숲 구성을 골라도 옛 수관 그대로 | 숲 던전은 제 수관 쓰기(`dungeonTools.ts`)를 쓰고 나무 머리·숲 바닥을 부르지 않았다. 빈터 바닥도 공용 잔디가 아니라 잔잔한 3×3 잔디라 덧그림이 풀밭으로 읽지 못했다. 명세 은행 게임의 숲 맵(jrpg-w2·jrpg-x1 「속삭임 숲」)을 보고 알았다 | `dungeonTools.ts` 가 수관을 쓴 뒤 `raiseBeodeulCrowns` 와 `layBeodeulGroundCover`(새 옵션 `ground` — 빈터에서 흔한 1층 칸을 풀밭으로 넘긴다)를 부른다. v2 던전의 적·상자 자리 고르기는 숲 바닥 덧그림을 «덧칠 없는 칸» 으로 읽는다(`standGroundCoverTile`, `assets/tilesetStands.ts`) — 걷는 칸과 이벤트 자리가 열쇠 없는 숲과 같다. 늪(진흙 바닥)은 나무 머리만 받는다. **겉모습 마감은 던전을 다 지은 뒤에 한다**(`FloorOpts.finish` — `authorDungeon` 이 층 잇기·주제 장치·적·상자를 놓은 뒤에 부른다): 수관 바로 뒤에 깔면 2층 덧그림을 «찬 칸» 으로 읽는 장치 놓기(`dungeonGimmicks.ts` `occupiedAbove`)가 다른 자리를 골랐고, v2 던전 빌더의 씨앗 넷 고르기(`SEED_TRIALS`)가 다른 배치를 뽑았다(명세 은행 lay-base-ruins·lay-main-ruins 에서 드러났다). 덧그림은 이벤트 밑에도 깐다(`underEvents`) |
| 숲 바닥 한가운데 풀빛 네모(수관 남쪽 끝 줄과 그 아래 그늘 칸) | 숲 칸의 2층 그림을 통째로 건너뛰었다 — 그늘 칸을 숲 바닥에 얹어 구운 그림(`stand.shade`)이 쓰이지 않았고, 끝 줄 칸(줄기·뿌리)은 얹어 구운 그림이 없다 | 그늘 칸은 얹어 구운 그림으로 바꾸고, 끝 줄 칸은 3층이 비어 있으면 그 수관 칸을 3층으로 올리고 밑(2층)에 숲 바닥을 깐다(수관 칸은 어느 층에서나 막힌 칸). 3층에 앞줄 나무의 밑동이 서 있으면(밑동 줄만 3층, 위 줄은 4층) 그 밑동도 4층으로 올린다 — 밝은 숲 바닥(붉은 흙·마른 풀)의 깊은 숲에서 앞줄 나무 발치가 풀빛 띠로 남았다(작은 숲 던전 한 장에 열다섯 칸 안팎) |
| 과수원이 아무 숲에나 | 숲 생김새 `orchards` 를 숲 구성과 따로 골랐다 | 주 수종이 과일나무인 숲 구성(`stand.orchard`)에만 과수원을 둔다 |

표(`beodeulStands.json` version 2)에 숲 구성마다 붙은 것: `cover` · `variants`/`variantCover` · `crowns`(머리마다 `accent`·`dominant`) · `small` · `shade` · `loud`(눈에 띄는 곁 수종의 킷) · `dominant`(주 수종 이름) · `orchard`.
숲 수관 위의 머리·앞줄 나무는 모두 **이미 막힌 숲 칸 위**라 통행이 달라지지 않는다(시험: 4층의 숲 그림판 칸은 모두 막힌 칸). 겉모습이 없는 게임·옛 저장은 한 칸도 달라지지 않는다.
그리기는 이 판 51호출 $8.24(다시 그린 것 10 — 오른쪽 가장자리에 닿은 변형 일곱·읽지 못한 답 하나·생각에 한도를 다 쓴 띠 하나와 버들 하나), 4차부터 모두 106호출 $17.29.

**남은 것.** ① 수종마다 그림이 두세 장이라 한 수종이 대부분인 숲(솔숲의 우산소나무, 올리브 숲)에서는 같은 나무가 열 번 넘게 보인다 — 줄·격자로 서지는 않는다. ② 숲 수관의 북·동·서 끝과 폭이 좁은 숲 띠는
수관 오토타일 그대로다(머리가 설 «남쪽 두 칸» 이 없다). ③ 주 수종이 같은 숲 구성 둘(올리브 숲·양지 비탈)은 닮았다 — 퍼뜨려 고르기가 그 둘을 한 사람의 게임에 같이 주지 않을 뿐이다.
④ 퍼뜨려 고르기는 한 기기의 기록이다 — 다른 기기·다른 사람의 게임과는 여전히 우연히 겹친다.
⑤ 숲 바닥은 칸 단위 덧그림이라 바닥과 밝기 차가 큰 짝(밝은 황야 바닥 + 짙은 이끼 숲 바닥)에서는 가장자리가 직각 계단으로 읽힌다(명세 은행 jrpg-x1 「물안개 마을」 북서쪽에서 봤다).

**명세 은행에서 본 것 하나(숲 코드가 아니라 문 자리 고르기).** 숲 생김새가 바뀌면 마을의 빈 땅이 달라져 던전 문 자리(`pickDungeonGateSpot`)가 다른 단계에서 잡힌다 —
jrpg-x1 은 광산 문이 «서쪽 길 끝»(두 칸 폭 길이라 이벤트 둘)에서 «동쪽 길 곁 갱구 그림»(이벤트 하나)으로 옮겨 이벤트 합계가 하나 줄었다. 뒤 턴에 이은 동굴은 그 서쪽 길 끝을 쓰지 못하고
그림 없는 서쪽 가장자리 칸 (0,8)을 요청했다(이벤트 id 에서 되찾은 칸). 까닭은 앞 턴의 끝맺음이 그 길 끝에 세운 「막힌 길」 표지로 본다 — 자리 고르기는 이벤트 옆 칸을 쓰지 않고,
`linkBuiltPlaces` 는 표지를 걷고 잇지만 `build_places` 의 `linkChild` 던전 갈래는 걷지 않는다. 중간 상태를 직접 찍어 보지는 않았다. 고치지 않았다.

## 바닥은 정착지의 급을 따른다 (2026-11-14) — 시골은 굽이치는 흙, 읍은 반듯한 돌

오너(2026-11-14, 참고 마을 그림 여섯 장): «이 사진들의 마을을 연구해서 개선을 공격적으로 해라» · «광장의 바닥 타일도 항상 같은게 맘에 안들고 무작위처럼 깔린 것도 맘에 안 들어. 그리고 바닥 타일들이 단순 잔디 밭 뿐만 아니라 좀 더 다양해야할거같음» · «그래 광장이 이렇게 깔끔해야 맞지» · «"강자갈 마당" 은 너무 어색하군» · «맞긴 한데, 내가 보낸 사진들처럼 유려한 마을이었음 좋겠군».
전에는 마을이 어떤 급이든 풀밭 위에 회색 포석 길이 직각으로 지났다(화면의 풀 57~67% · 흙+나무 17~24% — 참고 그림은 풀 52~65% · 흙+나무 27~39%). 성벽 마을도 성벽 안이 잔디밭에 밭 셋이었다.

**급은 사실에서만 정한다**(`beodeulSettlementRank.ts` `settlementRank` — 요청 낱말·이름을 보지 않는다): 성벽이 있거나 광장을 청했으면 **읍**, 흩어진 농가이거나 집 셋 이하면 **작은 마을**, 그 밖은 **마을**. 풀밭 테마(강가·포구)만 바닥이 급을 따른다 — 사막·설원·늪은 제 바닥 표본 그대로다.

| 급 | 길 | 모이는 곳 | 바닥 |
|---|---|---|---|
| 작은 마을 · 마을 | 흙길(«버들항 모랫길» — 가장자리가 무른 흙 오토타일). 돌 포장 없음 | 우물을 품은 흙 마당 | 흙 한 몸: 길이 굽이치며 부풀고 귀를 내밀고, 문 앞마다 닳은 자리 |
| 읍 | 길 포석 | 테를 두른 네모 광장(청했을 때) | 성벽 안 전부 안뜰 판석 · 풀은 네모 화단으로만. 성벽이 없으면 광장 둘레와 길섶만 |

두 말씨를 섞지 않는다 — 시골의 흙은 굽이치고(`beodeulCommons.ts`), 읍의 돌은 반듯하다(`beodeulTownCore.ts`). 포구는 급과 따로 돌 둑을 낸다(`beodeulQuay.ts`), 시골 마을의 빈 땅에는 밭이 더 선다(`beodeulLandUse.ts`). 큰 파일 `beodeulVillage.ts` 에는 훅만 있다.

- **흙 몸(`planCommons`)**: 길마다 칸 줄을 앞뒤 여덟 칸 평균으로 눅여 직각 굽이를 깎고, 아홉 칸 물결로 옆으로 세 칸까지 떠돌게 한 줄을 따라 반지름이 달라지는 흙 원을 찍는다. 붙들린 칸(길 끝 · 문 앞 · 계단과 다리 곁 · 맵 끝)에서는 제자리. 모이는 곳은 타원 마당 + 가까운 문 앞으로 뻗는 혀, 일터 앞 작은 마당, 집마다 문 앞 닳은 자리, 넓은 흙 안의 작은 풀 섬. 흙이 떠난 길 칸은 풀로 돌아가되 걸음 자리로 비워 둔다(나무·밭이 앉으면 그 길로만 닿던 윗단 조각이 갇힌다). 배치가 마당 자리를 주면(`layout.yard` — 칸 목록이나 네모) 그 자리를 칠한다.
- **가장자리와 문 곁(`beodeulEarthDressing.ts`)**: 흙 가장자리와 물가를 따라가는 꽃·고사리·잔돌 띠(끊겼다 이어진다), 집마다 문 쪽 옆벽의 살림 무더기(통·상자·자루·항아리 둘셋).
- **읍의 광장(`squareRing` · `squareApproaches`)**: 네모로 깔고 바깥 한 줄을 길 포석으로 길과 한 번에 칠한다 — 길 오토타일의 연석이 그대로 광장의 테다(새 그림 없음). 안은 게임 열쇠로 고른 한 가지 돌(`SQUARE_FLOORS`: 청회색 판석 · 안뜰과 같은 판석). 강자갈 마당은 목록에 없다. 길은 변 가운데로 곧게 들어오고, 가운데 기물은 축 위, 좌판은 남쪽 안줄에 한 줄, 등은 네 모서리 안쪽.
- **읍의 포장 중심부(`planTownCore` · `townPrecinct`)**: 안뜰 판석 + 네모 화단(나무 한 그루나 덤불 + 풀꽃, 풀 몫은 안뜰의 여섯에 하나까지) + 길가 등 + 벽 밑 화분·긴 의자 + 넓은 안뜰의 좌판·수레. 밭·숲보다 먼저 자리를 잡으므로 성벽 안에 밭이 서지 않는다. 성벽 읍은 청한 집 수의 두 배까지 세운다.

- **포구의 돌 둑(`planQuay`)**: 잔교가 설 남향 물가를 양옆 열두 칸까지 따라가 앞줄이 곧은 가장 긴 구간(일곱 칸 이상)을 세 줄 깊이 판석 띠로 깐다. 앞줄보다 두 줄까지 들어간 물가는 메운다 — **물은 메우는 쪽으로만 바꾼다(뭍을 넓힌다), 새로 파지 않는다.** 물 칸의 그림·물가 테·물 위 기물·잔교 몸통은 건드리지 않는다. 잔교의 뭍 끝이 둑 위에 서고, 뒷줄에 그물 말림대·통발·생선 상자, 앞줄에 네 칸마다 계선주·통·밧줄. 남쪽이 바다인 코드 지형 포구만(잔교 그림이 남쪽으로만 뻗는다) — 동·서 물가와 강가 어촌의 강둑에는 서지 않는다.
- **빈 땅의 쓰임(`emptyWindows` · `planLandPlots`)**: 건물·기물·밭·울타리가 하나도 없는 화면(20×15 창, 다섯 칸 걸음)을 세고, 그런 창을 가장 많이 채우는 자리에 울타리 두른 밭을 하나씩(여섯 번까지). 바닥과 울타리만 — 기물은 놓지 않는다. 울타리 문에서 길까지 걸어갈 수 있는 자리에만 선다. 시골 마을·스스로 자리를 잡는 배치만(조수가 자리를 준 마을·읍·숲속 빈터 마을에는 쓰지 않는다).

**다른 파일이 읽는 것**: `settlementRank(facts)` · `settlementGround(facts)`(급과 흙길·흙 마당·포장 중심부·둑 여부), `readSettlementAreas(map, tileset)`(지은 맵의 칸 목록 — `earth` 흙 · `earthEdge` 흙에 맞닿은 풀 · `yard` 흙의 넓은 속 · `street` 길 포석 · `court` 안뜰·광장 판석 · `quay` 물에 맞닿은 포장), 도구 결과의 `data.rank` · `data.square`(광장 네모 둘레와 안 돌 이름) · `data.quay`(둑 네모와 칸 수) · `data.landPlots`(빈 땅에 더 선 밭 수).

잰 것(모델 없음, 같은 요청·씨앗 전/후 — 전 = 이 변경 앞 가지 + main, 후 = 이 가지):

| 무엇 | 전 | 후 |
|---|---|---|
| 30마을 탐침: 집 · 못 닿는 문 · 못 앉힌 자리 · 광장 마을 | 120 · 1 · 3 · 3/30 | 120 · 1 · 3 · 3/30 |
| 30마을 탐침: 막다른 칸 · 못 닿는 윗단 칸 | 83 · 1069 | 78 · 739 |
| 빈 창(1,181창 가운데 건물·기물·밭·울타리가 하나도 없는 창 — 나무·덤불·풀·꽃·바위는 세지 않는다) | 36 (3.0%) | 30 (2.5%) |
| 포구의 둑(항구 17 · 포구 5 · 포구 23) | 없음 | 39 · 35 · 24칸, 셋 다 잔교가 둑에서 뻗는다 |
| 곧고 폭이 한결같은 흙·길 토막(일곱 칸 이상, 풀밭 시골 18판) | 133토막 1,430칸 | 34토막 301칸 |
| 문 앞이 흙인 집 · 문 앞이 마당에 닿는 집(118채) | 57 · 0 | 117 · 49 |
| 화면의 흙+나무 몫: 강가 · 언덕 · 작은 마을 | 18 · 17 · 24% | 34 · 34 · 30% |
| 성벽 안 풀 몫(성벽 장터 17 · 성벽 읍 5 · 성벽 마을 29) | 79 · 78 · 77% | 4 · 6 · 5% |
| 성벽 안 밭 · 집(같은 세 판) | 3·0·1 · 5·5·4 | 0·0·0 · 9·6·5 |
| 맵 가장자리에 닿은 길 줄(30마을) — 네 칸 이하 · 다섯 칸 넘는 것 | 60 · 11 | 61 · 10 |
| 문 앞(문 폭 ±1칸, 아래 두 줄)에 사람이 설 자리가 있는 건물(206채) | 187 | 188 |

같이 고친 옛 결함: 코드 지형에서 제 길이 굽어 돌아와 계단 옆 절벽 끝을 지나면 계단을 못 놓아 큰길이 단에서 끊겼다 — 옆면의 높은 쪽 칸은 이미 높은 단인 길이어도 된다. 숲 덩이가 윗단 조각의 하나뿐인 들목을 막던 것은 «길에서 못 닿는 땅은 숲이 덮는다» 규칙을 시골 마을·읍에도 걸어 줄였다. 도시 형태 자(`cityForm.ts`)는 흙 귀를 막다른 거리 토막으로 세지 않는다.

빈 창은 흙 몸만 깐 때 56 (4.7%)까지 늘었다가(흙이 떠난 길 자리를 비워 두어 밭이 덜 섰다) 빈 땅의 밭으로 30 이 됐다. 막다른 칸은 그 밭마다 울타리 문 앞 흙길 끝이 한 칸씩 세어져 72 에서 78 이 됐다(전 83).

명세 은행(2026-11-15, 54게임 전·후)에서 드러나 고친 세 가지 — 흙 몸이 길로 세어지는 데서 왔다:

- 흙은 맵 가장자리 두 줄에 새로 나지 않는다(`planCommons` — 가장자리에 닿는 것은 뼈대 길뿐). 흙이 가장자리까지 부풀자 출구 없는 길 끝이 생겨 끝맺음이 «막힌 길» 표지를 세웠고(은행 4 → 15개) 출구 폭이 넓어졌다(다섯 칸 넘는 가장자리 길 줄 11 → 29).
- 조수가 고른 밭·목초지·과수원 자리는 흙이 차지하지 않는다(시공기의 `askedPlots` — 자동 배치의 밭 자리는 붙들지 않는다, 마당이 줄어든다). 흙 몸이 밭보다 먼저 앉아 청한 밭이 서지 못했다(lay-main-farm 밭 1 → 0).
- 넓은 흙 마당의 속에는 사람이 서도 된다(`standableYard` — 길로 세는 흙 칸 가운데 둘레 여덟 칸이 모두 길인 칸. `ai/v2/place/where.ts` 의 «사람은 길 위에 서지 않는다» 값이 여기서는 붙지 않는다). 폭 한두 칸 길 줄기·문 바로 앞 칸·포석 거리는 그대로 피한다. 고치기 전에는 문 앞에 설 자리가 있는 건물이 187 에서 134 로 줄었다.

**자갈 재질은 시골·마을 급에 쓰지 않는다**(오너 「"강자갈 마당" 은 너무 어색하군」 — 자갈 마당은 어느 게임에도 나오지 않는다. 읍의 돌 포장은 그대로다):

- 바닥이 이미 흙인 겉모습(frontier 맨흙 · terra 붉은 흙)의 흙길 재질(`tiledata/beodeul-looks/spec.json` 의 `track`)이 자갈(`road-gravel`)이어서 정착지의 흙 몸이 회색 자갈 마당으로 칠해졌다. 둘 다 다진 흙(`road-dirt`)으로 바꿔 다시 구웠다 — 그림판에서 바뀐 칸은 두 겉모습의 흙길 칸 718개씩뿐이고 새 그림은 없다. 이제 어느 겉모습도 `track` 에 자갈을 쓰지 않는다(시험이 지킨다).
- (2026-11-15 뒤집음) 자갈 광장 겉모습에서 둑만 청회색 표본으로 바꾸던 갈래와 `tilesetLookPlaza` 는 걷었다 — 아래 «읍은 어느 게임에서도 다듬은 포장» 에서 자갈 광장 자체가 표에서 없어졌다.
- 맨흙 겉모습에서는 다진 흙과 바닥 흙의 색 차이가 한 단쯤으로 옅다.

안 된 것: 집이 마당을 둘러서는 배치(이 절을 쓸 때는 자동 배치가 집을 모이는 곳에서 12~30칸 떨어뜨렸다 — 아래 「마당 먼저, 집은 그 테두리」 가 맡았다) · 띠 지형 길(성벽·옛 지형)은 길 줄을 몰라 흙이 부풀기만 하고 굽이치지 않는다 · 읍의 집을 벽을 맞댄 구획으로 줄 세우기(집 사이 한 칸 띄우기가 그대로다) · 광장을 보는 건물 셋 이상(배치가 정한다) · 광장 안 돌은 두 가지뿐이다 · 둑은 남쪽 바다만 · 과수원·방목지·못 가장자리는 넣지 않았다(나무·양·기물이 든다).

### 실모델 확인 판 r5 에서 드러나 고친 셋 (2026-11-15)

Sonnet 5.5 로 지은 두 게임(«갈매기 포구의 꺼진 등대» · «물레강 마을»)에서 나온 시공기 결함이다. 오너의 기준은 그대로다: «그래 광장이 이렇게 깔끔해야 맞지» · «"강자갈 마당" 은 너무 어색하군».

**읍은 어느 게임에서도 다듬은 포장** — 겉모습(`tiledata/beodeul-looks/spec.json`)은 길·광장 칸의 그림을 게임 통째로 바꾸므로, 읍이 어떤 겉모습을 받아도 포장이 나오게 표를 고쳤다. 포구 읍이 steppe 를 받아 광장은 둥근 회색 강자갈, 광장 테와 거리는 맨흙으로 깔렸었다(광장 테는 길 재질로 깐다 — 길이 흙이면 광장과 거리 사이에 흙 띠가 선다).

| 겉모습 | 거리 | 광장 |
| --- | --- | --- |
| steppe | 다진 흙 → 붉은 벽돌(턱) | 강자갈 → 점판암 |
| heath | 자갈 → 옅은 판석(턱) | 점판암 그대로 |
| frontier | 널 → 옅은 판석(턱) | 강자갈 → 점판암 |
| terra | 옅은 판석 그대로 | 강자갈 → 엇갈린 벽돌 |

- 이제 어느 겉모습도 `plaza-cobble` · 거리의 `road-dirt` · `road-gravel` · `road-plank` 를 쓰지 않고 길 가장자리는 모두 턱(`kerb`)이다(시험이 지킨다). 시골·마을 급의 흙 몸(`track`)은 그대로 다진 흙이다. 새 그림은 없다 — 그림판의 재질 칸만 다시 구웠다.
- 그림판에 남은 강자갈·자갈·널 재질(`plaza-cobble` · `road-gravel` · `road-plank`)은 어느 겉모습도 가리키지 않는다.

**광장의 놓기 규칙**(`editor/tools/beodeulSquareGuard.ts`) — 시공기가 광장에 원주·우물·좌판을 놓은 뒤 조수가 그 위에 우물 하나·돌 수조 하나·좌판 셋을 더 찍었고 아무것도 막지 않았다. 우물·수조(꼬리표 `water`)는 `stamp_object` 의 발자국 검사 대상이 아니어서 다른 기물 위에 그대로 찍혔다.

- 시공기는 읍 광장의 네모(테 포함)를 맵 로케이션(이름 «광장», 꼬리표 `town-square`)으로 적는다. 규칙은 그 표시가 있는 맵에만 붙는다 — 옛 맵은 그대로다. 로케이션을 읽는 다른 곳은 모두 제 꼬리표로 거르므로 이 표시에 반응하지 않는다.
- 자리: 테 줄(바깥 한 줄) · 안(돌바닥) · 가운데(안에서 두 칸 들어간 네모).
- 물 기물·기념물(킷 꼬리표의 낱말 water · monument · fountain · well · statue · obelisk · 우물 · 분수 · 석상 · 원주, 아래층 그림이 없는 서는 킷만)은 한 광장에 하나다. 둘째는 한 줄 까닭과 광장 밖 가까운 자리를 적어 거절한다.
- 그 밖의 소품은 안쪽 가장자리 줄에만 선다(발 하나가 안의 맨 바깥 줄에 닿고, 가운데 자리와 테 줄은 밟지 않는다). 광장 위 기물끼리는 겹치지 않는다. `onOverlap:'replace'` 는 밑의 것을 지우므로 겹침이 아니다.
- `stamp_object` 는 발자국 검사 밖에서 이 규칙을 본다. `onOverlap:'nearest'` 는 규칙·발자국·길 끊기·보호 칸을 모두 통과하는 가까운 자리(둘레 9칸)로 옮기고 그 사실을 결과에 적는다.
- 시공기 자신도 따른다: 가운데 기물이 선 광장의 우물은 광장 밖 곁 빈 땅에 서고(전에는 테 줄 모서리에 섰다), 등은 좌판 줄보다 먼저 네 안쪽 모서리에 선다(줄이 먼저 서면 등이 안으로 밀려 한쪽에 몰렸다).
- 가운데 기물의 네모는 통째로 테 안쪽 돌바닥에 든다. 광장 구성 «큰 나무 쉼터» 의 나무(4×5)가 윗줄을 테 줄에 걸쳐 앉아 찍기 도구가 «길을 끊는다» 며 거절했고, 가운데 기물 없이 광장이 섰다(`test/beodeulObjectSets.test.ts` 가 잡고 있었다).
- 옮겨 찍는 자리는 발이 길 칸(거리 · 광장 테) 위가 아닌 곳만 고르고, 광장 밖으로 밀려난 물 기물·기념물은 이미 선 같은 급 기물에서 두 칸 넘게 띄운다.
- 모델이 읽는 글: 거절·옮김 글 다섯 줄(영어, 고정 글자 약 500자)뿐이다. 프롬프트·도구 설명은 그대로다(golden 157 요청 같음).

**출구 없이 맵 가장자리까지 간 길**(`ai/v2/place/roadStubs.ts`, 끝맺음 `dead-end-roads` 단계가 「막힌 길」 표지보다 먼저 부른다) — 시작 자리 쪽 흙길이 가장자리까지 가 거기서 끝났고, 표지 둘과 이정표가 섰고, 주민 하나가 가장자리 칸에 서 있었다.

- 가장자리 길 묶음(4칸 이하, 2칸 안에 다른 맵으로 가는 이동이 없다)에서 길을 따라 한 겹씩 들어간다. 멈출 데: 시작 자리·착지 칸·이벤트(길 곁 한 칸의 사람·문 포함) · 2칸 안의 시공기 집·기물 · 넓어진 길(마당) · 갈림목(그 겹을 걷으면 안쪽 길이 둘로 갈라진다 — 모퉁이 한 겹을 남긴다).
- 멈춘 겹 앞의 남는 길은 곁의 맨 바닥 타일로 되돌리고, 새 길 끝은 같은 길 재료로 다시 칠해 가장자리 그림을 맞춘다. 걷는 칸은 줄지 않는다.
- 가장자리 겹은 좁게 본다(그 칸 위의 이벤트·착지, 바로 곁의 집·성문만) — 집이 맵 끝 가까이 있어도 길은 가장자리 한 칸 앞에서 끝난다. 성문이 맵 끝에 선 읍처럼 멈출 데가 가장자리 자체면 건드리지 않고 예전대로 표지가 선다.
- 다섯 칸 넘게 가장자리에 닿은 흙 마당은 길 묶음으로 보지 않는다(예전 그대로).
- 바깥 맵의 사람은 맵 끝 칸에 서지 않는다(`ai/v2/place/where.ts` — 안쪽에 설 칸이 하나도 없을 때만 남긴다).

시험이 몰랐던 것 둘도 같이 고쳤다(시골 급 마을은 문 앞이 이미 흙이라 «집 곁 밟힌 흙» 이 깔리지 않고, 흙 몸 곁에 홀로 선 나무가 일광 앵커로 잡힌다 — `test/houseSets.test.ts` · 세 칸 절벽 게임의 단 높이는 뒤 비탈 둑 칸을 빼고 본다 — `test/beodeulTerrainCliffHabit.test.ts`). `ci-vitest-files` 는 작업 결론이 success 여도 떨어진 시험이 있을 수 있다 — 로그의 `RESULT:` 줄로 읽는다.

### 명세 은행 — main 대 이 가지 (2026-11-15, 54편)

a = main `ba9fceeca`, b = `0e577d7fe`. 54편 모두 양쪽에서 지어졌고 지도 140장 가운데 21장이 다르다(모델을 부르지 않는 대본 재생). 은행 표에 없는 수는 은행이 도는 동안 VM 에서 게임마다 저장본을 제자리에서 읽어 쟀다(양쪽 모두 이 가지의 같은 함수).

- 「막힌 길」 표지 6 → 0 · 가장자리에 닿은 출구 없는 길 토막 15 → 13 · 맵 끝 칸의 사람 7 → 1 · 광장 지킴이의 거절과 옮겨 찍기 0 → 0(대본에 광장 위로 찍는 호출이 없다). 남은 길 토막 13개는 모두 장소 하나짜리 판이다 — 그 판은 게임 끝맺음 단계를 돌지 않아 길 끝 당기기가 불리지 않는다. 남은 사람 하나는 성문 문지기다(시공기가 맵 끝 성문에 세운다).
- 은행이 나빠졌다고 짚은 줄은 모두 이 가지의 결함이 아니었다(줄마다 호출 기록·칸 격자로 갈랐다).
  - 할 일 막힘 jrpg-x1 2 → 3: 새로 막힌 것은 실내 자기 검토 항목(`review_layout`) 하나다. main 에서는 2턴째에 `link`(서쪽 문에 «들어오는 칸에서 걸어 닿지 못한다») · `path` 기계 확인이 깨져 고리가 먼저 멈췄고, 이 가지에서는 그 확인이 통과해 턴이 실내 검토 단계까지 갔다 — 거기서 열린 항목에 답할 호출이 대본에 없다.
  - 입구 들어감 jrpg-w2 1/13 → 0/13: main 의 하나는 집 문이 아니라 벼랑의 갱구였고, 이 가지에서는 같은 문이 북쪽 끝 길 위의 가장자리 출구다. r3b-fun 은 반대로 가장자리 출구가 갱구가 되어 2/7 → 3/8 이다. 던전으로 가는 문의 꼴(갱구 · 가장자리 출구)은 마을 배치를 따라 바뀐다.
  - 화살표대로 걸어 못 닿음 jrpg-w2 63 → 73 · r3b-fun 43 → 50 · jrpg-w1 35 → 36: 늘어난 곳은 모두 달라진 바깥 맵이고, 못 닿은 출발 전부가 걸어서는 대상에 닿으며 «제자리 막힘» 은 0이다. 네 칸씩 누르는 걷기가 좁은 목을 지나쳐 두 칸 사이를 오간다. 같은 자로 jrpg-x1 은 87 → 81, jrpg-v2 는 23 → 20 이다.
  - «길 몫»(목적 탐침)은 길 타일 수가 아니라 들어오는 칸에서 할 일까지 가장 짧은 길을 합친 칸이다. jrpg-x1 «물안개 마을» 은 길 타일이 206 → 420칸으로 늘고 가장 짧은 길의 합이 152 → 101칸으로 줄었다.
- 은행 그림에서 찾아 고친 것 하나: **물가에 깎여 안이 조각난 광장은 테와 안을 나눠 깔지 않는다**(`beodeulTownCore.squareInnerWhole` — 안이 여섯 칸 이상의 한 덩이일 때만 나눈다). lay-base-harbor «항구 마을» 의 계단 꼴 둑에서 조각난 안마다 연석이 둘러져 바닥에 작은 네모 줄이 둘 생겼다. 바닥 칠만 바뀐다(놓기 규칙의 테·안은 그대로). 장소 은행 39편을 고치기 전/후로 다시 돌려 지도 42장 가운데 그 한 장만 달라졌다.
- 고치지 않고 적어 둔 것: 광장 안 모서리 등 넷에 거리 등이 바로 밖에 더 서는 읍이 은행 일곱 가운데 둘이다(lay-main-harbor 안 4 + 밖 세 칸 안 3, lay-base-village-to-field 4 + 2). 제안 — 광장 안 모서리에 등이 서는 읍에서는 거리 등을 광장 네모에서 네 칸 안에 세우지 않는다.

## 마당 먼저, 집은 그 테두리 (2026-11-14) — 코드 지형 자동 배치가 집을 놓는 자리

오너(2026-11-14, 참고 마을 그림 여섯 장): «이 사진들의 마을을 연구해서 개선을 공격적으로 해라» · «내가 보낸 사진들처럼 유려한 마을이었음 좋겠군» · «마을 사이즈를 작게 만드는 게 문젠거냐 ?».
전에는 자동 배치(`autoLayout`)가 집을 모이는 곳 둘레 8~19칸 고리에 흩었다 — 문이 모이는 곳에서 12~30칸 밖이거나 다른 단에 섰고, 우물은 홀로 서고 집은 가는 길에 꿰여 있었다. 참고 그림은 흙 마당이 마을의 바닥이고 집 서너 채가 그 가장자리에서 문을 마당으로 낸다. 크기 문제가 아니라 같은 넓이를 쓰는 방식이다.
고리 반지름을 줄이는 것(8~19칸을 7~16칸으로)과 마당에서 문으로 흙 혀를 뻗는 것은 먼저 해 보고 버린 길이다 — 놓는 순서를 바꿨다.

**순서(`beodeulYardLayout.ts` `layYardVillage` — 큰 파일 `beodeulVillage.ts` 에는 훅만 있다):**
1. 모이는 곳은 전과 같이 고른다(물가 · 큰길 어귀 쪽). 그 가까이에서 **마당** 후보를 찾는다 — 한 단 마른 네모(집 수에 따라 7~11 × 5~8칸)이고, 북쪽에 집 줄이 설 깊이가 있고, 옆으로 두세 줄 내려앉은 **날개**를 낼 수 있는 자리. 단마다 서로 떨어진 후보 두셋.
2. **테두리**: 여관이 가운데 네모 북쪽 줄(씨앗이 고른 끝)에, 집은 날개 북쪽 줄과 여관 곁에 선다. 이 칩셋의 문은 남쪽 면에 있으므로 문 앞이 마당 줄에 닿는다. 줄이 자로 그은 선이 되지 않게 한 칸씩 번갈아 물러앉히고, 집 그림은 덜 쓴 폭부터 고른다. 테두리 집은 셋까지.
3. **무리**: 남는 집은 두세 채씩 작은 앞마당 하나를 같이 쓴다 — 첫 무리는 마당 남쪽에 등을 대고, 다음은 마당에서 가까운 자리. 그래도 남으면 마당에서 가장 가까운 놓을 수 있는 자리, 마지막으로 예전 고리 자리(집 수는 줄지 않는다).
4. 일터는 마을 몸 바깥(동·서 · 집 줄 뒤 · 남쪽). 밭은 숲이 서는 마을(강가 · 포구 · 설원)에서는 집 곁에 작게 여럿, 그 밖의 마을(사막 · 늪)에서는 전처럼 마을 몸 바깥 두 자리 — 아래 «숲이 먼저다». 우물은 마당 안 한쪽 삼분 자리(판석 광장 마을은 광장 한가운데).
5. **땅이 정한다**: 후보마다 실제로 앉혀 보고 큰길 · 문 길 · 집 수 · 높은 곳 건물 길이 예전 고리 배치보다 나빠지지 않는 것만 남긴 뒤, 마당에 문을 낸 집이 가장 많은 것을 고른다. 셋에 못 미치면 작은 마당·작은 집으로, 그래도 못 미치면 얕은 단용 띠 마당(두 줄 흙 띠 + 작은 집 한 줄)으로 더 본다. 고른 마당이 계단 놓기(3b)에서 깨지면 다음 후보로 처음부터 다시 짓고, 후보가 없으면 예전 고리 배치로 짓는다.

**그대로인 것**: 조수가 자리를 준 마을(`layout.gather` · `houses` · `landmark` · `anchor`)은 마당을 잡지 않는다 — 탐침 열 판에 자리를 주어 전/후 그림이 10/10 같다. 띠 지형 길(`terrainGen: "bands"` · 성벽 마을)은 `autoLayout` 을 타지 않는다. 폴른 스타의 세 마을은 `frozenTowns.json` 스냅숏을 깔므로 생성기를 부르지 않는다 — 데모를 전/후로 구워 맵 45장의 칸 · 높이 · 이벤트 자리 · 찍은 킷이 모두 같음을 확인했다(이벤트 id 만 다른데, 같은 코드를 두 번 구워도 다르다).

**다른 파일이 읽는 것**: 시공기 안에서는 `codePlan.layout.yard`(`YardPlan` — `cells` 마당 칸 전부(y*W+x) · 가운데 네모 `x0·y0·x1·y1` · `lobes` 날개 · `courts` 길가 앞마당 · `stubs` 문 앞에서 마당까지 · `frame` 마당에 문을 낸 건물 · `level` · `gather`). 바닥 쪽(`beodeulCommons.ts` `planCommons`)이 `yard.cells` 를 받아 그 칸을 흙 마당으로 칠한다. 도구 결과에는 `data.layout.yard` 로 네모·날개·앞마당·테두리 건물만 싣는다(칸 목록은 싣지 않는다).

같이 고친 것: 마당에 닿은 집의 문 앞 칸은 골목이 없어 빈 땅으로 풀렸고 우물 곁들이가 그 칸에 앉아 문을 막았다 — 길 칸으로 잡아 둔다. 살림 소품은 흙 마당을 칠하기 전까지 마당에 앉지 않는다(소품 밑만 흙이 되어 한 칸 혹이 남았다). 다른 단의 문은 마당이 아니라 길망에 붙는다(문마다 따로 오르면 계단이 나란히 서서 서로를 막았다).

**숲이 먼저다, 마을 몸 바깥에서(2026-11-15 감독)**: 집을 모으자 남은 땅을 밭·기물·길이 잘게 갈라 숲 덩이가 설 자리를 잃었다(30판 숲 칸 4,673 에서 3,787, 숲 없는 판 6 에서 8, 숲 구성을 고른 포구 마을에 숲 바닥 0칸). 참고 그림의 마을은 숲이 마을을 두르고 밭은 집 곁에 붙는다 — 숲이 서는 마을(`yard.woodsFirst`)에서는 이렇게 한다:
- **마을 몸** = 건물과 마당에서 여섯 칸 안(`nearCells`). 밭은 그 안에 먼저 선다 — 배치가 집마다 마당 반대쪽 옆구리(없으면 뒤)의 7×5 빈 땅을 밭 자리로 넷까지 고르고, 시공기는 밭을 4~6 × 3~4칸으로 작게, 여섯까지 놓는다. 몸 밖의 밭은 아래 «남은 땅의 쓰임» 이 맡는다(처음에는 몸 안에만 두었다가 밭이 85 에서 52 로 줄어 고쳤다).
- **숲 몫**: 배치가 마당 둘레와 건물 곁을 뺀 가장 넓은 빈 한 단 땅(13×7 창) 둘을 고른다(`yard.woods`). 길은 그 칸을 비켜 가고(길 값 +3), 시공기는 기물이 앉지 않게 비워 두었다가 숲 덩이를 세우기 직전에 풀어 씨앗으로 쓴다.
- **볼 것 없는 화면에는 숲 덩이**: 다듬기 뒤에도 건물·기물·밭·울타리·숲 덩이가 하나도 안 걸리는 20×15 창이 남으면 그 창의 빈 땅 속(길·건물·맵 끝에서 가장 먼 칸)에 씨앗을 한 번 더 놓는다(`seedWoods(true)`). 다듬기 앞에 돌리면 맵 끝의 가는 숲 띠와 한 덩이가 되어 같이 지워졌다. 늪 마을은 숲이 없으므로 물뿐인 창마다 물 위 소품을 하나 놓는다.
- **숲이 윗단을 가두지 않는다**: 다듬기까지 끝난 숲이 윗단의 걷는 칸을 가두면 열린 칸에서 갇힌 칸까지 숲 속 가장 짧은 길(같은 단)을 세 칸 폭으로 튼다. 덩이를 통째로 걷는 것은 먼저 해 보고 버렸다(숲 칸 5,208 에서 4,183).
- 나무 무리도 더 세운다(숲 구성 게임 18 에서 40번, 그 밖 8 에서 20번 시도) — 숲 구성을 고른 게임에서 곁 수종이 한 그루도 안 서는 판이 있었다.
- 결과에 `data.emptyScreens`(볼 것 없는 화면 수)를 싣는다. 탐침은 `--dry` 로 그림 없이 숫자만 남긴다.
먼저 해 보고 버린 것: 숲 몫 창만 비워 두기(밭이 83 에서 51, 넓은 마을의 빈 화면 밭 시험이 빨개짐) · 창 하나만(같은 시험 빨강).

**문은 모두 걸어 닿는다(2026-11-15, 실모델 확인 판 r5)**: r5 의 강가 마을은 조수가 준 자리(`landmark {18,6}`)의 탑집이 북쪽 단의 좁은 턱을 가로질러 서서, 문 앞 19칸이 절벽 끝과 제 몸에 갇혔다 — 기물을 걷어도 열리지 않는 주머니다. 기록된 요청을 씨앗 열두 개로 다시 지으면 열두 판 모두 그 문에 닿지 못했다(문 108 가운데 12).
- 시공기는 기물을 다 놓은 뒤 입구에서 걸어 보고, 못 닿은 문 앞 칸과 그 칸에서 걸어 닿는 칸 전부(갇힌 주머니)를 `doorPockets` 로 돌려준다. «갇힌 빈터 열기» 는 문 앞 칸이 든 주머니를 크기와 상관없이 연다.
- 도구(`authorBeodeulTown`)는 주머니가 남으면 그 칸들을 «문 앞으로 쓰지 않는 칸»(`noFront`)으로 넘겨 같은 크기로 다시 짓는다. 그 건물은 옆으로 옮겨 앉거나(`layout.moved`) 자리가 없으면 서지 않는다(`layout.failed`). 피하는 칸은 판마다 늘기만 한다 — 세 번은 주머니만, 네 번째부터 주머니 둘레 8 · 16 · 32 · 64 · 128칸. 여덟 번째에도 주머니가 남았다면 맵 전체가 피하는 칸이라 문 달린 건물이 서지 못한다(닿지 않는 문을 남기느니 집을 덜 짓는다 — 집 수가 모자라면 요약 맨 앞에 적힌다). 코드 지형의 자리 고르기(`spotOk`)와 띠 지형 집 · 방앗간 · 등대의 자리 검사(`fits`)가 모두 이 칸을 본다.
- 끝까지 남을 수 있는 것은 기물로 찍힌 건물의 둘째 문(`linkPictureDoors`)뿐이다 — 남으면 «다 닿는다» 고 적지 않고 남은 문을 경고로 적는다. 조수의 마을 빌더는 `reached:false` 인 문을 문 목록에서 빼므로 그 문에 실내나 이벤트가 걸리지 않는다.
- 계단을 문 쪽으로 새로 놓지는 않는다(건물을 옮긴다). 시험 `test/beodeulDoorsReach.test.ts`, 세는 자 `scripts/qa/village-door-reach.mts`(r5 요청 × 씨앗 + 탐침 요청 열 가지 × 씨앗, 엔진 걸음으로 따로 번져 본다).

**굴 입구 자리(2026-11-15, 명세 은행 r3b-fun «버들마을»)**: 마을에 딸린 광산·동굴은 던전 잇기(`pickDungeonGateSpot`)가 길 곁의 갱구(3×4)로 잇는다. 갱구는 바탕 풀 · 윗그림 없는 칸 · 한 단 · 걷던 땅을 끊지 않는 자리에만 선다. 숲과 밭과 풀포기가 빈 땅을 채우자 그런 자리가 맵에 한둘(버들나루는 0)뿐이어서 광산 출입구가 맵 테두리 칸의 맨바닥 이동 칸으로 밀려났다. 시공기는 집 자리를 잡은 뒤 길 곁(문 칸 아래 두 줄 · 옆 칸에 길)의 한 단 빈 땅 3×4 와 그 둘레 한 칸을 둘까지 비워 둔다(`NOOK` · 둘레는 `CLEAR`). 마을 몸(건물·마당에서 여섯 칸 안) 바깥의 길가가 먼저다 — 집 곁 길가는 밭의 자리이고 굴은 마을 어귀에 난다 — 아무것도 앉지 않고 바닥은 바탕 풀 그대로이며, 둘레가 걷는 칸이라 갱구가 서도 돌아갈 길이 남는다. 갱구가 안 서면 길가 풀밭이다. 조수가 고른 밭·목초지·과수원 자리(흙 몸이 비켜 주는 것과 같은 네모)는 굴 자리도 비켜 간다 — 은행 lay-main-farm 의 흩어진 농가에서 굴 자리가 밭 자리 위에 앉아 밭이 1 뙈기에서 0 이 되었다. 결과의 `data.gateNooks` 가 그 문 칸들이다.

**남은 땅의 쓰임(2026-11-15 감독 «집을 마당가로 모았다고 나머지 땅이 비면 안 된다»)**: 밭을 마을 몸 안에서만 고르자 탐침 30판의 밭이 85 에서 52, 밭 없는 마을이 8 에서 11 이 됐고 탑집 하나만 선 윗단은 맨 잔디였다. 까닭은 둘이다 — 몸 밖을 막은 규칙, 그리고 집을 모으면 남는 빈 땅이 길·기물·굴 자리 사이로 잘게 갈려 난수로 찍은 네모가 거의 맞지 않는 것(장터 마을 씨앗 43: 맵 어디든 137번 찍어 0번). 지금은 빈 평평한 네모를 모두 **훑어** 놓는다(`scanField` — 울타리 밭 7×4 에서 4×3 까지, 울타리 문에서 길까지 걸어 닿는 자리만, 난수 줄을 쓰지 않는다):
- 집 곁에 밭이 하나도 안 섰으면 숲이 서기 전에 작은 밭 한 뙈기를 건물 가장 가까이에 놓는다(숲이 땅을 다 쓰면 밭 없는 마을이 남았다).
- 숲이 선 뒤 남은 빈 땅을 훑어 여덟까지 놓는다 — 건물만 홀로 선 단(그 단에 밭이 없다)이 먼저, 그다음 다른 밭에서 멀고 길에서 가까운 자리. 숲 뒤라 숲 자리를 먹지 않는다. 숲보다 먼저 다섯까지 채우는 것은 해 보고 버렸다(숲 4,492 에서 4,061칸).
- 그러고도 볼 것 없는 화면이 남으면 그 창 안에 한 뙈기를 더 놓는다(세 칸 텃밭까지). «빈 화면의 밭»(`planLandPlots`)은 다시 마을 몸 밖에도 선다.
- 밭 네모가 길에서 걸어 닿던 칸을 열둘 넘게 끊으면 그 자리는 건너뛴다(언덕 씨앗 11: 밭이 단의 목을 막아 못 닿는 윗단 칸이 20 에서 161). 마당 후보는 지금 앉은 건물(여관·일터·높은 곳 건물 포함)이 마당 단을 열 칸 넘게 끊으면 버리고, 떨어진 터의 건물도 제 단을 끊으면 앉히지 않는다(산골 씨앗 24: 여관이 움푹한 터의 목에 서서 못 닿는 칸 66 — 기준 13, 지금 9).
- 숲이 먼저인 마을은 숲 씨앗을 곱절(640번)로 던진다 — 잘게 갈린 땅에서는 320번으로 숲 몫을 못 채웠다(4,251칸, 곱절이면 4,521칸).
- **바닥은 게임 열쇠와 무관하게 정해진다**: 숲 뒤의 밭은 숲이 남긴 땅에 놓이고, 숲은 먼저 앉은 기물을 비켜 선다. 게임 열쇠가 고르는 새 종류 기물(`dressBeodeulObjects`)과 물가 살림(`dressBeodeulWaterLife`)이 숲보다 먼저 앉으니 밭과 울타리 문 앞 골목이 열쇠마다 달라져, 열쇠 없는 판과 1층이 아홉 칸 달랐다(`test/tilesetLook` «바닥 칸 번호·통행이 열쇠 없는 판과 같다»). 숲이 먼저인 마을은 숲 · 남은 땅의 밭 다음에 기물을 놓는다(`keyedLast`). 다른 마을(조수가 자리를 준 마을 · 띠 지형 · 숲속 빈터)의 순서는 그대로다. 밭을 숲 앞으로 옮기는 것은 해 보고 버렸다 — 숲 앞에 둘까지 채우면 밭 70 · 숲 4,317칸, 넷까지 채우면 밭 79 · 숲 4,051칸.
- **«한 귀퉁이» 가 설 창은 하나 남긴다**: 기물이 숲·밭 뒤에 놓이자 게임마다 하나인 «한 귀퉁이»(묘지·옛 터·야영 — 8×6 창에 빈 칸 마흔넷 이상, 길에서 닿는 곳)가 게임 열쇠 여섯 마을에서 한 마을에도 안 섰다(전에는 세 마을). 그런 창이 숲 앞에 있으면 숲 덩이와 숲 뒤의 밭은 마지막 하나를 막는 자리를 건너뛴다(`cornerRooms` · `keepCorner`, 열쇠와 무관). 여섯 마을에서 다시 세 마을에 선다. 자리를 미리 찍어 비워 두는 것은 해 보고 버렸다 — 다섯 마을에 서지만 가장 넓은 빈 땅이 잡혀 탐침 30판의 밭이 89 에서 85, 숲이 4,399 에서 4,268칸.
결과에 `data.lateFields`(숲 뒤에 놓은 밭 수)를 싣는다 — 30판에 26뙈기, 빈 화면의 밭은 4뙈기.

**떨어진 터(2026-11-15, 같은 은행)**: 집을 마당으로 모으자 강 건너와 윗단에 서 있던 집이 전부 마당 줄로 와서, 버들마을은 강 건너 집과 그 다리가 같이 사라졌다. 예전 고리 배치가 마당과 다른 마른 땅 덩이(강·바다가 가른다)나 다른 단에 집·일터를 두었으면 하나는 거기에 남긴다(`yard.apart`) — 강 건너 먼저, 일터 먼저(집은 마당에 남는다), 마을에 하나만, 집은 마당 몫 셋(집이 셋이면 둘)이 남을 때만. 터마다 하나씩(둘까지) 보내 보았더니 떨어진 집과 그 골목이 집 곁 빈 땅을 써서 탐침 30판의 밭이 64 에서 49 로 줄어 하나로 줄였다. 높은 곳 건물이 이미 선 터는 쓰이고 있는 터로 본다. 강 건너에 문이 서면 문 앞까지 골목이 나고 물을 건너는 자리에 다리가 놓인다. 늪 마을(물 위 마을)은 하지 않는다. 떨어진 터의 건물이 제 단의 목을 막으면 물리지만(`cutsTier` — 윗단 터), 강 건너 터는 둘레 여덟 곳에서 목을 막지 않는 자리를 먼저 찾고 없으면 첫 자리에 그대로 앉힌다 — 좁은 강 건너 터는 어디에 앉혀도 터를 둘로 가르는데(버들마을: 문 앞 남쪽 띠와 그 북쪽 48칸), 그렇다고 비우면 강 건너에 건물이 하나도 없다.

**포구의 돌 둑은 가장 긴 물가에(2026-11-15, 같은 은행 jrpg-w2 «갈대항구»)**: 둑은 기준 자리 하나(잔교 자리, 없으면 일터)의 가장 가까운 물가에 났다. 마당 배치로 일터가 만의 서쪽 끝으로 가자 둑이 17칸에서 10칸이 되었다. 기준 자리를 잔교 자리 · 모이는 곳 · 건물 문 앞으로 늘려 자리마다 계획해 보고 앞줄이 가장 긴 것으로 낸다(`layQuay`). 잔교는 둑에서 뻗어야 하므로, 첫 기준의 둑에 잔교가 설 수 있으면 그만큼 설 수 있는 둑만 견준다(가장 긴 둑만 고르면 얕은 물가의 둑이 뽑혀 잔교가 둑 밖에 섰다). 포구 열여덟 판(84×38 · 56×40 · 92×44 × 씨앗 여섯)에서 둑 폭의 합은 기준 가지 181칸, 이 가지 209칸이다 — 넓어진 판 여섯 · 같은 판 아홉(둑이 없는 셋 포함) · 좁아진 판 셋(13칸이던 것이 12 · 10 · 9칸). 은행의 갈대항구(84×38 씨앗 14665)는 지금 기준 가지에서 마당을 못 잡아 예전 배치 그대로이고 둑도 12칸 그대로다.

잰 것(모델 없음, 신기루 VM, 탐침 30마을 = 요청 열 가지 × 씨앗 셋, 전 = main `45087333a`(바닥 #4721 까지 든 main — 탐침 수는 예전 기준 `0e577d7fe` 와 같다) · 후 = 이 가지 `551d90b29`. 2026-11-15 네 번째로 잼 — 굴 입구 자리 · 떨어진 터 · 돌 둑 · 남은 땅의 쓰임 · 기물 순서까지 든 수다):

| 무엇 | 전 | 후 |
|---|---|---|
| 집 · 못 닿는 문 · 못 앉힌 자리 · 광장 마을 | 119 · 0 · 1 · 3/30 | 120 · 0 · 0 · 3/30 |
| 막다른 칸 · 못 닿는 윗단 칸 · 못 놓은 계단 · 찍기 실패 경고 | 81 · 555 · 1 · 9 | 94 · 321 · 0 · 9 |
| 숲 덩이 칸 · 숲 덩이가 없는 마을 | 4,443 · 6/30 | 4,364 · 6/30 |
| 밭 · 밭이 없는 마을 | 85 · 8/30 | 87 · 6/30 |
| 볼 것 없는 화면(20×15 창) | 0 | 0 |
| 마당에서 6칸 안 · 같은 단에 문을 낸 집 | 18 / 117 | 74 / 119 |
| 그런 집이 셋 이상(집이 셋이면 전부)인 마을 | 0 / 30 | 17 / 30 |
| 마당이나 앞마당에서 3칸 안에 문을 낸 집 | 5 | 93 |
| 모이는 곳과 같은 단에 선 집 | 96 / 117 | 102 / 119 |
| 집 문에서 모이는 곳까지: 마을별 가운데값의 가운데 · 가장 먼 집의 가운데 | 13.6 · 21.8칸 | 11.4 · 20.0칸 |
| 건물 하나당 맵 칸 | 339 | 301 |
| 마을 몸(건물을 감싸는 네모) 넓이의 가운데값 · 맵에서의 몫 · 그 안의 건물 몫 | 1,238칸 · 63% · 21% | 1,111칸 · 61% · 25% |
| 굴 입구 자리 · 그 자리가 하나라도 있는 마을 | 없음 | 34 · 23/30 |
| 떨어진 터에 남긴 건물(강 건너 · 다른 단) | 없음 | 16(10 · 6), 그 가운데 일터 5 |

게임 열쇠를 준 강가 마을 여섯(같은 요청, 열쇠만 다르다): 집 넷 가운데 셋이 마당에 문 · 밭 3~5뙈기 · 못 닿는 문 0 · 볼 것 없는 화면 0. 새 종류 기물은 여섯 마을 합쳐 95개에서 86개(«한 귀퉁이» 14 에서 15조각, 세 마을 그대로 · 절벽 곁 바위 26 에서 16 — 절벽 끝은 숲 덩이가 먼저 덮는다 · 들 물건 12 에서 16 · 물가 25 에서 22).

«전» 의 마당은 예전 배치가 우물 둘레에 비워 두던 5×5 로 쟀다. 재는 자: `scripts/qa/village-yard-measure.mts`(탐침이 남긴 `<n>-C.data.json` · `<n>-C.project.json` 을 읽는다 · `--mark` 는 마당 테두리와 문 앞 칸을 그린 사본). 시험: `test/beodeulYardLayout.test.ts` · `test/beodeulVillageSites.test.ts` · `test/beodeulDoorsReach.test.ts`.

**명세 은행 전/후(2026-11-15, 신기루 VM, 54게임, 모델 없음 — 기준 `1805d53a3` 대 이 가지 `98f3d384a`)** — 남은 땅의 쓰임을 넣기 전 머리의 은행이다(지금 머리의 은행 `village-layout-3` 은 기준 main `45087333a` 로 감독이 돌린다): 지도 그림 140장 가운데 같은 것 127 · 다른 것 13.

| 줄 | 기준 | 이 가지 |
|---|---|---|
| 할 일 끝/전체 · 할 일 막힘 | 202/302 · 83 | 202/302 · 83 |
| 화살표대로 걸어 못 닿음 | 677/2,850 | 665/2,850 |
| 가장자리 출구가 길 폭 전체 | 57/61 | 58/61 |
| 선언된 건물 입구 가운데 들어가지는 것 · 눌러도 반응 없는 입구 | 37/408 · 113/408 | 40/405 · 105/405 |
| 꼭 들를 곳 하나당 걷는 칸 | 71,945/142 | **72,092/142** |

나머지 줄은 같다. 기준보다 나빠진 줄은 «꼭 들를 곳 하나당 걷는 칸» 하나(147칸, 0.2%)다 — 굴 입구 자리를 비워 두면 그 뒤에 서는 숲의 씨앗이 다른 칸에 떨어져(빈 땅 목록이 달라진다) 숲이 덜 선 판이 생긴다. 자리를 준 배치 게임 여섯은 굴이 없어 그 자리가 풀밭으로 남는다. lay-main-farm «농장» 은 같은 씨앗(29369)에서 숲 덩이 231칸이 129칸, 걷는 칸이 104칸 늘었고, 굴 자리를 끄면 맵이 기준과 칸 단위로 같다. 굴 자리를 숲 뒤에 잡는 것은 해 보았으나 길 곁의 빈 5×7 이 남지 않는다(네 마을에 한 곳).

게임별로 오른 것은 화살표 줄의 두 게임이다. r3b-fun «버들마을» 50 에서 56: 대장간 문 (19,10) 4 에서 10 · 촌장 (20,12) 4 에서 (7,25) 6 · 광산 문 (31,19) 11 에서 (12,5) 9 — 대장간 문은 같은 칸이고 계단 자리가 옮겨져, 네 칸씩 누르는 탐침 걸음이 계단 위아래를 오가다 못 닿는 출발 자리가 늘었다. jrpg-x1 «물안개 마을» 81 에서 82: 강지기의 집 문 (45,30) 9 에서 (8,25) 8 · 광산 문은 맵 테두리 칸 (0,25) 3 에서 길가 갱구 문 (11,16) 5. 이 두 마을에서 맵 테두리 칸에 선 문·출구 이벤트는 기준 넷(버들마을 촌장의 집 문 (37,24) · 물안개 마을 (0,25) · (0,26) · (11,0)), 이 가지 0 이다.

안 된 것 · 그대로 둔 것:
- **목표(마을마다 셋)는 30판 가운데 17판**이다. 못 미친 판은 언덕 · 산골 · 사막 · 설산 · 다랑이 · 장터 마을이 대부분이다 — 단이 얕게 쪼개져 집 한 채 깊이와 마당이 한 단에 같이 안 들어가는 땅이 많다(그림으로 본 것이고 판마다 까닭을 재지는 않았다).
- **숲 덩이 칸은 4,443 에서 4,364(79칸, 1.8% 적다)**: 숲이 준 마을 열(강가 씨앗 9 — 523 에서 202 · 들판 씨앗 3 — 357 에서 126 · 언덕 씨앗 11 — 241 에서 28 등), 는 마을 열넷. 강 건너 터에 집을 다시 남긴 네 마을(그 집과 골목과 밭이 숲 땅을 쓴다)과, 숲이 «한 귀퉁이» 가 설 마지막 창을 비켜 선 마을에서 줄었다. 강 건너 집을 물렸던 앞 머리(`e4e6c478e`)는 4,521칸이었다.
- **밭은 합계 85 에서 87 이지만 마을별로는 준 판이 여덟**이다(언덕 씨앗 12 — 5 에서 1 · 산골 씨앗 23 — 3 에서 1 · 사막 씨앗 17 — 5 에서 2 등).
- **막다른 칸은 81 에서 94** — 이 수는 거의 밭 울타리 문으로 가는 한 칸 샛길이라 밭 수를 따라 오르내린다(밭 85 에서 87, 숲 뒤 밭은 문 샛길이 길다).
- **못 닿는 윗단 칸이 기준보다 많은 마을 둘**(언덕 씨앗 13 — 18 에서 19 · 설산 씨앗 15 — 11 에서 13, 합계는 555 에서 321): 둘 다 강가 절벽 아래 한 칸 폭 턱으로 기준에서도 못 닿는 같은 땅이다(언덕 x 31~32 · y 0~8, 설산 y 20~21). 기준은 그 턱의 (31,5) · (37,20) · (38,20) 에 덤불이 서서 그만큼 덜 세어졌다.
- **포구의 돌 둑이 좁아진 판 셋**(18판 가운데, 합은 181 에서 209칸): 84×38 씨앗 6(13 에서 12칸) — 둑 서쪽 끝 물가 칸에 일터 소품이 섰다. 56×40 씨앗 5(13 에서 9칸) — 기준의 13칸 둑은 물 여덟 칸을 메운 줄이고, 지금은 물을 메우지 않는 곧은 물가 아홉 칸을 고른다(둑 계획의 점수는 그쪽이 높다 — 기준은 기준 자리가 다섯 칸 서쪽이라 메운 줄만 닿았다). 56×40 씨앗 77(13 에서 10칸) — 일터가 서쪽 만으로 가면서 잔교 자리도 옮겨 갔고, 잔교가 설 수 있는 물가가 거기서는 열 칸이다(더 긴 열여섯 칸 물가에는 잔교가 못 선다).
- **게임 열쇠의 기물이 준다**(숲이 먼저인 마을): 여섯 마을 합쳐 95 에서 86개. 절벽 곁 바위가 26 에서 16개다.
- `test/tilesetStands` «숲 구성을 고른 게임은 여러 수종·여러 크기의 나무가 서고» 의 씨앗을 250118 에서 250121 로 바꿨다 — 250118 의 포구는 나무 무리가 몇 그루뿐이라 3×4 나무가 안 뽑혔다(크기 둘). 보장은 그대로이고 씨앗 여덟 가운데 일곱이 통과한다.
- **굴 입구 자리를 못 잡는 마을이 일곱 판 있다**(길 곁에 5×7 의 한 단 빈 땅이 없는 좁은 마을) — 그런 마을은 예전처럼 던전 잇기가 갱구 자리를 스스로 찾고, 못 찾으면 맵 가장자리 길 끝으로 간다.
- 볼 것 없는 화면을 채운 세 칸 텃밭(산골 씨앗 25)은 울타리 안이 십자 다섯 칸뿐이라 작다.
- 건물 하나당 맵 칸은 339 에서 301(참고 3번은 눈으로 약 200). 집 수 힌트가 3~5채로 묶여 있어서다(`authorBeodeulTown.ts` `houseCount` 최대 5 · `VILLAGE_CARD` 의 `houseCount (3–5)`) — 모델이 읽는 글이라 이번에 바꾸지 않았다.
- 동·서 옆구리에 **옆을 보고** 선 집은 없다 — 이 칩셋의 집은 문이 남쪽 면뿐이라 날개 집도 남쪽을 본다(두세 줄 내려앉아 옆구리를 이룬다).
- 띠 지형 형태(`street` · `riverbank` · `scatter`)에는 넣지 않았다 — 큰길을 먼저 긋고 집을 길가에 줄 세우는 다른 시공이라 마당을 넣으려면 길 긋기부터 바꿔야 한다. 조수의 마을은 성벽이 없으면 코드 지형으로 간다.
- 조수가 스스로 고른 자리는 여전히 흩어진다: 명세 은행에 든 모델 배치 아홉 개(집 33채)에서 집 가운데가 모이는 곳에서 9칸 안인 집은 한 채, 가운데값 15.2칸이다. 지침 글 `villageLayoutGuide`(`src/ai/v2/place/builders/village.ts`)가 «집 가운데끼리 6칸 이상 띄우고» · «흩어진 농가는 9칸 넘게» 만 말하고 모이는 곳과의 관계를 말하지 않는다 — 모델이 읽는 글이라 이번에 바꾸지 않았다.

## 물 beodeul-water (2026-11-14) — 게임마다 물빛 넷 · 깊이 띠 · 물가 둑 · 흐르는 강 · 폭포 · 물 위 살림

오너(참고 마을 여섯 장을 보고): «물 색깔이나 뭐 ... 그런 것들을 좀 더 고려해야할거같군», «이제 문제는 '언덕' 의 모양새랑 , '물' 의 느낌이겠지», 참고 3번을 보고 «이거 보니까 뭐 폭포도 있음 좋겠고».
잰 것(모델 없음, `scripts/content/beodeul-water/waterVillages.mts`): 조수가 지은 마을의 물은 색상 171~172°(초록 쪽)였고 몸통 칸 하나(23152)를 깔아 물 칸 안 물 화소의 4~8할이 한 색이었다.
참고 마을은 180~188°에 가장 많은 색이 4~10%다. 코드 지형의 강은 폭이 한 가지인 계단 띠였고, 단을 만나면 윗단을 골짜기로 가르고 평평하게 흘렀다.

**그림은 겹칠 뿐이다.** 물 칸의 번호·통행·오토타일(`beodeul_canal_lake_47`)·«물인가» 검사·8프레임 물결은 그대로다. 겉모습이 없는 게임(옛 저장본)은 한 화소도 달라지지 않는다
(`scripts/content/beodeul-water/oldSaves.mts` 가 고치기 전 체크아웃이 지은 프로젝트를 다시 그려 그때 그림과 견준다).

| 것 | 내용 | 어디서 |
|---|---|---|
| 물빛 `look.water` | clear 맑은 청록 187° · deep 깊은 푸른 물 203° · jade 비취빛 177° · tarn 어두운 산못 194°. 겉모습을 받는 새 게임은 늘 하나를 받는다(«원래 그림» 선택지 없음), `look.waterKey` 에 그림판 열쇠 | `src/assets/tilesetLooks.ts`(`TILESET_LOOK_PARTS` 끝에 `water`) · `src/assets/tilesetWater.ts` · `src/project/tilesetLook.ts` |
| 그림판 `tex_beodeul_water` | 물 화소가 실린 시트 칸 9,258칸을 물빛마다 다시 칠한 칸(물과 풀·포석이 함께 실린 칸은 바닥·길 겉모습마다 한 벌), 물가 둑 256꼴 × 바닥 겉모습, 깊이 띠 셋, 폭포 띠. 시트 화소와 수식뿐 — 새로 그린 그림 없음(관문 항목 없음) | 굽기 `scripts/content/beodeul-water/bake.py`(`--check`) · 결과 `public/assets/beodeul-water/chipset.png` · `src/assets/beodeulWater.json` |
| 깊이·물가 | 2층 ★ 덧그림. 물가 칸: 풀 입술 · 젖은 테 · 옅은 얕은 물 줄 · 얕은 띠 · 그 너머 옅은 물골 막. 안쪽: 뭍에서의 거리(chamfer 5·12·21, 잡음으로 흔든다)로 띠 셋 | `src/editor/tools/beodeulWater.ts` `layBeodeulWaterSurface` · 이미 지은 맵은 `relayBeodeulWaterSurface`(숲길 못 · 풀 둑 던전 물) |
| 강 모양 | 가운데 줄을 곡선으로 펴고 굽이마다 소로 부풀린다(곧은 데는 두세 칸). 운하·항구 물(돌 둑)은 손대지 않는다 | `src/editor/tools/beodeulRiverShape.ts` `flowingRiverCells` |
| 폭포 | 강이 단을 따라 내려오고, 단이 내려가는 자리는 상류의 «남쪽 한 걸음» 으로 옮겨 3~5칸 폭으로 떨어진다(3/4 시점에서 보이는 절벽면은 남향뿐). 넓은 소에서는 목을 좁히고 밑은 용소로 넓어진다. 두 단이면 폭포 둘. 강 남쪽 둑은 강을 가리지 않게 물러난다 | `settleRiverLevels` · `clearRiverView` · `bandFallPlan`(평지 요청의 북쪽 띠) · 결과는 `CodeTerrain.falls` |
| 폭포 그림 | `relief.wallDecor` 에 움직이는 폭포 칸(원본 킷 `bd-waterfall-drop` 화소), 4층에 물마루·용소 물보라 — 절벽 그림이 무엇이든 그 위에 겹친다(`src/project/relief/**` 는 건드리지 않았다) | `hangBeodeulWaterfalls` · 플레이어 `playSceneMapRuntime.ts`·`playSceneRelief.ts` · 1배 그림기 `scripts/qa-game/render.mts` |
| 물 위 살림 | 소·굽이에 수련 두세 장 무리와 가까운 둑의 갈대, 한 칸 나루는 디딤돌, 폭포 위·아래 널다리. 다리·나루·부두·폭포 줄은 비운다 | `dressBeodeulWaterLife` · `stoneBeodeulFords` · `fallBridgeCells` |
| 작은 못 | 강 없는 마을(`water: "none"`)은 셋 중 둘이 우묵한 곳에 작은 못을 받는다 | `beodeulTerrainGen.ts` `pond` |

**쓰는 킷 id(있으면 쓰고 없으면 건너뛴다):** `bd-obj-water-lilies` · `bd-pick-dungeon-theme-lily-pads`(`-2`) · `bd-obj-bulrush` · `bd-pick-desert-oasis-reed` · `bd-obj-step-stone-a`·`-b` · 널판 `bd-pick-fishing-port-jetty-west`.
같은 종류의 새 킷을 그리면 `beodeulWater.ts` 머리의 목록(`LILY_WIDE`·`LILY_ONE`·`REEDS`·`STEP_STONES`)에 id 를 더한다.

**함께 고친 것.** ① 물가 결함: 자연 물을 칠할 때 틈 메우기가 뭍 칸을 물로 바꿔 포구 뭍 위에 청록 네모와 회색 띠가 떴다 — 자연 물은 요청한 칸만 칠한다.
② 플레이어: 단 지형 맵에서 물결이 멈춰 있었다(바닥을 띠 그림으로 굽는 길이 움직이는 칸을 한 장으로 구웠다, main 에 원래 있던 것) — 움직이는 칸은 다시 그린다.
③ 자동 배치의 앵커 자리가 강 위에 놓이지 않게 후보 여섯에서 고른다(`beodeulCodeLayout.ts`).

**다시 구울 때.** 겉모습 그림판(`beodeul-looks`)을 다시 구우면 이것도 다시 굽는다(바닥 겉모습의 풀 그림을 읽는다). 표의 칸 번호는 굽기마다 다시 매겨진다 — 맵은 그림판 칸을 직접 가리키지 않고 이식 목록(`tileGrafts`)으로 가리키므로,
이미 지은 맵의 둑·띠·폭포 칸은 그 번호의 새 그림을 그린다. 덧그림 칸의 차례를 바꾸는 굽기는 그래서 이미 지은 게임의 물가 그림을 바꾼다 — 머지된 뒤에는 칸을 뒤에만 붙인다.

**남은 것.** 남쪽·가운데가 높은 지형은 강이 단을 넘지 않는다(폭포 없음 — 남쪽으로만 떨어질 수 있어서다). 평지 요청의 북쪽 띠는 강이 띠 위에서 들어오는 판에서만 폭포가 선다(40판 중 17판).
폭포 그림은 한 벌(원본 킷)이다. 물빛은 색만 바꾼다 — 물결 무늬는 넷이 같다. 숲길의 도안 못은 네모 그대로다(모양은 숲길 빌더 몫).

## 참고 건물 유형 beodeul-ref-buildings (2026-11-15) — 농장 · 읍 · 항구 · 성읍 건물 44킷 `bd-bld-ref-*`

오너(2026-11-15): 「레퍼런스에 있는 건물들의 유형을 자세히 살펴보고, 그거에 기반한 건물들을 버들항 타일셋에 편입시켜줘」. 참고 그림 여섯 장에 서 있는 건물을 한 채씩 뜯어, 살림집(집 양식 `bd-house-st-*` 몫)이 아닌 **유형** 을 새 킷으로 그렸다. 참고 그림은 저장소에 없고 베끼지 않았다(구조와 밀도만).
**그림은 3/4 관문 미통과 — 오너 면제**(묶음 `fable-refbuildings-beodeul-2026-11-15`, 출구 bundle·shared, 스토어 출구는 막힌 그대로).

- **무엇**: 농장 14(널판 농장집 · 데크 농장집 · 청록 너와 큰 농장집 · 지붕창 긴 본채 · 곳간·헛간 · 마구간·외양간 · 축대 저장굴 · 저장 헛간) · 읍 13(누마루 주막 · 지하문 상가 창고 · 조합 회관 · 두 층 긴 채 · 창살 창고 · 성벽 창고 · 차양 노점 넷 · 장터 지붕) · 항구 9(부두 창고 셋 · 기중기 집 · 기중기 둘 · 세관 · 관리소 · 뾰족 아치 문) · 성읍 8(탑 셋 · 성읍 문 · 문루 회관 · 탑 달린 관리소 · 기둥 회랑 채 · 벽돌 창고). 폭 3~14칸.
- **그리는 법**: 부품(지붕 판 · 벽 판 · 문 · 창 · 트인 칸 · 난간 …)은 Claude Fable 5.2 medium 한 방 + 원본 버들항 무늬의 코드 판, 건물은 코드 조립(`scripts/content/beodeul-ref-buildings/rb.py` — 집 양식 조립기를 옮긴 것, `recipes.py` 가 건물마다의 덩어리와 붙는 것). 색 줄과 재질 처방은 집 양식과 같다(같은 마을에 나란히 선다). 어느 판이 Fable 그림이고 어느 판이 코드인지는 `tiledata/beodeul-ref-buildings/parts.json`.
- **지붕**: 모든 지붕 덩어리의 좌우 변은 수직(편차 0px), 박공 정면은 ㅅ 꼴, 처마 정면은 직사각형. 탑 뾰족지붕만 정면에서 본 세모(좌우 대칭)다.
- **킷**: 본체 한 장(윗층). 벽 칸은 막히고 지붕·처마 칸은 ★. 문 부품(entrance)은 문 폭×2칸, 문 앞은 그 아래 칸. **지나가는 칸**(성읍 문 · 문루 회관 밑 길)은 바닥 그림이 아래층(`tiles`)에 깔려 사람이 그 위를 걷는다(`bd-wall-gatehouse` 와 같은 법), 뾰족 아치 문은 그 칸이 빈 칸이다. 그림자·기초 동반 킷은 없다.
- **태그**: `cat:farm|work|town|harbour|castle` · `setting:rural|town|harbour|castle` · `tier:` · `style:<맞는 집 양식>` · `kind:<마을 종류 id>`(종류 표 `tiledata/beodeul-objects/kinds.json` 의 이름) · `interior:<실내 이름>`. 같은 내용이 `src/assets/beodeulRefBuildings.json`(빌더용 표: 문 칸 · 지나가는 칸 · 그림에 든 것 · 곁에 놓을 기물 id)에 있다. **아직 어느 빌더도 이 킷을 놓지 않는다.**
- **시트 자리**: 46,464~48,511(16줄). 이야기 기물 꼬리(34,944~38,271)와 집 양식 꼬리(38,272~46,463) 뒤의 못박힌 토막이다 — 굽기는 제 칸만 제자리에서 다시 쓴다. 집 양식이 아직 안 들어온 시트에서는 그 사이가 빈 줄이다.
- 다시 굽기: `types_src.py` → `code_parts.py` → `assemble.py` → `bake.py`. 낱말 탐침 `bun scripts/content/beodeul-ref-buildings/words.mts`(옛 킷의 이름 조각·태그 3,972개 가운데 첫째가 바뀐 낱말 0). 시험 `test/beodeulRefBuildings.test.ts`.

## 자연 기물 beodeul_organic (2026-10-24) — 숲·들판의 바위·덤불·통나무·버섯·들꽃·고사리·풀·이끼 돌·고목·사당 돌

버들항 B1 활엽 숲(낙성 숲 화풍) 나무 사이에 놓는 자연 기물 37종. 버들항 잠금 팔레트(원본 키트에서 뽑은 137색) 코드 손 도트다. 생성 이미지·object-gen 은 쓰지 않았다.

- **원본:** `scripts/content/beodeul-organic/` — `spec.json`(37종: id·크기·층·막힌 칸·관문 종류·갈래), `art/<갈래>.py`(행 문자열 그림), `draw.py`→`out/<id>.png`, `check.py`(크기·팔레트·반투명은 그림자색만·윗줄 비움·막힌 칸에 그림), `preview.py`/`scene.py`(버들항 원본 옆 같은 배율), `qa/`(블라인드 검수).
- **굽기:** `python3 scripts/content/beodeul-organic/bake.py` — 그림마다 `object_gate.require_all(context="bundle")` 를 지나야 `public/assets/beodeul-organic/chipset.png`(16열) + `src/assets/beodeulOrganicCatalog.json` 을 쓴다. `--draft` 는 /tmp 미리보기만.
- **배선:** `src/project/defaults/beodeulOrganic.ts` — 독립 타일셋 `beodeul_organic`(tex_beodeul_organic) + beodeul_city 에 `translateTiles` 로 이식한 kit `bd-org-<id>`(learnedFrom pack-preset, 조수 `list_tileset_objects`/`stamp_tileset_object` 로 놓는다). 층 3 = 서 있는 기물(upperTiles, 막힌 칸만 통행 금지·priority lower, 나머지 칸은 사람 위), 층 2 = 밟고 지나가는 바닥 꾸미기(lowerOverlayTiles). `bundled.ts`·`bundledChipsetGeometry.ts`·`defaultAssets.ts`(새 프로젝트 + `ensureBundledTilesets` 기존 프로젝트)·`createBeodeulCityTileset` 에 걸렸다. 같은 칸 그림은 한 번만 이식된다(두 번째 호출부터 변화 없음).
- **견본 지도:** `scripts/content/beodeul-organic/sample-map.mts <out.project.json>` — 빈 프로젝트에 `paintWoodland(SHRINE_SPEC + 빈터 3곳)` 을 칠하고 37종을 한 번씩 + 바닥 꾸미기 40개를 길·출구·물을 피해 놓은 뒤 모든 출구가 서로 닿는지 BFS 로 확인한다. 화면은 `bun scripts/qa-game/render.mts --project … --out …`.
- **검수(qa/protocol.md):** 판정자 둘(argon, klb-sonnet-5-5)에게 새 그림 37 + 버들항 원본 16 을 이름 없는 번호로 섞은 블라인드 시트(`qa/blind.py <dir> <seed>`, 열쇠는 저장소 밖)를 매 판 새 프로세스로 보인다. 원본도 판정자마다 4~10/16 만 통과한다(엄격함의 대조군). 판정은 같은 화소에도 판마다 흔들려서, 합격 = **지금 화소 해시 그대로 2장 이상 시트에 나와 한 번 이상 두 판정자 모두 통과, 판정자마다 2/3 이상 통과**. 기록 `qa/ledger.json`, 확인 `python3 qa/ledger.py status`. 판정자들이 되풀이 지적한 결함(바닥 빗살 1px 다리·홀로 찍힌 점·자로 그은 듯한 긴 변)은 `qa/edges.py` 로 미리 잰다(합격 판정이 아니다).
- **함정:** 그림 함수가 `max(set(nb), key=nb.count)` 처럼 set 순서에 기대면 실행마다 화소가 바뀌어 검수가 무효가 된다(사당 돌에서 실측, 고침). 여러 그림이 공유하는 보조 함수를 고치면 이미 합격한 그림의 화소가 바뀔 수 있다 — 고목은 r7 화소를 행 문자열로 얼려 두었다. `qa/blind.py` 는 쪽 넘김에서 줄 하나를 잘라 먹던 결함이 있었고(r8 P38), 이제 모든 카드가 쪽 안에 있는지 단언한다.

## 웨이브 장소 되살리기 beodeul_wave_places (2026-10-29) — 원본 그림 칸 15,770칸, 장소 다섯

**왜:** 2026-10-08 장르 웨이브의 손 도트 장소(화산 지대 필드·폐허 마을·빙하기 설원·산악 요새 낭떠러지 보정판)는 Python 스크립트가 그린 데모 렌더뿐이었고 공용 칩셋에 구워진 적이 없다.
2026-10-09 저장소 리셋으로 작업 폴더가 사라졌고, 고아 커밋 `0bfba316bc` 에 대화 기록 재생으로 복원한 스크립트만 남았다. 『폴른 스타』 2막 계획 그림(재의 들판·새벽샘 터·얼음 호수·관문 요새)이 이 넷이다.

**스크립트 재실행 결과(원본 = viz 페이지에서 뽑은 무손실 PNG, `tiledata/beodeul-variants/_revive/orig/`):**

| 장소 | 복구한 의존 | 다시 그린 그림 vs 원본 |
|---|---|---|
| volcano-field | `beodeul-kits/autotile_edge.py`(고아 커밋), 비교판의 없는 dark-fortress 그림은 건너뜀 | 화소 1.2% 다름(물체 배치 같음) |
| ruined-village | `_lib-5/bd5.py` 의 옛 워크트리 절대 경로 → 저장소 상대 경로 | 물체 배치 같음, 땅(풀) 색이 달라 65% 다름 |
| mountain-fortress | `mf_ground.py` 복원 손실 셋: `worley.second`(두 번째 판 id), `cliff_px` 인자, `_hash`·`vnoise` import | 2.8% 다름 |
| ice-age-field | 산악 요새 `parts/`(전나무) 먼저 필요 → `make_mountain_fortress.py --parts` | 22% 다름 — 스크립트는 웨이브 5 보정 뒤 판이라 물체가 더 많고 숲 난수가 밀렸다 |

그래서 **그림은 원본 PNG 를 그대로 칸으로 자르고**, 스크립트는 통행·단·계단·물체 위치만 준다(감독 우선순위 2번 경로).

**파이프라인** `tiledata/beodeul-variants/_revive/`:
1. `extract.py <장소>` — 스크립트를 `runpy` 로 돌려(렌더 없이) 장면 상태를 `state/<장소>.pkl` 로: 걷기 격자, 단(lev), 계단 칸, 물체 목록(위치·그림), 빙하기 설원은 물체를 뺀 땅 렌더(색 표).
2. `layers.py <장소>` — 칸마다 위층 화소·4방향 통행. 키 큰 물체(24px 이상)는 원본과 허용 오차 150 으로 맞는 방향(좌우 뒤집기 포함)의 실루엣을 위층으로. 통행은 단이 다른 칸 사이를 계단 칸으로만(계단은 세로로만), 산악 요새는 다리·성문 통로를 한 단으로 잇는다(스크립트 `bfs2` 와 같은 규칙).
   빙하기 설원은 물체 목록을 못 쓰므로 원본에서 「땅 색 표 + 그림자 곱 밖의 화소」 = 물체로 나눠 연결 덩이마다: 따로 선 것(폭 ≤3칸)은 밑동 칸 줄만 막고, 숲 덩이는 덩이 아랫변 화소가 칸 아래 반에 6개 이상인 칸·거의 덮인 칸을 막는다. 빙하·빙벽·물은 스크립트 지형, 눈길(path)은 늘 걷는다. `--diag` 그림 `diag/<장소>.png`(빨강 막힘·파랑 위층).
3. `bake.py` — 아래층 = 원본 칸 그대로, 위층 = 위층 화소만. 걷는 칸의 위층 = ★, 막힌 칸의 위층 = 막힌 물체(버들항 도시와 같은 규칙). 같은 그림·층·통행 칸은 한 칸. 128열 시트, 칸 15,770.
   맵 다섯: 재의 들판 `bd-wave-ash-plain`(화산 지대 필드 31~51줄 = 용암 강 남쪽만, 72×21, 북쪽 끝 출구로 열림) · `bd-wave-volcano-field` 72×52 · `bd-wave-ruined-village` 64×48 · `bd-wave-ice-age-field` 72×52 · `bd-wave-mountain-fortress` 72×56.
   겹쳐 그린 그림과 원본의 화소 차이는 다섯 모두 **0**(`out/report.json`). 재의 들판 동쪽 작은 용암 웅덩이(3×2)는 원본 그대로 남겼다 — 칸 복사로 덮으면 불씨가 남아 깨져 보였다(r1).
4. `routes.py` — 영상용 걷기 길(입구 → 볼거리, 최단 길).

**공용 배선:** `src/assets/bundled.ts`(`tex_beodeul_wave_places`) · `bundledChipsetGeometry.ts` · `bundledJson*.ts`(`beodeulWavePlacesTileset`) · `defaults/beodeulWavePlaces.ts`(create/ensure, 참고문서 `bd-wave-places` 한 용도) · `defaultAssets.ts`(새·기존 프로젝트) ·
장소 `src/project/beodeulWavePlaceReferences.ts`(생성 파일) → `PLACE_REFERENCES`, 스냅숏 `regionReferences/beodeul-wave-places.json`(여러 맵 한 파일, 조선과 같은 `fromMaps`). 미리보기 `public/assets/region-references/bd-wave-*.png`.
조수는 `import_region_reference({id:'bd-wave-…'})` 로 통째로 가져온다. 낱칸 재료가 아니다(키트·오토타일 없음).

**정본 저장·재로드:** `npx tsx --import ./tiledata/jp-city/refs/css-stub.mjs scripts/content/beodeul-wave-places/sample-project.mts <dir> <out>` — 새 프로젝트에서 다섯 장소를 `importReferenceScene` 로 가져와 project.sqlite 에 저장 → 다시 열어 네 층·타일셋 대조. 출하 플레이어 영상 `scripts/qa/runtime/beodeul-wave-places.capture.mjs`(netns 안).

**3/4 관문:** 스크립트가 새로 찍은 조각 199장(`gate-items.jsonl`, `gate_items.py` 가 이름으로 종류를 정함)을 `object-gate review` 에 냈다. 프로필 4d8774b517f41638 은 rejected(미보정)라 영수증은 조언이다 — 이 그림은 **3/4 관문 미통과**로 다룬다. main 반영 전에 사람·감독 허용이 필요하다.

**남은 것:** 문·출구·적 이벤트 없음(그림뿐). 빙하기 설원 물체 통행은 원본 분할이라 거칠다. 『폴른 스타』 2막 연결(act2Places.ts 의 평면도 맵을 이 장소로 바꾸기)은 하지 않았다.

## 이식 원본 그림 로드(내보내기·하위 폴더, 2026-11-29)

- `tileGraftImageCache` 는 이식 원본 그림을 `withInlineAsset("/assets/…")` 로 연다. 전에는 루트 절대경로로 열어 하위 폴더에 올린 게임에서 404가 났고, 맵 화면(`map-view:`) 오프닝 배경 미리 굽기가 실패했다.
- 내보내기 모드(`isExportAssetMode`)에서는 프로젝트가 쓰지 않는 원본(`unusedGraftSourceTextureKeysForProject`)을 굽기 목록에서 뺀다. 내보내기에 싣지 않는 그림이라 요청하면 항상 404다(`setSkippedGraftSourceResolver`).
- `createGraftedTilesetCanvas`·`bakeTilesetTextureCanvas` 의 `expectedMissing` 에 든 원본은 없어도 경고하지 않는다(「…장을 찾지 못해」 부팅 경고 제거).
- `bundledJsonKeysForProject` 는 `beodeul_city` 타일셋을 쓰면 `beodeulStands`·`beodeulHouseSets` 룩 JSON 을 미리 읽는다. 첫 필드 진입 때 동기 XHR 경고(`[bundled-look-json]`)가 나지 않는다.

## 저대비 바닥 타일셋·47-블롭 오토타일·실내 바닥 전면 재구축 (`ogv2-ground-v1` + `beodeul-ogv2-v2`, 2026-11-29)

**왜:** 버들항 기본 길 포석(`#3221`, `grad=35.8`)·마당 자갈(`beodeul_yard_cobble`, `maxSpan=177`, `std=54.7`)·마당 판석(`beodeul_yard_flag`, `maxSpan=167`)은 고주파 회흑색 줄눈과 깨진 자갈 노이즈가 전경 캐릭터·기물 실루엣과 충돌했고, 기본 풀밭(`#737`, `std=5.8`)·광장(`#1509`)·모랫길(`#23175`)은 1×1(`16px`) 단일 반복이었으며, 농가 흙길(`beodeul_farm_lane`)은 4방 16칸(`variantMap["255"]` 누락)이었고, 실내 바닥(`beodeul-interiors` 7종)은 `50%` 보라-검정 벽 그늘(`DARK=(26,16,34)`)이 덧칠되어 있었다.

- **v1 기본 16×16 바탕 & `beodeul-looks` 재질 (`beodeul-ogv2-ground-v1`):** `scripts/content/beodeul-ground-ogv2/generate_beodeul_ground_v1.py` 가 중명도 잠금 팔레트(`tiledata/beodeul-city/ogv2-ground-v1/palette.json`, `OKLab ΔL ≤ 20.0`, `adj ≤ 3.2`)로 `#737`·`#3221`·`#1509`·`#23175` 바탕 및 `beodeul-looks` 14종 재질(총 24종)을 절차적(procedural) 생성하고, `apply_beodeul_ground_v1.py` 가 `solid()` 연속 화소 마스크 및 연석 영역(`curb_footprint`)으로 `tex_beodeul_city`·`tex_beodeul_nature`·`tex_beodeul_ground` 를 치환한다.
- **v2 야외 11종 4×4 심리스 + 47-블롭 오토타일 (`beodeul-ogv2-v2`):** `scripts/content/ogv2-beodeul-v2/generate_floors_v2.py` · `build_autotiles_v2.py` · `bake_beodeul_floors_v2.py` 가 `fable-city.json` 잠금 팔레트(`OKLab ΔL 10.0~14.4 ≤ 15.0`, `adj 0.99~2.15 ≤ 3.2`)로 야외 10종 `64×64`(`4×4` 16칸) 바탕을 생성하고, 풀밭 `beodeul_meadow_4x4` + 10종 8방 47-블롭(`phaseVariants` `4×4` 포함: `beodeul_road_autotile`, `beodeul_plaza_autotile`, `beodeul_sand_autotile`, `beodeul_farm_lane`, `farmland`, `farmland_watered`, `beodeul_yard_cobble`, `beodeul_yard_dirt`, `beodeul_yard_flag`, `beodeul_yard_flag_dirt`) 총 620칸을 기존 시트 내 예약 빈 구간 `59,776..60,799`(총 `61,376`칸 불변, 기존 `tileGrafts` 번호 이동 0)에 굽는다(`#737` `beodeul:grass` 및 `#1509` `beodeul:plaza` 보존).
- **실내 바닥 7종 전면 교체 & 팔레트 1단 벽 그늘 (`beodeul-interiors`):** `floor-{dplank,plank,flag,ovenf,earth,parquet,grey}.png` 7종을 저대비 `8×4`/`4×4` 심리스 원판으로 교체하고, `scripts/content/beodeul-interiors/bake.py` 의 `shade_floor()` 가 옛 `50%` 보라-검정 반투명 그늘 대신 `fable-city.json` 같은 램프의 한 단 어두운 색으로 2px 벽 접촉 그늘만 입힌다.
- **3/4 관문:** **3/4 관문 미통과 — 오너 면제**(`owner-ogv2-beodeul-ground-2026-11-29`, `owner-ogv2-beodeul-v2-floors-2026-11-29`, 출구 `bundle, shared`).
