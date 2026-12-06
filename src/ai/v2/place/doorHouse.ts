// 문 앞 칸 → 그 문이 달린 건물(집 킷) — 맵의 타일에서 읽는다(마을 빌더가 세운 집과 stamp_object 로 손으로 찍은 건물 둘 다; 손으로 찍은 킷은 structurePlacements 에 남지 않는다).
//
// 왜(2026-11-16 r6 실모델 「갈매나루」): 마을 결과의 문 목록이 킷 id 뿐이라 모델이 어느 문이 어떤 건물인지 못 읽었고(어물전이 화물 창고 문에 달렸다),
// 모델이 직접 부르는 make_place 실내는 어느 문 뒤인지 코드에 말할 길이 없어 크기 단(대형·초대형 구성)이 한 번도 붙지 않았다 —
// 손으로 찍은 초대형 성당의 안이 모델의 방 둘로 섰다. 여기서는 문 앞 칸으로 건물을 찾고(hints.door), 문 목록에 건물 이름과 단을 싣고,
// 큰 건물 문에 방이 모자란 안이 이어지면 그 사실과 고칠 호출을 알린다.
import { kitBaseTile } from "@/project/houseSetTiles";
import { kitTier } from "@/project/kitTier";
import { isPassable } from "@/project/collision";
import { handInteriorMapExits } from "@/editor/handInterior/exits";
import type { GameEvent, GameMap, Project, StructureKitDef } from "@/project/types";
import { buildingEntrances, declaredStairCells } from "./entrances";
import { roadCellSet } from "./cells";
import { nearestBuildingKits } from "@/editor/tools/beodeulAskedBuildings";
import { LAYOUT_TAG } from "./interiorLayout";

/** 크기 단마다 안에 있어야 하는 방 수(실내 빌더의 거절 기준과 같은 표). */
export const TIER_MIN_ROOMS: Readonly<Record<string, number>> = { medium: 2, large: 4, xlarge: 8 };

export interface DoorHouse { readonly kit: string; readonly label: string; readonly tier?: string; readonly front: { x: number; y: number }; readonly tileset: string }

/**
 * 킷 이름에서 칩셋 이름 머리와 크기 꼬리를 뗀 건물 이름(«버들항 첨탑 성당 12×13» → «첨탑 성당»).
 * 마을 결과의 문 목록(place/builders/village.ts doorBuildingName)도 이 함수를 쓴다 — 이름 떼는 규칙은 여기 하나다.
 */
const isDigits = (s: string): boolean => s.length > 0 && [...s].every((c) => c >= "0" && c <= "9");

export function kitLabel(def: Pick<StructureKitDef, "id" | "name"> | undefined): string {
  let s = String(def?.name ?? def?.id ?? "").trim();
  const lastSpace = s.lastIndexOf(" ");
  if (lastSpace > 0) {
    const tail = s.slice(lastSpace + 1);
    const dims = tail.split("×");
    if (dims.length === 2 && isDigits(dims[0]!) && isDigits(dims[1]!)) s = s.slice(0, lastSpace).trimEnd();
  }
  if (s.startsWith("버들항")) {
    const rest = s.slice(3).trimStart();
    const dot = rest.indexOf("·");
    if (dot >= 0 && rest.slice(0, dot).trimEnd().endsWith("건물")) {
      s = rest.slice(dot + 1).trim();
    } else if (s.length > 3 && (s[3] === " " || s[3] === "\t")) {
      s = rest;
    }
  }
  return s.trim();
}

const LAYERS = ["lowerTiles", "lowerOverlayTiles", "upperTiles", "upperOverlayTiles"] as const;

/**
 * 손으로 찍은 건물(놓기 기록 없음)의 킷: 그 문 칸의 그림을 입구로 적은 킷들 가운데 맵에 깔린 그림과 가장 많이 맞는 것.
 * 문 그림 하나를 여러 킷이 같이 쓴다(첨탑 성당 12×13 · 성당 블록 14×17 · 20×17 이 같은 문 칸) — 입구 타일이 알려 주는 이름은 그중 처음 것뿐이라
 * 성당 블록을 찍어도 «첨탑 성당» 으로 읽혔다. 킷의 칸을 문 자리에 겹쳐 맞는 칸 비율로 고른다(이름·낱말은 보지 않는다).
 */
function stampedKit(project: Project, map: GameMap, door: { x: number; y: number }, hinted: StructureKitDef | undefined): StructureKitDef | undefined {
  const tileset = project.tilesets[map.tilesetId];
  const kits = tileset?.structureKits ?? [];
  const base = kitBaseTile(tileset);
  const m = map as unknown as Record<string, ArrayLike<number> | undefined>;
  const at = (x: number, y: number): number[] => (x < 0 || y < 0 || x >= map.width || y >= map.height ? [] : LAYERS.map((l) => m[l]?.[y * map.width + x]).filter((t): t is number => typeof t === "number" && t >= 0).map(base));
  const doorTiles = new Set(at(door.x, door.y));
  // 맞는 비율이 같으면 맞은 칸이 많은 것 — 성당 블록은 첨탑 성당을 품고 있어 블록을 찍으면 둘 다 100% 맞는다.
  let best = hinted, bestScore = -1, bestHit = -1;
  for (const k of kits) {
    for (const p of (k.parts ?? []) as { kind?: string; dx?: number; dy?: number; w?: number; h?: number }[]) {
      if (p.kind !== "entrance" || typeof p.dx !== "number" || typeof p.dy !== "number") continue;
      for (let ey = p.dy; ey < p.dy + (p.h ?? 1); ey++) for (let ex = p.dx; ex < p.dx + (p.w ?? 1); ex++) {
        const row = k.rows?.[ey];
        if (![row?.tiles?.[ex], row?.upperTiles?.[ex]].some((t) => typeof t === "number" && doorTiles.has(base(t)))) continue;
        const ox = door.x - ex, oy = door.y - ey;
        let hit = 0, all = 0;
        (k.rows ?? []).forEach((r, y) => { for (let x = 0; x < k.width; x++) for (const t of [r.tiles?.[x], r.upperTiles?.[x]]) { if (typeof t !== "number" || t < 0) continue; all += 1; if (at(ox + x, oy + y).includes(base(t))) hit += 1; } });
        const score = all ? hit / all : 0;
        const same = Math.abs(score - bestScore) <= 1e-9;
        if (score > bestScore + 1e-9 || (same && hit > bestHit) || (same && hit === bestHit && k.id === hinted?.id)) { best = k; bestScore = score; bestHit = hit; }
      }
    }
  }
  return best;
}

/** 이 맵에 선 건물들의 문 — 맵의 타일에서 읽는다(킷이 문이라고 적은 그림 칸, place/entrances.ts): 마을 빌더가 세운 집도 stamp_object 로 손으로 찍은 건물도 같다. */
export function doorHouses(project: Project, map: GameMap | undefined): DoorHouse[] {
  const tileset = map ? project.tilesets[map.tilesetId] : undefined;
  if (!map || !tileset?.structureKits?.length) return [];
  return buildingEntrances(project, map).map((e) => {
    // 킷은 그 문 칸을 덮은 놓기 기록(마을 빌더의 집)이 먼저다 — 입구 타일은 킷 이름만 알려 주고, 이름이 같은 킷(«살림집» 여럿)이 있다.
    // 기록이 없는 손 찍기는 문 칸의 그림을 입구로 적은 킷들의 칸을 맵에 겹쳐 가장 잘 맞는 것(stampedKit).
    const placed = [...(map.structurePlacements ?? [])].reverse().find((pl) => e.x >= pl.x && e.x < pl.x + pl.w && e.y >= pl.y && e.y < pl.y + pl.h);
    const named = tileset.structureKits!.find((k) => k.id === e.kit) ?? tileset.structureKits!.find((k) => k.name === e.kit);
    const def = (placed ? tileset.structureKits!.find((k) => k.id === placed.kitId) : undefined) ?? stampedKit(project, map, e, named);
    const tier = kitTier(def);
    return { kit: def?.id ?? String(e.kit ?? ""), label: kitLabel(def), ...(tier ? { tier } : {}), front: e.front, tileset: tileset.id };
  });
}

/** (x,y) 가 문 앞 칸(또는 그 문 칸 · 문 앞 줄의 옆 칸)인 건물. 여럿이 걸리면 나중에 찍힌 것. */
export function doorHouseAt(project: Project, mapId: string | undefined, x: number, y: number): DoorHouse | undefined {
  const all = doorHouses(project, project.maps[mapId ?? ""]);
  const pick = (ok: (d: DoorHouse) => boolean) => [...all].reverse().find(ok);
  return pick((d) => d.front.x === x && d.front.y === y) ?? pick((d) => d.front.x === x && (d.front.y - 1 === y || d.front.y + 1 === y)) ?? pick((d) => Math.abs(d.front.x - x) === 1 && d.front.y === y);
}

/** 문 목록 한 줄의 꼬리: « 건물 이름» 과 단(작은 집은 단을 적지 않는다). */
export function doorTail(project: Project, mapId: string, kit: string | undefined): string {
  const map = project.maps[mapId];
  const def = map && kit ? project.tilesets[map.tilesetId]?.structureKits?.find((k) => k.id === kit) : undefined;
  if (!def) return "";
  const tier = kitTier(def), label = kitLabel(def);
  return `${label ? ` «${label}»` : ""}${tier && tier !== "small" ? ` ${tier}` : ""}`;
}

/** 칸 배치로 깐 실내 맵의 방 수(칸 배치 선언이 없으면 undefined — 구성 표로 지은 집·다른 빌더의 맵). */
function laidRooms(map: GameMap | undefined): number | undefined {
  if (!map || !(map.locations ?? []).some((l) => (l.tags ?? []).includes(LAYOUT_TAG))) return undefined;
  return (map.locations ?? []).filter((l) => (l.tags ?? []).includes("hand-layout-room")).length || undefined;
}

/**
 * create_transfer_pair 가 큰 건물(대형·초대형)의 문과 방이 모자란 칸 배치 실내를 이었으면 그 사실과 고칠 호출 한 줄. 아니면 undefined.
 * 실내를 먼저 짓고 겉을 나중에 찍어 잇는 순서(r6 대성당)에서는 이 순간에야 어느 건물의 안인지가 정해진다.
 */
export function thinInsideNote(project: Project, args: unknown): string | undefined {
  const a = (args as { a?: { mapId?: string; x?: number; y?: number }; b?: { mapId?: string; x?: number; y?: number } } | undefined) ?? {};
  for (const [out, inn] of [[a.a, a.b], [a.b, a.a]] as const) {
    if (!out?.mapId || !inn?.mapId || typeof out.x !== "number" || typeof out.y !== "number") continue;
    const house = doorHouseAt(project, out.mapId, out.x, out.y);
    const need = house?.tier ? TIER_MIN_ROOMS[house.tier] : undefined;
    const rooms = laidRooms(project.maps[inn.mapId]);
    if (!house || !need || house.tier === "medium" || rooms === undefined || rooms >= need) continue;
    const name = project.maps[inn.mapId]?.name ?? inn.mapId;
    return `[Building size] The door at (${house.front.x},${house.front.y}) belongs to «${house.label}» (${house.kit}), a ${house.tier} building — a ${house.tier} building has ${need} or more rooms inside, and «${name}» has ${rooms}. `
      + `To make the inside match the building: make_place({"type":"interior","name":${JSON.stringify(name)},"mapId":${JSON.stringify(inn.mapId)},"hints":{"door":[${house.front.x},${house.front.y}]}}) without layout lays the ${house.tier} plan (rooms, doors between them, stairs), or send a layout with ${need}+ rooms the same way. Leave it if a small inside is what you want.`;
  }
  return undefined;
}

/** 문 앞 칸(또는 그 위 문 칸)에 다른 맵으로 가는 이동 이벤트가 있나 — 이미 어느 실내로 이어진 문. */
function doorLinked(map: GameMap, front: { x: number; y: number }): boolean {
  return (map.events ?? []).some((e) => e.x === front.x && (e.y === front.y || e.y === front.y - 1)
    && (e.pages ?? []).some((p) => (p.commands ?? []).some((c) => { const r = c as unknown as { kind?: string; mapId?: string }; return r.kind === "transfer" && !!r.mapId && r.mapId !== map.id; })));
}

/**
 * hints.door 없이 온 실내의 건물 — 바깥 맵(들)의 아직 이어지지 않은 문 가운데, 장소 이름이 가리키는 건물(nearestBuildingKits — 칩셋의 킷 id · 이름)의 문.
 * 이름이 아무 건물도 가리키지 않거나 그 건물의 빈 문이 없으면 undefined(바깥 칩셋만 따른다). 낱말 목록을 두지 않는다: 킷 이름이 정한다.
 * 왜(2026-11-17 r8 D2): hints.door 없이 온 «갈매나루 여관» 이 문 뒤 건물을 몰라 지시문 카드의 v5 로 깔렸다.
 */
export function doorHouseForName(project: Project, hostMapIds: readonly string[], placeName: string): (DoorHouse & { mapId: string }) | undefined {
  for (const mapId of hostMapIds) {
    const map = project.maps[mapId];
    const kits = map ? project.tilesets[map.tilesetId]?.structureKits ?? [] : [];
    if (!map || !kits.length) continue;
    const free = doorHouses(project, map).filter((d) => !doorLinked(map, d.front));
    if (!free.length) continue;
    // 이름 전체, 그다음 이름의 낱말마다(«갈매나루 여관» → «여관») — 마을 이름 낱말은 어느 건물도 가리키지 않는다.
    const words = [placeName, ...placeName.split(/\s+/u).filter((w) => w.length >= 2).reverse()];
    for (const w of words) {
      const want = new Set(nearestBuildingKits(kits, w).kits.map((k) => k.id));
      const hit = want.size ? free.find((d) => want.has(d.kit)) : undefined;
      if (hit) return { ...hit, mapId };
    }
  }
  return undefined;
}

export interface MapEntranceSummary {
  readonly buildingDoors?: readonly {
    readonly label: string;
    readonly door: readonly [number, number];
    readonly front: readonly [number, number];
    readonly width?: number;
    readonly linkedTo?: string;
  }[];
  readonly roomExits?: readonly {
    readonly kind: "south-exit" | "north-exit" | "west-exit" | "east-exit" | "stairs";
    readonly x: number;
    readonly y: number;
    readonly width?: number;
    readonly height?: number;
    readonly linkedTo?: string;
  }[];
  readonly edgePassages?: readonly {
    readonly side: "north" | "south" | "east" | "west";
    readonly kind: "road" | "open-gap";
    readonly x: number;
    readonly y: number;
    readonly width?: number;
    readonly height?: number;
    readonly linkedTo?: string;
  }[];
  readonly edgeRoads?: readonly {
    readonly side: "north" | "south" | "east" | "west";
    readonly x: number;
    readonly y: number;
    readonly width?: number;
    readonly height?: number;
  }[];
  readonly transfers?: readonly {
    readonly id: string;
    readonly x: number;
    readonly y: number;
    readonly toMapId: string;
    readonly toMapName: string;
    readonly to: readonly [number, number];
    readonly locked?: boolean;
  }[];
}

function collectEventTransfers(node: unknown, out: { mapId: string; x: number; y: number }[] = []): { mapId: string; x: number; y: number }[] {
  if (Array.isArray(node)) { for (const n of node) collectEventTransfers(n, out); return out; }
  if (!node || typeof node !== "object") return out;
  const r = node as { kind?: unknown; mapId?: unknown; x?: unknown; y?: unknown };
  if (r.kind === "transfer" && typeof r.mapId === "string" && typeof r.x === "number" && typeof r.y === "number") {
    out.push({ mapId: r.mapId, x: r.x, y: r.y });
  }
  for (const v of Object.values(node)) if (v && typeof v === "object") collectEventTransfers(v, out);
  return out;
}

function isTransferEventLocked(ev: GameEvent): boolean {
  const pages = ev.pages ?? [];
  const moving = pages.filter((p) => collectEventTransfers(p.commands ?? []).length > 0);
  return moving.length > 0 && moving.every((p) => (p.conditions?.length ?? 0) > 0);
}

/**
 * 맵의 모든 출입구 정보(건물 문·실내 외벽 출구·계단·가장자리 길 끝·이미 설치된 이동 이벤트)를 요약한다.
 * inspect 와 make_place/edit_place 결과(finishPlace)가 같은 요약을 모델에게 돌려줘, 1x 그림 눈대중 대신 정확한 좌표로 create_transfer_pair 를 호출하게 한다.
 */
export function summarizeMapEntrances(project: Project, map: GameMap | undefined): MapEntranceSummary {
  if (!map) return {};
  const transfers: NonNullable<MapEntranceSummary["transfers"]>[number][] = [];
  const transferAt = new Map<string, string>();
  for (const ev of map.events ?? []) {
    const targets = collectEventTransfers(ev.pages?.length ? ev.pages : ev.commands ?? []);
    const first = targets.find((t) => t.mapId !== map.id) ?? targets[0];
    if (!first) continue;
    const destName = project.maps[first.mapId]?.name ?? first.mapId;
    transfers.push({
      id: ev.id,
      x: ev.x,
      y: ev.y,
      toMapId: first.mapId,
      toMapName: destName,
      to: [first.x, first.y],
      ...(isTransferEventLocked(ev) ? { locked: true } : {}),
    });
    transferAt.set(`${ev.x},${ev.y}`, `${destName}(${first.mapId})`);
  }

  // 1) 야외 건물 문(가로로 이어진 2칸 이상 문은 하나로 묶는다)
  const rawHouses = doorHouses(project, map);
  const groupedDoors: NonNullable<MapEntranceSummary["buildingDoors"]>[number][] = [];
  const seenDoor = new Set<string>();
  for (const h of rawHouses) {
    const doorX = h.front.x;
    const doorY = h.front.y - 1;
    const key = `${doorX},${doorY}`;
    if (seenDoor.has(key)) continue;
    let width = 1;
    while (rawHouses.some((o) => o.kit === h.kit && o.front.y === h.front.y && o.front.x === doorX + width)) {
      seenDoor.add(`${doorX + width},${doorY}`);
      width += 1;
    }
    seenDoor.add(key);
    let linkedTo: string | undefined;
    for (let dx = 0; dx < width && !linkedTo; dx++) {
      linkedTo = transferAt.get(`${doorX + dx},${doorY}`) ?? transferAt.get(`${doorX + dx},${h.front.y}`);
    }
    groupedDoors.push({
      label: h.label || h.kit,
      door: [doorX, doorY],
      front: [h.front.x, h.front.y],
      ...(width > 1 ? { width } : {}),
      ...(linkedTo ? { linkedTo } : {}),
    });
  }

  // 2) 실내 외벽 출구(남/북/동/서 틈) + 계단
  const mMeta = map as unknown as { mapRole?: string; climate?: { mode?: string } };
  const isIndoor = mMeta.mapRole === "interior" || mMeta.climate?.mode === "indoor" || map.tilesetId === "atlas_biome_interior";
  const roomExits: NonNullable<MapEntranceSummary["roomExits"]>[number][] = [];
  if (isIndoor) {
    const southSpans = handInteriorMapExits(project, map);
    for (const sp of southSpans) {
      let linkedTo: string | undefined;
      for (let dx = 0; dx < sp.width && !linkedTo; dx++) linkedTo = transferAt.get(`${sp.x + dx},${sp.y}`);
      roomExits.push({ kind: "south-exit", x: sp.x, y: sp.y, ...(sp.width > 1 ? { width: sp.width } : {}), ...(linkedTo ? { linkedTo } : {}) });
    }
    // 북·서·동 외벽 통행 틈(4방향 실내 출입구 지원)
    const scanEdgeSpans = (side: "north-exit" | "west-exit" | "east-exit") => {
      if (side === "north-exit") {
        for (let x = 1; x < map.width - 1;) {
          if (!isPassable(project, map, x, 0) || !isPassable(project, map, x, 1)) { x++; continue; }
          const start = x++;
          while (x < map.width - 1 && isPassable(project, map, x, 0) && isPassable(project, map, x, 1)) x++;
          const width = x - start;
          if (width <= 4) {
            let linkedTo: string | undefined;
            for (let dx = 0; dx < width && !linkedTo; dx++) linkedTo = transferAt.get(`${start + dx},0`);
            roomExits.push({ kind: side, x: start, y: 0, ...(width > 1 ? { width } : {}), ...(linkedTo ? { linkedTo } : {}) });
          }
        }
      } else {
        const edgeX = side === "west-exit" ? 0 : map.width - 1;
        const inX = side === "west-exit" ? 1 : map.width - 2;
        for (let y = 1; y < map.height - 1;) {
          if (!isPassable(project, map, edgeX, y) || !isPassable(project, map, inX, y)) { y++; continue; }
          const start = y++;
          while (y < map.height - 1 && isPassable(project, map, edgeX, y) && isPassable(project, map, inX, y)) y++;
          const height = y - start;
          if (height <= 8) {
            let linkedTo: string | undefined;
            for (let dy = 0; dy < height && !linkedTo; dy++) linkedTo = transferAt.get(`${edgeX},${start + dy}`);
            roomExits.push({ kind: side, x: edgeX, y: start, ...(height > 1 ? { height } : {}), ...(linkedTo ? { linkedTo } : {}) });
          }
        }
      }
    };
    scanEdgeSpans("north-exit");
    scanEdgeSpans("west-exit");
    scanEdgeSpans("east-exit");
  }
  const stairs = declaredStairCells(project, map);
  for (const st of stairs.slice(0, 8)) {
    const linkedTo = transferAt.get(`${st.x},${st.y}`) ?? transferAt.get(`${st.x},${st.y + 1}`);
    roomExits.push({ kind: "stairs", x: st.x, y: st.y, ...(linkedTo ? { linkedTo } : {}) });
  }

  // 3) 야외 가장자리 출입 구간(연속 도로 구간 + 나무/벽/물로 감싸인 비도로 개방 통로 구간 — 중앙점 1개로 뭉개지 않고 전체 폭·높이를 그대로 보고)
  const edgePassages: NonNullable<MapEntranceSummary["edgePassages"]>[number][] = [];
  const edgeRoads: NonNullable<MapEntranceSummary["edgeRoads"]>[number][] = [];
  if (!isIndoor) {
    const roads = roadCellSet(project, map);
    const isRoadAt = (x: number, y: number) => roads.has(y * map.width + x);
    const scanOutdoorEdge = (side: "north" | "south" | "west" | "east") => {
      const horiz = side === "north" || side === "south";
      const limit = horiz ? map.width : map.height;
      const fixed = side === "north" ? 0 : side === "south" ? map.height - 1 : side === "west" ? 0 : map.width - 1;
      const inward = side === "north" ? 1 : side === "south" ? map.height - 2 : side === "west" ? 1 : map.width - 2;
      const pt = (i: number) => horiz ? { x: i, y: fixed } : { x: fixed, y: i };
      const inPt = (i: number) => horiz ? { x: i, y: inward } : { x: inward, y: i };
      const passAt = (i: number) => {
        const a = pt(i), b = inPt(i);
        return isPassable(project, map, a.x, a.y) && isPassable(project, map, b.x, b.y);
      };
      // 3a) 연속 도로 구간 (폭 1..12)
      const covered = new Set<number>();
      for (let i = 0; i < limit;) {
        const p = pt(i);
        if (!passAt(i) || !isRoadAt(p.x, p.y)) { i++; continue; }
        const start = i++;
        while (i < limit && passAt(i) && isRoadAt(pt(i).x, pt(i).y)) i++;
        const len = i - start;
        if (len > 12) continue;
        for (let k = start; k < i; k++) covered.add(k);
        const head = pt(start);
        let linkedTo: string | undefined;
        for (let k = start; k < i && !linkedTo; k++) {
          const c = pt(k);
          linkedTo = transferAt.get(`${c.x},${c.y}`);
        }
        const spanProps = len > 1 ? (horiz ? { width: len } : { height: len }) : {};
        edgePassages.push({ side, kind: "road", x: head.x, y: head.y, ...spanProps, ...(linkedTo ? { linkedTo } : {}) });
        edgeRoads.push({ side, x: head.x, y: head.y, ...spanProps });
      }
      // 3b) 나무·벽·물 등으로 양옆이 감싸인 비도로 개방 통로 구간 (폭 1..12)
      for (let i = 0; i < limit;) {
        if (!passAt(i) || covered.has(i)) { i++; continue; }
        const start = i++;
        while (i < limit && passAt(i) && !covered.has(i)) i++;
        const len = i - start;
        if (len > 12) continue;
        // 양옆 중 적어도 한쪽(또는 양쪽)이 막혀 있는 분명한 통로 틈만 보고 (완전 텅 빈 초원 변 제외)
        const leftBlocked = start > 0 && !isPassable(project, map, pt(start - 1).x, pt(start - 1).y);
        const rightBlocked = i < limit && !isPassable(project, map, pt(i).x, pt(i).y);
        if (!leftBlocked || !rightBlocked) continue;
        const head = pt(start);
        let linkedTo: string | undefined;
        for (let k = start; k < i && !linkedTo; k++) {
          const c = pt(k);
          linkedTo = transferAt.get(`${c.x},${c.y}`);
        }
        const spanProps = len > 1 ? (horiz ? { width: len } : { height: len }) : {};
        edgePassages.push({ side, kind: "open-gap", x: head.x, y: head.y, ...spanProps, ...(linkedTo ? { linkedTo } : {}) });
      }
    };
    scanOutdoorEdge("north");
    scanOutdoorEdge("south");
    scanOutdoorEdge("west");
    scanOutdoorEdge("east");
  }

  return {
    ...(groupedDoors.length ? { buildingDoors: groupedDoors.slice(0, 24) } : {}),
    ...(roomExits.length ? { roomExits: roomExits.slice(0, 16) } : {}),
    ...(edgePassages.length ? { edgePassages: edgePassages.slice(0, 16) } : {}),
    ...(edgeRoads.length ? { edgeRoads: edgeRoads.slice(0, 12) } : {}),
    ...(transfers.length ? { transfers } : {}),
  };
}
