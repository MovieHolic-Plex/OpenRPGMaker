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

## 문 열림 애니메이션 · 밝은 잔디 접지 (`beodeul_door` · `beodeul_ground`)

- **새 건물 후보 허용/거절 대기열:** `beodeul_forms` 의 ㄱ자집·여관·대장간·창고 4종은 2026-10-05 반려되어 선택 목록에서 제거됐다(긴 민가·좁은 2층집만 유지). 신규 건물 후보 절차는 [beodeul-building-review.md](harnesses/beodeul-building-review.md) 를 따른다.
- **문 열림 애니메이션 (`beodeul_door` · `apply_beodeul_door_animation`):** 살림집 원본 문(5743/2333) 8단계 열림 시트(`scripts/content/build-beodeul-door.py`, `defaults/beodeulDoor.ts`, 16칸). `apply_beodeul_door_animation({mapId,eventId,frameMs?})` 가 열기 → transfer → 실내 복원 → 귀환 닫기 6→0 을 배선한다.
- **밝은 잔디 접지·꾸밈 (`beodeul_ground` · `dress_beodeul_ground`):** 737 잔디를 유지하며 2층 그림자·낙엽·흙, 4층 기초·밑동·연결(`bdg-tree-neck`, ★)·살림 소품을 덧그린다. `author_beodeul_town` 은 river/coast/city 완성 뒤 자동 마감(desert/snow/swamp 제외). 참고문서 용도 `beodeul-ground-dressing`.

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

## 마을 성벽 bd-wall (2026-10-22, 3판) — 3/4 성벽 길·성문루·망루·계단·쪽문, 눈·사막 변형, 칸 28,544~29,567

- **그림·팔레트**: `scripts/content/beodeul-wall/wall_art.py` 코드 손 도트(기본 296조각 + `snow:*` 눈 변형 + `desert:*` 사암 변형). 버들항 시트 앞 칸 팔레트만 허용(`bake_wall.py` 잠금 검사), 빛은 왼쪽 위.
- **기하(16px 격자)**: 가로 성벽(북·남) = 윗면 2줄(판석 통로+흉벽) + 앞면 4줄(64px). 세로 성벽(서·동) = 2칸 폭 윗면만. 모서리 2×2. 성문루 4×8(윗면 3줄+앞면 5줄, 아치 통로 2칸 x 16~47), 망루 3×9(윗면 3줄+앞면 6줄, 변형 3종 `tower`/`tower1`/`tower2`), 앞면 변형 8종(`a~h`), 땅 그림자 12행.
- **쪽문 문루**: 세로 성벽을 길이 지나는 곳은 성벽 위로 솟은 네모 문루(앞면 늘 2줄 이상, 남쪽 아치 없이 화살 구멍·방패, 양옆 땅 길에 터널 입 `mo_w`·`mo_e`, 열린 성문루 뒤 `mo_n`). 모서리 망루와 1줄 이상 띄운다(`길 끝 줄 ≤ y1−4`). 옛 끝 마감 `*_endS_*`·`*_endN_*` 는 칸 번호만 보존.
- **굽기·참조**: `bake_wall.py` 가 시트 꼬리 8행(28,544~29,567)에 덧붙인다(`--gate-export DIR` 조립 그림 18장, `--no-gate` 개발용). 칸 매핑은 `src/assets/beodeulTownWallPieces.json`, 참고문서 용도는 `beodeul-town-wall`(`tiledata/beodeul-town-wall/`, `public/assets/beodeul-town-wall/`, `wall_refs.py`). 3/4 관문 18장은 프로필 미보정으로 위임 허용(`delegated by user to supervisor 2026-10-23`) 기록.
- **둘레·성문 규칙 (`src/editor/tools/beodeulTownWall.ts`)**: `planTownWallRing` = `bake_wall.py` `plan_ring`. `townWallLayout(W,H,seed)` 는 `x0=1, y0=2, x1=W−2, y1=H−8`, 남쪽 망루 윗면 줄(`y1−2`)도 집 자리에서 제외. `stampTownWall(map, plan, biome)` 은 3층 본체 + 2층 터널/그림자(빈 땅만). `author_beodeul_town` `walls:true`(이름에 성벽·성곽·성문·요새면 자동)는 평지·강 없음·크기 +4×+11·`riverbank→street` 전환, `wallGate`(`S` 기본·`N`·`NS`)로 성문 1개씩(폭 12% 안 기존 길 우선, 나머지 끊고 막다른 끝 정리), `wallSideGaps:true` 일 때만 서·동 틈 허용. 성문 길은 `_exactCells` 로 정확한 칸만 칠하고, 집 수 부족 시 +8×+6 씩 두 번까지 확장 재시공. 모래·눈 성벽 안쪽 발치 2~3줄에는 4~8칸마다 작은 덩이 배치. 결과 `data.walls = {gates, gaps, towers, stairs, blockedRoads, southGateRoad?}`.
- **기존 프로젝트 이식 칸 옮기기 (`localTailRelocation.ts::relocateLocalTail`)**: `ensureBeodeulCityTileset(tileset, project)` 가 로컬 꼬리 `[사본 번들 끝 B, count)` 를 새 번들 끝 뒤로 행 폭 배수만큼 이동(칸 표·이식·애니메이션·킷·오토타일·묶음·팔레트·맵 4층·스택·절벽·`changeTile`·지형 도장 일괄 변환). 검증 `scripts/qa/beodeul-graft-relocation-proof.mts`, 시험 `test/beodeulCity.test.ts` (`beodeulGraftRelocation`).
- **설원 오두막 문 보정**: `find_pick_doors.py` `DOOR_OVERRIDE` 와 `pick-doors.json` 에서 `snowfield-hut` 문 열을 1열(x 22~32)로 고정.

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

## 민가·성당 원본 보존 보정 · 일광 보정 (`beodeul_architecture` · `harmonize_beodeul_daylight`)

- 원본 보존 민가·성당 보정 계약과 하네스 절차는 [beodeul-architecture.md](harnesses/beodeul-architecture.md) 를 정본으로 따른다(기존 지붕·윤곽·도트 질감 보존, 창문·중복 문·벽색·기초만 국소 보정; `beodeul_architecture` 336칸, `refine_beodeul_village`, `ensureBeodeulArchitectureTileset`).
- `harmonize_beodeul_daylight({mapId})` 는 `beodeul_ground`(304칸 확장)의 일광·접촉 그림자·저대비 잔디(2층 빈칸)와 길 연석 보정(1층 graft, `connectTileIds` 연결)을 기존 맵에 멱등 적용한다.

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
- 기존 프로젝트는 이관하지 않는다. 합본 마을 맵은 그대로 합본 마을 팔레트로 그려진다.
- 조수(2026-10-01 변경): `defaultOutdoorTilesetId`(`forestHarmony.ts`)는 **프로젝트에 버들항이 있고 모든 맵이 버들항이면(= 새 프로젝트) 버들항**, 그 밖(합본 마을·숲마을 맵이 섞인 기존 프로젝트)은 예전처럼 `forest_harmony` 가 있으면 그것이다. 보는 맵의 계열은 `toolRunner.ts` 60~100행의 계열 규칙이 지킨다. 「마을 만들어 줘」는 버들항 프로젝트에서 `author_beodeul_town` 으로 간다 — 아래 「조수 마을 경로」.
- 계열(2026-10-01): 버들항의 `family` 는 **`"oprn-atlas"`(생성 칩셋)** 이다. 시트 JSON 은 `"easyrpg"` 라 숲마을과 같은 계열로 묶였고, 계열 검사(`toolRunner.rejectTilesetFamilyChange`)가 버들항 맵에서 숲마을 새 맵으로 가는 것을 막지 못했다. `createBeodeulCityTileset` 이 덮어쓰고 `ensureBeodeulCityTileset` 이 옛 사본을 고친다.
- `create_map`(2026-10-01): 타일셋의 정본 메타데이터를 우선해 바닥을 채우고, 버들항은 잔디 737을 쓴다(`plainGrassTileFor`, `defaultMaps.ts`). 예전엔 모든 칩셋에 합본 마을 번호 240을 넣어 다른 타일셋에서 벽·장식처럼 보였다.
- 시작 마을(2026-10-01): 「예제로 시작」(`projectStartSeed.ts`)은 `createBeodeulStarterMap`(`src/editor/content/beodeulStarterMap.ts`) — `author_beodeul_town` 40×30 seed 7(주택가·시장 둘·저택) 뒤 오른쪽 남는 띠를 비우고 첫 띠 아래 길(2줄)을 동쪽 끝까지 잇는다. 첫 구간 뼈대가 (가로-1, 시작 y)에 다음 맵 문을 달기 때문이다. 시작 칸 (3, 13). `createStarterMap` 자체와 샘플 모험(`createDefaultProject`)은 합본 마을 칸 번호로 꾸민 것이라 그대로다. (옛 첫 실행 안내 `firstRunGuide.ts` 는 2026-11-28 제거.)
- 몬스터 수집 도로(2026-10-01): `author_wild_route` 가 버들항 맵도 깐다(`wildRouteBeodeul.ts`) — 합본 마을 경로와 같은 길 계획(`planRouteCorridor`)을 **`버들항 모랫길`** 오토타일·짙은 잎 풀(11628, 키큰 풀 대용)·꺾임 비용 경로(`routePathStraight`)·`pruneLoops`·숲 벽(`plantBeodeulForestWall` 수관 오토타일)·깊은 숲길 1칸 소품(`dressBeodeulVerge`)으로 시공한다. 맵에 `mapRole: "field"` 를 붙이고 `routePropPolicy.ts` 가 필드 맵에 마을·항구·농장 소품을 `settlement-prop-on-route` 로 거부한다. 계약 `test/toolsExtended.test.ts` (`wildRouteBeodeul`).
- 계열 규칙(`isCombinedTownCompatibleTileset`)은 합본 마을 계열 기준 그대로다.

### 빠른 집·도로 도구 (2026-10-03)

높이 도구의 「집」은 버들항에서 반목조 집 3종(붉은 꽃/초록 창틀/불 켠 창)과 통나무 집 3종(초록/파랑/붉은 문)을 기본 카드로 보여 준다.
`src/editor/beodeulQuickHouse.ts`가 공용 `bd-mpart-*` / `bd-out-*` 부품의 실제 윗층 배열로 조립한다(`bd-manor-kits.md` / `bd-outskirts-kits.md`).
드래그 너비는 반목조 최소 7칸/통나무 최소 5칸, 최대 24칸. 반목조 새 집은 `bd-mpart-gable` 원본 5×4 박공을 중앙에 올린 4행 지붕이 기본이며 「지붕 형태」에서 3행 모임 지붕도 고른다(통나무 집은 3행 지붕). 층은 2행짜리 띠를 반복(최대 9층).
「지붕만」 모드는 벽 너비/층수를 유지하며 지붕 너비·형태를 바꾼다(옛 kit ID 유지, 새 박공 ID `_joined_gable`, 직접 덧칠/겹친 집 보호). 박공 사선 C칸이 중앙 M칸과 겹칠 때는 `bd-manor-small` 원본 (3,2)/(7,2)의 합성된 upper 칸을 써 구멍을 막는다.
AI `place_terrain_house` / `resize_terrain_house_roof`의 `roofForm: "gable" | "hip"`도 같은 조립기를 쓴다(`scripts/qa/gabled-roof-audit.mts`). 아래층은 비워 잔디를 유지하고 「도로」는 `beodeul_road_autotile`(몸통 3221)을 우선 고른다. 계약·조작은 [지형 도구 모음](terrain-design-suite.md#빠른-집과-도로).

### 팔레트 가상화·분류 (`tilePaletteVirtual.ts` · `tilePaletteFilter.ts`)

- 512칸 초과 커스텀 팔레트는 `tilePaletteVirtual.ts` 가 보이는 창 + 위아래 18행·좌우 1열만 DOM 에 렌더한다(DOM `.chipset-tile` 23,936 → 969, 필터 전환 42~100ms, 클릭 39~75ms).
- `tilePaletteFilter.ts inferTerrainUsage` 가 `tileMeta` 태그로 지형(2,482칸)을 추정한다. 잔디 737은 5행, 광장 8~22행, 길·물·모래 오토타일 본체는 179~181행(길 23015~·물 23025~23152·모래 23160~)에 있으며 일반 물칸 10,591개가 `water` 태그를 공유한다.

## 무엇이 어디에 있나

| 무엇 | 위치 |
|---|---|
| 그리기 파이프라인 (Python) | `scripts/content/lib/city_v6/` — 입구 `city6.py`, 키트 `city6_kits.py`, 소품 `city6_props.py`, 렌더 `city6_render.py`, 움직임 `city6_anim.py`, 메타 `meta.json`, QA `qa-v6.json`. 바탕 `assets/jungle-chipset-v6.png`, `assets/lawn16.png`·`water16.png` |
| 편집기 쪽 추가 출력 | `city6_render.py` 가 `city6_ground.png`, `city6_grid.json`, `city6_objects.json`+`objects/*.png`, `city6_houses.json`, `city6_people.json` 출력(`CITY6_NO_PEOPLE=1` 로 주민 제외) |
| 칸 자르기 | `python3 scripts/content/build-beodeul-city.py [--no-render]` → `public/assets/beodeul-city/beodeul-city-chipset.png`(128열), `src/assets/beodeulCityTileset.json`, `src/assets/beodeulCitySheet.json`, `tiledata/beodeul-city/map.json` |
| 원본 렌더 사본 | `tiledata/beodeul-city/render/`(주민 없음) · `render-full/`(주민 포함) |
| 타일셋 정의 | `src/project/defaults/beodeulCity.ts` `createBeodeulCityTileset` / `ensureBeodeulCityTileset` / `ensureBeodeulCityReferences` |
| 공용 배포 | `src/assets/bundled.ts`(`tex_beodeul_city`) + `bundledChipsetGeometry.ts`(128열) → `defaultAssets.ts` `ensureBundledTilesets` |
| AI 참고문서 | `python3 scripts/content/prepare-beodeul-city-references.py` → `src/assets/beodeulCityReferences.json` + `tiledata/beodeul-city/references/*.md` + `tiledata/beodeul-city/qa-tamper-checks.json` |
| 정본 저장 | `node scripts/content/save-beodeul-city.mjs` → `.oprn-projects/beodeul-city-r2-20260929`, 증거 `tiledata/beodeul-city/storage-proof-r2.json` |
| 예시 배치·배치 자 | `bun scripts/content/author-beodeul-layouts.mts [--only hilltop\|estuary]` (`scripts/content/lib/beodeul-layout-specs.ts`, `beodeul-metrics.ts`) |
| v7 그림 추가분 | `scripts/content/lib/city_v6/terrain7.py` · `road_fix7.py` · `kits7_common.py`/`kits7_manor.py`/`kits7_outskirts.py` → `tiledata/beodeul-city/kits7/` |
| 재로드 렌더·조수 시험 | `bun scripts/content/render-beodeul-city.mts`, `bun scripts/qa/beodeul-assistant-run.mts` |
| 블록 키트 (v8) | `build-beodeul-city.py` v8 절 → 번들 키트 `bd-block-*` 41종 + `tiledata/beodeul-city/blocks-v8.json` |
| 조수 스킬 | `assistant-skills/city-block-assembly/SKILL.md` (참고문서 `bd-work-order`와 `author_beodeul_town` 결과·노트가 같은 절차 제공) |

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
- 기본 오토타일(`beodeul_road_autotile` 길 포석 · 물 · 모랫길)과 블록 키트(`bd-block-*` 41종, `bd-river-*`, 저택·성 밖 목조집 부품)는 v7~v8(2026-09-29)에서 번들에 통합되었으며, `ensureBeodeulCityTileset`·`ensureBeodeulCityReferences` 로 기존 프로젝트에도 보강한다.

## 농장 beodeul_farm 2판·3판 (2026-10-14) — 경작지 `farmland`·`farmland_watered` · 작물 · 울타리 · 헛간·닭장

농사 런타임(`playSceneFarming.ts`)은 오토타일 그룹 `farmland`(`farmlandGroupForTileset`)과 물 준 칸 `farmland_watered`(`wateredFarmlandGroupForTileset`, 틴트 없음)로 경작지를 그린다.

- **그림·굽기**: `scripts/content/beodeul-farm/farm_art.py`(코드 손 도트, 3판에서 버들항 민가 기와·회벽·울타리 화풍 정렬), 굽기 `bake_farm.py [--gate-export DIR]`(꼬리 덧붙이기, 3/4 관문 27/27 미보정 임시 통과 + 조립 표본 `fence_assembled`). `bake_picks.py` 끝에서 자동 호출.
- **칸 번호 (`BEODEUL_FARM_BASE = 27648`)**: 마른 흙 27648~27907 · 물 준 흙 +6열 · 농장 흙길 `beodeul_farm_lane` 27680+마스크 · 풀 무늬 27808~27813 · 작물 28160~28169(밀·배추·토마토·씨 뿌린 이랑) · 울타리 28288~28300(가로·세로 `v`/`vE`·모서리·열린 틀 문·끝) · 헛간 27664(6×6) · 닭장 27672(3×3).
- **그룹·키트·이관**: 오토타일 `farmland`/`farmland_watered`/`beodeul_farm_lane`(`BEODEUL_FARM_AUTOTILE_IDS`), 묶음 `beodeul:farm*`, 키트 `bd-farm-*`(`plot-*`, `fence-*`, `fenced-plot`, `barn`, `coop`). 기존 프로젝트는 `ensureBeodeulCityTileset` → `extendPickedParts` + `mergeShippedFarm` + `mergeShippedKits`(`bd-farm-`). `routePropPolicy` 는 필드 맵에 헛간·닭장을 거부.
- **참고문서·검증**: `npx vite-node --script scripts/content/beodeul-farm/farm_scenes.mts [--refs]` → `beodeul-farm` 용도(`public/assets/beodeul-farm/`, `tiledata/beodeul-farm/`). 런타임 검증 `farm_runtime_check.mts`. 런타임 작물 스프라이트는 별도 `FARMING_CROP_SPRITE_ASSETS` 사용.

## 남은 것

- 왕성 키트 아래 절벽 양 끝 단면, 원본 북쪽 절벽 x≈55 단차 끝, 호수 항구 키트 내부 결함, `beodeulCityTileset.json` 약 7MB tileMeta 크기, 참고문서 선행 읽기 다중 이미지 묶기는 미해결 항목이다.

## 조수 마을 경로 (2026-10-01) — `author_beodeul_town` 라우팅

- `author_beodeul_town`(`src/editor/tools/authorBeodeulTown.ts`)이 버들항 마을(기본 `theme: "river"`, `coast`/`desert`/`snow`/`swamp`/`city`)을 조립한다. `author_village` 는 대상이 버들항이면 `rerouteToBeodeulTown` 으로 되돌려 보낸다.
- `beodeulTownRoute.ts::beodeulTownTargetFor` 가 버들항 노트를 생성하며 `plainTurn.ts`·`villageContract.ts` 는 버들항 마을에서 옛 12채 숲 마을 계약을 건너뛴다. `sessionToolExposure.ts` 가 `check_city_form`·`check_reachability` 를 짝지어 노출하고 `TILESET_REFERENCE_WRITERS` 에 포함된다.
- 실모델 시험 `scripts/qa/beodeul-village-plain.mts`, 오프라인 검증 `scripts/qa/beodeul-town-offline.mts`. 없는 `categoryId` 에 가능한 용도 id 를 반환(`unknownIdMessage`).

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
회귀 계약 `test/beodeulCity.test.ts` (`beodeulPickedParts`).

### 참고문서 (조수)
용도 5 — `beodeul-picks-village`(포구·방앗간·포도원·장터) · `climate-village`(사막·광산·설원·늪) · `dungeon`(하수도·카타콤·바다 동굴·신전) · `special`(곶 등대·난파선·화산 동굴·마법사의 탑) · `field`(해안 절벽길·숲길·산길·밀밭).
MD 사본 `tiledata/beodeul-city/references/bd-pick-doc-*.md`. 입구 메타데이터는 `stamp_object` 결과의 `entrances` 로 조회한다.

## 마을 문법 · 형태 · 자연 물가 · 지형 먼저 · 코드 지형 (`beodeulVillage.ts` · `beodeulTerrainGen.ts` · `beodeulCodeLayout.ts`)

### 마을 문법과 형태 넷 (`buildBeodeulVillage`)

- `author_beodeul_town` (`src/editor/tools/beodeulVillage.ts::buildBeodeulVillage`)은 `theme`(`river` 기본·`coast`·`desert`·`snow`·`swamp`, `city` = 블록 격자)과 `form` 으로 마을을 시공한다.
- **형태 (`resolveVillageForm`)**: `plaza`(장터·광장 명시 시만) · `street`(큰길·뒷길 고리, 광장 없음 — 포구 `street` 는 해안선 만·잔교·말림터를 따라 큰길이 굽음) · `riverbank`(강 서쪽 0.2W, 동쪽 남북 둑길 + 나루 + 방앗간 널다리) · `scatter`(폭 1 모랫길·갈래길, 집 간격 4~8). `DEFAULT_FORMS` 에 `plaza` 는 없다.
- 계획 격자(`occ`)와 덮임(`cover`)을 분리하고 칠 순서는 **길 → 광장 → 물**(`fill_region` 틈 메우기 왜곡 방지). 집·앵커는 `appendStructurePlacement` 로 기록하고 고른 건물 문 칸은 `find_pick_doors.py` → `tiledata/beodeul-variants/pick-doors.json` → 키트 `parts.entrance` 에 반영한다.
- **자연 덧그림 팩 `beodeul_nature`** (`public/assets/beodeul-nature/chipset.png`, `src/assets/beodeulNatureCatalog.json`, `beodeulNature.ts`, `build-beodeul-nature.py`): 모두 2층 투명 ★(통행+상위 — ○로 두면 1층 물의 ×를 덮어 물 위를 걷는다). 그림자 264종(집은 밟힌 흙 `soilTiles` 포함), 8이웃 물가 둑 256꼴(`bankGrass`·`bankLawn`·`bankSnow`·`bankBog`·`bankMud`·`edgeLawn`), 둥근 밭 울타리 모서리(`ROUND_CORNER`, 칸 1529~1532).
- **키트 놓기 규칙 (`src/project/kitPlacementRules.ts`)**: `stamp_object` 가 1층 뜻·높이 단을 검사해 위반 시 `kit-placement-rule` / `relief-placement-rule` 로 거절한다(물레방아=물+뭍, 배/수련=전부 물, 잔교=몸통 60%/머리 80% 물, 입구 건물=물 금지, 두 단 걸침·경사로·남쪽 높은 칸 가림 금지).
- **다리·물레방아·밭 울타리·빈터 열기**: `widenForBridge` 가 다리 앞뒤 6줄을 5칸 폭 물로 넓히고 돌다리 상판은 큰길 포석으로 교체. 물레방아는 강 서쪽 둑에 방앗간(`bd-house-h109_0`)과 짝으로 배치. `planFence` 는 길에서 걸어 닿는 변에 문(`CLEAR`)을 잡으며, 13단계 직전 0-1 BFS 로 갇힌 빈터·문 앞을 연다(`data.opened`). 화분·장작(`WALL_HUG`)은 집 벽에 붙을 때만 배치하고 건물 그림의 둘째 문도 6걸음 안 길에 잇는다.
- **집 보호와 재시공**: 완성된 집(`structurePlacements`)은 `houseProtection.ts` 가 덮어쓰기를 거절한다. v2 마을 빌더는 이벤트·외부 문 연결이 없는 맵이면 새 id(`<id>_r2`)로 재시공 후 시작 맵을 옮기고 옛 맵을 삭제한다.
- 오프라인 프로브: `bun scripts/qa/beodeul-village-offline.mts`, `bun scripts/qa/beodeul-village-forms-probe.mts`, `bun scripts/qa/village-variety-probe.mts`.

### 지형 먼저 & 코드 지형 (`beodeulHeightFirst.ts` · `beodeulTerrainGen.ts` · `beodeulCodeLayout.ts`)

- **기본 순서**: 성벽 마을·`landform:"flat"`·`terrain:"flat"` 이 아니면 지형 먼저(코드 지형 기본, `terrainGen:"bands"` 는 등고선 띠)로 짓는다. `make_place` 는 마을에 `hints.landform`·`hints.water` 가 없으면 1회 되돌려 모델이 땅을 설계하게 하고(`V2Session.terrainBounced`), `seed` 는 모델 입력에서 제거해 `make_place` salt 로 다양성을 확보한다.
- **코드 지형 생성 (`beodeulTerrainGen.ts::generateCodeTerrain`)**:
  1. 가로로 2.6배 늘인 domain-warped fBm + ridged 잡음 + 성격 힌트(`hill`/`slope`/`terraces`/`plateau`/`flat`) + 혀 잡음으로 높이맵 생성 → priority-flood + stream-power 침식(K=1.4) + 열 침식.
  2. 강은 흐름 누적 경로 + `meanderPath`, 바다는 낮은 땅 24% 분위, 늪은 낮은 땅 46%(단 없음).
  3. 히스테리시스(`t±0.025`)로 단 양자화 → 다수결 다듬기 → 7~13칸 토막 엇갈림(끊긴 절벽 조각) + `cliffBreaks` 숲 씨앗 → 소규모 조각(`max(40, W·H·2%)` 미만) 합치기 → **단 번호 ×2(단 하나 = 두 칸 절벽)**.
  4. 땅 모양 낱말이 없는 강·평지 요청(강가 시골·들판·포구·장터, 늪 제외)은 `bands: true` 동서 굽은 띠 하나만 북쪽(`H×0.27`)에 두고, 물이 지나는 열은 끊어 어깨에 숲 씨앗을 둔다.
- **조수 2단계 배치**: 코드 지형 마을은 첫 `make_place` 에서 미리보기 PNG(`beodeulTerrainPreview.ts`)와 `describeCodeTerrain`·`villageLayoutGuide` 요약을 돌려주고(`V2Session.villageTerrain`), 모델이 `hints.layout`(`gather{x,y[,plaza]}`·`landmark`·`anchor`·`work`·`houses[{x,y,kind}]`·`fields`·`forests`·`pastures`·`orchards`·`props`·`exits`)를 채워 재호출하면 같은 `terrainSeed` 로 짓는다(`cleanLayoutHint` 가 0-채움 무시). `spec.exits` 는 `layout.exits` 앞에 자동 합류.
- **광장 규칙 (2026-11-14)**: 판석 광장은 `gather.plaza === true` 또는 `form: "plaza"` 일 때만 깔고, 나머지는 길가 마을(우물 + 곁들이). 자동 배치 모이는 곳은 물가 또는 큰길 어귀 절반쯤. 시험 `test/houseSets.test.ts`.
- **길·늪·어촌·집 크기**: `beodeulCodeLayout.ts` `routePath` 는 남북으로만(동서 계단 조각 없음) 곧게 3~4칸 온 뒤 단을 건넌다. 늪 수상 마을은 물 위(`onBog`)에 집+널판 마루(`swampDeck`)와 널길을 깔고, 어촌(`fishing:true`)은 물가 6곳 소품 + 얕은 포구 폭 2 짧은 잔교(`pierStones`)를 둔다. 널다리 양끝은 4칸까지 뭍에 잇는다. `layout.houses[].kind`(`small`/`medium`/`large`)는 해당 크기 무리를 4칸 안 우선 탐색.
- **칩셋 계단 (칸 수 불변)**: 3b 가 계단 코드(5~8)를 놓고 12c 에서 남북 계단 1층을 `bd-mpart-stairs`(폭 1=가운데 열, 폭 2↑=1·2·3열)로 교체한다(`*-steps` relief 양식, 대체 도트 `rampArt.json`). 단 높이 1단은 2칸, 2단(코드 지형 기본)은 3칸이며 동서 계단 조각은 칩셋에 없다.
- 프로브·픽스처: `bun scripts/qa/village-code-terrain-probe.mts`, `bun scripts/qa/village-height-first-ab.mts`, `bun scripts/qa/runtime/village-terrain-first-fixture.mts`.

### 숲 수관 오토타일 · 공용 시설·황록 나무 (`beodeulForest.ts` · `beodeulFacilities.ts` · `beodeul_warm_trees`)

- **과수원·출구(코드 지형 5판):** 과수원은 울타리 없이 둥근 나무 줄 + 사과 상자(`bd-prop-crate_apple`). 큰길은 요청 방향 가장자리 가운데 60%(양끝 20% 밖)를 먼저 찾는다.
- **수관 오토타일 (`src/editor/tools/beodeulForest.ts`):** `author_beodeul_town` 의 숲과 `plantBeodeulForestWall` (`author_wild_route`·이야기 산책), `place_props` 숲 붓(`plantBeodeulCanopyArea`)은 `shapeBeodeulCanopyMask` → `planBeodeulCanopy` (`BEODEUL_NATURE.forestCanopy`, leaf/snow) → `writeBeodeulCanopy` 로 깐다. 수관은 같은 높이(`relief lv`) 칸끼리만 잇고(남쪽 끝 줄은 2층, 속은 3층), 길에서 2~4칸 잡음 간격을 둔다. 나무 밑 땅은 `ensureBeodeulDarkGrass` (`beodeul_dark_grass`, 2×2 덩이 전용).
- **폴른 스타 고정 마을·숲:** 왕도 아스텔·새벽샘·서리나루는 `src/project/flagship/fallen/frozenTowns.json`(`withFrozenTowns`) 스냅숏 고정. 숲 6맵은 `fallen/forestMaps.ts`·`woodland.ts`(`composeBeodeulForest broadleaf`).
- **공용 시설·황록 나무·외장:**
  - `beodeulFacilities.ts` (`src/assets/beodeulFacilitiesPlans.ts`): 32개 RPG 시설을 `bd-facility-*` 구조물 키트로 합성, 참고문서 용도 `beodeul-facilities`.
  - `beodeul_warm_trees` (`tex_beodeul_warm_trees`, 328칸): 사용자 선택 황록 톤 나무 팩(`build-beodeul-warm-trees.py`, `bundled.ts`/`defaultAssets.ts`).
  - `beodeul_forms` (`beodeulForms.ts`): 긴 민가·좁은 2층집 2종 유지(ㄱ자집·여관·대장간·창고 4종은 2026-10-05 반려). 자연 기물은 아래 `beodeul_organic` 참조.

## 던전 시공기 불변식 (`author_dungeon` · `src/editor/dungeonKit/`)

던전 주제 14종·겉가죽·장치·주제 적 상세는 [dungeon-themes.md](dungeon-themes.md) 를 정본으로 본다. 여기서는 버들항 던전 시공기(`src/editor/dungeonKit/` · `src/editor/tools/dungeonTools.ts`)의 핵심 불변식만 유지한다:

- **3층 아키텍처:** (1) 칩셋 중립 층(`types.ts`·`grammar.ts`·`mask.ts`·`layouts.ts`: rooms/maze/blob 문법), (2) 칩셋 어댑터(`beodeul/` · `monster/monsterAdapter.ts`; 미지원 7칩셋은 `capabilities.ts` stub 거절), (3) 장르 프리셋(`genres.ts`: `pokemon` 짧은 던전 vs `rpg` 다층+상자+보스+장치). 라우팅은 `route.ts`(`build_monster_game` 은 미사용).
- **받침 규칙 (`src/project/groundSupport.ts`):** `checkKitPlacement` 와 `projectLint` (`ground-support`)가 천장(허공) 위 물체·벽 위 서는 물체·액체 위 비허용 물체·벽 밖 벽걸이·천장 칸 이벤트를 막는다.
- **천장 오토타일 (`beodeul_dungeon_ceiling` / `_b`, 28,416~):** `bake_dungeon_ceiling.py` 로 구운 46칸 오토타일이 방·통로 바깥 벽 윗면 띠를 잇는다(`compose.ts ceilingTile`).
- **층·계단·출구 계약:** `floors`(1~5)·`direction`(down/up)로 다층 생성. 1층 입구 계단은 `entrance`/`sourceMapId` 출구(`pickDungeonGateSpot` + `caveMouthSpotClear` + `mouthCutsWalk` 로 시작 주머니 막힘 방지, `exact` 연결 실패 시 갱구 회수), 마지막 층은 `exitStair:"none"`. 내려가는 계단은 `holeSomewhere` 가 깊은 방→다른 방 순으로 반드시 확보한다(바닥 그림 `decal` 3칸 회피).
- **채우기·배치 안전장치:** `populate`(rpg 기본 on, `choosesOwnGraphic`), `chestSpots`(북벽 앞·물/다리 회피), `rebuild:true`(같은 `mapId` 재시공), `composed-layout` 태그(`dungeon-room`)로 배치 품질 권고 제외, 물 위 고립 다리 칸 제거, `fillWallIslands`(≤30칸 벽 덩이 제거), `cavePurpose`(둥지·야영·낙석 8칸 간격). 검증 `scripts/qa/dungeons/proof.mts` · `scripts/content/dungeon-proof.mts`.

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

## 기물 꼬리 bd-obj (2026-11-12~14) — 이야기 16종 · 변형 50종 · 새 종류 105종 · 마을 종류별 331종 (칸 34,944~36,223)

- **정본·굽기**: `tiledata/beodeul-objects/`(`pieces/*.png` · `spec.json` · `catalog.json` · `kinds.json` · `KINDS.md`), 굽기 `python3 scripts/content/beodeul-objects/bake.py [--dry]`(덧붙이기 전용, 멱등, `bake_waterworks.py` 끝에서 자동 호출). 기존 사본은 `ensureBeodeulCityTileset` → `relocateLocalTail` + `extendPickedParts` + `mergeShippedKits`(`bd-obj-`)로 갱신하며, 공방 칸 번호 충돌은 `detachWorkshopTiles` 가 방지한다(`harnesses/map-objects.md`).
- **3/4 관문**: **3/4 관문 미통과 — 오너 면제**(Claude Fable 5.2 medium 한 방, 출구 `bundle, shared` — 스토어 출구 막힘):
  - 이야기 16종 (`34,944~34,998`, `fable-oneshot-2026-11-12`): 샘·동굴/유적 입구(`parts.entrance`/`ai.access`)·빛나는 파편·야영 천막·가축 우리·늪 널빤지 길 4종(3층 바닥 그림으로 물 위 통행 허용)·곡괭이·게시판·쪽지·봉인 제단·무너진 기둥·기록부.
  - 종류별 변형 50종 (`34,999~35,113`, `fable-variety-beodeul-2026-11-12`): 우물·벤치·이정표·상자·통·모닥불·짚가리·장작·가로등·수레·제단·화로·계선주·빨래 건조대·화분·꽃상자·꽃밭·허수아비·입간판·짐 더미 20종류의 대체 그림. `bake.py` `variant_base` 가 원본과 크기·막힘·빈 칸 일치(`ai.variantOf`)를 검증한다. 빌더·조수는 원본 id 를 쓰고 실행 시 `src/project/kitLook.ts` 가 게임 열쇠로 1종을 고른다.
  - 새 종류 105종 (`35,114~35,455`, `fable-objects100-beodeul-2026-11-14`): 마을 살림·생업 30, 포구·물가·물 위 16(물 위 태그 `물 위` 는 물 칸 전용, 물 징검돌 `bd-obj-step-stone-a`/`-b` 만 통행 가능), 농장·과수원 15, 길가·들·숲 16, 절벽 10, 유적·묘지·이야기 18. 강가·포구 마을과 들길(`wildRouteBeodeul.ts`)에서 `src/editor/tools/beodeulObjectSets.ts` 가 게임 열쇠별로 한 벌을 놓고 `beodeulObjectsCuttingWays` 로 길목 막힘을 걷는다(이야기 물건은 이름 호출 시만).
  - 마을 종류별 331종 (`35,368~36,187`, `fable-objects300-beodeul-2026-11-14`): 외딴 마을 18 · 마을 14 · 읍 6 총 38종류별 생업 장면 기물(각 6~12종, `kind:<종류 id>` 태그 · `kinds.json`) + 공통 59종(`kind:common` — 가게 간판·짐·울/문·등·화분·의자·수레). 줄 나룻배(`bd-obj-ferry-raft`)·빨래 디딤판(`bd-obj-wash-plank`)·건널 널(`bd-obj-gangplank`)은 물 위 통행 허용; 고래 뼈 문·묘지 문·장터 문은 가운데 아랫칸 통과; 울타리/홈통류는 `repeatability: repeat`, `growthAxis: horizontal`.
- **조수·참고문서·검사**: 킷은 `learnedFrom: "pack-preset"`, `주제 소품` 태그로 빈 땅 자동 채우기 제외. v2 `draw_object` → `generate_missing_object` `existingMatches` 와 `list_tileset_objects(query)` 가 이름·태그로 킷을 찾는다. 참고문서 용도 `beodeul-objects`(`prepare-beodeul-objects-references.mts`, `public/assets/beodeul-object-references/`). 검사: `test/beodeulPfx24.test.ts` (`beodeulObjects` · `beodeulObjectSets`). 탐침 `scripts/content/beodeul-objects/probe.mts` · `newWords.mts` · `cutWays.mts`.

## 마을 종류 beodeul-village-kinds (2026-11-14) — 서른여덟 종류, 장면은 통째로

- **정본·굽기**: `src/assets/beodeulVillageKinds.json`(`scripts/content/beodeul-village-kinds/kinds1.py`·`kinds2.py`·`build.py`), 읽기 `src/editor/tools/beodeulVillageKinds.ts`. 강가·포구 마을은 급(`beodeulSettlementRank.ts` 외딴 마을/마을/읍)과 터(물·단·숲·성벽·항구)에 맞는 종류 하나(`chooseVillageKind`)를 골라 필수 조각 3~8개로 묶인 **장면**(`role:"scene"`, `beodeulVillageScenes.ts`)을 통째로 배치한다.
- **배치·순서**: `sceneAnchorScore` 가 `commons`/`quay`/`workYard`/`gatherYard` 등 닻을 찾고(들·물가 8칸, 길가 6칸 이내), 코드 지형은 일터 문·모이는 곳 곁 터(`sceneYards`)를 집보다 먼저 예약한다(빌더 자동 선택 종류는 집이 먼저). 장면은 흙 마당(`beodeulCommons.ts`)·읍 안뜰 판석(`beodeulTownCore.ts`)보다 먼저 자리 잡아 바닥 위에 자연스레 앉는다. 공통 59종은 직종 간판(문 옆 2칸)·등(모퉁이)·살림(집 발치) 규칙으로 배치.
- **안전장치·기록**: `beodeulObjectSets.ts` `beodeulRouteGuard` 가 새 기물·장면·바닥 꾸밈이 걷는 거리를 2칸 넘게 늘리거나 땅을 가두는 것을 막고, 깨진 장면(`brokenVillageScenes`)은 통째로 걷는다. `layoutPlan.kind = "beodeul-village:<id>"`, 장면 영역은 `src/project/villageKindPlan.ts`·`place/where.ts`·`find_layout_regions` 가 읽는다.
- **조수 프롬프트 예산**: 늘 실리는 `VILLAGE_CARD` 에는 짧은 안내 1문장만 두고(예산 검증 `test/aiPfx10.test.ts` `aiV2PromptBudget`), 전체 38종 목록은 코드 지형 첫 땅 그림 답의 `villageKinds` 또는 모르는 `hints.kind` 알림에만 싣는다. 탐침 `scripts/content/beodeul-village-kinds/kinds.mts`.

## 요청 건물 beodeul-asked-buildings (2026-11-16) — `hints.buildings` & `stamp_object` 터 고치기

- **마을 시공기 요청 (`hints.buildings` · `beodeulAskedBuildings.ts`)**: `hints.buildings: ["cathedral"]` / `["kit:beodeul_city/bd-house-cathedral"]` / `["성당","여관"]`, `layout.landmark/anchor`, `hints.features` 의 킷 낱말을 최대 3개까지 받는다. 별칭 표 없이 킷 id·태그·이름으로 문이 아랫줄에 있는 건물(258종)을 찾아 모이는 곳(또는 마당) 북·서·동쪽 가장자리에 세운다. 모르는 건물 이름·마을 종류(`hints.kind`)는 거절하지 않고 가장 가까운 항목으로 보정해 알림에 후보 목록을 싣는다. 담 두른 마을·띠 지형도 첫 호출에 그대로 짓고 경고에 안내한다. 결과의 집 문 목록은 킷 id·좌표와 함께 건물 이름을 병기한다.
- **손으로 찍는 건물 터 고치기 (`buildingSite.ts`)**: v2 조수가 건물 킷(입구 있고 건물 쓰임 또는 >20칸)을 `stamp_object` 로 찍으면 `site:"fix"` 가 붙어 ① 맵 전체에서 집·길·벼랑·물·문 앞 도달을 모두 만족하는 가장 가까운 자리로 이동 ② 발자국 아래 2~4층 나무·소품·숲 머리를 그림 통째로 정리 ③ 문 앞 8걸음 안 길까지 연결·포장하고 결과를 `data.site` 와 경고로 알린다. 맵 전체에 맞는 자리가 없을 때만 `code: "building-site"` 로 거절한다.
- **뭍에 올린 배 정책**: `[game dry-boat]` 관문 결함을 제거하고 `placementRules.inlandBoats` 는 물·물가(3칸)·모래·선착장 위 배를 허용하며 내륙 한가운데 배만 조언 알림으로 낮춘다(`dry-bridge` 는 결함 유지).
- **시험**: `test/beodeulPfx23.test.ts` (`beodeulAskedBuildings` · `beodeulVillageKinds`). 탐침 `landmark.mts` · `stampfix.mts` · `samehash.mts`.

## 게임마다 다른 겉모습 · 집 벌 · 숲·바닥 (`beodeul-looks` · `beodeul-houses` · `beodeul-stands` · `look.grain`)

### 겉모습 `beodeul-looks` (`tex_beodeul_looks` · `src/assets/tilesetLooks.ts`)

- 타일셋 사본의 `look` 한 줄(`{ textureKey, surface?, trees?, woods?, houses?, plaza?, stand?, standKey?, meadow?, grain?, water?, waterKey? }`)로 맵의 칸 번호·통행·킷을 건드리지 않고 그릴 때 `activeTileGrafts` 위에 그림만 겹친다. 옛 저장본(`look` 없음)과 사람 편집은 무영향.
- 선택지(`tiledata/beodeul-looks/spec.json`, 새 선택지는 **끝에만** 추가):
  - `surface`: 원래 · `steppe` · `mosswood` · `frontier` · `coast` · `heath` · `brickrow` · `terra` (2026-11-15 부터 어느 겉모습도 자갈 광장 `plaza-cobble`·흙/자갈/널 거리·자갈 흙길을 쓰지 않는다 — 거리는 모두 턱 `kerb`, 시골 흙길은 다진 흙 `road-dirt`). 절벽 둑 풀 색도 바닥 재질을 따라간다(`reliefStyleForGround`).
  - `trees`: 원래 · `birch` · `willow` · `apple` · `maple` (나무 킷 19개).
  - `woods`: 원래 · `wall` · `clumps` · `rows` · `deep` · `groves` · `riverside` · `orchards` · `windbreaks`.
- **고르기·굽기**: `src/project/tilesetLook.ts::chooseTilesetLook(표, 열쇠, taken)` (`gameLooks.ts` localStorage 24게임 퍼뜨려 고르기) → `toolRunner` `settleProjectLook` 이 첫 맵 생성 시 기록. 굽기 `scripts/content/beodeul-looks/bake.py [--check]` → `public/assets/beodeul-looks/chipset.png` · `src/assets/beodeulLooks.json`. **3/4 관문 미통과 — 오너 면제**(`fable-looks-beodeul-2026-11-12`, bundle·shared). 시험 `test/editorToolsSuite2.test.ts` (`tilesetLook`).

### 집 벌 · 광장 구성 `beodeul-houses` (`tex_beodeul_houses` · `src/assets/beodeulHouseSets.json`)

- **벌(`look.houses`)**: 원래(목골·붉은 기와) · `white`(흰 회벽·슬레이트) · `stone`(막돌·초가) · `timber`(검은 널·너와) · `brick`(사암·테라코타 기와). 붉은 기와 가족 45킷(32그림 × 변형 3종, 직각 지붕 계약, 코드 조립 `scripts/content/beodeul-houses/assemble.py` → `bake.py`). **3/4 관문 미통과 — 오너 면제**(`fable-houses-beodeul-2026-11-13`, bundle·shared).
- **갈아 끼우기 & 역매핑**: `houseSetKit.ts`·`kitLook.ts` 가 찍기 시점에 원본과 같은 크기·통행·문 부품의 이식 칸(`withKitSite` 해시 변형 0~2)으로 교체한다. 칸 번호로 집을 읽는 도구(`dressBeodeulGround`·`harmonizeBeodeulDaylight`·`look_at_houses`·`buildingEntrances`·`placeMarks`·`mapDoorKinds`·`sunlight`·`detectPlacedMapObjects`)는 `houseSetBaseTiles`/`kitBaseTile` 로 원본 칸을 되짚는다. `apply_beodeul_door_animation` 은 벌 집 문을 `house-set-door` 로 거절한다.
- **광장 구성(`look.plaza`, 강가·포구만)**: 원래 · `round`(분수) · `market`(원주·좌판 줄) · `green`(큰 나무 쉼터) · `statue`(석상). 시험 `test/houseSets.test.ts` · `test/editorToolsSuite2.test.ts` (`tilesetLook`).

### 숲 구성 · 풀밭 얼룩 · 풀 결 `beodeul-stands` (`tex_beodeul_stands` · `src/assets/beodeulStands.json`)

- **숲 구성 `stand` 20종 · 풀밭 얼룩 `meadow` 6종**: `src/assets/tilesetStands.ts`, 굽기 `scripts/content/beodeul-looks/bake_stands.py [--check]`. 수종 12+덤불 6+2차 4+원래 활엽수(5차에서 원래 19킷 화풍 24색 기준으로 97장+한 칸 띠 6장 전면 재작화, **3/4 관문 미통과 — 오너 면제** `fable-forest-beodeul-2026-11-13`, bundle·shared).
- **바닥 덧그림 (`editor/tools/beodeulGroundCover.ts::layBeodeulGroundCover`)**: 2층 ★ 덧그림(1층·통행 불변). `dressBeodeulGround` 와 v2 던전 적/상자 배치(`standGroundCoverTile`)는 덧그림을 빈 칸으로 읽으며, 깊은 숲 던전(`dungeonTools.ts`)은 배치 마감(`FloorOpts.finish`)에서 `raiseBeodeulCrowns` 와 `layBeodeulGroundCover` 를 호출한다.
- **숲 맵 도장 제거**: `withLookPictures`(`stand.cover` 덮개 값 반영), `raiseBeodeulCrowns`(4층 수관 머리 덮기, 남쪽 2칸 숲만), `plantFrontTrees`(끝 줄 앞줄 나무 3/4층), 개체 변형 35장(`standVariantKit`, 발자국 통행 보존 `variant_cells`), `stand.small` 6그림 띠, `stand.shade` 그늘 합본, 숲 끝 2×2 덜어내기.
- **풀 결 `look.grain`** (`editor/tools/beodeulGrassGrain.ts`, 섞음 `tufted`/`flowery`/`drift`/`stony`): 2층 덧그림으로 737 풀밭에 우거진 풀·옅은 결·풀 무늬를 띠/무리로 배치(`layBeodeulGrassGrainForLook`, 도구 `lay_beodeul_grass`). 바닥 변경 시 `compactTouchedMapLayers`/`setTileSafe`/`applyRuntimeMapOverrides` 가 결을 함께 정리한다. 시험 `test/beodeulGrassGrain.test.ts`.

## 바닥은 정착지의 급을 따른다 · 광장 놓기 규칙 · 막힌 길 정리 (`beodeulSettlementRank.ts`)

- **급 판정 (`beodeulSettlementRank.ts::settlementRank`, 풀밭 테마 강가·포구만)**: 성벽 있거나 광장 청함 → **읍**(길 포석 + 네모 광장 `beodeulTownCore.ts` 연석 테·안뜰 판석·화단, 성벽 안 밭 금지, 조각난 광장은 테/안 미분리 `squareInnerWhole`) · 흩어진 농가 또는 집 ≤3 → **작은 마을** · 그 밖 → **마을**(시골·마을은 `beodeulCommons.ts` `planCommons` 굽이치는 다진 흙길 + 흙 마당 + `beodeulEarthDressing.ts` 가장자리 띠, 맵 끝 2줄 새 흙 금지, 조수 `askedPlots` 보존, 넓은 흙 속 `standableYard` 서기 허용).
- **포구 돌 둑 (`beodeulQuay.ts::planQuay` / `layQuay`)**: 남쪽 바다 코드 지형 포구에서 잔교·모이는 곳·문 앞 후보 중 잔교가 설 수 있는 가장 긴 남향 물가(≥7칸)를 3줄 판석 둑으로 깐다(물은 메우기만, 파지 않음).
- **빈 땅 밭 (`beodeulLandUse.ts::planLandPlots`)**: 시골 자동 배치 마을의 빈 20×15 창을 최대 6번 울타리 밭으로 채운다.
- **광장 놓기 규칙 (`editor/tools/beodeulSquareGuard.ts`)**: `town-square` 로케이션이 있는 읍 광장에서 물 기물·기념물(`water`/`monument`/`fountain`/`well`/`statue`/`obelisk`)은 광장당 1개만, 소품은 안쪽 가장자리 줄만, 겹침 금지(`onOverlap:"nearest"` 둘레 9칸 이동). 시험 `test/beodeulPfx24.test.ts` (`beodeulObjectSets`).
- **출구 없는 가장자리 길 정리 (`ai/v2/place/roadStubs.ts`)**: 끝맺음 `dead-end-roads` 가 이동 출구 없는 4칸 이하 가장자리 길 토막을 시작·이벤트·집·갈림목 앞까지 걷어 맨 바닥으로 복원하며, 바깥 맵 사람은 맵 끝 칸에 세우지 않는다(`where.ts`). 시험 `test/houseSets.test.ts` · `test/editorToolsSuite2.test.ts` (`beodeulTerrainCliffHabit`).

## 마당 먼저, 집은 그 테두리 (`beodeulYardLayout.ts`)

- **순서 (`layYardVillage`)**: 코드 지형 자동 배치(조수 직접 배치·띠 지형·성벽·폴른 스타 고정 마을 제외)에서 ① 모이는 곳 근처 한 단 마른 마당 네모(7~11 × 5~8) + 날개 후보 탐색 ② 여관·집(≤3)을 마당 북쪽 줄에 번갈아 배치(문 앞이 마당 줄에 닿음) ③ 남는 집은 앞마당 무리·가까운 자리·고리 순 배치 ④ 일터는 바깥, 우물은 마당 삼분 자리 ⑤ 후보 중 길·계단이 깨지지 않고 마당 접면 집이 가장 많은 안을 채택(`codePlan.layout.yard` → `planCommons`).
- **숲 먼저 · 남은 땅 · 굴 자리 · 떨어진 터 (`yard.woodsFirst` · `yard.apart`)**:
  - 밭은 마을 몸(건물·마당 6칸 안)에 먼저, 숲 몫 13×7 창 2곳(`yard.woods`)을 비워 두었다가 수관 배치 후 남은 평평한 네모를 `scanField` 로 훑어 밭(`data.lateFields`)을 보충하고, 볼 것 없는 20×15 창에는 숲 덩이/텃밭을 둔다(`data.emptyScreens`).
  - 바닥 일관성을 위해 `keyedLast` 로 게임 열쇠 기물은 숲·밭 뒤에 놓으며, 8×6 «한 귀퉁이» 창 1곳(`keepCorner`)과 길 곁 3×4 굴 입구 자리 2곳(`NOOK`, `data.gateNooks`)을 예약한다.
  - 강 건너나 다른 단에 예전 배치가 두던 건물 중 1채(강 건너·일터 우선)는 `yard.apart` 로 남겨 다리·단 다양성을 유지한다.
- **문 도달 보장 (`doorPockets` · `noFront`)**: 기물 배치 후 못 닿은 문 주머니(`doorPockets`)가 남으면 `authorBeodeulTown` 이 그 칸을 `noFront` 로 넘겨 최대 8회까지 같은 크기로 재시공한다. 조수 빌더는 `reached:false` 문을 제외한다.
- 시험: `test/editorToolsSuite2.test.ts` (`beodeulYardLayout` · `tilesetLook`) · `test/projectDefaultsSuite3.test.ts` (`beodeulVillageSites`) · `test/beodeulDoorsReach.test.ts`. 탐침 `scripts/qa/village-yard-measure.mts` · `scripts/qa/village-door-reach.mts`.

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
- 다시 굽기: `types_src.py` → `code_parts.py` → `assemble.py` → `bake.py`. 낱말 탐침 `bun scripts/content/beodeul-ref-buildings/words.mts`(옛 킷의 이름 조각·태그 3,972개 가운데 첫째가 바뀐 낱말 0). 시험 `test/beodeulCity.test.ts` (`beodeulRefBuildings`).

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

## 자연·세계관 지형 27종(8~12프레임 수역) & 생동·천년여정·괴물사냥꾼 기물 80종 확장 (`beodeul-ogv2-v3` + `beodeul-ogv2-v4`, 2026-11-30)

**왜:** 야외 팔레트와 `fill_region`/`stamp_object` 에서 물·풀·땅의 다양성을 대폭 높이고, 4프레임을 넘어 **8~12프레임(`8fps`)** 으로 살아 움직이는 수역·불빛·보석·수정·바람 식생·기믹은 물론, 버들항 칩셋 하나만으로 **『천년 마법사 여정』** 이나 **『괴물 사냥꾼 연대기』** 풍 2D RPG 세계관을 구현할 수 있도록 지형과 기물을 전면 확충했다.

- **생성·합성·굽기 (`scripts/content/ogv2-beodeul-v3/` · `scripts/content/ogv2-beodeul-v4/`):** `fable-city.json` 잠금 팔레트(`pv=0`, `av=0`, `#000000=0px`)로 시트 총 크기(`61,824`칸 · `7728px`)와 기존 `tileGrafts` 번호 이동 없이 두 예약 구간 `56,704..59,741`(3,038칸) 및 `38,272..44,471`(6,200칸)에 구웠다.
  - **Pack A · 8~12프레임 수역 & 특수 액체 10종 (`fps: 8`, 4×4 속칸 + 47-블롭):** `beodeul_water_clear_brook`(맑은 여울, 8f) · `beodeul_water_deep_sea`(깊은 바다, 8f) · `beodeul_water_jade_pond`(비취 연못, 8f) · `beodeul_water_marsh_bog`(늪지 물, 8f) · `beodeul_water_surf_foam`(해안 파도, 8f) · `beodeul_water_mountain_rapid`(계곡 급류, 8f) · `beodeul_water_hot_spring`(노천 온천, 12f) · `beodeul_water_starlight_mana`(별빛 샘물, 12f) · `beodeul_liquid_poison_mire`(독성 늪물, 8f) · `beodeul_liquid_molten_lava`(용암 불길, 8f). 야외 물 6종은 `beodeul_canal_lake_47`·`beodeul_lakeshore_*` 와 `connectTileIds` 를 공유한다.
  - **자연·천년여정·괴물사냥꾼 풀밭 7종 & 땅 10종 (4×4 속칸 + 47-블롭):** 풀 7종(`beodeul_grass_blue_moonflower` 푸른 달맞이꽃밭 · `beodeul_grass_white_flower` 하얀 꽃밭 · `beodeul_grass_clover` · `beodeul_grass_tall` · `beodeul_grass_moss` · `beodeul_grass_dry` · `beodeul_grass_heath`) + 땅 10종(`beodeul_ground_elven_marble` 엘프 백대리석 · `beodeul_ground_scorched_battle` 불탄 전장땅 · `beodeul_ground_northern_snow` 북부 만년설 · `beodeul_ground_corrupt_miasma` 마족 독기땅 · `beodeul_ground_red_ochre` · `beodeul_ground_wet_mud` · `beodeul_ground_beach_sand` · `beodeul_ground_river_gravel` · `beodeul_ground_forest_humus` · `beodeul_ground_limestone`).
  - **Pack B ~ H · 생동 & 세계관 구조 킷 80종 (`bd-v4-*`, 8~12프레임 @ 8fps 스트립 610줄 + 정적 랜드마크):**
    - Pack B 불빛·화로·연기 12종(철제·청옥 벽횃불, 야외 횃불기둥, 청동 화로, 엘프 성화대, 모닥불+무쇠솥, 대형 화톳불, 대장간 화덕, 흔들리는 거리등, 제단 촛불, 연금술 가마솥, 연기 기둥)
    - Pack C 보석·광맥·수정 12종(자수정·창수정·홍수정·에메랄드 군락, 부유 마석 오벨리스크, 금·사파이어·루비 광맥, 보물더미, **미믹 보물상자**, 마력보주 단상, 봉인 룬석)
    - Pack D 바람 자연·생물 12종(흔들리는 푸른 달맞이꽃·하얀꽃·삼색 들꽃, 황금약초 약초, 갈대, 수련과 파문, 발광 포자버섯, 푸른 마력나비, 반딧불이, 흩날리는 꽃잎, 물고기 그림자, 마족 소멸 입자)
    - Pack E & F 동력·마법·기믹 14종(원형 대분수, 사자 벽천, 붉은·푸른 군기 깃대, 나무 물레방아, 까딱이는 나룻배, 흔들리는 주점 간판, **소용돌이 차원 포털**, **금빛 고대 마법진**, **육각 방어 결계**, **망령표식 자색 결계진**, 바닥 가시함정, 화염 분사 기믹, 번개 마력 기둥)
    - Pack G 『천년 마법사 여정』 성소·여정 15종(**용사의 검 청동 동상**, **용사 일행 기념 군상**, 바위 속 성검, **영혼성소 백대리석 관문**, 엘프 유적 원주, 부유 마도서 독서대, 마법지팡이·여행트렁크, 여정 덮개마차, 북부 이정표 비석, 꽃밭 속 옛 묘비, 고대 골렘 잔해, 암룡 뿔·용골 화석, 부서진 마차, 노천 디저트·홍차 원탁, 운철 영조 봉인 새장·운석 제단)
    - Pack H 『괴물 사냥꾼 연대기』 다크판타지·사냥 15종(**힘의 원천 비석**, 의뢰서 마을 공고판, 사냥꾼 연금술 야영지, 강철검·은검 거치대, **고목정령 사슴해골 토템**, 늪마녀 주술 우상, 괴물 둥지굴, 전장 검·방패 무덤, 뾰족 말뚝 방책, 화형 장작기둥, 길가 돌감실, 수중망령 해골 말뚝, 약초 건조대, 전술카드 카드판 주점 탁자, **북해 용머리 방패 롱쉽**)
- **배선·검증:** `beodeulCity.ts`(`BEODEUL_V3_TERRAIN_AUTOTILE_IDS` · `BEODEUL_V3_TERRAIN_GROUP_IDS` · `BEODEUL_V4_KIT_PREFIX` → 기존 사본에도 자동 이관), `kitPlacementRules.ts`(물 위·물레방아 규칙), `tilePaletteCatalog.ts`·`wfc/props.ts`, 회귀 시험 `test/beodeulCity.test.ts` (`beodeulV3Terrains`).
- **3/4 관문:** **3/4 관문 미통과 — 오너 면제**(`owner-ogv2-beodeul-v3-terrains-2026-11-30`, `owner-ogv2-beodeul-v4-world-2026-11-30`, 출구 `bundle, shared`).

## 『변경 용병과 잿빛 마녀』·『천년여정』·『괴물사냥꾼』 출입 건물·수목·다리·유적담장·개척길드 50종 추가 확장 (`beodeul-ogv2-v5`, 2026-12-01)

**왜:** 80종 소품(`bd-v4-*`)에 더해 실제 마을·은신처·길드·숲·다리·유적 구획을 타일셋 단독으로 완결하고, **『변경 용병과 잿빛 마녀』(잿빛마녀 & 백전용병 · 미지의 이대륙 개척길드 · 대지 마술 · 마수 해체 · 마석 거래)** 세계관까지 포괄하도록 `object-gen-v2` Carbon Medium 1-Pass 병렬 파이프라인(10개 워커)으로 중대형 구조물 50종(`bd-v5-*`)을 추가했다.

- **생성·굽기 (`scripts/content/ogv2-beodeul-v5/`):** `fable-city.json` 잠금 팔레트(`pv=0`, `av=0`, `#000000=0px`) 검증 및 스토어 팩(`tiledata/beodeul-ogv2-v5/dist-pack`)·원장(`ledger.json`) 등재 후, 기존 시트(`61,824`칸) 내 빈 투명 구간(`44,792..46,463` 및 `36,188..38,271`)에 번호 이동 없이 구웠다.
  - **Pack I · 세계관 출입 가능 건물 & 검문 관문 6종:** 숲속 마녀 은신 아틀리에(`bd-v5-bld-witch-atelier` 5×5, `parts.entrance`), 변방 용병·모험가 길드회관(`bd-v5-bld-mercenary-guild` 6×5), 국경 반목조 여관·주점(`bd-v5-bld-frontier-inn` 6×5), 마법사 서고·성소 원탑(`bd-v5-bld-mage-sanctum-tower` 4×6, 12f), 허물어진 고대 요새 망루(`bd-v5-bld-ruined-keep-watch` 5×5), 국경·마녀추격대 통행 검문소(`bd-v5-bld-checkpoint-gate` 5×4).
  - **Pack J · 생태계 수목·마수 동굴·보행 다리·계단 10종:** 북부 설원 대왕전나무, 천년여정 황금 단풍 자작나무(8f 낙엽), 안개늪지 늪지 수양고목(8f 도깨비불), 미지의 이대륙 발광 마력고목(12f), 전장 까마귀 고사목(8f), 마수 소굴 절벽 동굴입구(`parts.entrance`, 8f), 협곡 자연 바위아치문, 고대 석조 아치교(동서 `BRIDGE`), 통나무·밧줄 출렁다리(남북 `BRIDGE`), 고대 성소 넓은 돌계단.
  - **Pack K · 『변경 용병과 잿빛 마녀』 시그니처 기물 12종:** 잿빛마녀 대지마술 거대 석창 크레이터(12f), 대지마술 융기 암석방벽, 토벌된 이대륙 거대마수 사체(8f), 마수 소재 해체·갈무리 작업대, 마석(魔石) 천칭 감정·환전대(12f), 백전용병 용병 쌍인검·회전숫돌 야영석(8f), 회색마녀 마술연구대·고깔걸이(12f), 마녀 수배령 경고석주(8f), 용병단 대형 야전천막(8f), 이대륙 항구 목조 하역크레인(8f), 길드 의뢰접수 카운터(8f), 이대륙 고대 마술문명 비석(12f).
  - **Pack L · 조립식 유적 담장·개척 목책·호위 마차·잔교 10종:** 이끼 백대리석 유적 가로·세로·무너진 통로 담장, 개척지 통나무 목책 가로·세로·망루 초소(8f), 고딕 연철 창살 울타리, 엘프 백석 난간, 용병 호위 행상마차(8f), 목조 선착 잔교.
  - **Pack M · 천년여정·괴물사냥꾼 심화 밀도 기물 12종:** 봉인 석화 고대마족 흉상(12f), 은빛 거울연꽃 은빛 수반성소(12f), 미궁 최심부 황금보물상자 단상(12f), 유적 석조 마도서 서가(8f), 여물통과 매어둔 여행마/여행군마(8f), 산장 장작더미·도끼터, 괴수 전리품 수레(8f), 연금 약초 재배화단(8f), 드워프 모루·담금질통(8f), 모험가 야외 연회탁자(8f), 변경 용병 무기노점(8f), 마도구·마석 행상노점(12f).
- **배선·3/4 관문:** `beodeulCity.ts`(`BEODEUL_V5_KIT_PREFIX = "bd-v5-"`), `kitPlacementRules.ts`(`BRIDGE`·잔교 물가 규칙). **3/4 관문 미통과 — 오너 면제**(`owner-ogv2-beodeul-v5-worlds-2026-12-01`, 출구 `bundle, shared`).

## 천년 여정 서사시 전 장(1~8장) 완결 60종 확장 및 고유명사 무결 정화 (`beodeul-ogv2-v6`, 2026-12-01)

**왜:** 외부 작품 고유명사에 의존하지 않는 순수 오리지널 판타지 어휘 체계를 확립하면서, 마왕 토벌 직후의 반세기 유성우 개막부터 북단 영혼 해후 정자에 이르는 전 8장 서사를 버들항 타일셋 단독으로 처음부터 끝까지 구현하도록 `object-gen-v2` Carbon Medium 1-Pass 10개 병렬 워커로 60종(`bd-v6-*`, 누적 190종 신규 월드 킷)을 추가 제작했다.

- **생성·굽기 (`scripts/content/ogv2-beodeul-v6/`):** `fable-city.json` 잠금 팔레트(`pv=0`, `av=0`, `#000000=0px`) 검증 및 스토어 팩(`tiledata/beodeul-ogv2-v6/dist-pack`)·원장(`ledger.json`) 등재 후, 기존 시트(`61,824`칸) 내 독립 빈 투명 구간(`36,188..38,271` 및 `60,412..60,799`)에 구웠다.
  - **제1~2장 개막·유산·수련 (14종):** 반세기 유성우 관측 언덕(12f), 왕도 개선 꽃아치, 무너진 마왕성 흑요석 옥좌(12f), 왕궁 만찬 단상, 세월의 해시계, 노사제 숲속 오두막(`parts.entrance`), 해돋이 종각, 해변 난파선 잔해, 마력탄에 두동강 난 수련바위(12f), 도끼자국 적암절벽, 홍련룡 둥지 보물산(12f), 스승의 순백 꽃나무 묘소(12f), 환영 안개수면석, 숲마을 씨앗창고.
  - **제3~4장 북부성채·설산산장·성검 (13종):** 북부 백작 연회장 저택(`parts.entrance`), 영혼 판정 흑금천칭(12f), 마력실 무두 중갑기사단(8f), 성채 지하감옥 철창, 진홍 결정창 격돌 흔적, 검은 사절단 외교마차, 혹한 설산 통나무 대피산장(`parts.entrance`), 천광 성검 동굴제단(12f), 설산 빙벽폭포(12f), 거울연꽃 은반지 단상(12f), 겨울전골 식탁, 네 동료 통나무 야영석, 눈묻힌 가도이정표.
  - **제5장 대륙 마법협회 & 1~3차 1급 시험 (12종):** 대륙 마법협회 본부 천구돔회관(`parts.entrance`, 12f), 1차시험 대결계 주춧돌·균열파편(12f), 운철영조가 내려앉는 숲샘(12f), 부러진 지팡이 수리공방, 민간 생활마도서 행상수레, 1급 비전전수 황금단상, 2차시험 영락왕의 미궁입구(`parts.entrance`), 수경악마 복제 거울코어(12f), 탈출골렘 유리병 선반, 미궁 수호가고일, 결전 중력붕괴 미궁벽, 3차시험 신화 대마법사 꽃정원 심사석(12f).
  - **제6~7장 순금 화석화 황금도시 & 여신의 비석 (11종):** 순금 화석화 귀족저택(`parts.entrance`, 12f), 순금 호위기사·영주상(12f), 순금 가로수(12f), 물줄기째 순금 정지한 분수대(12f), 황금봉인 결계첨탑, 백년기억 금팔찌 단상, 영주관 홍차 발코니석, 고대 여신의 시간회귀 거대석비(12f), 환영의 순백 예식제단(12f), 고대문자 탁본 조사천막, 천년숲 이끼 통나무다리(`BRIDGE`), 흑자색 광물가시.
  - **제8장 북부제국 수도 & 대륙 끝 영혼성소 피날레 (9종):** 북부제국 흑백대리석 무도회관(`parts.entrance`, 12f), 제도 마석아크 가로등(12f), 그림자 특무대 암호은닉처, 제도 마력탐지 보안아치(12f), 제도 광장 은화수반, 북부고원 빙설성벽, **영혼해후 백옥 원형정자(`4×4`, 12f)**, **영원한 창공·순백 꽃언덕(`3×3`, 12f)**, **별빛 백옥 은하다리(`BRIDGE`, 12f)**.
- **배선·3/4 관문:** `beodeulCity.ts`(`BEODEUL_V6_KIT_PREFIX = "bd-v6-"`), `kitPlacementRules.ts`(`BRIDGE`). **3/4 관문 미통과 — 오너 면제**(`owner-ogv2-beodeul-v6-journey-2026-12-01`, 출구 `bundle, shared`).

## 타일 모듈형 판타지 건물 조립기(60채) & 6대 판타지 서브장르 확장 (`beodeul-ogv2-v7` + `beodeul_fantasy`, 2026-12-01)

**왜:** 단일 덩어리 고정 건물만으로는 소형 민가·상점(`4×5`)부터 ㄱ·ㅜ·ㄷ자 중정 아카데미·길드·대성당·요새(`16×10`)까지 자유 치수로 건물을 지을 수 없었고, **6대 판타지 서브장르**(천년 마법사 여정 · 다크 괴물사냥꾼 교단 · 변경 마녀와 용병 · 생태 미궁 조리 · 깃펜 마법공방 · 수직 대공동과 단죄 다크성채) 전반의 지형·실내·야외/던전 기물을 완결할 필요가 있었다.

- **생성·조립·굽기 (`scripts/content/ogv2-beodeul-v7/` · `src/project/beodeulModularHouseKit.ts`):** `fable-city.json` 잠금 팔레트(`pv=0, av=0, #000000=0px`, Carbon Medium 7기 + Neon 조립 엔진 1기 + Codex 전투 배경 2기)로 제작하고 2장 시트 분할 구조로 구웠다:
  1. **`beodeul-city-chipset.png` (`2048 × 8192`px = 정확히 WebGL `8,192px` 상한 `65,536`칸, 실사용 추가 `3,824`칸):**
     - **지형 14종 & 8프레임 액체/수역 4종 (`2,852`칸, `BEODEUL_V7_TERRAIN_AUTOTILE_IDS`):** 별자리 백석 광장 · 마도서고 체커 대리석 · 발광 균사체 숲바닥 · 고대 미궁 이끼석판 · 식충 덩굴 수풀바닥 · 대공동 현무암 암반 · 심연 영원향 꽃융단 · 변경 전장 참호 진흙 · 단죄 성채 잿빛벽돌 · 안개 황야 보라억새 · 태고 기계유적 동판 · 황금향 금빛 포석길 · 북방 빙하 자갈설원 · 심연 흑요석 제단바닥 + 미궁 지하 수로물(8f) · 산성 소화 점액(8f) · 은빛 달빛 거울호수(8f) · 붉은 일식 심연수(8f, `tileMeta.tags: ["water"]`).
     - **타일 모듈형 건물 파츠 64종 (`632`칸, `src/assets/beodeulModularHouseParts.json`) & 조립 건물 60종 (`bd-v7-mod-01..60`):** 벽체 10재질(`4×3`/`4×2`), 층간 띠·아케이드·성가퀴 6종, 지붕 10재질(`6×3`: 비탈 + `3×2` 정면 박공 + `3×1` 골이음·남북 용마루), 천문돔·첨탑·원뿔포탑·8f 종루 6종, 창문·쇼윈도·출입문·굴뚝·수차·풍차·간판 스탬프 32종을 `assembleBeodeulModularHouse` 로 조립해 추가 슬롯 소모 0칸으로 소형 20채 · 중형 20채 · 대형/랜드마크 20채(`L_left`/`L_right`/`T_center`/`U_court`/`dome_palace` 포함)를 출하했다.
     - **실내 멀티프레임 가구·장치 24종 (`340`칸, `bd-v7-in-*`):** 마법공방 원형 제도탁자(8f) · 이동식 사다리 고서적 책장 · 벽난로 솥단지와 안락의자(8f) · 변이 연금 수술대(8f) · 대장간 양손 풀무 화덕(8f) · 지하 감옥 고문기구 · 미궁 만찬 긴 원목 식탁(8f) · 스테인드글라스 채광 제단 등 24종 + 실내 레이아웃 명세 12종(`modular_recipes_v7.json`).
  2. **동반 번들 시트 `public/assets/beodeul-fantasy/chipset.png` (`tex_beodeul_fantasy`, `2048 × 368`px = `23`행 × `128`열 `2,944`칸 중 `2,733`칸 사용):**
     - **6대 세계관 멀티프레임 기물 66종 (`bd-v7-kit-*`, `src/project/defaults/beodeulFantasy.ts`):** 깃펜 마법진 야외 제도대(12f) · 대형 황동 천구의(12f) · 마도 비행정 계류 첨탑(8f) · 변이 영약 실험대(12f) · 공성 발리스타/투석기(8f) · 미궁 무쇠가마솥 화덕(12f) · 특식만찬 상차림(8f) · 움직이는 갑옷 벽감(8f) · 보물벌레 금화상자(12f) · 절벽 승강 곤돌라(12f) · 심연 청록 발광거목(12f) · 대검의 추모언덕(12f) · 쇠사슬현수교/백골아치교(`BRIDGE`) 등 66종을 `ensureBeodeulFantasy(ts)` 로 `beodeul_city` 에 `128`열 행 정렬 이식한다.
  3. **전투 배경 원판 24종 (`tiledata/beodeul-ogv2-v7/backdrops_{w09,w10}/`):** Codex 이미지 생성 + `pixelizeBackdrop`(`320×180` → `640×360`, ≤32색 기계 검증 24/24 통과)으로 보관했으며, `battleSceneryStills.json` 정식 등재는 Claude Opus 5.5 블라인드 디코이 검수(`battle-backdrop review`) 쿼터 복구 후 진행한다.
- **배선·3/4 관문:** `beodeulFantasy.ts` · `beodeulCity.ts` · `defaultAssets.ts` · `bundled.ts` · `bundledChipsetGeometry.ts` · `tilePaletteCatalog.ts` · `kitPlacementRules.ts`. **3/4 관문 미통과 — 오너 면제**(`owner-ogv2-beodeul-v7-fantasy-2026-12-01`, 출구 `bundle, shared`).

## Fable-DNA 버들항 절벽 4종·항구 석조 기물 18종·클래식 RPG 2-Layer 가옥 20종 확장 및 `roofs: "classic"` 선택지 (2026-12-12, PR #5933~)

- **배경:** 기존 버들항 가옥·잔디(`737`)와 기본 마을 시드(`DEFAULT_ROOFS`)를 보존한 채 EasyRPG 정통 3/4 픽셀 문법(짙은 단일 암벽 바탕 + 짧은 바위 결 하이라이트, 수평 스캘럽 기와·통나무 단면·박공 굴뚝·다듬돌 연석)의 절벽, 항구·광장 기물, 신규 클래식 집 유형 20종을 확충하고 `author_beodeul_town({ roofs: "classic" })` 옵트인 선택지를 추가했다.
- **버들항 Fable-DNA sheer 절벽 4종:** `sheer-beodeul-{steppe,coast,mosswood,terra}` (`scripts/content/fable-dna/gen_beodeul_*_sheer.py` → `src/project/relief/sheerArt.json` · `styles.ts`, `reliefToolbar.ts` · `sheerKindLines.ts` 연동).
- **항구·석조·수목 선별 기물 18종 (`bd-fable-*`, 묶음 `bd:fable-harbor-and-stonework`):** `scripts/content/fable-dna/gen_beodeul_harbor_pack.py` · `bake_beodeul_harbor_pack.py` 로 2단 석조 분수대(`bd-fable-harbor-fountain`), 단구 돌계단(`bd-fable-terrace-stairs`), 대수양버들·물가 수양버들·항구 참나무 3종, 광장 판석·북쪽 연석·동서/남북 가로길·교차로 5종, 석축 호안벽·목조 잔교·정박 목선·등대 화로탑·하역 크레인·어시장 좌판·계류 화물·청람 바다 수면 8종을 시트 꼬리(`96,512`칸)에 구웠다. 목선(`WATER_ALL`)과 잔교(`bottom on water`)는 `kitPlacementRules.ts` 가 물 위 배치를 강제한다.
- **신규 클래식 RPG 2-Layer 가옥 20종 (`cat73_easyrpg_harbor_houses` + `cat74_easyrpg_village_homes`, `bd-bgen-m100-erpg-*`, 묶음 `bd:classic-rpg-houses`):**
  - `cat73`(항구·읍 10종): 석조 박공 민가·반목조 길드 여관·항무청·통나무 목수집·어부 민가·교차박공 상가주택·부두 선술집·도르래 보세창고·화덕 빵집·통나무 약초방.
  - `cat74`(마을 소형민가·상점·예배당·길드 10종): 4×5 소형 민가 4종(적기와 박공집·청기와 석조집·통나무 산골집·적벽돌 민가), 5~6×5 중형 상점·시설 4종(검과 방패 무구점·물약 잡화상점·화덕 모루 대장간·너와지붕 시골 농가), 8×7 대형 공공 2종(청기와 종탑 예배당·2층 모험가 길드관). `harness/building-gen/building_gen/bake_catalog100.py` 로 `pin_diffs = 0` 조건으로 구웠다.
  - **마을 빌더 옵트인 선택지 (`roofs: "classic"`):** `beodeulVillage.ts` `BEODEUL_ROOF_PALETTES` 에 `"classic"` 을 추가(`DEFAULT_ROOFS` 기본 지붕 팔레트 선택값은 그대로 유지하되, 아래 3계층 야외 기물 풀 확장과 `pickDiverseProp` 난수 소비는 모든 `river`·`coast` 지붕 팔레트에 공통 적용되어 기존 시드의 배치 소품·위치는 달라질 수 있음). `roofs: "classic"` 지정 시 `small`(4×5)·`medium`(5~6×5)·`large`(7~8×7) 전 체급의 주택·앵커·랜드마크와 폴백 일터(`kindWork` 마을 종류 일터는 기존 우선순위 유지)가 클래식 RPG 20종 풀을 우선 사용하며 Fable-DNA 분수대·수양버들·참나무·포구 기물과 어우러진다. 기존 프로젝트 자동 이관은 `beodeulCity.ts`(`BEODEUL_FABLE_KIT_PREFIX`, `BEODEUL_MODULAR_GROUP_IDS`), 실내 방 매핑은 `beodeulKitUse.ts` 가 담당한다.
- **3/4 관문:** **3/4 관문 미통과 — 오너 면제**(`owner-fable-dna-beodeul-sheer-2026-12-11`, `owner-beodeul-fable-dna-harbor-2026-12-11`, `owner-building-gen-catalog100-2026-12-06`, 출구 `bundle, shared`).

## 야외 오브젝트 3계층 Variant 시스템 (`variantScope` · 화풍별 Role Pool · 반경 10칸 중복 억제, 2026-12-12)

- **배경:** 기존 `kitLook.ts` `ai.variantOf` 가 좌표(`site`)를 해시에 넣지 않아 한 맵 안에서는 허수아비·상자·화분이 100% 동일 도트로 복제되었고, 단독 호출 시 `activeKitLook` 미주입으로 변형이 꺼졌으며, 시트에 이미 구워진 `bd-v8-out-*`(70종) 야외 기물이 마을 빌더 풀에 연결되지 않았다.
- **계층 1 · `ai.variantScope?: "game" | "site"` (`src/project/types/base.ts` · `src/project/kitLook.ts` · `scripts/content/beodeul-objects/bake.py`):**
  - `"game"`(기본, 설치물): 우물·벤치·가로등(`bd-v8-out-wrought-gaslight-double`·`stone-bridge-lantern-pillar` 동형 변형 포함)·이정표(`stone-cairn-trail-marker` 포함)·화로·계선주는 마을/게임 단위로 한 양식을 유지한다(`test/kitLook.test.ts` 호환).
  - `"site"`(산재 소품 12가족·40킷): 상자·통·채소수레·빨래대·짚가리·장작더미·화분·꽃상자·화단·허수아비(`bd-v8-out-scarecrow-wizard-hat` 동형 변형 포함)·입간판·짐더미는 `look|key|groupKey|mapId|x|y` 로 찍는 좌표마다 다른 변형 도트를 고른다.
- **계층 2 & 3 · 화풍별 Role Pool + 반경 10칸 거리 중복 억제 (`src/editor/tools/beodeulVillage.ts`):**
  - `bd-v8-out-*` 마을용 선별 기물(6색 차양 노점·꽃수레·연금손수레·돌벤치·제라늄 긴화분·처마 장작더미·밀짚 벌통·약초밭·어물전·부두 캡스턴 등, 공성 병기·던전 유물 원천 제외)과 `bd-obj-*`·`bd-fable-*` 를 지붕 화풍(`civic` vs `rustic` vs `coast`) 및 농장 가장자리(`DIVERSE_FIELD_EDGE` 12종)에 편입했다.
  - `pickDiverseProp`(`rand + uses×2.2 + near10×5.0`)이 이미 놓인 횟수와 반경 10칸 이내 동일 기물에 페널티를 부여해 한 광장·한 농장에 같은 기물이 연달아 서지 않게 하며, 비기록 소품 도장(`!s.record`)은 `activeKitLook` 이 없을 때도 `town|mapId|seed` 폴백 키(`withoutHouseSet`)로 변형이 상시 작동한다.
