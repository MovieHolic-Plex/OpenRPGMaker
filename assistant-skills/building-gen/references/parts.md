# building-gen — 부품 저작 가이드 (`parts`)

> 새 테마(예: 조선·무림·스팀펑크)의 건축 키트 부품을 추가하거나, 기존 4대 바이옴 부품(지붕·벽·창·대형 개구부)을 확장할 때 읽는다.

## 1. 현재 등록된 4대 바이옴 · 100개 부품 카탈로그

```bash
npm run harness -- building-gen parts list [--theme fantasy-kingdom|beodeul-noble|desert-oasis|northern-snow] [--kind roof|wall|extra|band]
```

- **기본 판(`src/harnesses/building-kit/rounds/<theme>/style_r*.py`):** 모임지붕(`roof.hip`, `roof.hip.low`), 망사드(`roof.mansard`), 첨탑(`roof.spire`), 박공 정면(`gable.front`, `roof.gf.slope`, `roof.gf.valley`), 기본 석조·목조·담쟁이 벽.
- **확장 키트(`src/harnesses/building-kit/rounds/wall_expansion/`):**
  - `patch_castle_walls.py` — 성채 흉벽(`roof.castle.crenel`, `.dark`, `.grand`), 보루·아케이드·흑요석·수비대 벽
  - `patch_true_noble_walls.py` & `kit_baroque_ruin.py` — 귀족 백대리석·진홍 바로크·난간 띠(`band.noble.balustrade`)·금돔·철제 망사드·고대 이끼 유적·열주
  - `kit_colossal_cathedral.py` — 고딕 대성당·마법 아카데미 벽/탑
  - `patch_diverse_walls.py` — 적벽돌·시계탑 벽돌·다크 튜더
  - `kit_desert_oasis.py` — 사막 사암 흉벽·터키석 돔·카스바·바자르 아치 벽
  - `kit_northern_snow.py` — 북방 적설 흉벽·급경사 슬레이트·설원 요새·목조 대연회장·벽돌 벽
  - `kit_grand_openings_fk.py` & `kit_grand_openings_biomes.py` — **`2×2` / `3×2` / `3×3` 대형 개구부(대성문·장미창·천문창·팔라디안창·마슈라비야창·난로창)**

## 2. 팔레트 잠금 규칙 (`palette.py`)

- 테마 팔레트는 `harness-data/building-kit/<theme>/palette.json`에 잠겨 있다. **절대 수동 편집하지 않는다.**
- 변경·검증 명령:
  ```bash
  npm run harness -- building-gen parts palette <theme> --check
  npm run harness -- building-gen parts validate [<theme>]
  ```
- **공유 램프**는 버들항 공용 시트(`beodeul-city-chipset.png`) 실화소에서 추출하고, **테마 램프**는 버들항 같은 밝기 단 ±0.04 범위 안에 있어야 한다.
- 먹 윤곽(`#000000` 또는 밝기 ≤ 0.12)은 금지하며, 재질 자체의 최암부 톤으로 윤곽을 잡는다.

## 3. 부품 기하 계약 (조립기 `assemble.py` 호환)

| 부품 종류 | 필수 조각(`pieces`) | 기하 규칙 |
|---|---|---|
| `roof` (모임·돔·망사드) | `l` (`2×3`), `m` (`1×3`, `tileable: x`), `r` (`2×3`) | 최소 폭 5칸, 아래 2행 전폭 불투명, 처마 2~3px |
| `roof` (흉벽·첨탑) | `l` (`1×3` 또는 `1×4`), `m`, `r` | 최소 폭 2칸(흉벽 보통 4~7칸, 첨탑 2칸) |
| `wall` | `L` · `M` · `W` · `D` · `R` (각 `1×2`, 16×32px) | 상층 벽(`.upper`)은 문 `D` 없이 `L/M/W/R`로 구성, 좌우 끝 `inset: 2` |
| `band` (층 띠) | `l`, `m` (`tileable: x`), `r` (각 `1×1`) | 2층 이상 벽 사이 수평 장식 띠(예: `band.noble.balustrade`) |
| `extra` (대형 개구부) | 단일 `x` (`2×2` = 32×32, `3×2` = 48×32, `3×3` = 48×48) | 대칭 `48px` 개구부(`_sym48`)는 좌우 아치·기둥 대칭 유지, 하단 `foot: True` 문류는 바닥 닿음 |

## 4. 기존 `building-kit` 판 기반 부품 저작 흐름

```bash
npm run harness -- building-gen parts projection           # 박공 투영 무채색 안내도 생성
npm run harness -- building-gen parts draw <theme> <round> [--agent]
npm run harness -- building-gen parts dry  <theme> <round> <key>
npm run harness -- building-gen parts gate <theme> <round> # P/Z/Q/F/S/J/G/Y/R 기계 관문
```

신규 테마(예: `joseon-hanok`, `murim-pavilion`, `steampunk-foundry`)를 추가할 때는:
1. `harness-data/building-kit/<new-theme>/{seed.json,palette.json}` 잠금
2. `wall_expansion/kit_<new_theme>.py`에 `roof.*`, `wall.*`, `extra.gate.*`, `extra.win.*` 빌더 추가
3. `src/harnesses/building-gen/combine.py`의 `MATERIAL_KITS`에 1개 엔트리만 등록하면 즉시 9개 Archetype × 수십 채 자동 조합이 열린다.
