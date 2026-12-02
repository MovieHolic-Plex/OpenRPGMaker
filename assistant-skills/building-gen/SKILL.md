---
name: building-gen
description: "Unified architectural pixel-art generator for OpenRPGMaker (`npm run harness -- building-gen`, legacy alias `building-kit`). Use whenever authoring reusable 16px 3/4 building kit parts (roof, wall, 2x2/3x2/3x3 grand openings, band, tower), combinatorially planning/assembling dozens or hundreds of RPG buildings via Archetype x Kit (`combine`), generating VQA sheets, or compiling verified buildings into `oprn-store-pack/1` packs."
---

# building-gen — 통합 건물 부품·조합 생성 스킬

OPRN 5대 `*-gen` 라인업(`tile-gen` · `object-gen-v2` · `char-gen-v2` · `face-gen` · **`building-gen`**)의 건물 생성 정본 진입점이다.
기존 `building-kit`은 호환 별칭(`aliases: ["building-kit"]`)으로 그대로 유지된다.

## 4대 핵심 개념

| 개념 | 역할 | 실체 |
|---|---|---|
| **Kit** | 잠긴 바이옴 팔레트 + 재사용 16px 부품 | 지붕 · 벽 · 층 띠 · 기단 · `2×2`/`3×2`/`3×3` 대형 개구부 · 첨탑 (`parts`) |
| **Archetype** | 1~5동 깊이 계층 구조 원형 | 소형관 · 2/3층 본관 · 좌/우 L형 익랑 · 대칭 3동 궁전 · 측면탑 · 쌍탑 성당 · 5동 대성벽 |
| **Blueprint** | `Archetype × Kit × 개구부` 조합 레시피 | `combine plan`이 생성·중복 제거하고 `combine build`가 1× PNG + `walkGrid`로 조립 |
| **Pack** | 에디터 공방·스토어용 표준 번들 | `oprn-store-pack/1` (`manifest.json` + `blobs/*.png` + `structureKits`) |

## 작업별 레퍼런스 라우터 (필요한 파트만 읽기)

작업 성격에 맞는 레퍼런스 하나만 골라 읽고 바로 실행한다:

| 하려는 일 | 읽을 레퍼런스 | 주요 명령 |
|---|---|---|
| **새 바이옴·테마 부품 도트 제작 / 팔레트 잠금 / 대형 개구부 추가** | `references/parts.md` | `npm run harness -- building-gen parts list\|palette\|validate\|draw\|gate` |
| **기존 100종 부품으로 수십~수백 채 건물 자동 계획·조립·검증** | `references/combine.md` | `npm run harness -- building-gen combine catalog\|plan\|build\|verify` |
| **VQA 시트 생성 · 마감 · 사람 선택 · `object-gate` · 스토어 팩 컴파일** | `references/pack.md` | `npm run harness -- building-gen vqa sheet\|review\|pick\|objgate`, `pack` |

## 빠른 명령 치트시트

```bash
# 1. 전체 부품·키트·조합 용량 확인
npm run harness -- building-gen status
npm run harness -- building-gen parts list --theme fantasy-kingdom

# 2. Archetype × Kit 조합으로 240채 계획 → 조립 → 검증
npm run harness -- building-gen combine catalog
npm run harness -- building-gen combine plan --count 240 --out qa-runs/harnesses/building-gen/plan240.json
npm run harness -- building-gen combine build --blueprints qa-runs/harnesses/building-gen/plan240.json --out qa-runs/harnesses/building-gen/batch240
npm run harness -- building-gen combine verify qa-runs/harnesses/building-gen/batch240

# 3. 64채 공식 기준셋 즉시 조립 + VQA HTML 갤러리 + 스토어 팩 컴파일
npm run harness -- building-gen combine build --preset 64 --out qa-runs/harnesses/building-gen/preset64
npm run harness -- building-gen vqa sheet qa-runs/harnesses/building-gen/preset64
npm run harness -- building-gen pack qa-runs/harnesses/building-gen/preset64 --out qa-runs/harnesses/building-gen/pack64 --id bg-preset64
```

## 절대 불변 규칙 (위반 시 즉시 실패)

1. **16px 격자 · 3/4 탑다운 원근:** 빛은 좌상단, 지붕 윗면이 면으로 보여야 한다(평면 정면 입면도·아이소 금지).
2. **잠긴 팔레트 & 순흑 금지:** 불투명 화소 100%가 테마 `palette.json` 안(`pv=0`), `#000000` 화소 `0`개(`blk=0`), 이진 알파 `0` 또는 `255`(`av=0`, 반투명 그림자 픽셀 금지).
3. **램프 보존 투영 그림자:** 돌출 날개/탑이 뒤 벽에 드리우는 그림자는 알파 블렌딩이 아니라 `build_ramp_shadow_lut`으로 각 재질 자신의 램프 안에서 1단 어둡게 내린다.
4. **건물당 출입문 1개(`D`) & 무구멍 윤곽:** 문 앞 칸은 걸을 수 있어야 하며, 건물 내부에 갇힌 투명 구멍(`holes=0`)이 없어야 한다.
5. **기존 버들항 원본 국소 보정 금지:** 이미 있는 버들항 건물의 국소 보정은 `beodeul-architecture` / `beodeul-building-review` 하네스를 쓴다.
