import { defineHarness } from "../_core/manifest";

export const OBJECT_GEN_V2_HARNESS = defineHarness({
  id: "object-gen-v2",
  title: "Carbon Medium 1-Pass 3/4 오브젝트 대량 제작 (서브레포)",
  summary:
    "비공개 서브레포 MovieHolic-Plex/object-gen-v2 (모노레포 사본 harness/object-gen-v2/, v5 아키텍처)를 통해 "
    + "Gemini 4 Carbon (thought_level: medium) 순수 1-Pass 병렬 배치로 16px 격자 3/4 비건물 픽셀아트 기물·가구·차량·식생을 제작하고, "
    + "글로벌 OPRN 화풍 가이드(house-craft-sheet.png) + 칩셋별 스타일시트(chipsets/<id>/style-sheet.png) + Phase 0 자유색 시드/Phase 1 칩셋 잠금, "
    + "기계·화풍 검증(verify --check-craft), 4배율 검수판(sheet), oprn-store-pack/1 컴파일(pack) 및 동기화(sync)를 수행한다. 건물은 building-gen 전용이다.",
  scope: {},
  triggers: [
    "새 16px 3/4 픽셀아트 비건물 오브젝트·실내 가구·기물·차량·식생을 Carbon Medium(gemini-4-carbon, medium) 1-Pass 배치로 제작하거나 기존 평면 기물을 재작화할 때 (건물·상점·노점 제외 → building-gen)",
    "글로벌 OPRN 화풍 가이드(build-craft-sheet)나 칩셋별 스타일시트·팔레트(chipset-sheet), 1-shot 워커 스캐폴드(init-task)를 생성할 때",
    "제작한 PNG 묶음에 팔레트·이진 알파·#000000 금지·v5 화풍 검사를 돌리거나 4배율 검수 시트·oprn-store-pack/1 패키지를 뽑을 때",
    "harness/object-gen-v2/ 와 비공개 원격 저장소 MovieHolic-Plex/object-gen-v2 의 동기화 상태(sync)를 확인·반영할 때",
  ],
  seed: "harness-data/object-gen-v2/seed.json",
  doc: "openwiki/harnesses/object-gen-v2.md",
  stages: [
    { id: "status", title: "현황", summary: "서브레포(harness/object-gen-v2) 글로벌 화풍 가이드·칩셋 스타일시트·팔레트·앵커 레퍼런스·동기화 상태를 출력한다." },
    { id: "build-craft-sheet", title: "글로벌 화풍 가이드 생성", summary: "전 칩셋 공용 OPRN 화풍 기준(references/guides/house-craft-sheet.png, IMG 2/3)을 비건물 앵커와 24×32 캐릭터 스케일로 빌드한다." },
    { id: "chipset-sheet", title: "칩셋 스타일시트 생성", summary: "칩셋별 골드 앵커 4~6개로 chipsets/<id>/style-sheet.png(IMG 3/3)와 chipset.json(선택적 palette.json 추출)을 생성한다." },
    { id: "init-task", title: "v5 워커 작업 초기화", summary: "컨텍스트 하드캡(표준 ≤4·대형 ≤2)과 비건물 가드를 검사하고 3장 레퍼런스 팩(brief.json) + primitives.py 기반 gen.py 를 스캐폴드한다." },
    { id: "init-batch", title: "배치 초기화", summary: "새 배치 폴더(<dir>/pieces, spec.json)를 기본 팔레트와 함께 생성한다." },
    { id: "verify", title: "기계·화풍 관문", summary: "1배율 PNG 들의 16px 배수 크기, 팔레트(--palette/--chipset/--free-palette), 이진 알파(av=0), 순흑(#000000) 금지 및 v5 화풍(--check-craft)을 검사한다." },
    { id: "verify-terrain", title: "지형·액체 이음매 및 적대적 VQA 관문", summary: "기본으로 64×64 공유 이음매(정확한 테두리 일치·래핑 경사도·b00 1:1 스케일)와 지면 저대비 OKLab 상한을 검사하고, 인식된 멀티프레임 액체 시퀀스에 --liquid 또는 액체로 표시된 --manifest 항목(liquid: true 또는 frames > 1)이 함께 주어지면 완전한 프레임 목록 검증 뒤 루프 닫힘·호안(b00) 대 중심(b01..b15) 광류 동기화(flowD<=1) 시간축 관문을 실행하며(--liquid 시 두 지면 저대비 상한 제외), --require-vqa 지정 시 선택된 마스터·셀에 해시 결박된 Carbon 4 Medium 적대적 VQA 영수증을 검증한다." },
    { id: "terrain", title: "키워드 지형·길·수계·울타리·단차 팩", summary: "objectgen_v2.terrain_packs 로 8방 47-블롭 길/수계/바이옴, 4방 16-마스크 울타리/선로, 3/4 고저차 단차 팩을 생성·검증·3배율 캐릭터 전경 분리 시트(list|build|verify|sheet)로 관리한다(잠금 팔레트 + 보행면 저대비 std<=12.5·grad<=10.5·외곽 std<=9.5 강제)." },
    { id: "sheet", title: "4배율 검수판", summary: "4× 최근접 확대 라벨 검수 시트(qa-sheet-*.png)와 전/후 비교 HTML 갤러리를 생성한다." },
    { id: "pack", title: "스토어 팩 컴파일", summary: "검증 통과한 조각과 spec.json 을 표준 oprn-store-pack/1 폴더(manifest.json + blobs/)로 컴파일한다." },
    { id: "ledger", title: "이력 원장 갱신", summary: "seed.json 에 등록된 모든 배치의 스프라이트 화소 해시·파일 해시·생성 스크립트·사양 설명(프롬프트)·팩 블롭 해시를 harness-data/object-gen-v2/ledger.json 에 기록한다." },
    { id: "test", title: "자체 시험", summary: "서브레포(harness/object-gen-v2/tests) 파이썬 파이프라인 단위 시험을 실행한다." },
    { id: "sync", title: "서브레포 동기화", summary: "harness/object-gen-v2/ 와 개별 저장소 MovieHolic-Plex/object-gen-v2 의 바이트 동기화(status|export|import)를 실행한다." },
  ],
  entrypoints: { cli: true, editorUi: false, assistantTool: false },
});
