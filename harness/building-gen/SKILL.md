---
name: building-gen
description: "Author modular 16px-grid 3/4 architectural part kits (~18-30 small parts + monumental 2-storey portals + skybridges/piloti/terraces) and assemble diverse L/XL multi-topology RPG buildings via OpenRPGMaker's harness/building-gen (`npm run harness -- building-gen`). S/M(<=8x8)은 object-gen-v2 단품으로, L/XL(>=9x8) 대형 건물은 반드시 building-gen 조립형으로 제작한다. 권장 LLM: Carbon (gemini-4-carbon, medium)."
---

# building-gen — 조립형 3/4 중·대형(`L`·`XL`) 건축 타일셋 & 다중 시공 하네스 스킬

> **핵심 분업 원칙 (필수):**
> - **`S` (`3×4 ~ 5×6`) · `M` (`6×6 ~ 8×8`) 건물:** `object-gen-v2` 단품 스탬프로 제작한다(소형 화폭에서 밀도 최적).
> - **`L` (`9×8 ~ 14×11`) · `XL` (`15×12 ~ 24×18`) 대형 건물·랜드마크:** 거대 단일 PNG 를 한 번에 코드 루프로 찍으면 평면 정면 입면도(`flat_depth`)·벽지식 반복 슬롭으로 퇴행하므로 **절대 통짜로 그리지 않고 `building-gen` 조립형 부품 타일셋 + 다중 시공 토폴로지로 제작한다.**

## 진입점 & 명령

- **모노레포 서브레포:** `harness/building-gen/` (`MovieHolic-Plex/building-gen` ↔ `npm run building-gen:sync`)
- **잠금 팔레트 (12종):** `harness/building-gen/palettes/{fable-city,farm-valley,gothic-manor,hunter-gate,murim-wuxia,occult-zombie,pirate-isles,prehistoric,sengoku-edo,sky-island,snow-north,wasteland-ruins}.json`
- **골드 앵커:** `harness/building-gen/references/{manor,thouse,gatehouse,great-hall}.png`
- **하네스 CLI:**
  - `npm run harness -- building-gen status`
  - `npm run harness -- building-gen topologies`
  - `npm run harness -- building-gen init-kit <폴더>`
  - `npm run harness -- building-gen verify <kit.json>` (`P1~P6` 부품 관문 + `C1~C4` 단지 조립 관문)
  - `npm run harness -- building-gen assemble <kit.json>` (모듈 조합 PNG 및 보행 격자 생성)
  - `npm run harness -- building-gen sheet <kit.json> [--out <qa폴더>]` (3× 부품 도감 + 2× 인월드 스케일 검수판)
  - `npm run harness -- building-gen pack <kit.json> [--out <pack폴더>]` (16×16 타일 해시 중복 제거 `oprn-store-pack/1` 컴파일)
  - `npm run harness -- building-gen ledger` (`harness-data/building-gen/ledger.json` 해시 원장 갱신)
  - `npm run harness -- building-gen test`

## 6대 조립 건축 규칙 (기계 관문 `P1~P6` · `C1~C4` 강제)

1. **소형 고밀도 부품만 Carbon 1-Pass 로 작화 (`1×1 ~ 6×3`칸):**
   - 지붕(`roof_left/mid/right`), 남북 박공 날개(`gable_front`, `gable_slope`, **`gable_valley ^`**), 층별 외벽(`wall_left/mid/right`), 층간 코니스/눈썹처마(`band_*`), 창문(`window`), 옥상 상징 크라운(`crown`, `tower_top`)을 모두 `16×16 ~ 96×48`px 안의 선명한 소형 도트로 그린다.
2. **무먹테 재질 명암 (`P2_NO_INK_WALLPAPER`):**
   - 지붕 기와·벽돌·석축 내부에 `ink[0]`/`kuro[0]` 검은 격자선을 긋지 않는다(`interior_dark0_ratio <= 0.28`). 불규칙한 석재 길이(`6, 10, 8, 12px`)와 재질 램프 고유 단차(`ramp[1..5]`)로 조형하고, 반복 조각은 반드시 `mA`·`mB` 2종 이상 변주한다(`P3_SEAM_16`).
3. **박공 정면 & 골(`^`) 물리 결합 (`P4_VALLEY_GEOMETRY`):**
   - 앞으로 돌출된 날개 지붕은 세로 용마루 기준 **왼쪽 사면이 오른쪽 사면보다 밝아야 하며(`top-left light`)**, 본채 지붕과 만나는 `gable_valley` 조각은 `^` 접힘선 위 좌·우 귀퉁이를 투명하게 비워 본채 지붕 결 위에 빈틈없이 물리게 한다.
4. **캐릭터를 압도하는 2층고 대형 문·특수 연결체 (`P5_PORTAL_SCALE`, `P6_BREEZEWAY_CLEAR`):**
   - `L`·`XL` 건물에 오두막용 작은 문(`1×2`)만 달지 않는다. 반드시 `4×3 ~ 6×3`칸(`64~96×48`px — `24×32` 캐릭터 키의 1.5~2배!) 규모의 **`grand_portal` / `canopy_portal`**(주칠 삼문, 2층 통유리 아트리움, 응급실/호텔 돌출 차량 캐노피, 방폭 벙커 대문, 성문 아치)을 포함한다.
   - `skybridge`(2층 구름다리/유리 연결통로)와 `piloti_bay`(1층 기둥 회랑)는 하단 보행/차도 영역을 투명하게 뚫어 실제 맵 바닥 타일 위로 지나다닐 수 있게 한다.
5. **8종 이질 시공 토폴로지 강제 (`C2_NON_BOXY_MASSING`, `C4_TOPOLOGY_DIVERSITY`):**
   - 한 키트에 3채 이상 `L`·`XL` 건물을 정의할 때는 반드시 **서로 다른 3종 이상의 시공 토폴로지**를 섞어야 하며, 발자국 내 열린 중정·하늘·통로 비율이 `>= 10%`여야 한다(네모 상자 통짜 건물 자동 차단):
     - `courtyard_u`: `ㄷ`자 개방 중정 + 월대/계단 + 대형 삼문
     - `skybridge_twin`: 1층 관통 골목/도로 + 2층 구름다리/유리 브리지 쌍둥이 동
     - `asymmetric_tower_l`: 비대칭 `ㄱ`자 전진 날개 + 4~5층 고층 종루/천수각/시계탑
     - `cruciform_portico`: `凸`자 중앙 돌출 박공 대현관 + 측면 필로티
     - `terrace_acropolis`: 석축/화강암 옹벽 + 광폭 중앙 대계단 고저차 단지
     - `canopy_annex`: 고층 본관 + 남향 돌출 대형 차량/마차 캐노피 별관
     - `arcade_hall`: 1층 개방 주막/시장 기둥 아케이드 + 상층 대회당
     - `cloister_quad`: `ㅁ`자 사합원/수도원/캠퍼스 중정 회랑
6. **3/4 오블리크 지붕·망루·첨탑 3대 투영 관문 (`P7`: `radial_34` · `pavilion_34` · `hip_34`):**
   - **정면 입면도(`0°`) 착시 3종 금지:** (1) `／───＼` 꼴로 양옆 세로 처마 없이 끝나는 우진각 지붕(옆면 지붕 실종), (2) 좌·우 세로 처마 없이 1px 꼭짓점으로 끝나는 `△` 사모지붕·큐폴라, (3) 타원비가 얕거나(`ry/rx < 0.42`) 탑신과 폭이 같아 오버행이 없는 연필심 원뿔 첨탑·상판 잘린 원통 망루를 모두 금지한다.
   - **`radial_34` (원통 성가퀴 망루·원뿔 첨탑·돔):** 수평 원은 `ry/rx ≈ 0.48~0.75` 의 깊은 3/4 타원으로 투영하며, 오픈 성가퀴 망루는 `360°` 방사형 쐐기 성가퀴(윗면+북쪽 남향 내벽+남쪽 앞벽) + 움푹 파인 가로 벽돌 바닥과 북서 내벽 그림자 + 코벨 돌림띠를 갖추고, 첨탑·성가퀴 외경이 원통 탑신보다 `>=8px` 넓게 오버행해야 한다.
   - **`pavilion_34` & `hip_34` (사모지붕 망루·큐폴라·우진각 본채 지붕):** 좌·우 바깥 윤곽에 긴 수직 옆처마(`pavilion_34 >= 8px`, `hip_34 >= 20px`)와 안쪽 대각 추녀마루(`／`·`＼`)를 세워 동·서 옆면 지붕(가로 기와 결 `════` vs 정면 세로 골기와 `║║║║`)을 노출하고, 1층 개방 아케이드 내부 소품도 반드시 윗면(테이블 상판·상자 개구부·오크통 타원 뚜껑)과 후퇴하는 실내 바닥면을 그린다.
7. **타일 해시 중복 제거 패킹 & 방식 1 다국어 간판:**
   - `pack`은 모든 조립 단지(`L`·`XL`)와 개별 부품(`mod-*`)에서 동일한 `(16×16 화소, 통행성, 레이어)` 타일을 단일 ID 로 합쳐 시트 용량을 60~80% 절감하고, 무문자 픽토그램 현판 위에 `parts.sign` + 4개 국어(`ko/en/ja/zh`) 라벨을 배선한다.
8. **소형 조립형 스트리트 스톨·포장마차 키트 (`Stall Kit`, 2026-12-13 신설):**
   - `3×2` 이상 반복 배치되는 **포장마차·야타이·시장 노점·바자르 천막·축제 부스**는 단품 통짜 스탬프로 양산하지 않고 `pojangmacha-v2` 규격의 **2-Layer 조립형 스톨 키트**로 제작한다.
   - **`lower` 구조 뼈대**: 수직 처마 천막 지붕(`roof-l/mA/mB/r`, 0° 수직 옆선) + 매대 베이(`bay-l/mA/mB/r`) + 동/서향 세로 날개(`wing-l/r-top/mid/end`) + 야외 드럼통/좌석 모듈(`seat-table`)로 1자형·`ㄱ`자 코너·`ㄷ`자 야시장 골목·세로 골목길을 자유 조합한다.
   - **`upper` 100% 투명 업종 오버레이**: 뼈대를 건드리지 않고 투명 배경 위에 업종별 매대 소품(`ov-odeng`, `ov-grill`, `ov-curtain`, `ov-crate`, `ov-bungeoppang`, `ov-skewer`, `ov-ramen`, `ov-bazaar`)만 얹어 업종을 무한 스왑한다.
   - **워커 컨텍스트 상한**: 한 워커당 소형 부품 **4~6개** (또는 1키트 8~16부품 이하)로 제한한다.
