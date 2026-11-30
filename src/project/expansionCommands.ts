// 2차 확장 이벤트 커맨드 8종의 단일 어휘·기본값·정규화 소스.
// (1) setStringVariable, (2) inputText, (3) readDocument, (4) actionGauge,
// (5) locationBanner, (6) speechBubble, (7) pushPullObject, (8) impactFrame.

import type { Dir } from "./types/base";

// 1. 문자열 변수 조작 (setStringVariable)
export const STRING_VARIABLE_OPS = ["=", "+=", "clear"] as const;
export type StringVariableOp = (typeof STRING_VARIABLE_OPS)[number];
export const STRING_VARIABLE_OP_LABELS: Record<StringVariableOp, string> = {
  "=": "대입 (=)",
  "+=": "이어붙이기 (+=)",
  clear: "비우기",
};
export function isStringVariableOp(value: unknown): value is StringVariableOp {
  return typeof value === "string" && (STRING_VARIABLE_OPS as readonly string[]).includes(value);
}

// 2. 암호 · 문자열 입력 (inputText)
export const INPUT_TEXT_DEFAULT_MAX_LENGTH = 16;
export const INPUT_TEXT_MIN_LENGTH = 1;
export const INPUT_TEXT_MAX_LENGTH = 64;
export function clampInputTextMaxLength(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return INPUT_TEXT_DEFAULT_MAX_LENGTH;
  return Math.min(INPUT_TEXT_MAX_LENGTH, Math.max(INPUT_TEXT_MIN_LENGTH, Math.trunc(value)));
}

// 3. 문서 · 쪽지 열람 (readDocument)
export const DOCUMENT_STYLES = ["parchment", "letter", "stone", "terminal"] as const;
export type DocumentStyle = (typeof DOCUMENT_STYLES)[number];
export const DOCUMENT_STYLE_LABELS: Record<DocumentStyle, string> = {
  parchment: "양피지 일지",
  letter: "서신 · 편지",
  stone: "고대 비석",
  terminal: "단말기 기록",
};
export function isDocumentStyle(value: unknown): value is DocumentStyle {
  return typeof value === "string" && (DOCUMENT_STYLES as readonly string[]).includes(value);
}

// 4. 시전 · 채집 게이지 (actionGauge)
export const ACTION_GAUGE_STYLES = ["gather", "cast", "unlock", "pray"] as const;
export type ActionGaugeStyle = (typeof ACTION_GAUGE_STYLES)[number];
export const ACTION_GAUGE_STYLE_LABELS: Record<ActionGaugeStyle, string> = {
  gather: "채집",
  cast: "시전",
  unlock: "잠금 해제",
  pray: "기도 · 조사",
};
export const ACTION_GAUGE_DEFAULT_DURATION_MS = 1500;
export const ACTION_GAUGE_MIN_DURATION_MS = 300;
export const ACTION_GAUGE_MAX_DURATION_MS = 15_000;
export function isActionGaugeStyle(value: unknown): value is ActionGaugeStyle {
  return typeof value === "string" && (ACTION_GAUGE_STYLES as readonly string[]).includes(value);
}
export function clampActionGaugeDurationMs(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return ACTION_GAUGE_DEFAULT_DURATION_MS;
  return Math.min(ACTION_GAUGE_MAX_DURATION_MS, Math.max(ACTION_GAUGE_MIN_DURATION_MS, Math.trunc(value)));
}

// 5. 장소 · 챕터 배너 (locationBanner)
export const LOCATION_BANNER_THEMES = ["classic", "cinematic", "minimal"] as const;
export type LocationBannerTheme = (typeof LOCATION_BANNER_THEMES)[number];
export const LOCATION_BANNER_THEME_LABELS: Record<LocationBannerTheme, string> = {
  classic: "정통 장식선",
  cinematic: "시네마틱",
  minimal: "심플 좌측",
};
export const LOCATION_BANNER_DEFAULT_DURATION_MS = 2400;
export const LOCATION_BANNER_MIN_DURATION_MS = 600;
export const LOCATION_BANNER_MAX_DURATION_MS = 10_000;
export function isLocationBannerTheme(value: unknown): value is LocationBannerTheme {
  return typeof value === "string" && (LOCATION_BANNER_THEMES as readonly string[]).includes(value);
}
export function clampLocationBannerDurationMs(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return LOCATION_BANNER_DEFAULT_DURATION_MS;
  return Math.min(LOCATION_BANNER_MAX_DURATION_MS, Math.max(LOCATION_BANNER_MIN_DURATION_MS, Math.trunc(value)));
}

// 6. 필드 말풍선 대사 (speechBubble)
export const SPEECH_BUBBLE_MOODS = ["normal", "shout", "whisper", "thought"] as const;
export type SpeechBubbleMood = (typeof SPEECH_BUBBLE_MOODS)[number];
export const SPEECH_BUBBLE_MOOD_LABELS: Record<SpeechBubbleMood, string> = {
  normal: "보통",
  shout: "외침",
  whisper: "속삭임",
  thought: "속마음",
};
export const SPEECH_BUBBLE_DEFAULT_DURATION_MS = 1800;
export const SPEECH_BUBBLE_MIN_DURATION_MS = 400;
export const SPEECH_BUBBLE_MAX_DURATION_MS = 10_000;
export function isSpeechBubbleMood(value: unknown): value is SpeechBubbleMood {
  return typeof value === "string" && (SPEECH_BUBBLE_MOODS as readonly string[]).includes(value);
}
export function clampSpeechBubbleDurationMs(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return SPEECH_BUBBLE_DEFAULT_DURATION_MS;
  return Math.min(SPEECH_BUBBLE_MAX_DURATION_MS, Math.max(SPEECH_BUBBLE_MIN_DURATION_MS, Math.trunc(value)));
}

// 7. 오브젝트 밀기 · 당기기 (pushPullObject)
export const PUSH_PULL_MODES = ["push", "pull"] as const;
export type PushPullMode = (typeof PUSH_PULL_MODES)[number];
export const PUSH_PULL_MODE_LABELS: Record<PushPullMode, string> = {
  push: "밀기",
  pull: "당기기",
};
export const PUSH_PULL_DIRECTIONS = ["fromPlayer", "up", "right", "down", "left"] as const;
export type PushPullDirection = "fromPlayer" | Dir;
export const PUSH_PULL_DIRECTION_LABELS: Record<PushPullDirection, string> = {
  fromPlayer: "주인공 시선 기준",
  up: "위",
  right: "오른쪽",
  down: "아래",
  left: "왼쪽",
};
export function isPushPullMode(value: unknown): value is PushPullMode {
  return typeof value === "string" && (PUSH_PULL_MODES as readonly string[]).includes(value);
}
export function isPushPullDirection(value: unknown): value is PushPullDirection {
  return typeof value === "string" && (PUSH_PULL_DIRECTIONS as readonly string[]).includes(value);
}
export function clampPushPullSteps(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return 1;
  return Math.min(8, Math.max(1, Math.trunc(value)));
}
export function clampPushPullSpeed(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return 3;
  return Math.min(6, Math.max(1, Math.trunc(value)));
}

// 8. 타격 정지 · 임팩트 연출 (impactFrame)
export const IMPACT_FRAME_PRESETS = ["hit", "roar", "collapse", "lightning"] as const;
export type ImpactFramePreset = (typeof IMPACT_FRAME_PRESETS)[number];
export const IMPACT_FRAME_PRESET_LABELS: Record<ImpactFramePreset, string> = {
  hit: "결정적 일격",
  roar: "보스 포효",
  collapse: "지반 붕괴",
  lightning: "낙뢰 섬광",
};
export const IMPACT_FRAME_FLASH_COLORS = ["white", "red", "yellow", "black", "none"] as const;
export type ImpactFrameFlashColor = (typeof IMPACT_FRAME_FLASH_COLORS)[number];
export const IMPACT_FRAME_FLASH_LABELS: Record<ImpactFrameFlashColor, string> = {
  white: "백색 섬광",
  red: "붉은 타격",
  yellow: "황금 번개",
  black: "암전 충격",
  none: "플래시 없음",
};
export const IMPACT_PRESET_DEFAULTS: Record<
  ImpactFramePreset,
  { readonly hitstopMs: number; readonly flashColor: ImpactFrameFlashColor; readonly shakeIntensity: number; readonly durationMs: number }
> = {
  hit: { hitstopMs: 110, flashColor: "white", shakeIntensity: 6, durationMs: 320 },
  roar: { hitstopMs: 70, flashColor: "red", shakeIntensity: 8, durationMs: 650 },
  collapse: { hitstopMs: 50, flashColor: "black", shakeIntensity: 10, durationMs: 900 },
  lightning: { hitstopMs: 140, flashColor: "yellow", shakeIntensity: 7, durationMs: 420 },
};
export function isImpactFramePreset(value: unknown): value is ImpactFramePreset {
  return typeof value === "string" && (IMPACT_FRAME_PRESETS as readonly string[]).includes(value);
}
export function isImpactFrameFlashColor(value: unknown): value is ImpactFrameFlashColor {
  return typeof value === "string" && (IMPACT_FRAME_FLASH_COLORS as readonly string[]).includes(value);
}
export function clampImpactHitstopMs(value: number | undefined, preset: ImpactFramePreset = "hit"): number {
  if (value === undefined || !Number.isFinite(value)) return IMPACT_PRESET_DEFAULTS[preset].hitstopMs;
  return Math.min(600, Math.max(0, Math.trunc(value)));
}
export function clampImpactShakeIntensity(value: number | undefined, preset: ImpactFramePreset = "hit"): number {
  if (value === undefined || !Number.isFinite(value)) return IMPACT_PRESET_DEFAULTS[preset].shakeIntensity;
  return Math.min(12, Math.max(0, Math.trunc(value)));
}
export function clampImpactDurationMs(value: number | undefined, preset: ImpactFramePreset = "hit"): number {
  if (value === undefined || !Number.isFinite(value)) return IMPACT_PRESET_DEFAULTS[preset].durationMs;
  return Math.min(3000, Math.max(100, Math.trunc(value)));
}
