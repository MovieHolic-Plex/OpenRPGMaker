# dungeon-chipset — 공용 던전·동굴 칩셋(beodeul_dungeon) 후보 하네스

## 목적과 현재 상태

공용 버들항 계열(`oprn-atlas`)의 던전 문법 — 불규칙 바위 벽·천장·바닥 오토타일, 물·용암·얼음 가장자리, 다리, 계단, 문·창살문, 기둥, 횃불, 상자, 함정, 지렛대, 장식 — 을 행 문자열 손 도트 후보로 만들고 사람이 고르게 하는 하네스다.
현재 **`beodeul_dungeon`은 `beodeul_city` 공용 시트 꼬리에 출하되어 있으며**(아래 「gap bake handoff」), 계열이 버들항과 같아 마을·던전 맵을 섞어도 `toolRunner.rejectTilesetFamilyChange`에 걸리지 않는다.

## 흐름
```
palette ─► harness-data/dungeon-chipset/palette.json (버들항 실제 화소색, 램프 20개 · 110색)
rounds/<판>.py (행 문자열 손 도트, 후보 A·B·C / A1..C2)
draw/gate <판> ─► qa-runs/harnesses/dungeon-chipset/<판>/ (gitignore: 1배·8배·장면 PNG, manifest.json 해시)
sheet <판> ─► ~/claude-viz/dungeon-<판>.html → http://mdc-server:18301/dungeon-<판>.html   사람이 고른다
pick/reject ─► harness-data/dungeon-chipset/ledger.json + picked/<줄>/<항목>.png
```

## 컨셉 줄(line) A · B · C

| 줄 | 이름 | 컨셉 |
|---|---|---|
| A | 해안 흙굴 | 버들항 바다 동굴 계보 — 어둠 위 갈색 흙 띠·밝은 끝선, 이끼 낀 녹회색 돌 앞면, 갈색 반점 흙, 맑은 물. 해안·습지·하수도·초반 동굴 |
| B | 산속 바위굴 | 갈라진 회색 바위 윗면, 큰 바윗덩이 앞면, 어두운 흙·자갈, 검푸른 고인 물. 산 속 굴·폐광·절벽길 |
| C | 검푸른 심층굴 | 돌 혹 테두리와 깊은 어둠, 물결 층리 검푸른 화산암 앞면, 차가운 회색 자갈. 고대 유적·화산·심연·후반 던전 |

- **작업 규칙**: `style-r1` 이후 판은 줄마다 `<줄><번호>`(A1 A2 B1 B2 C1 C2) 후보를 그린다. 줄에 안 맞는 항목은 시드 `lines.<줄>.skip`에 사유를 적고 뺀다. 재질이 줄과 무관한 기물은 `"common": "<이유>"`로 첫 줄 키(`A1`) 하나로 그려 `picked/common/`에 모은다(ledger `line: "*"`).
- **사람 고르기**: 고르기 단위는 `(항목, 줄)`이며 시트·현재 그림 해시가 일치할 때만 기록한다. **감독·에이전트는 고르지 않는다.** 기계 관문 통과 ≠ 합격.

## 명령 (`npm run harness -- dungeon-chipset …` 또는 `python3 src/harnesses/dungeon-chipset/harness.py …`)

| 명령 | 뜻 |
|---|---|
| `palette [--check]` | 버들항 조각에서 잠금 팔레트 추출(`--check`는 비교만) |
| `validate` | 시드·계열·Actor1·기준 그림·팔레트 최신·판 모듈·후보 코드 hex 금지 점검 |
| `list [--wave W]` | 묶음별 항목 및 줄별 상태(`★A` 고름 · `·A` 미선택 · `-A` 제외 · `★공통`) |
| `draw <판>` · `gate <판>` | 그리기 · 그리기+기계 관문(FAIL 시 종료코드 1, ledger 기록) |
| `sheet <판> [--force]` | 고르기 시트 생성(FAIL이 있으면 `--force` 없이 거부) |
| `pick <판> <항목> <후보> --sha <앞 8자리> [--note]` | 해시 일치 시 선택 기록 |
| `reject <판> <항목> <후보> --why "…"` | 반려 사유 기록 |
| `status` | 판·관문·시트·고른 현황(변경 시 VOID)·굽기 전 다듬을 OUTLINE/CONTRAST 목록 |

## 파일과 잠금 팔레트

- **코드**: `src/harnesses/dungeon-chipset/` — `harness.ts` · `node/cli.ts` · `harness.py` · `palette.py` · `dot.py`(행 문자열, A2 사분면 47변형 오토타일 + 몸통 변형, 앞면 2단 표본, Actor1) · `gate.py` · `rounds/*.py`.
- **데이터**: `harness-data/dungeon-chipset/{seed.json,palette.json,ledger.json}`, `picked/<줄>/`.
- **잠금 팔레트(`palette.py`)**: 출처 조각(`tiledata/beodeul-variants/<장소>/parts/*.png`)에서 0.3% 미만 잡티 색을 빼고 밝기 구간 k등분 최빈 실제 색을 뽑아 공용 시트 `public/assets/beodeul-city/beodeul-city-chipset.png` 존재 여부를 대조한다(반투명은 바닥 그림자 `(12,14,20,α88)` 하나). 램프 20개: `void · rim · cfloor · crock · stone · cata · brick · water · pool · lava · ice · vrock · wood · iron · fire · bone · moss · glow · gold · red`.

## 동굴 문법 (`dot.py`)과 기계 관문 (`gate.py`)

- **동굴 격자**: `#` 바위 · `.` 바닥 · `w` 물. 바닥 남쪽 인접 바위 = 앞면 아랫단, 그 위 = 앞면 윗단, 나머지 = 천장(윗면, 천장끼리만 오토타일 연결). 동·서·북쪽은 윗면 테두리만(옆면 금지).
- **오토타일**: 32×32 틀 + 16×16 안 모서리 + 16×16 몸통 → `dot.Autotile`이 8방 47변형 조립(변 조각은 8·16·24 경계 깊이 통일, `.`은 투명으로 몸통이 비침).
- **FAIL 관문**: **P**(팔레트) · **Z**(16배수·크기) · **Q**(아래층 불투명) · **F**(윗면 띠 ≥3줄 및 앞면보다 밝음) · **S**(반복 이음) · **G**(동굴 구조) · **A**(물·용암 4장면: 물가 동일·몸통만 변화) · **K**(얼음 상태: 둘레 2px 동일·몸통 변화) · **J**(다리 키트 이음).
- **WARN 관문**: **R**(후보끼리 윤곽 90%+ 중복) · **OUTLINE**(먹 윤곽 위반) · **CONTRAST**(≤2칸 기물 그늘 쪽 실루엣과 줄 바닥 평균 밝기 차 < 0.15).

## 외곽선 규칙 (확정 2026-10-08)

| 대상 | 규칙 |
|---|---|
| 지형·일반 기물 | **먹 윤곽(void 램프, 밝기 ≤ 0.12) 없음.** 빛 받는 위·왼 = 밝은 단, 그늘 아래·오른 = 어두운 단 |
| 바닥과 밝기가 비슷한 작은 기물(1~2칸) | 그늘 쪽(아래·오른)만 재질 가장 어두운 단 + 접지 그림자(`~`) 강화 |
| 큰 구조(벽 앞면·절벽·다리) | 바깥 실루엣은 재질 어두운 단(재질 0단은 그늘 쪽만 허용, 빛 쪽에 두르면 OUTLINE 경고) |
| 천장·낭떠러지 어둠 / 사람 | 어둠은 재질(제외) / 사람은 Actor1 그대로 |

## 던전 기믹 타일 상태·런타임 역할 요구표 (원형 연구 요약)

16비트 JRPG 던전 원형 24종(흙굴·어둠굴·얼음·화산·해식·하수도·폐광·유적·피라미드·탑·지하감옥·유령선·공장·미래 폐허·하늘섬·해저 궁전·아지트·발전소 등)을 16px 3/4 칩셋으로 옮길 때의 상태·프레임 계약과 런타임 분담이다.

| 기믹 / 재료 | 칩셋 타일 상태·장면 수 | 런타임·엔진 계약 및 주의 |
|---|---|---|
| 물·용암·모래 흐름·구름 | **4장면**(`animationStrips`, 3fps) | 같은 행 안 연속 칸 정렬(47변형 × 4장면 행 경계 준수) |
| 컨베이어·물살 띠 | **4방향 × 4장면** | `TilesetDef.slideTiles` 방향 규칙 + 흐름 장면 |
| 회전 화살표·정지 타일 | **4방향 + 정지 1** | `slideTiles`(up/down/left/right/stop), 정지 그림 가능 |
| 얼음판 · 깨지는 얼음 | **정지 1 + 깨짐 3상태**(온전/금/구멍) | `slideTiles` `ice`는 47칸 번호별 등록; 상태 간 둘레 2px 동일(관문 K) |
| 가시·함정 바닥 | **3상태**(숨음/반쯤/솟음) | 모든 상태에서 바닥 이음 동일 |
| 스위치·레버·문·수문 | **2상태**(+기계·봉인문 여는 중 포함 **3상태**) | 상태 간 받침 화소 고정, `changeTile` 교체 |
| 수위·밀물 / 용암 식힘 | **2상태**(물·용암 ↔ 드러난 바닥) | 같은 오토타일 모양 쌍으로 그려 `changeTile` 일괄 전환 |
| 횃불·화로·촛불·발전기 | **3장면**(꺼짐/켜짐 2상태 + 불꽃 3장면) | `built.torch` 계약과 동일 |
| 워프 패널 · 간헐천 | **정지 1 + 4장면** | 이동 자체는 이벤트가 담당 |
| 어둠·안개·일렁임·독 늪·밀기 바위 | **타일에 굽지 않음**(독 늪 오토타일·메운 구멍 상태만) | `PlaySession.lighting`, 날씨 `fog`, 화면 효과 `wave/mosaic/rotate`, 지형 `damage`, `interaction.kind: pushable` |

- **공간 문법 주의**: 북쪽 벽은 최소 3줄(천장 ≥1 + 앞면 2), 동서 통로는 24×32 캐릭터 머리 가림 때문에 바닥 2칸 권장, 원형 탑은 북쪽 호만 앞면·남쪽 호는 테두리만 그린다.
- **확장 줄 후보(후속 웨이브)**: 기존 A·B·C + `built`로 13원형 커버; 추가 테마 줄은 **D 모래 무덤**(`sand`), **E 녹슨 기관**(`copper`), **F 유령 목선**(`drift`), **G 구름 궁전**(`marble`+하늘), **H 이공간**(팔레트 예외 결정까지 보류).

## `beodeul_city` 출하 및 `gap` 꼬리 굽기 (`bake_gap.py`)

`gap` 묶음(rock·liquid·props·tower·ice)과 후속 얼음벽·마계 바닥·동굴 종유석 선택분을 공용 버들항 시트(`beodeul_city`) 꼬리에 구웠다.
- **굽기 스크립트·정본 저장소**: `scripts/content/beodeul-dungeon/bake_gap.py`, 칸 저장소 `tiledata/beodeul-dungeon/gap/{cells.png,cells.json}`(덧붙이기 전용, 키 = 화소 해시 + 통행 + 층).
- **꼬리 칸 범위**: `BEODEUL_DUNGEON_GAP_BASE = 29,568` ~ `30,847`(총 30,848칸 기준, 이후 마계 바닥 등은 시트 끝 33,664~ 꼬리 확장). 묶음 `beodeul:dungeon_gap_<항목>[_줄]`, `animationStrips` 4장면 3fps 4칸 정렬.
- **구워진 주요 항목**:
  - `rock_fill` A/B/C(`beodeul_dungeon_rock_<A|B|C>`, `bd-dg-rock-<줄>-face/-single`) · `water_edge` A/B/C(`beodeul_dungeon_water_<A|B|C>`, 52칸×4장면) · `ice_floor`(`beodeul_dungeon_ice`, `beodeul_dungeon_ice_ground`, `bd-dg-ice-frozen-1/2`) · `ice_rock`(얼음굴 벽 r5 A1) · `other.ground`(마계 224×160 판석 밭 r12, `at.field` 관문 S 지원) · `tc.cave_stalactite`(2칸 높이 동굴 종유석 r11 A1).
  - 기물·탑: `bd-dg-goblin-{bones,loot,campfire,tent}` · `bd-dg-door-{closed,open}` · `bd-dg-lever-{up,down}` · `bd-dg-tower-{ring-12/10/8,door-n,pass-s,window-dark/lit}`.
- **다시 굽기**:
  ```bash
  OBJECT_GATE_DATA=<object-gate 데이터 경로> python3 scripts/content/beodeul-dungeon/bake_gap.py   # --dry 먼저 확인
  ```
  - 기본이 엄격 관문(`object-gate` `refusal`, 판 `bundle`)이며 미통과 시 종료코드 2. 멱등이며 다시 고른 조각은 새 칸을 받는다(옛 칸 보존).
  - `bake_wall.py` 재굽기 시 끝에서 `bake_gap.py --from-store`로 저장소 꼬리를 재부착한다. 기존 프로젝트는 `ensureBeodeulCityTileset`이 gap 꼬리를 갱신한다.
- **시공기(`compose.ts`) 연결**:
  - `author_beodeul_dungeon` `rockLine`(A/B/C/none; 기본 `cave→A · mine→B · volcano→C`)으로 바위 벽·물·용암·문(`DungeonStairCell.doorTiles`)·고블린 야영(`lairCamp`)·탑 화살구멍 창·종유석(`dress.ts stalactites()`, 덩굴보다 먼저 배치)·입구 바닥 계단 폴백을 구동한다.
- **미굽기·보류 항목(후속 과제)**:
  - `lava_edge`(16px 오토타일 격자 한계 → 32×32 위치별 몸통 선택 지원 전까지 `LAVA_KIT` 유지), `palisade`(정면 입면 반려), 숲 오솔길(남쪽 턱 없는 전용 오토타일 필요), 늪 숲 수관(32px 주기 반복 해소 필요), 탑 링 자동 배치.
