import type { HudWidget } from "@/project/fieldHud";
import type { HudReading } from "./fieldHudData";
export function hudNode(className: string, text?: string): HTMLDivElement {
  const node = document.createElement("div"); node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}
function picture(url: string | undefined, name: string): HTMLElement {
  const box = hudNode("hud-art", name.slice(0, 1));
  if (url) {
    const img = document.createElement("img"); img.alt = "";
    img.addEventListener("load", () => { if (box.firstChild?.nodeType === Node.TEXT_NODE) box.firstChild.remove(); }, { once: true });
    img.addEventListener("error", () => img.remove(), { once: true });
    img.src = url; box.append(img);
  }
  return box;
}
export function drawHudWidget(node: HTMLElement, widget: HudWidget, reading: HudReading): void {
  node.replaceChildren();
  node.dataset.kind = widget.kind; node.dataset.shape = widget.shape; node.dataset.panel = widget.panel; node.dataset.source = widget.source;
  node.style.setProperty("--hud-accent", widget.color);
  const value = Math.round(reading.value), max = Math.round(reading.max);
  const ratio = Math.max(0, Math.min(1, reading.value / reading.max));
  node.style.setProperty("--hud-ratio", String(ratio));
  node.dataset.low = String(ratio <= .25);
  node.dataset.empty = String(ratio === 0);
  node.dataset.showValue = String(widget.showValue);
  // 한 줄 높이(16 미만)의 칸은 이름표·막대·숫자를 가로 한 줄로 놓고, 좁은(16 미만) 세로 막대는 여백을 줄인다(fieldHud.css data-compact · data-slim).
  node.dataset.compact = String(widget.height < 16 && widget.kind !== "party" && widget.kind !== "timers");
  node.dataset.slim = String(widget.width < 16);
  node.setAttribute("aria-label", `${widget.label || widget.kind} ${reading.text ?? `${value} / ${max}`}`);
  for (const attr of ["role", "aria-valuemin", "aria-valuemax", "aria-valuenow"]) node.removeAttribute(attr);
  if (widget.kind === "gauge") {
    node.setAttribute("role", "meter"); node.setAttribute("aria-valuemin", "0");
    node.setAttribute("aria-valuemax", String(max)); node.setAttribute("aria-valuenow", String(Math.max(0, Math.min(max, value))));
  }
  if (widget.label && widget.kind !== "image") node.append(hudNode("hud-label", widget.label));
  if (widget.kind === "gauge") {
    if (widget.shape === "petals") {
      const flower = hudNode("hud-flower");
      flower.append(hudNode("hud-flower-stem"), hudNode("hud-flower-leaf"));
      for (let i = 0; i < 5; i++) {
        const petal = hudNode("hud-petal");
        petal.style.setProperty("--petal-angle", `${i * 72}deg`);
        petal.dataset.alive = String(i < Math.ceil(ratio * 5));
        flower.append(petal);
      }
      flower.append(hudNode("hud-flower-center"));
      node.append(flower);
    } else if (widget.shape === "hearts") {
      const hearts = hudNode("hud-hearts");
      const heartCount = max >= 1 && max <= 5 ? max : 5;
      for (let i = 0; i < heartCount; i++) {
        const heart = hudNode("hud-heart"), fill = hudNode("hud-heart-fill");
        fill.style.width = `${Math.max(0, Math.min(1, ratio * heartCount - i)) * 100}%`; heart.append(fill); hearts.append(heart);
      }
      node.append(hearts);
    } else if (widget.shape !== "number") {
      const track = hudNode(`hud-meter hud-meter-${widget.shape}`), fill = hudNode("hud-meter-fill");
      track.append(fill); node.append(track);
    }
    node.append(hudNode("hud-value", `${value} / ${max}`));
  } else if (widget.kind === "clock") {
    node.append(hudNode("hud-date", reading.detail), hudNode("hud-time", reading.text));
  } else if (widget.kind === "slots") {
    const slots = hudNode("hud-slots");
    const entries = reading.entries ?? [];
    for (let i = 0; i < widget.slots; i++) {
      const entry = entries[i], slot = hudNode("hud-slot");
      slot.dataset.selected = String(entry?.selected === true);
      if (entry) {
        slot.setAttribute("aria-label", `${entry.name} ${entry.value ?? 0}개`);
        slot.append(picture(entry.icon, entry.name));
        if (entry.key) slot.append(hudNode("hud-slot-key", entry.key));
        if ((entry.value ?? 0) > 1 || widget.source !== "tools") slot.append(hudNode("hud-slot-count", String(entry.value ?? 0)));
      } else slot.append(hudNode("hud-slot-empty", "·"));
      slots.append(slot);
    }
    node.append(slots);
  } else if (widget.kind === "party" && widget.source === "friendship") {
    // 호감 목록: 이름 + 하트 다섯 칸(칸당 max/5). 한 줄에 한 사람.
    for (const entry of reading.entries ?? []) {
      const row = hudNode("hud-rel-row"), hearts = hudNode("hud-hearts");
      const ratio = Math.max(0, Math.min(1, (entry.value ?? 0) / (entry.max || 1)));
      for (let i = 0; i < 5; i++) {
        const heart = hudNode("hud-heart"), fill = hudNode("hud-heart-fill");
        fill.style.width = `${Math.max(0, Math.min(1, ratio * 5 - i)) * 100}%`; heart.append(fill); hearts.append(heart);
      }
      row.dataset.relation = entry.key ?? entry.name;
      row.append(hudNode("hud-rel-name", entry.name), hearts); node.append(row);
    }
  } else if (widget.kind === "party") {
    for (const entry of reading.entries ?? []) {
      // 한 사람에 글 한 줄 높이: 이름 + 가는 막대. 얼굴 그림과 «514 / 514» 숫자는 메뉴에 있다 — 필드 판은 «누가 얼마나 다쳤나» 만 본다
      // (전에는 얼굴 23px + 이름 + 막대 + 숫자로 한 사람에 24px, 네 명이면 화면 왼쪽 위 90×138 이었다. 2026-11-13).
      const row = hudNode("hud-party-row");
      const meter = hudNode("hud-party-meter"), fill = hudNode("hud-party-fill");
      fill.style.width = `${Math.max(0, Math.min(100, (entry.value ?? 0) / (entry.max || 1) * 100))}%`;
      meter.append(fill);
      row.setAttribute("aria-label", `${entry.name} ${entry.value} / ${entry.max}`);
      row.append(hudNode("hud-party-name", entry.name), meter); node.append(row);
    }
  } else if (widget.kind === "timers") {
    for (const entry of reading.entries ?? []) node.append(hudNode("hud-effect", `${entry.name}${entry.value !== undefined ? ` ${entry.value}s` : ""}`));
  } else if (widget.kind === "image") {
    if (reading.text) node.append(picture(reading.text, widget.label));
  } else node.append(hudNode("hud-text", reading.text ?? value.toLocaleString()));
}
