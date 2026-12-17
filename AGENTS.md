# OPRN Studio Agent Entry Point

> **AI 기록 조회:** 현재 프로젝트 폴더의 `project.sqlite`에 있는 `ai_conversations`와
> 브라우저 IndexedDB `oprn-ai-records`를 먼저 확인한다. `entries_json`의 `kind: user`에서 원문을 찾는다.
> 과거 LegacyDb 기록을 이관·복구할 때만 `Accept-Profile: rpg_zzu`로 조회한다.
> 2026-09-04에는 다른 project id 아래에 원문이 있었으므로, 과거 기록 검색은 project id로 먼저 제한하지 않는다.

This repository uses a project-local OpenWiki layer so coding agents can understand the editor before changing it.

## 처음 온 에이전트는 이 두 쪽만 먼저 읽어라

1. **`openwiki/quickstart.md`** — 환경 보정(워크트리 `node_modules`/`.env.local`), **어떤 명령이 진짜 게이트인지와
   그 기준선 실측값**, 기능→진입 파일 표. 3분이면 읽는다. 이걸 건너뛰면 가짜 오류를 디버깅하게 된다.
2. **`openwiki/INDEX.md`** — 위키 절 좌표. **커밋하지 않는 생성 파일이다 — 체크아웃에 없으면 `node scripts/openwiki-index.mjs` 를 한 번 돌려 만든다**(1분 안, 패키지 불필요; `npm run wt create|adopt` 가 만들어 준다). 2026-11-30 정리 기준 위키는 144쪽 · ~4,060KB · 약 1,195,000 토큰이고,
   17쪽은 읽기 도구 상한 50KB 를 넘어 **통째로 읽으면 조용히 잘린다**(모든 절은 50KB 미만). 필요한 범위만 줄 번호로 잘라 읽어라.

## 하네스 (hard rule)

- **에디터 조수의 자연어 명령 수행·기존 콘텐츠 보존·플레이·시각·SQLite 재로드를 기능별로 점검할 때**
  → `assistant-capability` · 시드 `harness-data/assistant-capability/seed.json`
  → `npm run harness -- assistant-capability <단계>` · 문서 `openwiki/harnesses/assistant-capability.md`
  → 실제 입력창의 Pi 경로를 쓴다. 필수 검수 누락은 미검증이며, 조수의 완료 선언이나 캡처만으로 합격시키지 않는다.
  → **조수 v2 의 도구·분류·완료 판정을 고칠 때는 작은 일 30가지로 전/후를 잰다:** `small-jobs-selfcheck`(판정 자기검사, 모델 없음) → `small-jobs --model local-codex-sol-6-2-high --v2 --out <새 폴더>` → `small-jobs-report`. 일마다 기계 판정·호출·시간·토큰이 남는다(문서 「작은 일 30가지」).
    모델은 조수 출하 기본(GPT-6.2 Sol · high, 로컬 Codex CLI 한 모델 — 오너 결정 2026-11-28, 문서 `openwiki/editor-ai-panel.md` 「조수 출하 기본」)으로 잰다. `--model` 을 비우면 옛 기준 `terra-high` 로 돈다 — 모델이 다른 판의 숫자를 한 표에 섞지 않는다.
  → **데모 게임을 손으로 고칠 때마다(hard rule, 2026-10-22):** 같은 변경에서 (a) `harness-data/assistant-capability/scene-lessons-seed.json` 에 조수 과제 한 줄을 더하고,
    (b) 조수가 혼자 못 하는 결함이면 도구·스키마·스킬(`game-scene-polish`)·`scene-*` 경고를 고친다. 데모만 고치고 끝내지 않는다 — 절차는 문서 「장면 교훈 묶음」.

- **버들항 새 건물 후보를 사람이 하나씩 허용/거절할 때** → `beodeul-building-review` · 시드 `harness-data/beodeul-building-review/seed.json` · `npm run harness -- beodeul-building-review produce|build|validate|gate|publish|serve|status|export` · 문서 `openwiki/harnesses/beodeul-building-review.md`. 사용자가 새 지붕·창문·벽 질감 저작을 명시 허용한 후보 경로다. 원본 도트 질감을 보존하고, 독립적인 질감·구조 Visual QA와 숨긴 반려 표본 검사를 모두 통과한 후보만 공개한다. build는 비공개 초안이다. 검사 생략·강제 PASS·점수 완화 금지. 사람이 현재 그림 해시에 대해 허용하기 전에는 번들·지도에 설치하지 않는다. 이전 form-wing/inn/smithy/warehouse는 사용자 반려이며 기준작으로 쓰지 않는다. 기존 원본 보존 보정은 아래 beodeul-architecture 경로를 따른다.

**버들항 건물 보정:** 기존 지붕·윤곽·도트 질감을 보존한다. 3/4 탑뷰는 원본 지붕 윗면으로 충분하며 측면은 필수 조건이 아니다. 창문·중복 문·벽색·기초만 국소 보정한다. 다른 칩셋과 월드맵 아이콘은 각 전용 시점 계약을 따른다.

- **버들항 민가·교회 그림/창문·문·벽 재질·기초를 저작할 때** → `beodeul-architecture` · 시드 `harness-data/beodeul-architecture/seed.json` · `npm run harness -- beodeul-architecture build|validate|review` · 문서 `openwiki/harnesses/beodeul-architecture.md`. 원본과 보정본의 지붕·투명 윤곽·수정 영역을 대조하고 검수 그림을 연다. 기계 통과를 시각 합격으로 대신하지 않는다.

아래 작업은 손으로 하지 말고 해당 하네스를 실행한다. 목록·단계는 `src/harnesses/INDEX.md`(생성 파일),
구조 규칙은 `openwiki/harnesses/README.md`.

- **이미 선택한 실내 기물의 방향·상태·모션·크기 파생을 만들거나 유지보수할 때**
  → 슈퍼하네싱의 `interior-props` 서버 하네스, 화면 `/harness` → 「기물·파생」.
  → 먼저 `openwiki/harnesses/interior-prop-derivations.md`와 `interior-prop-derivations-operations.md`를 읽는다.
  → 제안 후 사람이 주문·선택한다. 확정 후 공용 SQLite에 자동 게시한다. 에디터 공방 IndexedDB와 혼동하지 않는다.
  → 서버 정본은 DB뿐 아니라 실제 체크아웃의 items/sets/후보·모션 파일과 판본 baseline을 함께 보존한다.
    기존 공간 슈퍼하네스와의 자동 재료 수신은 별도 통합 단계다.

- **에디터용 RM2000 캐릭터를 변형·대량 저작·검사·패킹할 때**
  → `charset-actor` · 시드 `harness-data/charset-actor/briefs.json`
  → `npm run harness -- charset-actor <단계>` · 문서 `openwiki/harnesses/charset-actor.md`
  → GPT 6.1 sol high가 자유롭게 픽셀 저작 → 결손 검사 → GIF. 사람이 남기기/폐기를 결정하며 남긴 칩만 팩으로 만든다. `produce --count 100`으로 시작하고 설치는 별도다.

- **공식 EasyRPG RTP 2등신·Scarloxy 2.5등신 골격(`doll12`·`partedit`·`full12`) 또는 참조 원화 이미지(`--image` / `seed-image`)로 24×32 12프레임 캐릭터칩·포즈·5표정 이중초상화를 신규 배치 제작·커스텀 생성하거나 에디터 기본 세트(`FantasyPeople1~25`, 200종)를 증설·검증할 때**
  → 독립 레포 `MovieHolic-Plex/char-gen-v3` (`/home/main/char-gen-v3`, CLI `char-gen-v3`, 글로벌 스킬 `char-gen-v3`; 구버전 `char-gen-v2`는 `/home/main/char-gen-v2`에 레거시 보존)
  → 원스톱 자율 실행: `char-gen-v3 generate --spec <spec.json> --out <dir> --model gpt-6.3-astra --effort medium --concurrency 8` (저수준 v2 호환 명령 `check-model|seed|seed-image|ref-check|doll-check|verify|qa-prep|qa-verdict|pack|store-pack|install-oprn` 전부 지원)
  → 모노레포 비대화 방지를 위해 생성기 코드·200종 정본(`char-gen-v3/catalog/fantasy-people-200/`)은 독립 레포(`char-gen-v3`)에서 관리하고, 이 저장소에는 런타임 시트(`public/assets/generated/charsets/FantasyPeople1~25.png`)와 카탈로그(`src/assets/fantasyPeopleCharsets.json`)만 둔다(`char-gen-v3 install-oprn --oprn <루트> --check`). **공식 권장 사양은 `GPT-6.3 Astra (gpt-6.3-astra, medium)` · 로컬 Codex CLI 자립 실행이다** (`Carbon`(`gemini-4-carbon`)·`Fable` 계열 하위 호환 — 이외의 비권장 LLM에서는 관문 탈락이 발생하므로 반드시 경고한다). EasyRPG 정통 `Template:0`/`Actor` 안쪽 앞뒤 3D 팔 스윙 관문, Scarloxy `D0/U0` 중심축(`x=12.5`) 고정, 커스텀 선글라스·바이저(`eyewear: true`) 안면 관문 및 2종 카나리 디코이 블라인드 QA를 내장한다.

- **전투 화면의 트레이너 그림(상대 앞모습·내 뒷모습·볼 던지기)을 만들 때** → `battle-trainer-sprites` · 시드 `harness-data/battle-trainer-sprites/seed.json` · `npm run harness -- battle-trainer-sprites draw|status|sheet|pick|bake` · 문서 `openwiki/harnesses/battle-trainer-sprites.md`. 몬스터 종 하네스와 같은 「생성형 이미지(이미지 서버) → 격자 도트화 → 사람이 고름」, 몬스터 수집 전용 그림체 샘플을 참고 이미지로 쓴다(Actor1·편집 모드 폐기). 사람이 시트에서 고른 것만 굽는다. object-gate 영수증 없음·사람 선택 경로.
- **대사 흉상(초상·포트레잇)을 새로 만들거나 다시 그릴 때 — 아스트라 등 캐스트가 있는 프로젝트** → `cast-portrait` · 시드 `harness-data/cast-portrait/seed.json`(프로젝트별 규격 `projects/<project>.json`) · `npm run harness -- cast-portrait calibrate|calibrate-review|draw|import|fix|check|lineup|dialogue|review|verdict|pick|install|status` · 문서 `openwiki/harnesses/cast-portrait.md`. 캐스트를 만든 그 경로로만 그린다(아스트라: char-gen + `bake_astra_busts64`, 64×64·16색·투명·머리 위 1~4·인접색 윤곽 ≥70%·얼굴만 바꾸는 표정). 원본 축소·자르기 금지, 기계 검사 → 캐스트 줄·실제 대사창 → 눈가림 Argon 「같은 작가?」 5번(중앙값 ≥6.5·과반, 실제 캐스트/반려작으로 보정, `review`·`calibrate-review`) → 사람 선택(현재 해시). 에이전트는 고르지 않는다. 다른 방법(코드 손 도트·공용 흉상 재채색)으로 그린 박사 후보는 사용자 반려(2026-10-24).
- **몬스터 수집(포켓몬류) 게임의 종·스타터·진화 계통 전투 스프라이트(앞모습·뒷모습)를 만들 때**
  → `monster-collect-species` · 시드 `harness-data/monster-collect-species/seed.json`
  → `npm run harness -- monster-collect-species <단계>` · 문서 `openwiki/harnesses/monster-collect-species.md`
  → 후보는 사람이 고른다. JRPG 일반 적 그림에는 쓰지 않는다.
- **몬스터 수집 게임의 주인공·NPC 걷기 도트 또는 오프닝 클립을 생성·교체할 때** → `pokemon-character-motion` · 시드 `harness-data/pokemon-character-motion/seed.json` · `npm run harness -- pokemon-character-motion <단계>` · 문서 `openwiki/harnesses/pokemon-character-motion.md`. 구조 관문과 해시에 묶인 재생 검수 후에만 build 한다.
- **포켓몬류 NPC 후보를 만들고 사용자가 Allow/Deny하도록 할 때** → `pokemon-character-casting` · `npm run harness -- pokemon-character-casting prepare|serve|status|build` · 문서 `openwiki/harnesses/pokemon-character-casting.md`. 현재 패키지의 사용자 Allow가 필수이며 조수·감독자가 대신 승인하지 않는다. 신규·변경된 걷기 후보는 공용 등록에서도 같은 현재 판정을 확인한다.
  - **공개 저장소에는 없다** — 닌텐도 원작 걷기 그림을 판형으로 쓰므로 `scripts/oss/publicSet.mjs` 가 빼고 `.gitignore` 로 막았다(2026-10-09). 내부 체크아웃의 로컬 사본에서만 쓴다.
  - **에디터 독립 재사용:** `harness/pokemon-like-characters/`의 README.md와 AGENTS.md를 읽고 `node cli.mjs`로 실행한다. 이 폴더만 복사해 사용할 수 있으며 기본 export는 native PNG/GIF/sprite.json이다. 기존 에디터 후보/판정 저장소와 분리한다.
- **modern3 현대 거리 칩셋의 기물 도트(현재 탈것: 자동차·버스·트럭·열차)를 그릴 때** (3/4 시점: 윗면이 면으로 보여야 한다)
  → `modern-chipset` · 시드 `harness-data/modern-chipset/seed.json`
  → `npm run harness -- modern-chipset <단계>` · 문서 `openwiki/harnesses/modern-chipset.md`
  → 기준 = 프로젝트의 modern-city-atlas 경찰차. 후보는 Sonnet 5명이 pxgrid 로 찍고 사람이 고른다. 직접 그리지 말 것.
- **jp_city 번들(일본 도시, modern3)의 주택가·역·공원·신사 그림(건물 외형·소품·바닥 타일·키트)을 그릴 때** (3/4 시점, 사람·상표 금지 · 일본어 간판 글자는 허용)
  → `jp-city` · 시드 `harness-data/jp-city/seed.json`(항목 40, wave houses/station/park/shrine)
  → `npm run harness -- jp-city <단계>` · 문서 `openwiki/harnesses/jp-city.md`
  → 후보는 Sonnet 5명이 pxgrid 로 찍고 **사람이 고른다**(시트 `~/claude-viz/jp-<판>.html`). 직접 그리거나 감독이 고르지 말 것. 웨이브 구동 `src/harnesses/jp-city/waves.py`.
- **던전·동굴 공용 칩셋 beodeul_dungeon(버들항과 같은 oprn-atlas 계열)의 불규칙 벽·바닥 오토타일·물/용암/얼음 가장자리·계단·문·함정·상자·횃불 조각을 그릴 때**
  → `dungeon-chipset` · 시드 `harness-data/dungeon-chipset/seed.json` · `npm run harness -- dungeon-chipset palette|validate|list|draw|gate|sheet|pick|reject|status` · 문서 `openwiki/harnesses/dungeon-chipset.md`
  → 코드 손 도트(행 문자열), 버들항 실제 색 잠금 팔레트. 후보는 사람이 시트(`~/claude-viz/dungeon-<판>.html`)에서 고르고 pick 은 그림 해시에 묶인다. 관문 통과는 합격이 아니며 번들 굽기는 별도.
- **버들항 계열 테마 건물(중세 판타지 왕국·사막 오아시스·설원 북방·버들항 귀족 구역)을 잠긴 팔레트 부품 제작·Archetype×Kit 조합(`combine`)·팩 컴파일(`pack`)로 만들 때**
  → `building-gen` (레거시 별칭 `building-kit`) · 시드 `harness-data/building-gen/seed.json` (+ `harness-data/building-kit/<테마>/seed.json`) · `npm run harness -- building-gen status|parts|combine|vqa|pack` (기존 `building-kit` 단계 전부 호환) · 문서 `openwiki/harnesses/building-gen.md` ([building-kit.md](openwiki/harnesses/building-kit.md)) · 스킬 `assistant-skills/building-gen/SKILL.md` (`references/{parts,combine,pack}.md`)
  → 4대 개념(Kit · Archetype · Blueprint · Pack)으로 지붕·벽 칸·창·문·`2×2`/`3×2`/`3×3` 대형 개구부·층 띠·기단·첨탑 부품을 조합·조립한다(`combine plan|build|verify`, 램프 보존 투영 그림자, `pv/av/blk/holes=0`, A1~A16). 판 기반 부품 저작은 `style-r5` 박공 정면 투영(`requireGableFront`)·독립 검수 PASS 뒤 사람 선택(해시 결박 — **감독·에이전트는 고르지 않는다**). `pack`은 `oprn-store-pack/1` 팩을 만들며, 공식 번들·스토어 출구에는 `object-gate`(kind `structure`) 정책이 그대로 적용된다.
- **새 기물(오브젝트) 그림을 번들·공용 DB·스토어·공방 칩셋에 굽거나 올리기 전 / 굽기·게시 스크립트에 3/4 시점 관문을 붙일 때** → `object-gate` · 시드 `harness-data/object-gate/seed.json` · `npm run harness -- object-gate final-review|final-queue|final-calibrate|final-status|check|serve-holds|enqueue|review|status|preview` · 문서 `openwiki/harnesses/object-gate.md`. **최종 판정은 Opus 5.5 medium 적대적 VQA 다(사용자 결정 2026-10-21, 옵션 A 「사람 허용이 최종」을 대체).** 검사관 지시문으로 그 종류의 올바른 3/4 탑뷰(윗면 보임·옆면/아이소 없음·정면 입면도 아님·버들항 화풍)가 아닌 이유를 찾고, 한 호출 6장, 3표 만장일치, 애매하면 불합격. 기록(`final/<해시>.json`)은 그림 화소 해시·종류·프로필에 묶이고 **보정된 최종 프로필**(확실 위반을 하나도 놓치지 않은 것)의 기록만 출구에서 효력이 있다. Opus fail = 다시 그린다. 서명된 사람 거절(18323 검토 화면)은 Opus 통과도 막는 최종 차단이고, 사람 허용은 선택이며 Opus 판정이 없는 그림에만 효력이 있다. 감독자가 위임받아 허용을 기록할 때는 검토 API 에 `delegatedBy`+`evidence` 를 넣어 `by: "delegated"` 로 남긴다(사람 클릭 `human` 으로 위장 금지; 2026-10-21 이전 위임 기록은 note 의 「delegated by user to supervisor 2026-10-21」 로 구분). 옛 Sonnet·gemini 영수증은 조언이다. 감독·에이전트는 이 판정자 밖에서 그림을 통과시키지 않는다. **2026-10-21 현재 보정된 Opus 프로필 없음**(조건: 위반 100% + 칩셋 원본 90% 이상, v6 원본 70.3%) — 그때까지 Opus 기록은 효력이 없다. **2026-11-12 부터 Fable 5.2 가 그린 그림은 오너의 상시 말씀(「구워도 되고 앞으로는 전부 오너 면제다」)으로 `owner-waive` 묶음에 넣어 굽는다** — 출구는 bundle·shared 뿐(스토어 불가), 서명된 사람 거절은 여전히 막고, 보고는 «3/4 관문 미통과 — 오너 면제» 로 쓴다.
- **조선(바람의나라풍) 칩셋 joseon_baram 의 조각·지도를 만지거나 번들을 재생성할 때** (팔레트 잠금·게이트 P/E/T/L/S/A/K/TR/V·판정·지도 관문·16구역 적대 검수)
  → `joseon-baram` · 시드 `harness-data/joseon-baram/seed.json`(지도 15장·관문·쓰지 말 것)
  → `npm run harness -- joseon-baram <단계>` (palette·validate·list·gate·verdict·build·map·review·status) · 문서 `openwiki/harnesses/joseon-baram.md`
  → 기존 `scripts/content/lib/joseon/` 도구를 한 입구로 묶은 것이다. 그림은 코드 도트만(생성 이미지·생성 캐릭터 금지, Actor1 사용), 바람의나라 스크린샷 커밋 금지, 판정은 해시에 묶이니 손으로 고치지 말 것.
- **무림(중국 무협) 칩셋 murim_wuxia 의 바닥·벽·지붕·객잔 가구·도장 기물·산문 같은 조각 후보를 그리거나 사람에게 고르게 할 때** → `murim-chipset` · 시드 `harness-data/murim-chipset/seed.json`(묶음 style·frame·inn·dojo·outdoor, 잠긴 팔레트 `palette.json`) · `npm run harness -- murim-chipset validate|palette|list|draw|gate|sheet|pick|reject|status` · 문서 `openwiki/harnesses/murim-chipset.md`. 행 문자열 격자 코드 손 도트만(생성 이미지·사람 그리기 금지, 비교는 Actor1). 화풍은 **컨셉 줄**(A 밝은 문파 주 줄 · B 강남 무관)마다 따로 간다 — style-r1 뒤 판은 줄마다 후보(A1 A2 B1 B2)를 그 줄 style-r1 조각과 같은 색·결·윤곽으로 그린다. 관문 통과는 합격이 아니다. **감독·에이전트는 고르지 않는다** — 시트 `~/claude-viz/murim-<판>.html` 에서 사람이 고른 후보만 그림 해시에 묶어 (항목, 줄)마다 기록하고, 번들에는 굽지 않는다.

- **시대별 상호작용 오브젝트(상자·옷장·서랍·항아리·파괴·던전 기믹·현대·조선·SF·무림·스팀펑크 100종)의 멀티프레임 PNG 스트립을 제작·검사·굽기할 때**
  → `interactive-props` · 시드 `harness-data/interactive-props/seed.json` · `npm run harness -- interactive-props validate|list|gate|sheet|pick|build|status` · 문서 `openwiki/harnesses/interactive-props.md`.
  → 코드 화소 자르기(`openStatePixels`) 대신 4~5프레임 가로 PNG 스트립과 `src/assets/interactivePropsCatalog.json` 으로 `fx:prop:<id>` / `interaction.propId` 를 구동한다. 기계 관문 통과 + 해시에 묶인 승인(`pick`)만 `build` 로 굽는다.

- **조수가 특정 공간 낱말(미궁·감옥·하수도…)을 잘못 깔 때 / 개념 카드(`src/assets/conceptCards.json`)를 고칠 때**
  → `super-harness` · 시드 `harness-data/super-harness/seed.json` · 문서 `openwiki/harnesses/super-harness.md`
  → 자동으로 도는 데몬이다(화면 http://mdc-server:18315/). 카드를 손으로 쓰지 말고 화면에서 교정 지시·폐기.

- **월드맵 아이콘을 검수·교정·선택 시트로 굽거나 공용 스탬프에 넣을 때**
  → `worldmap-icons` · 시드 `harness-data/worldmap-icons/seed.json` · 문서 `openwiki/harnesses/worldmap-icons.md`
  → `npm run harness -- worldmap-icons <단계>` (intake·review·draw·serve·status·export·build·check·preview).
  → 사람이 선택한 현재 해시만 굽는다. 선택 정본은 `WMI_HARNESS_DATA/harness.sqlite`, 칸 번호는 덧붙이기 전용이다.

- **조수가 만든 방·실내·현대 실내·무림 장소의 시각 품질을 카테고리·모델별로 잴 때**
  → `space-craft` · 시드 `harness-data/space-craft/seed.json` · `npm run harness -- space-craft list|prepare|run|measure|sheet|status` · 문서 `openwiki/harnesses/space-craft.md`
  → 실제 입력창 경로(assistant-capability 실행기 재사용). 기계 지표 통과는 시각 합격이 아니다 — 그림은 판정자·사람이 본다.

- **단일 관계·연애 / 대화 중심 / 한 관계 / 첫 만남 한 장면을 제작할 때**
  → `romance-scene` · 시드 `harness-data/romance-scene/seed.json` · 문서 `openwiki/harnesses/romance-scene.md`
  → `author_romance_scene`으로 원자적으로 저작하고 `inspect_romance_scene`으로 양쪽 선택·재대화·취소·종료를 검사한다.
  → 임시 초안·조수의 완료 선언은 합격이 아니다. 실제 이미지 검수와 정본 저장·재로드를 따로 확인한다.

- **새 게임 피드의 공식 컨셉 카드(제목·훅·기획 5칸·도트 썸네일)를 만들거나 늘릴 때**
  → `game-concepts` · 시드 `harness-data/game-concepts/seed.json`
  → `npm run harness -- game-concepts produce|draw|check|serve|status|publish|bundle` · 문서 `openwiki/harnesses/game-concepts.md`
  → 사람이 http://mdc-server:18321/ 에서 받은 것만 스토어에 게시한다. 감독이 대신 고르지 않는다. 운영 게시는 `--target prod --yes-prod`.

- **전투 배경이 장소와 안 맞을 때(밤 편의점 전투에 낮 풀밭 등) / 트룹·맵의 측면 전투 배경을 그 장소를 보고 새로 그릴 때**
  → `battle-backdrop` · 시드 `harness-data/battle-backdrop/seed.json` · `npm run harness -- battle-backdrop capture|produce|pixelize|check|review|sheet|pick|build|status` · 문서 `openwiki/harnesses/battle-backdrop.md`
  → 맵 캡처를 참고 그림으로 생성형 → 320×180 맵 팔레트 도트화. 생성형은 **전투 배경에 한해** 허용(2026-10-29). 고르기는 사람이 아니라 Claude Opus 검수다(오너 2026-11-04 「이제 사람이 고르지 않아. AI 가 해야함」): `review` 가 숨긴 디코이를 섞어 1~5점(0.5 단위)으로 매기고, 디코이를 모두 떨어뜨린 묶음에서 3.5 이상 받은 후보 중 최고점만 `pick --best --by 'opus-review (owner: …, 날짜)'` 로 화소 해시에 묶어 설치한다. 점수 완화·디코이 빼기·손 기록 금지. 3/4 관문(object-gate)은 타일·기물용이라 전투 배경에 걸리지 않는다(스토어 출구 `GATED_KINDS` = chipset·tileset). 조수는 `generate_battle_backdrop`.

- **새 게임 인터뷰의 누적 선택 배경을 대량 생성·검수·배포할 때**
  → `interview-scene-bank` · 시드 `harness-data/interview-scene-bank/seed.json` · 문서 `openwiki/harnesses/interview-scene-bank.md`
  → 1,457개 선택 조합을 계획하고, 원본 도트 규격과 해시에 묶인 실제 그림 검수를 모두 통과한 배경만 배포한다.

- **16px 격자 3/4 오브젝트·실내 가구·상점/시설 기물·차량 및 `S`·`M`(`≤8×8`) 중소형 건물을 Carbon Medium(`gemini-4-carbon`, `medium`) 1-Pass 배치로 대량 제작·재작화하거나 `oprn-store-pack/1`로 묶을 때**
  → `object-gen-v2` (비공개 서브레포 `MovieHolic-Plex/object-gen-v2` ↔ 모노레포 사본 `harness/object-gen-v2/`, 동기화 `npm run object-gen-v2:sync -- status|export|import`, 버전 고정 `tiledata/gen-kits.lock.json`)
  → 시드 `harness-data/object-gen-v2/seed.json` · `npm run harness -- object-gen-v2 status|init-batch|verify|sheet|pack|test|sync` · 문서 `openwiki/harnesses/object-gen-v2.md` · 스킬 `assistant-skills/object-gen-v2/SKILL.md`
  → 권장 LLM은 `gemini-4-carbon` (`thought_level: medium`) 전용이며, 모든 출력은 잠금 팔레트(`fable-city.json` `pv=0`)·이진 알파(`av=0`)·순흑 금지(`#000000` 0px) 기계 검증(`verify`)과 4배율 시트(`sheet`)를 통과해야 한다. 번들 시트·스토어 출구에는 `object-gate` 규칙이 그대로 적용된다.
  → **GBA/DS 포켓몬 라이크(Scarloxy 등) 고명도 파스텔 3/4 칩셋·타운 건물·자연물·실내 가구**를 그릴 때는 `oprn-beodeul` 중세 화풍 대신 **`--craft-spine gba-pokemon`** + `harness/object-gen-v2/references/guides/pokemon-craft-sheet.png` + `harness/object-gen-v2/palettes/gba-pokemon.json` (`hk>=0.58`, `dc<=0.10`, `dk<=0.85`, `fl<=0.55`, 권장 `gpt-6.3-astra medium`)와 전용 스킬 **`assistant-skills/pokemon-tile-gen/SKILL.md`** 를 사용한다.

- **다양한 스타일·월드의 중·대형(`M`·`L`·`XL`) 고품질 건물을 조립형 건축 부품 타일셋과 다중 시공 토폴로지(중정·구름다리·비대칭탑·돌출포치·축대계단·캐노피·아케이드·회랑)로 제작·검증·번들 굽기 및 구형 건물 퇴역을 수행할 때**
  → `building-gen` (서브레포 사본 `harness/building-gen/`, 동기화 `npm run building-gen:sync -- status|export|import`)
  → 시드 `harness-data/building-gen/seed.json` · `npm run harness -- building-gen status|topologies|init-kit|verify|assemble|sheet|pack|bake|ledger|test|sync` · 문서 `openwiki/harnesses/building-gen.md` · 스킬 `assistant-skills/building-gen/SKILL.md`
  → 소형 부품 관문(`P1~P10`: 잠금 팔레트·무먹테 재질 명암·16px/사선 이음·박공 골 `^`·2층고 대형 포털·개방 통로·3/4 투영·접지 기단·윗구멍 굴뚝·통기둥 무결성) + 단지 조립 관문(`C1~C6`: 체급·비상자·문접근·토폴로지 다양성·기둥 상하단 직결·계단 오버바이트 연속성)을 통과한 뒤 Track 1(`oprn-store-pack/1`)과 Track 2(`bake`: 번들 칩셋 굽기 + 미참조 구형 건물 퇴역, `pin_diffs == 0`)로 배포한다(구형 에디터 '공방' 경로는 폐기됨). 번들·스토어 출구에는 `object-gate` 규칙이 그대로 적용된다.

- **2-Layer 모듈러(lower 벽/지붕 + upper 투명 창/간판/천창 + 4프레임 문 메타) 기반 건축 카탈로그(026 평지붕·단차 매스 포함)를 공간감 규율(SD1~SD5)에 맞춰 제작·검증·번들 굽기 및 AI 조수 전수 연동을 확인할 때**
  → `building-gen-v2` (별칭 `bgen-v2`, `catalog100`) · 시드 `harness-data/building-gen-v2/seed.json`
  → `npm run harness -- building-gen-v2 status|inventory|build|verify|bake|verify-assistant` · 문서 `openwiki/harnesses/building-gen-v2.md` · 스킬 `assistant-skills/building-gen-v2/SKILL.md`
  → 권장 LLM은 `gemini-4-carbon` (`thought_level: medium`)이며, 5대 공간감 규율(`SD1` 망루·포티코 `±1~2`칸 전후 오프셋 · `SD2` 지붕색/창격자 통일 · `SD3` 진짜 3/4 볼륨 · `SD4` `026` 평지붕/단차 플래그십 · `SD5` 2-Layer 중복 제거·입구 전용 슬롯·조수 `verify-assistant` 100% 통과)을 강제한다. 번들·스토어 출구에는 `object-gate` 규칙이 그대로 적용된다.

## 코딩 에이전트의 에셋 스토어 제출 (hard rule, 2026-10-20)

**코딩 에이전트(Claude Code·omp·Codex 등)가 만든 그림·소리를 store.openrpgmaker.com 에 올릴 때는 `npm run -s store -- publish <팩 폴더> --agent "<도구·모델>"` 하나만 쓴다.**
팩 폴더는 `npm run -s store -- init <폴더> --kind … --title … --license … --file …` 로 만든다. 토큰은 주인이 발급한 에이전트 토큰 파일
`~/.config/oprn-store/agent-token`(권한 600)에서 읽는다 — 값을 출력·커밋·채팅에 넣지 않는다. 제출은 **항상 확인 대기**이고 주인이 `/admin` 에서 공개한다.
「공개됐다」가 아니라 「확인 대기로 제출(url)」로 보고한다. 타사 소재(Rasak·REFMAP·PAW·MV/MZ·RTP) 금지, 타일·기물 시트는 3/4 관문 영수증 필수(지금은 보정 전이라 막힌다 — 우회 금지).
운영자 세션·`STORE_LINK_TOKEN`·서버 셸로 대신 올리지 않는다. 문서 `openwiki/store-agent-contribution.md`, 스킬 `assistant-skills/store-contribution/SKILL.md`.

- **완성·수정된 게임의 실제 플레이를 10초 단위 MP4 동영상으로 녹화해 직접 시청하며 적대적 QA·VQA 채점 및 Before/After 리포트를 수행할 때**
  → `video-vqa` · 시드 `harness-data/video-vqa/seed.json` · `npm run harness -- video-vqa list|record|verdict|status|report` · 문서 `openwiki/harnesses/video-vqa.md` · 스킬 `assistant-skills/video-vqa/SKILL.md`.
  → 콘택트 시트(`strip-*.png`) 단독 채점 금지 — 멀티모달 에이전트가 `video-manifest.json`의 **모든 10초 `.mp4` 클립 원본을 직접 시청(`watchedMode: "direct-mp4"`)**하고 클립별 SHA-256 해시에 결박된 `verdict.json`만 유효하다.

새 하네스를 만들면 `src/harnesses/<id>/` 폴더 하나에 두고, `src/harnesses/_core/registry.ts` 에 등록하고,
`npm run harness -- list` 로 INDEX 를 다시 쓰고, 이 목록에 한 줄을 더한다.

그다음에 아래 순서로 간다.

1. `openwiki/PROJECT_WIKI.md` - the current project-specific AI map.
2. The focused OpenWiki page for the area you will edit (크기는 INDEX 에서 먼저 확인):
   - Editor pre-edit routing & cautions: `openwiki/editor-pre-edit-routing.md` (read first for any editor change)
   - Editor observability — mutation 계측 초크포인트, 편집 감사 로그, 오류 트랩, 디버깅 레시피: `openwiki/editor-observability.md` (read before adding an editing feature or debugging "방금 뭘 했더니 이렇게 됐다")
   - Editor event authoring: `openwiki/editor-event-authoring.md` + `openwiki/editor-event-commands.md`
   - Editor database: `openwiki/editor-database.md`
   - 버들항 v6 · 로마풍 항구 도시 (Python 손 도트 100×100 을 칸으로 자른 공용 타일셋 beodeul_city 23,936칸·animationStrips 1,699·구역/건물/소품 키트 120, 참고문서 4용도·정본 저장·조수 시험, 다음 판 참고 그림): `openwiki/beodeul-city.md`
   - 던전 주제 열넷 (조수 `author_dungeon` 의 숲·늪·피라미드·마법탑·마계·얼음 등 종류, 배치 가족 linear/hub/loop/vertical, 주제 장치 lever·bridge·teleporter·minecart·iceslide·sandpit, 게임 참고 inspiration, 주제 적, 새 그림 키트 이름 `bd-pick-dungeon-theme-*`): `openwiki/dungeon-themes.md`
   - 조선(바람의나라풍) 칩셋 joseon_baram · 손 도트 조각 291종+실내·사냥터·동굴 키트·오토타일 19종을 공용 번들 타일셋으로 (변환기 `build-joseon-tileset.py`, 시트 여러 장 합치기, 칸 통행 X/C/F·꼬리 복사본, 참고문서 6용도, 지도 15장 저장·장소 카드, 재실행 한 줄 `rebuild-joseon.sh`): `openwiki/joseon-baram.md`
   - 열대 군도·해적 항구 pirate_isles (`oprn-pirate`, 16px 코드 손 도트 174조각 → object-gate 통과분만 굽기 `pi_bake.py`, 순수 구성기 `pirateIslesComposer.ts` + 조수 도구 `compose_pirate_isles_map`, 해적·열대·군도 낱말 경로, 참고문서 `pi_refs.py`): `openwiki/pirate-isles.md`
   - 전국·에도 일본 번들 sengoku_edo (성하마을·여관 거리·무가 저택·성·신사/절·농촌 야외 + 다다미 실내, 손 도트 + object-gate 영수증만 굽기, 구성 도구 compose_sengoku_edo_map · link_sengoku_edo_interior, 방 구성 7개, 적대 QA 결함표): `openwiki/sengoku-edo.md`
   - 폐허·황무지 칩셋 wasteland_ruins (포스트아포칼립스 정착지·좀비 폐허 도시·판잣집 촌, modern 계열 손 도트, `compose_wasteland_map`, 정식/--dev 굽기 구분·검수 기록): `openwiki/wasteland-ruins.md`
   - 마법 학교(해리포터풍) 번들 wizarding_world · 성채 공용 벽·바닥·문과 12공간 기물·학생/교수/생물 걷기 칩(Wizarding 시트)·마법 효과를 코드 손 도트 조각 모듈로 그려 **독립 검수 PASS·해시 일치분만** 굽는다 (계약 `scripts/content/wizarding/CONTRACT.md`, 굽기 4단계, 얇은 재검수 `recheck_sheet.py`, 장소 예제): `openwiki/wizarding-world.md`
   - 하늘섬 번들 sky_island(계열 oprn-sky) · 떠 있는 섬·밑면·밧줄/돌 다리·잔교·비공정·신전 섬·실내 넷을 코드 손 도트로 그려 object-gate 통과분만 굽고, 순수 구성기 `compose_sky_island_map`(마을·신전·부두·섬 사슬·방 넷, 엔진 BFS 재검사)로 깐다: `openwiki/sky-island.md`
   - 스팀펑크 공업 도시 번들 steampunk_city · 벽돌·철·구리 거리·공장·기차역·운하·비행선 정박장 + 실내 6종 178조각(2026-11-12 그림 다시 굽기: 역할 팔레트 v3 48색·직각 지붕·Fable 한 방 + 옛 조각 색 옮김, 2026-11-13 이야기 기물 6종: 일지 책상·레버 둘·지하 입구 해치·방 사이 철문·대심장 기관 — 전부 3/4 관문 미통과·오너 면제), 구성기 `compose_steampunk_city_map`(계획→건물→소품, BFS·여백), 하늘섬은 다른 칩셋: `openwiki/steampunk-city.md`
   - SF 정거장·네온 거리 번들 sf_station · 우주 정거장 실내·연구 기지·달 기지·사이버펑크 거리 손 도트 172조각(object-gate 전량 영수증)과 맵 구성기 `compose_sf_station_map`(station·lab·street·moonbase), SF 낱말 라우팅 `src/ai/sfStationPolicy.ts`, 참고문서 `sf_refs.py`: `openwiki/sf-station.md`
   - 선사 시대 원시 세계 번들 prehistoric · 원시 부족 마을·늪·화산·공룡 화석 계곡 + 동굴·움집 실내 4 코드 손 도트(꼭짓점 Wang 바닥 9쌍, object-gate 영수증·조립 표본, 프로필 미보정), 구성기 `compose_prehistoric_map`(꼭짓점 땅 계획→빈터→집→길→소품, BFS), 그냥 동굴·던전은 던전 칩셋: `openwiki/prehistoric.md`
   - 사막·동양풍 번들 desert_east(계열 oprn-desert-east) · 오아시스 마을·바자르·궁전·피라미드 유적·대상 숙소 + 찻집·가게·알현실·묘실·함맘·여관 실내를 코드 손 도트로 그려 object-gate 영수증 통과분만 굽고(모서리 왕 타일 5벌), 순수 구성기 `compose_desert_east_map`·`compose_desert_east_room`(발 밑 재질·문 접근칸·BFS)로 깐다. 2026-11-13 첫 판 늘리기: 같은 종류의 다른 그림 100·새 집 2·새 기물 7·바닥 재질 7(Fable 한 방 — 3/4 관문 미통과·오너 면제)을 덧붙였고 구성기 사전이 게임 열쇠로 그림·재질·방 배치를 고른다(테마 세계 재고·그리기 도구 `scripts/content/world-kits/`): `openwiki/desert-east.md`
   - 북방 설원 번들 snow_north · 눈 덮인 북방 마을·얼어붙은 호수 낚시터·얼음 동굴 입구·겨울 장터 + 오두막·회관·선술집·사우나·얼음 동굴 실내 코드 손 도트 131조각(오토타일 6, object-gate 영수증·조립 그림, 프로필 미보정), 구성기 `compose_snow_north_map`, 버들항 눈 기후(theme:"snow")와의 라우팅 경계는 `src/ai/snowNorthPolicy.ts`: `openwiki/snow-north.md`
   - Editor AI panel & tools: `openwiki/editor-ai-panel.md` + `openwiki/editor-ai-tools.md`
   - 퀘스트 등록 (이벤트로만 지은 부탁 흐름 탐지 `questCandidates.ts`, 조수 `find_quest_candidates`·`register_quest_candidate`, 자료집 개요 「퀘스트 제안」, `qa:game` 경고 `quest-unregistered`, 정답표·정밀도/재현율): `openwiki/quest-register.md`
   - 조수 v2 (2026-11-24 부터 기본 켜짐, 첫 MVP 생성은 팀 실행 — 모델은 명세만, 결정론 빌더가 짓고 독립 비평가가 1배 그림을 본다; 끄기 `?assistant=v1`, v1 비교 결과): `openwiki/assistant-v2.md`
   - **조수 v2 리팩토링 진행 중 (2026-11-11~)** — `src/ai/v2` 를 고치기 전에 읽는다. 목표 폴더 구조, 규칙 일곱(요청 낱말 목록·새 관문·감싸개를 더하지 않는다 등), 진행표, 옮기는 PR 검증법(`golden.mts`): `openwiki/assistant-v2-refactor.md`
   - 조수 v2 · JRPG 가 아닌 게임의 장치 (추리·연애·공포·농장·몬스터 수집·퍼즐·액션·경제·여러 엔딩·생존 — 장치마다 런타임·도구·v2 노출·작은 일 판정 재고 표, 빈틈 U/W/N/R, 셋째 묶음 `--set 3`, 청사진 고리 설계 제안): `openwiki/assistant-v2-genre-tools.md`
   - Editor misc workflows: `openwiki/editor-workflows-misc.md`
   - 에디터 「공방」 (하네스를 에디터 안에서 사용자 계정 모델로 돌리기 — 왼쪽 막대, 실행기·저장·표면): `openwiki/editor-workshop.md`
   - 코딩 에이전트의 스토어 제출 (`npm run -s store`, 에이전트 토큰·확인 대기·검사 목록): `openwiki/store-agent-contribution.md`
   - 에셋 스토어 (편집기 안 공용 장터 — 팩 형식 `oprn-store-pack/1`, 프로젝트에 넣기·출처·크레딧, Electron 중계, 서버는 비공개 `OpenRPGMaker-store` 저장소, 게시기 `scripts/store/`(주소는 환경 변수만), Rasak·REFMAP·MV·PAW 제외 집행 지점): `openwiki/asset-store.md`
   - Editor validation: `openwiki/editor-validation.md`
   - **타일을 저작하는 모든 에이전트:** 먼저 현재 프로젝트의 `타일 → 참고문서 → 해당 용도`를 읽어라. `list_tileset_references`로 용도/자료 목록을 조회하고 `read_tileset_reference`로 MD 전 페이지와 실제 이미지를 확인한 뒤 배치한다. 코딩 에이전트는 정본(SQLite 호스트) 프로젝트를 읽어 `scripts/content/export-tileset-references.mjs`로 추출하고 이미지를 직접 연다. 이전 대화나 저장소의 옛 학습 문서만으로 대체하지 않는다. 구현·도구 계약은 `openwiki/tileset-reference-documents.md`.
   - **새 타일·타일 학습은 공용에 넣는다 (hard rule):** 특정 프로젝트에만 추가하고 끝내지 마라. 타일 그림은 `src/assets/bundled.ts` 번들로, 학습 자료는 `tiledata/<칩셋>/` 에 출처를 커밋하고 `scripts/content/prepare-*-references.mjs` 로 `src/assets/*References.json` 번들을 만들어 타일셋 정의와 `ensureBundledTilesets` 에 배선한다. 아래 「새 타일·타일 학습은 공용에 추가한다」 절을 따른다.
   - **조수에게 타일셋 까는 법 가르치기** (조수가 실제로 보는 것·업로드 타일셋에서 비는 것·참고문서/이름표/조립법 순서·재배포 금지 팩): `openwiki/teaching-assistant-tilesets.md`
   - 타일 레이어·배경 정책 (투명 여부와 홈 레이어·받침·다중 조각 제약의 분리, 커스텀 칩셋 검토 흐름): `openwiki/tile-layer-policy.md`
   - 공통 지연 툴팁 (아이콘 컨트롤 툴팁 동작 계약·명시 롤아웃 목록·문구 규칙): `openwiki/delayed-tooltip.md`
   - 데스크톱 창 컨트롤 (Windows·Linux 오른쪽 위 최소화/최대화/전체화면/닫기, macOS 신호등, 끌기 영역·톱바 여백·큰 모달 머리줄 비켜 주기, 닫기 절차 우회 금지): `openwiki/desktop-window-controls.md`
   - 편집기 다국어 (ko/en/ja/zh 언어 결정 순서·DOM 번역 계층·화면 글자 역참조 금지 계약·카탈로그 추가 절차): `openwiki/i18n.md`
   - Interior room harness: `openwiki/editor-interior-room-harness.md`
   - **월드맵 아이콘은 하네스를 거친다:** `src/harnesses/worldmap-icons/README.md` — 검수자(시점 계약: 윗면+정면 벽, 옆면 금지)가 판정하고 사용자가 http://mdc-server:18313/ 에서 받기/버리기. 결정 `harness-data/worldmap-icons/decisions.json`. 감독이 대신 고르거나 바로 번들·지도에 넣지 않는다.
   - **캐릭터 칩(RM2000 CharSet)은 하네스로 만든다:** `src/harnesses/charset-actor/README.md` — GPT 6.1 sol high가 원본 격자를 직접 자유 저작 → 결손 검사 → GIF 대기열. 사용자가 http://mdc-server:18314/ 에서 남기기/폐기만 결정한다. `npm run harness -- charset-actor produce --count 100` 또는 화면에서 시작한다. 사람 선택은 현재 그림 해시에 묶으며 실제 남긴 캐릭터만 다운로드한다. 데이터는 저장소 밖 `CHR_HARNESS_DATA`에 보존하고 프로젝트 설치는 별도다.
   - **실내는 손 도트 v5 하나 (hard rule, 2026-09-29):** 공용 실내 `atlas_biome_interior` = 손 도트 실내 v5 전용 시트(옛 Tibo·EasyRPG 실내·LPC 가구 칩셋은 폐기, 조수에게 안 보이고 거부된다). 던전·동굴은 등록 장소를 `import_region_reference` 로 가져온다 — `atlas_biome_dungeon` 을 포함한 EasyRPG 계열로 조수가 새 맵을 만드는 것은 막혀 있다(2026-10-06, `openwiki/editor-ai-tools.md` 「EasyRPG 계열 칩셋 차단」). 도구 `build_hand_interior_room`, 스킬 원본 `assistant-skills/interior-room-authoring/SKILL.md`, 편집기 「새 맵 → 실내」 기본도 이 칩셋: `openwiki/atlas-biome-interior.md`
   - `openwiki/editor-workflows.md` is now a slim index linking to the above topic pages.
   - Runtime pre-edit routing & cautions: `openwiki/runtime-pre-edit-routing.md` (read first for any runtime change)
   - 타이틀 오프닝 효과 (WebGL 빛내림·칼날 반사·물결·안개, AI 키아트 + 비전 좌표 맞춤): `openwiki/title-opening-effects.md`
   - 세계 지도 지형 편집 (조수가 대륙·해협·섬·산맥·강·숲·바닥을 ops 로 다시 그림, 월드맵 키트 빌드 경로·저장 형태 — 키트 정본은 공개 저장소 oprn-worldmap-kit, `npm run worldmap-kit:sync` 로 고정 커밋을 받는다): `openwiki/worldmap-terrain-editing.md`
   - Runtime battle: `openwiki/runtime-battle.md`
   - 픽셀을 직접 찍는 자산·전투 효과 저작: `openwiki/pixel-dot-authoring.md` → `assistant-skills/pixel-dot-authoring/SKILL.md` · `assistant-skills/pixel-fx-animation/SKILL.md` (전용 하네스가 있으면 그 경로 우선, 반려된 도형 시안을 기준작으로 쓰지 않는다).
   - pixelfx 코드 픽셀 효과 232종(MIT, `src/vendor/pixelfx`) — 전투 기술 효과·필드 상시/한 번 효과·고르기 창·조수 도구 `*_pixel_fx`, 갱신은 sync 스크립트: `openwiki/pixelfx-effects.md`
   - 배틀러 idle 애니메이션을 **새로 추가하는 절차**(표시 상자 실측 → 클립 → 창 탐색 → 패킹 → 검증, 네 계약과 함정): `openwiki/battler-idle-playbook.md`
   - Runtime action combat: `openwiki/runtime-action-combat.md`
   - Runtime sessions & state: `openwiki/runtime-sessions.md`
   - Runtime project schema & persistence: `openwiki/runtime-project-schema.md`
   - Runtime M2 flow controls: `openwiki/runtime-m2-flow-controls.md`
   - State system (authored definition, ontology, runtime application, editor surface): `openwiki/state-system.md`
   - 스크립트 샌드박스 (TypeScript 이벤트 스크립트 — `script` 명령·`scriptLibrary`·QuickJS 실행 다리·`game` API 단일 표 `apiSpec.ts`·컴파일/분석·한도·CSP): `openwiki/script-sandbox.md`
   - 높이 지형 relief (단·경사로·벽면 장식 — 편집기 붓·절벽 띠·들린 타일, 게임 걷기·들림·depth, 성능 계약, 알려진 한계): `openwiki/relief-terrain.md`
   - `openwiki/runtime-and-data.md` is now a slim index linking to the above topic pages.
   - `openwiki/architecture.md` for boot flow and ownership boundaries.
   - `openwiki/testing.md` for validation expectations.
   - 릴리스·버전 (네 축 구분, 빌드 라벨, `npm run release` 절차): `openwiki/release-and-version.md`
   - 라이선스 (에디터 SUL · 런타임 MIT · 게임 산출물 자유 · 기본 에셋 OPRN 게임 사용 · CLA, 런타임에 에디터 코드 끌어들이지 않기): `openwiki/licensing.md`
   - Parallel agent isolation & verification gates: `openwiki/agent-worktrees.md` (read before running more than one coding agent).


## Agent Configuration Map

This repo has multiple agent tooling directories. Here is what each is and whether it is tracked:

| Directory / File | Purpose | Tracked? | Canonical? |
|---|---|---|---|
| `AGENTS.md` | **Canonical agent entry point** — read this first. All agents start here. | Yes | **Yes — source of truth** |
| `CLAUDE.md` | Claude Code 자동 로드 진입점. `@AGENTS.md` 한 줄로 이 문서를 가져온다(Claude Code 는 `AGENTS.md` 를 스스로 읽지 않는다). 내용을 여기에 쓰지 말 것. | Yes | No — `AGENTS.md` 를 가리킨다 |
| `.mcp.json` | MCP server config (oprn-assistant bridge). Currently gitignored (session-local). | No (gitignored) | Yes for MCP config |
| `.kiro/` | Kiro CLI workspace config. `agents/` holds tracked custom agent profiles; `settings/cli.json` holds tracked model defaults. Invoke with an explicit model/effort when the task requires a fixed profile. | Yes | Kiro-specific |
| `openwiki/` | Project-local AI wiki (focused pages agents read before editing). | Yes | **Yes — source of truth for codebase knowledge** |
| `.agents/` | Senpi agent skills (project-local skill overrides). | No (gitignored) | Skills only |
| `.claude/` | Claude Code agent config. | No (gitignored) | Claude-specific |
| `.codex/` | Codex agent config + event logs. | No (gitignored) | Codex-specific |
| `.gjc/` | GJC agent state. | No (gitignored) | GJC-specific |
| `.qoder/` | Qoder auto-generated repowiki. **Not tracked — it duplicates `openwiki/` and went stale** (10 files still described the repo as a pnpm monorepo after the npm switch). Use `openwiki/` instead. | No (gitignored) | **No — use `openwiki/`** |
| `.qwen/` | Qwen agent config. | No (gitignored) | Qwen-specific |
| `.senpi/` | Senpi agent session state. | No (gitignored) | Senpi-specific |
| `.superpowers/` | Superpowers agent config + `sdd/qa-shots/` QA screenshots. The QA screenshots **are** tracked as authored evidence; the rest is session-local. | Partial (`sdd/qa-shots/`) | Superpowers-specific |
| `.omo/` | ULW-loop state, evidence, and rules. Partially tracked (`.omo/evidence/` and `.omo/rules/`). | Partial | State + evidence |

이 표는 실측과 일치해야 한다. 실측: 2026-07-31 정리에서 `.qoder/` 75건과 `.codex/` 5건이
"No (gitignored)" 라고 적혀 있었는데도 **tracked** 였다. `.codex/` 는 `.gitignore` 규칙이
있었지만 규칙보다 먼저 커밋돼 규칙이 무력화된 상태였다. 표를 고치는 것만으로는 부족하므로
index 에서 제거하고 `.gitignore` 에 `.qoder/` `.qwen/` `.senpi/` `.agents/` 를 추가했다.
표를 수정할 때는 `git ls-files <dir> | wc -l` 과 `git check-ignore -q <dir>` 로 검증하라.

**For any agent entering this repo:**
1. Read `AGENTS.md` (this file) — it is the canonical entry point.
2. Read `openwiki/quickstart.md` (환경·게이트 기준선·기능→파일) and `openwiki/INDEX.md` (위키 절 좌표).
3. Read `openwiki/PROJECT_WIKI.md` — it is the canonical project-specific AI map.
4. Use `.mcp.json` for MCP server config (oprn-assistant bridge on localhost).
5. Your own agent config dir (`.claude/`, `.codex/`, `.senpi/`, etc.) is session-local and gitignored — do not commit it.
6. `.omo/ulw-loop/` holds durable goal state and evidence; `.omo/evidence/` and `.omo/rules/` are tracked.

**Do not create a new agent config dir.** If your agent isn't listed, add it to this table with its purpose.

## 새 도트 그림(키트·타일·기물)은 3/4 탑뷰 관문을 통과해야 한다 (hard rule, 2026-10-13)

**손 도트·코드 도트로 새로 그린 그림(jp_city 키트·건물 정면·소품, 칩셋 조각, 실내 기물, 월드맵 아이콘, 스토어 팩 그림 등 종류 불문)은
3/4 탑뷰 검증을 통과한 뒤에만 번들·공용 DB·맵·스토어에 들어간다.** 「눈으로 봤다」「기계 지표 통과」「서브에이전트 QA 점수」는 이 관문을 대신하지 못한다.

**최종 판정 = Opus 5.5 medium 적대적 VQA (사용자 결정 2026-10-21 — 옵션 A 「서명된 사람 허용이 최종」(2026-10-20)을 대체).** 18323 에서 불합격인 그림은 다시 그린다.
- 판정기 `npm run harness -- object-gate final-review --batch items.jsonl`(또는 `--png --kind`) — `claude -p --model claude-opus-5-5 --effort medium`(로컬 Claude 경로, Argon 아님), 검사관 지시문, 한 호출 6장, 3표 만장일치, 애매하면 불합격. 기록 `final/<해시>.json` 은 그림 화소 해시·종류·프로필에 묶인다. 한 화소라도 바뀌면 다시 받는다.
- **보정된 최종 프로필의 기록만 효력이 있다**(`final-calibrate`: 숨김 표본 포함 확실 위반을 하나도 놓치지 않아야 calibrated). 현황은 `object-gate final-status`. 보정 기준을 풀지 마라 — 놓치면 지시문을 더 엄하게 한다.
- 출구(`require_pass`·`check`·시트 칸 관문·스토어·공방, TS·Python 같은 규칙): ① 서명된 사람 **거절**은 최종 차단(Opus 통과도 막는다) ② Opus 기록이 있으면 그 판정이 최종(fail = 차단, 공방 로컬만 사람 「그래도 넣기」) ③ Opus 기록이 없을 때만 옛 규칙(서명된 사람 허용 — 이제 선택 — 또는 보정된 옛 프로필의 PASS).
- **오너 면제(2026-11-12):** 오너가 «판정 없이 넣어라» 고 직접 말한 그림 묶음은 `object-gate owner-waive` 로 `waivers/<묶음>.json` 에 적는다(화소 해시·종류에 묶임, 오너의 말 원문 필수). 기본 출구는 bundle·shared·공방 로컬이다. **스토어 출구는 그 출구를 연 오너의 말이 기록된 묶음만 지난다**(2026-11-15: 오너가 스토어 관문 정책을 감독에게 맡기며 «Fable 이 만든거는 좀 쉽게 통과시키고싶음» — 이름이 `fable-` 인 묶음만 `object-gate owner-waive-extend --contexts store` 로 넓힌다. Fable 이 아닌 오너 묶음은 스토어로 나가지 못한다). 스토어 게시기(`store:publish-bundle`·`publish-buildings`)는 올리기 전에 시트 칸을 검사한다 — 기준선(`baseline-cells.txt`, main `86a9e1931` 의 번들 시트에 이미 실린 칸)·관문 통과·스토어가 열린 Fable 면제가 아닌 칸이 하나라도 있으면 거절하고, 이 검사를 끄는 깃발은 없다. 사람 거절·보정된 Opus 최종 판정이 그 위에 있다. 면제는 통과가 아니다 — 보고에 «3/4 관문 미통과 — 오너 면제» 로 쓴다. 감독·에이전트가 스스로 묶음을 만들지 않는다. 문서 `openwiki/harnesses/object-gate.md` 「오너 면제」.
- 검토 화면 `serve-holds`(http://mdc-server:18323/)는 Opus 판정·이유를 보이고 「Opus 불합격」으로 거른다. 대기열 일괄 판정은 `final-queue`, 불합격 목록(`~/.cache/opus-gate/fails.json`)이 다시 그리기 작업 목록이다.
- **감독·에이전트는 이 판정자 밖에서 그림을 통과시키지 않는다.** 기록 파일을 손으로 쓰거나, 사람 화면을 흉내 내 POST 하거나, 서명 키를 읽지 않는다.
- 새 그림을 만든 에이전트는 완료 보고에 `object-gate final-review` 결과(또는 `final-status`)를 붙인다. Opus pass 가 없으면 「3/4 관문 미통과」라고 쓴다.

- 관문의 정본은 `object-gate` 하나다: `npm run harness -- object-gate final-review|check|final-status` · 문서 `openwiki/harnesses/object-gate.md`.
- **개별 저장소(2026-10-20 분리):** 관문 코드·데이터의 공유 정본은 비공개 저장소 `MovieHolic-Plex/object-gate`(로컬 `~/z-project/object-gate`)다. 이 저장소의 네 경로(`src/harnesses/object-gate`·`src/harnesses/_core/objectGate`·`src/harnesses/_core/object_gate`·`harness-data/object-gate`)는 같은 경로·같은 바이트의 **사본**이라 모든 호출자는 그대로 쓴다. 여기서 관문을 바꾸면 평소처럼 PR 로 병합한 뒤 `npm run object-gate:sync -- export --push` 로 그 저장소에 올린다. 그 저장소에서 바뀐 것은 `import` 해서 PR 로 들인다. `status` 가 충돌을 보이면 손으로 맞추고, 영수증·승인·최종 기록 파일은 내용을 고치지 않는다.
- 옛 판정자(Claude Sonnet 5.5 high ×4 + 독립 눈, 프로필 `4d8774b517f41638` rejected) 영수증(`review`·`enqueue`)은 조언으로만 남는다. 정면형 소품(간판·건조 틀)은 종류 `front_prop` — Opus 도 종류가 맞을 때만 면제한다.
- 굽기·게시 스크립트에는 `src/harnesses/_core/object_gate` 의 `require_pass(img, kind=, context=, label=)` 를 붙인다(Python). 새 굽기 스크립트를 만들 때 이것부터 건다.
- 관문을 건너뛰거나 점수·기준을 완화하지 마라. 막히면 그림을 고치거나 사용자에게 묻는다.
- 시점 규칙 면제 종류(`flat`·`terrain`·`organic`·`debris`·`wall_mounted`)도 판정자 과반이 「종류가 맞다」고 해야 한다.
- **부품 예외:** 건물의 일부라 윗면을 혼자 보일 수 없는 부품(예: 1층 상가 띠 `jp-sf-*`)은 윗면 면제가 아니라, 그 부품을 화소 그대로 품은 **조립 건물** 그림의 영수증(kind `structure`, 같은 판정자·기준)으로 관문을 거친다. 부품을 한 화소라도 다시 그리면 덮임이 풀린다(`scripts/content/jp-city/gate_assembled.py`).

## QA 빠른 빌드(오버레이)

- 기존 Linux AppImage에서 코드 변경을 빠르게 볼 때 `npm run qa:bundle`을 쓴다.
  배포 형태·패키징·Electron 버전·`public/` 파일 삭제를 검증할 때는 `npm run package:dir` 또는 새 AppImage를 쓴다.
- 기본 산출물은 `release/qa-bundle.tgz`다. `--out <파일>`로 바꾸고 `--skip-build`로 기존 산출물을 묶는다.
- `--base <git-ref>`로 QA AppImage의 기준을 지정하면 그 기준에서 바뀐 `public/` 사본을 포함한다. 기본값은 `v<package.json 버전>` 태그이며, 없으면 `git describe --tags --abbrev=0`을 쓴다.
- `--with-demos`는 데모와 필요한 BGM을 굽고 포함한다. `--with-worker`는 워커·npm·네이티브 애드온을 빌드하고 포함한다.
  `--skip-build`와 함께 쓰면 해당 옵션으로 이미 만든 QA 산출물이 필요하다. 워커 코드가 바뀌면 `--with-worker`를 준다.
- AppImage를 풀고 QA 앱을 종료한 뒤 직접 만든 번들과 `scripts/qa/overlay-qa-bundle.mjs`만 QA 머신에 복사한다.
  `node overlay-qa-bundle.mjs qa-bundle.tgz squashfs-root`를 실행하고 출력된 `AppRun` 또는 `oprn` 경로로 연다.
- 처음 한 번 ASAR를 `resources/app`에 풀고 원본을 `app.asar.qa-orig`로 보관한다. 오버레이는 번들에 포함된 unpacked 파일을
  `app.asar.unpacked`에도 복사해 출하 앱의 탐색 순서를 유지하고, 경로를 `resources/.oprn-qa-mirrored.json`에 기록한다.
  1 GB 미만인 원본 `app.asar.unpacked`는 하드링크 없이 `app.asar.unpacked.qa-orig`에 복사한다.
  `--restore`와 `--reset`은 이 원본을 복원한다. 백업이 없으면 QA 사본이 남을 수 있다고 경고한다.
- 같은 폴더에 거듭 덮어쓰므로 생략된 데모·워커·정적 파일은 기본 AppImage 또는 이전 오버레이에서 온다.
  기본 상태에서 다시 적용하려면 `--reset`, 원본으로 돌아가려면 `node overlay-qa-bundle.mjs --restore squashfs-root`를 쓴다.
- `bake:demos`는 입력 해시가 같으면 데모 JSON을 복원하고 BGM만 채운다. 캐시는 최근 3개를 보관한다.
  `--only`·CI에서는 항상 굽는다. 강제로 다시 구우려면 `--no-cache`·`--force` 또는 `OPRN_BAKE_DEMOS_NO_CACHE=1`을 쓴다.

## 편집기 QA 와 런타임 QA 는 다른 도구를 쓴다 (hard rule)

**게임(런타임)을 브라우저로 QA 할 때 편집기 셸을 통과하지 마라. 전용 하네스가 있다.**

**출하된 데모 한 편을 넓게(맵·이벤트·상점·엔딩·전투·적대적 입력) 훑을 때는 `scripts/qa/pipeline/qa.mjs` 하나다.**
`npm run qa:runtime` 은 시나리오 하나를 반복할 때 쓰고, 여러 맵·모든 부대를 한 번에 도는 일은 파이프라인이 한다
(계획→플레이→결정적 검사→관찰 모델→검토→보고서, VM 미러 전용·운영 호스트 요청 0). 사용법·산출물·수정 큐 규칙은
`scripts/qa/pipeline/README.md`. 체크포인트 레벨은 `scripts/qa/pipeline/data/story-levels.json`(이야기 순서 누적)을 쓰고,
그 표는 `scripts/qa/runtime/fs-story-levels.mts` 로 다시 낸다 — 부대 레벨을 손으로 정하지 마라.

```bash
npm run qa:runtime          # 반복 작업 (--project <path> --scenario <name> --headed)
npm run qa:runtime:gate     # 게이트: 두 시나리오
```

결과는 `verify-shots/runtime-qa/<시나리오>/SUMMARY.md` 를 **먼저** 읽고, 거기서
"즉시 확인" 으로 표시된 PNG 만 열어라. 전량 열람은 컨텍스트 낭비다. 새 시나리오는
`scripts/qa/runtime/<name>.scenario.mjs`. 설계·근거는
`docs/superpowers/specs/2026-08-28-runtime-vision-qa-design.md`, 함정 목록은
`openwiki/testing.md`.

**늦은 단계(보스·엔딩·패배 카드·보고 장면 등)는 타이틀부터 다시 플레이하지 말고 체크포인트로 바로 들어간다:**
`npm run qa:runtime -- --scenario checkpoints --checkpoint-set <데모> --checkpoint <id|all> --parallel 2`.
세트는 `scripts/qa/runtime/checkpoints/<데모>.json`, 규칙·형식은 `openwiki/testing.md` 「런타임 QA 체크포인트」.

왜 편집기 경로로 하면 안 되는가 (실측):
- `src/app/mode.ts` 의 `enterMode` 는 play 모드에서도 `renderTopbar()` 를 호출한다 —
  톱바가 모든 스크린샷에 남고 편집기 번들·DB 연결·welcome 게이트를 전부 태운다.
- 편집기 play 모드는 실제 `@/project/store`, 출하되는 내보내기 플레이어는
  `exportProjectStoreShim` 을 쓴다. 즉 **편집기 경로로 하는 런타임 QA 는 출하물을
  검증하지 않는다.** 하네스는 `player.html` 을 띄워 shim 경로를 그대로 통과한다.

편집기 자체의 시각 QA(패널·모달·레일)는 기존 `test/e2e/` + `scripts/capture-*` 경로를
그대로 쓴다. 이 하네스는 게임 화면 전용이다.

## 편집기 AI 조수의 맵 소유권 (hard rule)

**동일 프로젝트의 맵 하나에는 기본적으로 실행 중인 조수가 최대 한 명이다.** 조회·시공·검수 모두 포함한다.
**예외 — 겹치지 않는 드래그 영역 동시 실행:** 같은 맵이라도 선택 영역이 겹치지 않는 드래그 영역 지시(`ctx.lockRegion`)는 `mapRunLocks` + `aiMapRunQueue` 가 영역 좌표별로 잠금을 갈라 동시 실행을 허용하며, 영역이 겹치거나 맵 전체를 쓰는 요청은 독립 스레드로 FIFO 대기한다.
실행기가 모델 호출·사본 생성 전에 맵 또는 영역 소유권을 확보해야 하며, 프롬프트에만 적고 끝내지 않는다.
맵 묶음 병합으로 실내/하위 맵도 수정하는 배정은 그 묶음 전체를 예약한다. 서로 겹치지 않는 맵 묶음(또는 같은 맵의 겹치지 않는 드래그 영역)만 병렬 실행한다.
맵 범위가 없는 프로젝트 작업은 전체 맵을 예약한다. 같은 맵·겹치는 영역의 후속 작업은 앞 실행 완료 뒤 최신 결과에서 시작한다.
중단 버튼이나 연결 단절만으로 예약을 풀지 않는다. 워커 종료·오류와 체크포인트 처리가 끝난 뒤 해제한다.
정본 구현·증거와 단일 companion 범위는 `openwiki/editor-ai-panel.md` 「맵 하나에 조수 한 명」·「스레드」 절을 따른다.

## Parallel coding agents (hard rule)

**두 개 이상의 에이전트가 코드를 동시에 편집하지 않는다.** 하나의 워킹트리를 공유하면 서로의
미완성 편집을 덮어쓰고, 검증이 움직이는 표적을 쫓게 된다.

1. 병렬이 필요하면 `npm run wt create <name>` 로 **에이전트마다 격리 워크트리**를 만든다.
   절차·함정은 `openwiki/agent-worktrees.md` 참조. 다른 도구가 만든 워크트리(`.herdr/`, `.claude/worktrees/`)는
   `node_modules`·`.env.local` 이 없으므로 `npm run wt -- adopt <이름> --path <경로>` 로 먼저 보정한다(dev 포트는 `npm run dev:worktree` 가 스스로 고정 배정한다; `npm run dev` 는 워크트리에서 거절된다) —
   보정 없이 실행하면 전역 tsc 가 잡혀 **저장소 설정이 깨진 것처럼 보이는 가짜 오류**가 난다 (`openwiki/quickstart.md` 1절).
   **dev 서버는 `npm run dev:worktree` / `npm run dev -- --port N` 으로만 띄운다 — `node_modules/vite/bin/vite.js`·`npx vite` 직접 호출 금지.**
   워크트리의 `node_modules` 는 메인으로의 심링크라 vite 캐시(`node_modules/.vite`)까지 공유되고, vite 는 캐시 해시에 root 를 넣으므로
   다른 체크아웃의 서버끼리 서로의 캐시를 재최적화해 덮는다(동시에 떠 있으면 상대 페이지 강제 리로드·서버 사망). 런처(`scripts/dev-server.mjs`)는
   공유 `node_modules` 를 보면 `<체크아웃>/.vite-cache/dev` 로 스스로 뗀다. 직접 부를 수밖에 없으면(`/tmp` 기준선 사본 등) `VITE_CACHE_DIR=<그 사본 안 경로>` 를 반드시 준다.
2. **저작 콘텐츠(맵·이벤트·데모) 작업은 워크트리로 병렬화하지 않는다.** 프로젝트 정본이
   워크트리 밖에서 공유되어 git 이 충돌을 못 본다 — 직렬화하거나 별도의 프로젝트 폴더/호스트 프로젝트로 분리한다.
3. 검증은 **GitHub CI** 가 한다(아래 hard rule). 로컬에서 gates·vitest 를 돌리지 않는다.
   에이전트의 "테스트 통과했습니다"와 파이프를 거친 종료 코드는 근거로 쓰지 않는다 (실측: 백그라운드 실행기가 exit 0 을 보고했으나 실제로는
   typecheck exit 2 / vitest exit 1 이었다).
4. 기준선이 빨간불이므로 게이트는 **기준선 대비 새 실패**만 회귀로 본다.

## 푸시 전에 CI 줄을 먼저 본다 — 실패 메일은 오너의 받은편지함으로 간다 (hard rule)

모든 에이전트 푸시의 행위자가 오너 계정이라, 에이전트 브랜치에서 실패한 CI 실행 하나마다 오너에게 메일이 한 통 간다.
실패는 메일이 아니라 PR 의 CI 줄(`gh pr checks <번호>`, `oprn-ci-watch`)로 먼저 본다.

1. 푸시는 `oprn-push` 로 한다: 브랜치가 자기 커밋만 갖고 있는지 보이고 푸시한다. **`openwiki/INDEX.md` 는 커밋하지 않는다**(2026-11-11 —
   생성 파일이라 `.gitignore` 에 있다. 전에는 PR 마다 다시 써서 main 에 문서 PR 이 들어갈 때마다 열린 PR 전부가 충돌했다).
   그 전에 갈라진 브랜치가 그 파일을 아직 갖고 있으면 `oprn-push` 가 지우는 커밋을 얹는다. main 을 합치다 그 파일에서 충돌이 나면 `git rm openwiki/INDEX.md` 로 푼다.
2. 스택 PR 의 밑 PR 이 스쿼시 머지되면 자기 커밋만 `git rebase --onto origin/main <옛 밑 브랜치>` 나 cherry-pick 으로 옮긴다.
   옛 밑 커밋이 딸려 오면 래칫이 줄줄이 낡는다.
3. 빨간 줄은 원인(`oprn-ci-watch` 가 index·css-ratchet·typecheck·vitest·other 로 가른다)을 고친 뒤에 다시 푸시한다.
   같은 원인으로 연속 푸시하지 않는다.

## 테스트는 GitHub CI 에서만 돈다 — 로컬 vitest·bun test·playwright test·gates 금지 (hard rule, 2026-10-25)

**이 저장소는 공개 저장소이고, PR 마다 GitHub CI(ci-fast·ci-full)가 같은 검사를 돌린다. 개발 기계에서는 테스트 러너를 돌리지 않는다.**
검증 습관, `openwiki/testing.md` 표, 훅의 "Test the changes", 감독자 지시문의 "targeted tests" 같은 문장보다 **이 규칙이 이긴다.**

막는 장치(코드): `scripts/lib/ciOnlyTests.mjs` — `vitest.*.config.ts`·`playwright.config.ts`·`scripts/verify-gates.mjs`·`bunfig.toml` 이
`CI` 가 아니면 바로 exit 1 한다. 이 장치를 지우거나 우회하지 마라.

금지 (워크트리·공유 트리·서브에이전트 모두):
- `npm test`, `npx vitest`, `node scripts/run-vitest.mjs`, `test:*`, `bun test`, `npx playwright test`, `npm run gates`·`gates:*`, 전체 `typecheck`
- 「바꾼 파일 하나만」「changed 만」「검증하려고 잠깐」도 금지다. 실측(2026-10-25): 에이전트들이 「targeted」 테스트를 겹쳐 돌려 부하가 196까지 올랐다.
- 스스로 `OPRN_LOCAL_TESTS=1` 이나 `CI=true` 를 붙이는 것.
- dirty 를 치우려고 하는 `git stash` / `stash push` / `stash pop` / `stash apply` — stash 스택은 모든 워크트리가 공유한다(`openwiki/agent-worktrees.md`).

대신:
- 검증은 바꾼 파일의 타입 검사(파일 범위 `tsc`), 실제 실행·플레이·캡처로 한다.
- PR 을 올리고 `gh pr checks <번호> --watch` 로 CI 결과를 본다. CI 가 빨가면 그 로그를 읽고 고친다. 머지는 `node scripts/merge-pr.mjs <번호>` 로만 한다(아래 hard rule).
- 에이전트의 "테스트 통과했습니다"는 근거가 아니다. CI 결과가 근거다.
- 테스트 파일을 새로 쓰는 것은 괜찮다. 돌리는 것은 CI 가 한다. 단 아래 「새 회귀 시험은 기존 파일에」를 따른다.

### 새 회귀 시험은 기존 모듈의 시험 파일에 넣는다 (hard rule, 2026-11-24)

- 버그 하나를 고치며 회귀 시험을 더할 때는 **그 모듈을 이미 시험하는 파일에 `it`/`describe` 를 더한다.** 버그마다 `test/<버그이름>.test.ts` 를 새로 만들지 않는다.
  기존 파일은 `rg -l "<고친 모듈 경로>" test/` 로 찾는다.
- 새 파일은 **그 모듈을 시험하는 파일이 하나도 없을 때만** 만든다. 이름은 버그가 아니라 모듈 이름으로 짓는다(`<모듈>.test.ts`).
- ci-fast 의 «새 시험 파일 경고»(`scripts/check-new-test-files.mjs`)가 PR 이 더한 `test/**/*.test.*` 마다 같은 주 모듈을 이미 시험하는 파일을 찾아 경고 주석으로 단다. 경고가 집을 가리키면 그 파일로 옮긴다.
- 같은 무거운 준비물(큰 프로젝트·번들 타일셋·AI 세션)은 파일 안 `beforeAll` 에서 한 번 만든다. 사례마다 다시 만들지 않는다.
- 문구(프롬프트·문서·UI 카피)를 고정하는 시험, 지운 기능만 지키는 시험은 만들지 않는다.
- 왜: 2026-11-24 기준 시험 파일 3,299개 중 거의 전부가 2026-10 이후 버그 하나마다 새로 생긴 파일이었다. 파일마다 import 비용을 따로 내서 ci-full 샤드 시간의 29~45% 가 import 였고(run 45328461701), 전체 테스트 시간은 16.5시간이었다.

예외: 사용자가 **이번 메시지에서** 로컬 테스트를 하라고 적은 경우, 그 명령만 `OPRN_LOCAL_TESTS=1` 을 붙여 돌린다.
dirty 는 `wip:` 커밋 또는 파일 사본으로 다룬다.

## PR 은 ci-fast 초록 뒤에만, 도우미로 머지한다 (hard rule, 2026-10-25)

**`gh pr merge` 를 직접 부르지 마라. `node scripts/merge-pr.mjs <PR 번호>`(= `npm run merge-pr -- <번호>`)로만 머지한다.**
도우미는 그 PR 의 현재 머리 커밋에서 ci-fast 잡(`fast`·`fast-static`·`fast-parity (k/N)` 전 N개 샤드)이
모두 초록이 될 때까지 기다리고, 초록이면 그 커밋만
(`--match-head-commit`) 머지한다. 빨강·취소·시간 초과면 머지하지 않고 로그 명령을 찍는다 — 고쳐서 푸시하고 다시 부른다.

- 왜: main 에 브랜치 보호가 없고, 전에는 ci-fast 가 PR 에서 돌지도 않았다. 에이전트가 바로 머지해 빨간 코드가 main 에 쌓였다
  (run 40185571034, #3464 의 타입 오류가 머지 뒤에야 잡혔다). 지금은 ci-fast 가 `pull_request` 에도 돈다.
- 「ci-fast 체크가 없다」는 통과가 아니다. 도우미가 기다리다 시간 초과로 실패한다.
- 도우미를 우회하려고 `--admin`·직접 `gh pr merge`·로컬 `git push origin main` 을 쓰지 않는다.
- ci-full 은 밤 1회 main 과 릴리스 전(release/next 푸시)에 돈다(머지 판정이 아니다). 빨가면 그 로그의 「기준선 대비 회귀」를 고친다.

## 새 타일·타일 학습은 공용에 추가한다 (hard rule)

**타일셋을 새로 넣거나 그 타일을 학습한 결과(참고문서 MD, 아틀라스, 조립 지침, 표본 이미지)를 만들면
한 프로젝트 행 안에만 넣고 끝내지 않는다.** 같은 작업을 하는 다음 프로젝트·다음 에이전트가 그대로 쓸 수 있게
공용 계층에 함께 등록한다. "이 프로젝트에서 보인다"는 완료 조건이 아니다.

공용은 두 갈래이고, 대상이 다르다.

### 1. 타일 그림·타일셋 정의 → 공용 번들

- 그림 파일은 `assets/` 아래에 두고 `src/assets/bundled.ts` 의 `BUNDLED_EASYRPG_CHIPSET_ASSETS` 에 항목을 추가한다.
- 칸 수·시트 높이·열 수는 `bundledChipsetFrameCount` / `bundledChipsetSheetHeight` / `bundledChipsetTilesPerRow` 에 맞춘다.
- 타일셋 정의는 `src/project/defaults/defaultAssets.ts` 에 배선해 **모든 새 프로젝트가 처음부터 그 타일셋을 갖게** 한다.
- 한 프로젝트의 `project.tilesets[...]` 에 업로드만 하고 끝내면 다른 프로젝트는 그 타일을 영원히 못 본다.
- 라이선스·출처 표기(예: `ATTRIBUTION.md`, `CC BY 4.0`)를 같은 변경에 남긴다.

### 2. 타일 학습 결과 → 번들이 소유하는 참고문서

공용 AI 문서는 `tiledata/AI-REFERENCE-CONTRACT.md`의 상세 사전·실행 순서·전체 배열·정상/오류 그림·자동 좌표 검증·레이어 정정 조건을 모두 만족해야 한다. 추상적 조언만으로 완료하지 않는다.

**학습 결과는 프로젝트 행이 아니라 번들이 소유한다.** 그래야 그 타일셋이 있는 모든 프로젝트가 같은 지침을 처음부터 갖는다.
프로젝트 행을 직접 패치하는 등록 스크립트는 **배포가 아니다** — 스크립트가 지나간 행만 갖고, 나머지는 빈 화면이 된다.

1. **출처 사본을 저장소에 커밋한다.** 선례: `tiledata/castle-tiles-rpgs/`, `tiledata/forest-villages/`.
2. **배포용 번들 JSON을 만든다.** 선례: `src/assets/sharedCastleReferences.json`(용도 4 · MD 41 · 이미지 20).
   그림은 `public/assets/castle-references/` 의 축소 사본을 쓴다. 학습·비교용 그림은 게임 소재로 잘라 쓰지 않으므로
   긴 변 820px · 128색 수준으로 줄인다 — 실측: 원본 그대로면 14.25MB, 축소하면 3.08MB다.
   생성·축소는 `scripts/content/prepare-castle-references.mjs`(`--dry` 로 대상만 확인).
   **번들 JSON 에는 이미지 바이트를 넣지 않는다.** 생성 스크립트가 dataURL 을 넣었으면 이어서
   `node scripts/content/externalize-reference-images.mjs` 를 돌려 `/assets/...` 경로로 바꾼다
   (`test/bundledReferenceImages.test.ts` 가 막는다). 실측(2026-09-25): 번들 JSON 25.9MB → 6.3MB.
3. **타일셋 정의가 그 자료를 들고 태어나게 한다.** 선례: `castleTileset.ts` 의 `referenceDocuments: createSharedCastleReferences()`.
4. **이미 있는 프로젝트에도 심는다.** 선례: `defaultAssets.ts` 의 `ensureBundledTilesets` 안 `ensureSharedCastleReferences(...)` —
   빠진 용도만 덧붙이고, 저자가 직접 쓴 문서나 공유 포인터는 건드리지 않는다.
5. **파생 타일셋은 원본을 공유한다**(`referenceSourceTilesetId`). 선례: `castle_courtyard_harbor` → `opengameart_castle`.
6. 검증은 새 프로젝트와 기존 프로젝트 **양쪽**에서 한다. 새 프로젝트만 보면 4번 누락을 못 잡는다. 화면 증거를 `verify-shots/<주제>/` 에 남긴다.

같은 형태의 선례가 더 있다: `src/assets/sharedVillageObjects.json` + `ensureSharedVillageObjectReferences`,
`forestHarmony` + `ensureForestHarmonyReferences`.
이미 배포된 공용 맵 다운로드(`public/assets/region-references/*.oprn.json`)나 원격 행에만 자료를 밀어 넣어야 할 때는
`scripts/content/register-*.mjs` 를 쓴다 — 그 경로는 배포가 아니라 **소급 적용**이다.
원격에 쓰는 스크립트는 명시적 스위치(`--remote` 등)가 있을 때만 원격을 건드린다.
다른 프로젝트·외부 에이전트에 자료를 넘길 때는 `scripts/content/export-tileset-references.mjs` 로 추출한다.

### 3. 왜 강제인가

- 참고문서는 `project.tilesets[id].referenceDocuments` 라는 **프로젝트 행 안의 필드**다. 번들에 없으면 새 프로젝트는 아무것도 못 본다.
- 실측 1: Slates 32px 자료(4용도 / 14 MD / 109 이미지)를 `rpg-zzu-slates32-38e6` 한 행에만 넣어 두었고, 다른 프로젝트에서는 빈 화면이었다.
- 실측 2(2026-09-22): 성채 학습을 `register-castle-references.mjs` 로 프로젝트 행 몇 개에만 심어서,
  성 타일셋을 가진 프로젝트 8개 중 6개가 참고문서 0개였고 새 프로젝트는 항상 0개였다.
  번들 소유(`ensureSharedCastleReferences`)로 옮긴 뒤 새 프로젝트와 기존 프로젝트 모두 4용도를 갖는다.
- 학습을 프로젝트마다 다시 하는 비용은 이미지 수십 장을 매번 다시 읽는 비용이다.

## 프로젝트 정본 저장은 필수 (hard rule)

**에이전트는 게임/맵/이벤트 콘텐츠를 실제 프로젝트 저장소에 저장하고 다시 읽기 전에는 완료로 보고하지 않는다.**
현재 정본은 Electron 또는 팀 프로젝트 호스트가 관리하는 `project.sqlite` + `assets/`다.
LegacyDb는 과거 데이터 이관·복구 경로이며 새 콘텐츠 작업의 필수 연결이 아니다.
실행·백업 계약은 `openwiki/team-project-host.md`, 제거 현황은 `openwiki/storage-retirement.md`를 따른다.
사람 여러 명이 같이 편집하는 「팀 협업」(초대·참여·권한)은 2026-10-21 부터 @deprecated 다 — 진입점은 `electron/shared/teamCollab.ts` 의 `TEAM_COLLAB_ENABLED=false` 뒤에 숨었다. 저장 호스트 자체는 그대로다.

1. 콘텐츠 작업 전에 **프로젝트 폴더 또는 호스트 주소와 project id**를 확인한다.
   저장 대상에 접근할 수 없으면 대상 연결 정보를 요청한다. 임시 메모리 세션으로 대체하지 않는다.
2. 편집기는 실제 저장 브리지가 연결된 상태에서 store flush, 헤드리스 도구는 같은 SQLite
   저장소 API를 사용한다. 원격 호스트 프로젝트는 해당 호스트의 저장 서비스를 사용한다.
   실행 중인 호스트의 DB를 별도 프로세스에서 직접 수정하지 않는다.
3. 저장 후 같은 대상을 다시 load하여 변경을 확인하고 **project id, 저장 대상, 재로드 근거**를 보고한다.
   SQLite 폴더에 실제 저장한 결과는 완료 근거다. JSON export만으로 이를 대체하지 않는다.
4. `?blankProject=1` / `?freshProject=1` / `dev-showcase`, 브리지 없는 정적 preview,
   메모리 어댑터 또는 저장이 비활성화된 세션에서 저장 버튼을 누른 결과는 정본 저장 증거가 아니다.
5. 순수 엔진/에디터 코드 변경과 단위 테스트용 최소 fixture는 콘텐츠 저장 의무가 없다.
   사용자가 명시적으로 “DB 없이 fixture만 / 코드만”을 요청한 경우도 예외다.
   스키마·저장 계약 검증과 테스트 실행 제한은 기존 규칙을 따른다.
6. 기존 LegacyDb 데이터의 삭제·서비스 종료는 데이터 이관 완료와 별도 작업이다.
   원본 프로젝트·기록·에셋이 보존되고 대상에서 재로드되는지 확인하기 전에는 폐기하지 않는다.

7. **LegacyDb·Supabase에 임의로 쓰지 않는다.** 읽기·조회는 무해하지만, 사용자가 이번 작업에서
   명시적으로 시키지 않으면 원격에 쓰지 않는다. 정본이 아닌 곳에 사본을 만들면 어느 쪽이 진짜인지
   아무도 모르게 된다 — 실측: Slates 32px 참고문서 이관에서 옛 강제 규칙을 따라 Supabase에도 썼고,
   사용자가 지적했다. 옛 문서의 "정본은 Supabase 행" 문장은 SQLite 호스트 도입(2026-09-18) 이전 것이다.

## Agent rules

- Treat `openwiki` as working context, not product UI.
- If you change architecture, editor workflows, runtime data shape, persistence, or test strategy, update the matching `openwiki/*.md` page in the same change.
- Keep project-specific knowledge inside this repo's `openwiki` directory. Other projects should have their own `openwiki/PROJECT_WIKI.md` and focused pages.
- Do not store API keys or live credentials in wiki files, scripts, evidence, or commits.
- Prefer focused validation. For UI changes, include browser evidence. For schema/runtime changes, include tests that prove load, migrate, save, and play behavior as relevant.
- **버전을 손으로 올리지 마라.** 릴리스는 `npm run release` 하나로 자르고, 매 머지에 끌려 올리는 것이 아니다.
  커밋 메시지가 릴리스 노트의 원본이다 — `feat:`/`fix:`/`refactor:` 규약을 지켜라. 네 버전 축(앱 · 문서 스키마 · 로컬 스토어 · 발행 게임)의
  구분과 절차는 `openwiki/release-and-version.md`.
- For **authored game content**, validation is incomplete until **canonical project store load after save** succeeds (see hard rule above).
