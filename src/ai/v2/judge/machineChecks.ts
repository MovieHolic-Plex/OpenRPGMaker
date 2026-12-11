// 조수 v2 기계 검사 — 지은 맵을 사람이 보기 전에 결정론으로 잰다. 비평가(눈)와 따로 돌고, 둘 다 통과해야 「다 됐다」고 말할 수 있다.
//  · 도달: 들어오는 칸에서 걸어서 닿는 칸 비율(실내는 빌더가 이미 0 미도달을 보장한다).
//  · 출입: 이동 이벤트마다 도착 맵·칸이 실제로 있고 걸을 수 있는가, 출발 칸이 걸어서 닿는 자리인가(계단·문 계약).
//  · 빈 곳: 실내는 보정된 맨바닥 자(bareFloor.ts ≤15%), 바깥은 아무것도 안 깔린 칸 비율.
//  · 사람: NPC 가 걸을 수 있는 칸에 서 있고 걸어서 말 걸 수 있는가.
import { isPassable } from "@/project/collision";
import { terrainReachability } from "@/project/terrainReachability";
import { openStartCell } from "@/editor/tools/startOnBuiltMap";
import { activeFlatCliffSpec, detectFlatTerrainMode } from "@/editor/flatGridTerrain";
import { auditMapTerrain } from "@/editor/terrainAudit";
import { hasRelief } from "@/project/relief/walk";
import { reliefFaceRows } from "@/project/relief/styles";
import { INTERIOR_BARE_FLOOR_LIMIT, measureInteriorBareFloor } from "@/editor/handInterior/bareFloor";
import { roomSpecOf } from "@/editor/handInterior/builder";
import { roomBarePct } from "../place/builders/dressRoom";
import type { GameMap, Project } from "@/project/types";

export interface MachineCheck {
  readonly id: string;
  readonly mapId: string;
  readonly ok: boolean;
  readonly detail: string;
  /** 문제 칸(비평가 major 처럼 고치기에 쓴다). */
  readonly at?: { readonly x: number; readonly y: number };
}

const DIRS = [[0, -1], [0, 1], [-1, 0], [1, 0]] as const;

function transfers(map: GameMap): { eventId: string; x: number; y: number; to: { mapId: string; x: number; y: number } }[] {
  const out: { eventId: string; x: number; y: number; to: { mapId: string; x: number; y: number } }[] = [];
  for (const event of map.events ?? []) for (const page of event.pages ?? []) for (const command of page.commands ?? []) {
    const c = command as { kind?: string; mapId?: string; x?: number; y?: number };
    if (c.kind === "transfer" && typeof c.mapId === "string" && typeof c.x === "number" && typeof c.y === "number") out.push({ eventId: event.id, x: event.x, y: event.y, to: { mapId: c.mapId, x: c.x, y: c.y } });
  }
  return out;
}

function nearReach(reach: Uint8Array, map: GameMap, x: number, y: number): boolean {
  if (x >= 0 && y >= 0 && x < map.width && y < map.height && reach[y * map.width + x]) return true;
  return DIRS.some(([dx, dy]) => { const X = x + dx, Y = y + dy; return X >= 0 && Y >= 0 && X < map.width && Y < map.height && reach[Y * map.width + X] === 1; });
}

/** 지도에서 걸어 들어올 칸: 주어진 입구 → 시작 위치(이 맵이면) → 이 맵으로 오는 이동의 도착 칸 → 아무 걸을 수 있는 칸. */
export function startCell(project: Project, map: GameMap, entrance?: { mapId: string; x: number; y: number }): { x: number; y: number } | undefined {
  if (entrance?.mapId === map.id && isPassable(project, map, entrance.x, entrance.y)) return entrance;
  if (project.startMapId === map.id && isPassable(project, map, project.startPos.x, project.startPos.y)) return project.startPos;
  for (const other of Object.values(project.maps)) for (const t of transfers(other)) if (t.to.mapId === map.id && isPassable(project, map, t.to.x, t.to.y)) return t.to;
  for (let y = map.height - 1; y >= 0; y--) for (let x = 0; x < map.width; x++) if (isPassable(project, map, x, y)) return { x, y };
  return undefined;
}

export function runMachineChecks(project: Project, mapIds: readonly string[], entrance?: { mapId: string; x: number; y: number }): MachineCheck[] {
  const checks: MachineCheck[] = [];
  for (const mapId of mapIds) {
    const map = project.maps[mapId];
    if (!map) { checks.push({ id: "exists", mapId, ok: false, detail: "맵이 없다" }); continue; }
    const start = startCell(project, map, entrance);
    if (!start) { checks.push({ id: "reach", mapId, ok: false, detail: "걸을 수 있는 칸이 하나도 없다" }); continue; }
    const reach = terrainReachability(project, map, start);
    let passable = 0, reached = 0;
    const cut: string[] = [];
    for (let y = 0; y < map.height; y++) for (let x = 0; x < map.width; x++) if (isPassable(project, map, x, y)) { passable++; if (reach[y * map.width + x]) reached++; else cut.push(`(${x},${y})`); }
    const ratio = passable ? reached / passable : 0;
    const interior = !!roomSpecOf(project.tilesets[map.tilesetId]) && map.climate?.mode === "indoor";
    // 바깥 맵은 울타리 친 밭·지붕 위 같은 「못 가는 걸을 수 있는 칸」이 정상이다 — 실내만 엄격하게.
    const min = interior ? 0.97 : 0.6;
    checks.push({ id: "reach", mapId, ok: ratio >= min, detail: `들어오는 칸 (${start.x},${start.y})에서 걸을 수 있는 칸의 ${Math.round(ratio * 100)}%에 닿는다(기준 ${Math.round(min * 100)}%)${ratio < min && cut.length ? ` — 못 닿는 칸 ${cut.slice(0, 12).join(" ")}${cut.length > 12 ? ` 외 ${cut.length - 12}` : ""} (unreachable cells — move or remove what walls them off)` : ""}` });
    // 출입(계단·문): 도착이 실제 걸을 수 있는 칸인가, 출발이 걸어서 닿는 자리인가.
    for (const t of transfers(map)) {
      const target = project.maps[t.to.mapId];
      if (!target) { checks.push({ id: "exit-target", mapId, ok: false, detail: `이동 이벤트 ${t.eventId}(${t.x},${t.y})의 도착 맵 ${t.to.mapId} 이 없다`, at: t }); continue; }
      const landOk = t.to.x >= 0 && t.to.y >= 0 && t.to.x < target.width && t.to.y < target.height && isPassable(project, target, t.to.x, t.to.y);
      checks.push({ id: "exit-landing", mapId, ok: landOk, detail: `이동 ${t.eventId}(${t.x},${t.y}) → ${target.name}(${t.to.x},${t.to.y}) ${landOk ? "도착 칸이 걸을 수 있다" : "도착 칸이 벽·물건이다(갇힘)"}`, at: t });
      const fromOk = nearReach(reach, map, t.x, t.y);
      checks.push({ id: "exit-reachable", mapId, ok: fromOk, detail: `이동 ${t.eventId}(${t.x},${t.y}) ${fromOk ? "에 걸어서 닿는다" : "에 걸어서 닿지 못한다(어디로도 안 가는 계단·문)"}`, at: t });
    }
    // 사람: 걸을 수 있는 칸·닿는 칸.
    for (const event of map.events ?? []) {
      const page = event.pages?.[0];
      const isPerson = !!page && (page.graphic as { kind?: string } | undefined)?.kind !== undefined && (page.commands ?? []).some((c) => (c as { kind?: string }).kind === "showText" || (c as { kind?: string }).kind === "text" || (c as { kind?: string }).kind === "message");
      if (!isPerson) continue;
      const ok = nearReach(reach, map, event.x, event.y);
      checks.push({ id: "npc-reachable", mapId, ok, detail: `${event.name ?? event.id}(${event.x},${event.y}) ${ok ? "에게 걸어가 말을 걸 수 있다" : "에게 걸어서 닿지 못한다"}`, at: { x: event.x, y: event.y } });
    }
    if (interior) {
      const bare = measureInteriorBareFloor(project, map);
      // 모델이 설계한 방은 함수가 채우지 않는다 — 고칠 말도 설계로(dress_room 은 설계 방을 거절한다).
      const designedMap = (map.locations ?? []).some((l) => (l.tags ?? []).includes("model-designed"));
      // 설계 방이 여럿인 맵은 방마다 잰다(2026-10-30 2회차) — 맵 전체 비율은 «상자 전체를 줄여라»로 읽혀 모델이 방을 9×9 한 칸으로 줄였다
      // (구역이 한 상자로 겹쳐 room_zones 가 1구역이 됐다). 복도(역할 corridor)는 원래 비어 있는 동선이라 뺀다. 고칠 말은 그 방만.
      const roomLocs = (map.locations ?? []).filter((l) => (l.tags ?? []).includes("hand-layout-room"));
      const graphCorr = new Set((map.locations ?? []).filter((l) => (l.tags ?? []).includes("room-graph") && (l.tags ?? []).includes("role:corridor")).map((l) => (l.tags ?? []).find((t) => t.startsWith("room:"))?.slice(5)));
      // 칸 배치(spec.layout)로 지은 실내는 짓기 검사(interiorSpace.ts — 문 사이 통로 3칸 폭은 빈 칸에서 뺀다)가 정본이다. 같은 맵을 다른 잣대(통로 포함 20%)로
      // 다시 재면 두 검사가 엇갈려 모델이 통로를 막는 채우기를 보내고 되돌려졌다(2026-10-31 6회차 opus 여관: 홀 33% «통로를 막아 되돌림»).
      const layoutDecl = (map.locations ?? []).find((l) => (l.tags ?? []).includes("interior-layout") && (l.tags ?? []).includes("decl"));
      let layoutSpace: { emptyPct?: number; open?: number; rooms?: Record<string, { emptyPct?: number; floor?: number }> } | undefined;
      try { layoutSpace = layoutDecl?.note ? (JSON.parse(layoutDecl.note) as { space?: typeof layoutSpace }).space : undefined; } catch { layoutSpace = undefined; }
      if (layoutSpace) {
        const rooms = Object.entries(layoutSpace.rooms ?? {});
        checks.push({ id: "bare-floor", mapId, ok: !(layoutSpace.open ?? 0), detail: `empty floor per room off the door-to-door walkways: ${rooms.map(([k, v]) => `${k} ${v.emptyPct ?? 0}%`).join(", ")}${layoutSpace.open ? ` — ${layoutSpace.open} space problem(s) still open from the layout checks (see the build warnings): shrink those rooms' walls or add purposeful groups with review_layout` : ""}` });
      } else if (designedMap && roomLocs.length >= 2) {
        const per = roomLocs.filter((l) => !(l.tags ?? []).includes("role:corridor") && !graphCorr.has((l.tags ?? []).find((t) => t.startsWith("room:"))?.slice(5)))
          .map((l) => ({ l, pct: roomBarePct(project, map, { name: l.name, x0: l.x, y0: l.y, x1: l.x + l.w - 1, y1: l.y + l.h - 1 }) }));
        const limit = INTERIOR_BARE_FLOOR_LIMIT + 5;
        const over = per.filter((r) => r.pct > limit).sort((a, b) => b.pct - a.pct);
        const worst = over[0];
        checks.push({ id: "bare-floor", mapId, ok: !over.length, detail: `bare floor per room: ${per.map((r) => `${r.l.name} ${r.pct}%`).join(", ")} (limit ${limit}% each)${over.length ? ` — ${over.map((r) => `room "${r.l.name}" (${r.l.x},${r.l.y}) ${r.l.w}×${r.l.h}`).join(", ")} has open floor: add a group to that room's design or make that room smaller (that zone's design.w/h only) with edit_place; do not shrink the other rooms` : ""}`,
          ...(worst ? { at: { x: worst.l.x + Math.floor(worst.l.w / 2), y: worst.l.y + Math.floor(worst.l.h / 2) } } : {}) });
      } else if (bare && (bare.floorCells >= 40 || (designedMap && bare.floorCells >= 20))) {
        const big = [...bare.regions].sort((a, b) => b.w * b.h - a.w * a.h)[0];
        checks.push({ id: "bare-floor", mapId, ok: bare.pct <= INTERIOR_BARE_FLOOR_LIMIT + 5, detail: `맨바닥 덩이 ${bare.pct}%(기준 ${INTERIOR_BARE_FLOOR_LIMIT}%, 여유 5)${big ? ` — 가장 큰 덩이 (${big.x},${big.y}) ${big.w}×${big.h}` : ""}${bare.pct > INTERIOR_BARE_FLOOR_LIMIT + 5 && big ? (designedMap
          ? ` — 네가 설계한 방이다: design.w·h 를 줄이거나 그 자리에 묶음을 더해 edit_place({patch:{mapId, design: 고친 설계 전체}}) 로 다시 짓는다(함수는 채우지 않는다)`
          : ` — dress_room(mapId, at: (${big.x},${big.y}), purpose: 그 방의 쓰임)으로 채운다`) : ""}`, ...(big ? { at: { x: big.x, y: big.y } } : {}) });
      }
    } else if (!(map.background?.showInEmptyCells && reliefFaceRows(map.relief?.style) > 1)) {
      // 깎아지른 지형의 빈 곳(맵 배경이 비치는 하늘 · 낭떠러지 바깥)은 일부러 비운 칸이다 — 그 맵은 세지 않는다
      let empty = 0;
      for (let i = 0; i < map.width * map.height; i++) if ((map.lowerTiles[i] ?? -1) < 0) empty++;
      const pct = Math.round((empty / (map.width * map.height)) * 100);
      checks.push({ id: "void", mapId, ok: pct <= 15, detail: `아무것도 안 깔린 칸 ${pct}%(기준 15%)` });
      // 야외 지형 정합성 자동 감사: 전용 1:1 절벽·지형 규격이 있는 야외 칩셋(beodeul_city 등)이나 구 relief 맵에서만 돌린다.
      // 일괄 구성기 칩셋(pirate_isles 등)의 부두·배·해안 상층 타일을 물 위 충돌로 오탐하지 않게 한다.
      const ts = project.tilesets[map.tilesetId];
      const supportsTerrainAudit = Boolean(ts && (hasRelief(map.relief) || activeFlatCliffSpec(map, ts, detectFlatTerrainMode(map, ts))?.hasDedicatedCliffSpec));
      if (supportsTerrainAudit) {
        const terrainAudit = auditMapTerrain(project, map);
        const terrainErrors = terrainAudit.defects.filter((d) => d.severity === "error" || d.kind === "autotile-seam" || d.kind === "jagged-water-spur" || d.kind === "orphan-bridge");
        if (terrainErrors.length > 0) {
          const first = terrainErrors[0]!;
          const at = first.sampleCells[0] ?? { x: first.rect.x, y: first.rect.y };
          checks.push({
            id: "terrain-health",
            mapId,
            ok: false,
            detail: `${terrainAudit.summary} — repair_terrain({mapId:"${mapId}"}) 또는 audit_terrain({mapId:"${mapId}"}) 로 복구`,
            at,
          });
        }
      }
    }
  }
  return checks;
}

export function summarizeChecks(checks: readonly MachineCheck[]): string {
  const bad = checks.filter((c) => !c.ok);
  return bad.length ? `기계 검사 ${checks.length - bad.length}/${checks.length} 통과 — 문제: ${bad.map((c) => `[${c.id}] ${c.detail}`).join(" / ").slice(0, 900)}` : `기계 검사 ${checks.length}개 모두 통과`;
}

/** 플레이어 시작 칸이 이 맵의 큰 덩이(걸어서 이어진 가장 넓은 땅)에 있지 않으면 그 덩이에서 옛 시작 칸에 가까운 트인 칸(맵 끝 두 줄 밖)으로 옮긴다.
 * 마을 도구는 시작 칸을 옮기지 않는다 — 빈 프로젝트의 기본 시작 칸이 지붕 옆 막힌 틈에 남았다(2026-10-23 v2 연기 시험: 닿는 칸 5%). */
export function fixPlayerStart(project: Project, mapIds: readonly string[]): { project: Project; note?: string } {
  const map = project.maps[project.startMapId];
  if (!map || !mapIds.includes(map.id)) return { project };
  const seen = new Uint8Array(map.width * map.height);
  let best: number[] = [];
  for (let i = 0; i < seen.length; i++) {
    if (seen[i] || !isPassable(project, map, i % map.width, Math.floor(i / map.width))) continue;
    const reach = terrainReachability(project, map, { x: i % map.width, y: Math.floor(i / map.width) });
    const cells: number[] = [];
    for (let j = 0; j < reach.length; j++) if (reach[j]) { cells.push(j); seen[j] = 1; }
    seen[i] = 1;
    if (cells.length > best.length) best = cells;
    if (best.length > seen.length / 2) break;
  }
  const s = project.startPos;
  if (!best.length || best.includes(s.y * map.width + s.x)) return { project };
  // 옛 시작 칸 가까이의 트인 칸으로(맵 끝 두 줄·이벤트 위아래는 피함). 예전에는 「아래 가운데」(W/2, H−1)에 가장 가까운 칸이라
  // 맵 맨 아랫줄에 세워 주인공 발이 화면 아래 끝에 걸렸다(2026-10-29 야외 VQA vm1·vm2 flash jrpg: (22,39)·(19,39)).
  const cell = openStartCell(project, map, s, best);
  const pick = cell ? cell.y * map.width + cell.x : best[0]!;
  const startPos = { ...s, x: pick % map.width, y: Math.floor(pick / map.width) };
  return { project: { ...project, startPos }, note: `시작 칸 (${s.x},${s.y})이 막힌 틈이라 큰 땅의 (${startPos.x},${startPos.y})로 옮겼다` };
}
