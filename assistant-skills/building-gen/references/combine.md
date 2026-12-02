# building-gen — Archetype × Kit 조합 가이드 (`combine`)

> 이미 제작된 100개 건축 부품을 규칙 기반으로 조합해 수십~수백 채의 RPG 건물을 결정적으로 계획·조립·검증할 때 읽는다.

## 1. 조합 구조: `13 Material Kits × 9 Archetypes`

`combine` 엔진(`src/harnesses/building-gen/combine.py`)은 **64채 큐레이션 기준셋**과 **6,400+ 조합 후보 풀**에서 구조적으로 유효하고 중복 없는(레시피 SHA-256 유일) Blueprint를 결정적으로 뽑아 조립한다.

### 9대 구조 원형 (`ARCHETYPES`)
1. `compact_hall` — 1층 단일 본채 (5~6칸, 민가·상점·오두막)
2. `townhouse_2f` — 2층 단일 본관 (5~7칸, 2×2/3×2 대형 정문 + 상층 창)
3. `grand_hall_3f` — 3층 대저택·길드관 (6~8칸)
4. `l_wing_left` — 후방 2층 본채(`depth=1`) + 좌전방 돌출 익랑(`depth=0`)
5. `l_wing_right` — 후방 2층 본채(`depth=1`) + 우전방 돌출 익랑(`depth=0`)
6. `courtyard_palace` — 좌우 대칭 익랑(`depth=1`) + 중앙 2층 본관(`depth=0`) 3동 궁전
7. `side_tower_hall` — 본관(`depth=0`) + 측면 3층 첨탑/보루탑(`depth=1`)
8. `twin_tower_sanctum` — 좌우 3층 쌍탑 + 중앙 2층 본당 (대성당·아카데미·성문)
9. `citadel_wall_5mass` — 외곽 성벽(`depth=2`) + 3층 쌍보루(`depth=1`) + 중앙 대성문(`depth=0`) 5동 요새

### 8대 건축 그룹 (4개 바이옴)
- `fantasy-kingdom`: `COLOSSAL`, `CATHEDRAL_ARCANE`, `BRICK_TUDOR`, `GARRISON`
- `beodeul-noble`: `NOBLE`, `RUIN`
- `desert-oasis`: `DESERT`
- `northern-snow`: `SNOW`

## 2. 명령 레퍼런스

### 카탈로그 조회
```bash
npm run harness -- building-gen combine catalog [--theme <theme>] [--group <group>] [--json]
```

### 조합 계획 (`plan`) — 기본 240채, 구조 관문 사전 통과
```bash
npm run harness -- building-gen combine plan \
  --count 240 \
  --seed 42 \
  --mode mixed \
  [--theme fantasy-kingdom] [--group NOBLE] \
  --out qa-runs/harnesses/building-gen/plan240.json
```
- `--mode mixed` (기본): 64채 큐레이션 기준셋을 우선 포함하고, 나머지를 `(group, archetype)` 라운드 로빈으로 균형 채움.
- `--mode generated`: 순수 조합 생성 레시피만 추출.
- `--mode baseline`: 64채 큐레이션 기준셋만 추출.
- 기본으로 모든 후보에 `assemble.py` 구조 관문을 돌려 `FAIL=0, WARN=0`인 Blueprint만 `plan.json`에 수록한다.

### 일괄 조립 (`build`)
```bash
# 방법 A: plan.json 에서 조립
npm run harness -- building-gen combine build \
  --blueprints qa-runs/harnesses/building-gen/plan240.json \
  [--theme desert-oasis] [--limit 32] \
  --out qa-runs/harnesses/building-gen/batch

# 방법 B: 64채 공식 기준셋 바로 조립
npm run harness -- building-gen combine build --preset 64 --out qa-runs/harnesses/building-gen/preset64

# 방법 C: 즉석 계획 + 조립 원스텝
npm run harness -- building-gen combine build --plan 48 --seed 7 --out qa-runs/harnesses/building-gen/quick48
```

출력물 (`--out` 폴더):
- `<id>_1x.png` — 1배율 투명 배경 정본 PNG (팩 컴파일·에디터 입력용)
- `<id>.png` — 2배율 잔디/모래/설원 배경 장착 미리보기 PNG (`--no-backdrop`으로 생략 가능)
- `report.json` — 크기(`width`/`height`), `door`, `walkGrid`, SHA-256, 구조/화소 검사 결과
- `sheet_batch*.png`, `sheet_*_master.png` — 16채 단위 2× 검수 시트 (`--no-sheet`로 생략 가능)

### 사후 무결성 검증 (`verify`)
```bash
npm run harness -- building-gen combine verify qa-runs/harnesses/building-gen/batch [--json]
```
모든 `*_1x.png`에 대해 16px 배수, 이진 알파(`semi=0`), 순흑 금지(`blk=0`), 잠금 팔레트(`off_pal=0`), 내부 투명 구멍 금지(`holes=0`), `assemble.py` 관문 `FAIL=0`을 재검증한다.

## 3. 램프 보존 투영 그림자 규칙 (`cast_shadows_clean` + `apply_ramp_shadow`)

- 돌출된 앞 질량(`depth=0`)이 뒤 벽(`depth=1`)에 드리우는 그림자는 반드시 **불투명 1단 명도 하강 LUT**(`build_ramp_shadow_lut`)으로 처리한다.
- 중립 석회석/백대리석(`#f7fdff → #dee0dd → #c4c6c3 → #929491`)이 따뜻한 회갈색이나 보라색 포석 램프로 튀지 않도록 램프 우선순위가 고정되어 있다.
- 반투명 검정(`rgba(0,0,0,α)`)을 위에 덮지 않는다 (`av=0`, `blk=0` 위반).
