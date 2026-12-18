import { doorstepArrival } from "@/project/doorEntries";
import { armDialogueConfirmRelease } from "@/player/confirmMashGuard";
import { noteDoorArrival } from "@/player/playSceneDoorEntry";
import { findBlockingRuntimeEventAtInMap } from "@/project/runtimeEventState";
import { getLoadedPhaser } from "@/app/phaserRuntime";
import { mapTileSize } from "@/project/tileGeometry";
import { carryPursuitThroughDoor } from "./horrorRuntime";
import { diagnosticObserved, diagnosticToken, publishDiagnostic } from "@/util/diagnosticObserver";
import { isPassable, isPassableLanding } from "@/project/collision";
import { setMapTileOverride } from "@/project/session";
import { runtimeMap } from "@/project/runtimeMap";
import { store } from "@/project/store";
import type { MapId, TransferFade } from "@/project/types";
import { characterSpriteY, footprintSpriteX, updateCharacterDepth } from "@/player/characterDepth";
import { resolveFootprintLanding } from "@/project/footprintLanding";
import { resolvePlayerBody } from "@/project/playerFootprint";
import type { StepResult } from "@/player/interpreter";
import { applyMapOverrides, fireAutoTriggers } from "@/player/playSceneMapRuntime";
import { dialogueHost } from "@/player/playSceneDom";
import { flashPeakMs, holdScreenFlash, screenCoverRemainingMs, shakePictureLayers } from "@/player/playSceneScreenEffects";
import { restoreTintAfterFlash } from "@/player/screen/flashTint";
import { parseTransitionKind, usesOverlayTransition } from "@/player/transitions/transitionModel";
import { removeOwnedTransitionOverlay, runTransitionPhase } from "@/player/transitions/transitionOverlay";
import type { PlaySceneContext, TransferRequest } from "@/player/playSceneTypes";
import { removeFollowerFromSession, resetFollowerTrailNearPlayer, resolveCompanionRules } from "@/project/followers";
import { syncFollowerSprites } from "@/player/playSceneFollowers";
// 잎 모듈에서 가져온다 — playSceneMovement 를 통하면 전투·농사·조우까지 끌려온다(playerRouteState 주석).
import { clearPlayerRouteThrough } from "@/player/playerRouteState";
import { maybeAutosave } from "@/player/autosave";
import { fireLocationTransitionTriggersAfterTransfer } from "@/player/playSceneLocationTransitions";
import { worldAtlasForMap, atlasNodeForMap, atlasCanTravel } from '@/project/worldAtlas';
import { abortHop } from "@/player/characterHopRuntime";
import { CHASE_ENTRY_GRACE_MS, extendChaseSpawnGrace, startArrivalShield } from "@/player/chaseSpawnGrace";
import { holdForMapAssets, prefetchMapAssets } from "@/player/scenePreload";
import { clearFurniturePush, furniturePushPosition } from "@/player/furniturePushAnimation";
import { resetSceneSubtileState } from "@/player/subtileState";
import { showAutoLocationBanner } from "@/player/playSceneMonsterPolish";

type FlashScreenStep = Extract<StepResult, { kind: "flashScreen" }>;
type ShakeScreenStep = Extract<StepResult, { kind: "shakeScreen" }>;

export function applyChangeTileStep(
  scene: PlaySceneContext,
  step: Extract<StepResult, { kind: "changeTile" }>
): void {
  const targetMap = store.getCurrent().maps[step.mapId];
  if (!targetMap) return;
  const index = step.y * targetMap.width + step.x;
  if (index < 0 || index >= targetMap.lowerTiles.length) return;
  setMapTileOverride(scene.session, step.mapId, step.layer, index, step.tile);
  if (step.mapId === scene.getMapId()) applyMapOverrides(scene);
}

/** Coordinates are already committed by the interpreter; discard only affected motion. */
export function applyEventRelocationStep(
  scene: PlaySceneContext,
  step: Extract<StepResult, { kind: "relocateEvents" }>
): void {
  for (const eventId of step.eventIds) {
    if (scene.autonomousNPCs.get(eventId)?.activeMove?.hop) {
      abortHop(scene, eventId, scene.eventSprites.get(eventId));
    }
    if (furniturePushPosition(scene, eventId)) clearFurniturePush(scene);
    scene.autonomousNPCs.delete(eventId);
    scene.commandMoveRouteEventIds.delete(eventId);
    scene.pageMoveRouteEventIds.delete(eventId);
  }
}

type FadeColor = {
  readonly red: number;
  readonly green: number;
  readonly blue: number;
};

export const TRANSFER_FADE_DURATION_MS = 500;

const transferGenerations = new WeakMap<object, number>();
const pendingCameraWaiters = new WeakMap<object, Set<() => void>>();

function registerCameraWaiter(scene: object, settle: () => void): () => void {
  let set = pendingCameraWaiters.get(scene);
  if (!set) {
    set = new Set();
    pendingCameraWaiters.set(scene, set);
  }
  set.add(settle);
  return () => {
    set?.delete(settle);
  };
}

/** 진행 중인 비동기 맵 전이와 대기 중인 카메라 효과(페이드·흔들림)를 무효화/해제한다. */
export function invalidateSceneTransfers(scene: object): void {
  transferGenerations.set(scene, (transferGenerations.get(scene) ?? 0) + 1);
  const waiters = pendingCameraWaiters.get(scene);
  if (waiters && waiters.size > 0) {
    for (const settle of [...waiters]) settle();
    waiters.clear();
  }
}

export async function transferTo(scene: PlaySceneContext, request: TransferRequest): Promise<void> {
  const diagnosticOwner = diagnosticToken();
  const activeSession = scene.session;
  const project = store.getCurrent();
  const targetMap = project.maps[request.mapId];
  const atlas=worldAtlasForMap(project,scene.getMapId());
  const target=atlas&&atlasNodeForMap(atlas,request.mapId);
  if(atlas&&target&&['stage-nodes','run-path'].includes(atlas.structure)&&request.mapId!==scene.getMapId()
    &&!atlasCanTravel(atlas,scene.session,scene.getMapId(),target.id))return;
  if (!targetMap) {
    if (diagnosticObserved("transfer")) publishDiagnostic({ category: "transfer", phase: "missing" });
    console.warn(`[player] transfer target map missing: ${request.mapId}`);
    return;
  }
  const generation = (transferGenerations.get(scene) ?? 0) + 1;
  transferGenerations.set(scene, generation);
  const stillValid = (): boolean =>
    scene.session === activeSession
    && transferGenerations.get(scene) === generation
    && scene.sys?.isActive() !== false;
  armDialogueConfirmRelease();
  // 전환 연출: 모자이크/블라인드는 DOM 오버레이, 그 외(기본)는 카메라 페이드.
  const transition = parseTransitionKind(request.transition);
  const overlayTransition = usesOverlayTransition(transition);
  const host = overlayTransition ? dialogueHost(scene) : undefined;
  const fadeColor = overlayTransition ? null : transferFadeColor(request.fade ?? "black");
  const overlayOwner = String(generation);
  // 새 맵 파일 받기는 페이드아웃과 같이 시작한다 — 다 어두워진 뒤에야 받기 시작하면 그만큼 검은 화면이 길어진다.
  prefetchMapAssets(project, request.mapId);
  if (host) {
    await runTransitionPhase(host, transition, "out", TRANSFER_FADE_DURATION_MS, overlayOwner);
  } else if (fadeColor) {
    // 이벤트가 「화면 효과 fadeOut」으로 이미 화면을 덮었으면(전투 패배 → 감방, 붙잡힘 연출) 그 아래 카메라 페이드는
    // 보이지 않는 채 시간만 쓴다 — 덮는 트윈이 끝나기만 기다린다.
    const cover = screenCoverRemainingMs(scene);
    if (cover === null) await fadeCamera(scene, "out", fadeColor);
    else if (cover > 0) await new Promise<void>((done) => { setTimeout(done, cover); });
  }
  if (!stillValid()) {
    if (host) removeOwnedTransitionOverlay(host, overlayOwner);
    return;
  }
  // 웹 판본: 새 맵 그림·소리가 다 오기 전에는 화면을 밝히지 않는다(어두운 채로 기다린다, scenePreload.ts).
  await holdForMapAssets(dialogueHost(scene), project, request.mapId);
  if (!stillValid()) {
    if (host) removeOwnedTransitionOverlay(host, overlayOwner);
    return;
  }
  // Resolve once against destination runtime terrain and destination-scoped event positions.
  // Queue this final landing, not the requested tile or the source map's position overlay.
  const destinationMap = runtimeMap(targetMap, scene.session);
  // 문으로 나오는 도착(project/doorEntries.ts): 문 앞 칸이면 문을 등지고 서고, 옛 도구가 문 앞 발판을 피해 한 칸 더 바깥에 내리던
  // 도착이면(방금 나온 그 맵으로 가는 문) 문 앞 칸으로 올린다 — 문 앞 칸은 이제 밟아도 발동하지 않는다.
  const doorArrival = request.mapId !== scene.map.id ? doorstepArrival(project, targetMap, request.x, request.y, scene.map.id) : null;
  const destination = nearestPassableTile(project, destinationMap, doorArrival?.x ?? request.x, doorArrival?.y ?? request.y);
  // 저작한 도착 칸이 통행 불가일 때만 가까운 칸으로 물러선다(저작 검사 checkMapGraph 는 그 도착을
  // blocker `transfer-impassable` 로 이미 잡는다). 다만 조용히 옮기지는 않는다 — 예전에는 나무 밑동이
  // 도착 칸을 덮은 데모에서 (15,20)→(14,19) 로 아무 흔적 없이 밀려, 플레이어와 저자 모두 원인을 몰랐다
  // (2026-10-23 필드 QA F1). 진단 채널이 켜져 있으면 옮긴 사실을 알린다.
  if ((destination.x !== request.x || destination.y !== request.y) && diagnosticObserved("transfer")) {
    publishDiagnostic({ category: "transfer", phase: "relocated", requested: { x: request.x, y: request.y }, landing: destination });
  }
  const body = resolvePlayerBody(project, scene.session);
  const landing = resolveFootprintLanding(
    project, destinationMap, scene.session,
    request.mapId === scene.map.id ? scene.eventPositions : {},
    destination.x, destination.y, body.footprint, undefined, body.passRows
  );
  carryPursuitThroughDoor({ project, map: scene.map, session: scene.session, positions: scene.eventPositions }, scene.autonomousNPCs,
    { mapId: request.mapId, ...landing });
  // 드나듦 트리거의 «나간 맵» 은 loadMap 이 scene.map 을 갈아치기 **전**에 잡아야 한다.
  const departureMapId = scene.map.id;
  scene.loadMap(request.mapId);
  scene.tileX = landing.x;
  scene.tileY = landing.y;
  scene.session.x = landing.x;
  scene.session.y = landing.y;
  resetSceneSubtileState(scene, landing.x, landing.y);
  // 다른 맵에 들어섰다 — 입구 가까운 추격자가 들어서자마자 붙잡지 않게 잠깐 기다리게 하고(정지 유예), 도착 칸 곁에 있는 동안
  // 짧게 새로 알아채지 못하게 한다(도착 보호). 저작한 시야는 깎지 않는다(@/player/chaseSpawnGrace).
  if (request.mapId !== departureMapId) {
    extendChaseSpawnGrace(scene, CHASE_ENTRY_GRACE_MS);
    startArrivalShield(scene.session, { mapId: request.mapId, x: landing.x, y: landing.y });
  }
  if (diagnosticOwner && diagnosticOwner === diagnosticToken() && diagnosticObserved("transfer")) publishDiagnostic({ category: "transfer", phase: "completed", x: landing.x, y: landing.y });
  if (resolveCompanionRules(project.system.companions).clearOnTransfer) {
    removeFollowerFromSession(scene.session, { all: true });
  }
  if (request.direction && request.direction !== "retain") scene.facing = request.direction;
  else if (doorArrival) scene.facing = doorArrival.facing;
  // 문 앞 칸에 내렸으면 그 칸을 떠나거나 이동 입력을 놓을 때까지 그 문으로 다시 들어가지 않는다(나오며 누르던 키로 왕복하지 않게).
  noteDoorArrival(scene);
  // 착지 방향이 정해진 뒤에 깐다 — 동료는 주인공이 바라보는 반대쪽(뒤)에 한 줄로 선다.
  resetFollowerTrailNearPlayer(scene.session, destinationMap, project.system.companions, {
    project, facing: scene.facing, blocked: (x, y) => findBlockingRuntimeEventAtInMap(project, destinationMap, scene.session, scene.eventPositions, x, y) !== undefined,
  });
  scene.player.setFrame(scene.playerSprite.idleFrameFor(scene.facing));
  scene.player.setPosition(footprintSpriteX(landing.x, body.footprint, mapTileSize(scene.map)), characterSpriteY(landing.y, mapTileSize(scene.map)));
  updateCharacterDepth(scene.player, "same");
  // 새 자리로 바로 세운다 — 옛 맵 좌표에서 미끄러져 오면 주인공을 가로질러 지나간다.
  syncFollowerSprites(scene, { snap: true });
  scene.moving = false;
  scene.playerSlide = null;
  scene.playerSlideKind = null;
  // 강제 이동 루트는 전이를 넘어 살아남는다(진행 중인 걸음만 끊는다). 그 루트의 통과 설정은
  // 출발 맵 기준으로 켠 것이라 여기서 끈다 — clearPlayerRouteThrough 주석의 수명 계약.
  clearPlayerRouteThrough(scene);
  scene.centerCamera();
  if (host) {
    await runTransitionPhase(host, transition, "in", TRANSFER_FADE_DURATION_MS, overlayOwner);
  } else if (fadeColor) {
    // 화면 효과 층이 아직 불투명하면 카메라 페이드인은 보이지 않는다 — 기다리지 않고 바로 걷어,
    // 도착 맵의 자동 장면(보통 「화면 효과 fadeIn」)이 곧장 이어받게 한다. 예전에는 이 0.5초 + 맵 짓기가
    // 통째로 검은 화면이라 재도전이 멈춘 것처럼 보였다(2026-10-30 폴른 2막 B6 패배 → 요새 감방 1.6초).
    if (screenCoverRemainingMs(scene) === 0) clearCameraFade(scene);
    else await fadeCamera(scene, "in", fadeColor);
  }
  if (!stillValid()) return;
  // 오토세이브 훅(PlayScene 경로 전용): 전이 좌표/맵이 세션에 커밋된 뒤, 도착 맵의
  // 자동 트리거가 상태를 바꾸기 전 시점을 굽는다. 정책(save 금지·디바운스·컷신)은 maybeAutosave 가 판정.
  maybeAutosave(project, scene.session, "transfer");
  // 순간이동은 중간 걸음이 없지만 «나갔다/들어왔다» 는 그대로 사실이다.
  // 자동 트리거보다 **먼지** 판정하는 것은 우선순위 선언이다: 도착 맵의 자동 이벤트가
  // 먼지 돌아 running 을 썼으면 구역 진입 이벤트가 조용하 생략된다. 모두 자기 지점에서
  // 한 번만 돌는 사건이고, «어떤 구역에 들어왔는가» 가 맵 전역 연출보다 국지적이다.
  fireLocationTransitionTriggersAfterTransfer(scene, departureMapId);
  showAutoLocationBanner(scene, departureMapId);
  void fireAutoTriggers(scene);
}

/**
 * 같은 맵 안에서 주인공을 한 칸으로 옮긴다(디버그 순간이동). transferTo 의 착지 뒤 화면 동기화와
 * 같은 몫 — 세션·칸 좌표만 쓰면 스프라이트와 카메라가 옛 자리에 남아 화면과 판정이 어긋난다.
 * 맵을 다시 싣지 않으므로 NPC 위치·지운 이벤트는 그대로다.
 */
export function placePlayerOnCurrentMap(scene: PlaySceneContext, x: number, y: number): void {
  const project = store.getCurrent();
  const body = resolvePlayerBody(project, scene.session);
  scene.tileX = x;
  scene.tileY = y;
  scene.session.x = x;
  scene.session.y = y;
  resetSceneSubtileState(scene, x, y);
  const placedMap = runtimeMap(scene.map, scene.session);
  resetFollowerTrailNearPlayer(scene.session, placedMap, project.system.companions, {
    project, facing: scene.facing, blocked: (bx, by) => findBlockingRuntimeEventAtInMap(project, placedMap, scene.session, scene.eventPositions, bx, by) !== undefined,
  });
  scene.player.setPosition(footprintSpriteX(x, body.footprint, mapTileSize(scene.map)), characterSpriteY(y, mapTileSize(scene.map)));
  updateCharacterDepth(scene.player, "same");
  syncFollowerSprites(scene, { snap: true });
  scene.moving = false;
  scene.playerSlide = null;
  scene.playerSlideKind = null;
  // 순간이동은 걸음을 떼지 않으므로 연타 디바운스 키를 여기서 비운다 — 안 비우면 옮긴 자리에서 같은
  // NPC 에게 다시 말을 걸 수 없다.
  scene.lastActionTargetKey = "";
  scene.centerCamera();
}

function transferFadeColor(fade: TransferFade): FadeColor | null {
  switch (fade) {
    case "black":
      return { red: 0, green: 0, blue: 0 };
    case "white":
      return { red: 255, green: 255, blue: 255 };
    case "none":
      return null;
  }
}

export function fadeCamera(scene: PlaySceneContext, phase: "in" | "out", color: FadeColor, durationMs = TRANSFER_FADE_DURATION_MS): Promise<void> {
  armDialogueConfirmRelease();
  return new Promise((resolve) => {
    let settled = false;
    let unregisterWaiter: (() => void) | undefined;
    const eventName = phase === "out" ? "camerafadeoutcomplete" : "camerafadeincomplete";
    const finish = (): void => {
      if (settled) return;
      settled = true;
      unregisterWaiter?.();
      scene.cameras?.main?.off?.(eventName, finish);
      scene.events?.off("shutdown", finish);
      scene.events?.off("destroy", finish);
      resolve();
    };
    unregisterWaiter = registerCameraWaiter(scene, finish);
    scene.cameras.main.once(eventName, finish);
    scene.events?.once("shutdown", finish);
    scene.events?.once("destroy", finish);
    if (phase === "out") {
      scene.cameras.main.fadeOut(durationMs, color.red, color.green, color.blue);
      return;
    }
    scene.cameras.main.fadeIn(durationMs, color.red, color.green, color.blue);
  });
}

/** 카메라 페이드를 연출 없이 걷는다(검게 덮인 화면 효과 아래라 보이지 않을 때). */
function clearCameraFade(scene: PlaySceneContext): void {
  scene.cameras.main.fadeEffect.reset();
}

// Flash Screen: 카메라 전체를 지정 색상으로 깜빡인다. fadeCamera 와 동일한
// Promise 패턴을 따른다. Phaser cameras.main.flash(duration, r, g, b) 사용.
export function flashCamera(scene: PlaySceneContext, step: FlashScreenStep): Promise<void> {
  return new Promise((resolve) => {
    let settled = false;
    const activeSession = scene.session;
    // 비대기(컷신 동시 연출) 플래시는 요청한 짧은 시간(예: 240~300ms) 그대로 번쩍이고 걷혀야 충격이 날카롭다.
    const holdMs = step.wait === false ? Math.max(120, step.durationMs) : Math.max(800, step.durationMs);
    holdScreenFlash(scene, { r: step.red, g: step.green, b: step.blue, a: 0.85 }, holdMs);
    const cam = scene.cameras?.main;
    if (cam && typeof cam.flash === "function") {
      cam.flash(holdMs, step.red, step.green, step.blue, true);
    }
    const graphics = typeof scene.add?.graphics === "function" ? scene.add.graphics() : null;
    if (graphics) {
      graphics.setScrollFactor(0);
      graphics.setDepth(900_000);
      const width = (cam?.width && cam.width > 1) ? cam.width : 320;
      const height = (cam?.height && cam.height > 1) ? cam.height : 240;
      const color = ((step.red & 255) << 16) | ((step.green & 255) << 8) | (step.blue & 255);
      graphics.fillStyle(color, 0.85);
      graphics.fillRect(0, 0, width, height);
      // DOM 플래시(holdScreenFlash)와 같이 — 잠깐 덮고 남은 시간 동안 걷힌다(예전엔 끝까지 85% 단색 판이었다).
      const peakMs = flashPeakMs(holdMs);
      if (typeof scene.tweens?.add === "function") {
        scene.tweens.add({ targets: graphics, alpha: 0, delay: peakMs, duration: Math.max(1, holdMs - peakMs) });
      }
    }
    let timer: ReturnType<typeof setTimeout> | undefined;
    const finish = (): void => {
      if (settled) return;
      settled = true;
      if (timer !== undefined) {
        clearTimeout(timer);
        timer = undefined;
      }
      scene.events?.off("shutdown", finish);
      scene.events?.off("destroy", finish);
      graphics?.destroy();
      // 흰색만 "none" 으로 지우면 빨강·파랑 플래시가 색조로 남고, 흰색은 페이드 아웃의
      // 검정을 지워 버린다. 플래시가 덮기 전에 있던 색조로 되돌린다(같은 세션일 때만).
      if (scene.session === activeSession && scene.sys?.isActive() !== false) {
        restoreTintAfterFlash(scene.session.m2Runtime?.screen);
      }
      resolve();
    };
    scene.events?.once("shutdown", finish);
    scene.events?.once("destroy", finish);
    const timeout = typeof window !== "undefined" && typeof window.setTimeout === "function"
      ? window.setTimeout
      : setTimeout;
    timer = timeout(finish, holdMs);
  });
}

export function shakeIntensityRatio(power: number): number {
  if (!Number.isFinite(power)) return SHAKE_MIN_RATIO;
  return Math.min(SHAKE_MAX_RATIO, Math.max(SHAKE_MIN_RATIO, power / 100));
}

/** 강도 1 의 자연값. 0 을 주면 흔들림이 아예 없어 "명령이 무시됐다" 로 보인다. */
const SHAKE_MIN_RATIO = 0.01;
/** 강도 10 의 자연값. 뷰포트의 10% — RM2K3 최대 흔들림에 해당한다. */
const SHAKE_MAX_RATIO = 0.1;

// Shake Screen: 카메라를 지정 시간 동안 흔든다.
export function shakeCamera(scene: PlaySceneContext, step: ShakeScreenStep): Promise<void> {
  return new Promise((resolve) => {
    let settled = false;
    let unregisterWaiter: (() => void) | undefined;
    const direction = step.direction ?? "both";
    const stopPictureShake = shakePictureLayers(scene, step.intensity, step.durationMs, direction);
    const finish = (): void => {
      if (settled) return;
      settled = true;
      stopPictureShake();
      unregisterWaiter?.();
      scene.cameras?.main?.off?.("camerashakecomplete", finish);
      scene.events?.off("shutdown", finish);
      scene.events?.off("destroy", finish);
      resolve();
    };
    unregisterWaiter = registerCameraWaiter(scene, finish);
    scene.cameras.main.once("camerashakecomplete", finish);
    scene.events?.once("shutdown", finish);
    scene.events?.once("destroy", finish);
    // Phaser 4 의 흔들림은 오프셋(비율 × 화면 폭 × 배율)을 배율이 이미 곱해진 보기 행렬에 한 번 더 옮겨, 화면에서는 배율의
    // 제곱만큼 커진다 — 2배 확대 방에서 「강도 10」이 화면 40% 를 밀어 반쪽이 허공으로 번쩍였다(2026-10-31 폴른 스타 승강 장치 공개).
    // 비율을 배율 제곱으로 나눠 「강도 10 = 화면의 10%」 계약을 배율과 무관하게 지킨다.
    const zoom = Math.max(1e-3, scene.cameras.main.zoom || 1);
    const ratio = shakeIntensityRatio(step.intensity) / (zoom * zoom);
    // 방향은 Phaser 의 축별 세기(Vector2)로 낸다. 한 축을 0 으로 두면 그 축은 흔들리지 않는다.
    const intensity = direction === "both"
      ? ratio
      : new (getLoadedPhaser().Math.Vector2)(direction === "horizontal" ? ratio : 0, direction === "vertical" ? ratio : 0);
    scene.cameras.main.shake(step.durationMs, intensity);
  });
}

export function nearestPassableTile(
  project: ReturnType<typeof store.getCurrent>,
  map: ReturnType<typeof store.getCurrent>["maps"][MapId],
  x: number,
  y: number
): { x: number; y: number } {
  const fx = Math.max(0, Math.min(map.width - 1, x));
  const fy = Math.max(0, Math.min(map.height - 1, y));
  if (isPassableLanding(project, map, fx, fy)) return { x: fx, y: fy };
  const landing = scanSquareRings(map, fx, fy, (cx, cy) => isPassableLanding(project, map, cx, cy));
  if (landing) return landing;
  // 나갈 수 있는 칸이 정말 하나도 없는 맵(전부 막힌 방 등)이면, 최소한 밟을 수는 있는 칸으로
  // 물러선다 — 예전 동작과 같다. 아무 데도 못 가는 것보다는 낫다.
  return scanSquareRings(map, fx, fy, (cx, cy) => isPassable(project, map, cx, cy)) ?? { x: fx, y: fy };
}

/**
 * 중심에서 바깥으로 정사각 고리를 하나씩 훑어 처음 맞는 칸을 낸다.
 *
 * 예전에는 반경마다 **안쪽 정사각 전체**를 다시 훑어 최악 O(D³) 였다(시간표 NPC 가 막힌 목표를
 * 가질 때 100ms 마다 불린다). 안쪽은 이전 반경에서 이미 전부 실패했으므로 고리만 보면 된다.
 * 한 반경 안의 방문 순서(행 우선: dy 오름차순, 그 안에서 dx 오름차순)는 그대로라 결과가 같다.
 */
function scanSquareRings(
  map: { readonly width: number; readonly height: number },
  fx: number,
  fy: number,
  accept: (x: number, y: number) => boolean,
): { x: number; y: number } | null {
  const limit = Math.max(map.width, map.height);
  for (let radius = 0; radius < limit; radius++) {
    for (let dy = -radius; dy <= radius; dy++) {
      const edgeRow = dy === -radius || dy === radius;
      const step = edgeRow || radius === 0 ? 1 : radius * 2;
      for (let dx = -radius; dx <= radius; dx += step) {
        if (accept(fx + dx, fy + dy)) return { x: fx + dx, y: fy + dy };
      }
    }
  }
  return null;
}
