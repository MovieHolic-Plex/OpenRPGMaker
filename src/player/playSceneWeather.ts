import { renderRainBuffer, WEATHER_MAX_PARTICLES } from "./weather/rainBuffer";
import { resolveMapWeather } from "@/player/weather/weatherModel";
import { syncAtmosphere } from "./playSceneAtmosphere";
import { syncWindowSunbeams } from "./playSceneWindowSunbeams";
import { getAudioEngine } from "@/player/audio";
import type Phaser from "phaser";
import { ensureFogTexture, FOG_BAKE_ROWS_PER_FRAME } from "@/player/weather/fogTexture";
import { PLAY_RESOLUTION } from "@/player/playResolution";
import { runtimePixelDensity } from "@/player/runtimeViewScale";
import type { StepResult } from "@/player/interpreter";
import { ensureM2Runtime } from "@/player/interpreter/m2RuntimeState";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import {
  advanceWeatherTransition,
  fogOpacity,
  isWeatherActive,
  normalizeWeatherParams,
  parseWeather,
  sampleAshParticles,
  sampleFireflies,
  sampleMeteorShower,
  samplePetalParticles,
  sampleSunbeams,
  stormFlashOpacity,
  weatherEffectKind,
  weatherParticleCount,
  weatherToRuntimeString,
  type ExtendedWeatherKind,
  type WeatherOverlayPreset,
  type WeatherParams,
  type WeatherTransition,
} from "@/player/weather/weatherModel";
import type { PlaySessionLike } from "@/project/sessionRuntimeTypes"
import { mapTileSize } from "@/project/tileGeometry";

const WEATHER_DEPTH = 800_000;
const WEATHER_FIXED_STEP_MS = 16;
const MAX_PARTICLES = WEATHER_MAX_PARTICLES;

export type WeatherRenderPlan = {
  readonly active: boolean;
  readonly kind: WeatherParams["kind"];
  readonly overlay?: WeatherOverlayPreset;
  readonly effectiveKind: ExtendedWeatherKind;
  readonly particleCount: number;
  readonly fogOpacity: number;
  readonly stormFlashOpacity: number;
};

/** Pure render contract shared by Phaser drawing and focused tests. */
export function weatherRenderPlan(
  params: WeatherParams,
  timeMs: number,
  maxParticles = MAX_PARTICLES,
): WeatherRenderPlan {
  return {
    active: isWeatherActive(params),
    kind: params.kind,
    ...(params.overlay ? { overlay: params.overlay } : {}),
    effectiveKind: weatherEffectKind(params),
    particleCount: weatherParticleCount(params, maxParticles),
    fogOpacity: fogOpacity(params),
    stormFlashOpacity: stormFlashOpacity(params, timeMs),
  };
}

export function installWeatherLayer(scene: PlaySceneContext): void {
  if (scene.weatherLayer && scene.weatherGraphics) return;
  const layer = scene.add.container(0, 0);
  layer.setDepth(WEATHER_DEPTH);
  layer.setScrollFactor(0);
  const graphics = scene.add.graphics();
  graphics.setScrollFactor(0);
  layer.add(graphics);
  scene.weatherLayer = layer;
  scene.weatherGraphics = graphics;
  scene.weatherMistLayers = undefined;
  scene.weatherDrawSignature = undefined;
  scene.events.once("shutdown", () => {
    getAudioEngine().weather.stop();
    scene.weatherLayer = undefined;
    scene.weatherGraphics = undefined;
    scene.weatherMistLayers = undefined;
  });
  scene.weatherClockMs = 0;
  scene.weatherFixedAccumulatorMs = 0;
  scene.weatherDisplayed = parseWeather(scene.session.m2Runtime?.screen.weather);
  scene.weatherTargetSignature = weatherSignature(scene.weatherDisplayed);
  scene.weatherTransition = null;
}

export function updateWeather(scene: PlaySceneContext, deltaMs: number): void {
  installWeatherLayer(scene);
  advanceWeatherClock(scene, deltaMs);
  if (scene.weatherTransition) {
    const next = advanceWeatherTransition(scene.weatherTransition, Math.max(0, deltaMs));
    scene.weatherDisplayed = next.params;
    if (next.done) scene.weatherTransition = null;
  }
  syncWeatherLayer(scene);
}

export function applyWeatherStep(
  scene: PlaySceneContext,
  step: Extract<StepResult, { kind: "setWeather" }>
): void {
  installWeatherLayer(scene);
  const existing = parseWeather(scene.session.m2Runtime?.screen.weather);
  const resolvedKind: ExtendedWeatherKind =
    step.weather === "none" && step.intensity > 0 && existing.overlay
      ? existing.overlay
      : (step.weather as ExtendedWeatherKind);
  setSceneWeatherPreset(scene, resolvedKind, step.intensity, step.transitionMs);
}

/**
 * Set any classic WeatherKind OR atmospheric overlay preset (`"sunbeams" | "ash" | "fireflies"`)
 * directly on the active PlayScene with optional smooth transition.
 */
export function setSceneWeatherPreset(
  scene: PlaySceneContext,
  preset: ExtendedWeatherKind,
  intensity = 0.65,
  transitionMs = 0,
): void {
  installWeatherLayer(scene);
  const target = normalizeWeatherParams({ kind: preset, intensity });
  ensureM2Runtime(scene.session).screen.weather = weatherToRuntimeString(target);
  const clampedMs = Math.max(0, Math.round(transitionMs));
  scene.weatherTargetSignature = weatherSignature(target);
  if (clampedMs <= 0) {
    scene.weatherDisplayed = target;
    scene.weatherTransition = null;
    syncWeatherLayer(scene);
    return;
  }
  scene.weatherTransition = {
    from: scene.weatherDisplayed ?? parseWeather(undefined),
    to: target,
    durationMs: clampedMs,
    elapsedMs: 0,
  } satisfies WeatherTransition;
  syncWeatherLayer(scene);
}

export function syncWeatherLayer(scene: PlaySceneContext): void {
  installWeatherLayer(scene);
  const target = parseWeather(scene.session.m2Runtime?.screen.weather);
  const targetSignature = weatherSignature(target);
  if (targetSignature !== scene.weatherTargetSignature && !scene.weatherTransition) {
    scene.weatherDisplayed = target;
    scene.weatherTargetSignature = targetSignature;
  }
  const displayed = resolveMapWeather(scene.weatherDisplayed ?? target, scene.map.climate);
  const audio = getAudioEngine();
  audio.weather.update(displayed, scene.weatherClockMs ?? 0, audio.isUnlocked());
  renderWeather(scene, displayed);
  syncAtmosphere(scene);
  syncWindowSunbeams(scene);
}

export function weatherKindFromSession(session: PlaySessionLike): WeatherParams["kind"] {
  return parseWeather(session.m2Runtime?.screen.weather).kind;
}

export function deterministicStormFlashOpacity(params: WeatherParams, timeMs: number): number {
  return stormFlashOpacity(params, timeMs);
}

function advanceWeatherClock(scene: PlaySceneContext, deltaMs: number): void {
  scene.weatherFixedAccumulatorMs = (scene.weatherFixedAccumulatorMs ?? 0) + Math.max(0, deltaMs);
  while (scene.weatherFixedAccumulatorMs >= WEATHER_FIXED_STEP_MS) {
    scene.weatherFixedAccumulatorMs -= WEATHER_FIXED_STEP_MS;
    scene.weatherClockMs = (scene.weatherClockMs ?? 0) + WEATHER_FIXED_STEP_MS;
  }
}

function renderWeather(scene: PlaySceneContext, params: WeatherParams): void {
  const graphics = scene.weatherGraphics;
  const layer = scene.weatherLayer;
  if (!graphics || !layer) return;
  const plan = weatherRenderPlan(params, scene.weatherClockMs ?? 0);
  const canvasWidth = scene.cameras.main.width || PLAY_RESOLUTION.width;
  const canvasHeight = scene.cameras.main.height || PLAY_RESOLUTION.height;
  // Cancel camera zoom for this screen-space effect, including zoom-out edges, and draw in
  // logical pixels so drops keep their size when the canvas runs at a higher pixel density.
  const zoom = scene.cameras.main.zoom || 1;
  const density = runtimePixelDensity(scene);
  // 입자 그림은 날씨 시계(16ms 고정 걸음)·날씨·화면 크기·줌·밀도로만 정해진다. 모두 같으면 지난 프레임
  // 그림이 그대로 맞으므로 Graphics 를 비우고 180개를 다시 그리지 않는다(주사율이 60Hz 보다 높거나
  // 날씨가 꺼진 동안 매 프레임 헛그리기를 막는다). 안개는 층 위치만 옮기므로 아래에서 그대로 갱신한다.
  const cam = scene.cameras?.main;
  const effectiveKind = plan.effectiveKind;
  const hasSkyVoid = effectiveKind === "meteor" && mapHasOpenSkyVoid(scene.map);
  const scrollKey = hasSkyVoid && cam?.worldView ? `@${Math.round(cam.worldView.x)},${Math.round(cam.worldView.y)}` : "";
  const signature = `${effectiveKind}:${params.intensity}:${scene.weatherClockMs ?? 0}:${canvasWidth}x${canvasHeight}:${zoom}:${density}${scrollKey}`;
  if (effectiveKind !== "fog" && signature === scene.weatherDrawSignature) return;
  scene.weatherDrawSignature = signature;
  if (!plan.active || (effectiveKind !== "rain" && effectiveKind !== "storm")) graphics.clear();
  layer.setVisible(plan.active);
  // 맵 상단에 빈 하늘 띠(lowerTiles < 0)가 저작된 장면에서만 유성 층을 어둠 오버레이 바로 위(900_001)에 두고,
  // 그 외 모든 맵·날씨(안개·비·폭풍·없음 포함)에서는 항상 기본 WEATHER_DEPTH 로 복원한다.
  layer.setDepth?.(hasSkyVoid ? 900_001 : WEATHER_DEPTH);
  for (const mist of scene.weatherMistLayers ?? []) mist.setVisible(plan.active && effectiveKind === "fog");
  if (!plan.active) return;
  const width = canvasWidth / density;
  const height = canvasHeight / density;
  layer.setPosition(canvasWidth / 2 * (1 - 1 / zoom), canvasHeight / 2 * (1 - 1 / zoom));
  layer.setScale(density / zoom);
  if (effectiveKind === "fog") {
    renderFog(scene, params, width, height, scene.weatherClockMs ?? 0);
    return;
  }
  if (effectiveKind === "rain" || effectiveKind === "storm") {
    renderRainBuffer(graphics, params, width, height, scene.weatherClockMs ?? 0);
    return;
  }
  if (effectiveKind === "meteor") {
    renderMeteor(scene, graphics, params, width, height, scene.weatherClockMs ?? 0, hasSkyVoid);
    return;
  }
  if (effectiveKind === "petals") {
    renderPetals(graphics, params, width, height, scene.weatherClockMs ?? 0);
    return;
  }
  if (effectiveKind === "sunbeams") {
    renderSunbeams(graphics, params, width, height, scene.weatherClockMs ?? 0);
    return;
  }
  if (effectiveKind === "ash") {
    renderAsh(graphics, params, width, height, scene.weatherClockMs ?? 0);
    return;
  }
  if (effectiveKind === "fireflies") {
    renderFireflies(graphics, params, width, height, scene.weatherClockMs ?? 0);
    return;
  }
  renderPrecipitation(graphics, params, width, height, scene.weatherClockMs ?? 0);
  if (plan.stormFlashOpacity > 0) {
    graphics.fillStyle(0xffffff, plan.stormFlashOpacity);
    graphics.fillRect(0, 0, width, height);
  }
}

/** 맵 맨 윗줄의 절반 이상이 빈 하늘 타일(lowerTiles < 0)로 저작된 장면인지 확인한다. 일반 맵의 유성 날씨는 건드리지 않는다. */
function mapHasOpenSkyVoid(map: PlaySceneContext["map"] | undefined): boolean {
  if (!map || map.width <= 0 || map.height <= 0 || !Array.isArray(map.lowerTiles)) return false;
  let emptyTop = 0;
  for (let x = 0; x < map.width; x++) {
    if ((map.lowerTiles[x] ?? 0) < 0) emptyTop++;
  }
  return emptyTop * 2 >= map.width;
}

function renderMeteor(
  scene: PlaySceneContext,
  graphics: Phaser.GameObjects.Graphics,
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
  hasSkyVoid: boolean,
): void {
  const { streaks, twinkles } = sampleMeteorShower(params, width, height, timeMs, MAX_PARTICLES);
  if (!hasSkyVoid) {
    for (const star of twinkles) {
      const arm = star.radius * 2.1;
      graphics.lineStyle(0.7, star.color, star.alpha * 0.55);
      graphics.lineBetween(star.x - arm, star.y, star.x + arm, star.y);
      graphics.lineBetween(star.x, star.y - arm, star.x, star.y + arm);
      graphics.fillStyle(star.color, star.alpha);
      graphics.fillCircle(star.x, star.y, star.radius * 0.65);
    }
    for (const m of streaks) {
      const midX = m.headX + (m.tailX - m.headX) * 0.45;
      const midY = m.headY + (m.tailY - m.headY) * 0.45;
      graphics.lineStyle(m.width * 1.9, m.glowColor, m.alpha * 0.28);
      graphics.lineBetween(m.tailX, m.tailY, m.headX, m.headY);
      graphics.lineStyle(m.width, m.color, m.alpha * 0.85);
      graphics.lineBetween(midX, midY, m.headX, m.headY);
      graphics.fillStyle(m.glowColor, m.alpha * 0.35);
      graphics.fillCircle(m.headX, m.headY, m.width * 2.1);
      graphics.fillStyle(0xffffff, m.alpha);
      graphics.fillCircle(m.headX, m.headY, m.width * 0.95);
    }
    return;
  }
  const map = scene.map;
  const worldView = scene.cameras?.main?.worldView;
  const tileSize = mapTileSize(map);
  const isSkyPoint = (sx: number, sy: number, padPx = 0): boolean => {
    if (!map || !worldView || worldView.width <= 0 || worldView.height <= 0) return true;
    const check = (px: number, py: number): boolean => {
      const wx = worldView.x + (px / width) * worldView.width;
      const wy = worldView.y + (py / height) * worldView.height;
      if (wy < 0) return true;
      const tx = Math.floor(wx / tileSize);
      const ty = Math.floor(wy / tileSize);
      if (tx < 0 || tx >= map.width || ty >= map.height) return false;
      const idx = ty * map.width + tx;
      return (map.lowerTiles[idx] ?? 0) < 0 && (map.upperTiles[idx] ?? -1) < 0;
    };
    if (!check(sx, sy)) return false;
    if (padPx > 0) {
      return check(sx - padPx, sy) && check(sx + padPx, sy) && check(sx, sy - padPx) && check(sx, sy + padPx);
    }
    return true;
  };

  const skyScale = hasSkyVoid && width > 480 ? Math.min(2.2, width / 420) : 1;
  for (const star of twinkles) {
    const sx = star.x;
    const sy = hasSkyVoid && width > 480 ? star.y * 0.28 : star.y;
    const radius = star.radius * (hasSkyVoid && width > 480 ? 1.35 : 1);
    const arm = radius * 2.1;
    if (!isSkyPoint(sx, sy, Math.max(3, arm + 2))) continue;
    graphics.lineStyle(0.7, star.color, star.alpha * 0.55);
    graphics.lineBetween(sx - arm, sy, sx + arm, sy);
    graphics.lineBetween(sx, sy - arm, sx, sy + arm);
    graphics.fillStyle(star.color, star.alpha);
    graphics.fillCircle(sx, sy, radius * 0.65);
  }
  for (const m of streaks) {
    let headX = m.headX;
    let headY = hasSkyVoid && width > 480 ? m.headY * 0.30 : m.headY;
    let tailX = headX + (m.tailX - m.headX) * skyScale;
    let tailY = headY + (m.tailY - m.headY) * (hasSkyVoid && width > 480 ? skyScale * 0.55 : 1);
    if (hasSkyVoid) {
      // 하늘 타일 바깥(풀·암반)에 별똥별이 겹치지 않도록 월드 좌표에서 연속 하늘 구간만 잘라 낸다.
      const steps = 16;
      let firstSky = -1;
      let lastSky = -1;
      for (let s = 0; s <= steps; s++) {
        const t = s / steps;
        const px = tailX + (headX - tailX) * t;
        const py = tailY + (headY - tailY) * t;
        if (isSkyPoint(px, py, 3)) {
          if (firstSky < 0) firstSky = t;
          lastSky = t;
        } else if (firstSky >= 0) {
          break;
        }
      }
      if (firstSky < 0 || lastSky - firstSky < 0.25) continue;
      const origTailX = tailX;
      const origTailY = tailY;
      const origHeadX = headX;
      const origHeadY = headY;
      tailX = origTailX + (origHeadX - origTailX) * firstSky;
      tailY = origTailY + (origHeadY - origTailY) * firstSky;
      headX = origTailX + (origHeadX - origTailX) * lastSky;
      headY = origTailY + (origHeadY - origTailY) * lastSky;
    }
    const dx = headX - tailX;
    const dy = headY - tailY;
    const len = Math.hypot(dx, dy) || 1;
    const nx = -dy / len;
    const ny = dx / len;
    const drawTaperedTail = (fracStart: number, halfWidth: number, color: number, alpha: number) => {
      const sx = headX - dx * fracStart;
      const sy = headY - dy * fracStart;
      graphics.fillStyle(color, alpha);
      graphics.beginPath();
      graphics.moveTo(sx, sy);
      graphics.lineTo(headX + nx * halfWidth, headY + ny * halfWidth);
      graphics.lineTo(headX - nx * halfWidth, headY - ny * halfWidth);
      graphics.closePath();
      graphics.fillPath();
    };
    drawTaperedTail(1.0, m.width * 1.45, m.glowColor, Math.min(1, m.alpha * 0.26));
    drawTaperedTail(0.72, m.width * 0.85, m.color, Math.min(1, m.alpha * 0.58));
    drawTaperedTail(0.38, m.width * 0.48, 0xffffff, Math.min(1, m.alpha * 0.92));
    graphics.fillStyle(m.glowColor, Math.min(1, m.alpha * 0.36));
    graphics.fillCircle(headX, headY, m.width * 1.65);
    graphics.fillStyle(0xffffff, Math.min(1, m.alpha));
    graphics.fillCircle(headX, headY, m.width * 0.8);
    const flare = m.width * 2.5;
    if (!hasSkyVoid || isSkyPoint(headX, headY, flare + 1)) {
      graphics.lineStyle(0.7, 0xffffff, Math.min(1, m.alpha * 0.85));
      graphics.lineBetween(headX - flare, headY, headX + flare, headY);
      graphics.lineBetween(headX, headY - flare, headX, headY + flare);
    }
  }
}

function renderPetals(
  graphics: Phaser.GameObjects.Graphics,
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
): void {
  const petals = samplePetalParticles(params, width, height, timeMs, MAX_PARTICLES);
  for (const p of petals) {
    const cos = Math.cos(p.angle);
    const sin = Math.sin(p.angle);
    const dx = p.radiusX * cos;
    const dy = p.radiusX * sin;
    const px = -p.radiusY * sin;
    const py = p.radiusY * cos;
    if (p.depth > 0.62) {
      graphics.fillStyle(p.color, p.alpha * 0.2);
      graphics.fillCircle(p.x, p.y, p.radiusX * 1.45);
    }
    graphics.fillStyle(p.color, p.alpha);
    graphics.beginPath();
    graphics.moveTo(p.x + dx, p.y + dy);
    graphics.lineTo(p.x + px, p.y + py);
    graphics.lineTo(p.x - dx, p.y - dy);
    graphics.lineTo(p.x - px, p.y - py);
    graphics.closePath();
    graphics.fillPath();
  }
}

function renderPrecipitation(
  graphics: Phaser.GameObjects.Graphics,
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number
): void {
  const count = weatherParticleCount(params, MAX_PARTICLES);
  const rain = params.kind === "rain" || params.kind === "storm";
  const storm = params.kind === "storm";
  const seconds = timeMs / 1000;
  // Index hashing breaks the diagonal grid of the old equally spaced particles.
  const sample = (index: number, salt: number) => {
    let value = Math.imul(index + salt, 1597334677);
    value = Math.imul(value ^ (value >>> 16), 2246822519);
    return ((value ^ (value >>> 13)) >>> 0) / 4294967296;
  };
  for (let index = 0; index < count; index += 1) {
    const depth = sample(index, 11);
    const phase = sample(index, 71) * Math.PI * 2;
    const speed = rain ? 160 + depth * 230 : 10 + depth * 26;
    const wind = rain ? (storm ? 95 : 35) : 8;
    const sway = rain ? 0 : Math.sin(seconds * (0.5 + depth) + phase) * (5 + depth * 12);
    const x = positiveModulo(sample(index, 31) * (width + 48) + seconds * wind * (0.4 + depth) + sway, width + 48) - 24;
    const y = positiveModulo(sample(index, 53) * (height + 48) + seconds * speed, height + 48) - 24;
    const alpha = (0.15 + depth * 0.48) * Math.min(1, params.intensity * 4);
    if (rain) {
      const length = 4 + depth * (storm ? 17 : 11);
      const slant = length * wind / speed;
      // Soft trailing streak with a brighter, short leading edge.
      graphics.lineStyle(0.45 + depth * 0.7, 0xbad0de, alpha * 0.45);
      graphics.lineBetween(x, y, x + slant, y + length);
      graphics.lineStyle(0.4 + depth * 0.65, 0xddeaf1, alpha);
      graphics.lineBetween(x + slant * 0.65, y + length * 0.65, x + slant, y + length);
    } else {
      const radius = 0.45 + depth * 1.3;
      if (depth > 0.65) {
        graphics.fillStyle(0xe1edf6, alpha * 0.12);
        graphics.fillCircle(x, y, radius * 1.9);
      }
      graphics.fillStyle(0xf1f7fc, alpha);
      graphics.fillCircle(x, y, radius);
    }
  }
}

function renderFog(
  scene: PlaySceneContext,
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number
): void {
  if (!scene.weatherMistLayers) {
    // 첫 안개는 몇 프레임에 나눠 굽는다. 다 될 때까지 안개 층이 없다(짧은 페이드인처럼 보인다).
    const key = ensureFogTexture(scene.textures, undefined, FOG_BAKE_ROWS_PER_FRAME, scene.game?.loop?.frame);
    if (!key) return;
    scene.weatherMistLayers = [0, 1, 2].map(() => {
      const mist = scene.add.tileSprite(0, 0, width, height, key).setOrigin(0).setScrollFactor(0);
      scene.weatherLayer!.add(mist);
      return mist;
    });
  }
  scene.weatherMistLayers.forEach((mist, index) => {
    mist.setVisible(true);
    if (mist.width !== width || mist.height !== height) mist.setSize(width, height);
    // Broad distant haze + cross-drifting finer wisps. All layers are seamless and independently phased.
    mist.setTileScale([2.8, 1.65, 0.95][index]!, [1.9, 1.05, 0.7][index]!);
    mist.tilePositionX = timeMs * [0.003, -0.006, 0.01][index]! + index * 83;
    mist.tilePositionY = timeMs * [0.001, 0.002, -0.0015][index]! + index * 57;
    mist.setAlpha(params.intensity * [0.95, 0.8, 0.5][index]!);
  });
}

function renderSunbeams(
  graphics: Phaser.GameObjects.Graphics,
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
): void {
  const { shafts, motes } = sampleSunbeams(params, width, height, timeMs, MAX_PARTICLES);
  for (const shaft of shafts) {
    // Two stepped pixel-clean layers (soft outer + brighter inner core) for sunlit forest shafts
    graphics.fillStyle(shaft.color, shaft.alpha * 0.55);
    graphics.fillPoints(
      [
        { x: shaft.topX - shaft.topHalfWidth, y: 0 },
        { x: shaft.topX + shaft.topHalfWidth, y: 0 },
        { x: shaft.bottomX + shaft.bottomHalfWidth, y: height },
        { x: shaft.bottomX - shaft.bottomHalfWidth, y: height },
      ] as Phaser.Math.Vector2[],
      true,
    );
    graphics.fillStyle(0xfffbe6, shaft.alpha * 0.65);
    graphics.fillPoints(
      [
        { x: shaft.topX - Math.round(shaft.topHalfWidth * 0.45), y: 0 },
        { x: shaft.topX + Math.round(shaft.topHalfWidth * 0.45), y: 0 },
        { x: shaft.bottomX + Math.round(shaft.bottomHalfWidth * 0.45), y: height },
        { x: shaft.bottomX - Math.round(shaft.bottomHalfWidth * 0.45), y: height },
      ] as Phaser.Math.Vector2[],
      true,
    );
  }
  for (const mote of motes) {
    if (mote.size > 1) {
      graphics.fillStyle(mote.color, mote.alpha * 0.3);
      graphics.fillRect(mote.x - 1, mote.y - 1, mote.size + 2, mote.size + 2);
    }
    graphics.fillStyle(mote.color, mote.alpha);
    graphics.fillRect(mote.x, mote.y, mote.size, mote.size);
  }
}

function renderAsh(
  graphics: Phaser.GameObjects.Graphics,
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
): void {
  const flakes = sampleAshParticles(params, width, height, timeMs, MAX_PARTICLES);
  for (const flake of flakes) {
    if (flake.ember) {
      graphics.fillStyle(0xff6b24, flake.alpha * 0.28);
      graphics.fillRect(flake.x - 1, flake.y - 1, flake.width + 2, flake.height + 2);
    }
    graphics.fillStyle(flake.color, flake.alpha);
    graphics.fillRect(flake.x, flake.y, flake.width, flake.height);
  }
}

function renderFireflies(
  graphics: Phaser.GameObjects.Graphics,
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
): void {
  const fireflies = sampleFireflies(params, width, height, timeMs, MAX_PARTICLES);
  for (const fly of fireflies) {
    // Crisp stepped pixel halo + bright warm-yellow core
    graphics.fillStyle(fly.color, fly.alpha * 0.22);
    graphics.fillRect(
      fly.x - fly.glowRadius,
      fly.y - fly.glowRadius,
      fly.size + fly.glowRadius * 2,
      fly.size + fly.glowRadius * 2,
    );
    graphics.fillStyle(fly.color, fly.alpha * 0.55);
    graphics.fillRect(fly.x - 1, fly.y - 1, fly.size + 2, fly.size + 2);
    graphics.fillStyle(0xfffbe0, fly.alpha);
    graphics.fillRect(fly.x, fly.y, fly.size, fly.size);
  }
}

function weatherSignature(params: WeatherParams): string {
  return `${weatherEffectKind(params)}:${params.intensity}`;
}

function positiveModulo(value: number, modulo: number): number {
  return ((value % modulo) + modulo) % modulo;
}
