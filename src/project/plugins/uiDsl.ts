// project/plugins/uiDsl.ts — Declarative JSON UI DSL shared by Phase 2 (HUD/Menu/Overlay) and Phase 4 (Editor Tabs).
// Security invariant: ZERO raw HTML/CSS strings, ZERO external URLs (only internal project resourceIds),
// strict node/depth/text limits, and prototype-pollution key rejection.
import { PLUGIN_LIMITS } from "./types";

export const PLUGIN_HUD_SLOTS = [
  "hud.topLeft",
  "hud.topRight",
  "hud.topCenter",
  "hud.bottomLeft",
  "hud.bottomRight",
  "overlay.modal",
  "overlay.qte",
  "overlay.battleHand",
  "toast",
] as const;

export type PluginHudSlot = (typeof PLUGIN_HUD_SLOTS)[number];

export const PLUGIN_UI_TONES = ["default", "muted", "primary", "success", "warning", "danger", "info"] as const;
export type PluginUiTone = (typeof PLUGIN_UI_TONES)[number];

export type UiNode =
  | { readonly kind: "panel"; readonly title?: string; readonly tone?: PluginUiTone; readonly children: readonly UiNode[] }
  | { readonly kind: "row"; readonly gap?: number; readonly wrap?: boolean; readonly children: readonly UiNode[] }
  | { readonly kind: "col"; readonly gap?: number; readonly children: readonly UiNode[] }
  | { readonly kind: "text"; readonly value: string; readonly bold?: boolean; readonly tone?: PluginUiTone; readonly size?: "xs" | "sm" | "md" | "lg" }
  | { readonly kind: "badge"; readonly label: string; readonly tone?: PluginUiTone }
  | { readonly kind: "bar"; readonly label?: string; readonly value: number; readonly max: number; readonly tone?: PluginUiTone; readonly showNumbers?: boolean }
  | { readonly kind: "icon"; readonly resourceId: string; readonly size?: number; readonly alt?: string }
  | { readonly kind: "button"; readonly label: string; readonly actionId: string; readonly payload?: string; readonly tone?: PluginUiTone; readonly disabled?: boolean }
  | { readonly kind: "input"; readonly fieldId: string; readonly label?: string; readonly value: string; readonly placeholder?: string; readonly inputType?: "text" | "number" }
  | { readonly kind: "list"; readonly items: readonly { readonly id: string; readonly label: string; readonly sublabel?: string; readonly badge?: string; readonly actionId?: string; readonly selected?: boolean }[] }
  | { readonly kind: "table"; readonly columns: readonly string[]; readonly rows: readonly (readonly string[])[] }
  | { readonly kind: "divider" }
  | { readonly kind: "spacer"; readonly size?: number };

export type PluginHudScene = "field" | "battle" | "all";

export interface PluginHudOutput {
  readonly slot: PluginHudSlot;
  readonly node: UiNode;
  /** Which play scene displays this HUD widget (defaults to "battle" for overlay.battleHand, else "all"). */
  readonly scene?: PluginHudScene;
}

const FORBIDDEN_KEYS = new Set(["__proto__", "constructor", "prototype"]);
const TONE_SET = new Set<string>(PLUGIN_UI_TONES);
const SLOT_SET = new Set<string>(PLUGIN_HUD_SLOTS);
const SAFE_RESOURCE_ID = /^[a-zA-Z0-9_.:/-]{1,128}$/u;

function cleanText(raw: unknown, maxLen: number = PLUGIN_LIMITS.maxUiTextChars): string {
  if (typeof raw !== "string") return "";
  return raw.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/gu, "").slice(0, maxLen);
}

function cleanTone(raw: unknown): PluginUiTone | undefined {
  return typeof raw === "string" && TONE_SET.has(raw) ? (raw as PluginUiTone) : undefined;
}

function clampInt(raw: unknown, min: number, max: number, fallback: number): number {
  if (typeof raw !== "number" || !Number.isFinite(raw)) return fallback;
  return Math.max(min, Math.min(max, Math.round(raw)));
}

function clampFinite(raw: unknown, fallback: number): number {
  return typeof raw === "number" && Number.isFinite(raw) ? raw : fallback;
}

export interface SanitizeUiOptions {
  readonly allowedResourceIds?: ReadonlySet<string>;
  readonly resourceIdAliases?: Readonly<Record<string, string>>;
}

/**
 * Sanitizes an untrusted UI tree returned by a plugin VM.
 * Returns `null` when malformed or empty; truncates safely at node/depth caps.
 */
export function sanitizeUiNode(raw: unknown, options: SanitizeUiOptions = {}): UiNode | null {
  let remaining = PLUGIN_LIMITS.maxUiNodes;

  const visit = (node: unknown, depth: number): UiNode | null => {
    if (remaining <= 0 || depth > PLUGIN_LIMITS.maxUiDepth) return null;
    if (!node || typeof node !== "object" || Array.isArray(node)) return null;
    const obj = node as Record<string, unknown>;
    if (Object.keys(obj).some((k) => FORBIDDEN_KEYS.has(k))) return null;
    const kind = obj.kind;
    if (typeof kind !== "string") return null;
    remaining -= 1;

    const visitChildren = (rawChildren: unknown): UiNode[] => {
      if (!Array.isArray(rawChildren)) return [];
      const out: UiNode[] = [];
      for (const child of rawChildren) {
        if (remaining <= 0) break;
        const clean = visit(child, depth + 1);
        if (clean) out.push(clean);
      }
      return out;
    };

    switch (kind) {
      case "panel": {
        const title = cleanText(obj.title, 80);
        const tone = cleanTone(obj.tone);
        return { kind: "panel", ...(title ? { title } : {}), ...(tone ? { tone } : {}), children: visitChildren(obj.children) };
      }
      case "row":
        return {
          kind: "row",
          gap: clampInt(obj.gap, 0, 24, 6),
          ...(obj.wrap === true ? { wrap: true } : {}),
          children: visitChildren(obj.children),
        };
      case "col":
        return { kind: "col", gap: clampInt(obj.gap, 0, 24, 6), children: visitChildren(obj.children) };
      case "text": {
        const size = obj.size === "xs" || obj.size === "sm" || obj.size === "md" || obj.size === "lg" ? obj.size : undefined;
        const tone = cleanTone(obj.tone);
        return {
          kind: "text",
          value: cleanText(obj.value),
          ...(obj.bold === true ? { bold: true } : {}),
          ...(tone ? { tone } : {}),
          ...(size ? { size } : {}),
        };
      }
      case "badge": {
        const label = cleanText(obj.label, 60);
        if (!label) return null;
        const tone = cleanTone(obj.tone);
        return { kind: "badge", label, ...(tone ? { tone } : {}) };
      }
      case "bar": {
        const label = cleanText(obj.label, 60);
        const max = Math.max(0.0001, clampFinite(obj.max, 100));
        const value = Math.max(0, Math.min(max, clampFinite(obj.value, 0)));
        const tone = cleanTone(obj.tone);
        return {
          kind: "bar",
          ...(label ? { label } : {}),
          value,
          max,
          ...(tone ? { tone } : {}),
          ...(obj.showNumbers === false ? { showNumbers: false } : { showNumbers: true }),
        };
      }
      case "icon": {
        const rawResourceId = typeof obj.resourceId === "string" ? obj.resourceId.trim() : "";
        const resourceId =
          rawResourceId && options.resourceIdAliases && Object.prototype.hasOwnProperty.call(options.resourceIdAliases, rawResourceId)
            ? options.resourceIdAliases[rawResourceId]!.trim()
            : rawResourceId;
        // Security: forbid external URLs / data URIs / javascript: schemes.
        if (!resourceId || /^https?:|^data:|^javascript:|^file:|\.\./iu.test(resourceId) || !SAFE_RESOURCE_ID.test(resourceId)) {
          return null;
        }
        if (options.allowedResourceIds && !options.allowedResourceIds.has(resourceId)) {
          return null;
        }
        const alt = cleanText(obj.alt, 60);
        return { kind: "icon", resourceId, size: clampInt(obj.size, 12, 64, 24), ...(alt ? { alt } : {}) };
      }
      case "button": {
        const label = cleanText(obj.label, 60);
        const actionId = cleanText(obj.actionId, 64);
        if (!label || !actionId) return null;
        const payload = typeof obj.payload === "string" ? cleanText(obj.payload, 256) : undefined;
        const tone = cleanTone(obj.tone);
        return {
          kind: "button",
          label,
          actionId,
          ...(payload !== undefined ? { payload } : {}),
          ...(tone ? { tone } : {}),
          ...(obj.disabled === true ? { disabled: true } : {}),
        };
      }
      case "input": {
        const fieldId = cleanText(obj.fieldId, 64);
        if (!fieldId) return null;
        const label = cleanText(obj.label, 60);
        const placeholder = cleanText(obj.placeholder, 80);
        const inputType = obj.inputType === "number" ? "number" : "text";
        return {
          kind: "input",
          fieldId,
          ...(label ? { label } : {}),
          value: cleanText(obj.value, 300),
          ...(placeholder ? { placeholder } : {}),
          inputType,
        };
      }
      case "list": {
        const rawItems = Array.isArray(obj.items) ? obj.items.slice(0, 60) : [];
        const items: Array<{ id: string; label: string; sublabel?: string; badge?: string; actionId?: string; selected?: boolean }> = [];
        for (const entry of rawItems) {
          if (!entry || typeof entry !== "object") continue;
          const r = entry as Record<string, unknown>;
          const id = cleanText(r.id, 64);
          const label = cleanText(r.label, 120);
          if (!id || !label) continue;
          const sublabel = cleanText(r.sublabel, 120);
          const badge = cleanText(r.badge, 32);
          const actionId = cleanText(r.actionId, 64);
          items.push({
            id,
            label,
            ...(sublabel ? { sublabel } : {}),
            ...(badge ? { badge } : {}),
            ...(actionId ? { actionId } : {}),
            ...(r.selected === true ? { selected: true } : {}),
          });
        }
        return { kind: "list", items };
      }
      case "table": {
        const columns = Array.isArray(obj.columns)
          ? obj.columns.slice(0, 12).map((c) => cleanText(c, 48))
          : [];
        const rows = Array.isArray(obj.rows)
          ? obj.rows.slice(0, 100).map((row) =>
              Array.isArray(row) ? row.slice(0, Math.max(1, columns.length)).map((cell) => cleanText(cell, 160)) : [],
            )
          : [];
        return { kind: "table", columns, rows };
      }
      case "divider":
        return { kind: "divider" };
      case "spacer":
        return { kind: "spacer", size: clampInt(obj.size, 2, 48, 8) };
      default:
        return null;
    }
  };

  return visit(raw, 0);
}

/** Sanitizes `onHud()` output — accepts either one `{ slot, node, scene? }` object or an array of them (max 4 per plugin). */
export function sanitizeHudOutputs(raw: unknown, options: SanitizeUiOptions = {}): PluginHudOutput[] {
  if (!raw) return [];
  const list = Array.isArray(raw) ? raw.slice(0, 4) : [raw];
  const out: PluginHudOutput[] = [];
  for (const item of list) {
    if (!item || typeof item !== "object") continue;
    const rec = item as Record<string, unknown>;
    if (typeof rec.slot !== "string" || !SLOT_SET.has(rec.slot)) continue;
    const node = sanitizeUiNode(rec.node, options);
    const scene = rec.scene === "field" || rec.scene === "battle" || rec.scene === "all" ? rec.scene : undefined;
    if (node) out.push({ slot: rec.slot as PluginHudSlot, node, ...(scene ? { scene } : {}) });
  }
  return out;
}
