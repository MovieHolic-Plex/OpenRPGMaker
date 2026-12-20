# 적대적 QA · 10초 MP4 VQA 세부 루브릭 & 루트코즈 수정 카탈로그

## 1. 100점 4축 적대적 채점표 (`video-vqa` 계약)

| 축 | 배점 | 에디터 Track A 체크포인트 | 플레이어 Track B 체크포인트 |
|---|---:|---|---|
| `uiTypography` | 25 | FOUC·미스타일 SVG 폭발 0, 모달 헤더/푸터 겹침 0, 워터마크 침범 0, 톱바/사이드바 정렬 | 픽셀 격자 폰트 통일, 게임별 고유 타이틀 배경/레이아웃, 전투 배너 말줄임 무잘림, 단축키 힌트 비잘림, HUD 비겹침 |
| `visualsSprites` | 25 | 캔버스 타일·이벤트 마커 선명, DB 몬스터/적그룹 미리보기 정상 렌더, 검은 화면 플래시 0 | 주인공 필드·초상·전투 스프라이트 일치, 오브젝트/몬스터 칩 폴백 0, 세계관 맞춤 전투 배경, 누락 리소스 배지 0 |
| `combatMenuMotion` | 25 | 레이어 전환·맵 전환·이벤트 에디터·DB 탭 전환·테스트 실행 창 반응성 | ESC 메뉴 첫 프레임 반투명 고스트/초상 지연 없음, 전투 1턴 공방·VFX·피해 수치 선명, 걷기·포탈 전환 부드러움 |
| `narrativeReliability` | 25 | 에디터 첫 페인트 속도, SQLite 저장(`saved`) → 새로고침 재로드 무손실, 콘솔/페이지 오류 0 | 부팅 시간(불필요 타일셋 미프리로드), 404/콘솔 오류 0, 오프닝→맵1→맵2→전투→엔딩 블로커 0 |

## 2. 반복 발생 고임팩트 루트코즈 카탈로그 (공격적 개선 타겟)

1. **패키지 플레이어 과다 프리로드 (`src/player/exportEntry.ts`)**
   - 증상: 1~2개 타일셋만 쓰는 게임이 37개 번들 타일셋(227MB)을 전부 받아 20초+ 검은 로딩 화면.
   - 해결: `bundledJsonKeysForProject(..., { mapsOnly: true })` + 맵이 실제로 참조하는 `usedTilesetIds`만 `preloadBundledTilesetDefinitions`하고 `withLazyBundledTilesets(eagerIds, () => deserializeParsed(parsed))`로 역직렬화.
2. **지연 로드 모달 SVG FOUC (`src/editor/panels/tileToolbarIcons.ts`)**
   - 증상: `자료집` 등 지연 모달이 CSS 도착 직전 300×150px 거대 검은 SVG 아이콘을 1초간 폭발.
   - 해결: `buildSvgIcon`에서 `<svg>`에 기본 `width="22" height="22"` HTML 속성을 부여(CSS 특이도 0이라 모든 CSS 규칙이 우선).
3. **`create_map({ themeScene })` 권장 크기 누락 (`src/editor/tools/themeScenes.ts`)**
   - 증상: `SIZES` 표에 빠진 장면(`pirate_isles:deck`, `murim_wuxia`, `farm_valley`, `hunter_gate`, `occult_zombie`, `wasteland`, `campus:rooftop` 등)이 `24×24`로 떨어져 `map-too-small` 크래시.
   - 해결: `THEME_SCENES`의 모든 장면·스타일을 `SIZES`와 1:1 동기화.
4. **전투 배너 말줄임 잘림 & 단축키 힌트 잘림 (`src/styles/runtime/battle-skins/`)**
   - 증상: `_battle-look.css`의 `.battle-message-window`가 `left:14%; right:14%`로 좁아 한국어 스킬명이 `…`으로 잘림; `_retro2003.css`의 `.battle-playback-status`가 우측 가장자리에서 잘림.
   - 해결: 배너 폭 확보(`left:6%; right:6%`, `font-size:17px`) 및 상태 칩 `max-width: calc(100% - 24px)`.
5. **`vite-node` CLI EMFILE 파일 감시 폭주 (`vite.config.ts`)**
   - 증상: `npm run harness`·`npm run check:runtime-assets`가 `public/` 수만 개 파일을 chokidar로 감시하다 `EMFILE: too many open files`로 정지.
   - 해결: `vite-node` 실행 시 `server.watch = null` 적용 및 `public/**`, `scripts/css-winners/**`, `qa-runs/**` 감시 제외.
6. **누락 리소스 배지 `undefined` 오염 (`src/player/playSceneMapRuntime.ts`)**
   - 증상: 비정상/문자열 `sprite` 필드로 `sprite.id`가 `undefined`일 때 빈 `누락된 리소스: ` 배지 상주.
   - 해결: `sprite.id` 가드 및 이벤트 그래픽 `{ type: "bundled", id }` 규격 준수.
