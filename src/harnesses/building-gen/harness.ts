import { defineHarness } from "../_core/manifest";

export const BUILDING_GEN_HARNESS = defineHarness({
  id: "building-gen",
  title: "조립형 3/4 중·대형(L·XL) 건축 부품 타일셋 & 다중 시공 하네스 (서브레포)",
  summary:
    "모노레포 사본 harness/building-gen/ (동기화 npm run building-gen:sync)을 통해 "
    + "16px 격자 소형 건축 부품(가로 지붕·박공 정면·골 ^ 이음·다층 벽·2층고 대형 문·구름다리·필로티·축대 계단·옥상 크라운)을 검증(P1~P6)하고, "
    + "8종 이질 시공 토폴로지(중정·스카이브리지·비대칭탑·돌출포치·테라스·캐노피 등, C1~C4)로 L·XL 복합 건물을 조립하며, "
    + "16×16 타일 해시 중복 제거 방식으로 oprn-store-pack/1 번들을 컴파일한다.",
  scope: {},
  triggers: [
    "9×8 이상의 중·대형(L·XL) 건물·궁궐·성채·종합병원·학교·길드 본부를 평면 통짜 그림 없이 조립 가능한 부품 타일셋 기반으로 제작·시공할 때",
    "장르별 잠금 팔레트(pv=0)·무먹테 재질 명암(P2)·지붕 골(^) 물리 결합(P4)·2층고 대형 포털(P5)·구름다리/필로티 통로(P6) 기계 관문을 검증할 때",
    "조립 부품과 다중 토폴로지 L·XL 복합 건물을 타일 중복 없이 oprn-store-pack/1 로 패킹하거나 검수 시트(sheet)를 뽑을 때",
  ],
  seed: "harness-data/building-gen/seed.json",
  doc: "openwiki/harnesses/building-gen.md",
  stages: [
    { id: "status", title: "현황", summary: "서브레포(harness/building-gen) 팔레트·레퍼런스·등록된 조립 키트 및 토폴로지 현황을 출력한다." },
    { id: "topologies", title: "시공 토폴로지·역할 목록", summary: "8종 표준 L·XL 시공 토폴로지와 24종 모듈 부품 역할 규격을 출력한다." },
    { id: "init-kit", title: "키트 초기화", summary: "새 조립 건축 키트 폴더(<dir>/kit.json, parts/, assembled/)를 생성한다." },
    { id: "verify", title: "부품·단지 기계 관문", summary: "소형 부품 관문(P1~P6: 팔레트·무먹테·이음매·골·대형문·통로)과 단지 관문(C1~C4: 체급·비상자·문접근·토폴로지 다양성)을 검사한다." },
    { id: "assemble", title: "다중 토폴로지 조립", summary: "kit.json 레시피대로 공유 부품을 16px 격자에 스탬핑해 L·XL 복합 건물 PNG 와 보행 행렬을 생성한다." },
    { id: "sheet", title: "이중 검수판", summary: "3× 부품 도감(parts-qa.png)과 2× 인월드 접지·인물 스케일 검수판(compounds-qa.png)을 생성한다." },
    { id: "pack", title: "중복 제거 스토어 팩 컴파일", summary: "동일 (16×16 화소, 통행성, 레이어) 칸을 단일 타일 ID 로 합쳐 oprn-store-pack/1 번들을 컴파일한다." },
    { id: "bake", title: "번들 시트 굽기 & 구형 퇴역", summary: "등록된 모든 조립 키트를 번들 칩셋(Track 2)·스토어 팩(Track 1)·다국어 간판에 굽고 미참조 구형 건물을 공격적으로 퇴역시킨다." },
    { id: "ledger", title: "이력 원장 갱신", summary: "seed.json 등록 키트의 부품·조립 건물 해시 및 타일 절감률을 harness-data/building-gen/ledger.json 에 기록한다." },
    { id: "test", title: "자체 시험", summary: "harness/building-gen/tests 파이썬 단위 시험을 실행한다." },
    { id: "sync", title: "서브레포 동기화", summary: "harness/building-gen/ 와 개별 저장소 MovieHolic-Plex/building-gen 동기화 상태(status|export|import)를 확인한다." },
  ],
  entrypoints: { cli: true, editorUi: false, assistantTool: false },
});
