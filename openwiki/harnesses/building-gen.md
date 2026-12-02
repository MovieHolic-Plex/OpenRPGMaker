# building-gen — 통합 건물 부품·조합 생성 하네스 (레거시 별칭: `building-kit`)

OPRN 5대 `*-gen` 라인업(`tile-gen` · `object-gen-v2` · `char-gen-v2` · `face-gen` · **`building-gen`**)의 건물 생성 정본 하네스다.
기존 `building-kit`은 `aliases: ["building-kit"]` 호환 별칭으로 유지되며, 모든 기존 부품 엔진(`src/harnesses/building-kit/`)·시드(`harness-data/building-kit/`)·명령이 깨짐 없이 연결된다.

- **진입점**: `npm run harness -- building-gen <status|parts|combine|vqa|pack>` (별칭 `npm run harness -- building-kit <단계>`)
- **코드**:
  - 통합 CLI·조합·VQA·팩: `src/harnesses/building-gen/{harness.ts,node/cli.ts,cli.py,combine.py,vqa.py,pack.py}`
  - 부품·조립·팔레트·판 엔진(호환 유지): `src/harnesses/building-kit/{assemble.py,dot.py,palette.py,gate.py,harness.py,rounds/wall_expansion/*.py}`
- **시드**: `harness-data/building-gen/seed.json` (+ 4개 바이옴 시드 `harness-data/building-kit/<테마>/{seed.json,palette.json}`)
- **에이전트 스킬**: `assistant-skills/building-gen/SKILL.md` + `references/{parts,combine,pack}.md`

## 1. 4대 핵심 개념

| 개념 | 의미 |
|---|---|
| **Kit** | 잠긴 바이옴 팔레트 + 재사용 16px 부품(지붕·벽·층 띠·기단·`2×2`/`3×2`/`3×3` 대형 개구부·첨탑) |
| **Archetype** | 1~5동 깊이 계층 구조 원형 9종(`compact_hall`, `townhouse_2f`, `grand_hall_3f`, `l_wing_left/right`, `courtyard_palace`, `side_tower_hall`, `twin_tower_sanctum`, `citadel_wall_5mass`) |
| **Blueprint** | `Archetype × Kit × 개구부` 조합 레시피 — 64채 큐레이션 기준셋 + 6,400+ 자동 조합 후보 풀 |
| **Pack** | 검증 통과한 건물 1× PNG와 `walkGrid`/`door` 통행성을 묶은 `oprn-store-pack/1` 폴더 |

## 2. 명령 체계

### 현황 (`status`)
```bash
npm run harness -- building-gen status [theme]
```
4대 바이옴 부품 수(100종: 확장 키트 71+ 기본 판), 13개 머티리얼 키트 × 9개 아키타입 조합 용량, 기존 `building-kit` 판/검수/pick 현황을 함께 보여 준다.

### 부품 저작·점검 (`parts`)
```bash
npm run harness -- building-gen parts list [--theme fantasy-kingdom|beodeul-noble|desert-oasis|northern-snow] [--kind roof|wall|extra|band] [--json]
npm run harness -- building-gen parts palette <theme> [--check]
npm run harness -- building-gen parts validate [<theme>]
npm run harness -- building-gen parts draw <theme> <round> [--agent] [--lines A,B,C] [--jobs N]
npm run harness -- building-gen parts dry <theme> <round> <key>
npm run harness -- building-gen parts gate <theme> <round>
npm run harness -- building-gen parts projection [--out <dir>]
```

### 조합·조립·검증 (`combine`)
```bash
# 카탈로그 확인 (13 Material Kits × 9 Archetypes, 64 기준셋 + 6,400+ 후보)
npm run harness -- building-gen combine catalog [--theme T] [--group G] [--json]

# 결정적 Blueprint 계획 (기본 240채, 8개 그룹·4개 바이옴 균형, assemble.py 구조 관문 통과분만 수록)
npm run harness -- building-gen combine plan --count 240 --seed 42 --mode mixed|generated|baseline --out qa-runs/harnesses/building-gen/plan240.json

# 일괄 조립 (1× 정본 PNG + 2× 배경 장착 미리보기 + report.json + 16채 단위 검수 시트)
npm run harness -- building-gen combine build --blueprints qa-runs/harnesses/building-gen/plan240.json --out qa-runs/harnesses/building-gen/batch
npm run harness -- building-gen combine build --preset 64 --out qa-runs/harnesses/building-gen/preset64
npm run harness -- building-gen combine build --plan 48 --seed 7 --out qa-runs/harnesses/building-gen/quick48

# 사후 화소·관문 무결성 검증 (16px 배수 · av=0 · blk=0 · pv=0 · holes=0 · A1~A16 FAIL=0)
npm run harness -- building-gen combine verify qa-runs/harnesses/building-gen/batch [--json]
```

### 시각 검수·선택·3/4 관문 (`vqa`)
```bash
# combine build 결과에 대한 자체완결 HTML 검수 시트
npm run harness -- building-gen vqa sheet qa-runs/harnesses/building-gen/preset64 [--out <html-path>]

# 레거시 판 기반 마감·독립 Opus 검수·사람 선택·마을 배치·3/4 관문
npm run harness -- building-gen vqa finish|review|pick|reject|village|objgate ...
```

### 스토어 팩 컴파일 (`pack`)
```bash
npm run harness -- building-gen pack qa-runs/harnesses/building-gen/preset64 \
  --out qa-runs/harnesses/building-gen/pack-preset64 \
  --id bg-preset64 \
  --title "OPRN Modular Buildings 64"
```
- `oprn-store-pack/1` (`manifest.json` + `blobs/<sheet_sha>.png` + `blobs/<preview_sha>.png`) 생성.
- `assemble.py`의 `walkGrid`에서 `X`(벽=blocked) · `o`(출입문=walkable + `anchor`) · `*`(지붕=overhead)를 자동 매핑한다.
- 공식 번들 시트 굽기·프로덕션 스토어 게시에는 `object-gate` 정책(`kind: structure`)이 그대로 적용된다.

## 3. 레거시 상세 규약 (`building-kit` · `massing` · 성채/도시 규칙)

기존 판 기반 부품 저작(`style-r5` 박공 정면 · `grammar: r7/r8` 날개 골 이음), `finish` 마감, `massing` 24채, 성곽·도시 생성 규칙의 상세 규약은 [building-kit.md](building-kit.md)를 그대로 참조한다.
