# 몬스터 수집 종 스프라이트 하네스 (`monster-collect-species`)

몬스터 수집(포켓몬류) 장르 **전용** 하네스다. 도감 시드의 종마다 상대 앞모습·내 몬스터 뒷모습 전투 스프라이트(64×64)와 대기·공격·피격 애니메이션 스트립, 따라다니기 걷기 칩을 만든다. JRPG 일반 적 그림은 여기서 만들지 않는다(`src/editor/aiDatabaseGeneration.ts`). 구조 규칙은 [README](README.md), 목록은 `src/harnesses/INDEX.md`.

## 픽셀화·배경 마스크·고정 격자 계약

- **고정 격자 (`--block N`)**: 동일 생성 시트에서 프레임을 추출할 때 `pixelize(source, maxColors, { block: n })`(2~40 정수)로 블록 크기를 고정할 수 있다(`import --block N`은 정적 그림과 `--action` 줄 모두 지원, 범위 밖·소수·NaN 거부, `run.json`에 `fixedBlock` 기록).
- **배경 마스크**: 마젠타뿐 아니라 `alpha < 128`도 배경으로 처리한다. 모서리 표본 과반이 `alpha < 128`이면 alpha·마젠타 마스크만 쓰고 모서리 RGB flood를 추측하지 않는다(투명 픽셀의 숨은 RGB가 불투명 전경을 지우는 문제 방지). 과반 투명 모서리가 없는 입력만 기존 모서리 색 flood를 유지한다.

## 빠른 시작

```bash
npm run harness -- monster-collect-species status                       # 시드의 종별 진행
npm run harness -- monster-collect-species front --species sparkit --n 6 # 앞모습 후보 6장 → sheet.html
npm run harness -- monster-collect-species pick --species sparkit --side front --run <run> --candidate 2
npm run harness -- monster-collect-species back --species sparkit --n 3  # 고른 앞모습으로 뒷모습 후보
npm run harness -- monster-collect-species pick --species sparkit --side back --run <run> --candidate 1
npm run harness -- monster-collect-species build                        # 번들 굽기(스프라이트 + 대기 스트립 + manifest) + 검사
npm run harness -- monster-collect-species action --species sparkit --side front --action attack --n 2
npm run harness -- monster-collect-species pick --species sparkit --side front --action attack --run <run> --candidate 1
npm run harness -- monster-collect-species preview                      # 대기·동작 재생 HTML
npm run harness -- monster-collect-species import --species sparkit --side front --raw <PNG> --block 8
npm run harness -- monster-collect-species refit [--species <id>]       # 격자 유지한 채 64 규격 재맞춤
npm run harness -- monster-collect-species grid                         # 원본 블록·도트 칸 수·축소 배율 보고
```

- 새 종은 `harness-data/monster-collect-species/seed.json`에 먼저 적는다(`evolvesFrom`을 적으면 앞 단계 앞모습을 참고로 생성).
- 시험 실행은 **`MONSTER_HARNESS_SANDBOX=<폴더>`** 로 격리해 커밋된 `seed.json`·`ledger.json`·번들을 건드리지 않는다.
- 이미지 서버: god-tibo-imagen `POST /v1/generate/json`(`OPRN_HARNESS_IMAGE_URL`, 기본 `http://mdc-server:8091`, 502 시 1회 재시도).

## 캠페인·전투 배선 — 「번들에 종이 있으면 그 그림」

1. 시드의 `campaignSpeciesId`(예: `mx_species_coalbit`)가 캠페인 종 ↔ 하네스 종 대응의 정본이다(캠페인 60종 전부 연결).
2. `build`(자동) 또는 `manifest`가 `src/assets/harnessMonsterBundle.json`(이미지 바이트 없음)을 갱신한다.
3. 런타임 입구 `src/assets/harnessMonsterArt.ts`:
   - 리소스 id `harness-monster-<하네스종>-<front|back>` → `generatedAssetResourceResolver.ts`가 `/assets/harnesses/monster-collect-species/<종>/<면>.png`로 해석하며 `resourceReferenceValidation.ts`·`monsterResourceCatalog.ts`·`collectWebExportAssets`에 자동 연결된다.
   - 대기 스트립(64×N)은 `battlerIdleAnimation()`이 image-strip으로 반환하며, 내 몬스터(`backResourceId`)·상대(`monsterResourceId`) 모두 `applyIdleAnimationToImage`가 적용된다.
4. `roster.ts`(`configureExpeditionRoster`)는 앞·뒤가 모두 번들에 있으면 `graphic.monsterResourceId/backResourceId`를 번들 그림으로 쓰고, 번들에 없는 종만 `mx_art_*`로 폴백한다.

## 파일

| 경로 | 무엇 |
|---|---|
| `src/harnesses/monster-collect-species/harness.ts` · `node/cli.ts` | 매니페스트(`monster-collect` 전용) · CLI |
| `pixel/{grid,tidy,downscale,fit,pipeline}.ts` | 격자 복원·정리(20색)·하이라이트 보존 축소·64 바닥 정렬 |
| `prompts/prompts.ts` · `checks/{checks,eyes,eyeTable}.ts` | 앞/뒤/진화 프롬프트 · 스프라이트/눈/정답표 검사 |
| `anim/{idle,row,poses}.ts` | 대기 4프레임(정수 이동) · 큰 동작 가로 한 줄 생성 · 스킬 자세 매핑 |
| `field_chip.py` | 따라다니기 24×32 걷기 칩 저작·파생(`derive`)·8종 시트 굽기 |
| `harness-data/monster-collect-species/{seed,ledger,eyes,human-verdicts}.json` | 도감 기획·선택 기록·눈 정답표·사용자 최종 승인 해시 |
| `harness-data/monster-collect-species/grids/<종>-<면>.png` | 고른 격자 도트 원본(`build` 입력) |
| `public/assets/harnesses/monster-collect-species/<종>/` | 번들 스프라이트(64×64)·`anim/<면>-<상태>.png`·`anim.json`·`field/chips-<n>.png` |

## 격자 계약 (64×64)

- **논리 화소 1 = 화면 2px**(480×320 = GBA 240×160의 2배). 전투 표시 **64×64 캔버스 → 128px(정수 2배)**.
- 몸 내용 긴 변 **56px 이내**(`MAX_INK_SIDE`), 바닥 정렬, 대기 스트립 `64×N`. 몸집 목표 `BODY_SIZE` front 46 · back 50(진화 단계 ×1.08 · ×1.15).
- 생성 블록(7~15px → 60~130칸)은 `fitSprite`가 64 캔버스에 맞춰 전 종이 같은 격자 밀도를 갖는다. 규격 변경 시 `refit`으로 생성 없이 재맞춤한다.

## 디자인 규칙(v4) · 눈 검사표(`eyes.json`) · 동결 기준종

### 디자인 규칙 (`DESIGN_RULES_VERSION = 4`)
1. **시그니처(`signature`)**: 종마다 한 부위만 크게 과장(원작 특징 복제 금지).
2. **1단계 chibi 비례**: 머리 40~50%·큰 눈·둥근 실루엣(볼터치·하트·스티커 금지). 진화할수록 시그니처 확대·자세 변화(최종형 머리 25~35%).
3. **실루엣 구별**: 64px 검정 마스크에서 구별되어야 하며 `similarSilhouettes`가 앞모습 IoU ≥ 0.75 짝을 경고한다.
4. **색**: 몸 색 3~4개 + 시그니처 포인트 색 1개(`accent`).
5. **눈·하이라이트 우선**: 앞모습 눈동자 안 흰 하이라이트(`L≥0.85, 채도≤0.055`) 필수, 어두운 구슬눈 탈락. 축소 시 `downscale.ts`의 `findHighlights`/`preserveHighlights`가 하이라이트를 자동 보존한다. 뒷모습에는 눈을 그리지 않는다.

### 눈 정답표 (`harness-data/monster-collect-species/eyes.json`) & 동결 검사 (`checks/eyeTable.ts`)
- **검증 항목 V0~V8**:
  - `V0` 상자 안 실제 눈(어두운 칸 + 흰 하이라이트) · `V1` 상자+둘레 1칸이 몸 안(허공 금지) · `V2` 둘레 어두운 칸 ≤30% · `V3` 살갗–눈동자 밝기 차 ≥0.3 · `V4` 3/4·정면 배치 규칙 · `V5` 상자 밖 잔상 ≤3칸 · `V6` 뒷모습 눈 없음 · `V7` 사각 틀 금지·계통 양식 일치 · `V8` 동결 종 RGBA 해시 일치.
  - **눈자루 예외(`anatomy: "stalk"`, 게 계통 `coralpin`·`reefguard`·`atollclamp`)**: `checks/eyes.ts` `checkStalkBall`(어두운 테 안 크림 흰자 ≥2·눈동자 ≥2·흰 반짝임 ≥1)을 적용하고 V1·V2·V4를 면제한다.
  - `accept` 키는 실제 실패 목록과 정확히 일치해야 통과한다(`test/harnesses/monsterCollectSpecies.test.ts`).
- **최종 승인 & 동결 종**:
  - 60종 전체 눈 도감(`eye_catalog_r6.py`) 및 게 계통 3종은 사용자 전수 승인되어 `harness-data/monster-collect-species/human-verdicts.json`에 앞·뒤·칩 PNG SHA-256으로 잠겨 있다(번들 전용, 스토어 팩 미게시).
  - **동결 기준종 (`style: reference`, V8 해시 잠금, `cli.ts frozenSpecies()`)**: `#7 rootpig` · `#8 frondhare` · `#10 brookraft` + **아스트라 스타터 3계통 9종**(아래 절) — 동결 종은 V8 해시만 검사하며 앞모습 눈 규칙 오류는 경고로 낮춘다. 한 화소라도 바뀌면 V8 시험이 실패하므로 재작화 시 새 사용자 승인과 해시 갱신이 필요하다.

## 애니메이션 (`anim/idle.ts` · `anim/row.ts` · `anim/poses.ts`)

- **대기(`anim/idle.ts`)**: 생성하지 않는다. 고른 스프라이트를 정수 1px씩 움직여 4프레임 생성(0번 = 원본, 발 줄 고정, `motion.flicker: "flame"` 지원).
- **큰 동작(`anim/row.ts`)**: `animation.actions` 동작마다 N프레임을 2172×724(3:1) 참고 그림 위에 가로 한 줄로 생성한다.
- **발사 위치(`anim.json` `emit`)**: `build`가 `spriteEmitPoint`(`src/battle/pokemonMoveMotion.ts`)로 계산하며 시드 `emit`이 우선한다.
- **스킬 자세(`anim/poses.ts`)**: `tackle`(무속성 맞닿기) · `special`(속성 발사) · `buff`(자기/아군) · `hurt`(피격).

## 검사 (`build` · `check`)

| 항목 | 기준 | 수준 |
|---|---|---|
| 캔버스 · 몸 크기 | 64×64 바닥 정렬 · 긴 변 56 이내 | 오류 |
| 색 수 · 마젠타 잔점 | `style.maxColors`(20) 이하 · 마젠타 점 0 | 오류 |
| 실루엣 겹침 · 윤곽 · 외톨이 점 | 64px IoU ≥ 0.75 · 실루엣 어두운 선 ≥ 85% · 외톨이 ≤ 12% | 경고 |
| 앞·뒤 색 일치 | 뒷모습→앞 팔레트 평균 최근접 거리 ≤ 0.06 | 경고 |
| 대기 / 동작 프레임 | 대기 0번=원본·발 고정, 동작 캔버스·색·마젠타 | 오류 |

단위·애니메이션·번들 시험: `test/harnesses/monsterCollectSpecies.test.ts`, 노드 타입 검사 `npx tsc -p src/harnesses/tsconfig.node.json`.

## 따라다니기 걷기 칩 · 종 다섯 면 단일 정본 계약

- **걷기 칩 (`field_chip.py`)**: `field_chip.py derive --species <id>`가 고른 앞(아래·옆)·뒤(위) 그림을 줄이고 앞모습 가장 어두운 색 1px 윤곽으로 24×32 12프레임 걷기 칩을 결정적으로 생성한다(`eye_catalog_r6.py` 종은 앞모습 홍채 최빈 유채색으로 칩 눈 보강). `bake`가 8종씩 `public/assets/harnesses/monster-collect-species/field/chips-<n>.png`(288×256, **칸 번호 덧붙이기 전용**)와 `field/index.json`을 굽고, `harnessMonsterArt.ts`가 `oprn-charset-harness-monster<n>`으로 등록한다.
- **다섯 면 단일 정본(`src/project/monsterSpeciesCoherence.ts`)**: 초상 · 전투 앞모습 · 전투 뒷모습 · 따라다니기 걷기 칩 · 파티 아이콘은 반드시 같은 종 원본 묶음(`harness:<id>`)에서 나와야 한다. `qa-game check`(`scripts/qa-game/lib/monsterCoherence.ts`)가 면 혼합(`monster-surface-mixed`)·기본 칩 대체·팔레트 불일치·칩 잘림·계통 혼합·진화 크기 미증가를 차단한다.

## 아스트라 스타터 세 계통 전면 교체 (2026-10-24, 최종 승인본)

스타터 9종(3계통 × 3단계)은 사용자 최종 승인을 받은 세 계통으로 고정되어 있으며 `authored/` 수동 덧칠 파일 없이 순수 격자 원본으로 굽는다.

- **계통**: 풀 = 연꽃 여우원숭이(토리프 → 실바리온 → 벨데로드) · 불 = 불꽃 양털 숫양(숯꼬미 → 불박치 → 마그렉스) · 물 = 파도 볏 범고래(아가핀 → 마린웨이 → 네레이드). 캠페인 종 id 유지(`mx_species_spriglet` 등).
- **도구·설치**: `scripts/content/monsters/astra-starters-4/`(`gen.sh` · `blind.py` · `stage_sheet.py` · `line_sheet.py` · `install.py`). 모래상자(`MONSTER_HARNESS_SANDBOX`)에서 단계별 진화 생성(`evolvesFrom`) 및 블라인드 검수 후 `install.py`로 격자·`humanApproval` 해시를 정본으로 이관하고 `build`한다.
- **동결**: 9종 모두 `eyes.json` 동결 기준종(`style: reference`)으로 등록되어 V8 해시로 보호된다.
