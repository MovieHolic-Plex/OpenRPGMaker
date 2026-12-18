import { phaserEaseName, type EasingName } from "@/project/easing";
import { mapTileSize } from "@/project/tileGeometry";
import { smallMapFitScale } from "@/project/mapViewScale";
import { resolveSmallMapFill } from "@/project/smallMapFill";
import type Phaser from "phaser";
import { TILE_SIZE } from "@/assets/bundled";
import type { GameMap } from "@/project/types";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import type { RuntimeCameraSessionState, RuntimeCameraTarget } from "@/project/sessionRuntimeTypes"
import { characterSpriteX, characterSpriteY, footprintSpriteX } from "@/player/characterDepth";
import { runtimeEventViewsForMap } from "@/project/runtimeEventState"
import { store } from "@/project/store";
import { CAMERA_ZOOM_LIMITS, pixelSnappedCameraZoom, resolveMapCameraZoom } from "@/project/cameraZoom";
import { bumpPerfCounter } from "@/player/runtimePerfCounters";
import { runtimeMapViewZoom } from "@/player/runtimeViewScale";
import { reliefBottomInsetPx, reliefTopOverhangPx } from "@/player/playSceneRelief";
import { normalizeVisualTopOverhangPx } from "@/project/mapVisualBounds";

export type ScrollMapDirection = "down" | "left" | "right" | "up";

export type ScrollMapPanInput = {
  readonly centerX: number;
  readonly centerY: number;
  readonly direction: ScrollMapDirection;
  readonly distanceTiles: number;
  readonly tileSize?: number;
};

export type ScrollMapPanTarget = {
  readonly x: number;
  readonly y: number;
};

/**
 * 저작 배율(프로젝트 기본값·연출 명령)을 카메라별로 기억한다. 실제 camera.zoom 은 여기에
 * 맵 보기 배율(runtimeViewScale)을 곱한 값이라, 맵을 옮기면 저작값을 그대로 두고 곱만 바꾼다.
 */
const authoredZooms = new WeakMap<Phaser.Cameras.Scene2D.Camera, number>();
/**
 * 컷신 건너뛰기 세대. 건너뛰면 하나 오른다 — 이미 걸려 있던 카메라 명령(이동 중인 pan)이 끝나며
 * 「고정」 상태를 써 넣어 방금 되돌린 카메라를 다시 빼앗지 않게, 명령은 시작 때 세대를 잡아 두고 끝날 때 비교한다.
 */
const cameraSkipGeneration = new WeakMap<Phaser.Cameras.Scene2D.Camera, number>();
const skipGeneration = (camera: Phaser.Cameras.Scene2D.Camera): number => cameraSkipGeneration.get(camera) ?? 0;
/**
 * 건너뛰기를 누른 세대. 오르면 진행 중이던 카메라 명령은 기다림을 끝내고 **끝 상태를 확정**한다(멈춘 선택지 화면이 끝까지 본
 * 장면과 같은 구도여야 한다). 위의 복원 세대와 달리 명령을 버리지 않는다.
 */
const cameraInterruptGeneration = new WeakMap<Phaser.Cameras.Scene2D.Camera, number>();
const interruptGeneration = (camera: Phaser.Cameras.Scene2D.Camera): number => cameraInterruptGeneration.get(camera) ?? 0;

/**
 * 건너뛴 컷신이 끝날 때(빨리 감기가 `cutscene_end` 라벨에 닿을 때) 카메라를 플레이 상태로 되돌린다(2026-10-25, 2026-11-26 D3 로 라벨 시점).
 * 건너뛰기는 `cutscene_end` 라벨로 바로 뛰므로 컷신 끝의 「카메라 → 주인공」·배율·레터박스 해제 명령이 실행되지 않아
 * 카메라가 행렬 쪽에 멈춰 있었다. 진행 중인 pan/zoom 효과는 끝낸 것으로 치고(기다리던 명령이 풀리게),
 * 연출 카메라 상태를 지워 프로젝트 기본 배율 + 주인공 따라가기로, 레터박스는 즉시 걷는다.
 * 라벨 뒤 정리 구간이 카메라를 다시 정하면 그 명령이 이긴다(이 함수 다음에 실행된다).
 */
export function restoreCameraAfterCutsceneSkip(scene: PlaySceneContext): void {
  const camera = scene.cameras?.main;
  if (!camera) return;
  cameraSkipGeneration.set(camera, skipGeneration(camera) + 1);
  interruptCameraForCutsceneSkip(scene);
  scene.session.camera = undefined;
  const screen = scene.session.m2Runtime?.screen;
  if (screen && screen.letterbox) {
    screen.letterbox = 0;
    screen.letterboxDurationMs = 0;
  }
  applyStoredCameraState(scene);
  scene.syncRuntimeState();
}

/**
 * 건너뛰기를 누른 순간: 진행 중인 pan/zoom 을 끝난 것으로 치고(기다리던 명령이 풀리게) 세대를 올려 늦게 끝나는 명령이
 * 카메라를 다시 쥐지 못하게 한다. 연출 카메라·레터박스는 그대로 둔다 — 되돌림은 빨리 감기가 라벨에 닿을 때
 * restoreCameraAfterCutsceneSkip 이 한다(오너 결정 2026-11-26 D3). 선택지·전투에서 멈추면 남은 장면은 연출 카메라로 이어진다.
 */
export function interruptCameraForCutsceneSkip(scene: PlaySceneContext): void {
  const camera = scene.cameras?.main;
  if (!camera) return;
  cameraInterruptGeneration.set(camera, interruptGeneration(camera) + 1);
  // 흔들림도 끝낸다 — 오래 흔들리는 장면에서 Esc 두 번이 흔들림이 다 끝날 때까지 먹히지 않고 건너뛴 뒤에도 화면이 흔들렸다.
  for (const effect of [camera.panEffect, camera.zoomEffect, camera.shakeEffect] as Array<{ isRunning?: boolean; effectComplete?: () => void } | undefined>) {
    if (effect?.isRunning) effect.effectComplete?.();
  }
}

/** `viewZoom` 은 이 맵의 보기 배율이다. 저작 배율은 뒤이은 applyStoredCameraState 가 얹는다. */
export function centerRuntimeCamera(
  camera: Phaser.Cameras.Scene2D.Camera,
  map: GameMap,
  player: Phaser.GameObjects.Sprite,
  viewZoom = 1,
): void {
  snapCameraScrollToCanvasPixels(camera);
  authoredZooms.set(camera, 1);
  camera.setZoom(viewZoom);
  syncRuntimeCameraBounds(camera, map);
  camera.centerOn(player.x, player.y);
}

const snappedCameras = new WeakSet<Phaser.Cameras.Scene2D.Camera>();

/**
 * 스크롤을 캔버스 픽셀 격자(1/zoom 세계 픽셀)에 맞춘다. 따라가기 러프(0.2)가 만드는 소수 스크롤이 캔버스 반 픽셀에
 * 떨어지면 타일 층이 반 픽셀 밀려 칸 줄마다 1px 실선(옆 칸 텍셀)이 생겼다 — zoom 2 에서 스크롤 9.25 세계 픽셀일 때
 * 32px 마다 가로줄(아스트라 호라이즌 2026-10-23 적대 VQA, scripts/qa/astra-horizon/seam-probe.mjs 로 재현).
 * Phaser 의 preRender 는 따라가기·패닝 뒤 경계가 있으면 clampX/Y 를 부르므로(경계는 syncRuntimeCameraBounds 가 늘 건다)
 * 그 두 함수만 감싼다. 반올림이라 러프 끝에서 중심이 1/zoom 세계 픽셀 안쪽으로 멈출 수 있다.
 */
function snapCameraScrollToCanvasPixels(camera: Phaser.Cameras.Scene2D.Camera): void {
  if (snappedCameras.has(camera)) return;
  snappedCameras.add(camera);
  const clampX = camera.clampX.bind(camera);
  const clampY = camera.clampY.bind(camera);
  const snap = (value: number, zoom: number) => (Number.isFinite(zoom) && zoom > 0 ? Math.round(value * zoom) / zoom : value);
  camera.clampX = (x: number) => snap(clampX(x), camera.zoomX);
  camera.clampY = (y: number) => snap(clampY(y), camera.zoomY);
}

/**
 * 작은 맵을 화면에 꽉 차게 보여 줄 **정수** 캔버스 배율(2026-10-28). 맵 전체(북쪽 돌출 포함)와 사방 반 칸 여백이 화면 안에 다
 * 들어가는 가장 큰 정수라 잘리는 곳이 없고, 세계 1px 이 캔버스 정수 px 이라 도트가 고르게 남는다.
 * 화면보다 크거나 같은 맵은 1 이하가 나와 기존 배율(기본 시야)이 그대로 이긴다. 캔버스 밀도가 1 이면
 * 320×240 의 8×9 방은 1 그대로다 — 그래서 createPlayGame 이 작은 방이 있는 프로젝트의 밀도를 올린다(smallMapFillDensity).
 */
export function smallMapFillZoom(
  camera: Pick<Phaser.Cameras.Scene2D.Camera, "width" | "height">,
  map: GameMap | undefined,
  options: { readonly integer?: boolean; readonly base?: number } = {},
): number {
  if (!map || !(camera.width > 0) || !(camera.height > 0)) return 0;
  const tile = mapTileSize(map);
  const overhang = Math.max(reliefTopOverhangPx(map, tile), normalizeVisualTopOverhangPx(map.visualTopOverhangPx) ?? 0);
  const bottomInset = reliefBottomInsetPx(map, tile);
  // 사방 최소 반 칸 여백 — 맨 끝 줄의 문·출구 통로가 화면 끝에 붙어 잘려 보이지 않게(가로·세로 각 한 칸 더).
  const mapWidth = Math.max(tile, map.width * tile) + tile;
  const mapHeight = Math.max(tile, map.height * tile + overhang - bottomInset) + tile;
  // 기본 시야(base) 대비 비율로 고른다 — 한 축만 넘치는 길쭉한 맵은 좁은 축을 채우는 만큼(상한 1.5배) 키운다(smallMapFitScale).
  const base = options.base !== undefined && Number.isFinite(options.base) && options.base > 0 ? options.base : 1;
  const mapFits = camera.width / base >= mapWidth - tile && camera.height / base >= mapHeight - tile;
  const fit = base * smallMapFitScale(camera.width / mapWidth / base, camera.height / mapHeight / base, mapFits);
  return options.integer === false ? fit : Math.floor(fit + 1e-6);
}

/**
 * 카메라 경계는 **보이는 세계 크기**(canvas / zoom) 기준이다. 맵이 화면보다 작으면 가운데
 * 놓이게 여백을 두고, 크면 맵 가장자리에서 멈춘다. canvas 폭 그대로 쓰면 배율 ≠ 1 에서 여백이
 * 틀려 작은 맵이 한쪽으로 쏠리거나 큰 맵 밖의 검은 곳까지 스크롤된다.
 */
function syncRuntimeCameraBounds(camera: Phaser.Cameras.Scene2D.Camera, map: GameMap): void {
  const tile = mapTileSize(map);
  const zoom = Number.isFinite(camera.zoom) && camera.zoom > 0 ? camera.zoom : 1;
  const viewWidth = camera.width / zoom;
  const viewHeight = camera.height / zoom;
  const mapWidth = Math.max(tile, map.width * tile);
  // 높이 지형: 북쪽 끝 고지대는 월드 y=0 위로 그려진다 — 경계를 그만큼 위로 넓혀야 잘리지 않는다.
  // 반대로 깎아지른(sheer) 양식에서 남쪽 끝 전체가 위로 들린 경우 하단 연장 여백(bottomInset)만큼 줄여 마지막 행에 맞춘다.
  const overhang = Math.max(reliefTopOverhangPx(map, tile),
    normalizeVisualTopOverhangPx(map.visualTopOverhangPx) ?? 0);
  const bottomInset = reliefBottomInsetPx(map, tile);
  const mapHeight = Math.max(tile, map.height * tile + overhang - bottomInset);
  const paddingX = Math.max(0, (viewWidth - mapWidth) / 2);
  const paddingY = Math.max(0, (viewHeight - mapHeight) / 2);
  const boundsX = paddingX === 0 ? 0 : -paddingX;
  const boundsY = paddingY + overhang === 0 ? 0 : -(paddingY + overhang);
  camera.setBounds(boundsX, boundsY, Math.max(viewWidth, mapWidth), Math.max(viewHeight, mapHeight));
}

export function calculateScrollMapPanTarget(input: ScrollMapPanInput): ScrollMapPanTarget {
  const distance = Math.max(0, input.distanceTiles) * (input.tileSize ?? TILE_SIZE);
  switch (input.direction) {
    case "left":
      return { x: input.centerX - distance, y: input.centerY };
    case "right":
      return { x: input.centerX + distance, y: input.centerY };
    case "up":
      return { x: input.centerX, y: input.centerY - distance };
    case "down":
      return { x: input.centerX, y: input.centerY + distance };
  }
}

export type ScrollMapStep = {
  readonly direction: ScrollMapDirection;
  readonly distanceTiles: number;
  readonly durationMs: number;
  readonly wait: boolean;
  readonly returnToPlayer: boolean;
  readonly lock: boolean;
};

export function panRuntimeCamera(scene: PlaySceneContext, step: ScrollMapStep): Promise<void> {
  const camera = scene.cameras.main;
  const from = camera.worldView.centerX || scene.player.x;
  const fromY = camera.worldView.centerY || scene.player.y;
  const target = calculateScrollMapPanTarget({
    centerX: from,
    centerY: fromY,
    direction: step.direction,
    distanceTiles: step.distanceTiles,
    tileSize: mapTileSize(scene.map),
  });
  camera.stopFollow();
  const generation = skipGeneration(camera);
  const interrupted = interruptGeneration(camera);
  const sequence = async (): Promise<void> => {
    await panCamera(camera, target.x, target.y, step.durationMs);
    if (skipGeneration(camera) !== generation) return;
    if (interruptGeneration(camera) !== interrupted) {
      // 건너뛰기: 돌아오는 팬 없이 끝 상태로.
      if (!step.lock || step.returnToPlayer) camera.startFollow(scene.player, true, 0.2, 0.2);
      else camera.centerOn(target.x, target.y);
      return;
    }
    if (step.returnToPlayer) {
      await panCamera(camera, scene.player.x, scene.player.y, step.durationMs);
    }
    if (!step.lock || step.returnToPlayer) {
      camera.startFollow(scene.player, true, 0.2, 0.2);
    }
  };
  const promise = sequence();
  return step.wait ? promise : Promise.resolve();
}

export type CameraControlStep = {
  readonly mode: "pan" | "follow" | "fixed" | "return";
  readonly target: RuntimeCameraTarget;
  readonly durationMs: number;
  readonly wait: boolean;
  readonly returnToPlayer: boolean;
  readonly offsetX?: number;
  readonly offsetY?: number;
  readonly zoom?: number;
  readonly easing?: EasingName;
};

export function applyStoredCameraState(scene: PlaySceneContext): void {
  const state = scene.session.camera;
  if (!state) {
    // 연출 상태가 없을 때의 배율은 **프로젝트 기본값**이다. 예전에는
    // centerRuntimeCamera 가 1 로 리셋한 값이 그대로 남았다 — 그래서 고해상도
    // 배경을 쓰려면 맵마다 auto 이벤트로 줌을 걸어야 했고 새 맵에서는 1 로 돌아갔다.
    applyCameraZoom(scene, resolveMapCameraZoom(store.getCurrent().system, scene.map));
    followCameraTarget(scene, { kind: "player" });
    return;
  }
  // Default/new-game camera state intentionally has no zoom. Centering a map
  // seeds 1, so inherit the authored system zoom instead of retaining that seed.
  applyCameraZoom(scene, state.zoom ?? resolveMapCameraZoom(store.getCurrent().system, scene.map));
  if (state.mode === "follow") {
    followCameraTarget(scene, state.target);
    return;
  }
  const target = resolveCameraTarget(scene, state.target, state.offsetX, state.offsetY);
  scene.cameras.main.stopFollow();
  scene.cameras.main.centerOn(target.x, target.y);
}

export function applyCameraControl(scene: PlaySceneContext, step: CameraControlStep): Promise<void> {
  const returning = step.mode === "return" || step.returnToPlayer;
  const zoom = step.zoom ?? (returning ? resolveMapCameraZoom(store.getCurrent().system, scene.map) : undefined);
  applyCameraZoom(scene, zoom);
  const generation = skipGeneration(scene.cameras.main);
  const interrupted = interruptGeneration(scene.cameras.main);
  const skipped = (): boolean => skipGeneration(scene.cameras.main) !== generation;
  // 건너뛰기로 팬이 잘렸으면 저장한 끝 상태를 화면에 바로 건다(배율·고정 위치). 건너뛰는 순간의 화면 새로 고침이 옛 상태로 돌려놓았다.
  const settleIfInterrupted = (): void => { if (interruptGeneration(scene.cameras.main) !== interrupted) applyStoredCameraState(scene); };
  const run = async (): Promise<void> => {
    if (step.mode === "follow") {
      followCameraTarget(scene, step.target);
      scene.session.camera = cameraState("follow", step);
      scene.syncRuntimeState();
      return;
    }
    if (returning) {
      scene.cameras.main.stopFollow();
      await panToTarget(scene, { kind: "player" }, step.durationMs, step.offsetX, step.offsetY, step.easing);
      if (skipped()) return;
      followCameraTarget(scene, { kind: "player" });
      scene.session.camera = { mode: "follow", target: { kind: "player" }, zoom: step.zoom };
      settleIfInterrupted();
      scene.syncRuntimeState();
      return;
    }
    scene.cameras.main.stopFollow();
    await panToTarget(scene, step.target, step.durationMs, step.offsetX, step.offsetY, step.easing);
    if (skipped()) return;
    scene.session.camera = cameraState("fixed", step);
    settleIfInterrupted();
    scene.syncRuntimeState();
  };
  const promise = run();
  if (!step.wait) {
    void promise;
    return Promise.resolve();
  }
  return promise;
}

function cameraState(mode: RuntimeCameraSessionState["mode"], step: CameraControlStep): RuntimeCameraSessionState {
  return {
    mode,
    target: step.target,
    offsetX: step.offsetX,
    offsetY: step.offsetY,
    zoom: step.zoom,
  };
}

function followCameraTarget(scene: PlaySceneContext, target: RuntimeCameraTarget): void {
  const followTarget = followObjectForTarget(scene, target);
  if (followTarget) {
    const camera = scene.cameras.main;
    // Phaser 의 startFollow 는 scrollX/Y 를 대상 좌표로 **하드 설정**한다(Camera.js §startFollow).
    // 이미 같은 대상을 따르는 중에 다시 부르면 0.2 러프가 죽고 화면이 대상 위치로 튄다. 이 함수는
    // refreshRuntimeSurfaces 를 거쳐 인터프리터 스텝마다 불리므로(실측: 대화 1회에 6번, 100ms
    // 병렬 이벤트면 초당 8번) 같은 대상이면 아무것도 하지 않는다.
    if (isFollowing(camera, followTarget)) {
      bumpPerfCounter(scene, "cameraRefollowsSkipped");
      return;
    }
    bumpPerfCounter(scene, "cameraRefollows");
    camera.startFollow(followTarget, true, 0.2, 0.2);
    return;
  }
  const resolved = resolveCameraTarget(scene, target);
  scene.cameras.main.stopFollow();
  scene.cameras.main.centerOn(resolved.x, resolved.y);
}

/**
 * 카메라가 지금 이 객체를 따르는가. Phaser 는 추적 대상을 `_follow` 에만 둔다(공개 getter 없음);
 * 없는 환경(테스트 스텁)에서는 모른다고 보고 startFollow 를 그대로 부른다.
 */
function isFollowing(camera: Phaser.Cameras.Scene2D.Camera, target: Phaser.GameObjects.Sprite): boolean {
  const current = (camera as unknown as { _follow?: unknown })._follow;
  return current !== undefined && current === target;
}

function followObjectForTarget(
  scene: PlaySceneContext,
  target: RuntimeCameraTarget
): Phaser.GameObjects.Sprite | null {
  if (target.kind === "player") return scene.player;
  if (target.kind === "event") return scene.eventSprites.get(target.eventId) ?? null;
  return null;
}

function panToTarget(
  scene: PlaySceneContext,
  target: RuntimeCameraTarget,
  durationMs: number,
  offsetX = 0,
  offsetY = 0,
  easing?: EasingName
): Promise<void> {
  const resolved = resolveCameraTarget(scene, target, offsetX, offsetY);
  return panCamera(scene.cameras.main, resolved.x, resolved.y, durationMs, easing);
}

function resolveCameraTarget(
  scene: PlaySceneContext,
  target: RuntimeCameraTarget,
  offsetX = 0,
  offsetY = 0
): { readonly x: number; readonly y: number } {
  if (target.kind === "player") return { x: scene.player.x + offsetX, y: scene.player.y + offsetY };
  if (target.kind === "position") {
    return { x: characterSpriteX(target.x, mapTileSize(scene.map)) + offsetX, y: characterSpriteY(target.y, mapTileSize(scene.map)) + offsetY };
  }
  const sprite = scene.eventSprites.get(target.eventId);
  if (sprite) return { x: sprite.x + offsetX, y: sprite.y + offsetY };
  const view = runtimeEventViewsForMap(store.getCurrent(), scene.map, scene.session, scene.eventPositions)
    .find((event) => event.event.id === target.eventId);
  // 스프라이트가 없는 이벤트로 팬할 때도 **몸 중앙**을 겨눈다. 앵커를 쓰면 3x3 골렘이
  // 화면 한쪽으로 밀린 채 멈춘다.
  if (view) return { x: footprintSpriteX(view.x, view.footprint, mapTileSize(scene.map)) + offsetX, y: characterSpriteY(view.y, mapTileSize(scene.map)) + offsetY };
  return { x: scene.player.x + offsetX, y: scene.player.y + offsetY };
}

/** 카메라 배율 범위의 정본은 @/project/cameraZoom 에 있다 — 저작 정규화와 같은 값을 봐야
 * 「저장은 됐는데 플레이에서는 다른 배율」이 안 생긴다. 범위는 **저작값**에만 건다. 맵 보기
 * 배율은 그 위에 곱해지는 보정이라 16px 맵의 3배처럼 상한을 넘을 수 있다.
 * `zoom` 이 없으면 저작값을 바꾸지 않고 현재 맵의 보기 배율만 다시 맞춘다. */
function applyCameraZoom(scene: PlaySceneContext, zoom: number | undefined): void {
  const camera = scene.cameras.main;
  if (zoom !== undefined && Number.isFinite(zoom) && zoom > 0) {
    // 도트 게임은 1 이상 소수 저작 배율을 정수로 맞춰 보인다(pixelSnappedCameraZoom). 맵 보기 배율은 아래에서 곱한다.
    const clamped = Math.min(CAMERA_ZOOM_LIMITS.max, Math.max(CAMERA_ZOOM_LIMITS.min, zoom));
    authoredZooms.set(camera, pixelSnappedCameraZoom(clamped, store.getCurrent()?.system));
  }
  const authored = authoredZooms.get(camera) ?? 1;
  const base = authored * runtimeMapViewZoom(scene);
  // 작은 방은 화면을 채우도록 정수 캔버스 배율까지 키운다. 연출이 멀리 보기(<1)를 걸었으면 그 뜻을 따른다.
  // 기본 배율이 이미 정수가 아니면(양쪽 전신 대화창 3.2배 등) 도트가 이미 고르지 않으니 맞춤도 소수까지 쓴다.
  const integerBase = Math.abs(base - Math.round(base)) < 1e-6;
  // 채우기는 프로젝트가 켰을 때만(system.smallMapFill, 생략 = 끔 — project/smallMapFill.ts). 끄면 작은 맵은 원래 크기로 가운데에 놓인다.
  const fill = authored >= 1 && resolveSmallMapFill(store.getCurrent());
  const next = fill ? Math.max(base, smallMapFillZoom(camera, scene.map, { integer: integerBase, base })) : base;
  if (camera.zoom !== next) camera.setZoom(next);
  syncRuntimeCameraBounds(camera, scene.map);
}

/** `easing` 생략 = 일정하게(Linear) — 저장된 옛 명령의 움직임은 그대로다. */
export function panCamera(
  camera: Phaser.Cameras.Scene2D.Camera,
  x: number,
  y: number,
  durationMs: number,
  easing?: EasingName,
): Promise<void> {
  return new Promise((resolve) => {
    const duration = Math.max(0, Math.round(durationMs));
    if (duration === 0) {
      camera.centerOn(x, y);
      resolve();
      return;
    }
    camera.once("camerapancomplete", () => resolve());
    camera.pan(x, y, duration, phaserEaseName(easing), true);
  });
}
