# building-gen-v2 하네스

> **스킬 문서:** [assistant-skills/building-gen-v2/SKILL.md](../../assistant-skills/building-gen-v2/SKILL.md)
> **시드 정본:** [harness-data/building-gen-v2/seed.json](../../harness-data/building-gen-v2/seed.json)
> **하네스 진입점:** `npm run harness -- building-gen-v2 <status|inventory|build|verify|bake|verify-assistant>`

## 1. 목적과 `building-gen` v1 대비 달라진 점

`building-gen-v2` 는 버들항 **1,000종(72팩 · 1,330+ 검증 파츠)** 2-Layer 모듈러 건물 카탈로그 제작·블라인드 적대적 시각 검수·AI 조수 연동 검증 과정에서 정립된 **차세대 표준 건축 하네스**다.

| 항목 | `building-gen` (v1) | `building-gen-v2` |
|---|---|---|
| 타일 구조 | 단층 평탄화 셀 + 중복 제거 | **진정한 RPG 메이커 2-Layer** (`lower` 완전 벽/지붕 + `upper` 투명 창/간판/천창 + 4프레임 문 메타) |
| 공간감 규율 | 토폴로지 8종·통기둥·계단 | **SD1~SD5 강제**: 망루·포티코·현관 `±1~2`칸 전후 오프셋, 지붕색/창격자 통일, 3/4 온실 볼륨 |
| 플래그십 계보 | 중정·구름다리·아케이드 | **`026` 평지붕·단차 매스**(깔끔한 평지붕 슬래브·난간 + 후퇴/상승 보조동) 1순위 계보 승격 |
| AI 조수 보증 | 태그·시트 굽기 | **`verify-assistant` 자동 게이트**: `isSeatableBuilding`·`bboxVillage`·`entranceTiles` 충돌 0·`beodeulInteriorTiers` 다실 매칭 100% |

## 2. 단계별 실행법

```bash
# 1) 현재 팩·파츠·번들 현황 조회
npm run harness -- building-gen-v2 status

# 2) 공용 16px 검증 파츠 인벤토리 갱신 (_part_inventory.txt)
npm run harness -- building-gen-v2 inventory

# 3) 특정 카테고리 또는 전체 빌더 재실행
npm run harness -- building-gen-v2 build --pack cat11_flatroof_civic_homes

# 4) 전수 기계 관문 검증 (pv=0, av=0, #000000=0, overlap=0, pixelDiff=0)
npm run harness -- building-gen-v2 verify

# 5) beodeul_city 번들 2-Layer 굽기 (append-only, pinDiffs=0, 오너 면제 영수증)
npm run harness -- building-gen-v2 bake

# 6) AI 조수 실코드 전수 검증 (탐색·배치·입구 격리·중정 보행·다실 실내)
npm run harness -- building-gen-v2 verify-assistant
```

## 3. 출구 정책 (`object-gate`)

`bake` 단계는 모든 구워진 건물의 화소 해시를 `harness-data/object-gate/waivers/owner-building-gen-catalog100-2026-12-06.json` 오너 면제 묶음으로 기록하고 `object_gate.refusal(..., kind="structure", context="bundle")` 통과를 확인한다. 보고 시 반드시 `3/4 관문 미통과 — 오너 면제` 를 함께 명시한다.
