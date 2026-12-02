# building-gen — 시각 검수 · 3/4 관문 · 스토어 팩 컴파일 (`vqa` · `pack`)

> 조립 완료된 건물을 시각 검수하고, `oprn-store-pack/1` 팩으로 묶거나 공식 번들·스토어 출구에 올릴 때 읽는다.

## 1. 시각 검수 갤러리 생성 (`vqa sheet`)

기계 관문(`combine verify`) 통과는 시각 합격이 아니다. 반드시 VQA 시트를 뽑아 눈·독립 판정자로 확인한다:

```bash
# combine build 결과 폴더에 대한 자체완결 HTML 검수 갤러리 생성
npm run harness -- building-gen vqa sheet qa-runs/harnesses/building-gen/preset64 \
  [--out qa-runs/harnesses/building-gen/preset64/vqa_sheet.html]
```

- 그룹별 필터 버튼(`ALL`, `COLOSSAL`, `NOBLE`, `DESERT`, `SNOW`, …), 2× `image-rendering: pixelated` 미리보기, `sha256`, `pv/av/blk/h` 배지를 한 파일에 임베드한다.
- 기존 `building-kit` 판 기반 검수·마감·선택·마을 배치도 그대로 `vqa` 아래로 연결된다:
  ```bash
  npm run harness -- building-gen vqa finish  <theme> <round> --line A
  npm run harness -- building-gen vqa review  <theme> <round> [--runs 3] [--finished]
  npm run harness -- building-gen vqa pick    <theme> <round> <item> <key> --sha <8자>
  npm run harness -- building-gen vqa reject  <theme> <round> <item> <key> --why "…"
  npm run harness -- building-gen vqa village <theme> <round> --line A
  npm run harness -- building-gen vqa objgate <theme>
  ```
- **감독·에이전트는 `pick` / `reject`를 대리 호출하지 않는다** (사람 선택 또는 명시된 오너 위임 정책만 허용).

## 2. 스토어 팩 컴파일 (`pack` → `oprn-store-pack/1`)

검증(`combine verify`)을 통과한 `combine build` 폴더를 에디터 공방·스토어 표준 팩으로 컴파일한다:

```bash
npm run harness -- building-gen pack qa-runs/harnesses/building-gen/preset64 \
  --out qa-runs/harnesses/building-gen/pack-preset64 \
  --id bg-preset64 \
  --title "OPRN Modular Buildings 64" \
  [--theme fantasy-kingdom] [--group COLOSSAL] [--limit 16]
```

생성 구조 (`object-gen-v2`와 100% 동일 스키마):
- `manifest.json` — `schema: "oprn-store-pack/1"`, `kind: "tileset"`, `content.tilesets.<id>.structureKits[]`
- `blobs/<sheet_sha>.png` — 16열 타일셋 1× PNG (투명 빈 칸 자동 제외)
- `blobs/<preview_sha>.png` — 2× 대표 미리보기 시트

### 통행성(`passability`) · 출입문 자동 매핑
`pack.py`는 `assemble.py`의 `walkGrid`를 그대로 읽어 타일별 속성을 자동 설정한다:
- `X` (벽·기초) → `priority: "lower"`, `passage: "blocked"` (통행 불가)
- `o` (출입문 1칸) → `priority: "lower"`, `passage: "walkable"`, `tags: [..., "door"]`, `structureKit.ai.anchor`를 문 좌표에 고정
- `*` (지붕·처마 돌출) → `priority: "upper"`, `passage: "overhead"` (캐릭터가 뒤로 지나감)

## 3. 3/4 관문(`object-gate`) 및 공식 번들·스토어 출구 정책

- 로컬 에디터 공방 가져오기 테스트에는 `pack` 산출물을 바로 쓸 수 있다.
- **공식 번들 시트(`public/assets/...`) 굽기나 프로덕션 스토어 게시**에는 `AGENTS.md`의 `object-gate` 정책(`kind: "structure"`, Opus 최종 판정 / 서명된 사람 허용 / 오너 명시 면제)이 그대로 적용된다.

## 4. 레거시 `building-kit` 호환 별칭 표

기존 스크립트·문서의 `building-kit` 명령은 수정 없이 모두 동작한다:

| 기존 `building-kit` 명령 | 통합 `building-gen` 동등 명령 |
|---|---|
| `npm run harness -- building-kit status` | `npm run harness -- building-gen status` |
| `npm run harness -- building-kit palette\|validate\|draw\|dry\|gate\|projection …` | `npm run harness -- building-gen parts <subcmd> …` |
| `npm run harness -- building-kit review\|finish\|sheet\|pick\|reject\|village\|objgate …` | `npm run harness -- building-gen vqa <subcmd> …` |
| *(신규)* | `npm run harness -- building-gen combine catalog\|plan\|build\|verify …` |
| *(신규)* | `npm run harness -- building-gen pack <build-dir> --out <pack-dir>` |
