// 청사진 단계의 문·보물상자(구조화된 단계 필드 기반) — 자연어 키워드 추측 없이 처리한다.
import { onDrawnThing } from "../place/fixtures";
import { isPassable } from "@/project/collision";
import type { GameMap, Project } from "@/project/types";
import { isDoorEvent, reachableCells, unreachableEvents } from "../judge/eventReach";
import { isMysteryBlueprint, isProgressWord, resolveSteps, walkCommands } from "./mysteryCaseRead";
import { resolveGraphic } from "@/editor/tools/eventCompile";
import { chestOpenCommands, chestOpenedGraphic } from "@/editor/lootFeedback";
import type { ArtGap } from "@/project/artGap";
import type { BuildRun } from "../shared/types";

const allTransparent = (ev: GameMap["events"][number]) => (ev.pages ?? []).length > 0 && (ev.pages ?? []).every((p) => {
  const g = (p.graphic ?? {}) as { transparent?: boolean; sprite?: unknown; appearanceId?: unknown; tileId?: number };
  return g.transparent === true || (!g.sprite && !g.appearanceId && !(typeof g.tileId === "number" && g.tileId > 0));
});
const upperAt = (map: GameMap, x: number, y: number) => {
  const m = map as unknown as Record<string, ArrayLike<number> | undefined>;
  return ["upperTiles", "upperOverlayTiles"].some((k) => (m[k]?.[y * map.width + x] ?? -1) >= 0);
};

export function dressBareSealSteps(_run: BuildRun, _mapId: string, _gaps?: ArtGap[]): string[] {
  return [];
}

/**
 * 연 문은 열려 보이게 — 이름이 문인 청사진 단계 이벤트(이동 없음)에서, 여는 페이지가 켜는 스위치를 조건으로 갖는 뒤 페이지를
 * 투명·아래층·명령 없음으로 바꾼다. 문 그림이 사라지고 그 칸을 지나갈 수 있다.
 */
export function openDoorSteps(project: Project): string[] {
  if (!project.gameBlueprint) return [];
  const notes: string[] = [];
  type Page = NonNullable<GameMap["events"][number]["pages"]>[number];
  const sets = (page: Page): string[] => {
    const out: string[] = [];
    const walk = (node: unknown): void => {
      if (Array.isArray(node)) { node.forEach(walk); return; }
      if (!node || typeof node !== "object") return;
      const r = node as Record<string, unknown>;
      if (r.kind === "setSwitch" && r.value !== false && typeof r.switchId === "string") out.push(r.switchId);
      Object.values(r).forEach((v) => { if (v && typeof v === "object") walk(v); });
    };
    walk(page.commands ?? []);
    return out;
  };
  const sprited = (page: Page) => { const g = (page.graphic ?? {}) as { transparent?: boolean; sprite?: unknown; tileId?: number }; return g.transparent !== true && (!!g.sprite || (typeof g.tileId === "number" && g.tileId > 0)); };
  for (const r of resolveSteps(project)) {
    const map = project.maps[r.map.id];
    const ev = map?.events.find((e) => e.id === r.ev.id);
    if (!map || !ev || !isDoorEvent(project, { ...ev, name: `${ev.name ?? ""} ${r.step.event}` }) || JSON.stringify(ev.pages ?? []).includes('"transfer"')) continue;
    const pages = ev.pages ?? [];
    const opener = pages.findIndex((p) => sets(p).length > 0 && (p.conditions ?? []).length > 0);
    if (opener < 0) continue;
    const opened = new Set(sets(pages[opener]!));
    let changed = 0;
    const next = pages.map((p, i) => {
      if (i <= opener || !sprited(p)) return p;
      const after = (p.conditions ?? []).some((c) => (c as { kind?: string; switchId?: string; value?: unknown }).kind === "switch" && opened.has(String((c as { switchId?: string }).switchId)) && (c as { value?: unknown }).value !== false);
      if (!after) return p;
      const commands = (p.commands ?? []).filter((c) => {
        const body = String((c as { body?: unknown }).body ?? "").trim();
        return !((c as { kind?: string }).kind === "text" && (body === "더는 볼 것이 없다" || body === "더는 볼 것이 없다."));
      });
      changed += 1;
      const { nearSparkle: _s, ...rest } = p as Page & { nearSparkle?: unknown };
      return { ...rest, graphic: { transparent: true }, priority: "below", overlapForbidden: false, commands } as Page;
    });
    if (!changed) continue;
    map.events = map.events.map((e) => e.id === ev.id ? { ...e, pages: next } : e);
    notes.push(`「${ev.name ?? ev.id}」 연 뒤 문 그림을 걷고 지나갈 수 있게(${changed}페이지)`);
  }
  return notes;
}

export function seatEntranceSteps(_run: BuildRun, _mapId: string): string[] {
  return [];
}

/**
 * 물건을 얻는 투명 단계 칸(구조화된 kind === "find" + text.item 또는 이름 일치)을 보물상자로 세운다.
 */
export function dressPickupSteps(run: BuildRun, mapId: string): string[] {
  const project0 = run.ctx.project;
  const map0 = project0.maps[mapId];
  const bp = project0.gameBlueprint;
  if (!bp || !map0 || isMysteryBlueprint(project0)) return [];
  const notes: string[] = [];
  for (const r of resolveSteps(project0)) {
    if (r.map.id !== mapId || r.k === bp.steps.length - 1) continue;
    const rawStep = bp.steps[r.k];
    const bare = (t: string) => t.replace(/[\s「」『』]/gu, "");
    const namedAsGift = !!r.step.gives && bare(String(r.ev.name ?? "")) === bare(r.step.gives);
    const explicitPickup = rawStep?.kind === "find" && Boolean(rawStep.text?.item?.trim());
    if (!(explicitPickup || namedAsGift) || !r.step.gives || isProgressWord(r.step.gives)) continue;
    const project = run.ctx.project;
    const map = project.maps[mapId]!;
    const ev = map.events.find((e) => e.id === r.ev.id);
    if (!ev || isDoorEvent(project, ev) || !allTransparent(ev)) continue;
    if (onDrawnThing(project, map, ev)) continue;
    const pages = ev.pages ?? [];
    const INTERACTIVE_KINDS = new Set(["transfer", "battleProcessing", "showChoices", "choices", "presentItem", "shop"]);
    let hasInteractiveOrSpeaker = false;
    for (const p of pages) {
      walkCommands(p.commands, (cmd) => {
        if (INTERACTIVE_KINDS.has(String(cmd.kind ?? "")) || (typeof cmd.speaker === "string" && cmd.speaker.length > 0)) {
          hasInteractiveOrSpeaker = true;
        }
      });
    }
    if (hasInteractiveOrSpeaker) continue;
    const sets = (p: typeof pages[number]): string[] => {
      const ids: string[] = [];
      walkCommands(p.commands, (cmd) => {
        if (cmd.kind === "setSwitch" && cmd.value === true && typeof cmd.switchId === "string" && cmd.switchId) ids.push(cmd.switchId);
      });
      return ids;
    };
    const hasChangeItem = (p: typeof pages[number]): boolean => {
      let found = false;
      walkCommands(p.commands, (cmd) => { if (cmd.kind === "changeItem") found = true; });
      return found;
    };
    const opener = pages.findIndex((p) => sets(p).length > 0 || hasChangeItem(p));
    if (opener < 0) continue;
    const opened = new Set(sets(pages[opener]!));
    const closed = resolveGraphic({ query: "보물상자" }, { overrides: project.charsetLabels });
    const open = chestOpenedGraphic(closed);
    const next = pages.map((p, i) => {
      const after = i > opener && (p.conditions ?? []).some((c) => (c as { kind?: string }).kind === "switch" && opened.has(String((c as { switchId?: string }).switchId)));
      const commands = i === opener ? [...chestOpenCommands(ev.id, closed), ...(p.commands ?? [])] : (p.commands ?? []);
      return { ...p, graphic: after ? open : closed, priority: "same", overlapForbidden: true, animationType: "fixedGraphic", commands } as typeof p;
    });
    const reach0 = reachableCells(project, map);
    const count = (a: Uint8Array | undefined) => (a ? a.reduce((n, v) => n + (v ? 1 : 0), 0) : 0);
    const before = new Set(unreachableEvents(project, mapId));
    const taken = new Set(map.events.filter((e) => e.id !== ev.id).map((e) => `${e.x},${e.y}`));
    const spots = [{ x: ev.x, y: ev.y }];
    for (let d = 1; d <= 2; d++) for (let dy = -d; dy <= d; dy++) for (let dx = -d; dx <= d; dx++) if (Math.abs(dx) + Math.abs(dy) === d) spots.push({ x: ev.x + dx, y: ev.y + dy });
    for (const s of spots) {
      if (s.x < 1 || s.y < 1 || s.x >= map.width - 1 || s.y >= map.height - 1 || taken.has(`${s.x},${s.y}`) || !isPassable(project, map, s.x, s.y) || upperAt(map, s.x, s.y)) continue;
      const snapshot = run.ctx.project;
      const moved = { ...map, events: map.events.map((e) => e.id === ev.id ? { ...e, x: s.x, y: s.y, pages: next } : e) };
      run.ctx.project = { ...snapshot, maps: { ...snapshot.maps, [mapId]: moved } } as Project;
      const lost = count(reach0) - count(reachableCells(run.ctx.project, moved));
      if (lost > 1 || unreachableEvents(run.ctx.project, mapId).some((id) => !before.has(id))) { run.ctx.project = snapshot; continue; }
      notes.push(`「${ev.name ?? ev.id}」 투명 칸 (${ev.x},${ev.y}) → 보물상자 (${s.x},${s.y})`);
      break;
    }
  }
  return notes;
}
