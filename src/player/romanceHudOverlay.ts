/**
 * Universal Romance Sim HUD Overlay (`createRomanceHudOverlay` & `spawnAffectionPopup`).
 *
 *  1. Compact D-Day & Time Phase HUD (`D-7 월 · 방과후 ●●○`)
 *  2. Smooth CSS time-of-day tint overlay (`morning` sky-blue, `day` clear, `evening` sunset amber, `night` deep neon navy)
 *  3. Floating pixel affection popup (`+15 ♥` / `-10 💔`) rising and fading cleanly
 */
import "@/styles/runtime/messengerOverlay.css";
import {
  PHASE_TINT_PRESETS,
  ROMANCE_PHASE_LABELS,
  type RomanceTimePhase,
} from "@/project/romanceSim";

export interface RomanceHudState {
  /** Current campaign day (1-based). */
  readonly day: number;
  /** Final day for D-Day countdown (e.g. 7 → Day 1 shows `D-7` or `D-6` via remainingDays). */
  readonly maxDay?: number;
  /** Optional explicit weekday label (e.g. `"월"`). Defaults to Korean Mon..Sun cycle by `day`. */
  readonly weekdayLabel?: string;
  readonly phase: RomanceTimePhase;
  /** Number of action slots remaining today (or used if `slotsUsed` is given). */
  readonly slotsRemaining?: number;
  readonly slotsUsed?: number;
  readonly slotsPerDay?: number;
  /** Optional double-booking warning count. */
  readonly conflictCount?: number;
  readonly visible?: boolean;
}

export interface AffectionPopupOptions {
  /** Optional label prefix such as character name (e.g. `"하윤"`). */
  readonly label?: string;
  /** Lifetime in ms before DOM removal. Defaults to 1200ms. */
  readonly durationMs?: number;
}

export interface RomanceHudOverlayController {
  readonly hud: HTMLDivElement;
  readonly tintLayer: HTMLDivElement;
  update(state: RomanceHudState): void;
  setPhase(phase: RomanceTimePhase): void;
  setVisible(visible: boolean): void;
  spawnAffectionPopup(x: number, y: number, delta: number, options?: AffectionPopupOptions): HTMLDivElement | null;
  destroy(): void;
}

const WEEKDAYS_KO = ["월", "화", "수", "목", "금", "토", "일"] as const;

const PHASE_ICON: Readonly<Record<RomanceTimePhase, string>> = {
  morning: "🌤",
  day: "☀",
  evening: "🌇",
  night: "🌙",
};

function formatSlotDots(slotsRemaining: number, slotsPerDay: number): string {
  const total = Math.max(1, Math.min(12, Math.trunc(slotsPerDay)));
  const rem = Math.max(0, Math.min(total, Math.trunc(slotsRemaining)));
  return `${"●".repeat(rem)}${"○".repeat(total - rem)}`;
}

function formatDdayText(day: number, maxDay?: number): string {
  if (typeof maxDay === "number" && Number.isFinite(maxDay)) {
    const remaining = Math.max(0, Math.trunc(maxDay) - Math.trunc(day) + 1);
    return remaining === 0 ? "D-DAY" : `D-${remaining}`;
  }
  return `Day ${Math.max(1, Math.trunc(day))}`;
}

/**
 * Spawns a floating pixel affection popup (`+15 ♥` / `-10 💔`) at stage-relative `(x, y)` pixels.
 * Automatically removes itself after the CSS rise/fade animation finishes.
 */
export function spawnAffectionPopup(
  host: HTMLElement,
  x: number,
  y: number,
  delta: number,
  options: AffectionPopupOptions = {},
): HTMLDivElement | null {
  if (!Number.isFinite(delta) || delta === 0) return null;

  const popup = document.createElement("div");
  popup.className = "oprn-affection-popup";
  popup.dataset.testid = "romance-affection-popup";
  popup.dataset.delta = String(delta);

  const isPositive = delta > 0;
  const isBig = delta >= 15;
  popup.dataset.tone = isBig ? "big-positive" : isPositive ? "positive" : "negative";

  const sign = isPositive ? "+" : "";
  const icon = isBig ? "♥♥" : isPositive ? "♥" : "💔";
  const prefix = options.label ? `${options.label} ` : "";
  popup.textContent = `${prefix}${sign}${Math.trunc(delta)} ${icon}`;
  popup.style.left = `${Math.round(x)}px`;
  popup.style.top = `${Math.round(y)}px`;

  host.append(popup);

  const durationMs = Math.max(300, options.durationMs ?? 1200);
  const cleanup = (): void => {
    popup.remove();
  };
  popup.addEventListener("animationend", cleanup, { once: true });
  setTimeout(cleanup, durationMs + 120);
  return popup;
}

export function createRomanceHudOverlay(
  host: HTMLElement,
  initial?: RomanceHudState,
): RomanceHudOverlayController {
  const tintLayer = document.createElement("div");
  tintLayer.className = "oprn-romance-tint";
  tintLayer.dataset.testid = "romance-phase-tint";

  const hud = document.createElement("div");
  hud.className = "oprn-romance-hud";
  hud.dataset.testid = "romance-dday-hud";

  const ddaySpan = document.createElement("span");
  ddaySpan.className = "oprn-romance-hud-dday";

  const phaseSpan = document.createElement("span");
  phaseSpan.className = "oprn-romance-hud-phase";

  const dotsSpan = document.createElement("span");
  dotsSpan.className = "oprn-romance-hud-dots";

  const conflictSpan = document.createElement("span");
  conflictSpan.className = "oprn-romance-hud-conflict";
  conflictSpan.hidden = true;

  hud.append(ddaySpan, phaseSpan, dotsSpan, conflictSpan);
  host.append(tintLayer, hud);

  function setPhase(phase: RomanceTimePhase): void {
    const preset = PHASE_TINT_PRESETS[phase];
    tintLayer.dataset.phase = phase;
    tintLayer.style.backgroundColor = preset.cssColor;
    tintLayer.style.mixBlendMode = preset.mixBlendMode;
    tintLayer.style.opacity = preset.alpha > 0 ? "1" : "0";
  }

  function update(state: RomanceHudState): void {
    const day = Math.max(1, Math.trunc(state.day));
    const weekday = state.weekdayLabel ?? WEEKDAYS_KO[(day - 1) % WEEKDAYS_KO.length]!;
    const dday = formatDdayText(day, state.maxDay);
    const phaseLabel = ROMANCE_PHASE_LABELS[state.phase];
    const slotsPerDay = state.slotsPerDay ?? 3;
    const slotsRemaining =
      state.slotsRemaining !== undefined
        ? state.slotsRemaining
        : Math.max(0, slotsPerDay - (state.slotsUsed ?? 0));

    ddaySpan.textContent = `${dday} ${weekday}`;
    phaseSpan.textContent = `· ${PHASE_ICON[state.phase]} ${phaseLabel}`;
    dotsSpan.textContent = formatSlotDots(slotsRemaining, slotsPerDay);
    hud.dataset.phase = state.phase;

    const conflicts = state.conflictCount ?? 0;
    if (conflicts > 0) {
      conflictSpan.hidden = false;
      conflictSpan.textContent = `⚠${conflicts}`;
    } else {
      conflictSpan.hidden = true;
      conflictSpan.textContent = "";
    }

    if (state.visible !== undefined) {
      hud.hidden = !state.visible;
    }

    setPhase(state.phase);
  }

  if (initial) {
    update(initial);
  } else {
    setPhase("day");
    hud.hidden = true;
  }

  return {
    hud,
    tintLayer,
    update,
    setPhase,
    setVisible(visible: boolean) {
      hud.hidden = !visible;
    },
    spawnAffectionPopup(x: number, y: number, delta: number, options?: AffectionPopupOptions) {
      return spawnAffectionPopup(host, x, y, delta, options);
    },
    destroy() {
      tintLayer.remove();
      hud.remove();
    },
  };
}
