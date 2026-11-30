# Pokemon character motion harness — native contract 2 (`pokemon-character-motion`)

몬스터 수집 장르 캐릭터의 생성 원본 → native 후보 → 구조 검사 → 재생 검수 → 관문 → 로컬 결과물. 위치는 `src/harnesses/pokemon-character-motion/`, 시드는 `harness-data/pokemon-character-motion/seed.json`. CLI만 있으며 자동 생성·에디터 화면·조수 도구·정본 쓰기는 없다.

## 원본 규격과 엔진 컨테이너 (`VERSION=pokemon-motion-2`)

**Emerald 일반 인물의 원본 프레임은 16×32다. 에디터의 EasyRPG 24×32 칸은 출하 컨테이너이며 그림 규격이 아니다.** 옛 24×32 source provenance/검수는 읽기·build에서 거부한다.

| 대상 | 실제 계약 |
|---|---|
| 걷기 native | 한 칸 16×32, 한 역할 48×128, 3열×4행 |
| native 포즈 순서 | 행 `up/right/down/left`; 열 `stepA/idle/stepB`; 정지 1; 재생 `[0,1,2,1]` |
| native 잉크 | 폭 ≤ 16, 높이 18~22, top 10~13, feet bottom exclusive 30~32 |
| native 팔레트 | 전체 12포즈 합집합 ≤ 15 불투명색 + 투명색 (이진 알파) |
| 에디터 어댑터 | native 16px를 24px 칸의 `x=4`에 그대로 복사(역할 72×128 / 8인물 팩 288×256, 늘리기 금지) |
| 트레이너 정적 그림 | 별도 64×64 · 15색 `kind:portrait` (`field 16×32`와 혼동 금지) |
| 범용 오프닝 클립 | 기본 64×64 · 15색 (명시 64×96 가능) |

원본 측정·SHA는 `harness-data/pokemon-character-motion/emerald-native-reference-contract.json`에 둔다. Nintendo 원본 PNG는 외부 폴더에만 두고 Git·공용 출하에 넣지 않는다.

## 실행과 저장 경계

16역할: `hero` `rival` `professor` `nurse` `merchant` `mother` `resident` `gym_leader` `company_agent` `captain` `worker` `explorer` `student` `ranger` `moon_leader` `hiker`.
`POKEMON_MOTION_SANDBOX` 또는 `--sandbox /absolute/path`로 격리한다(기본 `harness-data/pokemon-character-motion`).

```bash
npm run harness -- pokemon-character-motion status --sandbox /path/review
npm run harness -- pokemon-character-motion import --sandbox /path/review \
  --role hero --source /path/hero.png --prompt-file /path/prompt.txt --sampling raster
npm run harness -- pokemon-character-motion import --sandbox /path/review \
  --role hero --source /path/native48x128.png --prompt-file /path/origin.txt --native
npm run harness -- pokemon-character-motion check --candidate /path/candidates/hero-...
npm run harness -- pokemon-character-motion preview --candidate /path/candidates/hero-...
npm run harness -- pokemon-character-motion review --candidate /path/candidates/hero-... \
  --who supervisor --why '방향·발·상체·루프 재생 검수' --verdict pass --evidence /path/walk.webm,/path/review.json
npm run harness -- pokemon-character-motion gate --candidate /path/candidates/hero-...
npm run harness -- pokemon-character-motion build --candidate /path/candidates/hero-... --out /path/output/hero
```

- `check`/`gate --structural-only`는 구조 검사뿐이며 build 권한이 아니다. 일반 `gate`는 현재 그림·구현·원본·프롬프트 해시에 묶인 재생 검수 판정이 필요하다.
- `build` 산출: `charset.png`(48×128 native) + `editor-charset.png`(72×128, `x=4` 투명 패딩) + `motion.json`(`editorAdapter.resize=false`).

## 트레이너 정적 그림 64×64 (`portrait-import`)

```bash
npm run harness -- pokemon-character-motion portrait-import --sandbox /path/review \
  --role hero_back --source /path/existing-generated64x96.png --prompt-file /path/prompt.txt [--native]
# 이후 check → preview(1·2·3배 정적) → review → gate → build
```

- 역할: 16 cast 역할 또는 `hero_back`.
- 생성 원본은 잉크 크롭 후 **단일 균일 배율**로 최대 62×62 nearest 샘플링(x 중앙, bottom exclusive 63, `alpha>=128`, 15색 양자화; `--native`는 직접 저작한 64×64를 변형 없이 보존).
- 계약: `{width:64, height:64, maxOpaqueColors:15, alphaThreshold:128, fitInkMax:62, bottomExclusive:63, margin:1}`. 64×96은 import 입력만 허용하고 완성 native로 거부한다.
- 산출: `portrait.png` · `provenance.json` · `review.json` · `gate.json` · `motion.json`(`kind:portrait`). 검증: `node src/harnesses/pokemon-character-motion/node/verify-portrait.mjs`.

## 생성 원본 가져오기 · 구조 관문 · 오프닝 클립

- **샘플링 모드**: 기본 `--sampling raster`(상단 6행 두개골 중심 정렬 + 12포즈 공통 배율 + 고정 phase 0.5 + 공통 15색, `commonScaleFit` 기록). `--sampling grid --block 2..40`은 호환 격자 importer.
- **구조 검사**: 16×32×12포즈, 이진 알파, 두개골 `root jitter <= 1`, 머리 폭/높이비 `<= 1.25`, 머리/몸통 면적비 `<= 1.30`, `stepA/B` 하체 변경 `>= 4px`, 허용 1px root bob 등록 후 상체 변경률 `<= 0.36`(Lab `>= 0.12`). **픽셀 수치는 방향·다리 교대 의미를 증명하지 못하므로 재생 검수가 필수다.**
- **오프닝 클립 (`clip-import`)**: `--columns 3 --rows 2 --frame-width 64 --frame-height 64 --fps 6 [--clip-spec JSON] [--native]`. 2~64프레임, 1~24색(Emerald 기준 15색), `translation-only` 거부.
- **집중 제어**: `node src/harnesses/pokemon-character-motion/node/verify.mjs [--raster | --clip-raster | --references /path/external-emerald-reference]`.

## 직접 저작 · 주인공 품질/충실도 관문 · 공용 등록

- **직접 Python 네이티브 저작 (`scripts/asset-gen/pokemon-characters/`)**: `build.py` · `prepare-review.py`로 16×32 걷기·64×64 초상·384×64 교수 클립을 리사이즈·양자화 없이 직접 생성(`authoring.json`, `method="python-native-pixel-authoring"`).
- **주인공 품질 관문 (`quality_gate.py`) & 원작 충실도 모드**:
  - 독자 저작 주인공은 `harness-data/pokemon-character-motion/hero-quality-rubric.json`(85/100 이상, 축별 하한, 치명 결함 0, 독립·루트 이중 검수, 68×32 4프레임 GIF 검증)을 통과해야 한다.
  - 사용자 요청으로 원작 Emerald Brendan 픽셀과 ≥95% 일치를 목표로 하는 **reference-fidelity 모드**(`scripts/qa/runtime/pokemon-reference-fidelity.py`, 전 포즈 RGBA·IoU ≥ 0.95, 130ms GIF, `quality.hero={mode:'reference-fidelity'}`)도 지원한다(원작 파생 출처는 `scripts/asset-gen/pokemon-characters/references/ATTRIBUTION.md`에 명시).
- **공용 등록 (`scripts/content/register-pokemon-character-motion.mjs`)**: 16역할·17초상·6교수 포즈를 게이트 통과 후 등록하며, 변경·신규 걷기 역할은 [pokemon-character-casting](pokemon-character-casting.md)의 현재 그림 해시에 묶인 사용자 Allow(`selection.humanReview.dataDir`)를 필수로 확인한다. 정본 적용(`apply-emerald-native-motion.mjs`) 후 공식 호스트 CAS 저장·재로드와 독립 `player.html` 런타임 QA가 필요하다.
