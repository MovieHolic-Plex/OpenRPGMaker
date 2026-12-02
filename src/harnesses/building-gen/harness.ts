import { defineHarness } from "../_core/manifest";

/**
 * 통합 건물 생성 하네스 (`building-gen`, 레거시 별칭 `building-kit`).
 *
 * OPRN 5대 `*-gen` 라인업(`tile-gen` · `object-gen-v2` · `char-gen-v2` · `face-gen` · `building-gen`)의 건물 축.
 * 4대 핵심 개념(Kit · Archetype · Blueprint · Pack)으로 부품 저작(`parts`), Archetype×Kit 대량 조합(`combine`),
 * 적대적 VQA·사람 선택(`vqa`), 스토어 팩 컴파일(`pack`, `oprn-store-pack/1`)을 단일 진입점으로 묶는다.
 *
 * 기존 `building-kit` 명령(`palette`·`validate`·`list`·`draw`·`dry`·`gate`·`assemble`·`finish`·`review`·`sheet`·
 * `pick`·`reject`·`objgate`·`village`·`projection`·`status`)은 `building-gen`과 `building-kit` 별칭 양쪽에서
 * 그대로 호환 실행된다.
 */
export const BUILDING_GEN_HARNESS = defineHarness({
  id: "building-gen",
  aliases: ["building-kit"],
  title: "통합 건물 부품·조합 생성 (building-gen / 구 building-kit)",
  summary:
    "버들항 계열(oprn-atlas) 16px 3/4 탑뷰 건물을 Kit(잠긴 팔레트 + 71+ 재사용 건축 부품) · Archetype(구조 덩어리 원형) · "
    + "Blueprint(Archetype×Kit×개구부 레시피) · Pack(oprn-store-pack/1) 4단 파이프라인으로 제작한다. "
    + "단일 진입점 `npm run harness -- building-gen <parts|combine|vqa|pack|status>` 로 부품 도트 저작, 64채 기준셋 및 200+ 자동 조합·조립·"
    + "램프 보존 그림자·기계 관문(A1~A16 + pv/av/blk/hole=0), 독립 VQA·시트·사람 선택, 스토어 팩 컴파일을 모두 수행한다. "
    + "기존 `building-kit` ID와 모든 레거시 단계는 100% 호환 별칭으로 유지된다.",
  scope: {},
  triggers: [
    "버들항 계열 4대 바이옴(중세 판타지 왕국·버들항 귀족·사막 오아시스·설원 북방)의 건물 부품(지붕·벽·창·문·2×2/3×2/3×3 대형 개구부·층 띠·기단·탑)을 새로 그리거나 확장할 때 (`parts`)",
    "이미 있는 71+ 건축 부품을 Archetype×Kit 조합으로 수십~수백 채 RPG 건물(64채 기준셋 · 200+ 자동 조합)로 계획·조립·검증할 때 (`combine`)",
    "조립된 건물에 독립 VQA 시트 생성·마감·사람 선택(pick/reject)·마을 배치·3/4 관문(object-gate kind structure)을 적용할 때 (`vqa`)",
    "검증 통과한 건물 묶음을 에디터 공방·스토어용 표준 `oprn-store-pack/1` 팩(manifest.json + blobs + structureKits)으로 컴파일할 때 (`pack`)",
    "기존 버들항 건물 원본의 국소 보정에는 쓰지 않는다 — beodeul-architecture / beodeul-building-review",
  ],
  seed: "harness-data/building-gen/seed.json",
  doc: "openwiki/harnesses/building-gen.md",
  stages: [
    {
      id: "status",
      title: "통합 현황",
      summary: "4대 바이옴 부품 수(71+ 확장 키트 + 기본 판), 64채 기준셋, 조합기 용량, 기존 building-kit 판/검수/pick 현황을 한눈에 보고한다.",
    },
    {
      id: "parts",
      title: "부품 저작·점검 (Kit)",
      summary: "부품 카탈로그 조회(`parts list`), 팔레트 잠금(`parts palette`), 시드 점검(`parts validate`), 후보 그리기(`parts draw`/`dry`), 기계 관문(`parts gate`), 박공 투영 안내도(`parts projection`).",
    },
    {
      id: "combine",
      title: "Archetype×Kit 조합·조립 (Blueprint)",
      summary: "8대 건축 그룹·키트 카탈로그(`combine catalog`), 규칙 기반 200+ 자동 레시피 생성(`combine plan`), 1×/2× 조립 + 램프 보존 그림자 + A1~A16·화소 무결성 검사(`combine build`), 출력물 검증(`combine verify`).",
    },
    {
      id: "vqa",
      title: "시각 검수·선택·3/4 관문",
      summary: "조립 건물 2×/4× 검수 시트·HTML 갤러리 생성(`vqa sheet`), 손 마감(`vqa finish`), 독립 Opus 검수(`vqa review`), 사람 선택(`vqa pick`/`reject`), 마을 배치(`vqa village`), 3/4 관문 영수증(`vqa objgate`).",
    },
    {
      id: "pack",
      title: "스토어 팩 컴파일 (Pack)",
      summary: "검증 통과한 `combine build` 건물 1× PNG와 `walkGrid`/`door` 메타데이터를 표준 `oprn-store-pack/1` 폴더(manifest.json + blobs + structureKits)로 컴파일한다. 공식 번들·스토어 출구에는 `object-gate` 정책이 그대로 적용된다.",
    },
  ],
  entrypoints: { cli: true, editorUi: false, assistantTool: false },
});
