# object-gen-v2 — Carbon Medium 1-Pass 3/4 오브젝트 서브레포 하네스

> **권장 모델 경고:** `gemini-4-carbon` (`thought_level: "medium"`) 전용 설계다. 다른 모델이나 낮은 추론 설정으로 실행하면 평면 `fillRect` 직사각형과 검은 외곽선 상자로 급격히 퇴행한다.

## 1. 서브레포 구조와 양방향 동기화 (`2026-11-28`)

`object-gen-v2`는 `object-gate`(`scripts/object-gate-sync.mjs`) 및 `gen-kits`(`scripts/gen-kits-sync.mjs`)와 동일한 **모노레포 내장 사본 + 비공개 개별 저장소 양방향 동기화** 방식으로 작동한다.

| 구분 | 경로 / 명령 | 역할 |
|---|---|---|
| **개별 정본 저장소** | `MovieHolic-Plex/object-gen-v2` (`~/object-gen-v2`, 비공개) | 독립 실행·외부 프로젝트 재사용 가능한 Python 패키지 |
| **모노레포 서브레포 사본** | `harness/object-gen-v2/` (`scripts/oss/publicSet.mjs` 공개 제외) | 모든 워크트리·에이전트가 별도 클론 없이 즉시 실행하는 바이트 동일 사본 |
| **양방향 동기화** | `npm run object-gen-v2:sync -- status \| export [--push] \| import` | `harness/object-gen-v2/` ↔ `~/object-gen-v2` 3-way git blob 동기화 |
| **버전 고정 & 계약 검증** | `tiledata/gen-kits.lock.json` (`kits["object-gen-v2"]`) · `npm run gen-kits:sync` | CLI 동사(`verify`, `sheet`, `pack`, `init-batch`)·`oprn-store-pack/1` 스키마·지시문 지문 추적 |
| **하네스 CLI** | `npm run harness -- object-gen-v2 <단계>` | `status` · `init-batch` · `verify` · `verify-terrain` · `terrain` · `sheet` · `pack` · `ledger` · `test` · `sync` |
| **스킬** | `assistant-skills/object-gen-v2/SKILL.md` (`references/terrain.md`) | 코딩 에이전트 및 조수 스킬 번들(`assistantSkills.json` · `assistantSkillParts.json`) |

## 2. 실행 흐름 (`npm run harness -- object-gen-v2`)

1. **배치 초기화:** `npm run harness -- object-gen-v2 init-batch tiledata/<테마>/<배치명>`
2. **Carbon Medium 1-Pass 병렬 저작 (`v3.1` 컨텍스트 하드캡 + Derek Yu 도트 조형 5법칙 + 장르별 전용 팔레트 잠금, `2026-12-13`):** 1회용 백지 워커 1명당 소·중형(`≤32×48`) **최대 3~4종**, 대형·군상·거목(`≥48×48`) **최대 1~2종**만 배정한다(8~10종 대형 스크립트 영구 금지). 워커는 `harness-data/object-gate/view34-pairs.png`(8쌍 실물 도트) + `harness/object-gen-v2/references/` 골드 앵커 2~3장 + **해당 장르 전용 잠금 팔레트**(`harness/object-gen-v2/palettes/{hunter-gate,gothic-manor,occult-zombie,murim-wuxia,farm-valley,wasteland-ruins,pirate-isles,prehistoric,sengoku-edo,sky-island,snow-north,fable-city}.json` — 타 장르에 `fable-city.json` 강제 황변 금지!) + **Derek Yu 도트 조형 5법칙**(① 3D 점토 덩어리 & 실눈 테스트 / 베개 음영·막대사탕 도형·밴딩 금지 ② 재질당 3~4단 뚜렷한 명도 단차 ③ `≥2~5px` Chunky Pixels 법칙 — 1px 실가지/실뿌리 금지 ④ `3~8px` 연속 클러스터 우선 & **`1px` 점묘 디더링/난수 가루 금지** ⑤ 양지 `Sel-Out` & 계단 깨짐 Jaggies 제거)을 읽고 단일 Python(Pillow) 스크립트로 1배율 PNG 생성 후 즉시 종료한다.
3. **기계 관문 (`verify`) 및 4개 격리 Hydrogen 4 `2×2` 눈금자 VQA:** `npm run harness -- object-gen-v2 verify tiledata/<테마>/<배치명>/pieces` — 16px 격자 배수, `palette_violations == 0`, `alpha_violations == 0` (`0` 또는 `255`), `pure_black == 0`(`#000000` 금지), `OKLab ΔL` 폭 및 인접 화소 평균 대비(`adj`) 검증 뒤, 장당 최대 **4개 오브젝트**의 `2×2` 좌측 픽셀 행 눈금자 + `1×` 실배율 시트를 조립해 시트마다 독립 백지 `gemini-4-hydrogen (medium)` VQA(차량/잔해 포함 시 Type-C 포터 차량 앵커 동반)를 거친다. FAIL 품목은 기존 코드를 보지 않는 새 백지 워커가 1~2종 단위로 Fresh Redraw 후 A/B 검증을 통과해야 채택한다.
   - **도시(Modern City) 차량·가로수·건물 스탠다드 (`2026-11-30`):** 골드 앵커 5종(`mc-prop-kr-porter-blue-r` `5×2` · `mc-prop-kr-porter-nose` `2×3` · `mc-c-city-tree-keyaki` `3×4` · `mc-bld-kr-cafe` `4×6` · `mc-bld-kr-cinema` `6×9`)을 기준으로 삼는다. `verify --urban-class`(`car-side=4×2`, `car-nose=2×3`, `truck-side=5×2`, `truck-nose=2×3`, `bus-side=6×2|7×3`, `bus-nose=2×4`, `tree-sidewalk=2×3`, `tree-boulevard=3×4`)는 차량·가로수의 타일 격자 치수(`footprint`)만 기계 강제하며, 막대사탕 원형 수관·구형 무간판 평면 도형 상자·찌그러진 소형 간판 같은 형태·파사드 결함은 4단계 `sheet` 4배율 시각 검수에서 판별해(`12~15px` 파시아 안 `9×10` 또렷한 한글 간판 기준) 재실행한다.
   - **지형·실내 바닥·액체(`"place": "ground"`) 공유 이음매·광류 동기화 및 적대적 VQA 1-Cycle 관문 (`2026-12-01` 강화):** 기물용 고대비 램프(`steel[1..6]`, `wood[0..5]` 등 총 `ΔL 55~80`)나 `sin/cos` 수식 등고선 아메바 얼룩·4× 축소 테두리(`_make_calm_16`)·초록 잔디 테두리 박제를 영구 금지한다. 모든 `64×64` 원판은 `16`개 부속 칸(`b00..b15`)이 16px 주기 경계 화소를 정확히 공유해 변·모서리 칸(`m!=255`, `b00` 1:1 원본 배율)과 몸통 칸(`m==255`)이 액자 단절 없이 이어져야 하며(`objectgen_v2.terrain.verify_shared_seam_64`), 수역·용암·산성 수조 등 멀티프레임 액체는 기계 시간축 관문(`verify_liquid_sequence_64`, `--liquid` 또는 매니페스트 액체 항목)에서 공급된 시퀀스의 모든 연속 프레임 전이(`f0→f1 … f{N-1}→f0`)에 대해 루프 종단 연속성(`loop_wrap_ratio` `0.65~1.32`)·테두리 대 중심 활동량 일치(`inner_border_motion_ratio <= 1.55`)·동일 로컬 화소 영역 기준 호안(`b00`) 대 중심(`b01..b15`) 수평 광류 벡터 동기화(`max_flow_delta <= 1`, 역방향 스냅 0회)를 전수 검사한다. 생성 뒤에는 풀밭·석재 이중 배경 + 4×3 수조 최대 8패널 샘플 프레임 스트립(`render_dual_context_qa_card`: `nf <= 8`이면 `0..nf-1` 전 프레임, `nf > 8`이면 초반 연속 전이 `0, 1, 2, 3` + 중복 없는 내부 샘플 3장 + 종단 래핑 확인용 `nf - 1` — 예: 12프레임은 `0, 1, 2, 3, 5, 7, 9, 11` 표본 시각 점검이며 비연속 구간 전이는 위 `verify_liquid_sequence_64`가 전수 검증)을 뽑아 독립 `gemini-4-carbon (medium)` 적대적 VQA 1-Cycle 검수·재작화를 거치고 해시 결박 영수증(`verify-terrain --require-vqa`)을 통과해야만 번들에 굽는다.
4. **4배율 검수판 (`sheet`):** `npm run harness -- object-gen-v2 sheet tiledata/<테마>/<배치명>/pieces --out tiledata/<테마>/<배치명>/qa --html` — 4배율 라벨 시트에서 시각 결함이 있는 항목만 선별 재실행.
5. **패키지 컴파일 (`pack`) · 이력 원장 (`ledger`) · 번들 굽기:** `npm run harness -- object-gen-v2 pack tiledata/<테마>/<배치명>/spec.json --out <dist>` 로 `oprn-store-pack/1` 생성 후 `npm run harness -- object-gen-v2 ledger` 로 `harness-data/object-gen-v2/ledger.json` 에 화소 해시·생성 스크립트·사양 원문을 기록한다. 번들 시트(`public/assets/...`)에 구울 때는 `object-gate` 출구 규칙(`Opus 최종 판정` / `사람 허용` / 오너 명시 시 `owner-waive`)을 거치며, `bake_wz.py`·`bake_gm.py`·`bake_se.py` 재굽기 시에도 각 테마의 `object-gen-v2` 오버레이(`RoomSpec` 포함)가 자동 연쇄 적용된다.

## 3. 수록 배치 현황 (`harness-data/object-gen-v2/seed.json`, 총 153배치 · 7,219종 — 주요 수록 발췌)

| 배치 ID | 경로 | 수량 | 번들 / 패키징 상태 |
|---|---|---:|---|
| `pcbang-ogv2` | `tiledata/modern-city/pcbang-ogv2/` | 25 | `oprn-store-pack/1` + `modern_city` 번들 (`mc_pcbang`, 3/4 관문 미통과 — 오너 면제) |
| `modern-city-ogv2-wave-all` | `tiledata/modern-city/ogv2-wave-all/` | 42 | `oprn-store-pack/1` + `modern_city` 번들 (`mc_kbbq`·`mc_pocha`·`mc_bunsik`·`mc_coin_karaoke`·`mc_studycafe`·`mc_jjimjilbang`, 3/4 관문 미통과 — 오너 면제) |
| `modern-city-ogv2-wave2-mci` | `tiledata/modern-city/ogv2-wave2-mci/` | 24 | `oprn-store-pack/1` + `modern_city` 공용 기본 가구(`mci-*`) 24종 교체(기존 칸 해시 불변, 3/4 관문 미통과 — 오너 면제) |
| `modern-city-ogv2-wave2-venues` | `tiledata/modern-city/ogv2-wave2-venues/` | 18 | `oprn-store-pack/1` + `modern_city` 번들 (`mc_olive_daiso`·`mc_hagwon`·`mc_board_escape`·`mc_kr_salon`·`mc_wedding_hall`·`mc_barracks_px`, 3/4 관문 미통과 — 오너 면제) |
| `modern-city-ogv2-kr-street` | `tiledata/modern-city/ogv2-kr-street/` | 12 | `oprn-store-pack/1` + `modern_city` 한국 거리 상가(`mc-bld-kr-*` 6채) 및 거리·골목 기물(`mc-prop-kr-*` 6종, 3/4 관문 미통과 — 오너 면제) |
| `genre-boost-ogv2` | `tiledata/genre-boost-ogv2/` | 6 | `oprn-store-pack/1` + 저밀도 테마 번들(`wasteland_ruins`·`sky_island`·`prehistoric`·`steampunk_city`·`gothic_manor`·`pirate_isles`, 3/4 관문 미통과 — 오너 면제) |
| `murim-ogv2` | `tiledata/murim-ogv2/` | 6 | `oprn-store-pack/1` 컴파일 완료 (무림 객잔·무관 기물) |
| `farm-ogv2` | `tiledata/farm-ogv2/` | 6 | `oprn-store-pack/1` + `atlas_biome_interior` 번들 편입 (3/4 관문 미통과 — 오너 면제) |
| `special-ogv2` | `tiledata/special-ogv2/` | 6 | `oprn-store-pack/1` + `sf_station`·`gothic_manor`·`modern_city` 번들 편입 (3/4 관문 미통과 — 오너 면제) |
| `ogv2-phase1-kr-blds` | `tiledata/modern-city/ogv2-phase1-kr-blds/` | 60 | `oprn-store-pack/1` + `modern_city` 한국 주거·상가·공공·랜드마크 건물 60동 (3/4 관문 미통과 — 오너 면제) |
| `ogv2-phase2-kr-complete` | `tiledata/modern-city/ogv2-phase2-kr-complete/` | 60 | `oprn-store-pack/1` + `modern_city` 한국 건물 59/59 완결·옥상·도로데칼·지하철·차량 60종 (3/4 관문 미통과 — 오너 면제) |
| `ogv2-phase3-campus` | `tiledata/modern-campus/ogv2-phase3-campus/` | 60 | `oprn-store-pack/1` + `modern_campus` 한국 고교·대학 건물·특별실(`RoomSpec`)·대동제 60종 (3/4 관문 미통과 — 오너 면제) |
| `ogv2-phase4-jp` | `tiledata/jp-city/ogv2-phase4-jp/` | 60 | `oprn-store-pack/1` 전용 컴파일 (가나 간판 점포·신사·전봇대/전선·노측대/주황30 노면표시 60종, 번들 미반영) |
| `historical-ogv2-phase5` | `tiledata/historical-ogv2-phase5/` | 48 | `oprn-store-pack/1` + `sengoku_edo` 36종(`RoomSpec` +18)·`desert_east` 12종 (3/4 관문 미통과 — 오너 면제) |
| `murim-ogv2-p5` | `tiledata/murim-ogv2-p5/` | 12 | `oprn-store-pack/1` 전용 컴파일 (무림 문파·객잔·장경각·연단로 12종, 번들 미반영) |
| `scifi-ogv2-phase6` | `tiledata/scifi-ogv2-phase6/` | 60 | `oprn-store-pack/1` + `wasteland_ruins` 20·`steampunk_city` 20·`sf_station` 20 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-ogv2-phase7` | `tiledata/fantasy-ogv2-phase7/` | 60 | `oprn-store-pack/1` + `wizarding_world` 15(`RoomSpec` 개통)·`gothic_manor` 15(`RoomSpec` 개통)·4대 모험 바이옴 30 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-280-track1-interior` | `tiledata/fantasy-ogv2-280/track1-interior/` | 90 | `oprn-store-pack/1` + `atlas_biome_interior`·`handInteriorSpec.json` 왕궁·길드·주점·연금서재·대장간·대성당 90종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-280-track2-beodeul-outdoor` | `tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/` | 70 | `oprn-store-pack/1` + `beodeul_city` 야외 광장·노점 6종·성곽 방어물·야영지/성소(`bd-v8-out-*`) 70종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-280-track3-desert` | `tiledata/fantasy-ogv2-280/track3-desert/` | 20 | `oprn-store-pack/1` + `desert_east` 바자르·궁전·사막 유적(`de-ogv2-*`) 20종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-280-track3-wizarding` | `tiledata/fantasy-ogv2-280/track3-wizarding/` | 20 | `oprn-store-pack/1` + `wizarding_world` 마법학교 실내 12(`RoomSpec` +12)·야외 8(`wz-ogv2-*`) 20종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-280-track3-pirate` | `tiledata/fantasy-ogv2-280/track3-pirate/` | 20 | `oprn-store-pack/1` + `pirate_isles`(`pirate-isles.json`) 해적 부두·보물동굴(`pi-ogv2-*`) 20종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-280-track3-gothic` | `tiledata/fantasy-ogv2-280/track3-gothic/` | 20 | `oprn-store-pack/1` + `gothic_manor`(`gothic-manor.json`) 대저택 실내 10(`RoomSpec` +10)·묘지 10(`gm-ogv2-*`) 20종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-280-track4-dungeon` | `tiledata/fantasy-ogv2-280/track4-dungeon/` | 40 | `oprn-store-pack/1` + `beodeul_city` 던전·보스 봉인·유물·함정/기믹(`bd-v8-dng-*`, 이벤트 피커 호환) 40종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-340-t5-snow` | `tiledata/fantasy-ogv2-280/track5-snow/` | 20 | `oprn-store-pack/1` + `snow_north`(`snow-north.json`) 북방 설원·바이킹·드워프 서리 대장간(`sn-ogv2-*`) 20종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-340-t6-sky` | `tiledata/fantasy-ogv2-280/track6-sky/` | 20 | `oprn-store-pack/1` + `sky_island`(`sky-island.json`) 천공 부유섬·구름 성소·비공정(`si-ogv2-*`) 20종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-340-t7-prehistoric` | `tiledata/fantasy-ogv2-280/track7-prehistoric/` | 20 | `oprn-store-pack/1` + `prehistoric`(`prehistoric.json`) 원시 거석·매머드 부족·공룡 밀림(`ph-ogv2-*`) 20종 (3/4 관문 미통과 — 오너 면제) |
| `fantasy-ogv2-gemination-*` | `tiledata/fantasy-ogv2-gemination/<회차>/` | 4257 | `oprn-store-pack/1` 전용 (Gemination 경유 Carbon 연속 회차 92개, object-gate workshop 적대적 VQA 통과분만, 번들 미반영) |
