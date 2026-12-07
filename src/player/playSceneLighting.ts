import type Phaser from "phaser";
import { mapTileSize } from "@/project/tileGeometry";
import { PLAY_RESOLUTION } from "@/player/playResolution";
import { followerPositions } from "@/project/followers";
import {
  advanceLightingAmbientTransition,
  ensureLightingState,
  LIGHTING_FIXED_STEP_MS,
  normalizeLightingState,
  setSessionLighting,
  type LightTilePosition,
} from "@/project/lightingRules";
import {
  drawLightingMask,
  lightingGradientParams,
  lightingMaskSignature,
} from "@/player/lighting";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import type { LightSource, LightSourceAnchor } from "@/project/types";
import { store } from "@/project/store";
import { isPassable, tileAt } from "@/project/collision";
import { passageMarkForTile } from "@/project/tilesetPassage";
import { isWaterTagged } from "@/project/vehicles";
import { resolvePostFx } from "@/project/postFx";
import { runtimeEventViewById } from "@/project/runtimeEventState"
import { reliefBottomInsetPx, reliefTopOverhangPx } from "@/player/playSceneRelief";
import { transitLightSources } from "@/player/playSceneTransit";
import { normalizeVisualTopOverhangPx } from "@/project/mapVisualBounds";

const LIGHTING_MASK_TEXTURE_KEY = "__oprn_lighting_mask";

export function resetLightingTransition(scene: PlaySceneContext): void {
  scene.lightingTransition = null;
  scene.lightingMaskSignature = "";
  resolveLightingWaiters(scene);
}

export function installLightingLayer(scene: PlaySceneContext): void {
  if (scene.lightingOverlayImage && scene.lightingMaskTexture) return;
  const camera = scene.cameras.main;
  const texture = scene.textures.exists(LIGHTING_MASK_TEXTURE_KEY)
    ? (scene.textures.get(LIGHTING_MASK_TEXTURE_KEY) as Phaser.Textures.CanvasTexture)
    : scene.textures.createCanvas(
        LIGHTING_MASK_TEXTURE_KEY,
        camera.width || PLAY_RESOLUTION.width,
        camera.height || PLAY_RESOLUTION.height,
      );
  if (!texture) return;
  const overlay = scene.add.image(0, 0, LIGHTING_MASK_TEXTURE_KEY);
  overlay.setOrigin(0, 0);
  overlay.setScrollFactor(0);
  overlay.setDepth(900_000);
  overlay.setVisible(false);
  scene.lightingOverlayImage = overlay;
  scene.lightingMaskTexture = texture;
  scene.lightingMaskSignature = "";
  scene.lightingClockMs = 0;
  scene.lightingFixedAccumulatorMs = 0;
  scene.lightingTransition = null;
  scene.lightingTransitionWaiters = [];
  const cleanup = (): void => {
    resetLightingTransition(scene);
    scene.lightingOverlayImage = undefined;
    scene.lightingMaskTexture = undefined;
    scene.lightingOverlayBlend = undefined;
  };
  scene.events?.once("shutdown", cleanup);
  scene.events?.once("destroy", cleanup);
}

export function updateLighting(scene: PlaySceneContext, deltaMs: number): void {
  installLightingLayer(scene);
  const steps = advanceFixedClock(scene, deltaMs);
  if (scene.lightingTransition) {
    for (let index = 0; index < steps && scene.lightingTransition; index += 1) {
      const next = advanceLightingAmbientTransition(scene.lightingTransition, LIGHTING_FIXED_STEP_MS);
      setSessionLighting(scene.session, { ambient: next.ambient, color: next.color });
      if (next.done) {
        setSessionLighting(scene.session, {
          ambient: scene.lightingTransition.toAmbient,
          color: scene.lightingTransition.toColor,
        });
        scene.lightingTransition = null;
        resolveLightingWaiters(scene);
      }
    }
  }
  syncLightingLayer(scene);
}

export function syncLightingLayer(scene: PlaySceneContext): void {
  installLightingLayer(scene);
  const overlay = scene.lightingOverlayImage;
  const texture = scene.lightingMaskTexture;
  if (!overlay || !texture) return;

  const lighting = ensureLightingState(scene.session);
  // 어둠이 0 이면 오버레이가 숨는다. 마스크를 다시 그릴 이유가 없다 — 카메라가 움직일 때마다
  // 광원 좌표가 바뀌어 서명이 매 프레임 달라지고, 그때마다 캔버스 전체를 지우고 텍스처를 올렸다.
  if (!(lighting.ambient > 0)) {
    if (overlay.visible) overlay.setVisible(false);
    scene.lightingMaskSignature = "";
    return;
  }
  const camera = scene.cameras.main;
  const project = store.getCurrent();
  const postFx = resolvePostFx(scene.map?.postFx, project?.system?.postFx);
  const map = scene.map;
  const isOpaqueTile = postFx.wallOcclusion && map && project
    ? (tx: number, ty: number): boolean => {
      if (tx < 0 || ty < 0 || tx >= map.width || ty >= map.height) return true;
      if (isPassable(project, map, tx, ty)) return false;
      // 물 바닥 위에 막힌 상층 벽(2~4층, ★ 제외)이 놓였으면 수면 예외를 주지 않고 빛을 차단한다.
      const tileset = project.tilesets[map.tilesetId];
      if (tileset) {
        const cell = tileAt(map, tx, ty);
        const upperLayers = [cell.layers[3], cell.upper, cell.layers[1]];
        for (const tid of upperLayers) {
          if (tid < 0 || tid >= tileset.passability.length) continue;
          if (passageMarkForTile(tileset, tid) === "star") continue;
          const p = tileset.passability[tid];
          if (p) {
            if (!(p.up || p.down || p.left || p.right)) return true;
            break;
          }
        }
      }
      // 강·호수·분수 및 낮은 가구·소품(의자·탁자·책상·벤치·가로등·등불·울타리·화분·표지판)은 빛이 넘어 지나간다(45° 삼각 그림자 쐐기 방지).
      if (isWaterTagged(project, map, tx, ty)) return false;
      if (tileset) {
        const cell = tileAt(map, tx, ty);
        const meta = tileset.tileMeta as unknown as readonly ({ label?: string; tags?: readonly string[] } | undefined)[] | undefined;
        const lowPropRe = /(?:의자|벤치|걸상|스툴|탁자|테이블|책상|카운터|분수|가로등|등불|랜턴|촛대|울타리|펜스|화분|꽃|표지판|간판|안내판|자판기|쓰레기통|chair|bench|stool|table|desk|counter|fountain|lamp|lantern|fence|flower|sign|vending)/iu;
        for (const tid of [cell.layers[3], cell.upper, cell.layers[1], cell.lower]) {
          if (tid < 0 || !meta?.[tid]) continue;
          const label = meta[tid]?.label ?? "";
          const tags = (meta[tid]?.tags ?? []).join(" ");
          if (lowPropRe.test(`${label} ${tags}`)) return false;
        }
      }
      return true;
    }
    : undefined;
  const transitLights = transitLightSources(scene, isOpaqueTile);
  const transitAnchors = transitLights.length > 0
    ? new Map(transitLights.map((entry) => [entry.source.id, entry.anchor]))
    : null;
  const effectiveLighting = transitLights.length > 0
    ? { ...lighting, sources: [...lighting.sources, ...transitLights.map((entry) => entry.source)] }
    : lighting;
  const params = lightingGradientParams(effectiveLighting, {
    viewportWidth: camera.width || PLAY_RESOLUTION.width,
    viewportHeight: camera.height || PLAY_RESOLUTION.height,
    tileSize: mapTileSize(scene.map),
    cameraX: camera.worldView?.x ?? camera.scrollX,
    cameraY: camera.worldView?.y ?? camera.scrollY,
    zoom: camera.zoom,
    timeMs: scene.lightingClockMs ?? 0,
    resolveAnchor: (anchor, source) => transitAnchors?.get(source.id) ?? resolveLightAnchor(scene, anchor, source),
    mapBounds: mapWorldBounds(scene),
    darkMargin: scene.map?.background?.showInEmptyCells === true,
    bleed: shakeBleedPx(camera),
    ...(isOpaqueTile ? { isOpaqueTile } : {}),
  });
  const bleed = params.bleed ?? 0;
  const resized = texture.width !== params.width || texture.height !== params.height;
  if (resized) {
    texture.setSize(params.width, params.height);
    overlay.setSizeToFrame();
  }
  // 오버레이는 화면 고정(scrollFactor 0)이어도 카메라 줌을 받는다 — 화면 크기 마스크가 화면 가운데를 축으로 줌 배만큼 커져,
  // 줌 3·6 맵(폴른 스타 서리여울·하늘 탑)에서 불빛이 3·6배로 부풀고 「캄캄하다」는 밤이 환했다(2026-10-31).
  // 날씨·맵 배경 층(playSceneWeather·playSceneMapBackground)과 같이 줌을 되돌려 화면 px 그대로 덮는다.
  const zoom = Number.isFinite(camera.zoom) && camera.zoom > 0 ? camera.zoom : 1;
  // 흔들리는 동안에는 네 변으로 bleed 만큼 넓은 막을 같은 가운데에 둔다.
  overlay.setPosition(((params.width - bleed * 2) / 2) * (1 - 1 / zoom) - bleed / zoom, ((params.height - bleed * 2) / 2) * (1 - 1 / zoom) - bleed / zoom);
  overlay.setDisplaySize(params.width / zoom, params.height / zoom);
  const signature = lightingMaskSignature(params);
  if (!resized && signature === scene.lightingMaskSignature) return;

  drawLightingMask(texture.canvas, params);
  texture.refresh();
  // 곱하기 막 — 마스크(색 M, 진하기 A)를 화면에 곱한다: 결과 = 화면·(1−A+M·A). WebGL·Canvas 둘 다 같은 식이다.
  const blendMode = params.blend === "multiply" ? "MULTIPLY" : "NORMAL";
  if (scene.lightingOverlayBlend !== blendMode) {
    overlay.setBlendMode(blendMode);
    scene.lightingOverlayBlend = blendMode;
  }
  overlay.setVisible(params.ambient > 0);
  scene.lightingMaskSignature = signature;
}

export function applyLightingStep(
  scene: PlaySceneContext,
  step: { readonly ambient: number; readonly color?: string; readonly transitionMs: number }
): Promise<void> {
  installLightingLayer(scene);
  const current = normalizeLightingState(scene.session.lighting);
  const durationMs = Math.max(0, Math.round(step.transitionMs));
  if (durationMs <= 0) {
    setSessionLighting(scene.session, { ambient: step.ambient, color: step.color });
    scene.lightingTransition = null;
    resolveLightingWaiters(scene);
    syncLightingLayer(scene);
    return Promise.resolve();
  }
  scene.lightingTransition = {
    fromAmbient: current.ambient,
    toAmbient: normalizeLightingState({ ambient: step.ambient, color: step.color, sources: current.sources }).ambient,
    fromColor: current.color,
    toColor: step.color,
    durationMs,
    elapsedMs: 0,
  };
  syncLightingLayer(scene);
  return new Promise((resolve) => {
    scene.lightingTransitionWaiters.push(resolve);
  });
}

/** 맵이 그려지는 세계 사각(북쪽 돌출 포함) — 어둠 막은 이 안에만 칠한다. */
/**
 * 카메라가 흔들리는 동안 화면이 밀릴 수 있는 최대 폭(화면 px). Phaser 는 흔들림을 보기 행렬에 얹어 화면 고정 층(scrollFactor 0)도 함께 민다 —
 * 밀림은 세기 × 화면 크기 × 배율² 이다(playSceneMapCommands.shakeCamera 주석). 흔들림이 없으면 0.
 */
function shakeBleedPx(camera: Phaser.Cameras.Scene2D.Camera): number {
  const shake = camera.shakeEffect;
  if (!shake?.isRunning) return 0;
  const zoom = Number.isFinite(camera.zoom) && camera.zoom > 0 ? camera.zoom : 1;
  const width = camera.width || PLAY_RESOLUTION.width;
  const height = camera.height || PLAY_RESOLUTION.height;
  const reach = Math.max((shake.intensity?.x ?? 0) * width, (shake.intensity?.y ?? 0) * height) * zoom * zoom;
  return reach > 0 ? Math.min(Math.ceil(reach) + 2, Math.round(Math.max(width, height) / 2)) : 0;
}

function mapWorldBounds(scene: PlaySceneContext): { x: number; y: number; width: number; height: number } | undefined {
  const map = scene.map;
  if (!map) return undefined;
  const tile = mapTileSize(map);
  const overhang = Math.max(reliefTopOverhangPx(map, tile), normalizeVisualTopOverhangPx(map.visualTopOverhangPx) ?? 0);
  const bottomInset = reliefBottomInsetPx(map, tile);
  return { x: 0, y: -overhang, width: map.width * tile, height: Math.max(tile, map.height * tile + overhang - bottomInset) };
}

function advanceFixedClock(scene: PlaySceneContext, deltaMs: number): number {
  scene.lightingFixedAccumulatorMs = (scene.lightingFixedAccumulatorMs ?? 0) + Math.max(0, deltaMs);
  let steps = 0;
  while (scene.lightingFixedAccumulatorMs >= LIGHTING_FIXED_STEP_MS) {
    scene.lightingFixedAccumulatorMs -= LIGHTING_FIXED_STEP_MS;
    scene.lightingClockMs = (scene.lightingClockMs ?? 0) + LIGHTING_FIXED_STEP_MS;
    steps += 1;
  }
  return steps;
}

function resolveLightingWaiters(scene: PlaySceneContext): void {
  const waiters = scene.lightingTransitionWaiters.splice(0);
  for (const resolve of waiters) resolve();
}

function resolveLightAnchor(
  scene: PlaySceneContext,
  anchor: LightSourceAnchor,
  source: LightSource
): LightTilePosition | undefined {
  if (anchor === "player") {
    // 숨은 동안(도구함·커튼 뒤) 주인공 손전등 부채꼴은 꺼진다 — 숨은 자리에서 복도로 빛이 새어 나가 「숨었다」가 안 읽혔다
    // (2026-10-31 「이상 없음」 첫 숨기 녹화). 발밑의 작은 둥근 빛은 그대로 둔다.
    if (source.cone && scene.session.horror?.hiding) return undefined;
    const at = spriteToTilePosition(scene.player, mapTileSize(scene.map));
    return source.cone ? { ...at, facing: scene.facing } : at;
  }
  if ("eventId" in anchor) {
    const eventSprite = scene.eventSprites.get(anchor.eventId);
    if (eventSprite) {
      // 이벤트에 붙은 빛은 그 몸을 따른다 — 몸이 흐려지면(changeOpacity) 같이 흐려지고, 숨기면 꺼진다.
      // 예전에는 자리만 따라가 몸이 사라진 뒤에도 등불만 남아 떠 있었다(폴른 스타 2막 숲 어귀, 독립 검수 2026-11-01).
      const fade = eventSprite.visible === false ? 0 : Math.max(0, Math.min(1, eventSprite.alpha ?? 1));
      if (fade <= 0.01) return undefined;
      const at = { ...spriteToTilePosition(eventSprite, mapTileSize(scene.map)), ...(fade < 1 ? { fade } : {}) };
      if (!source.cone) return at;
      // 부채꼴 빛(경비 등불 시야)은 그 이벤트가 지금 보는 쪽으로 — 순찰하며 돌아서면 빛도 같이 돈다(시야 판정 npcSeesPoint 와 같은 방향).
      const facing = scene.autonomousNPCs.get(anchor.eventId)?.facing
        ?? runtimeEventViewById(store.getCurrent(), scene.map, scene.session, scene.eventPositions, anchor.eventId)?.direction;
      return facing ? { ...at, facing } : at;
    }
    const project = store.getCurrent();
    const follower = followerPositions(scene.session, project.system.companions, { project, map: scene.map }).find((entry) =>
      entry.follower.eventId === anchor.eventId || entry.follower.name === anchor.eventId
    );
    if (follower) return { x: follower.x, y: follower.y };
    // 그 id 하나만 뷰로 만든다 — 광원마다 맵 전체 이벤트 뷰를 만들면 광원 수 × 이벤트 수가 매 프레임 든다.
    const view = runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, anchor.eventId);
    // 지금 페이지가 투명(graphic.transparent)이거나 맞는 페이지가 없는 이벤트는 몸이 없다 — 빛도 없다.
    // 지운 이벤트(eraseEvent)는 뷰가 없어 이미 꺼진다. 그림 없이 놓인 표식 이벤트(투명 표시 없음)는 예전처럼 그 자리에서 빛난다.
    if (view?.transparent) return undefined;
    // 스프라이트가 없으면 뷰에서 몸 중앙을 계산한다 — spriteToTilePosition 과 같은 좌표계다
    // (중앙 타일 인덱스). Y 는 발밑이 곧 앵커라 그대로다.
    return view
      ? { x: view.bodyRect.left + view.footprint.width / 2 - 0.5, y: view.y, ...(source.cone && view.direction ? { facing: view.direction } : {}) }
      : undefined;
  }
  return { x: anchor.x, y: anchor.y };
}

function spriteToTilePosition(sprite: Phaser.GameObjects.Sprite, tileSize: number): LightTilePosition {
  const centerX = sprite.x;
  const centerY = sprite.y - tileSize / 2;
  return {
    x: centerX / tileSize - 0.5,
    y: centerY / tileSize - 0.5,
  };
}
