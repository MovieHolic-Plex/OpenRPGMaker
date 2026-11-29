// player/plugins/uiRenderer.ts — Host-only safe renderer for OPRN Plugin Declarative UI DSL (Phase 2 & Phase 4).
//
// Security L4 invariants:
// - ZERO innerHTML / insertAdjacentHTML / style attribute strings from plugin data (textContent ONLY).
// - Images/icons resolve ONLY internal project resourceIds via host-provided resolver (zero external URLs).
// - Modals and custom tabs always carry a host-owned "플러그인" provenance badge (anti-phishing).
// - Inherits active project RPG window chrome (pixel-art navy+gold / collector paper / VN / editor)
//   via inline tokens + existing runtime font/theme CSS vars so CSS surface ratchets stay at 0 regressions.
import type { Project } from "@/project/types";
import type { PluginHudSlot, PluginUiTone, UiNode } from "@/project/plugins/uiDsl";
import type { RenderedHudEntry } from "./pluginHost";
import { resolvePluginGameTheme, type PluginChromeTheme, type PluginUiSurface } from "./gameUiTheme";

export interface PluginUiRenderCallbacks {
  readonly onAction?: (actionId: string, payload?: string) => void;
  readonly onInputChange?: (fieldId: string, value: string) => void;
  readonly resolveResourceUrl?: (resourceId: string) => string | undefined;
  /** Shows a fixed provenance badge on root panel/modal ("플러그인 UI · <name>"). */
  readonly provenanceLabel?: string;
  /** "hud" (field/battle RPG chrome), "hub" (inside scaled Hub ESC menu board), or "editor" (DB tab). */
  readonly surface?: PluginUiSurface;
  /** Project used to derive matching RPG chrome when `theme` is not passed explicitly. */
  readonly project?: Pick<Project, "system" | "meta">;
  /** Optional pre-resolved chrome theme. */
  readonly theme?: PluginChromeTheme;
}

function makeEl<K extends keyof HTMLElementTagNameMap>(tag: K, doc: Document): HTMLElementTagNameMap[K] {
  return doc.createElement(tag);
}

function applyTypography(el: HTMLElement, theme: PluginChromeTheme, small = false): void {
  el.style.fontFamily = small ? theme.fontSmall : theme.fontBody;
  el.style.textShadow = theme.textShadow;
  el.style.fontVariantNumeric = "tabular-nums";
  if (theme.pixelCrisp) {
    el.style.setProperty("-webkit-font-smoothing", "none");
  }
}

/** Renders one sanitized `UiNode` tree into safe DOM nodes (strictly `textContent`, zero HTML parsing). */
export function renderPluginUiNode(node: UiNode, callbacks: PluginUiRenderCallbacks = {}, doc: Document = document): HTMLElement {
  const surface = callbacks.surface ?? "hud";
  const theme = callbacks.theme ?? resolvePluginGameTheme(callbacks.project, surface);
  const isHub = theme.scale === "hub";
  const TONE_COLOR = theme.toneColor;
  const TONE_BG = theme.toneBg;

  const render = (n: UiNode, isRoot = false): HTMLElement => {
    switch (n.kind) {
      case "panel": {
        const box = makeEl("div", doc);
        applyTypography(box, theme, false);
        const nestedInHub = isHub && !isRoot;
        box.style.background = nestedInHub ? theme.cellBg : theme.panelBg;
        box.style.color = TONE_COLOR.default;
        box.style.border = nestedInHub
          ? n.tone
            ? `1px solid ${TONE_COLOR[n.tone]}`
            : theme.cellBorder
          : theme.panelBorder;
        if (!isHub && n.tone && theme.kind !== "pixel-rpg") {
          box.style.borderColor = TONE_COLOR[n.tone];
        }
        box.style.borderRadius = theme.panelRadius;
        box.style.padding = nestedInHub ? "4px 6px" : theme.panelPadding;
        box.style.display = "flex";
        box.style.flexDirection = "column";
        box.style.gap = isHub ? "4px" : "5px";
        box.style.boxShadow = nestedInHub ? "none" : theme.panelShadow;
        if (n.title) {
          const head = makeEl("div", doc);
          applyTypography(head, theme, isHub);
          head.style.fontWeight = theme.pixelCrisp ? "400" : "700";
          head.style.fontSize = isHub ? "12px" : theme.pixelCrisp ? "12px" : "12px";
          head.style.lineHeight = isHub ? "14px" : "1.25";
          head.style.color = n.tone
            ? TONE_COLOR[n.tone]
            : theme.kind === "pixel-rpg"
              ? theme.accent
              : TONE_COLOR.default;
          if (theme.kind === "pixel-rpg" && !isHub) {
            head.style.paddingBottom = "3px";
            head.style.borderBottom = `1px solid ${theme.dividerColor}`;
          }
          head.textContent = n.title;
          box.append(head);
        }
        for (const child of n.children) box.append(render(child, false));
        return box;
      }
      case "row": {
        const row = makeEl("div", doc);
        row.style.display = "flex";
        row.style.flexDirection = "row";
        row.style.alignItems = "center";
        row.style.gap = `${isHub ? Math.min(n.gap ?? 4, 6) : n.gap ?? 6}px`;
        if (n.wrap) row.style.flexWrap = "wrap";
        for (const child of n.children) row.append(render(child, false));
        return row;
      }
      case "col": {
        const col = makeEl("div", doc);
        col.style.display = "flex";
        col.style.flexDirection = "column";
        col.style.gap = `${isHub ? Math.min(n.gap ?? 4, 6) : n.gap ?? 5}px`;
        for (const child of n.children) col.append(render(child, false));
        return col;
      }
      case "text": {
        const span = makeEl("div", doc);
        const useSmall = n.size === "xs" || n.size === "sm";
        applyTypography(span, theme, useSmall);
        span.textContent = n.value;
        span.style.color = TONE_COLOR[n.tone ?? "default"];
        span.style.fontWeight = theme.pixelCrisp ? "400" : n.bold ? "700" : "400";
        if (isHub) {
          span.style.fontSize = n.size === "lg" ? "12px" : useSmall ? "10px" : "11px";
          span.style.lineHeight = useSmall ? "12px" : "14px";
        } else if (theme.pixelCrisp) {
          span.style.fontSize = n.size === "xs" ? "10px" : n.size === "sm" ? "11px" : n.size === "lg" ? "14px" : "12px";
          span.style.lineHeight = "1.35";
        } else {
          span.style.fontSize = n.size === "xs" ? "10px" : n.size === "sm" ? "11px" : n.size === "lg" ? "15px" : "12.5px";
          span.style.lineHeight = "1.4";
        }
        return span;
      }
      case "badge": {
        const badge = makeEl("span", doc);
        const tone: PluginUiTone = n.tone ?? "default";
        applyTypography(badge, theme, true);
        badge.textContent = n.label;
        badge.style.display = "inline-flex";
        badge.style.alignItems = "center";
        badge.style.alignSelf = "flex-start";
        badge.style.padding = isHub ? "1px 4px" : theme.pixelCrisp ? "2px 6px" : "2px 7px";
        badge.style.borderRadius = theme.chipRadius;
        badge.style.fontSize = isHub ? "10px" : "11px";
        badge.style.lineHeight = isHub ? "12px" : "1.2";
        badge.style.fontWeight = theme.pixelCrisp ? "400" : "600";
        badge.style.color = TONE_COLOR[tone];
        badge.style.background = TONE_BG[tone];
        badge.style.border = `1px solid ${TONE_COLOR[tone]}`;
        return badge;
      }
      case "bar": {
        const wrap = makeEl("div", doc);
        applyTypography(wrap, theme, true);
        wrap.style.display = "flex";
        wrap.style.flexDirection = "column";
        wrap.style.gap = isHub ? "2px" : "3px";
        wrap.style.minWidth = isHub ? "100px" : "124px";
        if (n.label || n.showNumbers !== false) {
          const top = makeEl("div", doc);
          top.style.display = "flex";
          top.style.justifyContent = "space-between";
          top.style.alignItems = "baseline";
          top.style.gap = "8px";
          top.style.fontSize = isHub ? "10px" : "11px";
          top.style.lineHeight = isHub ? "12px" : "1.2";
          const lbl = makeEl("span", doc);
          lbl.style.fontWeight = theme.pixelCrisp ? "400" : "600";
          lbl.style.color = theme.kind === "pixel-rpg" ? TONE_COLOR.muted : TONE_COLOR.default;
          lbl.textContent = n.label ?? "";
          top.append(lbl);
          if (n.showNumbers !== false) {
            const num = makeEl("span", doc);
            num.style.color = TONE_COLOR.default;
            num.textContent = `${Math.round(n.value)}/${Math.round(n.max)}`;
            top.append(num);
          }
          wrap.append(top);
        }
        const track = makeEl("div", doc);
        track.style.height = theme.barHeight;
        track.style.borderRadius = theme.barRadius;
        track.style.background = theme.trackBg;
        if (theme.trackBorder !== "none") track.style.border = theme.trackBorder;
        track.style.overflow = "hidden";
        const fill = makeEl("div", doc);
        const pct = Math.max(0, Math.min(100, (n.value / Math.max(0.0001, n.max)) * 100));
        fill.style.width = `${pct.toFixed(1)}%`;
        fill.style.height = "100%";
        fill.style.background = TONE_COLOR[n.tone ?? "primary"];
        fill.style.borderRadius = theme.barRadius;
        if (theme.pixelCrisp) {
          fill.style.boxShadow = "inset 0 1px 0 rgba(255, 255, 255, 0.38)";
        }
        track.append(fill);
        wrap.append(track);
        return wrap;
      }
      case "icon": {
        const url = callbacks.resolveResourceUrl?.(n.resourceId);
        if (!url) {
          const fallback = makeEl("span", doc);
          applyTypography(fallback, theme, true);
          fallback.textContent = `[${n.alt ?? n.resourceId}]`;
          fallback.style.fontSize = "10px";
          fallback.style.opacity = "0.75";
          return fallback;
        }
        const img = makeEl("img", doc);
        img.src = url;
        img.alt = n.alt ?? "";
        const sz = n.size ?? (isHub ? 16 : 24);
        img.style.width = `${sz}px`;
        img.style.height = `${sz}px`;
        img.style.imageRendering = "pixelated";
        img.style.objectFit = "contain";
        return img;
      }
      case "button": {
        const btn = makeEl("button", doc);
        btn.type = "button";
        btn.dataset.playInputOwner = "play-ui";
        applyTypography(btn, theme, isHub);
        btn.textContent = n.label;
        btn.disabled = n.disabled === true;
        const tone = n.tone ?? "primary";
        btn.style.padding = isHub ? "2px 6px" : "4px 9px";
        btn.style.alignSelf = "flex-start";
        btn.style.borderRadius = theme.buttonRadius;
        btn.style.fontSize = isHub ? "10px" : "11px";
        btn.style.lineHeight = isHub ? "12px" : "1.2";
        btn.style.fontWeight = theme.pixelCrisp ? "400" : "600";
        btn.style.cursor = btn.disabled ? "not-allowed" : "pointer";
        btn.style.border = `1px solid ${TONE_COLOR[tone]}`;
        btn.style.background = TONE_BG[tone];
        btn.style.color = TONE_COLOR[tone];
        btn.addEventListener("click", () => callbacks.onAction?.(n.actionId, n.payload));
        return btn;
      }
      case "input": {
        const wrap = makeEl("label", doc);
        applyTypography(wrap, theme, true);
        wrap.style.display = "flex";
        wrap.style.flexDirection = "column";
        wrap.style.gap = "3px";
        wrap.style.fontSize = isHub ? "10px" : "11px";
        if (n.label) {
          const lbl = makeEl("span", doc);
          lbl.textContent = n.label;
          wrap.append(lbl);
        }
        const inp = makeEl("input", doc);
        inp.type = n.inputType ?? "text";
        inp.dataset.playInputOwner = "play-ui";
        applyTypography(inp, theme, isHub);
        inp.value = n.value;
        if (n.placeholder) inp.placeholder = n.placeholder;
        inp.style.padding = isHub ? "2px 5px" : "4px 8px";
        inp.style.borderRadius = theme.buttonRadius;
        inp.style.border = theme.cellBorder;
        inp.style.background = theme.inputBg;
        inp.style.color = theme.inputColor;
        inp.addEventListener("change", () => callbacks.onInputChange?.(n.fieldId, inp.value));
        wrap.append(inp);
        return wrap;
      }
      case "list": {
        const ul = makeEl("div", doc);
        ul.style.display = "flex";
        ul.style.flexDirection = "column";
        ul.style.gap = isHub ? "3px" : "4px";
        for (const item of n.items) {
          const row = makeEl("div", doc);
          applyTypography(row, theme, false);
          row.style.display = "flex";
          row.style.alignItems = "center";
          row.style.justifyContent = "space-between";
          row.style.gap = "8px";
          row.style.padding = isHub ? "3px 6px" : "5px 8px";
          row.style.borderRadius = theme.chipRadius;
          row.style.background = item.selected ? theme.cellSelectedBg : theme.cellBg;
          row.style.border = item.selected ? theme.cellSelectedBorder : theme.cellBorder;
          if (item.actionId) {
            row.dataset.playInputOwner = "play-ui";
            row.style.cursor = "pointer";
            row.addEventListener("click", () => callbacks.onAction?.(item.actionId!, item.id));
          }
          const left = makeEl("div", doc);
          const lbl = makeEl("div", doc);
          applyTypography(lbl, theme, false);
          lbl.style.fontSize = isHub ? "11px" : "12px";
          lbl.style.lineHeight = isHub ? "14px" : "1.3";
          lbl.style.fontWeight = theme.pixelCrisp ? "400" : "600";
          lbl.style.color = item.selected && theme.kind === "pixel-rpg" ? theme.accent : TONE_COLOR.default;
          lbl.textContent = item.label;
          left.append(lbl);
          if (item.sublabel) {
            const sub = makeEl("div", doc);
            applyTypography(sub, theme, true);
            sub.style.fontSize = isHub ? "10px" : "10.5px";
            sub.style.lineHeight = isHub ? "12px" : "1.25";
            sub.style.color = TONE_COLOR.muted;
            sub.textContent = item.sublabel;
            left.append(sub);
          }
          row.append(left);
          if (item.badge) {
            const b = makeEl("span", doc);
            applyTypography(b, theme, true);
            b.style.fontSize = "10px";
            b.style.lineHeight = "12px";
            b.style.padding = "1px 5px";
            b.style.borderRadius = theme.chipRadius;
            b.style.background = item.selected ? TONE_BG.primary : TONE_BG.info;
            b.style.border = `1px solid ${item.selected ? theme.accent : theme.dividerColor}`;
            b.style.color = item.selected ? theme.accent : TONE_COLOR.default;
            b.style.flexShrink = "0";
            b.textContent = item.badge;
            row.append(b);
          }
          ul.append(row);
        }
        return ul;
      }
      case "table": {
        const table = makeEl("table", doc);
        applyTypography(table, theme, isHub);
        table.style.width = "100%";
        table.style.borderCollapse = "collapse";
        table.style.fontSize = isHub ? "10px" : "11.5px";
        if (n.columns.length > 0) {
          const thead = makeEl("thead", doc);
          const tr = makeEl("tr", doc);
          for (const col of n.columns) {
            const th = makeEl("th", doc);
            th.textContent = col;
            th.style.textAlign = "left";
            th.style.padding = isHub ? "3px 5px" : "5px 8px";
            th.style.borderBottom = `1px solid ${theme.dividerColor}`;
            th.style.color = TONE_COLOR.muted;
            th.style.fontWeight = theme.pixelCrisp ? "400" : "600";
            tr.append(th);
          }
          thead.append(tr);
          table.append(thead);
        }
        const tbody = makeEl("tbody", doc);
        for (const r of n.rows) {
          const tr = makeEl("tr", doc);
          for (const cell of r) {
            const td = makeEl("td", doc);
            td.textContent = cell;
            td.style.padding = isHub ? "3px 5px" : "4px 8px";
            td.style.borderBottom = `1px solid ${theme.dividerColor}`;
            tr.append(td);
          }
          tbody.append(tr);
        }
        table.append(tbody);
        return table;
      }
      case "divider": {
        const hr = makeEl("hr", doc);
        hr.style.border = "none";
        hr.style.borderTop = `1px solid ${theme.dividerColor}`;
        return hr;
      }
      case "spacer": {
        const sp = makeEl("div", doc);
        sp.style.height = `${isHub ? Math.min(n.size ?? 4, 8) : n.size ?? 8}px`;
        return sp;
      }
    }
  };

  const rendered = render(node, true);
  if (!callbacks.provenanceLabel) return rendered;

  const shell = makeEl("div", doc);
  shell.style.display = "flex";
  shell.style.flexDirection = "column";
  shell.style.gap = isHub ? "3px" : "5px";
  const badge = makeEl("div", doc);
  applyTypography(badge, theme, true);
  badge.style.fontSize = "10px";
  badge.style.lineHeight = "12px";
  badge.style.color = TONE_COLOR.muted;
  badge.style.alignSelf = "flex-start";
  badge.style.padding = "1px 5px";
  badge.style.borderRadius = theme.chipRadius;
  badge.style.background = theme.cellBg;
  badge.style.border = theme.cellBorder;
  badge.textContent = `플러그인 UI · ${callbacks.provenanceLabel}`;
  shell.append(badge, rendered);
  return shell;
}

const SLOT_STYLE: Record<PluginHudSlot, Partial<CSSStyleDeclaration>> = {
  "hud.topLeft": { top: "10px", left: "10px", alignItems: "flex-start" },
  "hud.topRight": { top: "10px", right: "10px", alignItems: "flex-end" },
  "hud.topCenter": { top: "10px", left: "50%", transform: "translateX(-50%)", alignItems: "center" },
  "hud.bottomLeft": { bottom: "12px", left: "10px", alignItems: "flex-start" },
  "hud.bottomRight": { bottom: "12px", right: "10px", alignItems: "flex-end" },
  "overlay.modal": { top: "50%", left: "50%", transform: "translate(-50%, -50%)", alignItems: "center", pointerEvents: "auto" },
  "overlay.qte": { bottom: "64px", left: "50%", transform: "translateX(-50%)", alignItems: "center" },
  "overlay.battleHand": { bottom: "14px", left: "50%", transform: "translateX(-50%)", alignItems: "center", pointerEvents: "auto" },
  toast: { top: "14px", right: "14px", alignItems: "flex-end" },
};

/**
 * Manages the HUD/Overlay container locked strictly to the active `.play-stage` rect (Phase 2).
 * Uses 1× unscaled layout inside `--play-stage-*` bounds so pixel fonts stay crisp while
 * never spilling into black viewport letterbox margins.
 */
export class PluginHudOverlay {
  readonly root: HTMLElement;
  private readonly slotContainers = new Map<PluginHudSlot, HTMLElement>();
  private readonly toastContainer: HTMLElement;
  private lastSignature = "";
  private theme: PluginChromeTheme;
  private inBattle = false;

  constructor(
    parent: HTMLElement,
    private readonly options: {
      readonly project?: Pick<Project, "system" | "meta">;
      readonly onAction?: (pluginId: string, actionId: string, payload?: string) => void;
      readonly resolveResourceUrl?: (resourceId: string) => string | undefined;
    } = {},
  ) {
    const doc = parent.ownerDocument;
    this.theme = resolvePluginGameTheme(options.project, "hud");
    this.root = makeEl("div", doc);
    this.root.dataset.testid = "plugin-hud-overlay";
    this.root.style.position = "absolute";
    this.root.style.left = "var(--play-stage-left, 0px)";
    this.root.style.top = "var(--play-stage-top, 0px)";
    this.root.style.width = "var(--play-stage-width, 100%)";
    this.root.style.height = "var(--play-stage-height, 100%)";
    this.root.style.pointerEvents = "none";
    this.root.style.zIndex = "34";
    this.root.style.overflow = "hidden";

    this.toastContainer = makeEl("div", doc);
    this.toastContainer.style.position = "absolute";
    this.toastContainer.style.bottom = "12px";
    this.toastContainer.style.left = "50%";
    this.toastContainer.style.transform = "translateX(-50%)";
    this.toastContainer.style.display = "flex";
    this.toastContainer.style.flexDirection = "column";
    this.toastContainer.style.gap = "6px";
    this.toastContainer.style.zIndex = "45";
    this.root.append(this.toastContainer);
    parent.append(this.root);
  }

  /** Shows or hides the HUD overlay (automatically hidden while ESC menu / dialogue / cutscene is active). */
  setVisible(visible: boolean): void {
    this.root.hidden = !visible;
  }

  /** Shifts top HUD slots below the battle message banner so battle plugins never overlap the prompt bar. */
  setInBattle(inBattle: boolean): void {
    if (this.inBattle === inBattle) return;
    this.inBattle = inBattle;
    const topPx = inBattle ? "92px" : "10px";
    for (const slot of ["hud.topLeft", "hud.topRight", "hud.topCenter"] as const) {
      const el = this.slotContainers.get(slot);
      if (el) el.style.top = topPx;
    }
  }

  private ensureSlot(slot: PluginHudSlot): HTMLElement {
    const existing = this.slotContainers.get(slot);
    if (existing) return existing;
    const el = makeEl("div", this.root.ownerDocument);
    el.dataset.pluginSlot = slot;
    el.style.position = "absolute";
    el.style.display = "flex";
    el.style.flexDirection = "column";
    el.style.gap = "6px";
    el.style.maxWidth = slot === "overlay.modal" ? "420px" : "240px";
    const styles = SLOT_STYLE[slot];
    Object.assign(el.style, styles);
    if (this.inBattle && (slot === "hud.topLeft" || slot === "hud.topRight" || slot === "hud.topCenter")) {
      el.style.top = "92px";
    }
    this.slotContainers.set(slot, el);
    this.root.append(el);
    return el;
  }

  update(entries: readonly RenderedHudEntry[]): void {
    const signature = JSON.stringify(entries);
    if (signature === this.lastSignature) return;
    this.lastSignature = signature;

    for (const container of this.slotContainers.values()) {
      container.replaceChildren();
    }
    const doc = this.root.ownerDocument;
    for (const entry of entries) {
      const slotEl = this.ensureSlot(entry.slot);
      const nodeEl = renderPluginUiNode(
        entry.node,
        {
          theme: this.theme,
          onAction: (actionId, payload) => this.options.onAction?.(entry.pluginId, actionId, payload),
          resolveResourceUrl: this.options.resolveResourceUrl,
          provenanceLabel: entry.slot === "overlay.modal" ? entry.pluginName : undefined,
        },
        doc,
      );
      nodeEl.style.pointerEvents = entry.slot === "overlay.modal" || entry.slot === "overlay.battleHand" ? "auto" : "none";
      slotEl.append(nodeEl);
    }
  }

  /** Shows a non-blocking warning toast (used by Circuit Breaker isolation). */
  showWarningToast(pluginName: string, message: string): void {
    const doc = this.root.ownerDocument;
    const toast = makeEl("div", doc);
    applyTypography(toast, this.theme, true);
    toast.style.background = "rgba(104, 20, 28, 0.94)";
    toast.style.color = "#ffe8e8";
    toast.style.border = "2px solid #ff7a7a";
    toast.style.borderRadius = this.theme.panelRadius;
    toast.style.padding = "5px 10px";
    toast.style.fontSize = "11px";
    toast.style.boxShadow = "0 0 0 1px #1a0608, 0 3px 0 rgba(0,0,0,0.45)";
    toast.textContent = `[플러그인 격리 · ${pluginName}] ${message}`;
    this.toastContainer.append(toast);
    setTimeout(() => toast.remove(), 5000);
  }

  dispose(): void {
    this.root.remove();
    this.slotContainers.clear();
  }
}
