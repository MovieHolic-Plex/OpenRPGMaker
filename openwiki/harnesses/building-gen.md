# building-gen — 조립형 3/4 중·대형(`L`·`XL`) 건축 타일셋 & 다중 시공 서브레포 하네스

> **조립식 건축 원칙 (`2026-12-07` 오너 확정):**
> - **모든 건물·건축 구조물(`S`·`M`·`L`·`XL` — 선실 선루·옥상 계단실·포장마차·소형 상점/민가부터 대형 랜드마크까지 전부):** 통짜 단일 PNG 오브젝트로 찍지 않고 **반드시 `building-gen` 조립식 건축 부품(`roof_l/mA/mB/r`, `wall_l/mA/mB/r`, `door/window/overlay` 등 16px 무이음 모듈)으로 제작**해, 개별 조립 부품과 타일 해시 중복 제거된 다중 폭·다중 토폴로지 조합본을 함께 번들에 굽는다.
> - **`object-gen-v2` 는 소품·가구·차량·가로수·울타리/난간·간판·지형 전용:** 건물이 아닌 독립 기물·지형에만 1-Pass 단품 작화를 쓴다.

## 1. 무엇을 통합했는가

`building-gen`(`harness/building-gen/`)은 저장소의 기존 건물·오브젝트 하네스 다섯 갈래의 검증 규칙을 하나의 파이프라인으로 합친 서브레포다.

| 출처 | 흡수한 핵심 규칙 |
|---|---|
| **`building-kit` (`r7/r8`)** | 가로 본채 지붕(`ridge_side`: `L·mA·mB·R`) + 남북 돌출 박공(`gable_front`) + 본채 지붕에 물리는 **대각선 골(`gable_valley ^`)** 결합 및 전진 날개 깊이 단차 |
| **`beodeul-massing` (36개 적대 검수)** | **내부 먹 윤곽 격자 금지**(`P2`: `interior_dark0_ratio <= 0.28`), 불규칙 마름돌 줄눈, `mA`·`mB` 비동일 반복 조각 강제(`P3`) |
| **`object-gen-v2`** | 12종 장르별 잠금 팔레트(`pv=0`), 이진 알파(`av=0`), 순흑 금지(`#000000=0px`), Carbon Medium(`gemini-4-carbon`, `medium`) 소형 조각(`1×1~6×3`칸) 1-Pass 작화 |
| **대형 입구 & 입체 연결체** | `24×32` 캐릭터를 압도하는 **2층고 광폭 대문(`4×3~6×3` = `64~96×48`px: 주칠 삼문·통유리 회전문 로비·응급실 돌출 차량 캐노피·방폭 벙커 게이트)** + **2층 구름다리/유리 스카이브리지**(하단 보행/차도 관통) + **1층 개방 필로티/아케이드** + **대계단 축대 테라스** |
| **타일 중복 제거 패커 & 다국어 간판** | 모든 `L`·`XL` 조립 단지와 개별 부품(`mod-*`)의 `(16×16 화소, 통행성, 레이어)` 동일 칸을 단일 타일 ID 로 인터닝해 **시트 타일 수 60~80% 절감** + `kitTier.ts`(`tier:large`/`tier:xlarge`) + 방식 1 픽토그램 현판(`parts.sign`, `ko/en/ja/zh`) 배선 |

## 2. 명령 체계 (`npm run harness -- building-gen`)

| 단계 | 명령 | 설명 |
|---|---|---|
| `status` | `npm run harness -- building-gen status` | 서브레포 팔레트(12종), 골드 레퍼런스, 등록된 조립 키트 현황 확인 |
| `topologies` | `npm run harness -- building-gen topologies` | 8종 표준 시공 토폴로지(`courtyard_u`, `skybridge_twin`, `asymmetric_tower_l`, `cruciform_portico`, `terrace_acropolis`, `canopy_annex`, `arcade_hall`, `cloister_quad`) 및 24종 부품 역할 출력 |
| `init-kit` | `npm run harness -- building-gen init-kit <폴더>` | `kit.json` + `parts/` + `assembled/` 스캐폴드 생성 |
| `verify` | `npm run harness -- building-gen verify <kit.json>` | 부품 기계 관문(`P1~P10`) + 단지 기계 관문(`C1~C8`) 일괄 검증 |
| `assemble` | `npm run harness -- building-gen assemble <kit.json>` | 스팬 매크로(`ridge_span`, `wall_span`, `band_span`, `gable_wing`) 및 부품 스탬프를 합성해 `assembled/*.png` 생성 |
| `sheet` | `npm run harness -- building-gen sheet <kit.json>` | 3× 부품 도감(`parts-qa.png`) + 2× 인월드 접지·인물 스케일 검수판(`compounds-qa.png`) 생성 |
| `pack` | `npm run harness -- building-gen pack <kit.json>` | Track 1: 타일 해시 중복 제거 `oprn-store-pack/1` 패키지(`dist-pack/`) 컴파일 |
| `bake` | `npm run harness -- building-gen bake` | Track 1 + Track 2: 모든 `seed.json` 키트를 번들 칩셋(`public/assets/...`)·간판·다이제스트에 굽고(`pin_diffs == 0`), 미참조 구형 건물을 공격적으로 퇴역(`retired-legacy-buildings.json`) |
| `ledger` | `npm run harness -- building-gen ledger` | `harness-data/building-gen/ledger.json` 해시·타일 절감 지표 갱신 |
| `test` | `npm run harness -- building-gen test` | 파이썬 단위 시험 실행 |
| `sync` | `npm run building-gen:sync -- status\|export\|import` | `harness/building-gen/` ↔ 외부 `~/building-gen` 바이트 동기화 |

## 3. 기계 관문 요약 (`P1~P10` · `C1~C8`)

- **`P1` 격자·팔레트·이진 알파:** 모든 부품은 16px 배수, 해당 장르 팔레트 위반 `0`, 반투명 `0`, `#000000` `0px`.
- **`P2` 무먹테 재질 명암:** 내부 불투명 화소 중 최암부(`ink[0]`/`kuro[0]`) 비율 `<= 0.28` — 기와·벽돌·석축 위 검은 격자선 도배 차단.
- **`P3` 가로 16px 연속 이음 & 변종 분리:** `roof_mid`·`wall_mid`·`band_mid` 좌우 경계 알파·휘도 연속성 검사 및 `mA != mB` 해시 분리 강제.
- **`P4` 박공 골(`^`) 기하 & 좌상단 광원:** `gable_valley` 상단 좌·우 귀퉁이 투명도 `>= 65%`(본채 지붕 투과) 및 좌측 사면 평균 휘도 `>=` 우측 사면 `+ 2.5`.
- **`P5` 대형 포털 최소 규격:** 일반 `portal >= 3×2`칸, 주출입구용 `grand_portal` / `canopy_portal >= 4×3`칸(`64×48`px 이상).
- **`P6` 스카이브리지·필로티 하부 개방:** `skybridge` 최하단 투명 통로 폭 `>= 24px`, `piloti_bay` 기둥 사이 개방 폭 `>= 16px`.
- **`P7` 3/4 오블리크 지붕·망루·첨탑 투영 (`radial_34` · `pavilion_34` · `hip_34`):** `radial_34`(원형 타원비 `ry/rx >= 0.42`, 처마 오버행 `>= 8px`, 360° 방사형 성가퀴·벽돌 옥상 노출), `pavilion_34`(사모지붕·큐폴라 좌우 수직 옆처마 `>= 8px` 및 오버행 `>= 8px`), `hip_34`(우진각 좌·우 끝 지붕 외곽 수직 옆처마 `>= 20px` 및 동·서 옆지붕 삼각면 노출) 검증으로 `0°` 정면 입면도 착시를 차단.
- **`P8~P10` 접지 기단 · 윗구멍 굴뚝 · 통기둥 무결성:** 1층 접지 석재 기단(`grounded: true`, `botLum <= 95`), 굴뚝 상단 테두리+연기구멍 노출(`P9`), 포치·캐노피 전경 통기둥(`P10 porch_column`: `th >= 3`, 연속 기둥줄기 `>= 38px`).
- **`C1~C8` 단지 조립 관문:** `kitTier.ts` 면적 일치(`C1`), 열린 중정·하늘·보행 통로 확보(`C2`), 남향 문 접근성(`C3`), 3종 이상 이질 토폴로지(`C4`), 기둥 상하단 처마·기단 직결(`C5`), 현관-계단 경계 그림자 단절 금지(`C6` Stair Overbite), 처마 아래 본관-첨탑/익랑 사이 수직 잔디 빈틈 차단(`C7` Vertical Wall-Seam Slit Gate), 기단 아래 전면 테라스·난간 공중 부양 가로 빈틈 차단(`C8` Terrace/Balustrade Contiguity Gate).

## 4. 번들·스토어 출구 규칙 (Track 1 & Track 2 전용)

- 구형 에디터 '공방' 경로는 완전히 폐기되었으며, 모든 건축 에셋은 **Track 1(`oprn-store-pack/1`)** 과 **Track 2(`public/assets/...` 번들 칩셋 시트)** 두 경로로만 배포된다. 공용 번들 시트 굽기나 스토어 게시 시에는 `object-gate` 규칙(`Opus 최종 판정` / `사람 허용` / 오너 명시 시 `owner-waive`)을 그대로 따른다.
