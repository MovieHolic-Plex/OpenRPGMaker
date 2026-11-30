// player/plugins/gameUiTheme.ts — Resolves game-native RPG window chrome for Plugin UI (Phase 2).
//
// Ensures plugin HUDs and ESC menu tabs match the active project's actual visual language
// (pixel-art RPG navy+gold windows & Galmuri pixel font, parchment/collector paper frames,
// or VN look) instead of generic rounded web cards.
import type { Project } from "@/project/types";
import type { PluginUiTone } from "@/project/plugins/uiDsl";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { resolveVnLook } from "@/project/vnLook";
import { menuSkinFor } from "@/player/menuSkins/registry";

export type PluginUiSurface = "hud" | "hub" | "editor";

export interface PluginChromeTheme {
  readonly kind: "pixel-rpg" | "paper-rpg" | "vn" | "editor";
  readonly fontBody: string;
  readonly fontSmall: string;
  readonly pixelCrisp: boolean;
  readonly textShadow: string;
  readonly panelBg: string;
  readonly panelBorder: string;
  readonly panelShadow: string;
  readonly panelRadius: string;
  readonly panelPadding: string;
  readonly cellBg: string;
  readonly cellBorder: string;
  readonly cellSelectedBg: string;
  readonly cellSelectedBorder: string;
  readonly accent: string;
  readonly trackBg: string;
  readonly trackBorder: string;
  readonly barRadius: string;
  readonly barHeight: string;
  readonly chipRadius: string;
  readonly buttonRadius: string;
  readonly dividerColor: string;
  readonly inputBg: string;
  readonly inputColor: string;
  readonly toneColor: Record<PluginUiTone, string>;
  readonly toneBg: Record<PluginUiTone, string>;
  readonly scale: "normal" | "hub";
}

const CSS_COLOR = /^(#[0-9a-f]{3,8}|rgba?\([\d\s.,%]+\)|hsla?\([\d\s.,%deg]+\))$/i;

const PIXEL_TONE_COLOR: Record<PluginUiTone, string> = {
  default: "#f4f6ff",
  muted: "#c4cef4",
  primary: "#ffe27a",
  success: "#7ef2a6",
  warning: "#ffd166",
  danger: "#ff7a7a",
  info: "#86ccff",
};

const PIXEL_TONE_BG: Record<PluginUiTone, string> = {
  default: "rgba(10, 14, 48, 0.55)",
  muted: "rgba(10, 14, 48, 0.42)",
  primary: "rgba(255, 226, 122, 0.16)",
  success: "rgba(126, 242, 166, 0.16)",
  warning: "rgba(255, 209, 102, 0.18)",
  danger: "rgba(255, 122, 122, 0.2)",
  info: "rgba(134, 204, 255, 0.16)",
};

const PAPER_TONE_COLOR: Record<PluginUiTone, string> = {
  default: "#263c45",
  muted: "#5f6e72",
  primary: "#9b3b3b",
  success: "#1e6b45",
  warning: "#9a5b13",
  danger: "#b42b2b",
  info: "#1d5c86",
};

const PAPER_TONE_BG: Record<PluginUiTone, string> = {
  default: "rgba(52, 73, 79, 0.08)",
  muted: "rgba(52, 73, 79, 0.06)",
  primary: "rgba(180, 73, 73, 0.12)",
  success: "rgba(30, 107, 69, 0.12)",
  warning: "rgba(177, 138, 83, 0.18)",
  danger: "rgba(180, 43, 43, 0.14)",
  info: "rgba(29, 92, 134, 0.12)",
};

const EDITOR_TONE_COLOR: Record<PluginUiTone, string> = {
  default: "var(--text-1, #1e293b)",
  muted: "var(--text-2, #64748b)",
  primary: "#1d4ed8",
  success: "#047857",
  warning: "#b45309",
  danger: "#b91c1c",
  info: "#0369a1",
};

const EDITOR_TONE_BG: Record<PluginUiTone, string> = {
  default: "rgba(148, 163, 184, 0.16)",
  muted: "rgba(148, 163, 184, 0.12)",
  primary: "rgba(37, 99, 235, 0.13)",
  success: "rgba(16, 185, 129, 0.14)",
  warning: "rgba(245, 158, 11, 0.15)",
  danger: "rgba(239, 68, 68, 0.14)",
  info: "rgba(14, 165, 233, 0.14)",
};

export const EDITOR_PLUGIN_THEME: PluginChromeTheme = {
  kind: "editor",
  fontBody: "var(--font-ui, system-ui, sans-serif)",
  fontSmall: "var(--font-ui, system-ui, sans-serif)",
  pixelCrisp: false,
  textShadow: "none",
  panelBg: "var(--bg-raised, #ffffff)",
  panelBorder: "1px solid rgba(148, 163, 184, 0.35)",
  panelShadow: "0 1px 4px rgba(0, 0, 0, 0.06)",
  panelRadius: "8px",
  panelPadding: "10px 12px",
  cellBg: "rgba(148, 163, 184, 0.1)",
  cellBorder: "1px solid rgba(148, 163, 184, 0.22)",
  cellSelectedBg: "rgba(37, 99, 235, 0.14)",
  cellSelectedBorder: "1px solid #2563eb",
  accent: "#1d4ed8",
  trackBg: "rgba(148, 163, 184, 0.25)",
  trackBorder: "none",
  barRadius: "999px",
  barHeight: "8px",
  chipRadius: "999px",
  buttonRadius: "6px",
  dividerColor: "rgba(148, 163, 184, 0.28)",
  inputBg: "var(--bg-inset, #f8fafc)",
  inputColor: "var(--text-1, #1e293b)",
  toneColor: EDITOR_TONE_COLOR,
  toneBg: EDITOR_TONE_BG,
  scale: "normal",
};

/** Derives a game-authentic runtime plugin chrome theme from the active project's UI settings. */
export function resolvePluginGameTheme(
  project?: Pick<Project, "system" | "meta">,
  surface: PluginUiSurface = "hud",
): PluginChromeTheme {
  if (surface === "editor") return EDITOR_PLUGIN_THEME;

  const isHub = surface === "hub";
  const winRaw = project?.system.menuTheme?.window;
  const accentRaw = project?.system.menuTheme?.accent;
  const win = winRaw && CSS_COLOR.test(winRaw) ? winRaw : "rgba(24, 33, 106, 1)";
  const accent = accentRaw && CSS_COLOR.test(accentRaw) ? accentRaw : "#ffe27a";

  // 1. Parchment / Collector style (Emerald monster style, paper HUD, or journal skin)
  const skinId = project ? menuSkinFor(project as Project).id : "pixel";
  const isPaper = Boolean(
    project &&
      !isHub &&
      (isEmeraldMonsterStyle(project as Project) ||
        project.system.fieldHud?.panel === "paper" ||
        skinId === "journal"),
  );
  if (isPaper) {
    return {
      kind: "paper-rpg",
      fontBody: "var(--font-pixel-text, var(--font-pixel, monospace))",
      fontSmall: "var(--font-pixel-small, var(--font-pixel, monospace))",
      pixelCrisp: true,
      textShadow: "none",
      panelBg: "linear-gradient(180deg, #fffaf0 0%, #f1e3c4 100%)",
      panelBorder: "2px solid #34494f",
      panelShadow: "inset 0 0 0 1px #fffdf6, 0 2px 0 rgba(36, 51, 56, 0.85)",
      panelRadius: "2px",
      panelPadding: "6px 8px",
      cellBg: "rgba(175, 136, 81, 0.14)",
      cellBorder: "1px solid rgba(52, 73, 79, 0.35)",
      cellSelectedBg: "rgba(180, 73, 73, 0.14)",
      cellSelectedBorder: "1px solid #b44949",
      accent: "#b44949",
      trackBg: "rgba(52, 73, 79, 0.22)",
      trackBorder: "1px solid rgba(52, 73, 79, 0.45)",
      barRadius: "0px",
      barHeight: "6px",
      chipRadius: "1px",
      buttonRadius: "1px",
      dividerColor: "rgba(52, 73, 79, 0.28)",
      inputBg: "#fffdf6",
      inputColor: "#263c45",
      toneColor: PAPER_TONE_COLOR,
      toneBg: PAPER_TONE_BG,
      scale: "normal",
    };
  }

  // 2. Visual Novel look
  const vnLook = project ? resolveVnLook(project as Project) : null;
  if (vnLook?.uiTheme === "match" && !isHub) {
    return {
      kind: "vn",
      fontBody: "var(--runtime-ui-font, var(--font-ui, sans-serif))",
      fontSmall: "var(--runtime-ui-font, var(--font-ui, sans-serif))",
      pixelCrisp: false,
      textShadow: "0 1px 2px rgba(0, 0, 0, 0.65)",
      panelBg: "var(--runtime-glass-panel, rgba(16, 18, 34, 0.86))",
      panelBorder: "1px solid var(--runtime-glass-hairline-strong, rgba(180, 196, 240, 0.36))",
      panelShadow: "0 4px 14px rgba(3, 5, 14, 0.48)",
      panelRadius: "4px",
      panelPadding: "7px 10px",
      cellBg: "rgba(255, 255, 255, 0.05)",
      cellBorder: "1px solid rgba(180, 196, 240, 0.22)",
      cellSelectedBg: "rgba(255, 226, 122, 0.14)",
      cellSelectedBorder: `1px solid ${accent}`,
      accent,
      trackBg: "rgba(4, 6, 16, 0.72)",
      trackBorder: "1px solid rgba(180, 196, 240, 0.28)",
      barRadius: "2px",
      barHeight: "6px",
      chipRadius: "2px",
      buttonRadius: "3px",
      dividerColor: "rgba(180, 196, 240, 0.24)",
      inputBg: "rgba(6, 10, 26, 0.75)",
      inputColor: "#f4f6ff",
      toneColor: { ...PIXEL_TONE_COLOR, primary: accent },
      toneBg: PIXEL_TONE_BG,
      scale: "normal",
    };
  }

  // 3. Default Retro Pixel-Art RPG window chrome (matches hubMenu.css & pixelWindows.css)
  if (isHub) {
    return {
      kind: "pixel-rpg",
      fontBody: "var(--font-pixel-text, var(--font-pixel, monospace))",
      fontSmall: "var(--font-pixel-small, var(--font-pixel, monospace))",
      pixelCrisp: true,
      textShadow: "1px 1px 0 #000",
      panelBg: "transparent",
      panelBorder: "none",
      panelShadow: "none",
      panelRadius: "0px",
      panelPadding: "2px 0",
      cellBg: "var(--hub-cell, rgba(0, 0, 0, 0.25))",
      cellBorder: "1px solid var(--hub-line, rgba(150, 170, 240, 0.45))",
      cellSelectedBg: "var(--hub-accent-soft, rgba(255, 226, 122, 0.16))",
      cellSelectedBorder: `1px solid var(--hub-accent, ${accent})`,
      accent: `var(--hub-accent, ${accent})`,
      trackBg: "var(--hub-track, rgba(0, 0, 0, 0.45))",
      trackBorder: "1px solid rgba(150, 170, 240, 0.35)",
      barRadius: "0px",
      barHeight: "4px",
      chipRadius: "0px",
      buttonRadius: "0px",
      dividerColor: "var(--hub-line, rgba(150, 170, 240, 0.35))",
      inputBg: "rgba(0, 0, 0, 0.38)",
      inputColor: "var(--hub-ink, #f4f6ff)",
      toneColor: { ...PIXEL_TONE_COLOR, primary: accent },
      toneBg: PIXEL_TONE_BG,
      scale: "hub",
    };
  }

  return {
    kind: "pixel-rpg",
    fontBody: "var(--font-pixel-text, var(--font-pixel, monospace))",
    fontSmall: "var(--font-pixel-small, var(--font-pixel, monospace))",
    pixelCrisp: true,
    textShadow: "1px 1px 0 #070a26",
    panelBg: `linear-gradient(180deg, color-mix(in srgb, ${win} 86%, #0b1130) 0%, color-mix(in srgb, ${win} 52%, #050816) 100%)`,
    panelBorder: "2px solid rgba(223, 227, 246, 0.88)",
    panelShadow:
      "0 0 0 1px rgba(8, 12, 36, 0.96), inset 0 0 0 1px rgba(10, 14, 48, 0.85), inset 0 0 0 2px rgba(150, 170, 240, 0.28), 0 3px 0 rgba(4, 7, 20, 0.5)",
    panelRadius: "2px",
    panelPadding: "6px 8px",
    cellBg: "rgba(6, 10, 32, 0.45)",
    cellBorder: "1px solid rgba(150, 170, 240, 0.4)",
    cellSelectedBg: "rgba(255, 226, 122, 0.16)",
    cellSelectedBorder: `1px solid ${accent}`,
    accent,
    trackBg: "rgba(6, 10, 32, 0.85)",
    trackBorder: "1px solid rgba(175, 198, 255, 0.45)",
    barRadius: "0px",
    barHeight: "7px",
    chipRadius: "0px",
    buttonRadius: "0px",
    dividerColor: "rgba(150, 170, 240, 0.35)",
    inputBg: "rgba(6, 10, 32, 0.72)",
    inputColor: "#f4f6ff",
    toneColor: { ...PIXEL_TONE_COLOR, primary: accent },
    toneBg: PIXEL_TONE_BG,
    scale: "normal",
  };
}
