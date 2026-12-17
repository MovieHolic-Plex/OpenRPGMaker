import { recordEncounteredMonsters, monsterDexSpeciesIds } from "@/project/monsterJournal";
import { applyBattleDefeat } from "@/player/playSceneDefeat";
import { appendBattleReport } from "@/project/battleReports";
import { recordBestiaryBattle } from "@/project/bestiary";
import type { BattleResult, BattleRuntime } from "@/battle/runtime";
import { BattleAdmissionError } from "@/project/battleAdmission";
import { createBattleRuntime } from "@/battle/runtime";
import { getSessionPluginHost } from "@/player/plugins/pluginHost";
import { getPlayerPreferences } from "@/player/playerPreferences";
import type { StepResult } from "@/player/interpreter";
import { exitBattleAudio, enterBattleAudio } from "@/player/battleAudio";
import type { BattleAudioSession } from "@/player/battleAudio";
import { stopAudioChannel } from "@/player/audio";
import { playAudioCommand, stopAudioCommand } from "@/player/audio";
import { mountBattleScene, type BattleDomController } from "@/player/battleDom";
import { preloadBattleJuiceSamples } from "@/player/battleJuice";
import { warmBattleStyles } from "@/player/battleStyleWarmup";
import { createSkinBattleTransition, terminalDefeatCoverHoldMs, type BattleTransition } from "@/player/battleTransition";
import { resolveGameOverSettings } from "@/project/cinematicSettings";
import { computeOnFieldAnchors, hideOnFieldSprites, instantBattleTransition, isLiveOnFieldCanvas, type OnFieldScene } from "@/player/battleOnField";
import { isPassable } from "@/project/collision";
import { normalizeCharacterFootprint } from "@/project/footprint";
import { mapTileSize } from "@/project/tileGeometry";
import { resolveSkinId, getBattleSkin } from "@/battle/skins/registry";
import { applyBattleRewardsToSession } from "@/player/battleRewardsToSession";
import { requestAutosaveWhenIdle } from "@/player/autosave";
import { applyBattleTimerWrites } from "@/player/playSceneTimers";
import { dialogueHost, dialogueUi } from "@/player/playSceneDom";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { store } from "@/project/store";
import { battleStepCanLose } from "@/player/battleDuel";
import { markBattleEntry } from "@/app/perfMetrics";
import { BATTLE_READY_TIMEOUT_MS, BATTLE_SCENERY_GRACE_MS, deferUntilBattleReady } from "@/player/battleReadiness";
import { clearAudioState, DEFAULT_MESSAGE_WINDOW_SETTINGS, nextSessionRandom, setAudioState } from "@/project/session";
import type { MessageWindowSettings } from "@/project/types";
import type { MonsterInstance, PlaySession } from "@/project/session";
import type { Project } from "@/project/types";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { emeraldBattleTerrain } from "@/battle/emeraldBattleTerrain";
import { isFieldBattleBackdrop } from "@/battle/battleBackdrop";
import { monsterSkillIds, previewMonsterEvolution, replacePendingMonsterSkill } from "@/project/monsterCollection";
import { playEmeraldEvolutions } from "@/player/emeraldEvolutionScene";
import { playEmeraldMoveLearns, type EmeraldMoveLearnDecision } from "@/player/emeraldMoveLearnScene";
import { playMonsterSfx } from "@/player/monsterSfx";
import { playProjectSeCue } from "@/player/seCuePlayback";


/**
 * 전투 중 이벤트 대사·선택지 창 자리. 아래 창은 전투의 파티 상태 창(아래 띠)을 그대로 덮어 둘 다 읽을 수 없었다
 * (폴른 스타 2막 첫 플레이 B6 2026-10-31) — 저작 자리가 아래면 위로 올리고, 필드 주인공 기준 가림 피하기는 끈다(전투 화면에는 필드 주인공이 없다).
 * 가운데·위로 못박은 창은 그대로 둔다. 흉상·전신 초상 대사는 dialogue.ts 규칙대로 아래에 남는다.
 */
function battleMessageSettings(settings: MessageWindowSettings | undefined): MessageWindowSettings {
  const base = settings ?? DEFAULT_MESSAGE_WINDOW_SETTINGS;
  return { ...base, position: base.position === "bottom" ? "top" : base.position, preventObscuringPlayer: false };
}

export type ResolvedMonsterBattleParty = {
  readonly requested: boolean;
  readonly monsterPartyMode: boolean;
  readonly partyMonsters: readonly MonsterInstance[];
};

/** One compatibility gate and one concrete party for every battle bridge consumer. */
export function resolveMonsterBattleParty(project: Project, session: PlaySession): ResolvedMonsterBattleParty {
  const requested = project.system.battleParty === "monsters" || project.system.monsterBattleParty === true;
  const partyMonsters = requested
    ? session.monsterParty.flatMap((instanceId) => {
        const instance = session.monsterInstances[instanceId];
        return instance ? [instance] : [];
      })
    : [];
  return { requested, monsterPartyMode: partyMonsters.length > 0, partyMonsters };
}

export function showBattleScene(scene: PlaySceneContext, troopId: string): void {
  scene.showRuntimeOverlay("battle-scene", troopId || "battle");
}

const FIELD_SNAPSHOT_TIMEOUT_MS = 1500;

/**
 * 필드 캔버스의 다음 프레임을 dataURL 로 찍는다. WebGL 은 프레임이 끝나면 버퍼가 비므로(preserveDrawingBuffer 없음)
 * 캔버스를 직접 읽지 않고 Phaser renderer.snapshot 을 쓴다. 실패하거나 제한 시간 안에 오지 않으면 undefined(트룹 배경으로 폴백).
 * 제한은 1.5초 — 250ms 였을 때 부하가 걸린 기계에서 같은 전투가 한 번은 필드, 한 번은 트룹 들판 배경으로 갈렸다(마왕 편의점 실플레이 2026-10-29).
 * 스냅숏은 보통 한두 프레임이면 오므로 평소 진입은 늦어지지 않는다.
 */
function captureFieldSnapshot(game: unknown): Promise<string | undefined> {
  const renderer = game && typeof game === "object" ? Reflect.get(game, "renderer") : undefined;
  const snapshot = renderer && typeof renderer === "object" ? Reflect.get(renderer, "snapshot") : undefined;
  if (typeof snapshot !== "function") return Promise.resolve(undefined);
  return new Promise((resolve) => {
    const timer = window.setTimeout(() => resolve(undefined), FIELD_SNAPSHOT_TIMEOUT_MS);
    try {
      snapshot.call(renderer, (image: unknown) => {
        window.clearTimeout(timer);
        resolve(image instanceof HTMLImageElement && image.src ? image.src : undefined);
      }, "image/jpeg", 0.85);
    } catch {
      window.clearTimeout(timer);
      resolve(undefined);
    }
  });
}

type BattleHostScene = Pick<PlaySceneContext, "session" | "tileY" | "battleAbortController" | "showGameOverScreen">
  & Parameters<typeof dialogueHost>[0]
  & Partial<Pick<PlaySceneContext, "events" | "runtimeTimers">>
  & { readonly map: Pick<PlaySceneContext["map"], "height" | "tileSize"> };

export async function playBattle(
  scene: BattleHostScene,
  step: Extract<StepResult, { kind: "battleProcessing" }>,
  startedAt: number,
  isCurrent: () => boolean = () => true
): Promise<BattleResult | null> {
  const signal = scene.battleAbortController?.signal;
  if (signal?.aborted || !isCurrent()) return Promise.resolve(null);
  const host = dialogueHost(scene);
  if (!host) return Promise.reject(new Error("Battle dialogue host missing"));
  const session = scene.session, map = scene.map;
  let settled = false, shutdown = false;
  const owns = (): boolean => !shutdown && !signal?.aborted && scene.session === session && scene.map === map && isCurrent();
  const current = (): boolean => !settled && owns();
  const project = store.getCurrent();
  // canonical/legacy 선택자를 한 번만 해석하고 같은 파티를 모든 전투 소비자에게 넘긴다.
  const { requested: usePartyMonsters, partyMonsters, monsterPartyMode } = resolveMonsterBattleParty(project, scene.session);
  // Missing starters are an admission failure, never a forced defeat or invented escape.
  if (usePartyMonsters && !monsterPartyMode) {
    throw new BattleAdmissionError("BATTLE_MONSTER_PARTY_EMPTY", "전투를 시작할 수 없습니다. 파티에 몬스터가 없습니다. 스타터를 받거나 보관함에서 몬스터를 파티에 넣은 뒤 다시 시도하세요.");
  }
  const savedAudio: BattleAudioSession = { fieldBgmResourceId: session.audio.bgm?.resourceId };
  let initializedRuntime: BattleRuntime | undefined;
  try {
    // 진입 헬퍼가 돌려주는 **완전한** 필드 트랙(저작 볼륨 포함)을 쓴다. resourceId 만 들고
    // 있으면 복귀 시 exitBattleAudio 의 폴백이 gain 을 안 실어, 저작 volume 0(음소거)·저음량이
    // 전투를 한 번 거치는 사이에 기본 믹서 볼륨으로 돌아온다(2026-09-15 실측).
    Object.assign(savedAudio, enterBattleAudio(project, session));
    const runtime = createBattleRuntime({
      project,
      troopId: step.troopId,
      canEscape: step.canEscape && scene.session.m2Runtime?.access?.escape !== false,
      canLose: battleStepCanLose(project, step, scene.session),
      battleFlow: step.battleFlow,
      atbMode: getPlayerPreferences().atbMode,
      formation: step.formation,
      party: {
        levels: scene.session.actorLevels,
        experience: scene.session.actorExperience,
        names: scene.session.actorNames,
        faceResourceIds: scene.session.actorFaceResourceIds,
        vitals: scene.session.actorVitals,
        paramBonuses: scene.session.actorParamBonuses,
        equipment: scene.session.actorEquipment,
        skillIds: scene.session.actorSkillIds,
        forgottenSkillIds: scene.session.actorForgottenSkillIds,
        skillPp: scene.session.actorSkillPp,
        classOverrides: scene.session.classOverrides,
        growthProgress: scene.session.growthProgress,
        promotionLineage: scene.session.promotionLineage,
        rows: scene.session.actorRows,
        stateIds: scene.session.actorStateIds,
        partyActorIds: scene.session.partyActorIds,
        monsterParty: monsterPartyMode ? partyMonsters : undefined,
        battleCommands: scene.session.actorBattleCommands,
      },
      // battleProcessing 스텝을 만든 맵 이벤트. 트룹 배틀 이벤트의 selfSwitch 소유 이벤트가 된다.
      // 랜덤 인카운터/필드 스폰(playSceneMovement/playSceneFieldSpawns) 스텝에는 없어 undefined 유지.
      ownerEventId: step.ownerEventId,
      ...(step.enemyLevel !== undefined ? { enemyLevel: step.enemyLevel } : {}),
      sessionState: {
        messageWindowSettings: session.messageWindowSettings,
        switches: scene.session.switches,
        variables: scene.session.variables,
        inventory: scene.session.inventory,
        selfSwitches: scene.session.selfSwitches,
        battleResult: scene.session.battleResult,
        roguelikeRun: scene.session.roguelikeRun,
        itemUseCharges: scene.session.itemUseCharges,
        gold: scene.session.gold,
        monsterInstances: scene.session.monsterInstances,
        monsterParty: scene.session.monsterParty,
        monsterBox: scene.session.monsterBox,
        partyActorIds: scene.session.partyActorIds,
        actorSkillIds: scene.session.actorSkillIds,
        actorExperience: scene.session.actorExperience,
        actorTechPoints: scene.session.actorTechPoints,
        actorApProgress: scene.session.actorApProgress,
        learnedViaAp: scene.session.learnedViaAp,
        actorRageEnemyIds: scene.session.actorRageEnemyIds,
        // 약점 발견은 전투가 이 객체에 바로 적는다 — 져도·도망쳐도 알아낸 것은 남는다.
        knownWeaknesses: (scene.session.knownWeaknesses ??= {}),
        actorLevels: scene.session.actorLevels,
        actorBattleCommands: scene.session.actorBattleCommands,
        difficultyId: scene.session.difficultyId,
        actorSkillLoadouts: scene.session.actorSkillLoadouts,
        // Step 3d: 전투 이벤트 changeEquipment/promoteActor 의 기준 상태(오버레이 시드).
        actorEquipment: scene.session.actorEquipment,
        classOverrides: scene.session.classOverrides,
        growthProgress: scene.session.growthProgress,
        promotionLineage: scene.session.promotionLineage,
        timers: scene.session.timers,
        gameTime: scene.session.gameTime,
        npcActivities: scene.session.npcActivities,
        friendship: scene.session.friendship,
        relationships: scene.session.relationships,
        // insideLocation 조건의 판정 기준 — 전투 개시 시점의 필드 위치.
        currentMapId: scene.session.currentMapId,
        x: scene.session.x,
        y: scene.session.y,
        // 행동·시선·엔딩 조건(actorState·facing·eventSeesPlayer·hiding·stringVariable·clearCount …)이 읽는 칸.
        // BATTLE_CONDITION_SESSION_STATE_FIELDS 에 있는데 다리에서 빠져 전투 이벤트 조건이 늘 기본값(거짓)으로 판정됐다.
        actorVitals: scene.session.actorVitals,
        actorStateIds: scene.session.actorStateIds,
        playerFacing: scene.session.playerFacing,
        eventLocations: scene.session.eventLocations,
        horror: scene.session.horror,
        flags: scene.session.flags,
        stringVariables: scene.session.stringVariables,
        clearHistory: scene.session.clearHistory,
      },
      partyMonsters: monsterPartyMode ? partyMonsters : undefined,
      // Terrain at the player's tile feeds battle backdrop when troop has no preview.
      captureLocation: { mapId: scene.session.currentMapId, x: scene.session.x, y: scene.session.y },
      rng: () => current() ? nextSessionRandom(session, "battle") : 0.5,
      // 필드 인터프리터(playSceneInterpreter 의 playAudio/stopAudio)와 같은 규칙: 저작한 채널·볼륨·페이드를
      // 그대로 싣고 그 채널의 상태만 바꾼다. 채널을 고른 정지는 그 채널만 멈춘다(#2586).
      playAudio: (resourceId, loop, command) => {
        if (!current()) return;
        const step = command ?? { resourceId, loop };
        setAudioState(session, step);
        playAudioCommand(step, project);
      },
      stopAudio: (channel) => {
        if (!current()) return;
        clearAudioState(session, channel);
        if (channel === undefined) stopAudioCommand();
        else stopAudioChannel(channel);
      },
      pluginHooks: (() => {
        const pluginHost = getSessionPluginHost(session);
        if (!pluginHost) return undefined;
        return {
          onBattleStart: (troopId, bs, bridge) =>
            pluginHost.withBattleStateOverride(bs, () =>
              pluginHost.withBattleBridge(bridge, () => pluginHost.dispatchHook("onBattleStart", { troopId }, 100))),
          onTurnStart: (turn, troopId, bs, bridge) =>
            pluginHost.withBattleStateOverride(bs, () =>
              pluginHost.withBattleBridge(bridge, () => pluginHost.dispatchHook("onTurnStart", { turn, troopId }, 100))),
          onModifyDamage: (ctx, bridge) =>
            pluginHost.withBattleBridge(bridge, () => pluginHost.modifyDamage(ctx)),
          onBattleEnd: (res, troopId) => pluginHost.dispatchHook("onBattleEnd", { result: res, troopId }, 100),
        };
      })(),
    });
    initializedRuntime = runtime;
    const activeBattlePluginHost = getSessionPluginHost(session);
    activeBattlePluginHost?.setBattleBridge(runtime.pluginBridge);
    return await new Promise<BattleResult | null>((resolve, reject) => {
      let battleScene: BattleDomController | undefined;
      let exitTransition: BattleTransition | undefined;
      let exiting = false;
      let closingDom = false;
      const entrySkin = getBattleSkin(resolveSkinId(project.system.battleUiStyle));
      // 필드 캔버스: 진입 때 빨려 들어가고 복귀 때 내려앉는다(battleTransition.setFieldMotion).
      const gameCanvas: unknown = Reflect.get(scene.game, "canvas");
      const fieldCanvas = gameCanvas instanceof HTMLElement ? gameCanvas : undefined;
      // 필드 배경(system.battleBackdrop === "field"): 지금 보이는 필드(주인공 주변)를 전투 배경으로 찍고 제자리 페이드로 들어간다.
      // 필드 위 전투(system.battlePresentation === "onField", battleOnField.ts): 전환 없이 배틀러가 필드 스프라이트 자리에 서며,
      // 라이브 Phaser 캔버스가 host 안에 살아 있으면 정지 스냅샷 없이 살아있는 맵(용암·물결·횃불·날씨)을 그대로 비춘다.
      const currentGameMap = project.maps[scene.session.currentMapId];
      const ownerFootprintHeight = step.ownerEventId && currentGameMap
        ? normalizeCharacterFootprint(currentGameMap.events.find((ev) => ev.id === step.ownerEventId)?.pages?.[0]?.footprint).height
        : undefined;
      const onFieldAnchors = project.system.battlePresentation === "onField"
        ? computeOnFieldAnchors(scene as unknown as OnFieldScene, fieldCanvas, step.ownerEventId, mapTileSize(scene.map), {
            originTile: { x: scene.session.x, y: scene.session.y },
            canStandTile: currentGameMap ? (tx, ty) => isPassable(project, currentGameMap, tx, ty) : undefined,
            enemyFootprintHeight: ownerFootprintHeight && ownerFootprintHeight > 1 ? ownerFootprintHeight : undefined,
          })
        : undefined;
      const liveOnField = Boolean(onFieldAnchors && isLiveOnFieldCanvas(host, fieldCanvas));
      // 필드 배경 스냅샷에도 주인공·동료·시비 건 적이 찍히면 같은 캐릭터가 배틀러와 두 번 보인다(CT 감사 캡처) — 둘 다 숨긴 뒤 찍는다.
      // 라이브 온필드에서도 살아있는 캔버스의 원본 스프라이트가 겹치지 않도록 동일하게 투명화하고 전투 종료 시 복원한다.
      const fieldBackdrop = project.system.battleBackdrop === "field" || onFieldAnchors !== undefined || isFieldBattleBackdrop(runtime.snapshot().backdropResourceId);
      const restoreOnFieldSprites = fieldBackdrop ? hideOnFieldSprites(scene as unknown as OnFieldScene, step.ownerEventId) : () => {};
      const fieldSnapshot = fieldBackdrop && !liveOnField ? captureFieldSnapshot(scene.game) : Promise.resolve(undefined);
      const newTransition = (): BattleTransition => onFieldAnchors
        ? instantBattleTransition()
        : createSkinBattleTransition(host, entrySkin.transition, undefined, fieldCanvas, fieldBackdrop);
      const entryTransition = newTransition();
      // 몬스터 장르: 야생 조우 전환음(소리 세트가 없는 장르는 예전처럼 무음).
      // 저작한 「전투 시작」 자리가 있으면 그 소리 하나(몬스터 장르 전환음 대신).
      if (playProjectSeCue("battleStart", project)) {
        // 저작 소리가 이긴다.
      } else if (playMonsterSfx(project, "encounter")) {
        // 전환음(약 0.9초)이 끝난 뒤 전투 시작 짧은 팡파레.
        window.setTimeout(() => { playMonsterSfx(project, "battle-start"); }, 950);
      }
      // 전투 DOM 의 첫 스타일·레이아웃(수백 줄 CSS 를 처음 매칭)과 SE 디코드 요청을 진입 커버(번쩍임) 동안 치른다.
      // 마운트에서 치르면 커버가 걷히는 순간 한 프레임이 30~50ms 멈춘다(SwiftShader 실측, 준비 뒤 9ms).
      deferUntilBattleReady(preloadBattleJuiceSamples);
      warmBattleStyles(host, runtime.snapshot());
      // 겹 배경 네 장도 커버 동안 읽는다. 안 그러면 첫 1~2초 단일 배경이 보이다 바뀐다(「전투 도중 배경이 바뀐다」).
      let sceneryReady: Promise<unknown> = Promise.resolve();
      if (entrySkin.scenery === "layered") {
        const backdropResourceId = runtime.snapshot().backdropResourceId;
        sceneryReady = import("@/player/battleScenery").then(({ preloadBattleScenery }) => preloadBattleScenery(project, backdropResourceId)).catch(() => undefined);
      }
      const cleanup = (): void => {
        activeBattlePluginHost?.setBattleBridge(undefined);
        signal?.removeEventListener("abort", abort);
        scene.events?.off("shutdown", onShutdown);
        scene.events?.off("destroy", onShutdown);
        scene.events?.off("update", checkOwner);
        runtime.cancel();
        entryTransition.destroy();
        exitTransition?.destroy();
        battleScene?.destroy();
        battleScene = undefined;
        restoreOnFieldSprites();
      };
      const onShutdown = (): void => { shutdown = true; abort(); };
      const checkOwner = (): void => { if (!current()) abort(); };
      const abort = (): void => {
        if (settled) return;
        settled = true;
        cleanup();
        // A session load/shutdown owns its new audio. Only a live host removal
        // without session cancellation restores this battle's field audio.
        if (owns()) exitBattleAudio(project, session, savedAudio);
        resolve(null);
      };
      const fail = (error: unknown): void => {
        if (settled) return;
        settled = true;
        cleanup();
        reject(error);
      };
      signal?.addEventListener("abort", abort, { once: true });
      scene.events?.once("shutdown", onShutdown);
      scene.events?.once("destroy", onShutdown);
      scene.events?.on("update", checkOwner);
      let entryStartedAt = 0;
      void fieldSnapshot.then(async (fieldBackdropUrl) => {
        entryStartedAt = performance.now();
        await entryTransition.cover();
        return fieldBackdropUrl;
      }).then(async (fieldBackdropUrl) => {
        if (!current()) { abort(); return; }
        battleScene = mountBattleScene({
          host, runtime,
          deferFocus: true,
          introElapsedMs: () => entryStartedAt > 0 ? performance.now() - entryStartedAt : 0,
          onSnapshot: monsterDexSpeciesIds(project).length > 0 ? (snapshot) => {
            if (current()) recordEncounteredMonsters(project, session, snapshot.enemies);
          } : undefined,
          fieldBackdropUrl,
          onField: onFieldAnchors,
          mapAmbient: project.maps[session.currentMapId]?.defaultLighting?.ambient,
          emeraldTerrain: isEmeraldMonsterStyle(project)
            ? emeraldBattleTerrain(project, { mapId: scene.session.currentMapId, x: scene.session.x, y: scene.session.y }, step.troopId)
            : undefined,
          audioContext: { project, session },
          showEventText: (request, inputSignal) => {
            if (!current()) { abort(); return Promise.reject(new DOMException("Battle cancelled", "AbortError")); }
            const dialogue = dialogueUi(scene);
            if (!dialogue) return Promise.reject(new Error("Battle text input host missing"));
            const eventState = runtime.snapshot().eventState;
            return dialogue.showText({
              ...request, settings: battleMessageSettings(request.settings), signal: inputSignal, playerTileY: scene.tileY, mapHeight: scene.map.height, reading: "off",
              textContext: { project, session: { variables: eventState.variables, gold: eventState.gold, actorNames: session.actorNames } },
            });
          },
          showEventChoices: (request, inputSignal) => {
            if (!current()) { abort(); return Promise.reject(new DOMException("Battle cancelled", "AbortError")); }
            const dialogue = dialogueUi(scene);
            if (!dialogue) return Promise.reject(new Error("Battle choice input host missing"));
            const eventState = runtime.snapshot().eventState;
            return dialogue.showChoices({
              prompt: request.prompt, options: request.options.map(option => ({ ...option })),
              cancelBehavior: request.cancelBehavior, signal: inputSignal,
              settings: battleMessageSettings(request.settings), playerTileY: scene.tileY, mapHeight: scene.map.height, reading: "off",
              textContext: { project, session: { variables: eventState.variables, gold: eventState.gold, actorNames: session.actorNames } },
            });
          },
          onDestroy: () => { if (!closingDom) abort(); },
          onError: fail,
          onResult: (result, snapshot) => {
            if (!current()) { abort(); return; }
            if (exiting) return;
            exiting = true;
            try {
              // 레벨업으로 진화할 몬스터는 결과 문장을 다 본 뒤, 전투 화면이 걷히기 전에 3세대 진화 장면을 본다(규칙 반영은 아래에서 그대로).
              const evolving = result === "victory" && isEmeraldMonsterStyle(project)
                ? (snapshot.rewards.monsterLevelUps ?? []).flatMap((entry) => {
                  const preview = previewMonsterEvolution(project, session, entry.instanceId, entry.toLevel);
                  return preview ? [preview] : [];
                })
                : [];
              // 칸(4개)이 가득 차 새 기술을 못 배우는 몬스터는 진화보다 먼저 「잊게 할까?」를 묻는다. 결정은 보상 적용 뒤에 세션에 쓴다.
              const learnRequests = result === "victory" && isEmeraldMonsterStyle(project)
                ? (snapshot.rewards.monsterLevelUps ?? []).flatMap((entry) => {
                  const instance = session.monsterInstances[entry.instanceId];
                  if (!instance) return [];
                  const activeSkillIds = monsterSkillIds(project, instance);
                  return (entry.overflowSkillIds ?? []).map((pendingSkillId) => ({ instanceId: entry.instanceId, name: entry.name, pendingSkillId, activeSkillIds }));
                })
                : [];
              let moveDecisions: readonly EmeraldMoveLearnDecision[] = [];
              const learnDone = learnRequests.length > 0
                ? playEmeraldMoveLearns(host, project, learnRequests, signal).then((decisions) => { moveDecisions = decisions; }).catch(() => undefined)
                : Promise.resolve();
              const evolutionDone = learnDone.then(() => evolving.length > 0 ? playEmeraldEvolutions(host, project, evolving, signal).catch(() => undefined) : undefined);
              void evolutionDone.then(() => {
              if (!current()) { abort(); return; }
              const transition = newTransition();
              exitTransition = transition;
              void transition.exit().then(async () => {
                if (!current()) { abort(); return; }
                closingDom = true;
                battleScene?.destroy();
                battleScene = undefined;
                // 패배로 게임이 끝나는 길(canLose=false)은 커버를 걷지 않고 넘긴다. reveal() 은
                // 커버를 투명으로 페이드하고 필드에 battle-return-settle 을 붙인다. 게임오버 화면은
                // 그 커버보다 아래(z-index 65 < 70)이고 암전이 투명에서 시작하므로, 바로 걷으면
                // 살아 있는 파티가 비친 뒤 상자가 튀어 올랐다(2026-09-14 실측). 불투명한 exit 커버를
                // 암전이 끝난 뒤에야 떼고, cleanup 이 그 전에 지우지 않도록 소유권을 놓는다.
                const authoredGameOver = result === "defeat" ? snapshot.eventState.gameOverRequest : undefined;
                const terminalDefeat = result === "defeat" && (!snapshot.canLose || !!authoredGameOver);
                let coverTimer: number | undefined;
                if (terminalDefeat) {
                  exitTransition = undefined;
                  const fadeOutMs = resolveGameOverSettings(project.system, authoredGameOver?.gameOverId)?.timing?.fadeOutMs;
                  const holdMs = terminalDefeatCoverHoldMs(fadeOutMs, sceneReducedMotion());
                  coverTimer = window.setTimeout(() => transition.destroy(), holdMs);
                } else {
                  await transition.reveal();
                }
                if (!current()) {
                  if (coverTimer !== undefined) {
                    window.clearTimeout(coverTimer);
                    transition.destroy();
                  }
                  abort();
                  return;
                }
                // Commit once, after all cancellable presentation has completed.
                if (terminalDefeat) {
                  // 게임 오버가 이어지므로 필드국을 되돌리지 않는다 — 살아 있는 파티가 없는 화면
                  // 아래에서 탐험 BGM 이 다시 돌면 "죽었는데 마을 음악"이 된다. 세션 기록만 필드곡으로
                  // 되돌려 두고 재생은 하지 않는다(재시도·저장 해석이 같은 값을 본다).
                  stopAudioChannel("bgm");
                  session.audio.bgm = savedAudio.fieldBgm ? { ...savedAudio.fieldBgm } : undefined;
                } else {
                  exitBattleAudio(project, session, savedAudio);
                }
                applyBattleRewardsToSession(session,
                  { result, canLose: snapshot.canLose, rewards: snapshot.rewards, actors: [...snapshot.actors, ...snapshot.reserveActors].filter((actor) => !snapshot.guestActorIds?.includes(actor.recordId)), eventState: snapshot.eventState, capturedMonsters: terminalDefeat ? [] : snapshot.capturedMonsters, participatingActorIds: snapshot.participatingActorIds, monsterPartyMode }, project);
                if (!terminalDefeat && scene.runtimeTimers) {
                  applyBattleTimerWrites({ session, runtimeTimers: scene.runtimeTimers }, snapshot.eventState);
                }
                for (const decision of moveDecisions) {
                  const instance = session.monsterInstances[decision.instanceId];
                  if (!instance || decision.replaceSkillId === undefined) continue;
                  const replaced = replacePendingMonsterSkill(project, instance, decision.pendingSkillId, decision.replaceSkillId);
                  if (replaced.ok) session.monsterInstances[decision.instanceId] = replaced.instance;
                }
                appendBattleReport(session, project, snapshot, result);
                getSessionPluginHost(session)?.dispatchHook("onBattleEnd", { result, troopId: step.troopId }, 100);
                // 괴물 도감 — 만난 적·쓰러뜨린 적. 새로 열린 칸 알림은 필드로 돌아온 뒤(refreshRuntimeSurfaces) 띄운다.
                recordBestiaryBattle(project, session, snapshot.enemies, result);
                // 전투를 연 이벤트가 승리 뒤 명령(처치 스위치 등)을 마친 다음에 굽는다 — autosave.ts.
                if (result === "victory") requestAutosaveWhenIdle(session, "battleVictory");
                settled = true;
                cleanup();
                if (authoredGameOver) {
                  session.battleResult = result;
                  applyBattleDefeat(scene, authoredGameOver.message, authoredGameOver.gameOverId);
                  // The selected terminal flow owns continuation, including canLose battles.
                  resolve(null);
                } else resolve(result);
              }).catch(fail);
              // 진화·기술 배우기를 기다리는 .then 안에서 전환을 만들다(또는 exit() 을 부르다) 동기로 던지면 이 약속이 거절된다.
              // 바깥 try 는 이미 빠져나왔으니 여기서 fail 로 넘긴다 — 안 그러면 이벤트가 끝나지 않고 입력이 막힌다
              // (battleResultTransitionFailure factory-throw·exit-throw, #5185).
              }).catch(fail);
            } catch (error) {
              fail(error);
            }
          },
        });
        // 첫 프레임 그림(적·배우·배경·시트·얼굴·창 스킨)이 다 디코드될 때까지 진입 커버를 유지한다(상한 6초).
        // 인트로·ATB 시계는 커버가 걷힐 때 시작해 보이지 않는 전투가 흘러가지 않는다.
        const mounted = battleScene;
        const entryRoot = host.querySelector<HTMLElement>("[data-testid='battle-scene']");
        if (entryRoot) entryRoot.dataset.battleEntry = "covering";
        await Promise.race([
          // 무대 그림이 필수, 겹 배경은 그 뒤 짧은 말미만 기다린다(늦으면 단일 배경 위에 나중에 덮인다).
          mounted.ready.then(() => Promise.race([
            sceneryReady,
            new Promise<void>((done) => { window.setTimeout(done, BATTLE_SCENERY_GRACE_MS); }),
          ])),
          new Promise<void>((done) => { window.setTimeout(done, BATTLE_READY_TIMEOUT_MS); }),
        ]);
        if (!current() || settled || battleScene !== mounted) { abort(); return; }
        markBattleEntry(startedAt);
        mounted.begin();
        // 커버가 걷히기 직전. 마운트 중 포커스는 막대가 닫히는 동안 레이아웃을 강제했다.
        if (entryRoot?.isConnected && !entryRoot.contains(document.activeElement)) entryRoot.focus({ preventScroll: true });
        // QA·VQA 가 「진입 막이 걷혀 전투 화면이 실제로 보이는가」를 읽는 표지(1.36 VQA #1 #2: 진입 중 검은 프레임을 진행 불가로 오판).
        // covering → revealed. 막이 닫힌 구간(overlay 가 없어도 첫 그림이 준비되기 전)의 프레임은 판정에서 뺀다.
        return entryTransition.reveal().then(() => { if (entryRoot) entryRoot.dataset.battleEntry = "revealed"; });
      }).catch(fail);
    });
  } catch (error) {
    if (owns()) exitBattleAudio(project, session, savedAudio);
    throw error;
  } finally {
    initializedRuntime?.cancel();
  }
}

/** Same gate as the game-over terminal: the in-game option and the OS setting both skip the darken. */
function sceneReducedMotion(): boolean {
  return getPlayerPreferences().reduceMenuMotion
    || (typeof window !== "undefined" && typeof window.matchMedia === "function"
      && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
}
