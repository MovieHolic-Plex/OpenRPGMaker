# 플러그인 시스템 (OPRN Plugin v1 — Phase 1~4)

사용자가 게임 런타임 로직·UI·전투 규칙·에디터 생산성 도구를 **안전하게** 붙이고, 스토어·로컬 파일·AI 조수로 배포/관리할 수 있는 샌드박스 플러그인 아키텍처다.

> **핵심 원칙:** RPG Maker MV/MZ 식 Raw JS 몽키패치는 채택하지 않는다. 모든 플러그인은 단일 `definePlugin(...)` TypeScript 파일로 작성하며, 기존 `src/player/script/` 의 **QuickJS-wasm 격리 런타임** 위에서 선언적 권한·훅·선언형 UI DSL 로만 동작한다.

## 1. 단계별 범위 (Phase 1~4 통합 계약)

| 단계 | 범위 | 핵심 모듈 |
|---|---|---|
| **Phase 1 · 코어 런타임** | `project.plugins[]`, `session.pluginState`, `globalMetaState`, TS5 컴파일러, 독립 QuickJS `PluginHost`, 라이프사이클/전투 훅, `{ kind: "pluginCommand" }` 이벤트 명령 | `src/project/plugins/*`, `src/editor/plugins/compilePlugin.ts`, `src/player/plugins/pluginHost.ts`, `src/player/interpreter/pluginCommand.ts` |
| **Phase 2 · 선언형 UI DSL** | 순수 JSON 위젯 트리(`UiNode`), HUD 6슬롯·오버레이·모달·QTE·메뉴 탭(`menu.tab`), 호스트 전용 안전 렌더러(DOM/HTML 주입 0) | `src/project/plugins/uiDsl.ts`, `src/player/plugins/uiRenderer.ts`, `src/player/PlayScene.ts`, `src/player/playerStatusMenu.ts` |
| **Phase 3 · 스토어 배포** | `oprn-store-pack/1` 의 `kind: "plugin"` 및 `content.plugins[]`, TS 소스만 수송(설치 시 호스트 재컴파일), 권한 상승 diff 검사, `storeUndo` 원클릭 제거 | `src/assetStore/format.ts`, `src/assetStore/pack.ts`, `src/editor/assetStore/storeUndo.ts`, `src/editor/assetStore/storeUpload.ts` |
| **Phase 4 · 에디터 확장** | 3개 고정 슬롯(`editor.actions`, `editor.tabs`, `editor.lint` + `editor.aiTools`), `project.pluginData[id]`, 단일 `Ctrl+Z` 트랜잭션 커밋, 호스트 파일 피커, AI 조수 도구 | `src/editor/plugins/editorPluginHost.ts`, `src/editor/panels/databasePluginsView.ts`, `src/editor/tools/pluginTools.ts` |

**의도적 v1 제외 경계:** 자유 HTML/CSS/DOM 주입, Phaser `EditScene` 캔버스 직접 훅, Node/Electron FS·네트워크 직접 접근.

## 2. 데이터 스키마

### 2.1 프로젝트 정본 (`Project`, `src/project/types/project.ts`)

```ts
plugins?: ProjectPlugin[];          // 설치된 플러그인 목록 (실행 순서 = order 오름차순)
pluginData?: PluginDataMap;         // Phase 4 에디터 탭/액션이 저장하는 플러그인별 JSON 데이터
```

- `ProjectPlugin`: `{ id, enabled, order, source, compiled, sourceHash, apiVersion, manifest, params, origin? }`
- optional 필드이므로 기존 프로젝트 마이그레이션이 필요 없다.
- `prepareWebExport` 는 `enabled` 플러그인의 `compiled`·`manifest`·`params` 와 `pluginData`(런타임 읽기용)·동봉 에셋을 자기완결 번들에 포함한다.

### 2.2 런타임 세션 및 메타 저장

- **세이브 슬롯 상태 (`PlaySession.pluginState`):** `Record<pluginId, Record<string, JsonValue>>` — 일반 세이브/불러오기/오토세이브와 함께 직렬화된다. 사용자 스위치/변수와 충돌하지 않는다.
- **전역 메타 상태 (`globalMetaState`):** `src/player/saveSlots.ts` 가 게임별 독립 키(`oprn:plugin-meta:<scope>`)에 저장한다. 뉴게임+·업적·스피드런 최고 기록처럼 세이브 슬롯 바깥에 남아야 하는 상태 전용이다.

### 2.3 이벤트 명령 (`pluginCommand`)

```ts
{ kind: "pluginCommand"; pluginId: string; command: string; args?: Record<string, unknown> }
```

- 이벤트 편집기 피커·명령 목록 요약·입력 폼(매니페스트의 `args` 스키마로 자동 생성)·AI 도구에서 일급 명령으로 동작한다.
- 런타임 인터프리터(`src/player/interpreter/pluginCommand.ts`)는 동기 실행 및 `await game.*` 명령 계획을 모두 지원한다. 대상 플러그인이 없거나 비활성화되면 게임을 멈추지 않고 로그만 남긴 뒤 다음 명령으로 진행한다.

## 3. 단일 매니페스트 (`definePlugin`)

```ts
export default definePlugin({
  id: "stamina-dash",
  name: "대시 & 스태미나",
  version: "1.2.0",
  description: "달리기 스태미나 소모·탈진 감속·상단 게이지 HUD",
  permissions: ["runtime:state", "runtime:hud"],
  params: {
    maxStamina: { type: "number", label: "최대 스태미나", default: 100, min: 10, max: 999 },
    disableSwitch: { type: "switch", label: "실내 금지 스위치" },
  },
  commands: {
    refill: {
      label: "스태미나 회복",
      args: { amount: { type: "number", label: "회복량", default: 50 } },
      run(ctx, { amount }) {
        const cur = Number(ctx.state.get("cur") ?? ctx.params.maxStamina);
        ctx.state.set("cur", Math.min(Number(ctx.params.maxStamina), cur + Number(amount)));
      },
    },
  },
  hooks: {
    onStep(ctx) { /* ... */ },
    onMoveSpeed(ctx, { speed }) { return speed; },
    onHud(ctx) {
      return { slot: "hud.topLeft", node: { kind: "bar", label: "SP", value: 80, max: 100 } };
    },
  },
  editor: {
    actions: { /* Phase 4: 단일 Ctrl+Z 트랜잭션 */ },
    tabs: [ /* Phase 4: DB 커스텀 탭 (UiNode 반환) */ ],
    lint(ctx) { return []; },
    aiTools: [ /* Phase 4: AI 조수에 안전 노출 */ ],
  },
});
```

### 지원 훅 목록

| 영역 | 훅 이름 | 용도 |
|---|---|---|
| 세션 | `onNewGame`, `onLoad`, `onBeforeSave`, `onEnding` | 초기 상태, 마이그레이션, 회차 계승 |
| 필드 | `onMapEnter`, `onMapLeave`, `onStep`, `onTick`(≤10Hz), `onMoveSpeed`, `onActionInput` | 스태미나, 안개 탐험, 감속, QTE 입력 |
| 상태·경제 | `onSwitchChange`, `onItemChange`, `onShopPrice` | 스플릿 트리거, 무게 제한, 상점 할인 유물 |
| 전투 | `onBattleStart`, `onTurnStart`, `onModifyDamage`, `onBattleEnd` | 덱빌딩, 타이밍 공격, 유물 데미지 보정, `ctx.battle` 선언형 전투 브릿지 |
| 선언형 UI | `onHud`, `onUiAction`, `menuTabs[].render` / `menuTabs[].onAction` | HUD 게이지·배지·모달·커스텀 메뉴 탭 상호작용 |

### 런타임 선언형 브릿지 (`ctx.battle` / `ctx.field`)

- **전투 브릿지 (`ctx.battle`, 권한 `"runtime:battle"`):** `consumeMp(side, id, amount)` / `changeMp(side, id, delta)`, `applyState(side, id, stateId)` / `removeState(side, id, stateId)`, `log(message)`, `playFx(animationId, targetSide, targetId)` 를 선언형 큐(호출당 최대 64개)에 적재하고 호스트(`BattleRuntime.pluginBridge`)가 검증 후 실행한다. 읽기 전용 스냅샷 `getBattler(side, id)` / `listBattlers(side?)` 도 제공한다.
- **필드 연출 브릿지 (`ctx.field`, 권한 `"runtime:state"`):** `playFx(animationId, x, y)`, `setOverlayTile(x, y, tileId, layer?)` (저작 원본 맵을 건드리지 않고 현재 맵의 `session.mapOverrides` `lower2`/`upper2` 범위 내 표시만 변경), `setWeather(weather, intensity?, transitionMs?)` 를 선언형 큐(호출당 최대 128개)에 적재하고 `PlayScene` 호스트가 실행한다.

## 4. 5중 보안 아키텍처 (Defense-in-Depth)

1. **L1 · 공급망 무결성:** 스토어(`oprn-store-pack/1`)와 `.opk` 가져오기 모두 **TS `source` 만 신뢰**하고 호스트가 직접 TypeScript 5 로 재컴파일한다. 업데이트 시 `diffPluginPermissions` 로 새 권한이 추가되면 자동 적용을 멈추고 재승인을 요구한다.
2. **L2 · 독립 QuickJS-wasm VM 격리:** 플러그인마다 별도 `QuickJSRuntime` 을 생성한다. Electron(`electron/main/protocols.ts`)과 스토어 게임의 CSP(`script-src ... 'wasm-unsafe-eval'`, JS `eval` 차단)를 그대로 유지한다. DOM·`window.oprn`·`fetch`·`WebSocket`·`localStorage` 는 일체 주입하지 않는다.
3. **L3 · 하드 쿼터 & Circuit Breaker:**
   - VM 힙 `8 MB`(에디터 액션 `16 MB`), 스택 `512 KB`
   - CPU 시간 컷: 필드 훅 `16 ms`, 전투 훅 `100 ms`, 이벤트 명령 `500 ms`, 에디터 액션 `2000 ms`
   - `onTick` 최대 `10 Hz`, `pluginState` `256 KB`/플러그인, `globalMetaState` `64 KB`/플러그인, `pluginData` `2 MB`/플러그인
   - JSON 최대 깊이 `16`, `__proto__`·`constructor`·`prototype` 키 거부
   - **Circuit Breaker:** 연속 3회 오류 또는 타임아웃 시 해당 플러그인을 세션 동안 자동 격리·비활성화하고 경고 토스트를 띄운다.
4. **L4 · 선언형 UI & 트랜잭션 커밋:**
   - `sanitizeUiNode` 가 화이트리스트 위젯만 통과시키고, 호스트 렌더러(`src/player/plugins/uiRenderer.ts`)는 `textContent` 만 사용한다(`innerHTML` 0). 외부 URL 이미지는 차단하고 프로젝트 내부 `resourceId` 만 허용한다. 모달·탭 상단에는 「플러그인 UI」 배지를 고정 표시한다.
   - Phase 4 `editor.actions`·`editor.aiTools` 는 프로젝트 사본에만 기록한 뒤 검증 통과 시 `store.update` 1회로 커밋하므로 `Ctrl+Z` 한 번으로 완전 복구된다. 파일 입출력은 사용자 클릭 기반 호스트 파일 피커(`editor:filePicker`, 5 MB 상한, 경로 문자열 미노출)만 허용한다.
5. **L5 · AI 조수 프롬프트 인젝션 방어:**
   - 플러그인 설명(≤160자)·명령 라벨(≤40자)·파라미터 라벨(≤40자)은 `formatUntrustedPluginPromptBlock` 으로 `<untrusted_plugin_metadata>` 경계 안에 격리해 전달한다.
   - AI 조수가 작성하거나 설치한 플러그인도 동일한 컴파일·권한·샌드박스 관문을 거친다.

## 5. 파일 지도

| 영역 | 파일 |
|---|---|
| 코어 타입·한도 | `src/project/plugins/types.ts` |
| 선언형 UI DSL & 정화 | `src/project/plugins/uiDsl.ts` |
| 검증·정규화·권한 diff·AI 격리 | `src/project/plugins/validate.ts` |
| `.d.ts` 생성기 | `src/project/plugins/dts.ts` |
| 기본 스타터 템플릿 10종 | `src/project/plugins/starterTemplates.ts` |
| TS5 컴파일러 & 정적 보안 검사 | `src/editor/plugins/compilePlugin.ts` |
| Phase 4 에디터 호스트 (단일 Undo) | `src/editor/plugins/editorPluginHost.ts` |
| 런타임 QuickJS `PluginHost` | `src/player/plugins/pluginHost.ts` |
| 공용 선언형 UI 렌더러 & 게임 테마 | `src/player/plugins/uiRenderer.ts`, `src/player/plugins/gameUiTheme.ts` |
| ESC 허브·레거시 메뉴 탭 통합 | `src/player/hubMenu.ts`, `src/player/playerStatusMenu.ts`, `src/player/playerStatusMenuController.ts` |
| 이벤트 명령 실행기 | `src/player/interpreter/pluginCommand.ts` |
| 플러그인 매니저 & 커스텀 DB 탭 | `src/editor/panels/databasePluginsView.ts` |
| 이벤트 명령 편집 폼 | `src/editor/panels/eventEditor/commandBodyPlugin.ts` |
| AI 조수 플러그인 도구 | `src/editor/tools/pluginTools.ts` |
| 스토어 팩 계약 (`kind: "plugin"`) | `src/assetStore/format.ts`, `src/assetStore/pack.ts` |
| 테스트 | `test/pluginSystem.test.ts` |
