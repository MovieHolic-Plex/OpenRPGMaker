// player/weather/weatherModel.ts
// 날씨 효과의 순수 파라미터 모델. Set Weather Effects 명령이 세션에 기록한
// 문자열(runtime.screen.weather)을 종류 + 강도로 해석한다. DOM 오버레이는
// 이 결과로 파티클 개수/애니메이션을 구성한다.

import type { WeatherKind } from "@/project/types";

export type { WeatherKind } from "@/project/types";

export const WEATHER_OVERLAY_PRESETS = ["sunbeams", "ash", "fireflies"] as const;
export type WeatherOverlayPreset = (typeof WEATHER_OVERLAY_PRESETS)[number];
export type ExtendedWeatherKind = WeatherKind | WeatherOverlayPreset;

export function isWeatherOverlayPreset(value: unknown): value is WeatherOverlayPreset {
  return value === "sunbeams" || value === "ash" || value === "fireflies";
}

export type WeatherParams = {
  readonly kind: WeatherKind;
  // 강도 0~1 (0 = 없음, 1 = 최대).
  readonly intensity: number;
  /** Lightweight pixel-crisp atmospheric overlay preset ("sunbeams" | "ash" | "fireflies"). */
  readonly overlay?: WeatherOverlayPreset;
};

export const NO_WEATHER: WeatherParams = { kind: "none", intensity: 0 };

/** Effective active visual kind across classic WeatherKind and new overlay presets. */
export function weatherEffectKind(params: WeatherParams): ExtendedWeatherKind {
  return params.overlay ?? params.kind;
}

const KIND_ALIASES: Record<string, ExtendedWeatherKind> = {
  none: "none",
  off: "none",
  clear: "none",
  rain: "rain",
  비: "rain",
  storm: "storm",
  thunder: "storm",
  thunderstorm: "storm",
  폭풍: "storm",
  snow: "snow",
  눈: "snow",
  fog: "fog",
  mist: "fog",
  안개: "fog",
  meteor: "meteor",
  meteors: "meteor",
  shootingstar: "meteor",
  starfall: "meteor",
  유성우: "meteor",
  유성: "meteor",
  별똥별: "meteor",
  petals: "petals",
  petal: "petals",
  blossom: "petals",
  sakura: "petals",
  flowers: "petals",
  꽃잎: "petals",
  창월초: "petals",
  벚꽃: "petals",
  sunbeams: "sunbeams",
  sunbeam: "sunbeams",
  sunrays: "sunbeams",
  sunlight: "sunbeams",
  godrays: "sunbeams",
  햇살: "sunbeams",
  빛줄기: "sunbeams",
  ash: "ash",
  ashes: "ash",
  volcanicash: "ash",
  cinder: "ash",
  화산재: "ash",
  재: "ash",
  fireflies: "fireflies",
  firefly: "fireflies",
  glowbugs: "fireflies",
  반딧불: "fireflies",
  반딧불이: "fireflies",
};

function clampIntensity(value: number): number {
  if (!Number.isFinite(value)) return 0;
  return Math.max(0, Math.min(1, value));
}

// RM2K3 날씨 강도는 대략 0~10 눈금. 0~10 을 0~1 로 정규화하되,
// 이미 0~1 범위 소수(<=1)면 그대로 강도로 취급한다.
function normalizeStrength(raw: number): number {
  if (!Number.isFinite(raw)) return 0.5;
  if (raw <= 0) return 0;
  if (raw <= 1) return clampIntensity(raw);
  return clampIntensity(raw / 10);
}

// 날씨 문자열 파싱. 지원 형식:
//   "rain" / "snow,8" / "fog 0.4" / "sunbeams,0.7" / "ash,0.8" / "fireflies,0.6" / "비,5" / "none"
// 종류만 있고 강도가 없으면 기본 강도 0.5.
export function parseWeather(value: string | undefined): WeatherParams {
  if (value === undefined) return NO_WEATHER;
  const trimmed = value.trim().toLowerCase();
  if (trimmed.length === 0) return NO_WEATHER;
  const tokens = trimmed.split(/[\s,:;]+/).filter((token) => token.length > 0);
  let kind: ExtendedWeatherKind = "none";
  let strength: number | undefined;
  for (const token of tokens) {
    const alias = KIND_ALIASES[token];
    if (alias !== undefined) {
      kind = alias;
      continue;
    }
    const parsed = Number(token);
    if (Number.isFinite(parsed)) strength = parsed;
  }
  if (kind === "none") return NO_WEATHER;
  const intensity = strength === undefined ? 0.5 : normalizeStrength(strength);
  return normalizeWeatherParams({ kind, intensity });
}

export function normalizeWeatherParams(params: {
  readonly kind: ExtendedWeatherKind;
  readonly intensity?: number;
  readonly overlay?: WeatherOverlayPreset;
}): WeatherParams {
  const overlay = isWeatherOverlayPreset(params.kind) ? params.kind : params.overlay;
  const baseKind: WeatherKind = isWeatherOverlayPreset(params.kind) ? "none" : params.kind;
  if (baseKind === "none" && !overlay) return NO_WEATHER;
  const intensity = clampIntensity(params.intensity ?? 0.5);
  if (intensity <= 0) return NO_WEATHER;
  return overlay ? { kind: baseKind, intensity, overlay } : { kind: baseKind, intensity };
}

export function weatherToRuntimeString(params: WeatherParams): string {
  if (!isWeatherActive(params)) return "none";
  return `${weatherEffectKind(params)},${round(params.intensity)}`;
}

export function isWeatherActive(params: WeatherParams): boolean {
  return (params.kind !== "none" || params.overlay !== undefined) && params.intensity > 0;
}

// 강도 → 파티클 개수. maxParticles 는 최대(강도 1).
export function weatherParticleCount(params: WeatherParams, maxParticles: number): number {
  if (!isWeatherActive(params)) return 0;
  const effectKind = weatherEffectKind(params);
  if (effectKind === "fog") return 0; // 안개는 파티클 대신 그라디언트 레이어.
  const max = Math.max(0, Math.floor(maxParticles));
  if (max === 0) return 0;
  if (effectKind === "meteor") {
    const meteorCap = Math.min(max, Math.max(8, Math.round(max * 0.22)));
    return Math.max(1, Math.round(meteorCap * params.intensity));
  }
  if (effectKind === "petals") {
    const petalCap = Math.min(max, Math.max(12, Math.round(max * 0.45)));
    return Math.max(1, Math.round(petalCap * params.intensity));
  }
  if (effectKind === "sunbeams") {
    const moteCap = Math.min(max, Math.max(14, Math.round(max * 0.35)));
    return Math.max(1, Math.round(moteCap * params.intensity));
  }
  if (effectKind === "ash") {
    const ashCap = Math.min(max, Math.max(18, Math.round(max * 0.52)));
    return Math.max(1, Math.round(ashCap * params.intensity));
  }
  if (effectKind === "fireflies") {
    const fireflyCap = Math.min(max, Math.max(10, Math.round(max * 0.28)));
    return Math.max(1, Math.round(fireflyCap * params.intensity));
  }
  return Math.max(1, Math.round(max * params.intensity));
}

export interface MeteorStreakParticle {
  readonly headX: number;
  readonly headY: number;
  readonly tailX: number;
  readonly tailY: number;
  readonly width: number;
  readonly alpha: number;
  readonly color: number;
  readonly glowColor: number;
}

export interface MeteorTwinkleParticle {
  readonly x: number;
  readonly y: number;
  readonly radius: number;
  readonly alpha: number;
  readonly color: number;
}

export interface PetalParticle {
  readonly x: number;
  readonly y: number;
  readonly radiusX: number;
  readonly radiusY: number;
  readonly angle: number;
  readonly alpha: number;
  readonly color: number;
  readonly depth: number;
}

const METEOR_CORE_COLORS = [0xfff8e7, 0xd8f0ff, 0xffe6a3, 0xe8dcff] as const;
const METEOR_GLOW_COLORS = [0x8ec8ff, 0xa8d8ff, 0xffcc66, 0xc4a8ff] as const;
const PETAL_COLORS = [0x9ed8ff, 0xcceeff, 0xffcce0, 0xe8dcff] as const;

function weatherHashSample(index: number, salt: number): number {
  let value = Math.imul(index + salt, 1597334677);
  value = Math.imul(value ^ (value >>> 16), 2246822519);
  return ((value ^ (value >>> 13)) >>> 0) / 4294967296;
}

/**
 * Deterministic meteor shower kinematics ("반세기의 유성우"):
 * diagonal streaking meteors (upper-right -> lower-left) with glowing tails + ambient sky twinkles.
 */
export function sampleMeteorShower(
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
  maxParticles: number,
): { readonly streaks: MeteorStreakParticle[]; readonly twinkles: MeteorTwinkleParticle[] } {
  if (params.kind !== "meteor" || params.intensity <= 0 || width <= 0 || height <= 0) {
    return { streaks: [], twinkles: [] };
  }
  const count = weatherParticleCount(params, maxParticles);
  const seconds = Math.max(0, timeMs) / 1000;
  const intensityScale = Math.min(1, 0.35 + params.intensity * 0.65);
  const streaks: MeteorStreakParticle[] = [];
  const twinkles: MeteorTwinkleParticle[] = [];

  for (let index = 0; index < count; index += 1) {
    const depth = weatherHashSample(index, 13);
    const cycleSec = 1.6 + depth * 2.0;
    const phaseSec = weatherHashSample(index, 41) * cycleSec;
    const elapsedInCycle = positiveModulo(seconds + phaseSec, cycleSec);
    const activeSec = cycleSec * (0.34 + depth * 0.16);
    if (elapsedInCycle <= activeSec) {
      const progress = elapsedInCycle / activeSec;
      const fade = Math.sin(progress * Math.PI);
      const startX = weatherHashSample(index, 73) * (width + 80) + 20;
      const startY = weatherHashSample(index, 97) * (height * 0.62) - 24;
      const travel = 90 + depth * 140;
      // Diagonal down-left vector (~32 degrees)
      const dirX = -0.84;
      const dirY = 0.54;
      const headX = startX + dirX * travel * progress;
      const headY = startY + dirY * travel * progress;
      const tailLength = (18 + depth * 32) * (0.45 + 0.55 * fade);
      const tailX = headX - dirX * tailLength;
      const tailY = headY - dirY * tailLength;
      const colorIndex = index % METEOR_CORE_COLORS.length;
      streaks.push({
        headX,
        headY,
        tailX,
        tailY,
        width: 0.75 + depth * 1.15,
        alpha: round(Math.min(0.95, (0.38 + depth * 0.57) * fade * intensityScale)),
        color: METEOR_CORE_COLORS[colorIndex]!,
        glowColor: METEOR_GLOW_COLORS[colorIndex]!,
      });
    }
  }

  const twinkleCount = Math.max(4, Math.round(count * 0.75));
  for (let index = 0; index < twinkleCount; index += 1) {
    const depth = weatherHashSample(index, 131);
    const freq = 2.0 + depth * 3.0;
    const phase = weatherHashSample(index, 157) * Math.PI * 2;
    const glint = 0.5 + 0.5 * Math.sin(seconds * freq + phase);
    const alpha = round(Math.min(0.9, (0.12 + 0.72 * glint * glint) * intensityScale));
    if (alpha < 0.08) continue;
    twinkles.push({
      x: weatherHashSample(index, 179) * width,
      y: weatherHashSample(index, 193) * (height * 0.78),
      radius: 0.7 + depth * 1.3 * (0.65 + 0.35 * glint),
      alpha,
      color: METEOR_CORE_COLORS[index % METEOR_CORE_COLORS.length]!,
    });
  }

  return { streaks, twinkles };
}

/**
 * Deterministic drifting petals kinematics ("창월초/꽃잎 낙하"):
 * soft sinusoidal horizontal sway + gentle descent + fluttering rotation.
 */
export function samplePetalParticles(
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
  maxParticles: number,
): PetalParticle[] {
  if (params.kind !== "petals" || params.intensity <= 0 || width <= 0 || height <= 0) {
    return [];
  }
  const count = weatherParticleCount(params, maxParticles);
  const seconds = Math.max(0, timeMs) / 1000;
  const intensityScale = Math.min(1, params.intensity * 3.2);
  const petals: PetalParticle[] = [];

  for (let index = 0; index < count; index += 1) {
    const depth = weatherHashSample(index, 19);
    const phase = weatherHashSample(index, 67) * Math.PI * 2;
    const speedY = 14 + depth * 22;
    const windX = 11 + depth * 15;
    const swayFreq = 1.15 + depth * 1.35;
    const swayAmp = 9 + depth * 15;
    const swayX = Math.sin(seconds * swayFreq + phase) * swayAmp;
    const bobY = Math.cos(seconds * (swayFreq * 1.35) + phase) * (1.5 + depth * 2.0);
    const x = positiveModulo(weatherHashSample(index, 37) * (width + 48) + seconds * windX + swayX, width + 48) - 24;
    const y = positiveModulo(weatherHashSample(index, 59) * (height + 48) + seconds * speedY + bobY, height + 48) - 24;
    const spinDir = index % 2 === 0 ? 1 : -1;
    const angle = seconds * (1.0 + depth * 1.6) * spinDir + phase;
    const flutter = 0.45 + 0.55 * Math.abs(Math.cos(seconds * (1.8 + depth * 1.1) + phase));
    const baseRadius = 1.2 + depth * 1.8;
    petals.push({
      x,
      y,
      radiusX: round(baseRadius * 1.35),
      radiusY: round(baseRadius * 0.65 * flutter),
      angle,
      alpha: round(Math.min(0.92, (0.34 + depth * 0.52) * intensityScale)),
      color: PETAL_COLORS[index % PETAL_COLORS.length]!,
      depth,
    });
  }
  return petals;
}

export interface SunbeamShaft {
  readonly topX: number;
  readonly bottomX: number;
  readonly topHalfWidth: number;
  readonly bottomHalfWidth: number;
  readonly alpha: number;
  readonly color: number;
}

export interface SunbeamPollenMote {
  readonly x: number;
  readonly y: number;
  readonly size: number;
  readonly alpha: number;
  readonly color: number;
}

export interface AshFlakeParticle {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  readonly alpha: number;
  readonly color: number;
  readonly ember: boolean;
}

export interface FireflyParticle {
  readonly x: number;
  readonly y: number;
  readonly size: number;
  readonly glowRadius: number;
  readonly alpha: number;
  readonly color: number;
}

const SUNBEAM_SHAFT_COLORS = [0xfff2c2, 0xffe69c, 0xfff8d8] as const;
const SUNBEAM_POLLEN_COLORS = [0xfff6d2, 0xffe89e, 0xdff4b8] as const;
const ASH_FLAKE_COLORS = [0xb8bcc4, 0x8c909a, 0xd2d5dc, 0x6f737d] as const;
const ASH_EMBER_COLORS = [0xff8c38, 0xffbe55] as const;
const FIREFLY_COLORS = [0xfff08a, 0xd8f878, 0xffdf68] as const;

/**
 * Deterministic diagonal golden-cream sunbeams + drifting pixel pollen motes
 * (ideal for Whispering Woods & Greenhouse Gym!).
 */
export function sampleSunbeams(
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
  maxParticles: number,
): { readonly shafts: SunbeamShaft[]; readonly motes: SunbeamPollenMote[] } {
  if (weatherEffectKind(params) !== "sunbeams" || params.intensity <= 0 || width <= 0 || height <= 0) {
    return { shafts: [], motes: [] };
  }
  const seconds = Math.max(0, timeMs) / 1000;
  const intensityScale = Math.min(1, 0.35 + params.intensity * 0.65);
  const shaftCount = Math.max(3, Math.min(7, Math.round(3 + params.intensity * 4)));
  const shafts: SunbeamShaft[] = [];

  for (let i = 0; i < shaftCount; i += 1) {
    const slot = (i + 0.5) / shaftCount;
    const jitter = (weatherHashSample(i, 211) - 0.5) * (width / shaftCount) * 0.45;
    const sway = Math.sin(seconds * (0.28 + weatherHashSample(i, 223) * 0.18) + i * 1.9) * 10;
    const topX = Math.round(slot * width + jitter + sway + width * 0.12);
    const slant = Math.round(height * 0.36);
    const topHalfWidth = Math.round(9 + weatherHashSample(i, 229) * 12);
    const bottomHalfWidth = Math.round(topHalfWidth * 2.15);
    const shimmer = 0.68 + 0.32 * Math.sin(seconds * 0.65 + i * 2.3);
    shafts.push({
      topX,
      bottomX: topX - slant,
      topHalfWidth,
      bottomHalfWidth,
      alpha: round(Math.min(0.18, 0.085 * shimmer * intensityScale)),
      color: SUNBEAM_SHAFT_COLORS[i % SUNBEAM_SHAFT_COLORS.length]!,
    });
  }

  const moteCount = weatherParticleCount(params, maxParticles);
  const motes: SunbeamPollenMote[] = [];
  for (let i = 0; i < moteCount; i += 1) {
    const depth = weatherHashSample(i, 241);
    const phase = weatherHashSample(i, 251) * Math.PI * 2;
    const vx = 5 + depth * 9;
    const vy = 4 + depth * 8;
    const swayX = Math.sin(seconds * (0.8 + depth * 0.7) + phase) * (6 + depth * 8);
    const swayY = Math.cos(seconds * (0.6 + depth * 0.5) + phase) * 3;
    const x = Math.round(positiveModulo(weatherHashSample(i, 263) * (width + 24) - seconds * vx + swayX, width + 24) - 12);
    const y = Math.round(positiveModulo(weatherHashSample(i, 271) * (height + 24) + seconds * vy + swayY, height + 24) - 12);
    const twinkle = 0.45 + 0.55 * (0.5 + 0.5 * Math.sin(seconds * (1.5 + depth * 1.6) + phase));
    motes.push({
      x,
      y,
      size: depth > 0.68 ? 2 : 1,
      alpha: round(Math.min(0.88, (0.3 + depth * 0.5) * twinkle * intensityScale)),
      color: SUNBEAM_POLLEN_COLORS[i % SUNBEAM_POLLEN_COLORS.length]!,
    });
  }

  return { shafts, motes };
}

/**
 * Deterministic volcanic ash flakes + faint warm ember motes (ideal for Volcano Canyon!).
 */
export function sampleAshParticles(
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
  maxParticles: number,
): AshFlakeParticle[] {
  if (weatherEffectKind(params) !== "ash" || params.intensity <= 0 || width <= 0 || height <= 0) {
    return [];
  }
  const count = weatherParticleCount(params, maxParticles);
  const seconds = Math.max(0, timeMs) / 1000;
  const intensityScale = Math.min(1, 0.35 + params.intensity * 0.65);
  const flakes: AshFlakeParticle[] = [];

  for (let i = 0; i < count; i += 1) {
    const depth = weatherHashSample(i, 307);
    const phase = weatherHashSample(i, 313) * Math.PI * 2;
    const ember = i % 5 === 0;
    const fallSpeed = ember ? -(9 + depth * 14) : 13 + depth * 22;
    const windX = ember ? 8 + depth * 12 : -(10 + depth * 14);
    const sway = Math.sin(seconds * (0.9 + depth * 1.1) + phase) * (ember ? 9 : 7 + depth * 9);
    const x = Math.round(positiveModulo(weatherHashSample(i, 331) * (width + 32) + seconds * windX + sway, width + 32) - 16);
    const y = Math.round(positiveModulo(weatherHashSample(i, 347) * (height + 32) + seconds * fallSpeed, height + 32) - 16);
    const pulseAlpha = ember
      ? 0.38 + 0.62 * Math.pow(0.5 + 0.5 * Math.sin(seconds * (2.6 + depth * 2.0) + phase), 2)
      : 0.55 + 0.45 * (0.5 + 0.5 * Math.cos(seconds * 1.1 + phase));
    flakes.push({
      x,
      y,
      width: ember ? (depth > 0.65 ? 2 : 1) : depth > 0.6 ? 2 : 1,
      height: ember ? 1 : depth > 0.78 ? 2 : 1,
      alpha: round(Math.min(0.92, (0.34 + depth * 0.52) * pulseAlpha * intensityScale)),
      color: ember
        ? ASH_EMBER_COLORS[i % ASH_EMBER_COLORS.length]!
        : ASH_FLAKE_COLORS[i % ASH_FLAKE_COLORS.length]!,
      ember,
    });
  }
  return flakes;
}

/**
 * Deterministic softly blinking warm-yellow pixel firefly glints drifting gently
 * (ideal for Twilight Forest & Traditional Shrine!).
 */
export function sampleFireflies(
  params: WeatherParams,
  width: number,
  height: number,
  timeMs: number,
  maxParticles: number,
): FireflyParticle[] {
  if (weatherEffectKind(params) !== "fireflies" || params.intensity <= 0 || width <= 0 || height <= 0) {
    return [];
  }
  const count = weatherParticleCount(params, maxParticles);
  const seconds = Math.max(0, timeMs) / 1000;
  const intensityScale = Math.min(1, 0.35 + params.intensity * 0.65);
  const fireflies: FireflyParticle[] = [];

  for (let i = 0; i < count; i += 1) {
    const depth = weatherHashSample(i, 401);
    const phase = weatherHashSample(i, 419) * Math.PI * 2;
    const baseX = weatherHashSample(i, 431) * width;
    const baseY = weatherHashSample(i, 443) * height;
    const driftX = Math.sin(seconds * (0.45 + depth * 0.4) + phase) * (12 + depth * 18) + seconds * (2.5 * (i % 2 === 0 ? 1 : -1));
    const driftY = Math.cos(seconds * (0.65 + depth * 0.45) + phase * 1.3) * (8 + depth * 12) - seconds * (1.8 + depth * 2.2);
    const x = Math.round(positiveModulo(baseX + driftX, width + 16) - 8);
    const y = Math.round(positiveModulo(baseY + driftY, height + 16) - 8);
    const blinkWave = 0.5 + 0.5 * Math.sin(seconds * (1.6 + depth * 1.8) + phase);
    const blink = blinkWave * blinkWave;
    const alpha = round(Math.min(0.95, (0.08 + 0.86 * blink) * intensityScale));
    if (alpha < 0.1) continue;
    const size = depth > 0.62 ? 2 : 1;
    fireflies.push({
      x,
      y,
      size,
      glowRadius: size + (blink > 0.55 ? 2 : 1),
      alpha,
      color: FIREFLY_COLORS[i % FIREFLY_COLORS.length]!,
    });
  }
  return fireflies;
}

// 안개 불투명도(0~1). 강도에 비례하되 과하지 않게 상한 0.6.
export function fogOpacity(params: WeatherParams): number {
  if (params.kind !== "fog" || params.intensity <= 0) return 0;
  return round(Math.min(0.6, 0.15 + params.intensity * 0.45));
}

export type WeatherTransition = {
  readonly from: WeatherParams;
  readonly to: WeatherParams;
  readonly durationMs: number;
  elapsedMs: number;
};

export function advanceWeatherTransition(transition: WeatherTransition, deltaMs: number): { readonly params: WeatherParams; readonly done: boolean } {
  transition.elapsedMs = Math.min(transition.durationMs, transition.elapsedMs + Math.max(0, deltaMs));
  const t = transition.durationMs <= 0 ? 1 : transition.elapsedMs / transition.durationMs;
  const intensity = transition.from.intensity + (transition.to.intensity - transition.from.intensity) * t;
  const fromEffect = weatherEffectKind(transition.from);
  const toEffect = weatherEffectKind(transition.to);
  const effectiveKind = t >= 1 ? toEffect : toEffect === "none" ? fromEffect : toEffect;
  const params = normalizeWeatherParams({ kind: effectiveKind, intensity });
  return { params, done: t >= 1 };
}

// 폭풍 번개는 RNG 없이 고정 주기 펄스로 계산한다. 같은 timeMs/intensity 입력은 항상
// 같은 opacity를 돌려줘 scene_test와 실제 런타임이 동일하게 재현된다.
export function stormFlashOpacity(params: WeatherParams, timeMs: number): number {
  if (params.kind !== "storm" || params.intensity <= 0) return 0;
  const phase = positiveModulo(Math.floor(timeMs), 2400);
  const first = pulse(phase, 120, 90);
  const second = pulse(phase, 290, 55);
  return round(Math.min(0.85, Math.max(first, second) * (0.35 + params.intensity * 0.65)));
}

function pulse(value: number, center: number, halfWidth: number): number {
  const distance = Math.abs(value - center);
  if (distance >= halfWidth) return 0;
  return 1 - distance / halfWidth;
}

function positiveModulo(value: number, modulo: number): number {
  return ((value % modulo) + modulo) % modulo;
}

function round(value: number): number {
  return Math.round(value * 1000) / 1000;
}

/** Map overrides never write the session's global weather or transition. */
export function resolveMapWeather(global: WeatherParams, climate?: import("@/project/mapClimate").MapClimate): WeatherParams {
  if (climate?.mode === "indoor") return NO_WEATHER;
  if (climate?.mode === "fixed") {
    return normalizeWeatherParams({
      kind: climate.weather as ExtendedWeatherKind,
      intensity: climate.intensity,
    });
  }
  return global;
}
