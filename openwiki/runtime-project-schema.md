> 저장소 전환 안내(2026-09-21): 현행 정본 저장소는 로컬 폴더의 `project.sqlite` 다. 과거 원격 DB(LegacyDb) 이관·퇴역 지침은 [프로젝트 저장 전환](storage-retirement.md), 팀 협업 호스트는 [팀 프로젝트 호스트](team-project-host.md)를 따른다.

## 로컬 SQLite 정본 · 저장소 포트 · 세이브 스키마 (Save5/Save6)

- **저장소 포트 (`src/project/persistence/types.ts`, `repository.ts`):** 호출 시점에 preload 브리지(`window.oprn`)가 있으면 Electron 어댑터, 없으면 메모리 어댑터(`createMemoryRepository`)를 고른다. Electron IPC 와 브라우저 HTTP(`scripts/oprn-serve.mjs`)가 같은 서비스를 쓴다([team-project-host.md](team-project-host.md)).
- **로컬 SQLite 어댑터 (`electron/local-store/`):** `node:sqlite`(`DatabaseSync`)만 쓰는 Node 전용 라이브러리로 헤드리스 도구(`scripts/oprn-store.mjs`, `scripts/oprn-tools.mjs --project-dir <dir>`)가 같은 폴더를 연다. 폴더 구조는 `project.sqlite` + `assets/` + `backups/`(`VACUUM INTO`), 10테이블(`meta`·`project`·`maps`·`commits`·`changes`·`ai_activity_logs`·`ai_conversations`·`ai_analysis_runs`·`assets`·`tileset_blobs`), 단일 트랜잭션 + SHA-256 CAS + 리비전 증가, PRAGMA `journal_mode=WAL`·`synchronous=FULL`·`busy_timeout=5000`·`foreign_keys=ON`.
  - **타일셋 접기 (`electron/local-store/tilesetFold.ts`):** `project.current_json` 의 타일셋 칸은 `{"$blob":"<sha256>"}` 표식으로 저장하고 본문은 `tileset_blobs` 에 내용 주소로 1회만 보관한다(`current_sha256`·`exportSerialized()`·`loadSnapshot()` 은 펼친 글 기준 바이트 동일). `FoldHashCache` 로 접두 SHA-256 상태를 재사용하고, `replaceMapMirrors` 는 바뀐 맵만 upsert 하며, `separateInlineMediaOnOpen` 은 접힌 행으로 먼저 어휘 검사하고, 살아 있는 blob 목록은 행 sha 별 `liveMemo` 로 기억한다. SQL 로 `current_json` 을 직접 읽지 말고 `openLocalProjectStore().exportSerialized()` 또는 `npx tsx scripts/content/read-project-sqlite.mts <폴더|project.sqlite>` 를 쓴다.
  - **접힌 로드 (`oprn:project.loadFolded`):** 편집기는 접힌 행만 받고 타일셋 본문은 IndexedDB `oprn-tileset-blobs`(키 = 본문 sha)에서 채우며 없는 것만 `oprn:project.tilesetBlobs` 로 요청한다(`src/project/persistence/core/foldedProject.ts`).
  - **렌더러 맵 패치 준비:** `projectPatch` 는 일반 JSON 가지를 참조/구조로 비교해 첫 차이에서 멈추며 `diffProjectDocumentsSliced`/`withWirePatchValuesSliced` 가 긴 배열도 256항목마다 양보한다.
  - **경계 가드 & 패키징:** SQLite import 는 `electron/local-store/**` 만, `src/**` 는 `electron/shared/**` 만 허용(`test/noLocalProjectDb.test.ts`, `test/persistence/storageBoundary.test.ts`). `electron-builder` 패키징(`npm run package`)은 `build:packaged`(`.env.packaged`)로 비밀 `VITE_*` 를 비우며, 데스크톱 시작 화면→편집기 전환 시 `electronRepository.openFolderHeldByMainProcess()` 로 주 프로세스 세션에 재부착한다. 메뉴 `CmdOrCtrl+S` 는 `oprn:lifecycle.save` → 렌더러 `store.flush()`.
- **저장 스킵 세션 & 진실한 정규화 상태:**
  - `?freshProject=1` / `?blankProject=1` 은 `isSaveSkippedLocation()` 으로 저장을 생략하며 `{ kind: "error", code: "session-not-persisted" }` 안내(「저장 안 됨 · 이 탭만」)를 유지한다(`test/itemAddPersistence.test.ts`).
  - `store.normalizeCurrentProject` 는 정규화 전후 `structuralJson` 을 비교해 실제 변경 시에만 dirty 와 `mutationGeneration` 을 올린다. 비동기 수리·저장은 `contentLineage` 를 캡처해 프로젝트 교체 뒤 늦은 응답이 새 프로젝트를 오염시키지 못하게 막는다.
- **수락 저장 영수증 (`ProjectPersistenceReceipt`, `src/project/store.ts`):** `ProjectFlushResult` 의 `saved` 에 `revisionId`·`projectId`·`mutationGeneration`·`contentIdentity`(SHA-256 of `serializeForComparison(projectWithoutEventDrafts(...))`)를 담는다. `store.verifyPersistedRevision(receipt, { signal?, validate? })` 는 WeakMap 으로 스토어 발급 객체만 수락해 읽기 전용 검증을 수행하며, 프로젝트 교체·재로드 시 `isPersistenceReceiptCurrent` 는 false 가 된다.
- **세이브 스키마 Save5 (`SAVE_SCHEMA_VERSION = 5`, `src/player/saveSlots.ts`) 및 슬롯 20칸 (`#5558`):**
  - 프로젝트 `SCHEMA_VERSION` 은 4(`Project.version`), 세이브 스냅샷은 독립 `SAVE_SCHEMA_VERSION = 5` 다(Save4 는 메모리 업그레이드 수용, Save3 이하·미래 버전 거부).
  - 수동 저장 슬롯은 **`SAVE_SLOT_COUNT = 20`**(`SaveSlotIndex 1..20`, `SAVE_SLOT_INDICES`, `isSaveSlotIndex`)이며 키는 `oprn:save-slot:v5:1..20`, 자동 저장은 `oprn:save-slot:v5:auto`(내보내기 네임스페이스가 `oprn` 을 대체). 새 키가 `null` 일 때만 구 키를 읽기 전용으로 조회한다.
- **명시적 게시 정체성과 Save6 (`meta.publication`, `src/project/publication.ts`):**
  - 선택 `meta.publication`: `gameId`, `versionLabel`, SHA-256 `runtimeTarget`, `saveCompatibilityId`, `acceptedSaveCompatibilityIds`.
  - 정체성이 있는 게임은 Save6 키 `oprn:game:<gameId>:lineage:<saveCompatibilityId>:save-slot:v6:<slot|auto>` 를 쓰고, 커뮤니티 `/play/<slug>/...` 에서는 `exportEntry` 가 URL 에서 `saveIsolationScope` 를 파생해 `oprn:community:<encoded-listing-slug>:game:...` 로 격리한다(`setSavePublication`). 타 스코프 스냅샷·정체성 없는 Save6 는 거부하며, 커뮤니티 부팅은 전역 레거시 키 이관을 건너뛴다(`exportStorageBoot.ts`).
  - `importSaveCopy` 는 같은 리스팅 스코프의 허용 선행 계보 키만 빈 수동 슬롯으로 복사하고, 리스팅 간 이동은 플레이어가 직접 고른 파일(8 MiB 상한)을 `importSelectedSaveFileCopy` 로 검증·스코프 재바인딩해 빈 슬롯에 쓴다.

## 타일셋 저장 최적화 · 번들 참조/차이 · 지연 로드 · 내보내기 경계

- **참고문서 소유 분리 (`src/project/referenceOwnership.ts`, `installReferenceOwners.ts`):** `projectWireView` 가 번들/공용 라이브러리 판본과 JSON 동치인 타일셋에서만 `referenceDocuments` 를 빼고 `referenceDocumentsOwner: "bundle" | "shared"` 표지를 남기며, `deserializeParsed` 가 편집기 부팅 시 `installReferenceDocumentOwners()` 로 되돌린다(`.oprn` 의 `serializePretty` 는 `keepReferenceDocuments` 로 통째 보관).
- **부팅 정규화 표식 & 편집기 시작 지연 (`src/project/bootNormalization.ts`, `src/util/bootSettled.ts`):**
  - `project.meta.bootNormalization = { v: NORMALIZER_VERSION, lib }` 가 일치하면 `normalizeCurrentProject` 가 정규화기 16종과 전후 `jsonContentDigest` 를 건너뛴다. 빌드 시에는 git 커밋 대신 정규화기 입력 내용 지문(`scripts/lib/normalizerFingerprint.mjs` → `__OPRN_NORMALIZER_FINGERPRINT__`)을 쓴다. 새 정규화기 모듈을 추가하면 `NORMALIZER_ENTRIES` 에 등록하고, 커밋 변화 없이 로직만 바꾸면 `NORMALIZER_VERSION` 을 올린다.
  - 타일셋 요약(`primeSharedEntryDigests`)·기준본 요약(`store.baselineFrom`)·커밋 기준 요약은 `afterBootSettled` 로 첫 화면 뒤 유휴 구간에 항목별 양보하며 계산한다. 큰 번들 칩셋 정의는 `bundledJson.ts` 지연 로드로 분리했다([architecture.md](architecture.md)).
- **번들 타일셋 참조 (`src/project/bundledTilesetRefs.ts`, 웹 내보내기):** `prepareWebExport` 에서 번들 정의와 동치인 타일셋은 머리 + `bundledTilesetRef: <정의 지문>` 만 남기고 `deserializeParsed` 가 플레이어 번들에서 되돌린다(지문 불일치·미지원 번들은 `ProjectFormatError`).
- **번들 타일셋 차이 저장 (`src/project/bundledTilesetDiff.ts`, SQLite 형식 3):**
  - 저장본(SQLite·호스트 전송·해시)은 번들 `id`/`image` 가 일치하는 타일셋을 머리 + `bundledTilesetDiff: { v:1, keys, set?, arrays?, del? }` 차이로 싣는다(`projectWireView` 단일 초크포인트; 웹 내보내기 `inlineBundledTilesets` 와 `.oprn` `keepReferenceDocuments` 는 자기완결 통째 유지). 형식 버전은 `LOCAL_STORE_FORMAT_VERSION = 3` (구 앱은 열기 거절). 롤백은 `setBundledTilesetDiffWriting(false)` 후 1회 저장(읽기는 항상 활성).
  - **시트 끝 칸 삽입 호환 (`bundleInsertion` / `settleThemeBundleTail`):** 버들항처럼 번들 자체 `tileGrafts` 를 가진 시트가 S 칸(줄 폭 배수) 자라면 `restoreOne` 이 `bundleBeforeInsertion` 으로 저장 당시 번들을 재구성해 차이를 얹고, 로드 정규화가 `relocateLocalTail` → `extendPickedParts` → `mergeShippedKits` 로 새 번호로 옮긴다. 자체 이식 칸이 없는 14개 테마 번들(`desert_east`, `jp_city`, `snow_north` 등)은 각 `ensure<X>Tileset` 앞단에서 `settleThemeBundleTail` 로 프로젝트 이식 꼬리만 새 번들 끝 뒤로 민다. **번들 칸을 굽거나 이식 목록을 바꾸면 커밋 전에 반드시 `npx tsx scripts/content/check-bundle-save-compat.mts <저장본 폴더...>` 로 검증한다.**
  - **지연 되돌리기 (`withLazyBundledTilesets`, `bundledTilesetLazy.ts`):** 접힌 행 로드는 맵이 쓰는 `mapTilesetIds` 만 비동기 복원하고 나머지는 머리만 든 지연 객체로 둔다(접근자 속성으로 제자리 복원; Proxy 는 `structuredClone` 을 깨므로 금지). 자료집·조수 첫 턴 등 전체 순회 전에는 `preloadPendingLazyBundledTilesets` 로 비동기 선로드한다.
  - **새 프로젝트 지연 시드 (`src/project/defaults/freshStarter.ts`):** `createFreshStarterBlankProject` 는 구운 차이 보기(`src/assets/bundledTilesetFreshViews.json`)에서 지연 타일셋으로 태어나며(`isFreshBundledTileset`), 호스트 `freshBundledViewsHost.ts` 도 동일 보기는 재검사를 건너뛴다. 번들 정의나 정규화기를 바꾸면 `node_modules/.bin/vite-node --script scripts/content/bake-fresh-bundled-tileset-views.mts` 로 다시 굽는다(`test/freshStarter.test.ts`).
- **타일셋 메타·문법·외관 필드:**
  - `TilesetDef.look?: { textureKey, surface?, trees?, woods?, houses?, plaza? }` (`src/assets/tilesetLooks.ts`, [beodeul-city.md](beodeul-city.md)).
  - `TilesetDef.transparentColor` (`#rrggbb`), `family` (`src/project/tilesetFamily.ts`), `kind` (`"rpg2k" | "custom"`), `slideTiles` (`SlideRule`, [runtime-sessions.md](runtime-sessions.md)), `suppressedHarnessGroupIds`.
  - `TileGroupMetadata.junctions`/`overlays`/`rules` (`hard`/`medium`/`soft`, `src/project/lint/clusterRuleValidators.ts`), `cellLayers`, `sourceBlocks`, `patternGrammar.kind:"repeatable_block"`.
  - `TilesetDef.palettePresets`(`pp_` 접두)와 시맨틱 `tileGroups` 는 별개 계약. `TileAiMetadata` 는 인간 교정 시 `origin:"user"`/`confidence:1`/`locked:true` + 레거시 `source:"user"`/`userLocked:true` 를 함께 쓴다(`src/project/tilesetPalette.ts`). 레거시 `tileset.terrainTemplates` 는 로드 시 버리고 재직렬화하지 않는다.
  - 타일셋 참고문서 계약은 [tileset-reference-documents.md](tileset-reference-documents.md).
- **웹 내보내기 · `.oprn` 단일 파일 컨테이너 (`src/project/webExport.ts`, `src/project/package.ts`):**
  - `prepareWebExport` 는 이벤트 초안·`monsterMetadata`·`audioDescriptions` 를 제거하고, 미사용 `assets.uploaded` 와 맵이 쓰지 않는 번들 타일셋(전이 이식 원본 제외)을 정리한 뒤 1회 역직렬화 검증을 통과해야 성공한다. SQLite 업로드 자산 `ref` 는 `webUploadedAssetPath` → `assets/uploaded/` 로 패키징하고 `exportEntry` 가 `exportUploadedAssets` + `inlineAssetStore`(`withInlineAsset`)로 URL 을 해석한다.
  - 파티 전투 후면/폴백·idle 시트는 `src/battle/partySpriteResources.ts` 와 `webExportAssets` 가 함께 수집한다. 빈/HTML 바이트는 즉시 거부한다.
  - `.oprn` (`OPRN_EXTENSION`, `application/vnd.openrpg.project+zip`)은 편집기와 플레이어 양쪽이 읽는 단일 파일 게임 컨테이너다(`src/player/oprnGameFile.ts`, `oprnGameFilePicker.ts`). 파일로 연 게임은 그 파일의 `exportedProjectId` 를 세이브 네임스페이스로 써서 번들 게임과 세이브가 섞이지 않는다. 플레이어 열기 화면은 `.oprn`/`.rpgzzu` 만 허용한다.
  - `createBlankProject()` 는 20×15 기본 풀 맵 1장의 빈 시드, `createSampleAdventureProject()` 는 별도 샘플 어드벤처다. `ensureDefaultDatabaseIconResources` 는 기존 기본 행의 아이콘 연결만 보정하며 삭제된 기본 카탈로그 행을 부활시키지 않는다(신규 주입 시에는 참조 스킬·상태도 함께 보강해 댕글링 참조 0건을 유지한다; `state_death` 는 엔진 내장 sentinel).

## 이벤트 명령 · 신규 네이티브 19종 (`#5557`) · 위치 구역 · 이동/초안 스키마

- **신규 네이티브 이벤트 커맨드 19종 (`#5557`, 2026-11-30):**
  - **플로팅 텍스트 (`src/project/floatingText.ts`):** `floatingText` 명령 — `tones` (`info | reward | damage | heal`), 지속시간 `200..10000ms` 정규화·검증.
  - **확장 커맨드 8종 (`src/project/expansionCommands.ts`):** `setStringVariable`, `inputText`, `readDocument`, `actionGauge`, `locationBanner`, `speechBubble`, `pushPullObject`, `impactFrame`.
  - **3차 확장 커맨드 10종 (`src/project/expansionCommandsV3.ts`):** `inspectHotspot`, `combinationLock`, `characterLeap`, `throwProjectile`, `toastNotification`, `bossIntroCard`, `radialChoiceWheel`, `scrollingText`, `visionCone`, `crisisCountdown`.
  - **타입·검증 배선:** `src/project/types/events.ts` 에 유니온 등록, `src/project/io/shapeCommandFields.ts` 가 와이어 형태·범위를 검증한다. 런타임 실행기는 `src/player/playSceneFloatingText.ts`·`playSceneExpansionRuntime.ts`·`playSceneExpansionRuntimeV3.ts`([runtime-sessions.md](runtime-sessions.md), [runtime-m2-flow-controls.md](runtime-m2-flow-controls.md)).
- **목표 명령 대상 이벤트 (`fields.targetMapId` · `targetEventId`, 2026-11-12):** `m2-214-ui-command`(`surface: "objectiveChip"`)의 `fields` 에 평탄한 문자열 두 칸으로 추가(둘 다 있을 때만 대상으로 해석; 스키마 버전 불변).
- **시스템 오디오 큐 명령 (M2 027/028):** `cue` + `operation: "set"|"reset"`, `volume` 0..100(`src/project/systemAudioOverrides.ts`).
- **명명 로케이션 레이어 (`GameMap.locations`, `src/project/mapNamedLocations.ts`) 및 이관 (`src/project/mapLocationAdoption.ts`):**
  - `MapNamedLocation { id, name, x, y, w, h, note?, tags?, color?, origin? }`. 빌더 기록인 `GameMap.layoutPlan` 과 분리되며 `adoptLayoutRegionsAsLocations` / `adoptLayoutRegionsForMaps`(`DEFAULT_ADOPTION_ROLES = ["plaza","market"]`, 사각형 기준 재바인딩, 충돌 정책 `suffix|skip`, 무변경 no-op 스냅샷 방지)로만 단방향 승격한다.
  - 참조 지점: `map.encounterTable[].conditions.locationId`(레거시 `region` 보다 우선)와 `Condition` `{ kind:"insideLocation", locationId, inside }` (페이지·맵 fork·전투 세 표면 일치, `test/conditionEvaluatorParity.test.ts`). 맵 리사이즈·시프트는 삭제 없이 경계 1×1 로 클램프하고, 삭제된 구역 참조는 `projectLint`(`map-location-missing-ref`) + `repairMapLocationReferences`(`remap|detach|freezeRect`)로 복구한다.
- **구역 드나듦 트리거 (`{ kind:"locationTransition", locationId, transition }`, `src/project/locationTransitions.ts`):**
  - 점유 집합(`locationsAtPoint`)의 시간 미분으로 enter/leave 를 판정하며, 세션에는 ID 만 `session.occupiedLocationIds` 로 저장한다(옛 세이브·새 게임 시작은 기준선만 심고 발동 안 함; 순간이동은 `transferLocationOccupancy` 원자 판정; 같은 맵 워프는 leave+enter 둘 다 발동). 삭제된 구역 트리거 복구(`detach`/`freezeRect`)는 `action` 으로 강등한다(`test/locationTransitions.test.ts`).
- **이동 · 충돌 · 호핑 · 변수/루프 · 대사 별칭 · 이모트:**
  - `EventPageGraphic.scaleMode: "auto" | "manual"` ([tile-geometry.md](tile-geometry.md)), `GameEvent.name`·`placementRole?: "npc"`, `EventPage.interaction`·`movement.pursuit` ([horror-authoring.md](horror-authoring.md)).
  - `chase` 이동 + `GameMap.safeZones`; RM2K3 동일 층 충돌(`isPlayerOccupyingTile`, `canNpcMove`); 호핑 명령 `{kind:"jump", dx, dy, heightPx?, durationMs?, se?}`(0..960px, 60..5000ms) 및 `{kind:"dropIn", ...}`(걸음 이벤트 미발생).
  - 변수 연산 `/=` 는 `Math.trunc` + `−9,999,999..9,999,999` 클램프, 0 나누기는 값 유지+경고; `stack.breakLoop` 는 가장 가까운 `loopOwner` 만 끊고 루프가 없으면 경고 후 1칸 진행(`maxLoopIterations = 100,000`).
  - 대사 원문 읽기 `textBodyOf` 는 `body` → `text` → `lines` → `dialogue.lines` 순(`test/textLegacyLines.test.ts`). `showEmote` 는 `pruneDanglingCommandRefs` 에서 없는 대상 이벤트를 `{eventId:""}` 로 정리.
- **정본 이벤트 초안 투영 (`committedEvents`, `projectWithoutEventDrafts`, `src/project/eventDraftVault.ts`):**
  - 열린 편집기 초안(`draft.kind:"new"|"edit"`)은 메모리 `Project` 안에 있더라도 정본 출력이 아니다. 저장·내보내기·스냅샷은 `projectWithoutEventDrafts()` 를 쓰고, 편집기 목록/캔버스만 `editorWorkingEvents()` 를 쓴다. `eventDraftVault.ts` 는 로컬 복구 보관함이며, `persistEventDraftVaultNow()` 는 동일 `projectId` 의 대기 디바운스를 취소한다(`test/eventDraftVault.test.ts`). `store.beginReadOnlyProjectSnapshot()` 은 런타임 샌드박스 동안 읽기 전용 스냅샷만 노출한다.

## 데이터베이스 · 전투 · 몬스터 · 시네마틱 · HUD · 시스템 스키마

- **대사 책상 (`project.dialogueDesk`, `src/project/dialogueDesk.ts`):** 화자 말투 `voices`(800자), 미수락 제안 `proposals`(최대 400), 창 측정 캐시 `window`, 대본 장면 한 줄 요약 `sceneNotes`(200자, 최대 2000). 런타임은 읽지 않는다.
- **세계 지도 & 월드맵 (`project.worldAtlases`, `map.worldmapSource`, `map.characterScale`, `map.mapRole`):**
  - `project.worldAtlases` (6종 이동 구조·`roomShape` 0–9, [worldmap-navigation-structures.md](worldmap-navigation-structures.md)).
  - `map.mapRole: "world"` 또는 `map.worldmapSource` (`isWorldPaceMap`)는 걸음 50% 속도·기본곡 `oprn-bgm-world-field`(12곡 `public/assets/oprn-worldmap-bgm/`). `worldmapSource` 는 `{ theme, ops, terrainId?, palette?, base?, fitSalt?, variant? }` ([worldmap-terrain-editing.md](worldmap-terrain-editing.md)).
  - `map.characterScale` (0.25~1, `mapCharacterSizeFactor`), `EncounterConditions.terrainId?`, `DatabaseTerrainRecord.vehiclePassage.{chocobo?,cart?,raft?}`.
- **캐릭터 · 외형 · 발 기준점 · 보행 주기:**
  - `ActorRecord.faceResourceId`(독립 48×48, `faceIndex` 제거·`migrateV3toV4` 이관), `characterIndex`(0..7, 0 생략).
  - `ActorRecord.battleMotion?` & `EquipmentRecord.battleMotionStyle?` ([character-battle-motion.md](character-battle-motion.md)).
  - `database.characterAppearances?`(`characterAppearances.ts`, `characterAppearanceValidation.ts`): charset/face/bust 묶음, `changeFace` 의 `appearanceId`+`presentation:"face"|"bust"` 지원. 캐릭터/얼굴 메타데이터 정본은 호스트 공용 카탈로그([editor-database.md](editor-database.md) 참조, 기존 `ResourceProfile.characterSlots` 호환 유지).
  - `SpriteDef.anchor?: {x,y}` (프레임 내 원본 발 기준점; 공용 라이브러리 `SharedContentLibrary.sprites` 도 함께 보존). `assets.uploaded[id].meta.walkFrameMs` (50..1000ms, 생략 80ms).
- **스킬 · 장비 · 상태 · 전투 규칙 · FF6 · 포켓몬/몬스터 확장 (모두 v4 선택 필드, 미사용 시 바이트 불변):**
  - `SkillRecord.scope` (`self | ally | allAllies | enemy | allEnemies`), `retroChoreographyId`, `hpCostPercent`(0~100), `drainPercent`(0~100), `unforgettable`, `statStageEffects`, `weather`, `maxPp`(1..99), `gen1CriticalRate`, `oncePerBattle`, 수식/크리/쿨다운/타수([runtime-battle.md](runtime-battle.md)).
  - `database.skillChoreographies?` (`src/project/skillChoreographyRecords.ts`, `chor_*` id + `speed`/`weight`/`tint`/`screen`). `ensureRetroRosterRecords` + `retroRosterDependencies.ts` 가 확장 직업 6종·기믹 상태 8종·`elements.grass` 를 누락 시에만 보충한다.
  - `EquipmentRecord.statBonuses` (−9999~9999 음수 민첩 등 보존), `apGrants`/`apRate`/`levelUpBonus`; `database.equipmentSlots?` (`src/project/equipmentSlots.ts`, 기본 5슬롯 외 커스텀 슬롯 추가; 삭제된 슬롯을 담은 세이브는 `snapshotLoadBlocker` 가 거부).
  - `StateRecord.battleAura`, `disablesEquipSlot` (`test/stateSlotAuraSave.test.ts`), `gen1MajorStatus`(`poison|burn|sleep|freeze|paralysis|toxic`), `volatileStatus` (`"confusion"`), `runtimeEffects.invertHealing`/`grantSkillIds`/`forcedAction:"rage"`.
  - `ItemRecord.ppRecovery?: {flat, percentMax}` (`src/project/monsterMedicine.ts`), `heldEffect?`; `ItemCaptureProfile.ballClass`/`condition?`.
  - `EnemyRecord.battleScalePercent?` (10~300, 100 생략), `factionId`, 조건부 드롭/AI; `normalizeTroopRecord` 중복 페이지 ID 결정적 복구 및 `ReferenceContext.enemySlotIds` 범위 검증.
  - `MonsterSpeciesGraphic.backResourceId?`, `MonsterSpeciesRecord.machineSkillIds?`, `ability?`; `MonsterInstance.heldItemId?`/`caughtBallId?`; `Condition` `{ kind:"monsterSpecies", speciesId, present }` (`src/project/monsterOwnership.ts`); `monster-collect` 프리셋은 `system.battleParty = "monsters"` + `system.battleFlow = "strict"` + `battleModel = "gen1"` 필수.
  - 포켓몬풍 필드·진행 선택 필드: `EncounterTableEntry.levelMin?/levelMax?`, `GameOverSettings.goldLossPercent?`, `RewardPolicy.expShare?/trainerPrizePerLevel?`, `SystemRecords.captureShakesVariableId?`, `system.vehicles[].flightView?: "mode7"`.
  - FF6 세이브 필드: `actorApProgress`, `learnedViaAp`, `actorRageEnemyIds` (`saveSlots.ts`).
- **퀘스트 · 스토리 플래그 · 스위치/변수 · 진영 · 세계관 · 성장 · 엔딩:**
  - `QuestDef`: `presetId`(`src/project/quest/questPresetIds.ts` 28종), `dialogue`, `blueprint`, `order`, `repeatable`, `requiresQuestKeys`, `onAcceptItems`, `effects`, `worldChanges` + 그래프 퀘스트 `completesWhen`. 상세는 [퀘스트 레지스터](quest-register.md).
  - `Project.storyFlags?` (`src/project/storyFlagUsage.ts`), `Project.switches`/`variables` (1000개 상한 없음, `sw_1000+` 허용), `Project.meta.terms` (`resolveTerms`, `src/project/terms.ts`), `Project.endings` (`EndingDef.presentation`: `tone`/`credits`≤20,000자/`backgroundResourceId`/`musicResourceId`/`badge`/`finalTitle`/`kicker`, `test/defeatRecovery.test.ts`).
  - `project.factions { defs, relations }` (`src/project/factions.ts`: `player`=0, `enemy`=1 기본 −1, 중복 관계는 `Math.min` 으로 더 적대적 값 접기, `worldEntityId` 출처 추적 `planFactionsFromWorld`).
  - `Project.world` (`ProjectWorld`, `src/project/world/lint.ts`; v3 `villageInfoDocuments` 1회 이관), `Project.worldGraph` (`lintWorldGraph`), `Project.growth` ([growth-trees.md](growth-trees.md)).
- **시스템 그래픽 · 시네마틱 · 게임오버 · HUD · 해상도 · 효과음 자리:**
  - `system.genre` (5종 `src/project/genrePackId.ts`), `system.genreLock` (`allowedFamilies`/`allowedCharsetFamilies`/`allowedFaceFamilies`/`allowedBattleFamilies`, 조수 전용; 역방향 잠금은 `src/project/genreLockMonsterAssets.ts`), `system.battleHitFeel?: "impact"|"light"|"calm"` (`src/project/battleHitFeel.ts`), `system.battleCommandCss?`, `system.newGamePlus?`/`chapter?`, `system.socialLoop?`, `Project.aiAuthoring?` (`test/feature16-ai.test.ts`).
  - `system.opening?: CinematicSequence` & `system.gameOver?: GameOverSettings` (`src/project/cinematicSettings.ts`, `CINEMATIC_SCENE_LIMIT = 100`, `CINEMATIC_DURATION_MAX_MS = 120000`, `test/cinematicSettings.test.ts`) + `system.gameOvers?`/`defaultGameOverId` (`resolveGameOverSettings`, `outcome`, `recovery`, `timing`) + `cinematicDirection.ts` + `cinematicPresentation.ts` ([title-opening-effects.md](title-opening-effects.md)).
  - `system.titleResourceId` / `titleScreen.backgroundResourceId` / `titleGraphic` / `menuVisibility` (`listTitleMenuOptions`), `system.systemResourceId` (9-slice `--runtime-window-skin`, 기본 `public/assets/ui/windowskin-warm.png`), `system.battleSystemResourceId` (80×96 System2 게이지 시트 — 배경/윈도스킨과 혼동 금지).
  - **해상도 & 화면 맞춤 (`src/project/playSurfaceScaleMode.ts`, `src/start/projectStart.ts`):**
    - `system.playResolution` (320–1920 × 240–1080; 생략=320×240, `dual-fullbody-veil` 생략 시 1024×768/줌 3.2, `cinematic-bust-veil` 생략 시 1280×720/줌 3). 장르별 새 프로젝트 기본값(`GENRE_START_VIEW_PROFILES`): `farm-life`/`action-rpg` **640×360** + `smallMapFill: true`, `adventure-jrpg`/`story-cutscene`/빈 프로젝트 **480×270**, `horror-chase` **384×216**, `monster-collect` **480×320**.
    - `system.playSurfaceScale?: "adaptive" | "integer" | "fit"` 및 `system.portraitLayout?: "ds" | "fullbleed"`: 해상도 저장 프로젝트 기본은 **adaptive**(정수 도트 반응형 카메라 `calculateAdaptiveViewport`), 미저장 320×240 은 `fit`, 에메랄드/양쪽 전신은 `integer`. 세로 기본은 `ds`(상단 55% 카메라 + 하단 45% 1배 덱). `test/adaptiveViewport.test.ts`.
  - **필드 HUD & ESC 허브 메뉴:** `system.fieldHud?: FieldHudConfig` (`src/project/fieldHud.ts`, `shapeFieldHud.ts`, 위젯 최대 24개, `font`/`menuStyle`/`petals` 지원). `system.menuLayout?: "hub" | "legacy"` (2026-11-27 기본 `hub`, `src/player/hubMenu.ts`, `src/styles/runtime/hubMenu.css`) 및 `system.menuTheme?: { window?, accent? }`.
  - **에디터 전용 메타 오버라이드:** `Project.monsterMetadata?` (`src/project/monsterMetadata.ts`, `src/assets/monsterResourceCatalog.ts`) 및 `Project.audioDescriptions?` (`src/project/audioDescriptions.ts`, `test/audioDescriptionExport.test.ts`) — 둘 다 필드별 델타 병합을 지원하며 웹 내보내기에서는 제거된다.
  - **효과음 자리 표 (`system.seCues`, `src/project/seCues.ts`, 2026-10-30):** 스토어 효과음 팩의 `meta.oprnSound.slots` 와 동일 ID 표(`SYSTEM_SE_CUES` + 전투 `attack-blunt|pierce|claw`, `magic-*`, 상태 `buff|debuff|poison|sleep|paralyze|reflect|absorb|revive`, 필드 `door`/`chest`/`footstep-*`/`jump`/`land`/`emote-*`/`questComplete` 등; `SE_CUE_ID_PATTERN` 최대 128개, 미지 ID 도 보존). `src/player/battleSeSlots.ts` 가 무기/모션 계열·상태 효과별로 해석하며 가족 물러섬은 `seCueFallbacks`. 회귀: `test/battleSeSlots.test.ts`.

## 맵 지형 · 4층 · 높이(`map.relief`) · 기후/환경 · 공간 설계

- **공식 맵 크기 상한:** 각 축 **1024칸**(`src/project/mapSizeLimits.ts`, 면적 1,048,576칸). 논리 배열 형태는 그대로 유지하며 런타임 표시 객체만 카메라 창으로 제한한다(`test/spatialSchema.test.ts`).
- **MZ식 4층 (`src/project/mapLayers.ts`, 2026-09-24):** `lowerOverlayTiles?`(2층, 빈값 −1), `upperOverlayTiles?`(4층, 빈값 −1), `shadowBits?`(그림자 0..15, 빈값 0). 쓰는 맵에만 생성하고 모두 비면 `compactMapLayers` 로 키를 제거한다. 로드 시 길이 불일치 선택 층은 경고 후 해당 필드만 폐기(`projectLint` 가 오류 보고). 통행은 4→1층(★ 스킵) `cellPassability`.
- **높이 지형 `map.relief` (`src/project/relief/`, [relief-terrain.md](relief-terrain.md)):**
  - `{ width, height, levels: number[], ramps?: number[], wallDecor?: {x,y,row,tile}[], style?: string, falls?: {x,y,w}[] }`(0~14단). `ramps`: 0 없음, 1~4 매끈한 경사로(n/s/e/w), 5~8 계단, 9 다리 판, 10 줄사다리, 11 오르는 덩굴(0~11 정규화). 전부 0이고 다리 9가 없으면 필드를 삭제한다.
  - `collision.ts canMove` 가 `reliefAllowsStep` 을 검사하고, 들린 칸은 `cellLift` 만큼 그려지며 카메라는 `reliefTopOverhangPx` 만큼 북쪽으로 넓어진다. 2026-11-16 부터 동·서 절벽 곡면/모서리 조각 허용(`RELIEF_DEFAULT_RIM.sides` 는 새 조각 적용 전까지 `"none"` 유지).
  - `relief.style: "sheer"`: 단당 앞면 3칸(48px), 0단은 투명 낭떠러지(배경 투과·다리 판 외 진입 불가), 폭포 `falls?`·정령 숲 기물 `beodeul_spirit`(`src/project/defaults/beodeulSpirit.ts`)·배경 견본 3종(`oprn-cloud-sea`, `oprn-far-mountains`, `oprn-far-forest`) 연동. 구조 검사기 `scripts/content/lib/relief-check.mjs`.
- **지형 설계 · 군집 · 기후 · 구름 · 환경 효과:**
  - `map.terrainDesign?` (`lockedCells`, `waterDepth`, `features?`, `gameplay?`) & `project.terrainStamps?` ([terrain-design-suite.md](terrain-design-suite.md)); `map.doodadGroups?` ([terrain-placement-tools.md](terrain-placement-tools.md)).
  - `GameMap.climate?` (`inherit | indoor | fixed`, `src/project/mapClimate.ts` — 실내는 렌더·날씨 소리만 억제하고 전역 날씨 상태는 유지). `GameMap.cloudShadows.amount?` (0~6, 기본 3). `GameMap.atmosphereEffects?` (`src/project/atmosphere.ts`, 30 프리셋·`sound`/`volume`/`tint`).
  - `GameMap.bgs?` (맵 환경음, [asset-store.md](asset-store.md)).
- **공간 설계 · 혼합 구성 · 실내 도면 · 통행 색인:**
  - `RegionDesign.places` 는 `space`/`place` 를 단일 계약으로 참조하며(`test/spatialUnifiedPlaces.test.ts`), 선택적 `composition` (`compileMixedComposition.ts`, 같은 아틀라스·단일 층, `COMPOSITION_KINDS`)과 다층 직접 구성(`compilePlaces`)을 지원한다. 개요 연관 경로는 [spatial-overview-associations.md](spatial-overview-associations.md).
  - 실내 자동 생성은 `GameMap.roomHarnessPlan` + `ConceptPlaceRecord.shape?: "rect"|"l"|"alcove"` (`src/project/interiorRoomFootprint.ts`, [editor-interior-room-harness.md](editor-interior-room-harness.md)). 마을 설계 선택 필드 `villagePresets[].design`, `defaultVillagePresetId`, `maps[].villageDesignSource` (`decorations?` 포함).
  - `src/project/tilePassabilityComponents.ts`: 1×1 게이트(`passIsUnitRect`), `mixTilesetPassage` 로 제자리 통행 수정 반영, `INDEX_SCAN_RATIO = 8`.
  - `worldCanon.laws[kind].present`: `false`(없음)를 압축에서 지우지 않는다.

## 생활 시뮬레이션 · 경제 · 배치 안전성 스키마

- **P0/P1/P2 생활 시스템 (v4 선택 필드, 미사용 시 바이트 불변):**
  - P0: `system.energy`/`shipping`/`bundles`/`worldUnlocks`/`makers`, `craftRecipes[].requiresUnlock`, `itemUpgrades[].capability` (`1..9`, 최대 81칸).
  - P1 (`src/project/p1FoundationRecords.ts`): `system.dailyWeather` (세션은 당일 `{dayKey,kind,intensity}` 만 저장하고 예보는 `src/project/dailyWeather.ts` 가 시드+날짜로 무상태 파생), `database.farmAnimalSpecies`, `system.farmAnimalBuildings`, `project.session.farmAnimals`.
  - P2 (`src/project/p2FoundationRecords.ts`, `spatialPlacements.ts`): `database.fishSpecies`, `system.fishing`/`seasonalForage`/`collections`/`museum`; 일반 건물/실내 장식 `database.farmBuildingTypes[]`/`homeDecorationTypes[]` (최대 256정의·16레벨·1024배치·면적≤128) 및 `PlaySession.farmBuildingPlacements`/`homeDecorationPlacements`.
- **경제 · 인벤토리 · 달력 계약:**
  - `src/project/itemQuantities.ts` (`ITEM_QUANTITY_MAX = 9,999,999`), `src/project/economyValues.ts` (`0..GOLD_MAX`). `craftRecipe`/`applyItemUpgrade` 는 선택 `resultVariableId` 에 1/0 을 기록(`test/lifeEconomyConsumerParity.test.ts`). 상점 판매가는 `resolveShopSellUnitPrice`, 출하는 `resolveSellPrice`.
  - 달력 파서 `isGameTime` 은 프로젝트 없이 최대 99일을 그대로 보존하고 `applySaveSnapshot(project, ...)` 에서 계절 길이로 정규화한다.
- **Save5 생활 소유권 & 인스턴스 연결 축사 (`src/project/animalHousing.ts`, `test/lifeRecoveryPersistence.test.ts`):**
  - 농지 `regrowDaysRemaining`(0 = 수확 준비, 생략 = 초기 성장). 시계 의존 제작 작업은 잘못된 날짜/오버플로 시 거부.
  - `session.lifeRecovery`: 콘텐츠 비호환 소스를 청구(`claims`: 64종/4096건/64KiB/8MiB 상한) 또는 원본 `unresolved` JSON 으로 보존(조용한 삭제 금지).
  - `FarmBuildingTypeRecord.animalHousing` + `housingPlacementId`(레거시 `buildingId` 와 상호 배타): 축소 시 Unicode 코드포인트 오름차순 `instanceId` 로 생존자 유지, 자발적 철거는 환불 없음, 비호환 건물만 누적 `paymentReceipt: { gold, items }` 를 청구로 전환.
- **배치 안전성 & 플레이어 몸 (`spatialOccupancy.ts`, `src/player/lifePlacementScene.ts`):**
  - `canOccupySpatialFootprint` 는 영속 점유 전용(복원 시 라이브 액터 미참조). 라이브 건설·이동·회전·업그레이드는 `SpatialLiveContextReader` 로 전체 몸 충돌·마지막 1칸 출구 봉쇄·렌더된 NPC 몸 겹침(`placementBlockedByRenderedBodies`)을 검사한다.
  - `system.playerFootprint`·`system.playerPassRows` 는 `normalizeSystemRecords` 가 독립 보존한다(`test/playerBodyProjectPersistence.test.ts`).

## 데스크톱 시작 화면 — 프롬프트 홈 · 라이브러리 · 기획

- **홈 = 프롬프트 한 장 (`src/start/firstRun/promptHome.ts`, `src/start/startScreen.ts`, `src/start/launcherShell.ts`):**
  - 데스크톱 시작 화면(`start-screen.html`)은 처음·재방문 모두 프롬프트 한 장(`view=first-run`)으로 시작하며, 게임이 있으면 아래에 「내 게임」 최근 3 + 빈 프로젝트와 「예제 열어 보기」를 둔다. 위 막대 탭(`home`·`games`·`builtin`·`create`·`join`)은 단일 `state.section` 소유로 전환한다(`scripts/qa/start-screen-nav.mjs`).
  - Studio/런타임 분리(2026-11-04): 시작 화면에는 직접 플레이 입구가 없으며 내 게임·예제는 편집기로 열어 테스트 실행한다(`?play=1` 은 QA/캡처 전용). 편집기 「새 프로젝트」 덮는 창도 프롬프트 홈과 같은 표면을 쓴다.
  - `launcherMake.ts` 는 편집기 트리를 정적 import 하지 않으며(90MB 팽창 방지), `.oprn` 열기는 `readOprnGameFile` 동적 로드로 `문서/OPRN Games/<제목>` 폴더를 생성해 연다.
  - 컨셉 피드는 `src/concepts/source.ts`(스토어 중계 3초 시한 → 번들 `src/assets/bundledConcepts.json`)에서 현재 칩셋으로 지을 수 있는 카드만 표시한다(`isBuildableConcept`, [asset-store.md](asset-store.md)).
  - 최근 목록(`electron/main/recent.ts`, `electron/local-store/summary.ts`)은 `query_only` 로 읽어 임시/사라진 폴더를 기본 숨김 처리하고, 표지는 `<userData>/start-covers/` 캐시(`PROJECT_COVER_VERSION = 2`, 15칸 창 480×270, `src/start/startCover.ts` 유휴 굽기)로 관리한다. 기본 게임 썸네일은 `public/assets/start/builtin/`(480×270 무손실 webp).
  - 설정 창(`src/start/settings/settingsDialog.ts`)과 AI 연결 창(`src/start/aiModalStyles.ts` — 편집기에서 import 금지)은 동적 로드한다.
  - 데스크톱 창 제어(`src/start/windowControls.ts`): `fullscreen: true`, `oprn:window.control` IPC 는 `toggle-fullscreen`/`close` 만 허용(브라우저/팀 호스트 미노출).
- **확정된 게임 기획 (`Project.gameDesignBrief`, `src/project/gameDesignBrief.ts`, `src/project/gameInterview.ts`):**
  - 새 프로젝트 인터뷰 메타데이터(`version: 1`, `presetId`, `interview`, `summary`≤4000자, `generationPending`, 선택적 `implementation: { harnessId, contract }`). 상세는 [editor-genre-packs.md](editor-genre-packs.md), [romance-scene](harnesses/romance-scene.md).
  - 플래그십 데모 『폴른 스타』(`src/project/flagship/chronoBell.ts`, `fallenStarStory.ts`, `fallenStarMapPolish.ts`, 480×270·배율 1): 타이틀·오프닝은 64색 도트 원화(`src/assets/fallenStarOpeningBackdrops.ts`) + `fallenStarOpening.ts` 효과.
