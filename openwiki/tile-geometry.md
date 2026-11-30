# 맵별 타일 크기 (16×16 / 32×32 / 48×48)

## 좌표 계약

`src/project/tileGeometry.ts`의 `mapTileSize(map, tileset?)`가 월드 좌표의 단위다.
전역 `TILE_SIZE`는 기존 16px 번들 포맷의 기본값으로 남는다. 활성 맵 크기를 전역 변수로
바꾸지 않는다: 편집기와 플레이 씬, 서로 다른 맵의 미리보기가 동시에 존재할 수 있다.

- 맵 생성과 타일셋 교체는 `tileset.tileSize`를 `map.tileSize`에 복사한다.
- `set_tileset_properties`에서 크기를 변경하거나 그래픽 피커에서 다른 소스를 선택하면
  그 타일셋을 쓰는 맵도 같은 크기로 갱신한다. 격자 인덱스와 타일 배열은 유지한다.
- 편집기의 페인트 좌표, 선택/붙여넣기, 이벤트/통행 표시, 카메라, 스크롤바, AI 영역
  오버레이는 현재 맵의 크기를 쓴다.
- 런타임의 타일/캐릭터/NPC/동료 좌표, 이동 보간, 전이, 카메라, 컬링, 조명, 전투
  셀 표시와 사거리, 농지/설치물은 씬의 맵 크기를 쓴다.
- 캐릭터 발밑은 `(x + 0.5) * size, (y + 1) * size`. 다중 칸 몸체는
  `footprintSpriteX(x, footprint, size)`로 중앙을 구한다. 충돌 판정은 여전히 칸 좌표다.
- 캐릭터 원본 픽셀 크기와 저작된 배율, px 단위 점프 연출은 별개다. 32px 맵이라고
  모든 캐릭터와 이펙트를 무조건 두 배 확대하지 않는다. 크기가 섞인 프로젝트의 보정은 아래
  「타일 크기가 섞인 프로젝트」 절이 정한다.

## 캐릭터 자동 배율 (2026-09-21)

`src/project/characterScale.ts`가 보행 캐릭터의 자동 기준을 소유한다:
`max(1, floor(맵 타일 크기 / 원본 프레임 폭))` (최대 8). 원본을 축소하거나 다시 저장하지
않고 정수 배율로 표시한다. 기본 24×32 프레임은 16/32px 맵에서 1배, 48px 맵에서
2배(48×64)다. 원본 폭 16은 48px 맵에서 3배, 원본 폭 48은 1배다.

- 플레이어 생성·맵 전이·그래픽 변경은 `syncPlayerCharacterScale`로 갱신한다. 같은 배율을
  매 프레임 재설정하지 않아 점프/스윙 트윈을 보존한다. 스윙도 자동 기준 배율로 복원한다.
- NPC·동료·이동 경로의 그림 교체는 `eventSpriteScale`을 공유한다. 일반 소품과 자동
  맞춤된 몬스터 배틀러 그림은 기존 배율을 유지한다.
- 이벤트의 `graphic.scaleMode`는 선택 필드 `auto | manual`이다. 생략하고 `scale`도 없으면
  자동, 기존 명시 `scale`이 있으면 절대 수동 값으로 보존한다(1배 포함).
  명시 `auto`에서 `scale`은 몸 크기 배수이며 자동 기준에 곱한다. 최종 상한은 8이다.
- 이벤트 편집기의 「배율 직접 지정」을 끄면 자동, 켜면 절대 배율이다. 입력에는 실제
  표시 배율을 보여주고, 저장/재로드 후에도 수동 1배와 자동 2배를 구분한다.
  맵의 캐릭터 마커와 몸 미리보기는 현재 맵 크기 및 같은 발밑·배율을 사용한다.
  충돌 몸 크기는 그림 배율과 별개로 유지한다.

재현: `scripts/qa/character-auto-scale.mjs` · `character-auto-scale-editor.mjs` (근거 `verify-shots/character-auto-scale/`).

## 타일 크기가 섞인 프로젝트 (2026-09-24)

`src/project/mapViewScale.ts`가 규칙을 소유한다. 제작자는 맵이 몇 px 칸인지 몰라도 문을 지날 때 화면이 튀지 않아야 한다.

- **기준 칸** `projectReferenceTileSize`: 가장 많은 맵이 쓰는 타일 크기(동률이면 시작 맵, 그다음 작은 쪽).
  맵 하나를 다른 크기로 들여와도 프로젝트 전체의 보이는 크기가 바뀌지 않는다. `project.maps` 객체로 캐시한다.
- **카메라**: 저작 배율(프로젝트 기본값·연출 명령) × `밀도 × 기준 / 맵 칸`(`runtimeMapViewZoom`). 모든 맵이
  기준 맵과 같은 칸 수를 보여준다. 범위 클램프는 저작값에만 건다. 경계는 보이는 세계 크기(canvas / zoom)로 잡는다.
- **캐릭터**: 자동 배율은 기준 칸에서 정하고(`automaticCharacterScale(frame, 기준)`) 세계에서 `맵 칸 / 기준`배로 그린다
  (`mapCharacterScale`, `characterRenderScale(..., referenceTileSize)`). 화면 크기가 맵마다 같다. 수동·예전 명시 배율은
  그 맵 세계 px 의 절대값으로 남는다. 말풍선·데미지 숫자도 같은 세계 배율을 곱한다.
  맵마다 `map.characterScale`(0.25~1, 선택) 를 마지막에 곱해 더 줄일 수 있다 — `mapCharacterSizeFactor`, 월드맵용(runtime-project-schema.md).
- **픽셀 밀도** `playPixelDensity`: 기준보다 큰 칸의 맵이 있으면 캔버스를 정수배로 촘촘하게 만든다(최대 3840×2160).
  16px 기준에 32px 맵이 있으면 캔버스 640×480, 16px 맵은 배율 2·32px 맵은 배율 1 → 양쪽 다 도트 손실 없음.
  캔버스 CSS 는 논리 해상도라 DOM·레이아웃은 그대로다. registry `playPixelDensity`, 읽기는 `runtimePixelDensity`.
  화면 고정 레이어(날씨·분위기)는 `canvas / 밀도` 논리 px 로 그리고 `밀도 / zoom` 으로 스케일한다. 캔버스 px 를 DOM 에 옮기는
  곳(손 칩)은 `worldView` 원점에서 재고 밀도로 나눈다.
- **한 크기뿐인 프로젝트는 모든 배율이 1** — 32px 프로젝트의 캐릭터 1배, 48px 프로젝트의 2배 결정이 그대로다.

한계: 점프 높이(px)·액션 전투 궤적·지면 표시 반지름 같은 세계 px 상수는 아직 세계 배율을 곱하지 않는다.
native fit 배경은 세계 px 기준이라 기준보다 큰 칸의 맵에서 상대적으로 작게 보인다.

## 원본 아틀라스와 표시 크기의 구분

`TilesetDef.tileSize`, `tilesPerRow`, `count`가 원본 이미지 슬라이싱을 정한다.
업로드 텍스처 키에는 세 값이 포함된다. 자료 보관함에서 칩셋을 가져올 때 16/32/48px를
선택하며, 이미지 양 변이 해당 크기의 배수인지 확인한다. 새 업로드/기하 변경 뒤에는
`ensureUploadedTilesetTextures`가 프로젝트 변경 시 한 번 로드·등록하고 다시 그린다.
칸마다 로드를 예약하거나 전역 로드 완료 이벤트를 발행하지 않는다.

번들 기하는 `src/assets/bundledChipsetGeometry.ts`의 `bundledChipsetTileSize`/`bundledChipsetTilesPerRow`에서 읽는다.
액션 스킬의 지면 표시도 맵 크기로 좌표를 계산한다. 기존 RPG2K 쿼터 오토타일은 그 포맷에서만 동작한다.

팔레트와 공간 미리보기의 **표시 칸**은 고정 크기여도 된다. 하지만 `drawImage`의 원본
사각형은 반드시 `tileset.tileSize`를 쓴다 (`harnessSuggestion/kitRender.ts` 포함).
기존 `map.tileSize`/`tileset.tileSize` 필드를 사용하므로 문서 버전 변경은 없다.

## 48px 일반 칩셋 가져오기 (2026-09-21)

`resourceManager.ts`의 크기 선택은 16·32·48 중 이미지 **양 변이 나누어떨어지는**
크기만 제공한다. 이미지 폭으로 크기를 자동 추정하지 않는다. 선택한 값은 업로드 메타데이터,
리소스 프로필, 타일셋에 기록되고, 「현재 맵에 적용」은 맵의 `tileSize`도 갱신한다.
48px는 일반 격자 아틀라스 지원이며 RPG Maker MV/MZ의 A1–E 오토타일 포맷 해석을 뜻하지 않는다.

첫 리소스 가져오기에서 크기 선택 창이 DB의 lazy CSS에 의존하면 리소스 창 뒤에 깔려
클릭할 수 없다. `src/styles/resources/chipset-import.css`가 해당 창만 대상으로 고정 배치,
겹침 순서, 크기와 버튼 스타일을 소유한다. DB를 먼저 열거나 강제 클릭하는 QA로 우회하지 않는다.

재현: `TILE_EDITOR_URL=http://127.0.0.1:<port> node scripts/qa/tile-size-support.mjs` (`verify-shots/tile-size-support/SUMMARY.md`), `scripts/qa/tile-geometry-capture.mjs` · `tile-geometry-runtime-capture.mjs` (`verify-shots/tile-geometry/SUMMARY.md`, 맵 전이는 실제 action 이벤트 사용).
