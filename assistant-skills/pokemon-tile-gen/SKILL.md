---
name: pokemon-tile-gen
description: "GBA/DS 포켓몬 라이크(에메랄드·파이어레드·HGSS·Scarloxy) 화풍 전용 16px 타일·칩셋·마을 건물·체육관·실내·지형 제작 스킬. `object-gen-v2` v5의 `--craft-spine gba-pokemon` 스파인과 `pokemon-craft-sheet.png`·`palettes/gba-pokemon.json`을 사용해 중세/버들항 칙칙함 없이 밝고 산뜻한 하이키 3단 셀 셰이딩 칩셋을 `gpt-6.3-astra (medium)` 병렬 워커로 양산한다."
---

# pokemon-tile-gen — GBA/DS 포켓몬 라이크 칩셋·오브젝트·건물 스킬 (`--craft-spine gba-pokemon`)

> **언제 쓰는가:** 포켓몬 라이크·밝은 몬스터 수집 게임·Scarloxy/Emerald 계열의 **야외 칩셋(초원·사막·설원·수면·나무·바위·유적), 마을 건물(민가·치료소·숍·체육관), 모던 파스텔 실내 가구**를 새로 그리거나 전면 리마스터할 때 사용한다.
> **절대 혼용 금지:** 버들항/중세 판타지/현대 도시용 `house-craft-sheet.png`(`oprn-beodeul`)를 레퍼런스로 넣으면 어두운 기와 줄눈·진한 갈색 목재·거친 석재 균열이 주입되어 포켓몬 특유의 산뜻한 감성이 망가진다. 반드시 **`--craft-spine gba-pokemon`** + **`pokemon-craft-sheet.png`** 만 사용한다.
> **권장 LLM:** `codex` / **`gpt-6.3-astra` (`reasoningEffort: "medium"`)** 병렬 1-shot 워커 (`표준 ≤4개` 또는 `대형 ≤2개` 컨텍스트 하드캡).

## 3장 레퍼런스 팩 (`--craft-spine gba-pokemon`)

1. **IMG 1 (3/4 직교 기하):** `harness-data/object-gate/view34-pairs.png` — 사다리꼴·아이소 옆면 금지, 3/4 정사영 윗면+정면 계약.
2. **IMG 2 (포켓몬 GBA/DS 크래프트 스파인):** `harness/object-gen-v2/references/guides/pokemon-craft-sheet.png` — 하이키 3단 셀 셰이딩, 매끈한 파스텔 벽면, 몽글몽글 포켓몬 수관, 모던 파스텔 실내 가구, 실제 GBA 포켓몬 앵커 6종.
3. **IMG 3 (칩셋 스타일시트):** `harness/object-gen-v2/chipsets/<chipset>/style-sheet.png` + `palettes/gba-pokemon.json` (또는 칩셋 동결 팔레트).

## 포켓몬 라이크 4대 작화 법칙 (Anti-Medieval Guardrails)

1. **하이키(High-Key) 3단 셀 셰이딩 (`high_key >= 0.58`, `dark_crevice <= 0.10`):**
   - 스프라이트 불투명 면적의 **60~75%를 밝고 맑은 중간톤·양지톤(`OKLab L >= 54`)**으로 채운다.
   - 내부에 짙은 갈색(`#3c2018` 등)이나 어두운 줄눈/틈새를 도배하지 않는다. 그림자는 반드시 **청록·라벤더·스카이 계열의 맑은 쿨 틴트 1~2단**으로 깔끔하게 처리한다.
2. **매끈한 파스텔 건축 & 깔끔한 지붕 (`house`, `center`, `mart`, `gym`):**
   - 벽면은 매끈한 크림/파스텔 스터코(`cream_wall[4..5]`)로 두고 처마 바로 아래에만 **1~2px 쿨 틴트 그림자**를 깐다(어지러운 나무결·벽돌 틈새·금 간 회벽 금지).
   - 지붕 기와/판재는 **밝은 3단 셀 띠 + 은은한 1단 세로 분할선**으로 정돈해 1× 실배율에서도 눈이 시원하게 읽히게 만든다(검은 격자 줄눈 금지).
   - 기존 고정 슬롯 칩셋(예: Scarloxy 480×256)을 리마스터할 때는 **출입문 타일 열(col)과 창문 위치**를 원본 슬롯과 정확히 맞춰 기존 맵 충돌·워프 호환성을 100% 유지한다.
3. **몽글몽글한 포켓몬 수관(Bouncy Foliage Puffs):**
   - 어두운 침엽수 바늘잎 노이즈 대신 **3~5개의 둥글고 풍성한 잎 구름 덩어리(클러스터)**로 조형한다.
   - 상단 좌측은 밝은 연두/라임 양지(`foliage_green[4..5]`), 중앙은 생동감 있는 에메랄드(`foliage_green[2..3]`), 하단 턱에만 깔끔한 청록 그늘(`foliage_green[1]`)을 둔다.
4. **모던 파스텔 실내 & 깔끔한 Sel-Out (`#000000` 0px, `av=0`):**
   - 실내 카운터·소파·침대·모니터·창문은 중세 선술집 나무가 아니라 **포켓몬 센터·민가 특유의 밝고 모던한 민트·라벤더·옐로우·화이트 파스텔 가구**로 그린다.
   - 모든 외곽선은 재질 고유색의 중간-어두운 틴트(`L=24..36`)로 깔끔하게 감싸되, 순흑 `#000000`과 반투명 AA 픽셀은 0개를 강제한다.

## 공식 명령어 워크플로우

```bash
# 0. 포켓몬 크래프트 시트(IMG 2) 재생성 (필요 시)
PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.cli build-craft-sheet --craft-spine gba-pokemon

# 1. Phase 0 스타일 시드 스캐폴드 (자동으로 pokemon-craft-sheet.png + palettes/gba-pokemon.json 연결)
PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.cli init-task <task_dir> \
  --chipset <chipset_id> --phase 0 --craft-spine gba-pokemon \
  --items green-tree:32x48:초원나무 house-small:80x80:소형민가 ...

# 2. 기계 관문 검증 (high_key >= 0.48, dark_crevice <= 0.18, dk <= 0.85, fl <= 0.55, pv=0, av=0, blk=0)
PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.cli verify <pieces_dir> \
  --palette harness/object-gen-v2/palettes/gba-pokemon.json \
  --check-craft --craft-spine gba-pokemon

# 3. Phase 0 골드 앵커 통과 후 칩셋 스타일시트(IMG 3) 동결
PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.cli chipset-sheet <chipset_id> <anchor_pngs...> \
  --palette harness/object-gen-v2/palettes/gba-pokemon.json --craft-spine gba-pokemon

# 4. Phase 1 병렬 워커 투입 (gpt-6.3-astra medium, 워커당 표준 ≤4 / 대형 ≤2)
PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.cli init-task <worker_dir> \
  --chipset <chipset_id> --phase 1 --craft-spine gba-pokemon --items ...
```

## 기계 관문 수치 기준 (`verify --check-craft --craft-spine gba-pokemon`)

| 지표 | 기준 | 목적 |
|---|---|---|
| `pv` / `av` / `blk` | `0` / `0` / `0` | 팔레트 100% 잠금 · 이진 알파 · 순흑 `#000000` 금지 |
| `hk` (`high_key_ratio`) | `>= 0.58` | `OKLab L >= 54` 밝은 중간톤/양지 면적 보장 (다크 RPG 쏠림 차단) |
| `dc` (`dark_crevice_ratio`) | `<= 0.10` | 내부 어두운 틈새·진한 기와 줄눈 과다 자동 FAIL |
| `dk` (`dark_outline_ratio`) | `<= 0.85` | 재질 고유색 sel-out 강제 |
| `fl` (`flat_rect_ratio`) | `<= 0.55` | 매끈한 파스텔 벽 허용 + 무음영 평면 박스 차단 |
| 지형 (`--terrain`) | `ΔL <= 20.0`, `adj <= 3.2` | 캐릭터가 돋보이는 저대비 밝은 잔디·모래·설원·수면 |
