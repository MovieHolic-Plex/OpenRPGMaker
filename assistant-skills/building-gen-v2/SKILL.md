---
name: building-gen-v2
description: "Author 2-Layer RPG Maker modular building catalogs (lower intact walls/roofs + upper transparent windows/signs/overlays + 4-frame animated doors) with enforced 3/4 spatial-depth laws (mass baseline offsets, 026 flat-roof & stepped-mass flagship tier, roof palette cohesion) and guaranteed AI Assistant (조수) discovery & multi-room interior wiring via `npm run harness -- building-gen-v2`. 권장 LLM: Carbon (gemini-4-carbon, medium)."
---

# building-gen-v2 — 2-Layer 모듈러 건축 · 공간감 규율 · 조수 보증 하네스 스킬

`building-gen-v2` 는 `building-gen` v1 의 조립형 부품 엔진을 **진정한 RPG 메이커 2-Layer 모듈러 아키텍처 + 5대 공간감 규율(SD1~SD5) + 026 스타일 평지붕·단차 플래그십 계보 + AI 조수(Assistant) 전수 보증 파이프라인**으로 고도화한 표준 건축 제작 워크플로우다.

> **권장 제작 모델:** `gemini-4-carbon` (`thought_level: medium`, 카테고리별 병렬 위임)

---

## 1. 진입점 & 하네스 CLI

- **하네스 진입점:** `npm run harness -- building-gen-v2 <status|inventory|build|verify|bake|verify-assistant>`
- **공유 엔진:**
  - `harness/building-gen/building_gen/catalog100_lib.py` (`UnifiedPartLibrary`, `save_verified_part`, `emit_pack_outputs`, `compute_kit_tier`)
  - `harness/building-gen/building_gen/bake_catalog100.py` (2-Layer 중복 제거 번들 굽기, `pinDiffs=0`, 입구 타일 격리, 오너 면제 영수증)
- **시드 & 카탈로그:**
  - `harness-data/building-gen-v2/seed.json`
  - `tiledata/beodeul-city/bgen-v1/catalog100/_part_inventory.txt` (공용 검증 파츠 인벤토리)
  - `tiledata/beodeul-city/bgen-v1/catalog100/cat*/pack_spec.json`
- **잠금 팔레트:** `harness/building-gen/palettes/beodeul-city.json` (91색, `#000000` 0px, 이진 알파)

---

## 2. 5대 공간감·조형 규율 (SD1 ~ SD5 — 필수 준수)

사용자 시각 검수 피드백을 통해 확정된 핵심 조형 규칙이다.

### SD1. 매스 전후 오프셋(Mass Depth Offset, `±1~2`칸)
- **원형 망루·천문탑·첨탑(`044`), 고전 열주 포티코(`047`), 전면 현관 돌출부(`043`, `048`), 단차 날개(`026`)는 본채 바닥선(`y`)과 절대 일직선으로 맞추지 않는다.**
- 반드시 본채 대비 **전방(`+1~2`칸 남쪽) 또는 후퇴(`-1~2`칸 북쪽)** 오프셋을 주고, 매스가 만나는 수직 경계선에 수직 접합 그림자(`ao_seam_left/right_1x6`, `rd_ao_seam_right_1x2`, `rs_shadow_spire_seam_5h`)를 밀착 배치해 3/4 입체 공간감을 보장한다.

### SD2. 지붕 색 통일 & 창문 격자 정렬 (Roof & Grid Cohesion)
- 하나의 건물에 속한 본채 지붕·박공·전면 현관 지붕은 **단일 재질 팔레트(또는 의도된 주/부 대비)**로 통일한다. 주황 기와 박공 양옆으로 청석 지붕 띠가 삐져나오는 식의 이질적 색 충돌(`048` 구버전 결함)을 엄격히 금지한다.
- 1층·2층 창문은 동일한 수평 층선(`y`)과 수직 기둥 축(`x`) 위에 정돈하며, 문·창문 경계 중첩(`C_NO_OPENING_OVERLAP == 0`)을 기계적으로 검증한다.

### SD3. 진짜 3/4 탑뷰 볼륨 (True 3/4 Volume — 평면 피라미드 금지)
- 유리 온실·식물원·돔·파빌리온(`043`)도 일반 지붕(`tc_roof_hip`, `sl_roof_hip`)과 동일한 **완만한 상단 모서리 베벨(`~10px`)·수평 용마루 상판·처마 그림자·접지 석조 기단·전방 돌출 현관**을 지켜야 한다.
- 모서리를 25px 이상 과도하게 깎아 2D 정면 삼각 피라미드처럼 보이게 쌓는 구성을 금지한다.

### SD4. `026` 평지붕·단차 매스 플래그십 계보 (5대 골드 벤치마크)
사용자 최고 평가 5대 기준작을 1순위 레퍼런스로 삼는다:
1. **`026` 평지붕·단차 매스 (`c03_rooftop_beer_garden`, `cat11`, `cat12`) — 최우선 베스트**:
   - 테라스 가구로 꽉 채우지 않더라도 **깔끔한 평평한 지붕(석재 슬래브·청석/납 이음판·동판·부두 널판 평지붕 + 낮은 석재/벽돌 난간 + 1칸 처마 스커트)**으로 덮인 주 매스와 **1칸 후퇴·상승한 박공/평지붕 보조 매스**를 조합한다. 천창(`skylight`), 환기 큐폴라, 화물 도르래, 미니멀 페르골라 등 절제된 옥상 건축 요소만 허용한다.
2. **`050` U자 중정·2층 테라스 본관 (`c05_royal_academy_courtyard`)**: 좌우 전진 익랑 + 중앙 후퇴 포티코 + 포석 중정.
3. **`027` 쌍박공 대칭 여관 (`c03_riverside_twin_gable_inn`)**: 전방 쌍박공 날개 + 중앙 연결동 + 앞마당.
4. **`021` 동화풍 대형 앞박공 (`c03_storybook_country_inn`)**: 넓은 6w 백회 앞박공 + 화분창 + 측면 사다리 별채.
5. **`038` 본채+측면 개방 별채 공방 (`c04_leather_saddlery`)**: 주 작업동 옆 개방형 차양 작업 별채의 비대칭 실루엣.

### SD5. 진정한 2-Layer 모듈러 & AI 조수(Assistant) 100% 보증
- **2-Layer 분리**: `lower`(완전한 벽·지붕·평지붕 상판) + `upper`(투명 창문·간판·담쟁이·천창 오버레이), `pixelDiff == 0` 검증.
- **현실적 `24×32` 영웅 스케일 문**: `cavity_single_1x2` / `cavity_arch_2x2` / `cavity_double_2x2` + 닫힌 문 잎(`f0`) + 4프레임 개폐 스트립 메타(`doorEvents`).
- **입구 타일 격리 (`entranceTiles` 오탐 0건)**: 각 건물의 `parts[kind="entrance"]` 최하단 출입구 1~2칸만 건물 전용 `solid` 슬롯(`bd:m100:door:...`)에 배정해 공용 벽 타일이 가짜 문으로 오인되는 현상을 원천 차단한다.
- **중정·베란다 남향 접근로 자동 보행**: 문 바닥(`dy`)이 건물 최하단(`h-1`)보다 북쪽에 있는 U자 중정·베란다·돌출 망루 건물은 문 남쪽 접근 칸(`y > dy`)을 `passable`로 구워 플레이어와 `buildingEntrances()` 모두 막힘없이 통과하게 한다.
- **조수 전 경로 태그 규약**:
  - ID: `bd-bgen-m100-<kebab-slug>` (`-bgen-` 포함으로 `beodeulAskedBuildings.ts` 최우선 랭킹)
  - 태그: `building-gen`, `modular-100`, `layered-2l`, `검수 통과`, `tier:<small|medium|large|xlarge>`, `cat:<town|harbour|castle>`, `style:<halftimber|harbourstone|log|violetslate>`, `interior:<beodeulInteriorTiers kinds + assistant kinds>`, 한·영 검색 키워드.

---

## 3. 신규 카테고리 제작 절차 (Carbon Medium 병렬)

1. `npm run harness -- building-gen-v2 inventory` 로 최신 공용 파츠 목록(`_part_inventory.txt`)을 확인한다.
2. 카테고리별 빌더 스크립트 `scripts/content/beodeul-bgen-v1/catalog100/catXX_<slug>.py` 를 작성한다 (`cXX_` 고유 접두사 파츠 6~10종 + 5~10종 이질 실루엣 건물).
3. 스크립트를 실행해 `qa_10types.png` · `anim_featured.gif` · `pack_spec.json` 을 생성하고, **반드시 `read_file` 로 `qa_10types.png` 를 육안 검수**해 SD1~SD4 위반을 교정한다.
4. `harness-data/building-gen-v2/seed.json` 에 새 카테고리를 등록하고:
   - `npm run harness -- building-gen-v2 verify`
   - `npm run harness -- building-gen-v2 bake`
   - `npm run harness -- building-gen-v2 verify-assistant`
   - `npm run typecheck:app`
   순으로 전수 통과를 확인한다.
5. `object-gate` 출구 규칙에 따라 번들 굽기 시 오너 면제 영수증을 기록하고 보고에 `3/4 관문 미통과 — 오너 면제` 를 명시한다.
