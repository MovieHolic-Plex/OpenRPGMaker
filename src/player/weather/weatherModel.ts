// player/weather/weatherModel.ts
// 날씨 효과의 순수 파라미터 모델. Set Weather Effects 명령이 세션에 기록한
// 문자열(runtime.screen.weather)을 종류 + 강도로 해석한다. DOM 오버레이는
// 이 결과로 파티클 개수/애니메이션을 구성한다.

import type { WeatherKind } from "@/project/types";

export type { WeatherKind } from "@/project/types";

export type WeatherParams = {
  readonly kind: WeatherKind;
  // 강도 0~1 (0 = 없음, 1 = 최대).
  readonly intensity: number;
};

export const NO_WEATHER: WeatherParams = { kind: "none", intensity: 0 };

const KIND_ALIASES: Record<string, WeatherKind> = {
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
//   "rain" / "snow,8" / "fog 0.4" / "비,5" / "none"
// 종류만 있고 강도가 없으면 기본 강도 0.5.
export function parseWeather(value: string | undefined): WeatherParams {
  if (value === undefined) return NO_WEATHER;
  const trimmed = value.trim().toLowerCase();
  if (trimmed.length === 0) return NO_WEATHER;
  const tokens = trimmed.split(/[\s,:;]+/).filter((token) => token.length > 0);
  let kind: WeatherKind = "none";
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

export function normalizeWeatherParams(params: { readonly kind: WeatherKind; readonly intensity?: number }): WeatherParams {
  if (params.kind === "none") return NO_WEATHER;
  const intensity = clampIntensity(params.intensity ?? 0.5);
  if (intensity <= 0) return NO_WEATHER;
  return { kind: params.kind, intensity };
}

export function weatherToRuntimeString(params: WeatherParams): string {
  if (!isWeatherActive(params)) return "none";
  return `${params.kind},${round(params.intensity)}`;
}

export function isWeatherActive(params: WeatherParams): boolean {
  return params.kind !== "none" && params.intensity > 0;
}

// 강도 → 파티클 개수. maxParticles 는 최대(강도 1).
export function weatherParticleCount(params: WeatherParams, maxParticles: number): number {
  if (!isWeatherActive(params)) return 0;
  if (params.kind === "fog") return 0; // 안개는 파티클 대신 그라디언트 레이어.
  const max = Math.max(0, Math.floor(maxParticles));
  if (max === 0) return 0;
  if (params.kind === "meteor") {
    const meteorCap = Math.min(max, Math.max(8, Math.round(max * 0.22)));
    return Math.max(1, Math.round(meteorCap * params.intensity));
  }
  if (params.kind === "petals") {
    const petalCap = Math.min(max, Math.max(12, Math.round(max * 0.45)));
    return Math.max(1, Math.round(petalCap * params.intensity));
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
  const kind = t >= 1 ? transition.to.kind : transition.to.kind === "none" ? transition.from.kind : transition.to.kind;
  const params = normalizeWeatherParams({ kind, intensity });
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
  if (climate?.mode === "fixed") return normalizeWeatherParams({ kind: climate.weather, intensity: climate.intensity });
  return global;
}
