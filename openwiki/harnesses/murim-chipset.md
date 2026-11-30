# murim-chipset — 무림(중국 무협) 칩셋 후보 하네스

중국 무협 배경 공용 칩셋 **`murim_wuxia`**(계열 `oprn-murim`, 16px 칸, 3/4 시점)에 넣을 조각의 후보를 만들고 **사람이 고르게** 하는 하네스다.
그림은 생성 이미지가 아니라 **행 문자열 격자로 화소를 직접 찍은 코드 손 도트**다(`joseon_baram`과 같은 방식, `assistant-skills/pixel-dot-authoring`).
화풍은 하나로 고정하지 않고 **컨셉 줄(line)** 마다 따로 그리고 고른다.

- **출하 번들과의 관계**: `murim_wuxia` 번들은 현재 출하되어 있으며 타일셋·배선·참고문서는 `openwiki/murim-wuxia.md`가 정본이다. 이 하네스는 새 조각·변형 후보를 그려 시트에서 사람이 고른 그림을 `harness-data/murim-chipset/picked/<줄>/<항목>.png`에 해시 결부해 남기는 데까지만 담당하며, 번들 시트 굽기는 별도 단계다.

## 줄 (line) — 컨셉 계열

| 줄 | 이름 | 컨셉 | 화풍 기준 |
|---|---|---|---|
| A (주) | 밝은 문파 | 산중 명문 정파 본산 — 밝은 소나무 가로 마루·큰 네모 판석·흰 회벽+주칠 둥근 기둥·청회색 수키와·밝은 소나무 목인장·짙은 나무 원탁+북 걸상 | `style-r1` A 조각 |
| B | 강남 무관 | 강남 물가 마을의 오래 쓴 무관·객잔 — 붉은 칠 세로 마루·장대석·청회 기와 담머리+황토 회벽·비늘 평기와+주칠 처마판·짙은 나무 목인장·소나무 탁자 찻자리 | `style-r1` B 조각 |

- `style-r1` 이후 판(`keys: "line"`)은 줄마다 `<줄><번호>`(A1 A2 B1 B2) 후보를 그린다. 기준 조각(`styleRef`)의 색·결을 따르되, 윤곽은 `style-r1`의 먹 윤곽이 아니라 아래 「외곽선 규칙」을 따른다.
- 고르기는 **(항목, 줄)마다 하나**이며 그림 해시가 바뀌면 `VOID`가 된다. **감독·에이전트는 고르지 않는다.** 관문 통과 ≠ 합격.

## 흐름 · 명령

```bash
npm run harness -- murim-chipset validate              # 시드·판 모듈·금지 조항·팔레트 호환 점검
npm run harness -- murim-chipset palette               # 램프 단별 밝기를 joseon_baram 범위(±0.04)와 대조
npm run harness -- murim-chipset list [--wave W]       # 항목 목록 (★A ★B = 해시 일치 선택)
npm run harness -- murim-chipset draw <판>             # 후보 PNG·manifest 생성 (qa-runs/harnesses/murim-chipset/, gitignore)
npm run harness -- murim-chipset gate <판>             # draw + 기계 관문 (FAIL 시 exit 1)
npm run harness -- murim-chipset sheet <판> [--force]  # ~/claude-viz/murim-<판>.html 생성 (http://mdc-server:18301/)
npm run harness -- murim-chipset pick <판> <항목> <후보> [--note "…"]
npm run harness -- murim-chipset reject <판> <항목> <후보> --why "…"
npm run harness -- murim-chipset status                # 줄별·묶음별 현황 및 굽기 전 다듬을 OUTLINE/CONTRAST 목록
```

## 파일 · 잠금 팔레트

- **코드**: `src/harnesses/murim-chipset/` — `harness.ts` · `node/cli.ts` · `harness.py` · `tk.py`(`grid`/`stamp`, 행 길이 불일치 즉시 오류) · `gate.py` · `rounds/<판>.py`.
- **데이터**: `harness-data/murim-chipset/{seed.json,palette.json,ledger.json}`, `picked/<줄>/<항목>.png`.
- **잠금 팔레트 (`palette.json`)**: 램프 9개 × 7단(`wa` 청회 기와 · `zhu` 주칠 · `huang` 황토 회벽 · `bai` 흰 회벽 · `mu` 짙은 나무 · `song` 밝은 소나무 · `shi` 청석 · `zhuz` 대나무 · `jin` 금색) + 공유 풀 `cao`(`joseon_baram` `leaf` 램프 동일) + 그림자`(ink, alpha 88)`. `ink`(`#0c0e16`)는 그림자·비교용이며 조각 윤곽에 쓰지 않는다.
  - **조선 호환**: 모든 램프 단의 밝기가 `joseon_baram` 같은 단 범위 ±0.04 안이어야 한다. 팔레트를 다시 잠그면 모든 pick이 `VOID`가 된다.

## 관문 (`gate.py`) — 깨짐만 거른다

| 코드 | 수준 | 보는 것 |
|---|---|---|
| P · Z · Q | FAIL | 잠금 팔레트 + 그림자 1종 · 칸×16 크기 · 층별 불투명/귀퉁이 투명 계약 |
| F · S · R | FAIL | 윗면 행 ≥2·폭 50%+(시점 판정 아님) · 반복 이음 ≤ 안쪽 최대+0.02 · 색만 바꾼 중복 후보(IoU>0.97 & 상관>0.92) |
| J · Y · G | FAIL | 세트 조각 맞닿음 이음(`@style` 포함) · 줄 재료 램프 일관성(`styleRef ∪ extraRamps`) · `footOnEdge` 바닥 경계 접지 |
| K | FAIL | `set_table_four`(4×3) 탁자·걸상 배치 기하: 좌·우 앉는 면 = 탁자 윗면 가운데 ±2px, 뒤 걸상 앉는 면 ≥50% 노출, 앞 걸상은 탁자 받침 아래 바닥 틈 2~4px·탁자와 겹침 0px |
| T · L · N | WARN | 1px 선 과다(>14%) · 빛 방향(왼쪽 위) 반전 · 외톨이 잡티(>3%) |
| OUTLINE · CONTRAST | WARN | 먹 윤곽(>15% 또는 빛 쪽 먹·0~1단 >50%) · ≤2칸 기물 그늘 쪽과 줄 바닥 평균 밝기 차 < 0.15 |

## 시드 묶음 및 핵심 기하 계약

- **묶음 구성 (`seed.json`)**: `style`(6) · `frame`(7: `floor_wood_inn` · `floor_stone_yard` · `wall_inn_set` · `roof_set` · `door_double` · `stairs_wood` · `railing_upper`) · `inn`(8: `table_round` · `stool_drum` · `set_table_four` · `counter_inn` · `kitchen_stove` · `wine_jars` · `menu_board` · `lantern_paper`) · `dojo`(6) · `outdoor`(5) · `props`(28, 대형 3종 포함: 산문 패루 6×5 · 육각 정자 5×5 · 청동 정 4×4).
- **벽·바닥 이음 계약**: 변형 바닥은 판 줄/열 바탕 단을 `style` 조각과 맞춰 섞어 깔아도 경계가 튀지 않게 한다. `wall_inn_set`은 16주기 바탕 + 24px 기둥 간격(첫 기둥 `x=9`)을 고정한다. 남북 난간벽은 위에서 윗면 띠만 보인다(옆면 금지).
- **탁자·걸상 배치 계약 (`set_table_four`, 4×3)**: 탁자 2×2(윗면 타원 12~20행, 가운데 16행, 발 31행) + 걸상 1×1(앉는 면 8~11행, 발 15행) → 그리기 순서 뒤`(24,0)` → 탁자`(16,0)` → 좌`(7,6)` → 우`(41,6)` → 앞`(24,27)`. 정수 16px 칸 배치로는 이 3/4 높이를 맞출 수 없으므로 4×3 견본을 기본으로 쓴다. 윗면 소품은 흰 점·쌍둥이 덩이가 눈·얼굴로 읽히지 않게 단일·비대칭으로 놓는다.
- **시트·인물 비교**: `Actor1.png`(24×32)는 크기 비교·장면 미리보기 전용이며, 캐릭터는 그리지 않는다.

## 외곽선 규칙 (확정 2026-10-08)

| 대상 | 규칙 |
|---|---|
| 기본(지형·기물) | **먹 윤곽(`ink` 또는 밝기 ≤ 0.09) 없음.** 빛 받는 위·왼 = 밝은 단, 그늘 아래·오른 = 어두운 단(1단 이상) |
| 바닥과 밝기가 비슷한 작은 기물(1~2칸) | 그늘 쪽(아래·오른)만 재질 가장 어두운 단 + 접지 그림자(`~`) 강화 |
| 큰 구조(벽·지붕·담·계단·난간) | 바깥 실루엣은 재질 어두운 단(먹 금지), 안쪽 이음은 중간 단 |
| 사람 | 외곽선 있음 — `Actor1` 그대로 |

- 기존 판(`style-r1`·`frame-r1`·`inn-r1`)은 고르기 해시 보존을 위해 판 코드를 임의 수정하지 않고 `status`의 다듬기 목록으로 추적하며, 이후 판(`props-r1` 등)부터 처음부터 규칙대로 그린다.
- `pick`은 시트 시점의 `manifest.json` 해시와 현재 그림 해시가 같아야만 기록한다(`style-r1` 판 코드는 줄 기준이므로 수정 금지).
