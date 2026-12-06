import { defineHarness } from "../_core/manifest";

export const BUILDING_GEN_V2_HARNESS = defineHarness({
  id: "building-gen-v2",
  aliases: ["bgen-v2", "catalog100"],
  title: "2-Layer 모듈러 건축 카탈로그·공간감 규율·조수 보증 하네스 (building-gen-v2)",
  summary:
    "RPG 메이커 네이티브 2-Layer(lower 벽/지붕 + upper 투명 창/간판/천창 + 4프레임 문 개폐 메타) 기반 100+종 모듈러 건물 카탈로그를 제작·검증·번들 굽기하는 v2 하네스. "
    + "5대 공간감 규율(SD1 매스 전후 오프셋 ±1~2칸·SD2 지붕색/창격자 통일·SD3 진짜 3/4 볼륨·SD4 026 평지붕/단차 플래그십·SD5 조수 탐색/다실 실내 보증)을 강제한다.",
  scope: {},
  triggers: [
    "2-Layer 모듈러 방식(lower+upper 중복 제거 타일, 4프레임 문 애니메이션)으로 버들항·중세·항구·성채 건물 유형을 대량 제작·개선할 때",
    "026 스타일 평지붕·단차 매스·U자 중정·쌍박공 등 공간감(SD1~SD5)이 강화된 건축 카탈로그를 추가·검증할 때",
    "구워진 모듈러 건물 킷이 AI 조수(askedBuildingKits·bboxVillage·kitServesBuilding·beodeulInteriorTiers·entranceTiles)에서 100% 작동하는지 자동 검증할 때",
  ],
  seed: "harness-data/building-gen-v2/seed.json",
  doc: "openwiki/harnesses/building-gen-v2.md",
  stages: [
    { id: "status", title: "v2 카탈로그 현황", summary: "등록된 모든 2-Layer 모듈러 카테고리 팩·신규 파츠·고유 타일 압축률 및 번들 탑재 수를 출력한다." },
    { id: "inventory", title: "공용 파츠 인벤토리 갱신", summary: "parts·parts_v2·modular_styles·arch_types·catalog100 의 검증된 16px 파츠 전체 목록을 _part_inventory.txt 로 갱신한다." },
    { id: "build", title: "카테고리 빌더 실행", summary: "지정(--pack <slug>) 또는 전체 카테고리 빌더 스크립트를 실행해 2-Layer 프리뷰·GIF·QA 시트·pack_spec.json 을 생성한다." },
    { id: "verify", title: "기계·팔레트·공간감 관문", summary: "모든 카테고리 팩의 잠금 팔레트(pv=0·av=0·#000000=0), 개구부 겹침(0), 2-Layer 무손실(pixelDiff=0), 출입구·메타 무결성을 검사한다." },
    { id: "bake", title: "2-Layer 번들 굽기 (pinDiff=0)", summary: "모든 등록 카테고리를 중복 제거 2-Layer 타일과 입구 전용 슬롯으로 beodeul_city 번들에 굽고 오너 면제 영수증을 기록한다." },
    { id: "verify-assistant", title: "AI 조수 전수 연동 검증", summary: "실제 TypeScript 조수 모듈(kitTier·beodeulAskedBuildings·bboxVillage·tierPlan·sharedDesignCatalog)로 전 건물 탐색·배치·다실 실내 연결·입구 충돌 0을 검증한다." },
  ],
  entrypoints: { cli: true, editorUi: false, assistantTool: false },
});
