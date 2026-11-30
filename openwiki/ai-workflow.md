# AI Workflow

This page describes how an agent should operate on this project using the local wiki.

## Before changing files

- Read `AGENTS.md`.
- Read `openwiki/PROJECT_WIKI.md`.
- Read one or more focused pages based on the requested change.
- Inspect the source files named by those pages.
- Decide which validation command or browser scenario will prove the change.

## While changing files

- Keep edits inside the owning boundary when possible.
- Do not change project schema without checking migrations, serialization, fixtures, and save/load tests.
- **Content authoring (maps, events, demo games, sample adventures):** Canonical project persistence is local SQLite (`project.sqlite` + `assets/`) via Electron IPC or team host HTTP (`openwiki/storage-retirement.md`). Do not ship work that only lives in memory, `blankProject`/`freshProject` temp sessions, or unverified drafts without a successful SQLite save + reload check. See root `AGENTS.md`.
- Do not change runtime behavior only in UI glue if the rule belongs in `src/battle`, `src/player/interpreter`, or project data logic.
- AI assistant conversation history persistence lives in `src/ai/conversationStore.ts`, `project.sqlite` (`ai_conversations`), and browser IndexedDB `oprn-ai-records`; it is separate from project JSON/runtime session state.
- **사람 성향 기억**(`src/ai/preferenceMemory.ts` + `preferenceSignals.ts` + `preferenceDistiller.ts`)은 `localStorage` 가 정본이다(`oprn:ai-preference-memory`, `oprn:ai-preference-signals`). 시스템 프롬프트 주입 지점은 `src/ai/systemPromptEnvelope.ts` 한 곳이다. 상세: [editor-ai-panel.md](editor-ai-panel.md).
- **AI activity logs** (every chat turn, region task, tileset analysis): `src/ai/activityLog.ts`. Always writes a ring buffer to `localStorage` (`oprn:ai-activity-logs`, max 100) and mirrors locally via `src/ai/activityLogEndpoint.ts` (`AI_ACTIVITY_DISK_ENDPOINT` = `/__oprn/ai-activity`, duplicated in `vite.config.ts`) into `output/ai-activity/` (index/activity JSONL). Chat turns write a pending start row, **upsert the same `turnLogId` after every tool_call** (tools + `reason` so far), then write the completed row in `aiTurnRunner` `finally`. 같은 id 의 빈 pending 시작 행은 이미 툴/이유를 담은 행을 덮어쓰지 않는다(`preferRicherActivityRecord`). 모든 모델 툴 호출은 스키마 필수 `reason` 한 줄이 없으면 실행되지 않는다(`src/ai/toolReason.ts`). Console: `window.__oprnAiActivityLog`, `__oprnListAiActivityLogs()`. Do not put API keys or credentials in logs.
- **실패 턴 QA:** `npm run ai:log -- 20 --failed --tools` — 디스크 우선, 실패 턴만 골라 실패 툴콜의 `name`/`summary`/`issues`/`args` 까지 펼친다.
- **Round lakes**: `fill_region` supports `shape: rect|ellipse|circle` (default rect). Circular/round water **must** use `shape=circle` (inscribed disk in `rect`). Helper: `cellsInFillShape` in `constructionTools.ts`.
- **Post-layout validation** (after tiles/props placed, before apply): `src/project/lint/layoutPlacementValidate.ts` — props on water, incomplete vertical trees (260/290), missing trees when instruction asks for trees. Wired in `runRegionTask` (blocks apply) and chat proposal accept (`aiProposalCard`). Not the same as per-tool `projectLint`.
- AI model routing is layered in `src/ai/llmClient.ts`: `model` is the supervisor model for planning, spatial reasoning, build specs, and final review; `liteModel` is the executor model for write-tool loops and repetitive batch helpers. `AssistantSession.sendUserMessage` uses a three-phase state machine when `liteModel` differs from `model`: plan on `model`, switch subsequent write-tool loop calls to `configForLiteModel`, then review on `model`. If review reports `재실행:`, the executor gets one repair pass before a final supervisor review.
- 동기 도구 실행 앞에는 `yieldToUi` 가 브라우저에서 rAF 1틱을 내준다. 라이브 행·고스트가 `tool_started` 를 그릴 틈이다. Node/테스트는 즉시.
- **전송은 `chatCompletion` 하나뿐이다 — 우회 사본을 만들지 말 것:** OAuth/companion 분기, `X-Oprn-Provider`·`Authorization` 조립, 엔드포인트 판정, 180초 타임아웃, 1회 재시도, `reportTransportHealth`/`reportModelDemotion` 은 전부 `src/ai/llmClient.ts` 의 `chatCompletion` 안에 있다. `src/editor/panels/tilesetAiClient.ts` 도 `chatCompletion` 을 부른다. 실패 문구는 `humanizeLlmStatus` 가 만든다. JSON 전용 채널을 위해 `ChatRequest` 에 `response_format?: {type:"json_object"}` 와 `temperature?: number` 를 통과 필드로 둔다.
- **Default model path:** `DEFAULT_MODEL` = `DEFAULT_LITE_MODEL` = `"gemini-4-argon"` (`src/ai/llmClient.ts`, pinned by `test/aiLlmClient.test.ts`; shipping Codex default is GPT-6.2 Sol high, see [editor-ai-panel.md](editor-ai-panel.md)). Dual-model (supervisor plan/review + lite execute) stays opt-in: it engages only when the user sets `model !== liteModel`.
- **Legacy propVocabId/group-id construction paths cleaned:** tests and build-palette prop preset use label `material` only (`꽃`, `침엽수`, …). `BUILD_PALETTE_PRESETS.prop` → `flower-props` (not bag). Remaining `propVocabId` reads in session/summary are dedupe/compat only.
- **Bag materials demoted:** `마을 소품` / `small-props` / harness `…-small-props` are **not valid place_props materials** (`src/project/materialPolicy.ts`). `resolveMaterialByLabel` rejects bag labels/ids; region material hints omit bag groups; build-palette "prop" uses concrete label `"꽃"`. Prefer specific labels (`나무 상자`, `침엽수`, `꽃`, …).
- **Multi-turn WorkPlan harness (v1 session / legacy reference; current default assistant is v2, see [assistant-v2.md](assistant-v2.md)):**
  - **Planner = main LLM** (`ORCHESTRATOR_SYSTEM_PROMPT` + tool-less JSON in `runOrchestratorPlanner`): `direct | resume | new_plan | replan`. Authors layers/items with `instruction`, optional `doneWhen` (acceptance), `successTools`.
  - **Generator = tool loop** (lite when configured): only the *current* work item. Tools always include `get_work_plan`, `set_work_plan`, `complete_work_item`, `skip_work_item`.
  - **Ralph continue** (`shouldRalphContinue` + `formatRalphContinueMessage`): if the model returns no tools while the plan is incomplete, the harness re-injects the current item (up to `MAX_WORK_PLAN_AUTO_STEPS_PER_TURN`, default 256).
  - **볼륨 막대는 플래너가 선언한다:** 플래너 `new_plan/replan` JSON 의 `volume{authoredMaps,multiPageNpcs,shops,quests}` 만 `volume-contract:armed` 로 세우고(`src/ai/volumeContract.ts`), 미달 재주입(`HARNESS CONTINUE`, 턴당 8회)은 코드가 한다. 플래너 `direct` 는 존중된다.
  - **런 계량 (`src/ai/runRecap.ts`):** 사용자 목표가 끝나면 세션이 토큰 델타·경과·과정을 `run-recap` 감사와 활동 로그 `result.recap` 에 남긴다. 채팅에는 `토큰 입력 N · 출력 M · Ss` 한 줄만 (`data-testid=ai-run-recap`).
  - **Harness = code** (`src/ai/workPlan.ts` + `src/ai/volumeContract.ts` + session): validate/store plan, inject current sprint, auto-advance on `successTools` or complete/skip, emit `work_plan` UI events, refuse early exit when volume is unmet.
  - **complete_work_item / auto-advance 가드**: `successTools`가 있으면 그 툴 성공 시에만 complete·`advanceWorkPlanFromTools` 가능. `successTools` 없는 항목은 자동 완료 금지. 실패 단계는 `skip_work_item`.
  - **산출물 게이트(`src/ai/workItemOutcome.ts`)**: 이 항목이 새로 만든 맵(`create_map`/`duplicate_map`/`run_interior_room_pipeline`)이 초기값 그대로(lower 단일 타일 + upper 전부 EMPTY + 이벤트 0)면 자동 완료와 명시 `complete_work_item` 을 둘 다 막는다. 탈출구는 `skip_work_item`. 테스트: `test/workItemOutcome.test.ts`.
  - **완성도 경고 → 자동 완료 차단**: `proposalCompletenessWarnings` 를 자동 완료 게이트(`autoCompleteGate`)가 완료 차단 사유로 쓴다. 명시 `complete_work_item` 은 산출물 게이트만 통과하면 닫을 수 있다.
  - **Placement quantities**: the no-BuildSpec fallback counts explicit placement clauses, not every numeric counter. Quoted output, inventory/use/preservation clauses, and existing-placement observations are not construction requests.
  - **게이트 완화 요약**:
    - **스펙 게이트**: 타일을 덮지 않는 `NON_TILE_SPATIAL_TOOLS`(`place_npc`·`place_battle_blocker`)는 "밑그림 없음"만으로 차단하지 않는다. 이번 항목이 새로 만든 맵은 `seedSpecForFreshItemMap`이 암묵 밑그림을 세운다.
    - **완료 회계**: `completeWorkItemById` 의 `waiveMissingTools` 는 선언한 `successTools` 기록만 비었고 산출물 게이트가 통과하면(검증 툴 누락 없을 때, 1회 거부 뒤) 항목을 닫는다.
    - **툴 인자 스키마**: 배열 자리 단일 객체 정규화(`shouldWrapSingleObjectAsArray`)와 `invalid-args` 복구 안내(`issueFromToolError`)를 전 툴에 적용한다.
    - **타일 어휘**: 그룹 이름·설명도 후보 점수에 포함하며(자동 채택 임계 70 미만), 후보는 `issues[].message` 본문에 적는다. 테스트: `test/tileVocabularyNarratedLabels.test.ts`.
    - **독립 검수**: `parseIndependentReview` 는 산문에 싸인 판정 객체 하나만 읽고, 프로토콜 위반은 `REVIEW_JSON_ONLY_REMINDER` 로 한 번 재요구한다(`test/aiAssistantSession.test.ts`).
  - **수정 요청의 맵 확장 (`resize_map`)**: `validateBuildSpec` 은 기존 맵에서도 확장 전용 `plannedMap`(`pw >= map.width && ph >= map.height`)을 허용하며, 경계 밖 에셋에는 `spec-asset-out-of-map` 과 `growthGuidanceLine` 을 반환한다. `author_village` 기존 맵은 `estimateVillageSize(houseCount)` 까지 키운다(`bounds` 명시 시 고정).
  - **tile_query labels/vocab 타일셋**: `tilesetId` 생략 시 `mapId` 또는 `startMap` (`resolveQueryTilesetId`).
  - **place_npc 상점 병합 / 그래픽 다양성 / 얼굴 동기화**: 근접(맨하탄≤2) 유사 상점 역할은 명시 id 여도 기존 이벤트로 병합. 일반 쿼리는 `pickNpcGraphic` + `usedCharsetGraphicKeysOnMap` 로 시트 슬롯 중복 회피. `changeFace` 는 최종 확정된 charset(`faceGraphicFromEventGraphic`)에서 유도.
  - **material 동의어**: 모호 쿼리(`탁자` 등)만 확장하며 구체 라벨에 부분매칭으로 타일셋 교차 오염하지 않는다.
  - Fallback `buildDefaultWorkPlan` only if planner API/parse fails on a long request.
- Do not treat generated evidence, screenshots, or exported projects as source unless the task explicitly asks for evidence updates.
- Update the matching wiki page when the code change alters future navigation or risk.

### Opt-in NPC reward acceptance & prerequisite proof

- `IntentDeclaration.npcRewards` is declared by `intentDeclarationClient` (`INTENT_SYSTEM_PROMPT`, `parseIntentDeclaration`) only for explicit create/modify requests granting currency (`gold`), items, or collected monsters. `parseNpcRewardRequirements` preserves malformed contracts as `invalidReason` and gets one bounded JSON-shape repair within 20s; failed repairs block before authoring.
- First-class currency `{kind:"gold",count:20}` uses native `changeGold` (never coerces localized item names like `골드`), rejects duplicate gold components, and verifies currency/item/monster deltas together.
- `verifyNpcRewardsPlayable(project, required)` in `src/ai/workItemOutcome.ts` replays `oneTime:true` via two interactions in the same session (first matches delta, repeat changes nothing). Scene tool `expect.goldDelta` / `expect.inventoryDelta` / `expect.ownedMonsterDelta` and `snapshotRewards` verify deltas (`test/ohMyPiGoldRewardWire.bun.test.ts`, `test/npcRewardSession.test.ts`, `test/npcGoldReward.test.ts`).
- `verify_npc_reward({requirementIndex, prelude})` (`CR-NPC-PREREQ-01`) replays a host-owned prerequisite route (`walk`, `move`, `face`, `interact`, `choose`; max 256 actions / 4096 steps / 100000 instructions; bypasses `reason` schema decoration) on a fresh current-project clone through `SceneRewardProof`. Pending choices, unsupported commands (battle/shop/input/calendar), protected transfers, and foreign events fail closed. Tests: `test/npcPrerequisiteSession.test.ts`.

## After changing files

- Run the lightest relevant validation first.
- Run broader checks when the change crosses module boundaries.
- For UI/editor work, drive the editor through a browser or Playwright scenario and save evidence.
- Report what was verified and what remains unverified.

## Tool-calling architecture

LLM tool surface is **v3 construction + builders + `paint_road` + `tile_query` + non-tile domains** (and in assistant v2, scoped v2 verbs + `load_tools`, see [assistant-v2.md](assistant-v2.md) and [editor-ai-tools.md](editor-ai-tools.md)). Construction primitives take **`material` (tile label/description only)** — not `*VocabId` / harness group ids. Discover labels with `tile_query ask:"labels"`. Legacy v1 names stay for `getTool`/tests as `deprecated` engines. UI tool browser lists `activeTools()` only.

## Headless Tool and MCP Access

- Use `node scripts/oprn-tools.mjs --project test/fixtures/projects/battle-v3.json get_project_summary '{}'` to run editor tools outside the browser.
- Use `node scripts/oprn-tools.mjs --list` to inspect the headless tool catalog and each tool's read/write mode.
- Use `node scripts/oprn-mcp-server.mjs --project <project.json|project.oprn> [--audit-log output/tool-audit.jsonl]` for MCP over stdio (legacy `.rpgzzu` packages still open).
- The MCP server uses JSON-RPC 2.0 with `Content-Length` stdio framing and exposes `initialize`, `tools/list`, and `tools/call`.
- The MCP server is read-only for project storage: read tools run normally, write tools only produce dry-run summaries/diffs/issues.
- The CLI saves only when asked: `--write` stores a successful write tool's result back into the `--project` JSON (or `--out <file.json>`); `--new --project <new.json>` creates an empty project exactly as the editor opens it (`createHeadlessBlankProject`). Every saved call keeps the previous file in `<project>.history/` so `revert_last_edit {steps}` and `list_edit_history` work across processes. `--bundle <file>` reuses a prebuilt tool bundle (delete it after editing `src/`).
- Headless runs go through `runToolDefinition` (argument normalization, tree repair, commit gate) and await `tool.prepare` first.
- Do not add store save, project commit, or remote transport imports to `src/headless/`; the CLI writes only the local JSON file it was given. Audit logs may record tool name, args, summary, and ok status, but never project JSON.

## Live editor AI assistant MCP (same UI session)

Use this when an external agent should drive the **in-editor AI chat panel** so a human can watch the stream/proposals on screen.

1. Start bridge MCP: `npm run mcp:assistant` (HTTP `http://127.0.0.1:17831` + MCP stdio).
2. Start the editor: `npm run dev` (DEV auto-connects the bridge; force with `?aiBridge=1`, disable with `?aiBridge=0`, port with `?aiBridgePort=17831`).
3. Ensure the editor's selected AI provider is connected (OAuth or API key).
4. Point the MCP client at `scripts/oprn-assistant-mcp.mjs` (stdio). For AGY: `agy mcp add oprn-assistant node scripts/oprn-assistant-mcp.mjs`.

The stdio bridge accepts both newline-delimited MCP JSON-RPC (AGY 1.1.x) and legacy `Content-Length` framing and replies using the format detected from the first request. After registration, verify `assistant_ping` and `assistant_status`; `agy mcp list` only proves configuration, not a live browser connection.

MCP tools:

- `assistant_ping` — browser hello recently?
- `assistant_send` `{ text, timeoutMs? }` — send through live panel; returns audit + harness when the turn ends
- `assistant_status` / `assistant_audit` / `assistant_harness` / `assistant_abort`

Browser also exposes `window.__oprnAiBridge` for console debugging. Implementation: `src/editor/aiAssistantBridge.ts` + registration in `aiChatPanel.ts`. Bridge binds **localhost only**.

## Refreshing the wiki

Never put credentials in wiki files.

Use `npm run openwiki:verify` to check that required pages and AI entry points are present.
