---
name: fable-dna
description: "Author Fable 5.2-grade calm sunlit 16-bit JRPG pixel architecture (modular 12-part kits assembled via rb.py) and 64×96 monumental variable-height sheer biome cliffs (19-piece relief.style='sheer-*' sets) using pure Carbon Medium (gemini-4-carbon, thought_level='medium') with zero Fable pixels. Use whenever creating cohesive world-stage buildings or multi-height biome cliffs so they never suffer from 16px barcode repetition, Voronoi floor tiles, or over-contrasted sticker clashes."
---

# fable-dna — Carbon Medium으로 Fable 5.2급 화풍·세계관 일체감 구현 스킬

> **핵심 원칙 (2026-12-11 검증 확정):**
> - **전경·배경 역할 분리:** 무대(바닥·절벽·건물·거목)는 **Fable-DNA의 차분한 주간 자연광·보라먹선 7단계 램프**를 따르고, 소품·기물(오브젝트)은 선명한 전경 대비를 유지해 한 게임 화면에 자연스럽게 안착시킨다.
> - **권장 모델:** `gemini-4-carbon` (`thought_level: "medium"`). Fable을 쓸 수 없는 환경에서도 아래 5대 규율과 기계 관문(`fable_dna_gate.py`)을 지키면 **Fable 원본 화소 0%**로 Fable 5.2와 동등한 화풍·질감·일체감을 재현한다.

---

## 5대 금지 사항 (저품질·이질감의 근본 원인)

1. **16px 단일 절벽 타일 반복 금지:** 16×16 `face_top_m` 1장을 가로로 복붙하면 벽돌·울타리 바코드가 된다. 절벽은 반드시 **`64×96`(3종 변형 = 192px 비반복)** 대형 암반 모듈 + `lobe`/`corner` 곡선 엽으로 작화한다.
2. **단일 수학 공식 대량 양산 금지:** Voronoi 바둑판 바닥이나 단순 노이즈 스크립트로 15~60종을 한꺼번에 찍지 않는다. **1개 바이옴/키트씩 전용 스크립트로 정밀 제작** 후 2×~4× 시트를 눈으로 검수한다.
3. **대낮 야간 네온 창문 금지:** 낮 야외 건물 창문에 형광 오렌지 발광을 넣지 않는다. 반드시 **차분한 남청·하늘 반사 스테인드글라스**(`glass` 램프)를 사용한다.
4. **바닥 대비 암부 폭증(스티커 현상) 금지:** 건물 암부(`L<40`)가 35~45%로 치솟으면 차분한 바닥 위에 스티커를 붙인 것처럼 뜬다. **건물 암부는 12~26%**, **대형 절벽 틈새 암부는 18~38%** 범위를 엄수한다.
5. **순흑(`#000000`) 및 반투명(`0 < alpha < 255`) 금지:** 모든 먹선·틈새는 깊은 **보라먹선(`#0e0a12` ~ `#2e202e` 또는 바이옴 암색)**만 사용하고, 이진 알파(`av=0`)를 강제한다.

---

## 파이프라인 A · 모듈형 건축 키트 (`rb.py` 다볼륨 조립)

Carbon이 가장 잘 그리는 **16~48px 소형 부품 12~13종**만 Fable 7단계 색줄(`tiledata/beodeul-ref-buildings/ramps.json`)로 작화하고, 다볼륨 조립·처마 투영 그림자·박공 직각 정렬(`side <= 1px`)·기초 줄(`footrow`)은 `scripts/content/beodeul-ref-buildings/rb.py` 엔진에 맡긴다.

### 필수 13개 부품 규격 (`tiledata/<kit>/parts/`)

| 부품 | 크기 | 가로 심리스 | 핵심 조형 규칙 |
|---|---|---|---|
| `shingle.png` | `48×48` | O (`wrap_dl ≤ 38`) | 불규칙 너비의 손쪼갬 나무/기와 지붕, 간헐적 이끼 포인트 (`rb_flat 6~34%`) |
| `stone.png` | `48×32` | O (`wrap_dl ≤ 38`) | 보라먹선 줄눈 + 회자주·베이지 엇갈림 자연석 석축 |
| `plaster.png` | `32×32` | O | 차분한 크림 회반죽 + 아주 미세한 수평 균열 (`dL ≤ 3`) |
| `ridge.png` / `eave.png` / `beam.png` | `48×6` / `48×8` / `48×5` | O | 연속 가로 나뭇결·처마 그림자·용마루 |
| `archdoor.png` | `16×30` | X | 아치형 석재 테두리 + 철제 경첩 오크 문 |
| `bigarch.png` | `28×26` | X | 중세 납선 스테인드글라스 대형 아치 창 (은은한 청색 하늘 반사) |
| `dormer.png` / `chimney.png` | `22×26` / `14×24` | X | 지붕 채광창(도머)·석재 굴뚝 |
| `win-plain.png` / `talllattice.png` / `win-attic.png` | `12×14` / `10×30` / `10×10` | X | 목재 격자창·세로 첨두창·다락 소창 |

### 검증 명령
```bash
python3 scripts/content/fable-dna/fable_dna_gate.py
```
- **통과 기준:** 전 부품 `pv=0, av=0, black=0`, 조립 건물 `side <= 1px`, `dark_pct 11~28%`, `rb_flat 8~26%`, `adj_dl 16~30`, **폴백 부품 0건**.

---

## 파이프라인 B · 64×96 가변 높이 `sheer` 바이옴 절벽 (1~14단)

`src/project/relief/`의 `relief.style: "sheer"` / `"sheer-<biome>"` 렌더러는 **1단 = 앞면 3칸(48px), 최대 14단**까지 둥근 엽·45° 모서리·긴 계단·사다리·덩굴·구름다리·4프레임 폭포·동굴을 자동 조합한다.

### 필수 19개 조각 규격 (`tiledata/fable-dna-<biome>/sheer/`)

| 조각 | 크기 | 투명/계약 |
|---|---|---|
| `face-96-a/b/c.png` | `64×96` (불투명) | 가로 심리스 + a/b/c 상호 심리스 (192px 비반복). `0..15` 윗테 · `16..79` 몸통(주기 64) · `80..95` 어두운 발치 |
| `face-48-a/b.png` | `64×48` (불투명) | 1단(3칸) 앞면. `0..15` 윗테 · `16..31` 몸통 · `32..47` 발치 |
| `lobe.png` / `lobe-96.png` | `64×96` / `64×128` (RGBA) | 둥근 반원 고원 끝. **비-초록 바이옴(사막·화산·빙벽 등)은 상단 반원 평지 영역을 투명(`alpha=0`)으로 비워** `sheerPaint.ts` `lobeEdge`가 정확한 암반 시작선을 읽게 한다. 서쪽(`0..31`) 밝게, 동쪽(`32..63`) 곡면 음영 |
| `corner.png` / `side.png` | `64×96` / `32×96` (RGBA) | 45° 깎인 모서리 · 서(`0..15` 빛)/동(`16..31` 그늘) 측면 |
| `rim.png` / `drop.png` | `48×16` / `64×48` (RGBA) | `0..15` 북 · `16..31` 서 · `32..47` 동 윗면 테 / 낭떠러지 하단 페이드 |
| `stairs-1.png` / `stairs-2.png` | `32×80` / `32×160` (불투명) | 1단·2단 2칸 폭 돌/사암 계단 (좌·우 측벽 4px 포함) |
| `falls.png` | `192×64` (RGBA) | 4프레임 × 48px 폭포 (`x_local 7..40` 물줄기, `0..15` 턱, `16..47` 몸통, `48..63` 물보라) |
| `cave-lower.png` / `cave-upper.png` | `32×48` / `32×32` (RGBA) | 절벽 하단·상단 동굴 아치 입구 |
| `ladder.png` / `vine.png` / `bridge.png` | `32×64` / `16×64` / `80×48` (RGBA) | 줄사다리 · 오르는 덩굴/밧줄 · 구름다리(걷는 판 `y=18..37`) |

### 검증 및 다중 바이옴 굽기
```bash
# 19종 규격·DNA 수치 일괄 검증
python3 scripts/content/fable-dna/bake_sheer_biomes.py --check --dir tiledata/fable-dna-gerudo/sheer

# dev 프리뷰 번들 생성 (/tmp/fable-dna-sheer-gerudo.json) 및 실엔진 렌더 검수
python3 scripts/content/fable-dna/bake_sheer_biomes.py --bake-biome sheer-gerudo --dev --dir tiledata/fable-dna-gerudo/sheer
npx tsx scripts/content/fable-dna/render_sheer_showcase.mts sheer-gerudo /tmp/fable-dna-sheer-gerudo.json /tmp/sheer-gerudo-preview.png

# object-gate 승인/면제 후 정식 biomes[style] 번들 굽기 (원본 sheer 보존)
python3 scripts/content/fable-dna/bake_sheer_biomes.py --bake-biome sheer-gerudo --dir tiledata/fable-dna-gerudo/sheer
```

## 시각 검수 의무 (필수)
- 기계 통과(`PASS`)는 시각 합격이 아니다. 반드시 `2×` / `4×` 컨택트 시트와 **실제 `renderRelief` 다단(1~3단+폭포+계단+엽) 렌더 스크린샷**을 생성해 육안 검수한 뒤 보고한다.
