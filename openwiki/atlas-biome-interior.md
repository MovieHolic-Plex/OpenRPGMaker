# 생성 칩셋 공용 실내 — atlas_biome_interior = 손 도트 실내 v5 (2026-09-29)

사용자 결정(2026-09-29): 「기존 실내칩들 전부 공격적으로 폐기하고 interior-v5 만 반영, 조수들은 이 실내 칩들만 깔 수 있게」.
그래서 `atlas_biome_interior`(family `oprn-atlas`)는 **손 도트 실내 v5 전용 시트**다. 같은 날 오전의 옛 Tibo 실내 정의는 폐기했다.
스킬 원본: `assistant-skills/interior-room-authoring/SKILL.md`(공통 원칙 → 코딩 에이전트 → 편집기 조수).

## 원본과 칸

원본 손 도트: `tiledata/hand-interior/v5`(Python — `kit4.OBJ` 가구 381종, `room2.render` 구조, `rooms4.B` 건물 25동 26맵, `meta5.py` 메타·아틀라스).
`python3 scripts/content/hand-interior/build_tileset.py` 가 그 모듈을 그대로 불러 칸으로 자른다.

시트 `public/assets/atlas-interior/interior-chipset.png` — **48칸 폭**(12프레임 띠가 줄을 넘지 않게), 6160칸(고른 후보 반영 후, 2026-10-01).

| 블록 | 칸 | 규칙 |
|---|---|---|
| 빈 칸·공허 | 0·1 | 공허 = 벽 속·건물 밖(막힘) |
| 천장 | 기본+7종 × 32 | 비트 1 남쪽 안 · 2 북쪽 안 · 4 서쪽 안 · 8 동쪽 안 · 16 북쪽 공허 |
| 바닥 | 27종 × (열×줄×4) | 표면마다 **짜임 주기**(판자·줄눈 간격, 64px 이상 배수)로 접어 열×줄 위치 × 그림자 4(없음·벽면 밑 접촉·서쪽·둘 다). 사양 `floors[id].cols/rows` |
| 벽면 | 19종 × (열×4) | 윗줄/아랫줄 × 열(기둥·지지목 간격의 배수: 벨벳 80·광산 96·리벳 96·룬 240…) × 서쪽 그림자. 사양 `walls[id].cols` |
| 가구 | 527종(v5 381 + 함께 쓰기 변형 5 + 고른 새 기물, 2026-10-02 굽기 4판) | 발밑 칸 = 막힘 x, 솟은 칸·걸이 = ★, 바닥 무늬·계단 = o. 움직이는 칸은 12프레임 `animationStrips`(10fps) |
| 자동 타일 | 탁자 9(dining·work·desk·display·counter·kcounter·sideboard·tea·felt), 줄 11(깔개 6·선로·울타리·창살·제단 난간·증기관), 단 5 | 줄은 안쪽 모서리가 여럿 겹친 조합까지 |
| 탁상 물건 | 119 | 가구 윗면 4층, ★(2026-10-29 전엔 x — 받침 가구가 막는다) |
| 예제 합성 | 352 | 탁상 물건을 윗면 안 위치까지 얹은 가구·창 빛 바닥(예제 맵만) |

증명(build_tileset.py 가 스스로 검사, `tiledata/hand-interior/v5-maps/check.json`): 예제 26맵 전부 **원본 합성(room4.compose, 같은 접은 표면)과 12프레임 픽셀 차 0**,
정의 통행으로 칸마다 판정한 결과가 원본 정답 격자(`# = X . c u S D ,`)와 **불일치 0**, 엔진 `canMove` 도달 칸 수 = 검사기 도달 칸 수(테스트).
접지 않은 원본(v5 페이지 그림)과 같은 화소 비율은 `sameAsUnfoldedOriginal`(69~98%) — 다른 것은 해시 잡음 무늬(돌 얼룩·결)뿐이고 가구·벽 기둥·줄눈은 같은 자리다.
짜임 주기는 해시 잡음 H 를 상수로 바꿔 구조만 남긴 무늬에서 잰 값(`FLOOR_WEAVE`/`WALL_WEAVE`). 처음(64px 고정)에는 벨벳 금색 기둥·광산 지지목이 옮겨져 좁은 문 통로에 기둥 토막이 섰다(적대적 QA).
원본이 깔개를 벽면·천장 위까지 그린 칸(서재·저택 1층)은 밟는 무늬 칸을 올리면 엔진이 그 벽을 걷게 만든다 → 1층 구조 칸에 구워 막힘(라벨 「벽 위 깔개 끝」). 조립기는 벽·천장 위 밟는 무늬를 오류로 막는다.
정의 크기: 새 프로젝트마다 복제되므로 표면 칸에는 긴 설명을 싣지 않는다(규칙은 타일 그룹 설명). 2.4MB — 빈 프로젝트 41.3MB → 44.0MB(복제 +19%).

층(엔진 판정): 1층 구조 · 2층 바닥 무늬(깔개·단·배수 창살·아래로 가는 계단 구멍) · 3·4층 가구 조각(그리는 순서: 걸이 y·16, 무늬 먼저, 나머지 (y+높이)·16). 셋 이상 겹친 칸은 예제에서 합성 칸.
밟는 무늬·계단 칸은 priority lower(o — 캐릭터 밑, 걸을 수 있음) + 잠근 `defaultLayer: upper`(편집기 붓은 위층에 깐다 — 커스텀 칩셋의 붓 홈은 priority 를 따르므로 `userTileLayerOverride` 로 따로 준다).
RM2k3 투명 칸 자동 보정(`applyCustomChipsetMinimalHarness`)에서 이 시트와 배·던전 시트를 뺀다.

## 코드

- 정의 `src/project/defaults/atlasBiomeInterior.ts`(JSON `src/assets/atlasBiomeInteriorTileset.json`, 기하 `atlasBiomeInteriorSheet.json`). `ensureAtlasBiomeInteriorCurrent`:
  옛 정의(칸 수·가로 칸 수·`hand-interior:` 킷이 아님)는 **통째로 교체**하고 그 칩셋 맵은 그대로 둔 채 `atlasBiomeInteriorReplacementWarnings` + 콘솔 경고. 같은 시트의 새 빌드면(통행·층·잠금 요약이 다르면) 번들 소유 필드만 갱신. 저자가 쓴 참고문서 분류는 옮긴다.
- 조립기 `src/editor/handInterior/builder.ts` — room2.render 와 같은 구조 규칙(예제 1층 칸 번호 일치), 가구·탁자·줄·단·탁상 물건, 오류(겹침·바닥 밖(밟는 깔개 포함)·벽 가구 자리·걸이 줄·계단 자리·윗면 없는 탁상 물건) + BFS 경고(닿지 못한 바닥·쓸 수 없는 가구, 앉는 가구는 옆 가구의 사용 칸).
- 탁상 물건이 앉는 줄(`surfaceRowOf`, 2026-10-29): `surfaceRow`·받침대 표가 없으면 그림의 윗면 상자(`surface`)와 `up` 으로 정한다 — 윗면 가운데가 발밑 줄 위로 솟은 줄(카운터 `up 8`, 윗면 y 2~7 → dy −1)이면 발밑 칸에 준 물건을 그 줄로 올린다. 전에는 카운터 앞면 서랍에 돈통·저울·잔이 그려져 「서랍장으로 읽힘」(방 견본 잡화점·빵집·옷가게 major)이었다. 올린 칸은 카운터 뒤 주인 통로라 탁상 물건 칸(119)을 ★ 로 바꿨다(`build_tileset.py` `pass_of goods` 와 시트 JSON 둘 다) — 탁자·책상 위에서는 받침 가구가 여전히 막는다.
- 도구 `src/editor/tools/handInteriorTools.ts`: `list_hand_interior_parts`, `build_hand_interior_room`(error 면 맵을 만들지 않는다, `links` 로 층 이동). 사양 `src/assets/handInteriorSpec.json`.
- 두 도구는 `tileset:"jp_city"` 로 **일본 집 실내**(사양 `src/assets/jpInteriorSpec.json`, 그림은 jp_city 번들)도 짓는다 — 조립기·규칙은 같고 사양만 다르다. `builder.ts` 의 `HAND_INTERIOR_SPECS`. 상세는 `openwiki/jp-city.md` 「일본 집 실내」.
  부품 찾기는 `src/editor/handInterior/parts.ts`(아래 「가구 메모·방 표」).
- **방 짓기 역할표 `TilesetDef.roomKit` (2026-10-07):** 조립기는 칩셋 id 가 아니라 타일셋 정의의 역할표를 읽는다(`roomSpecOf`).
  `{builtin:"atlas_biome_interior"|"jp_city"}` = 편집기가 들고 있는 사양, `{spec}` = 사양 통째(번들 밖 칩셋용). 번들 두 칩셋은 builtin 을 들고 태어나고
  옛 저장본은 `ensureAtlasBiomeInteriorCurrent`·`ensureJpCityTileset` 이 채운다. 그래서 **스토어 사본(id 가 `store_…` 로 바뀐 것)도 그대로 짓는다**.
  역할표 없는 칩셋은 쓸 수 있는 목록과 「방 짓기 탭에서 만들어 달라」는 안내와 함께 거절한다 — `list_hand_interior_parts` 인자 없이 → `roomTilesets`.
- **역할표 만들기 — 타일셋 「방 짓기」 탭 (2026-10-07, UGC):** 자료집 → 타일 → 칩셋 → 「방 짓기」(`tilesetRoomKitPanel.ts`).
  사람이 시트에서 **바닥 무늬(사각형 1~8칸) · 벽면 위 줄 · 벽면 아래 줄(같은 칸 수) · 천장 칸 하나** 를 끌어 고르면 견본 방(네모·ㄱ자)을 바로 지어 보여 주고,
  저장하면 `src/project/roomKit.ts` 가 변형 칸을 만들어 칩셋 끝 뒤 새 줄에 이식한다(`installRoomKit`, 바닥 통과·나머지 막힘, `tileMeta` 「방 짓기 · …」).
  - 변형 칸: 바닥 칸×그림자 4(벽 밑·서쪽, 곱셈 어둡게) + 벽면 칸×서쪽 2(윗줄은 천장 띠 밑 그늘) + 천장 32(방 안 쪽 변에 어두운 선+밝은 선) + 바깥 1.
  - 사양 id 는 고정: 바닥 `floor` · 벽면 `wall` · 천장 `default`. 도구 enum 에도 이 둘을 넣었다. `spec.picks` 에 고른 칸을 남겨 다시 열면 이어 고친다.
  - 벽 줄을 위·아래 따로 고르는 이유: 마법 학교처럼 벽 4줄을 **가로로 이어 둔 시트**가 있다 — 사각형 두 줄만 받으면 고를 수 없다.
  - 변형 시트 에셋 id = `roomkit_<칸 크기>_<해시>`(스토어 사본은 `store_<slug>__` 앞붙음). `bundledChipsetGeometry` 가 이 id 로 칸 크기·줄 16칸을 안다 —
    업로드 이식 원본은 기본이 16px·30칸이라 32·48px 칩셋 변형 칸이 깨진다. AI 생성이 아니므로 `generatedBy` 를 달지 않는다.
  - 다시 저장하면 새 칸을 덧붙이고 사양만 바꾼다(이미 지은 맵은 옛 칸 그대로). 번들 역할표(builtin) 칩셋은 탭이 「이미 있음」만 보인다.
  - **직접 올린 칩셋(image.type uploaded)만** 만든다. 번들 칩셋에 칸을 덧붙이면 `count > 번들 count` 가 되어 번들 갱신(ensure…)이 멈춘다 — 번들은 굽기 스크립트로 넣는다(아래 마법 학교).
  - **RPG Maker A2(16×12칸)·A4(16×15칸) 시트**를 칸 수로 알아보고(`rpgMakerAutotileSheet`) 블록을 한 번 누르면 이음매 없는 가운데를 뗀다(`rpgMakerBlockPicks`):
    윗면 블록(2×3) = 아래 2×2 칸의 가운데 쿼터 창 → 바닥·천장, A4 벽 블록(2×2) = 반 칸 오른쪽 창의 위·아래 줄 → 벽면 두 줄. 고른 칸은 칸 번호 대신 픽셀 창 `{px,py}` 로 남는다.
    칸을 그대로 고르면 오토타일 테두리가 칸마다 남아 바닥·벽에 격자가 생긴다(2026-10-08 합성 A4 시트로 비교).
  - **AI 초안**: 열·줄 번호를 단 시트(`labeledSheet`)를 `requestTilesetMapping` 으로 보내 `{floor,wallTop,wallBottom,ceiling,reason}` 을 받는다(`roomKitDraftPrompt`·`parseRoomKitDraft` — 코드 울타리·뒷말이 붙어도 첫 JSON 객체를 찾는다).
    오토타일 시트면 AI 가 짚은 칸의 블록 가운데로 바꾼다. 초안은 저장하지 않는다 — 사람이 견본 방을 보고 고친 뒤 저장.
- **가구 = 칩셋 조립 부품 (`kitHandObjects`, 2026-10-08):** 역할표에 가구 표(objects)가 없으면 칩셋의 section 조립 부품을 가구로 쓴다(공방 부품은 따로).
  역할 wall·terrain·fence·roof·building·water 는 뺀다. 발밑 줄 = 네 방향 다 막힌 칸이 처음 나오는 줄부터 아래 끝, 놓는 곳 설명에 「벽에 붙·벽 앞·north-wall」 = 벽 가구, 「벽에 건·걸이」 = 걸이, 막힌 칸이 없고 위층 칸도 없으면 밟는 무늬.
  업로드 칩셋은 자료집 → 오브젝트에서 부품을 등록하면 늘어난다.
- **마법 학교 번들 역할표 (2026-10-08):** `scripts/content/wizarding/roomkit_wz.py` 를 `bake_wz.py` 가 부른다 — 바닥(A·B·C 변형을 한 판으로 묶고 rowShift) 13 · 벽 세트 북벽 아래 두 줄 8 · 어두운 천장 32 + 바깥.
  변형 색은 마법 학교 팔레트 최근접으로 붙인다. 번호는 pins `roomkit/…` 키(기존 칸·예제 불변, 2508 → 2669칸). 사양 `src/assets/wizardingRoomSpec.json`, `roomKit {builtin:"wizarding_world"}`.
  가구는 조립 부품 320종(벽난로 = 벽 가구, 침대 = 바닥 가구). `build_wizarding_space` 는 그대로 네모 공간 생성기다 — 모양 있는 방은 `build_hand_interior_room({tileset:"wizarding_world"})`.
  - 확인(2026-10-07): 역할표 없던 마법 학교 칩셋에 성채 포석·석벽·어두운 천장을 골라 저장 → `__oprnEditorTool("build_hand_interior_room")` ㄱ자 방이 실제 편집기(Phaser)에서 이식 칸으로 그려짐.
- **바닥 깔기 규칙 `floors[].lay` (2026-10-07):** `"rowShift"` 면 줄마다 무늬를 가로로 밀어 깐다(`floorLayX`, jp `ikit.lay_x` 와 같은 식).
  한 판을 바둑판처럼 반복하면 넓은 빈 바닥에서 밝은 널이 같은 자리에 줄 섰다(일본 마루). 가로로만 이어지는 무늬에만 쓴다.
- **방 구성표·배치 후보·견본 가구 `layout` (2026-10-08):** 건물(방이 둘 이상)은 조수가 평면을 그리지 않는다 — `build_hand_interior_room({layout:{program|rooms:[{kind}]}})`.
  - 왜: 실제 조수(Gemini 3.8 Flash) 시험에서 평면을 모델에게 맡기면 「예제 집 통째로 베끼기」 아니면 「보고 있는 맵 크기(24×18)의 큰 네모 하나 + 흩뿌린 가구」로 끝났다.
    견본을 더 주는 것으로는 안 된다(주면 베낀다). 공간 설계(방 크기·배치)를 도구가 맡고 모델은 방 종류만 고른다.
  - 방 견본 `src/assets/interiorRoomTemplates.json` ← `bun scripts/content/interior-templates/extract.mts`: v5 예제 26맵(`tiledata/hand-interior/v5-maps`, 방 이름표 = `notes6.py LABELS`)과
    일본 실내 예제(`tiledata/jp-city/interior/examples/*.json` 의 rooms 사각형)를 방 단위로 잘라 크기·바닥·벽면·가구(방 안 상대 좌표)를 남긴다(v5 101방·jp 35방). 예제 맵별 방 종류 목록 = 방 구성(program).
  - 배치(`src/editor/handInterior/layout.ts`): 방마다 같은 종류 견본 크기를 목표로, 안쪽 사각형을 칸막이 1칸 빼고 면적 비례로 재귀 분할(slicing) 600회 → 점수(목표 크기 차·길쭉함·원하는 이웃·끝방 통과·트는 쌍 이웃) 순.
    출구 방은 늘 맨 아래. 목표보다 큰 칸은 건물 바깥 변을 깎아(ㄱ·ㄷ자 바깥 모양) 큰 빈 방을 막는다. 문은 출구 방에서 중심 방(복도·거실·가게…)을 먼저 거치는 나무, 현관↔복도·부엌↔거실은 기본으로 튼다(`connect.open`).
    견본은 같은 화풍 묶음에서 고른다(`templateStyle`: town·noble·fantasy — 대장간 침실에 엘프 궁정 침실이 들어오던 것).
  - 가구 자리 고치기(2026-10-09, 「줄이는 과정에서 물건 위치가 개판」): 옛 방식은 방이 견본보다 작으면 덩이를 반쪽 기준으로 dw 만큼 통째로 밀어
    덩이끼리 겹치고 방 밖으로 나갔고, 검사에 걸린 조각만 하나씩 빠져 식탁 없는 의자·반쪽 부엌이 남았다(실측: 줄인 부엌 16점 중 10점 빠짐). 지금은 넷.
    1. **방을 견본보다 작게 만들지 않는다** — 짝수 번 시도는 아래에서 위로 짠다(`buildTree`/`placeTree`: 방 크기 = 견본 크기, 둘씩 묶을 때 너비·높이를 더하고 작은 쪽만 늘림).
       홀수 번은 옛 slicing(크기 제한 `maxWidth`·`maxHeight` 용). 점수는 견본보다 작은 방을 큰 방의 두 배로, 깎인 빈 자리가 많거나 길쭉한(1.7 넘는) 건물도 감점.
    2. **방에 들어가는 견본으로 바꾼다** — `fittingTemplate`: 지금 견본이 안 들어가면 같은 종류·화풍에서 들어가는 가장 큰 견본.
    3. **덩이 자리 후보** — `templateClusters`·`clusterShifts`: 벽에 붙은 덩이는 그 벽에 붙인 채로, 떨어진 덩이는 비율 자리, 안 되면 다른 기준·1~3칸 비키기. 후보 여섯 곳 중 가장 많이 들어간 자리.
    4. **덩이 안은 몸통부터** — 가장 큰 가구를 넣고 넣은 가구에 붙은 것만 이어 넣는다. 의자·걸상(`SEAT`)은 씨앗이 못 되고, 탁상 물건은 받침이 들어간 뒤 받침을 따라 비킨다.
       한 점이 문 앞·다른 가구에 걸리면 그 점만 1~3칸 비켜 본다(벽 가구는 옆으로만).
    - 위·아래로 트는 쌍(부엌↔거실)은 `connect.span:3` 으로 가운데 3칸만 튼다 — 통째로 트면 아래 방이 북쪽 벽면을 잃어 TV보드·책장·에어컨이 빠졌다. 트인 칸막이는 문 앞 칸 예약을 하지 않는다.
    - 출구 방 순서: 현관 → 가게·주점·대청 → 복도(여관이 복도로 들어가 주점을 거치던 것).
    - 실측(같은 요청 13개): 빠진 가구 107 → 14점, 일본 집은 0~1점. 집 한 채 0.4~0.9초. 실제 조수 시험(대장간·일본 집)도 layout 한두 번으로 가구가 제자리에 들어갔다.
  - 결과 `data.layout.picture`(방 글자 그림)·`rooms`(견본·심은 수)·`rebuild`(rooms·connect·exit·objects… — 가구를 고쳐 replace:true 로 넘긴다). 다른 배치 `layout.variant`, 다른 견본 `layout.seed`.
  - 실내 빈 바닥 피드백(`layoutQuality.ts` `interior`)은 「흩뿌려 메우지 말고 방을 줄여라 / layout 으로 다시」다(옛 문구는 「덩이를 놓아라」뿐이라 상자 집에 서재 코너를 채웠다).
  - **조수 v2 동사의 방 크기·채우기 계약 (2026-10-28, interior 장부 「방의 배치가 엉망진창」):** `src/ai/v2/place/builders/interior.ts`·`dressRoom.ts`.
    - 짓고 나서 맨바닥이 35% 넘으면 메우기 전에 방을 줄인다: 넓이 48칸 이상 방을 0.85·0.72·0.62 배로 다시 지어 맨바닥이 5 넘게 준 것을 받고,
      그래도 넘으면 가장 빈 방 하나씩 0.7 배(맨바닥 칸 수가 8 넘게 줄 때만, 최대 다섯 번). 주인공 물건 자리(`min`)·첫 짓기의 바닥/벽 재질은 지킨다. `keep` 방이 있으면 줄이지 않는다.
    - `fillBare` 는 맨바닥 20%까지만 메운다. 탁자 없는 한 벌(화분·상자·통·꽃병)은 벽을 등진 자리에만, 깔개 든 한 벌은 방마다 한 번, 책상·장의자 줄 세 번, 다른 탁자 한 벌 두 번.
      깔개는 깔린 카펫 줄(`lines`)·다른 깔개 위에 놓지 않는다.
    - `dress_room` 은 한 번에 6점, 같은 가구는 방에 이미 있는 것 포함 3점, 깔개는 방마다 1장(120칸 이상 2장). 서는 가구는 벽을 등진 자리에만. 맨바닥 30% 이하 방은
      「이미 충분히 채웠다」로 ok 를 돌려주고 더 채우지 않는다. `purpose` 낱말이 다른 방 쓰임(여관 홀→주점)이면 그 방으로 옮겨 채운다.
    - `stamp_object` 는 손 도트 실내 깔개(flat 물건)를 이미 깔린 깔개·카펫 줄 위에 찍지 않는다(거부 글로 맨바닥을 고르라 한다).
    - 조사 이벤트(퍼즐 사슬)의 물건 낱말(일기장·편지·열쇠·두루마리…)은 `src/ai/v2/story/examineArt.ts` 가 책상 윗면 탁상 물건(4층)으로 그린다. Object 시트 칩 그림 이벤트는 `fixedGraphic` —
      조사할 때 돌아서 열린 문짝 줄을 보이지 않게.
    - 방 크기는 내용이 정한다(2026-10-28 마법학교 후속): 견본은 가구 한 점당 바닥 12칸 이하인 것만 고르고(있으면), 여러 방 건물의 「large」는 방을 ×1.3 키우지 않는다(방 수로 낸다).
      주인공 물건 최소 크기는 벽면 두 줄+물건+앞 통로(벽 물건 h+4, 서는 물건 h+5). 주인공 물건은 «그 방 안에» 있어야 놓인 것으로 친다(다른 방 견본의 같은 가구는 안 센다).
      배치 나무가 형제 방을 같은 폭으로 늘린 방은 `layout.ts` `trimInner` 가 안쪽 변도 목표 크기까지 깎는다(이웃 맞닿음이 그대로일 때만, 깎인 띠는 두꺼운 벽).
      전체 맨바닥이 괜찮아도 가장 빈 방은 0.7 배로 줄여 본다(방 넓이 40칸 이상, 맨바닥 칸이 8 넘게 줄 때).
      조수 v2 위층(`builders/interior.ts` `buildUpperFloor`)은 배치 후보 넷 × 복도 폭(기본·±1·±2, 7 이상)을 지어 보고 공허 칸(`S.void`, 검은 칸)이 가장 적은 것을, 같으면 방 넓이 비율이 큰 것을 고른다(2026-10-29).
      전에는 넓이 비율만 봐서 객실 둘 + 9칸 복도가 늘 13×16 에 귀퉁이 2×7 공허 덩이를 남겼다(선술집·마법학교 2층 모두, 1배 화면에서 검은 사각형). 지금은 11×16 공허 0.
      다 지은 뒤 맨바닥 30% 넘는 방(위층 포함)은 그 방 쓰임으로 `dressRoom` 규칙대로 채운다 — 쓰임 낱말이 칩셋 표에 없으면 방 종류로 내려간다.
      `dress_room` 은 책상·장의자·탁자 줄만 방 가운데에 세운다(같은 가구와 같은 줄·열에 맞춘다), 다른 서는 가구는 벽을 등진 자리.
      잰 값(같은 인자 다시 돌리기): 마법학교 58×37 맨바닥 45% → 23×31 16%, 방마다 8~29%(입학 홀만 36% — 출구에서 이어지는 통로), 여관 18×18 25%, 할머니 집 13%.
      한 방짜리가 채운 뒤에도 30% 넘으면 한 단계 작은 크기로 다시 지어 보고 나아지면 쓴다. 출구 발깔개는 방 깔개 몫(1장)에 세지 않는다.
      연금술·마법 방의 바닥 장식은 마법진, 작업대·실험대 줄은 방 가운데에 세 개까지(연금술 공방 13×11 맨바닥 42% → 18%).
      3×4 바닥 같은 작은 방(객실·창고)은 두 칸 통로만으로 50% 안팎이 나온다 — 이 자로는 작은 방을 판정하지 않는다.
    - 큰 주인공 물건(`great …`)의 그림 넓이가 방 바닥의 15% 를 넘으면 같은 물건의 작은 그림(great 를 뗀 id)으로 바꾼다 — 13×12 연금술 공방의 큰 굴절 망원경 5×6.
    - 다시 돌리기: `bun scripts/qa/assistant-v2/replay-interior.mts <판 폴더> <출력> --seed N [--all] [--every]` (모델 없이 그 판의 장소 동사를 지금 코드로 다시 돌려 PNG).
  - 시험(같은 요청, 실제 조수): 일본 집·다다미 집·편의점·대장간·여관·올린 칩셋 여관 — 모두 layout 으로 방 크기에 맞는 집을 짓고 예제 방 가구가 들어갔다. 마법 학교는 견본이 없어(예제 맵 없음) layout 이 방만 짓는다 — 다음 할 일.
- **방 목록 입력 `rooms`·`connect`·`exit` (2026-10-08, `src/editor/handInterior/rooms.ts`):** 방이 여럿이면 조수가 `#`·`.` 평면을 손으로 그리지 않고
  방 사각형(바닥 칸 x0..x1·y0..y1, 맨 위 두 줄은 벽면)과 이을 방 쌍만 준다. 사이 1칸 = 칸막이, 0칸 = 트인 한 방(ㄱ·ㄷ자), 2칸 이상 = 두꺼운 벽.
  `connect` 는 위·아래 방이면 1칸 틈, 왼·오른 방이면 3줄 틈(셋째 줄 통로)을 열고, 사양에 door·sidedoor 가 있으면(일본 집) 문 기물을 단다(`door:"none"` = 틈만).
  방별 floor·wall 은 zones 로 바뀐다. 결과 data 에 계산한 `plan`·`openings`.
  - 왜: 실제 조수(Gemini 3.8 Flash) 시험에서 일본 집 1층을 칸막이 0, 바닥 무늬 구역만 바꿔 깔았다 — 다다미방이 마루 한가운데 떠 있었다. rooms 를 연 뒤 jp·v5 빵집·마법 학교·업로드 칩셋 네 시험 모두 rooms 로 칸막이 있는 방을 지었다.
  - 경고 둘: 바닥만 다른 구역이 칸막이 없이 다른 바닥과 둘레 절반 넘게 맞닿으면(출구에 붙은 현관 구역 제외) 「떠 있다」, 평면이 참고문서 예제 평면(칸막이 있는 것만)과 ±3칸 밀어 94% 이상 같으면 「예제 베낌」.
    조수가 「일본 집 1층」에 예제 2층 단독주택 1층을 통째로 넣고, 경고 뒤 가로 1칸만 늘려 다시 낸 것을 잡는다(85% 문턱은 v5 두 칸짜리 가게끼리도 걸려 올렸다).
  - 역할표 id 맞춤(`fitToSpec`): 바닥·벽면·천장이 하나뿐인 사양(업로드 칩셋 역할표)이면 모르는 id(plank·log·wood)를 그 하나로 바꾸고, 가구·탁자·줄·단·탁상 물건 표가 빈 사양이면 그 목록을 빼고 방만 지은 뒤 경고로 알린다.
    시험에서 업로드 칩셋에 v5 이름을 넣어 세 번 거부된 뒤 「칩셋을 바꾸자」고 물었다. 지금은 방을 짓고 가구는 공용 기물 `stamp_object`(그림이 이 칩셋에 이식된다)로 채운다.
  - `tileset` 을 빠뜨리면 다시 지을 맵의 칩셋, 아니면 바닥·벽면 id 를 가진 칩셋이 하나뿐일 때 그 칩셋(`inferTileset`). 예전엔 늘 v5 로 떨어졌다.
  - 시험 경로: `bun scripts/qa/hand-interior-assistant-run.mts --label <l> --task "…" --model google-antigravity/gemini-3.8-flash [--start-tileset jp_city|wizarding_world] [--ugc]` —
    편집기 기본 제공자(OAuth)는 models.yml 이 아니라 편집기와 같은 자격 해석으로 부른다. `--ugc` = v5 시트를 이름표 없이 올리고 방 짓기 탭과 같은 `compileRoomKit`·`installRoomKit` 으로 역할표만 단 칩셋.
- 도구 설명은 「네모 하나로만 그리지 말 것(ㄱ·ㄷ·T·알코브)」과 ㄱ자 평면 예시를 싣는다 — 조수 호출 114번 중 99번이 바깥 모양 네모였다(2026-10-07 qa-runs 집계).
- 폐기된 실내 칩셋 `src/project/retiredInteriorTilesets.ts`: `easyrpg_chipset_interior`·`tibo_interior_expanded`·LPC 가구(32·16). 조수 목록(참고문서·공용 장소/오브젝트·킷)에서 빼고,
  `create_map`·`import_region_reference`·`stamp_object`·참고문서 읽기에서 `retired-interior-tileset` 으로 거부. 공용 장소 중 실내 태그(`공간형태:건물 내부`)인데 v5 칩셋이 아닌 것도 숨긴다.
  방 세션 도구 묶음(`INTERIOR_ROOM_SESSION_TOOLS`, place_concept·get_concept_facility 포함)은 레지스트리에서 deprecated(노출·Pi 해석 제외, `runTool` 실행 호환은 유지).
  **조수 칩셋 정책 전체(생성 칩셋 전용)는 atlas-policy 가 실행기 관문으로 맡는다** — 여기는 실내 칩셋만의 최소 판정이다.
- 정책 한 줄 `src/ai/handInteriorPolicy.ts` → Pi 시스템 프롬프트. 옛 편집기 프롬프트(`contextBuilder`)·의도 노트·능력 색인·계획·장르 프리셋의 실내 경로도 `build_hand_interior_room` 으로 바꾸고, 개념 꾸러미·방 문법 절은 싣지 않는다.
- 킷 소유(`spatialCatalog.isBundledFurniturePackKit`): `hand-interior:` 킷은 공용 오브젝트.

## 참고문서 「손 도트 실내 (v5)」

`bun scripts/content/hand-interior/prepare-references.mts` → `src/assets/sharedHandInteriorReferences.json`(용도 1 · 문서 56 · 그림 34, 그림 `public/assets/hand-interior-references/`, md 사본 `tiledata/hand-interior/v5-maps/refs/`):
읽는 순서·짓는 순서 / 구조 규칙·사용자 판정 / 사전 / 가구 사전 26분류 / 예제 26맵(도구 인자 — 도구 검사 오류 0, 네 층 정답 배열, 그림) / 정상·오류 그림 6종(검사기가 코드·좌표로 잡는다) + 레이어 정정.

## 가구 메모·방 표 (2026-09-29)

조수가 가구 사전 참고문서를 7~9번씩 따로 읽던 원인: 도구가 읽는 사양 `S` 에 설명·태그·놓는 규칙·짝 소품이 없었고, 검색도 id·이름·분류명만 봤다.

- 원본 `tiledata/hand-interior/v5/notes6.py` — `D6`(다시 쓴 설명: 무엇 + 어느 방의 어디에·무엇 옆에·몇 개, 179종. 그림은 아틀라스 좌표로 잘라 확인),
  재고 변형(그릇×상품) 틀, `PAIR6`(짝을 직접 정한 것), `ROOMS`(방 종류 48) + `LABELS`(예제 26맵의 방 → 방 종류), `segment`(평면을 방으로 나눔: 얇은 칸막이의 1~3칸 틈을 자른 4방 연결 성분).
  - `meta5.py` 가 `apply_meta` 로 `interior-meta.json` 의 description·tags·summary·where 를 채운다. 태그 = 분류 태그 + 예제에서 실제로 쓰인 방 이름(집·침실·거실 같은 넓은 분류 태그는 방 이름이 있으면 뺀다, 예제에 없는 크기 변형은 같은 variantGroup 의 방을 물려받는다).
  - `build_tileset.py` 가 `spec_notes` 로 사양 `objects[id]` 에 `desc`(60자)·`tags`(4)·`place`(60자)·`pair`(3), 그리고 `rooms`({kinds, buildings, examples: [맵, 건물, 방 종류, [[id, 개수]]]})를 싣는다.
  - 순서: `python3 tiledata/hand-interior/v5/meta5.py` → `python3 scripts/content/hand-interior/build_tileset.py`(75초) → `bun scripts/content/hand-interior/prepare-references.mts`(가구 사전에 쓰는 방·짝 추가).
- 크기: 사양 105KB → 213KB(+108KB, gzip +21KB). 타일셋 정의 +43KB(타일 설명이 길어짐, 프로젝트마다 복제).
- 도구(`parts.ts`): 검색 = id·이름·분류·태그·설명·놓는 곳·종류 낱말(바닥·벽·걸이·무늬). 여러 낱말이면 **모든 낱말이 맞는 것만**(없으면 가장 많이 맞는 것부터),
  점수 = 필드 가중(id·이름 4, 태그 똑같음 3, 분류·태그 포함 2, 설명 1) → 예제 사용 방 수. 12종 이하면 행에 desc·tags·place·pair, 넘으면 desc 한 줄.
  `room` = 방 종류 key·이름·건물 id·건물 이름·찾는 말 → 예제 방에서 쓰인 가구를 floor·wall·hang·flat·table·line·dais 별로(쓰인 방 수·개수), 건물이면 방마다 목록, 태그만 맞는 소품은 `alsoTagged`.
- 확인: `bun scripts/qa/hand-interior-parts-probe.mts` → `verify-shots/hand-interior-parts/{before,after}.json`. 테스트 `test/editorToolsSuite11.test.ts` (`handInteriorParts`).
- 조수 시험(「빵집 실내를 만들어줘」, 새 프로젝트, klb/claude-opus-5.5): 전 `bakery` 참고문서 read 8 · 도구 28 · 279초 · 입력 98만 토큰 →
  후 `bakery-notes` read 6 · 도구 14 · 125초 · 입력 40만 토큰, 가구 사전(`objects-*`)·사전·오류 문서 읽기 0. 읽기 6 중 1 은 room 요약의 예제 id 가
  `hand-bakery` 로 나와 문서 id 를 잘못 짐작한 실패였다 → 결과에 `exampleDocs`(documentId 그대로)를 싣게 고쳤다(재시험 안 함). 증거 `verify-shots/hand-interior-assistant/bakery-notes/`.
- 함정: 방 분할은 3칸 폭 방도 틈으로 잘랐다(처음) → 틈은 옆 칸이 얇은 칸막이일 때만. 흔한 소품(창·통·바 의자)이 짝으로 먼저 잡혀 자카드 + `PAIR6` 로 바꿨다.

## 예제 맵·정본

예제 26맵(`tiledata/hand-interior/v5-maps/maps.json`, id `hand-<건물>`): 빵집·약국·생선가게·정육점·대장간·예배당·학자·재단사·주점·저택 1·2층·호빗 굴·여관·드워프 홀·엘프 궁정·연회장·알현실·마법사의 탑·지하 감옥·광산·마도 기관실·극장·카지노·마구간·탄광 마을 집·조조.
저택 1층 계단(11~13,3) ↔ 2층 계단 구멍(11~13,3) 이동 이벤트(도착 = 계단 바로 아래 바닥). 지하 감옥 → 성 본채 연결은 묶음 밖이라 없다.
정본 `bun scripts/content/hand-interior/save.mts` → `.oprn-projects/hand-interior-v5-20260929`(재로드 deepEqual, 새 프로젝트 번들·옛 저장본 교체·옛 맵 보존, 증명 `tiledata/hand-interior/v5-maps/storage-proof.json`).

## 검증

- 붓: `DEV_URL=… node scripts/qa/verify-hand-interior-brush.mjs`(실제 마우스 드래그) — 천장 2종·깔개 2종·선로 mask 불일치 0, 편집기 화면 `verify-shots/hand-interior/`(이벤트 레이어 — 편집기는 늘 한 층을 흐리게 그리므로 색 대조는 편집기 그리기 함수로 찍은 조수 시험 그림과 check.json 으로 한다).
- 조수 시험: `bun scripts/qa/hand-interior-assistant-run.mts --label <이름> --task "<요청>"` — 새 SQLite 프로젝트, 칩셋은 조수가 고른다, 노출 도구·참고문서·공용 목록 덤프(visibility.json), 실행기 거부 증거(retired-probe.json), 결과 그림·BFS·재로드. 증거 `verify-shots/hand-interior-assistant/`.
- 테스트 `test/projectDefaultsSuite2.test.ts` (`handInteriorTileset`).

## 기물 묶음 배치(vignette) · 조합 길 · 조수 직접 설계 (`RoomDesign`, 2026-10-29)

- **기본 우선순위:** (1) **조수 직접 설계 (`zones[].design`, `RoomDesign`)** — 손 도트 실내 `make_place` 는 설계 없이 오면 장소 이름마다 한 번 되돌려 보내며(`session.designBounced`), `room_parts({purpose, query?})` 재료·모양 예시를 제공한다. (2) **장소·방 견본 (`hints.furnish:"template"`)** — 설계가 없는 경우 제작자/손 견본이 기본이다. (3) **기물 묶음 배치 (`vignettes.ts`, `hints.furnish:"vignette"`)** — 맞는 견본이 없거나 고정 크기(`keep`)에 ±2칸 안으로 맞는 견본이 없을 때의 대체 길이다.
- **기물 묶음 라이브러리 (`src/assets/interiorVignettes.json`):** `scripts/content/interior-vignettes/extract.mts` 가 제작자 예제 방에서 맞닿은(틈 0) 기물 무리를 추출한다(v5 582 · jp_city 710 · modern_city 948). `furnishWithVignettes` 는 앵커 1~2(몸통 기물 중복 금지) → 가운데 묶음(바닥 20칸 이상, 의자 딸린 식탁 우선) → 보조 → 작은 소품 → 북벽 걸이 순으로 놓으며 목표 막힘 36%(상한 45%), 맞은편 벽에는 복붙 대신 다른 몸통 묶음을 배치하고 매 배치마다 BFS 도달을 확인한다.
- **서재 조합 길 (`COMPOSED_KINDS`):** `composeShape` 가 씨앗으로 방 모양(네모·ㄱ/ㄴ·창가 돌출·ㅗ·2실)·출구·재질을 정하고 `furnishWithVignettes(…, {seed})` 로 채운다(`templatePool` + `pickTemplate` + `rotateTemplate` 은 결정적 열쇠 `PlaceSpec.variety` 로 설계 단위 회전; 마법/엘프 성격은 경계 `\belf\b` 로 판정).
- **조수 직접 설계 (`src/editor/handInterior/designRoom.ts`, `furnishFromDesign`):**
  - **역할 분담:** 모델이 모양(`rect`·`L`·`U`·`T`·`bay`·`alcove`, `SHAPE_GUIDE`·`shapeNotches`·`HandInteriorNotch.at`)·바닥 크기 `w×h`·문·재질·가구 묶음(`at`/`pos`/`rug`/`items`)을 정한다. 함수(`furnishFromDesign`)는 이름 보정·겹침 밀기(8칸 안)·책상/탁자 맞닿은 의자 방향 맞춤·벽 가구/걸이 북벽 정렬·도려 낸 북벽 밑 배치(`wallRowOf`)·긴 묶음 부분 배치·BFS 도달 검사만 맡고, 가구를 임의로 추가하거나 방을 줄이지 않는다.
  - **너그러운 파싱:** 스키마에 엄격한 enum 을 두지 않고 `normalizeShape/Door/Corner/At` 으로 자유 표현을 해석한다. `at`·`x/y` 없이 `pos` 만 주면 벽 가구·걸이는 북벽, 나머지는 가운데 줄에 놓는다.
  - **경고·재설계 루프:** 수정 사항은 `warnings` 의 「고침: …」으로, 맨바닥 >15%(기계 검사 `bare-floor` 는 `model-designed` 방을 바닥 20칸부터 검사)는 `edit_place({patch:{mapId, design}})` 로 모델이 직접 고치게 안내한다. `dress_room` 은 설계 방을 거절한다. `session.unresolved()` 가 남았는데 모델이 «통과/완료»로 끝내면 `assistantV2Runtime.ts` 가 남은 검사 목록을 덧붙인다. 도구 층 인자는 `layout.designs:{방 id: RoomDesign}`.

## 남은 것

- `author_house(interior:"linked-interior")`·`author_village` 의 연결 실내는 아직 옛 EasyRPG 실내 파이프라인으로 짓는다(코드 내부 경로라 이번 폐기 범위 밖) — v5 조립기로 옮기거나 관문이 막아야 한다.
- 예제 탁상 물건은 합성 칸이라 도구로 다시 지으면 칸 단위 위치로 조금 달라진다.
- 조수는 room 결과를 받고도 가장 가까운 예제(빵집)를 거의 그대로 옮긴다 — 시험 전후 두 빵집의 평면이 같다. 검색이 좋아져도 「짜임을 배워 새 평면」은 여전히 약점.
- 설명을 다시 쓴 179종 밖(재고 변형 110종은 그릇×상품 틀, 나머지는 옛 설명의 첫 문장/나머지로 나눔)은 그림 대조를 한 번 훑었을 뿐이다.

## 편집기 「새 맵 → 실내」 기본 (2026-10-01)

`src/project/mapCreateSpec.ts` 의 `INTERIOR_TILESET_ID` 는 `atlas_biome_interior` 다(이전: `easyrpg_chipset_interior`). 사람 경로 `createMapFromSpec`(`editor/actions.ts`)는
v5 맵을 바닥 한 칸으로 채우지 않고 `handInteriorStructure` 로 **방 껍데기**를 깐다 — 사방 `#` 테두리, 맨 아래 줄 가운데 출입구 한 칸,
바닥 `INTERIOR_SHELL_FLOOR`(boards)·벽면 `INTERIOR_SHELL_WALL`(plaster)·기본 천장. 벽면 두 줄·천장 띠·그림자는 조립기와 같은 규칙이라 뒤에 build_hand_interior_room(replace) 로 다시 지어도 모양이 이어진다.
옛 EasyRPG 실내 번호가 필요한 파라메트릭 실내·공간 카탈로그 이관은 `EASYRPG_INTERIOR_TILESET_ID`/`EASYRPG_INTERIOR_FLOOR_TILE`(72) 을 쓴다.
회귀: `test/mapGroundFill.test.ts` · `test/mapCreateValidation.test.ts`. 렌더 확인: `verify-shots/hand-interior-port/`.

## 고른 후보 반영 · 공통 팔레트 v6 · 칸 번호 고정

- **후보 설치 (`install_picks.py`, 굽기 1~5판):** 선택 DB(`picks.sqlite` → `tiledata/hand-interior/pick/picks.json`)에서 고른 후보를 `build_tileset.py` 가 반영한다(`HAND_INTERIOR_PICKS=0` 이면 원본). 크기 변경 선택은 `candidates/<slug>/resize.json` 으로 예제 방에 다시 배치하고, 함께 쓰기 변형은 `<원 id>#2…` 로 추가한다.
- **실내 공통 팔레트 v6 (`palette/v6.pal`, 331색):** v5.pal(203색) + OKLab k-means 128색. `build_tileset.py` 가 쓰기 직전 `palette_snap.py` 로 스냅한다(`HAND_INTERIOR_SNAP=0` 으로 해제).
- **새 기물 길 (`tiledata/hand-interior/new/items.json`, `use6.py`):** v5 381종 밖의 기물은 `new_items.py` 로 등록하고 `use`(sit·sleep·open·search·read·counter·travel·light·walk·block·save·heal·switch·push·trap·key·gate·seal·play)·`facing`·`states` 를 사양에 싣는다.
- **칸 번호 고정 (`pin_ids.py`, 덧붙이기 전용):** 쓰기 전에 이전 굽기와 자리 키를 맞춰 기존 번호를 보존하고 새 칸은 시트 끝에 붙인다(12칸 띠 정렬, `HAND_INTERIOR_REPACK=1` 일 때만 재압축). `ensureAtlasBiomeInteriorCurrent` 는 번들 이하 칸 수를 같은 시트 옛 빌드로 보고 맵을 건드리지 않고 정의·참고문서만 갱신한다.

## 소품 하네스 — 여러 명이 찍고 사용자가 고른다 (2026-10-01)

기물 그림을 고칠 때 감독이 직접 고르고 끼워 넣지 않는다(3/4 전수조사에서 감독이 고친 것 다수가 되돌려졌다 — `tiledata/atlas-pick/modern-style-bible.md` §11-4b).
`src/harnesses/interior-props/` 가 판을 연다: 기물 하나에 Sonnet 5.5(effort medium) 다섯 명이 방향 A~E(최소 수정 ×2 · 기준 맞추기 ×2 · 자유)로 후보 `h<판>-<글자>.pxg` 를 한 장씩 찍는다. 한 장마다 깨짐 검사 → 독립 검수자(3/4 시점·「지금보다 나빠졌나」, 8배·방 안)를 거치고 떨어지면 이유를 들고 최대 3번까지 다시 그린다. 그다음
사용자가 고르기 서버의 `/harness` 화면(18302)에서 지금 그림·방 안과 나란히 보고 확정·버림(+이유)·다시 뽑기(+메모)를 한다.
고른 것은 `picks.sqlite` 에 client=web 으로 들어가 다음 판의 화풍 기준(anchors)이 되고, 버린 것·이유·메모는 다음 판 작업지시서에 들어간다.
굽기는 `harness.py bake`. 쓰는 법·함정은 `src/harnesses/interior-props/README.md`.

**파생 모션 굽기(2026-10-04):** 서버 하네스에서 움직임 묶음을 고르면 원본과 별개의 `<원본> ~motion` 기물을 만든다.
첫 프레임과 전체 띠(`.loop.png`·프레임 수/간격/화소 해시를 가진 `.loop.json`)를 재로드한 뒤 같은 공용 실내 번들로 굽는다.
모션의 4프레임·150ms를 보존한다(`animationStrips`의 fps=1000/150). 기존 기물은 12프레임·10fps로 유지된다.
`handInteriorSpec.json`은 방향·상태·움직임의 자식 관계와 `derivationSets`를 함께 배포한다.
띠가 없거나 명세·해시·첫 프레임이 다르면 이유를 남기고 건너뛴다. 선택 전에는 모션 자식을 등록하거나 번들에 설치하지 않는다.


### 서버 하네스의 자동 공용 등록 (2026-10-04)

`/harness`의 확정은 선택 DB 커밋 뒤 공용 SQLite 라이브러리 `oprn-hand-interior-harness`에 자동 게시된다.
현재 앱 번들과 구분되는 예약 타일셋 `shared_hand_interior_harness`로 그림·기물 킷·참고문서를 함께 싣는다.
새 프로젝트와 기존 프로젝트 모두 호스트의 공용 기본 목록을 다시 읽을 때 설치된다.
기물 검색·배치는 `list_spatial_designs`와 `stamp_object`를 사용한다. `build_hand_interior_room`은 앱 번들의 사양이다.
사용자가 고른 단품·방향/상태 자식·모션만 반영하며, 게시 실패는 선택을 지우지 않는다.
대기열·재시도·칸 번호 보존·저장 후 재로드 계약: [하네스 문서](harnesses/interior-props.md#서버-확정--공용-sqlite-자동-등록-2026-10-04).
새 쓰임 `play`(오락기·놀이 기구)는 `use6.USE_KO`의 정식 낱말이다.

## 박물관·배 안·투기장 — interior-plus (2026-10-14)

v5 시트 끝(6557 이후)에 덧붙인 손 도트 조각(팔레트 v6)과 방 종류 16개. 칸 번호는 덧붙이기 전용이다.

- **그림·굽기:** `scripts/content/interior-plus/pieces/{structure,museum,ship,arena}.py`(기물 69 + 바닥 5 + 벽면 4; v5 id 와 겹치는 이름 금지) → `python3 scripts/content/interior-plus/bake.py`(핀 `tiledata/hand-interior/plus/pins.json`, `build_tileset.py` 끝에서 자동 실행, `HAND_INTERIOR_NO_PLUS=1` 로 해제).
- **3/4 관문:** `gate_export.py pending` → `object-gate review --batch tiledata/hand-interior/plus/_gate/pending.jsonl`(바닥·벽면은 조립 방 4장 `gate_rooms.py` 로 덮음, 미보정 프로필 임시 통과).
- **방 견본·참고문서:** `tiledata/hand-interior/plus/plans/*.json` → `rooms_json.py` · `templates.mts` → `src/assets/interiorPlusRoomTemplates.json`(`templates.ts` 가 v5·전국 견본과 배열로 이어 붙임). `prepare-references.mts` 가 `hand-interior-v5-plus` 와 예제 4장을 싣는다.
- **조수 경로 (`src/ai/interiorPlusPolicy.ts`):** `plainTurn` 사슬에서 시대 테마·`jp_city` 다음, **고딕·해적 군도보다 앞**. ① 박물관·미술관·전시실은 호러·고딕 낱말이 없을 때만 여기(있으면 `gothic_manor`). ② 배 안(선장실·선실·화물칸·포 갑판 등)은 여기, 바깥(항구·섬·난파선)이나 현재 맵이 `pirate_isles` 면 `pirate_isles`. ③ 투기장·콜로세움·검투사 실내.

## 이야기 기물 8종 — interior-plus `oneshot` (2026-11-12, 7677~7692) · 3/4 관문 미통과 — 오너 면제
게임들이 실제로 바랐는데 실내 시트에 없던(또는 어두운 벽에서 안 읽히던) 물건을 Claude Fable 5.2 medium 이 한 방에 그린 것(이 프로젝트를 위해 그린 자체 저작) 가운데 오너가 반영하라고 한 여덟.
칸 7677 → 7693, 사양 기물 635 → 643. 이전 칸은 화소·통행·층이 그대로다(굽기 전후 대조).

| id (킷 `hand-interior:<id>`) | 이름 | 사양 | 칸 | 놓는 법(킷 태그) |
|---|---|---|---|---|
| `wall shackles` | 족쇄(벽 사슬 — 쇠판에 긴 사슬 두 줄) | hang 1칸 × 벽면 2줄 | 7677~7678 | wallmount |
| `straw cot` | 짚 침상(감방) | floor 1×2 | 7679~7680 | prop |
| `cell bars` | 감옥 철창(칸) — 옆으로 이어 세운다 | floor 1×1 + 16px | 7681~7682 | tall |
| `cell bars door` | 감옥 철창 문(잠긴 쇠창살 문) | floor 1×1 + 16px, use gate | 7683~7684 | tall |
| `ledger stand` | 기록부(받침 위 펼친 장부) | floor 1×1 + 16px, use read | 7685~7686 | tall |
| `observation bench` | 관측 작업대(망원경·도면·모래시계) | floor 2×1 + 16px | 7687~7690 | tall |
| `floor key` | 열쇠(바닥에 떨어진 것) | flat 1×1, use key | 7691 | decal |
| `floor note` | 쪽지(바닥에 떨어진 것) | flat 1×1, use read | 7692 | decal |

- **관문:** 여덟 장 모두 3/4 관문을 통과하지 않았다. 오너 면제 묶음 `fable-oneshot-2026-11-12`(`harness-data/object-gate/waivers/`)가 그림 화소 해시·종류에 묶여 번들 출구만 연다(스토어 출구는 막힌다).
  `gate_rooms.state` 는 영수증 없는 그림을 관문 자신의 출구 규칙(`object_gate.refusal(context='bundle')`)에 묻고, 면제는 통과와 따로 `waived` 로 센다 — 굽기 머리줄 «오너 면제(3/4 관문 미통과) 8». 그 스크립트에 둘째 규칙은 없다.
- **그림을 그대로 싣는 길:** `iplib.REG.picture(id, png, …)` — PNG 를 화소 그대로 조각으로 등록한다(다시 그리지 않는다). 크기가 조각 캔버스와 다르거나 팔레트 v6 옮기기가 한 화소라도 바꾸면 거부한다(면제·영수증은 화소 해시에 묶인다).
  목록 `tiledata/hand-interior/plus/oneshot/spec.json` + `pieces/in-*.png`(한 화소도 고치지 않는다), 모듈 `scripts/content/interior-plus/pieces/oneshot.py`. 새 항목은 `items` 끝에만(번호는 `plus/pins.json`).
- **조수가 찾는 길:** 조각에 `words`(게임이 부르는 이름 — 철창·감옥 철창 문·기록부·장부·열쇠·쪽지 …)와 `stamp`(prop·tall·decal·wallmount)를 적으면 굽기가 킷 태그에 싣는다(`REG.piece(..., words=, stamp=)`).
  v2 `draw_object(what)` 는 킷 이름·태그로 «이미 있다 → place_object(hand-interior:…)» 를 이르고, `list_hand_interior_parts(query)` 는 사양의 이름·설명·방 태그로 찾는다. «족쇄» 는 v5 `shackles` 가 먼저다(이름이 같다) — 새 것은 «벽 사슬» · «감방 소품».
  방을 지을 때는 `build_hand_interior_room objects[].id`(철창은 감방과 복도 사이 트인 줄에 칸마다, 한 칸은 문), 지은 방에 더할 때는 v2 `place_object`/`stamp_tileset_object`(벽 걸이는 벽면 칸에만 걸린다).
- **참고문서:** `prepare-references.mts` 를 다시 돌려 가구 사전(dungeon·study·observatory·…story)·순서·사전 문서·시트 그림에 실었다. 분류가 커지며 묶음 사전 문서 일곱의 id 가 다시 나뉘었다(문서 수는 64 그대로 — 기존 프로젝트는 칸 수가 달라 용도 전체를 번들 것으로 바꾼다).
  이 묶음과 무관하게 밀려 있던 갱신도 같이 들어왔다: 예제 방 넷(scholar·tavern·manor_1f·inn)의 «도구 검사 오류 0 → 1~4»(지난 굽기 뒤 도구 검사가 엄해졌다 — 예제 입력이 지금 도구 검사에 걸린다), 오류 표 두 줄·오류 그림 일곱 장.
- **탐침(모델 없음):** `bun scripts/content/story-objects/probe.mts atlas_biome_interior <outDir> --base-sheet <고치기 전 시트> --saved <저장본>` — 감옥 방(감방 셋 + 복도)을 `build_hand_interior_room` 으로 짓고(여덟 종을 objects 로), 복도에 v2 `place_object` 로 다시 놓아 통행을 잰다. 시트 칸 관문 번들 0 / 스토어 16 미덮임.
- **기존 저장본:** 시트 끝에 다른 칩셋 그림을 붙여 쓴 프로젝트(폴른 스타 — 7680·7681 에 버들항 수정 받침)는 `detachV5GraftTail` → 새 번들 끝 뒤로 다시 붙는다(7728·7729, 맵 번호도). 실내 맵 20장 렌더 전후 해시 같음.
- **굽기 길을 고친 것 둘(이 묶음과 따로, 같은 변경):**
  1. `star seal open` 은 v5 `stairs down` 네 칸을 시트에서 읽어 그렸는데, 그 계단을 제자리에서 다시 그린 뒤(bf743c3dce) 실린 화소와 다른 그림이 되어 «영수증 없음» 으로 `bake.py` 전체를 막고 있었다(main 에서 재현).
     출발 그림을 그때의 네 칸 사본(`pieces/frozen/stairs-down-before-bf743c3dce.png`)으로 얼렸다 — 실린 화소(7486~7489)와 같은 그림이 다시 나온다.
  2. `ship ladder` 의 이름·설명은 구운 JSON 에만 고쳐져 있었다(같은 커밋) — `ship.py` 로 옮겼다(`short=` 로 사양 설명을 따로). 칸 이름표 셋(7074~7076)만 킷 이름과 같게 바뀐다.
- 남은 것: 손으로 짠 감옥 견본(`authored-…` jail)은 아직 철창을 쓰지 않는다. 벽 사슬 족쇄는 어두운 벽(`dungeonw`)에서 1배로 약하다.

## 3/4·품질 제자리 보정 (`props34`, 2026-10-20)

- **제자리 덮어쓰기 경로:** `scripts/content/hand-interior/props34/redraw.py` (`r2_cabinet.py`, `r2_misc.py`) → `rebake_inplace.py` 가 사양 cells 칸 위에 그대로 덮는다(칸 번호·통행·정의 JSON 불변; 움직이는 기물은 `static_edit` 으로 정지 화소만 수정).
- **굽기 조건:** `rebake_inplace.py` 는 object-gate 영수증 PASS + 독립 판정(`argon_r2.json`) 과반 PASS 를 모두 요구한다(반영 13종: 진열장 11·천체 모형·넓은 진열장; 나머지 보류 후보는 `tiledata/hand-interior/props34/` · `rv/`). object-gate 프로필 보정 후 재확인 대상이다.

## 퍼즐 방 조각 — interior-plus `puzzle` (2026-10-20)

`scripts/content/interior-plus/pieces/puzzle.py` (카테고리 `puzzle` = 「퍼즐 방」). 칸은 7157부터 덧붙였다(핀 덧붙이기 전용, 옛 칸 0개 변경 — 굽기 대조).

- **무너지는 판자**: `plank bridge` · `plank bridge cracked` · `plank bridge falling 1` · `plank bridge falling 2`(flat, 1칸). 구멍 칸 위에 얹어 쓴다.
- **심연 오토타일** `abyss`(47 마스크, 비트 N=1 NE=2 E=4 SE=8 S=16 SW=32 W=64 NW=128 = 그 이웃도 구멍, `iplib.pit_reduce` 로 47개로 줄임):
  사양 `pits.abyss = {ko, masks, tiles}`(masks[i] ↔ tiles[i]), 정의 tileGroup `hand-interior:pit:abyss`, 칸은 통행 불가·층 lower·역할 terrain.
  그림: 먼 벽(북이 바닥) 바위 낯 15줄 — 남도 바닥인 한 칸 높이 구멍은 9줄로 눌러 그린다, 옆벽 4px 띠, 가까운 입술(남이 바닥), 안모서리 홈. 바위 램프 `rk` 는 v6 팔레트의 기존 색만 쓴다.
- **저울 추**: `weight stand`(빈 받침, 놋 홈) → `weight stand 1`…`5` 가벼운 순(놋 2 · 쇠 2 · 납 원통 1). 3~5 는 2칸 높이.
- **빙판** `REG.floor('ice')` 8×6 주기(빈틈 없이 이어짐, 눈 매트·대리석과 다른 푸른 유리 결) + 정의 `slideTiles = {칸: 'ice'}`(굽기가 base 아래 키만 남기고 다시 쓴다).
- **경비 등불 빛** `guard lantern light`(flat, 반투명 따뜻한 빛, 줄로 놓으면 이어진다). 끝 조각은 화풍 4회 불합격이라 뺐다.
- **관문 그림**: 기물은 `gate_export.py pending`. 바닥 `ice` 는 지형 조각 그림 `ground-{fid}`(gate_rooms.GROUND, kind terrain)로 덮는다 — 얼음 동굴 방 `room-rock-ice` 는 3/4 불합격이지만
  「다른 통과 그림이 대신 덮음」으로 막지 않는다(그 그림이 덮는 바닥·벽면이 전부 통과 그림에 덮일 때만). 구멍 칸은 `puzzle_scene.PIT_GRIDS` 의 지형 그림(abyss-b 18 + abyss-c 29 마스크)이
  **통과한 그림의 마스크 합집합**으로만 덮인다. 칸을 한 화소라도 다시 그리면 그림 해시가 바뀌어 다시 받아야 한다.
- **재보정 후 영수증 필요(통과 아님)**: 옛 판정 프로필 영수증은 무효다. 현재 프로필 영수증이 없지만 핀 칸의 main 시트 화소와 지금 그림이 같은 조각은 「재보정 후 영수증 필요」 묶음으로 따로 센다(`gate_rooms._shipped_unchanged`). 이미 main 에 실려 있어 굽기는 그 칸을 화소 그대로 다시 쓰고 목록을 `!!` 줄로 크게 찍는다 — 통과·면제로 세지 않고, 다른 그림을 「덮는」 근거로도 쓰지 않는다. 새 것·바뀐 것은 이 묶음에 들 수 없다(현재 프로필 PASS 필요). 2026-10-20 폐지 전에는 「소급 면제」로 셌다.
- 모의 장면·GIF: `python3 scripts/content/interior-plus/puzzle_scene.py <out>` → scene.png · plank.gif · pit47.png · abyss-*.png.

## 천문대 · 폴른 스타 방 조각 (`observatory` · `fallen`, 2026-10-21~22)

`scripts/content/interior-plus/pieces/{observatory,fallen}.py` 로 추가해 시트 끝(7410~7671, 핀 덧붙이기 전용)에 구웠다.
- **천문대 (`observatory`, 7410~7454):** `great telescope`(5×6, 발밑 5×2 막힘·위 4줄 ★) · `dome slit`(2칸 걸이) · `celestial chart`(2칸 걸이) · `lens bench`(3×2) · `observing platform`(2×2, 막힌 장식).
- **폴른 스타 방 (`fallen`, 7455~7671):** `cold brazier`(1×1) · `dome slit tall`(2×3 걸이, 천장 줄 1 + 벽면 2) · `star lens`(4×2 + 위 48px) · `star seal` / `star seal open`(2×2 flat, 테두리 29px 동일) · `great brazier` / `great brazier lit`(2×1) · `dome vault`(30×8 걸이, 천문대 북쪽 둥근 지붕 안쪽 면) · `stone brazier`(1×1) · `great stone brazier` / `great stone brazier lit`(2×1) · `dais riser stone`(가운데/L/R, 1×1 flat) · `dais steps stone`(2×1 flat).
- **방 조립 정본:** `src/project/flagship/fallenStarRooms.ts` (`rebuildFallenRooms`, `rewirePuzzleTiles`) 가 천문대(32×23)·네 화로의 방(32×19)·옛 별지기의 방(32×27)을 짓고 퍼즐 `changeTile` 과 이동 좌표를 배선한다. 체크포인트 `scripts/qa/runtime/checkpoints/fallen-star.json` 및 시나리오 `fallen-rooms`·`fallen-audit`·`fallen-late`·`fallen-ceil` 이 같은 좌표를 공유한다.
- **제작·배치 불변식:**
  - `Cv.outline()` 기본은 램프 0단(`#000000`)이므로 v5 가구 윤곽은 `outline(dark=K('wood', 1))`(`#411e05`)을 명시한다. 색은 v6 팔레트에 있는 값만 써야 스냅 전/후 영수증 해시가 갈리지 않는다.
  - `c.shadow()` 를 먼저 깔면 4-튜플로 차므로 몸통 결 판정은 `len(c.get(x,y) or ()) == 3` 을 쓴다.
  - 빈 바닥은 가구로 억지 메우기보다 벽을 들여 방을 줄이고, 벽 등 가구는 벽면 바로 아래 첫 줄에만 놓으며, `execTool` 뒤에는 새 맵 사본을 다시 잡아(`M(ids.…)`) 이벤트를 수정한다.

## 실내 배치 린트 · 검증 불변식 (`compositionLint.ts`)

폴른 스타 세 방·여관·도서관·대장간 조수 실력 시험(2026-10-22)에서 도출해 코드와 규칙에 고정한 불변식:

- **`src/editor/handInterior/compositionLint.ts` 경고 (`build_hand_interior_room`):**
  - 빈 바닥 >15%(3×3 안에 가구·깔개 없는 바닥; 구성기 `layout` program·청사진은 제외) · 방 밖 허공 >20% · 평면 `#` 덩이 속 허공(없는 건축을 홈으로 흉내 금지) · 같은 걸이 4번 이상 · 돌 바닥 재질 가족 섞기(`flag`·`grey` ↔ `dungeon`·`wetstone` ↔ `marble`) · 빈 큰 단(가구 <20%) · 앞 턱 없는 돌 단.
  - 단 위 바닥 무늬(마법진·봉인·앞 턱)는 빌더가 3층으로 올려 단 위에 얹는다(`builder.ts` `Entry.base`; 줄 자동 타일 깔개 제외).
- **대칭 경고 면제 (`src/ai/piAgent/layoutQuality.ts`):** 역할표 칩셋 실내(`climate: indoor`)에는 좌우 대칭 경고를 걸지 않는다(기둥·석상 쌍 제거 회귀 방지).
- **규칙·루프·측정:** 참고문서 `hand-interior-v5-rules` 「주인공 물건이 있는 큰 방」과 스킬 21~26(방마다 쓰임 + 앵커 세 점, 큰 조각 우선, 한 돌 가족, 최대 3회 확인 바퀴). space-craft `measure` 는 편집기 시작 표시가 없는 `render/<맵>.clean.png` 를 따로 남겨 검수에 쓴다. 1배 확인 루프·독립 비평가 구현은 `openwiki/editor-ai-tools.md`.

## 손으로 짠 방 견본 (`interior-authored`, 2026-10-29)

예제 맵에 없거나 약한 용도를 기존 v5 기물만으로 짠 방 견본 43장(`classroom`·`general_store`·`laboratory`·`jail`·`chapel`·`tavern`·`inn_room`·`study`·`bedroom`·`living`·`weapon_shop`·`bakery_shop`·`flower_shop`·`tailor_shop`·`clinic_exam`·`nurse_station`·`morgue`·`attic` 등).

- **빌드·검사 파이프라인:** 원본 `scripts/content/interior-authored/rooms*.mts` → `bun scripts/content/interior-authored/build.mts` → `src/assets/interiorAuthoredRoomTemplates.json` (`templates.ts` 가 v5·plus 견본에 이어 붙임).
  - `lintTemplate` (그림 겹침 검사: 사양 `cells` 의 실제 그려지는 위 칸·벽면 두 줄까지 충돌 검출) + `lintReach` (문 칸에서 모든 바닥·기물 앞 도달, 문 위 두 줄·발깔개 오른쪽 비움) 통과 필수. `check.mts` 로 실제 짓기 검증.
- **조수 v2 연결 불변식:**
  - `layout.rooms[].template` 이 `authored-…` 인 방은 줄이기·빈 바닥 메우기·소금 변주(방 넓히기)를 건너뛴다. `KIND_WORDS`·`roomPurpose` 와 `interior.ts` `KIN` 묶음(선반·진열장·탁자·의자·침대 등)으로 중복 덧놓기를 막는다. `lab bench`(상용 IP 유사 공 그림)는 견본에서 제외.
  - **구역 묶음 덮기 (`coverZones` / `COVERING_USES`):** 감옥을 감방+복도로 쪼갠 요청은 1층을 `jail` 견본 하나로 합친다.
  - **한 게임 안 반복 금지 (`usedTemplates` · `rotateTemplate`):** `build_hand_interior_room` 이 남긴 `template:<id>` / `template:venue-<id>` 태그를 모아 같은 게임·같은 짓기 안에서 다른 견본을 순환 선택한다.
- **남은 기물 TODO (병실 `ward` 용):** 방 가운데 철제 병원 침대(바닥 기물)·링거 걸이·휠체어·들것·의료 카트·커튼 레일 칸막이·영안실 냉장 서랍장·철제 부검대(새 도트는 칩셋 하네스·3/4 관문 경유 필수; 그전까지 `horror-ward` 는 `modern_city` 병동 경로 사용).
