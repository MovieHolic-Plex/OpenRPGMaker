import { defineHarness } from "../_core/manifest";

export const BUILDING_GEN_HARNESS = defineHarness({
  id: "building-gen",
  aliases: ["building-kit"],
  title: "통합 조립형 3/4 건축 부품·다중 시공·번들 굽기 하네스 (building-gen / 별칭 building-kit)",
  summary:
    "18개 월드 잠금 팔레트 소형 건축 부품(P1~P10: 무먹테·16px/사선 이음·박공 골 ^·2층고 대형 포털·개방 통로·3/4 투영·접지 기단·윗구멍 굴뚝·통기둥)과 "
    + "8대 시공 토폴로지(중정·스카이브리지·비대칭탑·돌출포치·테라스·캐노피·아케이드·회랑, C1~C6 계단 오버바이트 연속성) 조립 엔진(harness/building-gen/) 및 "
    + "기존 building-kit Archetype×Kit 조합기(parts·combine·vqa)를 단일 진입점으로 통합하고, Track 1(oprn-store-pack/1)과 Track 2(번들 칩셋 시트 굽기 + 미참조 구형 건물 퇴역)를 구동한다.",
  scope: {},
  triggers: [
    "다양한 스타일·월드의 중·대형(M·L·XL) 고품질 건물을 조립형 건축 부품 타일셋과 다중 시공 토폴로지로 제작·검증·번들 굽기(`bake`) 및 구형 건물 퇴역을 수행할 때",
    "버들항 계열 4대 바이옴 부품(`parts`) 및 Archetype×Kit 자동 조합(`combine`·`vqa`, 레거시 별칭 `building-kit`)을 실행할 때",
    "조립 부품과 다중 토폴로지 복합 건물을 16×16 타일 해시 중복 제거 방식으로 `oprn-store-pack/1` 번들(`pack`) 또는 검수 시트(`sheet`)로 컴파일할 때",
  ],
  seed: "harness-data/building-gen/seed.json",
  doc: "openwiki/harnesses/building-gen.md",
  stages: [
    { id: "status", title: "통합 현황", summary: "서브레포(harness/building-gen) 13종 팔레트·20개 키트(116동) 및 Archetype×Kit 조합기 현황을 함께 출력한다." },
    { id: "topologies", title: "시공 토폴로지·역할 목록", summary: "8종 표준 시공 토폴로지와 모듈 부품 역할 규격을 출력한다." },
    { id: "init-kit", title: "키트 초기화", summary: "새 조립 건축 키트 폴더(<dir>/kit.json, parts/, assembled/)를 생성한다." },
    { id: "verify", title: "부품·단지 기계 관문", summary: "소형 부품 관문(P1~P10)과 단지 조립 관문(C1~C6: 체급·비상자·문접근·토폴로지·통기둥·계단 연속성)을 검사한다." },
    { id: "assemble", title: "다중 토폴로지 조립", summary: "kit.json 레시피대로 공유 부품을 16px 격자에 스탬핑해 복합 건물 PNG 와 보행 행렬을 생성한다." },
    { id: "sheet", title: "이중 검수판", summary: "3× 부품 도감(parts-qa.png)과 2× 인월드 접지·인물 스케일 검수판(compounds-qa.png)을 생성한다." },
    { id: "pack", title: "중복 제거 스토어 팩 컴파일", summary: "Track 1: 동일 (16×16 화소, 통행성, 레이어) 칸을 단일 타일 ID 로 합쳐 oprn-store-pack/1 번들을 컴파일한다." },
    { id: "bake", title: "번들 시트 굽기 & 구형 퇴역", summary: "Track 1 + Track 2: 등록된 모든 조립 키트를 번들 칩셋·간판·다이제스트에 굽고(pin_diffs=0) 미참조 구형 건물을 공격적으로 퇴역시킨다." },
    { id: "ledger", title: "이력 원장 갱신", summary: "seed.json 등록 키트의 부품·조립 건물 해시 및 타일 절감률을 harness-data/building-gen/ledger.json 에 기록한다." },
    { id: "parts", title: "레거시 부품 저작·점검 (building-kit)", summary: "4대 바이옴 부품 카탈로그 조회·팔레트·시드·후보 그리기·관문을 실행한다." },
    { id: "combine", title: "Archetype×Kit 조합기", summary: "8대 건축 그룹 카탈로그·200+ 자동 레시피 생성·빌드·검증을 실행한다." },
    { id: "vqa", title: "시각 검수·선택·3/4 관문", summary: "Archetype×Kit 시트·마감·독립 Opus 검수·사람 선택·3/4 관문을 실행한다." },
    { id: "test", title: "자체 시험", summary: "harness/building-gen/tests 와 src/harnesses/building-gen/tests 파이썬 단위 시험을 모두 실행한다." },
    { id: "sync", title: "서브레포 동기화", summary: "harness/building-gen/ 와 개별 저장소 MovieHolic-Plex/building-gen 동기화 상태(status|export|import)를 확인한다." },
  ],
  entrypoints: { cli: true, editorUi: false, assistantTool: false },
});
