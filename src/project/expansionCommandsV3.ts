// 3차 확장 이벤트 커맨드 10종의 단일 어휘·기본값·정규화 소스.
// (1) inspectHotspot, (2) combinationLock, (3) characterLeap, (4) throwProjectile,
// (5) toastNotification, (6) bossIntroCard, (7) radialChoiceWheel, (8) scrollingText,
// (9) visionCone, (10) crisisCountdown.

// 1. 장면 포인트 조사 (inspectHotspot)
export interface InspectHotspotItem {
  readonly label: string;
  readonly x: number;
  readonly y: number;
  readonly clueText: string;
  readonly switchId?: string;
}

export const INSPECT_HOTSPOT_MIN_COORD = 5;
export const INSPECT_HOTSPOT_MAX_COORD = 95;
export function clampHotspotCoord(value: number | undefined, fallback = 50): number {
  if (value === undefined || !Number.isFinite(value)) return fallback;
  return Math.min(INSPECT_HOTSPOT_MAX_COORD, Math.max(INSPECT_HOTSPOT_MIN_COORD, Math.round(value)));
}

// 2. 다이얼 · 자물쇠 퍼즐 (combinationLock)
export const LOCK_PUZZLE_MODES = ["digits", "runes", "gems"] as const;
export type LockPuzzleMode = (typeof LOCK_PUZZLE_MODES)[number];
export const LOCK_PUZZLE_MODE_LABELS: Record<LockPuzzleMode, string> = {
  digits: "숫자 드럼 (0~9)",
  runes: "방향 룬 (▲▶▼◀)",
  gems: "보석 슬롯 (적청녹황)",
};
export const LOCK_PUZZLE_ALPHABETS: Record<LockPuzzleMode, readonly string[]> = {
  digits: ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
  runes: ["▲", "▶", "▼", "◀"],
  gems: ["적", "청", "녹", "황"],
};
export function isLockPuzzleMode(value: unknown): value is LockPuzzleMode {
  return typeof value === "string" && (LOCK_PUZZLE_MODES as readonly string[]).includes(value);
}
export function normalizeLockAnswer(answer: string | undefined, mode: LockPuzzleMode): string {
  const alphabet = LOCK_PUZZLE_ALPHABETS[mode];
  const rawChars = [...(answer ?? "").trim()].filter((ch) => alphabet.includes(ch));
  if (rawChars.length >= 2) return rawChars.slice(0, 6).join("");
  if (mode === "runes") return "▲▶▼";
  if (mode === "gems") return "적청녹";
  return "739";
}

// 3. 점프 · 포물선 도약 (characterLeap)
export const LEAP_MIN_OFFSET = -8;
export const LEAP_MAX_OFFSET = 8;
export const LEAP_DEFAULT_HEIGHT_PX = 20;
export const LEAP_MIN_HEIGHT_PX = 6;
export const LEAP_MAX_HEIGHT_PX = 64;
export const LEAP_DEFAULT_DURATION_MS = 380;
export const LEAP_MIN_DURATION_MS = 120;
export const LEAP_MAX_DURATION_MS = 2000;
export function clampLeapOffset(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return 0;
  return Math.min(LEAP_MAX_OFFSET, Math.max(LEAP_MIN_OFFSET, Math.trunc(value)));
}
export function clampLeapHeightPx(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return LEAP_DEFAULT_HEIGHT_PX;
  return Math.min(LEAP_MAX_HEIGHT_PX, Math.max(LEAP_MIN_HEIGHT_PX, Math.round(value)));
}
export function clampLeapDurationMs(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return LEAP_DEFAULT_DURATION_MS;
  return Math.min(LEAP_MAX_DURATION_MS, Math.max(LEAP_MIN_DURATION_MS, Math.round(value)));
}

// 4. 투사체 · 원거리 투척 (throwProjectile)
export const PROJECTILE_STYLES = ["arrow", "stone", "fireball", "magic", "gift"] as const;
export type ProjectileStyle = (typeof PROJECTILE_STYLES)[number];
export const PROJECTILE_STYLE_LABELS: Record<ProjectileStyle, string> = {
  arrow: "화살 · 투창",
  stone: "돌멩이 · 투석",
  fireball: "화염구",
  magic: "비전 구체",
  gift: "꾸러미 · 아이템",
};
export const PROJECTILE_DEFAULT_ARC_PX = 16;
export const PROJECTILE_MIN_ARC_PX = 0;
export const PROJECTILE_MAX_ARC_PX = 64;
export const PROJECTILE_DEFAULT_DURATION_MS = 420;
export const PROJECTILE_MIN_DURATION_MS = 120;
export const PROJECTILE_MAX_DURATION_MS = 3000;
export function isProjectileStyle(value: unknown): value is ProjectileStyle {
  return typeof value === "string" && (PROJECTILE_STYLES as readonly string[]).includes(value);
}
export function clampProjectileArcPx(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return PROJECTILE_DEFAULT_ARC_PX;
  return Math.min(PROJECTILE_MAX_ARC_PX, Math.max(PROJECTILE_MIN_ARC_PX, Math.round(value)));
}
export function clampProjectileDurationMs(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return PROJECTILE_DEFAULT_DURATION_MS;
  return Math.min(PROJECTILE_MAX_DURATION_MS, Math.max(PROJECTILE_MIN_DURATION_MS, Math.round(value)));
}

// 5. 획득 · 알림 토스트 (toastNotification)
export const TOAST_TONES = ["item", "gold", "quest", "unlock", "warning"] as const;
export type ToastTone = (typeof TOAST_TONES)[number];
export const TOAST_TONE_LABELS: Record<ToastTone, string> = {
  item: "아이템 획득",
  gold: "골드 보상",
  quest: "퀘스트 갱신",
  unlock: "해금 · 발견",
  warning: "위험 · 경고",
};
export const TOAST_DEFAULT_DURATION_MS = 2200;
export const TOAST_MIN_DURATION_MS = 600;
export const TOAST_MAX_DURATION_MS = 8000;
export function isToastTone(value: unknown): value is ToastTone {
  return typeof value === "string" && (TOAST_TONES as readonly string[]).includes(value);
}
export function clampToastDurationMs(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return TOAST_DEFAULT_DURATION_MS;
  return Math.min(TOAST_MAX_DURATION_MS, Math.max(TOAST_MIN_DURATION_MS, Math.round(value)));
}

// 6. 보스 · 강적 등장 컷인 (bossIntroCard)
export const BOSS_INTRO_THEMES = ["boss", "rival", "mystery", "duel"] as const;
export type BossIntroTheme = (typeof BOSS_INTRO_THEMES)[number];
export const BOSS_INTRO_THEME_LABELS: Record<BossIntroTheme, string> = {
  boss: "보스 강림 (심홍)",
  rival: "숙적 대치 (푸른빛)",
  mystery: "미지의 존재 (보랏빛)",
  duel: "결투 개시 (황금)",
};
export const BOSS_INTRO_DEFAULT_DURATION_MS = 2400;
export const BOSS_INTRO_MIN_DURATION_MS = 800;
export const BOSS_INTRO_MAX_DURATION_MS = 8000;
export function isBossIntroTheme(value: unknown): value is BossIntroTheme {
  return typeof value === "string" && (BOSS_INTRO_THEMES as readonly string[]).includes(value);
}
export function clampBossIntroDurationMs(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return BOSS_INTRO_DEFAULT_DURATION_MS;
  return Math.min(BOSS_INTRO_MAX_DURATION_MS, Math.max(BOSS_INTRO_MIN_DURATION_MS, Math.round(value)));
}

// 8. 서사 · 스태프롤 스크롤 (scrollingText)
export const SCROLL_BACKDROP_STYLES = ["dim", "black", "transparent"] as const;
export type ScrollBackdropStyle = (typeof SCROLL_BACKDROP_STYLES)[number];
export const SCROLL_BACKDROP_LABELS: Record<ScrollBackdropStyle, string> = {
  dim: "반투명 어둠막",
  black: "완전 암전",
  transparent: "배경 그대로",
};
export const SCROLL_DEFAULT_SPEED = 28;
export const SCROLL_MIN_SPEED = 10;
export const SCROLL_MAX_SPEED = 120;
export function isScrollBackdropStyle(value: unknown): value is ScrollBackdropStyle {
  return typeof value === "string" && (SCROLL_BACKDROP_STYLES as readonly string[]).includes(value);
}
export function clampScrollSpeed(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return SCROLL_DEFAULT_SPEED;
  return Math.min(SCROLL_MAX_SPEED, Math.max(SCROLL_MIN_SPEED, Math.round(value)));
}

// 9. 경비 시야각 콘 표시 (visionCone)
export const VISION_CONE_MODES = ["enable", "disable"] as const;
export type VisionConeMode = (typeof VISION_CONE_MODES)[number];
export const VISION_CONE_MODE_LABELS: Record<VisionConeMode, string> = {
  enable: "시야 켜기",
  disable: "시야 끄기",
};
export const VISION_CONE_COLORS = ["amber", "red", "cyan"] as const;
export type VisionConeColor = (typeof VISION_CONE_COLORS)[number];
export const VISION_CONE_COLOR_LABELS: Record<VisionConeColor, string> = {
  amber: "호박색 경계",
  red: "적색 위험",
  cyan: "청록 탐지",
};
export const VISION_CONE_DEFAULT_RANGE = 4;
export const VISION_CONE_MIN_RANGE = 1;
export const VISION_CONE_MAX_RANGE = 8;
export const VISION_CONE_DEFAULT_ANGLE = 70;
export const VISION_CONE_MIN_ANGLE = 25;
export const VISION_CONE_MAX_ANGLE = 150;
export function isVisionConeMode(value: unknown): value is VisionConeMode {
  return typeof value === "string" && (VISION_CONE_MODES as readonly string[]).includes(value);
}
export function isVisionConeColor(value: unknown): value is VisionConeColor {
  return typeof value === "string" && (VISION_CONE_COLORS as readonly string[]).includes(value);
}
export function clampVisionRange(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return VISION_CONE_DEFAULT_RANGE;
  return Math.min(VISION_CONE_MAX_RANGE, Math.max(VISION_CONE_MIN_RANGE, Math.round(value)));
}
export function clampVisionAngle(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return VISION_CONE_DEFAULT_ANGLE;
  return Math.min(VISION_CONE_MAX_ANGLE, Math.max(VISION_CONE_MIN_ANGLE, Math.round(value)));
}

// 10. 위기 탈출 카운트다운 (crisisCountdown)
export const CRISIS_COUNTDOWN_MODES = ["start", "stop"] as const;
export type CrisisCountdownMode = (typeof CRISIS_COUNTDOWN_MODES)[number];
export const CRISIS_COUNTDOWN_MODE_LABELS: Record<CrisisCountdownMode, string> = {
  start: "카운트 시작",
  stop: "카운트 중지",
};
export const CRISIS_COUNTDOWN_STYLES = ["danger", "arcane", "stealth"] as const;
export type CrisisCountdownStyle = (typeof CRISIS_COUNTDOWN_STYLES)[number];
export const CRISIS_COUNTDOWN_STYLE_LABELS: Record<CrisisCountdownStyle, string> = {
  danger: "붕괴 · 폭발 (적색)",
  arcane: "봉인 · 마력 (자색)",
  stealth: "발각 · 추적 (황색)",
};
export const CRISIS_DEFAULT_DURATION_SEC = 30;
export const CRISIS_MIN_DURATION_SEC = 3;
export const CRISIS_MAX_DURATION_SEC = 600;
export function isCrisisCountdownMode(value: unknown): value is CrisisCountdownMode {
  return typeof value === "string" && (CRISIS_COUNTDOWN_MODES as readonly string[]).includes(value);
}
export function isCrisisCountdownStyle(value: unknown): value is CrisisCountdownStyle {
  return typeof value === "string" && (CRISIS_COUNTDOWN_STYLES as readonly string[]).includes(value);
}
export function clampCrisisDurationSec(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return CRISIS_DEFAULT_DURATION_SEC;
  return Math.min(CRISIS_MAX_DURATION_SEC, Math.max(CRISIS_MIN_DURATION_SEC, Math.round(value)));
}
