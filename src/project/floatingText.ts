// 머리 위 문구 표시 — 대사창을 열지 않고 인물·칸 위에 짧은 팝업 문구를 띄운다.
// 채집/보상(+1 약초), 함정 피해(-10 HP), 열쇠 필요, 중얼거림 등에 사용한다.

export const FLOATING_TEXT_TONES = [
  "info",
  "reward",
  "damage",
  "heal",
] as const;

export type FloatingTextTone = (typeof FLOATING_TEXT_TONES)[number];

export const FLOATING_TEXT_TONE_LABELS: Record<FloatingTextTone, string> = {
  info: "안내",
  reward: "보상",
  damage: "피해",
  heal: "회복",
};

export const FLOATING_TEXT_TONE_COLORS: Record<FloatingTextTone, string> = {
  info: "#f8fafc",
  reward: "#fbbf24",
  damage: "#f87171",
  heal: "#4ade80",
};

export const FLOATING_TEXT_DEFAULT_DURATION_MS = 1200;
export const FLOATING_TEXT_MIN_DURATION_MS = 200;
export const FLOATING_TEXT_MAX_DURATION_MS = 10_000;

export function isFloatingTextTone(value: unknown): value is FloatingTextTone {
  return typeof value === "string" && (FLOATING_TEXT_TONES as readonly string[]).includes(value);
}

export function floatingTextToneLabel(tone: FloatingTextTone | undefined): string {
  return FLOATING_TEXT_TONE_LABELS[tone ?? "info"];
}

export function clampFloatingTextDurationMs(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return FLOATING_TEXT_DEFAULT_DURATION_MS;
  return Math.min(FLOATING_TEXT_MAX_DURATION_MS, Math.max(FLOATING_TEXT_MIN_DURATION_MS, Math.trunc(value)));
}
