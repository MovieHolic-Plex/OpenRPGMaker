import type { GameMap, LightSource, LightSourceAnchor, LightingBlend, LightingState } from "@/project/types";
import type { PlaySessionLike } from "@/project/sessionRuntimeTypes";

export const DEFAULT_LIGHTING_STATE: LightingState = {
  ambient: 0,
  sources: [],
};

export const LIGHTING_FIXED_STEP_MS = 16;

export type LightTilePosition = {
  readonly x: number;
  readonly y: number;
  /** 부채꼴 빛(source.cone)의 방향 — 이벤트 앵커면 그 이벤트가 지금 보는 쪽. */
  readonly facing?: "up" | "down" | "left" | "right";
  /**
   * 0~1 — 빛을 든 몸이 얼마나 보이는가(이벤트 그림의 불투명도). 광원 세기에 곱한다. 생략 = 1.
   * 몸이 흐려지며 물러나면 들고 있던 등불도 같이 흐려진다(빛만 남아 떠 있던 「유령 등불」, 폴른 스타 2막 숲 어귀 2026-11-01).
   */
  readonly fade?: number;
};

export type LightAnchorResolver = (
  anchor: LightSourceAnchor,
  source: LightSource
) => LightTilePosition | undefined;

export type LightingAmbientTransition = {
  readonly fromAmbient: number;
  readonly toAmbient: number;
  readonly fromColor?: string;
  readonly toColor?: string;
  readonly durationMs: number;
  elapsedMs: number;
};

export function ensureLightingState(session: PlaySessionLike): LightingState {
  const current = session.lighting;
  if (!current) {
    session.lighting = structuredClone(DEFAULT_LIGHTING_STATE);
    return session.lighting;
  }
  session.lighting = normalizeLightingState(current);
  return session.lighting;
}

export function applyMapDefaultLighting(session: PlaySessionLike, map: GameMap): void {
  if (!map.defaultLighting) {
    ensureLightingState(session);
    return;
  }
  session.lighting = normalizeLightingState(map.defaultLighting);
}

export function setSessionLighting(
  session: PlaySessionLike,
  next: Pick<LightingState, "ambient" | "color"> & Partial<Pick<LightingState, "blend" | "vignette">>
): LightingState {
  const current = ensureLightingState(session);
  // 섞기·비네트는 맵 기본 조명의 성질 — setLighting(어둠 진하기·색만 바꿈)이 지우지 않는다.
  const blend = next.blend ?? current.blend;
  const vignette = next.vignette ?? current.vignette;
  session.lighting = normalizeLightingState({
    ambient: next.ambient,
    color: next.color,
    sources: current.sources,
    ...(blend ? { blend } : {}),
    ...(vignette !== undefined ? { vignette } : {}),
  });
  return session.lighting;
}

export function addSessionLight(session: PlaySessionLike, source: LightSource): LightingState {
  const current = ensureLightingState(session);
  const normalized = normalizeLightSource(source);
  session.lighting = normalizeLightingState({
    ...current,
    sources: [...current.sources.filter((entry) => entry.id !== normalized.id), normalized],
  });
  return session.lighting;
}

export function removeSessionLight(
  session: PlaySessionLike,
  request: { readonly id?: string; readonly all?: boolean }
): LightingState {
  const current = ensureLightingState(session);
  const sources =
    request.all === true
      ? []
      : current.sources.filter((entry) => entry.id !== (request.id ?? ""));
  session.lighting = normalizeLightingState({ ...current, sources });
  return session.lighting;
}

export function normalizeLightingState(value: LightingState | undefined): LightingState {
  if (!value) return structuredClone(DEFAULT_LIGHTING_STATE);
  return {
    ambient: clamp01(value.ambient),
    ...(typeof value.color === "string" && value.color.trim() ? { color: value.color.trim() } : {}),
    sources: Array.isArray(value.sources) ? value.sources.map(normalizeLightSource) : [],
    ...(value.blend === "multiply" ? { blend: "multiply" as const } : {}),
    ...(Number.isFinite(value.vignette) && value.vignette! > 0 ? { vignette: clamp01(value.vignette!) } : {}),
  };
}

/** 어둠 막 섞기 — 생략·모르는 값은 "over". */
export function lightingBlend(value: Pick<LightingState, "blend"> | undefined): LightingBlend {
  return value?.blend === "multiply" ? "multiply" : "over";
}

/**
 * 어둠 막을 한 화소 색(0~255)에 입힌 결과. over: c·(1−a)+m·a, multiply: c·(1−a+m/255·a).
 * 맵 여백·검수 그림처럼 게임 마스크를 직접 계산하는 곳이 같은 식을 쓴다.
 */
export function darkenChannel(channel: number, mask: number, alpha: number, blend: LightingBlend): number {
  return blend === "multiply" ? channel * (1 - alpha + (mask / 255) * alpha) : channel * (1 - alpha) + mask * alpha;
}

export function normalizeLightSource(value: LightSource): LightSource {
  const rawRadius = Math.max(0, finiteOr(value.radius, 0));
  // 광원 반경은 픽셀이 아니라 타일(칸) 단위다. 20을 넘는 큰 값(예: 100px 착각)은 타일로 환산해 화면 전체 백화를 막는다.
  const radius = rawRadius > 20 ? Math.max(2, Math.min(12, Math.round(rawRadius / 16))) : rawRadius;
  return {
    id: value.id.trim() || "light",
    at: normalizeLightAnchor(value.at),
    radius,
    ...(value.intensity !== undefined ? { intensity: clamp01(value.intensity) } : {}),
    ...(typeof value.color === "string" && value.color.trim() ? { color: value.color.trim() } : {}),
    ...(value.flicker === true ? { flicker: true } : {}),
    ...(value.cone && Number.isFinite(value.cone.degrees)
      ? { cone: { degrees: clamp(20, 180, value.cone.degrees), ...(value.cone.facing && ["up", "down", "left", "right"].includes(value.cone.facing) ? { facing: value.cone.facing } : {}) } }
      : {}),
    ...(value.edge === "hard" ? { edge: "hard" as const } : {}),
  };
}

export function interpolateLightingAmbient(
  from: number,
  to: number,
  elapsedMs: number,
  durationMs: number
): number {
  const start = clamp01(from);
  const end = clamp01(to);
  if (!Number.isFinite(durationMs) || durationMs <= 0) return end;
  const progress = clamp01(Math.max(0, elapsedMs) / durationMs);
  return start + (end - start) * progress;
}

export function advanceLightingAmbientTransition(
  transition: LightingAmbientTransition,
  deltaMs: number
): { readonly ambient: number; readonly color?: string; readonly done: boolean } {
  transition.elapsedMs = Math.min(transition.durationMs, transition.elapsedMs + Math.max(0, deltaMs));
  const done = transition.elapsedMs >= transition.durationMs;
  return {
    ambient: interpolateLightingAmbient(
      transition.fromAmbient,
      transition.toAmbient,
      transition.elapsedMs,
      transition.durationMs
    ),
    color: done ? transition.toColor : transition.fromColor ?? transition.toColor,
    done,
  };
}

export function lightAtTile(
  lighting: LightingState | undefined,
  x: number,
  y: number,
  resolveAnchor: LightAnchorResolver,
  timeMs = 0
): boolean {
  const state = normalizeLightingState(lighting);
  for (const source of state.sources) {
    const position = resolveAnchor(source.at, source);
    if (!position) continue;
    const intensity = lightSourceIntensity(source, timeMs) * (position.fade ?? 1);
    if (intensity <= 0) continue;
    const dx = position.x - x;
    const dy = position.y - y;
    if (Math.sqrt(dx * dx + dy * dy) > source.radius) continue;
    if (source.cone && (dx !== 0 || dy !== 0)) {
      const half = (source.cone.degrees / 2) * Math.PI / 180;
      const diff = Math.atan2(-dy, -dx) - lightConeAngle(position.facing ?? source.cone.facing);
      if (Math.abs(Math.atan2(Math.sin(diff), Math.cos(diff))) > half) continue;
    }
    return true;
  }
  return false;
}

/** 부채꼴 빛 가운데 각(라디안, 화면 좌표: 오른쪽 0, 아래 +π/2). */
export function lightConeAngle(facing: "up" | "down" | "left" | "right" | undefined): number {
  return facing === "right" ? 0 : facing === "left" ? Math.PI : facing === "up" ? -Math.PI / 2 : Math.PI / 2;
}

export function deterministicFlickerFactor(sourceId: string, timeMs: number): number {
  const step = Math.max(0, Math.floor(timeMs / LIGHTING_FIXED_STEP_MS));
  const phase = step + (stableHash(sourceId) % 41);
  const sine = Math.sin(phase * 0.43) * 0.08;
  const stepDrop = phase % 17 === 0 || phase % 29 === 0 ? -0.18 : 0;
  return clamp(0.65, 1, 0.9 + sine + stepDrop);
}

export function lightSourceIntensity(source: LightSource, timeMs: number): number {
  const base = source.intensity === undefined ? 1 : clamp01(source.intensity);
  const flicker = source.flicker ? deterministicFlickerFactor(source.id, timeMs) : 1;
  return clamp01(base * flicker);
}

function normalizeLightAnchor(value: LightSourceAnchor): LightSourceAnchor {
  if (value === "player") return "player";
  if ("eventId" in value) return { eventId: String(value.eventId) };
  return { x: Math.trunc(finiteOr(value.x, 0)), y: Math.trunc(finiteOr(value.y, 0)) };
}

function stableHash(value: string): number {
  let hash = 2166136261;
  for (let i = 0; i < value.length; i += 1) {
    hash ^= value.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

function finiteOr(value: number, fallback: number): number {
  return Number.isFinite(value) ? value : fallback;
}

function clamp01(value: number): number {
  return clamp(0, 1, Number.isFinite(value) ? value : 0);
}

function clamp(min: number, max: number, value: number): number {
  return Math.max(min, Math.min(max, value));
}

/**
 * 빛 곡선 [반지름 비율, 가운데 대비 세기] — 가운데 1, 반지름 절반에서 약 0.45, 끝에서 0. 게임 마스크(player/lighting.ts)의
 * 걷어 내기·빛 색, 화면 검수 그림(ai/v2/judge/vqaLighting.ts)이 같이 쓴다. 예전 곡선(0.7 까지 65% 유지 후 급락)은 반지름 끝까지 거의 다
 * 걷어 내 흰 눈·얼음 위 등불마다 테두리 선명한 하얀 원판이 떴다(폴른 스타 서리나루, 2026-10-31).
 */
export const LIGHT_FALLOFF: readonly (readonly [number, number])[] = [[0, 1], [0.25, 0.8], [0.5, 0.45], [0.75, 0.15], [1, 0]];

/**
 * 가장자리가 읽히는 빛(LightSource.edge hard) — 시야 등불은 「원 안 = 보인다」가 규칙이라 원의 테두리가 화면에서 읽혀야 한다.
 * 안쪽은 등불처럼 들고 있는 사람 곁이 밝고 바깥으로 빨리 사위며(가운데 1 → 반지름 0.45 에서 0.42), 끝 7% 의 짧은 띠에서 0.2 → 0 으로 끊긴다.
 * 예전 곡선(0.8 까지 0.62, 0.96 까지 0.56 을 버팀)은 안이 고른 반투명 노란 원판이라 등불 빛이 아니라 화면 표시 원으로 읽혔고,
 * 두 빛이 겹치면 겹친 자리가 한 단 더 밝은 판이 됐다(폴른 스타 2막 숲 어귀, 감독 검수 2026-11-04).
 * 그다음 곡선(가운데 0.9 → 끝 0.22)도 화면에서는 안쪽 밝기 차(휘도 98→75)가 테두리 계단(75→56)과 비슷해 여전히 판으로 읽혔다.
 * 그래서 가운데를 1 로 올리고 반지름 절반 안에서 0.42 까지 빨리 떨군다 — 안쪽 차가 테두리 계단의 서너 배가 되어야 등불로 읽힌다.
 */
export const LIGHT_FALLOFF_HARD: readonly (readonly [number, number])[] = [[0, 1], [0.2, 0.72], [0.45, 0.42], [0.75, 0.26], [0.93, 0.2], [1, 0]];

/** 그 광원의 빛 곡선. */
export function lightFalloffCurve(edge: LightSource["edge"]): readonly (readonly [number, number])[] {
  return edge === "hard" ? LIGHT_FALLOFF_HARD : LIGHT_FALLOFF;
}

/** 빛 곡선을 t(0~1, 반지름 비율)에서 잇는다. */
export function lightFalloffAt(t: number, edge?: LightSource["edge"]): number {
  if (!(t > 0)) return 1;
  if (t >= 1) return 0;
  const curve = lightFalloffCurve(edge);
  for (let i = 1; i < curve.length; i += 1) {
    const [t1, k1] = curve[i]!;
    if (t <= t1) {
      const [t0, k0] = curve[i - 1]!;
      return k0 + ((k1 - k0) * (t - t0)) / (t1 - t0);
    }
  }
  return 0;
}

/**
 * 어둠 막의 색이 이보다 밝으면(상대 밝기 0~1) 「어둠」이 아니라 「색조」로 읽는다(2026-10-28).
 *
 * 왜: 조명 마스크는 ambient 만큼 color 를 화면 위에 덮는다(어둠 막). 조수가 아늑한 서재를 원해 color '#f6dfbd'(밝은 베이지)·
 * ambient 0.75 를 주면 방 전체에 75% 베이지 막이 끼어 책장·소품 대비가 뭉개졌다(mt2-1028 terra escape, 적대 VQA 6건).
 * 밝은 색은 같은 색상(hue)의 어두운 색으로 낮추고, 진하기는 LIGHT_TINT_MAX_ALPHA 로 묶어 은은한 색조만 남긴다.
 */
export const LIGHT_MASK_MAX_LUMA = 0.3;
/** 밝은 색을 준 어둠 막의 최대 진하기 — 색조로만 쓴다. */
export const LIGHT_TINT_MAX_ALPHA = 0.35;

/** 화면에 실제로 칠할 어둠 막 색·진하기. 어두운 색(기본 검정 포함)·#hex 가 아닌 색은 그대로다. */
export function effectiveDarkness(color: string | undefined, ambient: number, blend: LightingBlend = "over"): { readonly color: string; readonly ambient: number } {
  const base = color ?? "#000000";
  // 곱하기 막은 밝은 색이어도 안개처럼 덮지 않는다(그 색으로 물들 뿐) — 묶지 않는다.
  if (blend === "multiply") return { color: base, ambient };
  const rgb = parseHexColor(base);
  if (!rgb) return { color: base, ambient };
  const luma = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255;
  if (luma <= LIGHT_MASK_MAX_LUMA) return { color: base, ambient };
  const k = LIGHT_MASK_MAX_LUMA / luma;
  const hex = rgb.map((channel) => Math.round(channel * k).toString(16).padStart(2, "0")).join("");
  return { color: `#${hex}`, ambient: Math.min(ambient, LIGHT_TINT_MAX_ALPHA) };
}

function parseHexColor(color: string): [number, number, number] | null {
  const short = /^#([0-9a-f])([0-9a-f])([0-9a-f])$/iu.exec(color.trim());
  if (short) return [short[1]!, short[2]!, short[3]!].map((d) => Number.parseInt(d + d, 16)) as [number, number, number];
  const long = /^#([0-9a-f]{6})$/iu.exec(color.trim());
  if (!long) return null;
  const n = Number.parseInt(long[1]!, 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

/**
 * 어둠이 짙은데(ambient ≥ minAmbient) 플레이어를 따라가는 빛이 하나도 없으면 플레이어 둘레를 이만큼 걷어 낸다(2026-10-28).
 * 시작 맵에서 주인공이 어둠에 묻혀 「플레이어가 안 보인다」가 여러 판 반복됐다. 손전등을 준 맵은 그 빛이 이긴다.
 */
export const PLAYER_PRESENCE_LIGHT = { id: "__player_presence", radius: 1.6, intensity: 0.6, minAmbient: 0.6 } as const;
