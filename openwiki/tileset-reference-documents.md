> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

# 타일셋 참고문서 — 프로젝트 데이터

> 조수가 타일셋에 대해 무엇을 보고 무엇을 못 보는지, 새 타일셋을 가르칠 때의 순서는 [teaching-assistant-tilesets.md](teaching-assistant-tilesets.md) 에서 시작한다.

## 공용 타일셋 참고 이미지는 호스트 주소다 (2026-09-26)

호스트 공용 SQLite 의 `shared_*` 타일셋은 프로젝트로 복사된다(`ensureSharedContent`). 편집기 카탈로그 응답은
그 타일셋과 구조 킷의 참고문서 이미지 dataURL 을 `/__oprn/shared-content/image/<다이제스트>.<png|jpg|webp>` 로
바꾼다(`scripts/lib/sharedContentSqlite.ts` `linkReferenceImages`). 다이제스트는 `referenceImageDigest` 라 같은 그림은 같은 주소다.

- 프로젝트에는 주소가 저장된다. 호스트가 없는 곳(언라인 파일만 옮긴 경우)에서는 그림이 빈다.
  게임 내보내기는 참고문서를 못끼어낸다(`webExport.ts`). 사용자가 올린 참고 이미지는 그대로 dataURL 이다.
- 이미 인라인으로 저장된 옛 프로젝트는 다음 로드에서 `ensureSharedContent` 가 호스트 원본(주소)으로 덮는다.
- 모델 입력은 `resolveReferenceImageDataUrl` 이 주소를 바이트로 바꾼다(`read_tileset_reference`, `read_spatial_reference`).
- 워커·게시 스크립트는 `readSharedContent()` 로 인라인 원본을 그대로 쓴다.
- vite·Electron `app://`·팀 호스트 세 경로가 같은 핸들러를 쓴다. 주소→바이트 색인은 카탈로그 판본당 한 번 만든다.
- 실측(2026-09-26): 기본 라이브러리 응답 압축 45MB → 20MB(이미지 7,550장 → 주소 4,095개), 부팅 전송 55.5 → 30.8MB,
  heap 1.28 → 1.0GB, 로더 해제 교대 4회 평균 11.3 → 10.5s.

## 공용 SQLite 지역 참고문서 조회 (2026-09-24)

`shared-content`에 저장된 지역과 옛 `shared-tile-references.spatial`은 서로 다른 저장 경로다.
기존 조회가 옛 `SHARED_REGION_REFERENCES` 배열만 읽어 새 공용 도시의 MD/이미지를 찾지 못했다.
`sharedSpatialReferences.sharedRegionReferences()`는 호출 시 두 카탈로그를 ID로 합치고
현재 공용 콘텐츠를 우선한다. 지역 갤러리·AI 지역 목록·지역 문서 조회가 이 함수를 공유한다.
지역의 전체 타일 배열도 현재 라이브러리의 `sharedRegionSnapshot`을 먼저 읽는다.
두 endpoint의 부팅 순서나 옛 공간 자료 초기화로 새 지역을 지우지 않는다.
문서의 저장 여부만으로 완료를 판단하지 말고 `read_spatial_reference`의 지역 MD/이미지와
`read_region_reference`의 전체 행을 실제로 읽어 확인한다.

## 사용자 경로와 정본

**자료집(데이터베이스) → 맵 → 타일 → 타일셋 선택 → AI 참고문서 탭 → 용도(마을 등) → MD / 이미지**.
(2026-09-23 부터 타일셋의 첫 화면은 「통행·레이어」다. AI 참고문서는 네 번째 탭.)
현재 프로젝트의 저작 지침 정본은 `project.tilesets[id].referenceDocuments`이며, 문서 본문과 PNG/JPEG/WebP 바이트(또는 번들 정적 경로)를 프로젝트에 보관한다.
로컬 HTML 서버·옛 대화·외부 이미지 URL이 없어도 읽힌다. 모든 AI 모델이 같은 자료를 쓴다.

- 용도 추가/이름·설명 편집/삭제. 용도마다 여러 MD 문서와 이미지.
- MD 직접 편집·미리보기와 MD/이미지 다중 파일 가져오기. 이미지 설명 편집.
- `![설명](image:<id>)`, 같은 용도의 파일명, 유일한 상대 경로 basename을 첨부 이미지로 해석한다.
- 원격 이미지는 자동 요청하지 않는다. HTML은 기존 안전한 Markdown 렌더러에서 텍스트로 표시한다.
- 삭제는 확인 후 수행하며 `recordProjectSnapshot` + `store.update`를 통해 undo·dirty·자동 저장을 공유한다.
- 파생 아틀라스는 `referenceSourceTilesetId`로 원본의 자료를 공유한다. 한 단계만 허용한다.
  공유 화면의 수정은 원본에 반영된다고 표시한다. 자체 문서가 있거나 다른 타일셋이 참조하는 원본은
  원본 선택을 바꿀 수 없다. 끊어진 참조·자기 참조·연쇄/순환 참조는 로드에서 거부한다.

## 타일 화면 구성 (2026-09-21)

`tilesetSettingsPanel.ts`가 전용 타일 목록과 작업대를 렌더한다. `spatialShell.ts`는 tiles 요청을
이 화면에 위임한다. 장소용 설계/배치 모드·인스턴스 관리 메뉴를 타일 화면에 재사용하지 않는다.
왼쪽 타일 목록에 16/32px 규격과 참고문서 수를 표시하고 이름/ID 검색을 제공한다.
용도 선택 → 문서/이미지 목록 → 읽기 영역으로 이동하며, 읽기 영역만 독립 스크롤한다.
그림은 확대 대화상자로 볼 수 있다. `용도 관리`, `MD 편집`, 이미지의 `설명 편집`으로 저작 폼을 연다.
이름·그래픽·투명색은 별도 **설정** 탭에 둔다.

정리한 화면:
- AI 응답 JSON 붙여넣기/선택 드래그 → 제거. `tilesetAiQuestionEditor.ts` 삭제.
- 별도 AI 타일셋 분석 작업실 런처 → 제거. AI 작업은 공통 AI 어시스턴트 진입을 사용한다.
- 생성 감사 레일·AI 재감사·팔레트 프리셋 보조 편집창 → 제거. `tilesetCheckerSummary.ts` 삭제.
- 통행/레이어/지형, 자동 연결, 수동 타일 설명/그룹, 그래픽 설정은 유지한다.

## 저장 계약

`src/project/tilesetReferences.ts`: 용도/MD/이미지 타입과 한도·검증·문서 소유자 해석·내용 revision.
`TilesetDef.referenceDocuments?`와 `referenceSourceTilesetId?`는 선택 필드다.
미작성 레거시 문서에는 기본값을 심지 않는다. JSON/OPRN/SQLite tileset JSON 왕복에서 유지한다.
`src/project/webExport.ts`는 게임 실행에 필요 없는 참고문서와 공유 포인터만 내보내기 사본에서 제외한다. 편집 프로젝트 원본은 보존한다.

용도 32개, 용도당 MD 64개·이미지 256개, MD 120,000자, 이미지 4MB 제한.
**빌드 검사 (2026-10-25):** 번들 참고문서(`src/assets/**/*.json` 안의 용도 묶음)는 `scripts/lib/referenceLimitsGuard.mjs` 가 빌드 시작 때 `REFERENCE_LIMITS` 로 검사한다(vite 플러그인 → ci-fast 의 `build:app`). 넘으면 빌드가 실패하고, 상한의 95% 를 넘으면 경고만 찍는다(현재 `bd-facility-catalog-3` 117,533자 = 98%). 혼자 돌리기: `node scripts/lib/referenceLimitsGuard.mjs`. 왜: 런타임 검사는 저장 때만 돌아서 상한을 넘은 번들 문서(262k, #3473)가 모든 프로젝트의 저장을 막고 매 부팅을 «첫 부팅»으로 만들었다.
ID는 중복 불가. 업로드 이미지는 실제 디코딩 후 반영한다. MD와 이미지는 한 번의 변경으로 가져온다.

## AI 선행 읽기 계약

1. `list_tileset_references(tilesetId)`로 용도를 고른다.
2. `list_tileset_references(tilesetId, categoryId, offset)`로 자료 ID를 20개씩 조회한다.
3. 각 MD를 `read_tileset_reference(tilesetId, categoryId, documentId, offset)`로 읽는다.
   6,000자 단위이며 `nextOffset: null`까지 조회한다.
4. 각 그림을 같은 도구의 `imageId`로 조회한다. 실제 이미지 입력이 전달된다.
   - **한꺼번에 읽기 (2026-10-04):** `documentId`·`imageId` 를 둘 다 빼면 그 용도의 이미지 전부(첫 묶음에만)와 MD 쪽을
     응답 data 30,000자 안에서 담는다. 넘친 쪽은 `remaining` 에 남고, 응답의 `after`(읽은 `documentId:offset` 누적)를 그대로
     넘기면 이어 읽는다. Pi 는 이 도구 결과만 32,000자까지 싣는다(`toolAdapter` `REFERENCE_MAX_DATA_CHARS`, 다른 도구는 12,000) —
     잘린 결과는 읽은 것으로 치지 않기 때문이다. 관문(`TilesetReferenceEvidence`)은 `documents[]`·`images[]` 를 쪽·그림마다 읽은 것으로
     치고, 거절 문구는 빠진 용도마다 한 번에 읽는 호출을 먼저 보여 준다.
   이미지의 `offset`은 생략하거나 0이다. 선택 필드를 모두 채우는 제공자와의 호환을 위해 0도 허용한다(2026-10-04). 양수 offset은 계속 거부한다.
5. **다음 모델 응답에서** 타일 쓰기를 한다. 용도가 여러 개면 `referencePurpose: <categoryId>`를 지정한다.
   한 개면 자동 선택한다. 선택 용도의 모든 문서/그림이 필요하다. 다른 용도는 필요에 따라 추가 조회한다.

강제 경계는 실제 조수 `scripts/lib/piAgentRuntime.ts` + `src/ai/piAgent/toolAdapter.ts`이며
`PiTilesetReferenceGate`를 실행당 하나 생성해 초기·발견·fallback 도구 모두에 공유한다.
`onPayload`로 제공자 요청을 관찰하고 성공한 assistant `message_end`에서만 읽기 증거를 적립한다.
일반 조수와 작은 일 모두 OpenAI 호환 서버의 빈 답 뒤 이미지를 빼고 재시도하면, 재시도 응답이 성공한 차례에는 도구 결과의 글만 인정한다.
Responses/Chat Completions/Anthropic/Gemini의 실제 tool result와 image 구조를 확인한다.
텍스트 잘림, 이미지 미지원/누락, 제공자 오류, 같은 응답의 조회+쓰기는 통과하지 않는다.
도구 결과에 다른 글이 붙어도(v2 인자 고침의 «Fixed: …» 알림 조각·줄) 결과 JSON 만 떼어 대조한다(2026-11-11, `openwiki/assistant-v2.md`).
내용 revision에는 그림 바이트도 들어가므로 수정하면 이전 읽기 증거는 무효다.
레거시 AssistantSession도 정확한 본문 전달과 imageDelivery 영수증을 사용한다.

`TILESET_REFERENCE_WRITERS`는 맵 생성·변형/타일 배치/집·마을/공간 적용 계열의 명시적 목록이다.
새 배치 도구를 추가하면 이 목록도 갱신한다. 목적은 키워드 추측 대신 도구의 `referencePurpose`로 선언한다.
선행 읽기 **거부**는 그중 모델이 타일을 직접 고르는 `TILESET_REFERENCE_TILE_CHOOSERS`(타일 번호·재질 어휘·팔레트·조립법 ID)에만 걸린다(2026-09-24).
빈 맵 생성·크기/복제/이동·결정론 파이프라인·세션 전진은 코드가 타일을 고르므로 문서를 읽어도 결과가 같다 — 이 도구들의 `referencePurpose`는 받기만 하고 무시한다.
이 장치는 자료의 **전달**을 확인한다. 이해도·배치 품질을 자동 보장하지 않는다.
외부 에이전트용 추출: `scripts/content/export-tileset-references.mjs <project.json> <tilesetId> <new-directory>`.

## 확인 자료와 범위

`verify-shots/tileset-references/`: 실제 DB UI, 편집/업로드 관찰, 제공자 전달 형식별 차단/허용 관찰,
저장 영수증. `scripts/qa/capture-tileset-references.mjs`는 브라우저에서 실제 모듈을 호출한다.

## 번들 참고 이미지는 정적 경로다 (2026-09-25)

`TilesetReferenceImage.dataUrl` 은 두 형태다. 사용자가 올린 그림은 `data:image/...;base64,` 로 프로젝트와 함께 이동한다.
번들이 준 그림은 같은 출처 정적 경로(`/assets/...png|jpg|webp`, `isBundledReferenceImage`)다.

- 왜: 번들 JSON 에 dataURL 이 수십 MB 있었고, 모든 프로젝트 문서에 복사되어 부팅·저장 멈춤의 주원인이었다.
- 현재 구조: 테마별 번들 참고 PNG는 `public/assets/<theme>-references/`(예: `public/assets/jp-city-references/`, `public/assets/modern-city-references/`, `public/assets/sky-island-references/` 등) 아래 정적 경로로 직접 서빙한다. `src/assets/bundledReferenceImageManifest.json` 은 현재 비어 있다(`{}`).
- 기존 프로젝트: 부팅 정규화기 `bundledReferenceImages` (`externalizeBundledReferenceImages`) 가 매니페스트에 있는 인라인 사본만 경로로 바꾸고 저장한다. 사용자가 올린 그림은 그대로 둔다.
- 화면(`tilesetReferencePanel`)은 `<img src>` 라 두 형태를 그대로 쓴다. 모델 입력은 제공자가 이 호스트 경로를 못 읽으므로
  `resolveReferenceImageDataUrl` 로 보낼 때만 바이트로 바꾼다(`TilesetReferenceEvidence.imagesForRead` 는 async).
  Node(헤드리스·테스트)에서는 체크아웃의 `public/` 을 읽는다. `export-tileset-references.mjs` 도 경로를 `public/` 에서 읽는다.
- 플레이어 빌드는 `publicDir: false` 이고 내보내기는 참고문서를 지우므로 이 파일들은 게임 산출물에 들어가지 않는다.

### Emerald 몬스터 원본 도트 변형 (2026-10-04)

`emerald_monster_*` 7종은 원본 `monster_*`의 번호·킷·통행을 유지하고 그림만 native 좌표 레시피에서 다시 저작한다. 파생 참조 포인터를 쓰면 원본 용도만 보여 새 표본이 가려지므로, `defaults/emeraldMonsterKit.ts`가 전체 조립 용도와 Emerald 판본 안내를 직접 복제한다. 공용 소스는 `tiledata/emerald-monster`, prepare는 `scripts/content/prepare-emerald-monster.py`, 배포는 `src/assets/emeraldMonsterReferences.json`과 `public/assets/emerald-monster/references`. 참조 JSON에 이미지 바이트를 넣지 않는다.

## 버들항 밝은 잔디 접지·꾸밈 공용 용도 (2026-10-04)

`beodeul-ground-dressing`은 `beodeul_city`와 `beodeul_ground` 양쪽이 들고 태어난다.
`ensureBeodeulGroundReferences`는 기존 프로젝트의 빠진 용도/자료를 보충하고 같은 용도의 저자 추가 문서는 보존한다.
source `tiledata/beodeul-ground/` → `prepare-beodeul-ground-references.mjs` → `beodeulGroundReferences.json`; 그림은 `/assets/beodeul-ground/` URL이다.
`dress_beodeul_ground`는 참고문서 쓰기 도구 목록에 등록됐으며 정해진 레시피 적용 도구이므로 `TILE_CHOOSERS`에는 넣지 않는다.

- 작은 마을 자료(`prepare-beodeul-small-village-references.mts`): `SMALL-VILLAGE.md` · `small-village-example.json` (40×30 네 층 전체 배열).
- 민가·교회 원본 보존 보정(`prepare-beodeul-architecture-references.mjs`): `beodeul_architecture`는 `referenceSourceTilesetId:beodeul_city`로 공유. 기존 지붕·윤곽·도트를 보존하며 창문·중복 문·기초만 국소 보정한다.
- 공동마당 자료(`prepare-beodeul-courtyard-references.mts`): `COURTYARD.md` · `courtyard-example.json` · `/assets/beodeul-ground/courtyard-native.png`. 각 MD는 120,000자 상한을 지키며 이미지 바이트는 JSON에 넣지 않는다.
