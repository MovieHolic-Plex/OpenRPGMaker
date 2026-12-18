// 세계 장소 채우기 — 위험한 종류(★)의 구성기 맵에 보이는 적과 보물상자를 둔다.
// 왜(2026-11-10): 구성기는 땅·집·소품만 깐다. 버들항 던전 빌더는 적·상자를 같이 두는데 세계 장소는 걸어 지나가는 빈 맵이었다(판정 38판: 보상 0.88/3).
// 새 도구는 없다 — place_field_enemy(시작 파티에 맞춘 잡몹 사본)·place_chest 를 들어온 칸에서 먼 자리에 부른다. 되풀이 안전(이벤트 id 로 센다).
import { pickFittedTroops, pickSpot } from "@/editor/tools/jrpgVolumeTools";
import { isPassable } from "@/project/collision";
import { walkStart } from "./cells";
import { isBossRoom, isStoryRoom, storyLanes, storyThings, watchesLane } from "./storyWays";
import { behindBuildingStrip } from "./entrances";
import { incomingLandings } from "./where";
import { laneCells } from "./placementRules";
import { applyThemeBackdrop, placeThemeOf, themeFieldTroops, usableLoot } from "./placeTheme";
import type { BuildRun } from "../shared/types";
import { leadEnemyId, useCurrentArt } from "../story/currentFoes";

type Cell = { readonly x: number; readonly y: number };
/** 맵 넓이에 따른 보이는 적 수 — 방 한 칸짜리 묘실은 하나, 큰 바깥 맵은 셋. */
const foeCount = (cells: number): number => (cells >= 1200 ? 3 : cells >= 280 ? 2 : 1);
/** 보이는 적이 주인공을 알아채는 거리(칸) — 곁을 지나가면 덤비고, 멀리 돌아가면 피할 수 있다. */
const NOTICE_RANGE = 3;
const isDigits = (s: string): boolean => s.length > 0 && [...s].every((c) => c >= "0" && c <= "9");

function worldFoeIndex(mapId: string, eventId: string): number | undefined {
  const prefix = `ev_${mapId}_wfoe`;
  if (!eventId.startsWith(prefix)) return undefined;
  const tail = eventId.slice(prefix.length);
  return isDigits(tail) ? Number(tail) : undefined;
}

function findBattleTroopId(node: unknown): string | undefined {
  if (Array.isArray(node)) {
    for (const item of node) {
      const hit = findBattleTroopId(item);
      if (hit) return hit;
    }
    return undefined;
  }
  if (!node || typeof node !== "object") return undefined;
  const rec = node as Record<string, unknown>;
  if (typeof rec.troopId === "string" && rec.troopId) return rec.troopId;
  for (const val of Object.values(rec)) {
    if (val && typeof val === "object") {
      const hit = findBattleTroopId(val);
      if (hit) return hit;
    }
  }
  return undefined;
}

function collectChangeItemIds(node: unknown, out: string[] = []): string[] {
  if (Array.isArray(node)) {
    for (const item of node) collectChangeItemIds(item, out);
    return out;
  }
  if (!node || typeof node !== "object") return out;
  const rec = node as Record<string, unknown>;
  if (rec.kind === "changeItem" && typeof rec.itemId === "string" && rec.itemId) out.push(rec.itemId);
  for (const val of Object.values(rec)) {
    if (val && typeof val === "object") collectChangeItemIds(val, out);
  }
  return out;
}

/**
 * 한 맵에 적·상자를 둔다. 둔 것이 있으면 한 줄(없으면 undefined). entrance = 그 맵에 들어오는 칸(없으면 가장 큰 걸음 덩이).
 * 적 · 전투 배경은 그 장소의 테마에서 고른다(placeTheme) — 사막 피라미드에 «광산 해골 궁수» 와 숲 배경이 섰다. 맞는 그림이 없어 대역을 쓰면 onGap 으로 알린다.
 */
export function populateWorldPlace(run: BuildRun, mapId: string, entrance: { readonly x: number; readonly y: number } | undefined, salt: number, onGap?: (line: string) => void, keep?: ReadonlyMap<number, string>): string | undefined {
  const map0 = run.ctx.project.maps[mapId];
  if (!map0) return undefined;
  // 들어오는 칸 = 이 맵으로 오는 이동의 도착 칸(이은 뒤에 부른다). 구성기의 «들어서는 칸» 은 맵 한가운데일 수 있어 그 다음에 본다.
  const landings = incomingLandings(run.ctx.project, mapId).filter((c) => isPassable(run.ctx.project, map0, c.x, c.y));
  const origin: Cell = landings[0] ?? (entrance && isPassable(run.ctx.project, map0, entrance.x, entrance.y) ? { x: entrance.x, y: entrance.y } : walkStart(run.ctx.project, map0));
  const foeId = (n: number) => `ev_${mapId}_wfoe${n}`, chestId = `ev_${mapId}_wchest`;
  const taken = new Set<string>();
  // 건물 뒤 띠에는 적·상자를 두지 않는다 — 지붕 줄 뒤에 숨는다.
  const strip = behindBuildingStrip(run.ctx.project, map0);
  // 어느 도착 칸에서든 다섯 걸음 안에는 적·상자를 두지 않는다 — 들어서자마자 싸우지 않게(맵에 문이 여럿이면 첫 문만 재면 다른 문 앞에 적이 선다).
  // 차도·선로 칸도 피한다 — 끝맺음 관문의 «사람 자리» 가 상자·적에게도 같은 것을 짚는다(명세 은행 r1s-fun: 보물상자가 선로 칸 (1,32) 에).
  const lanes = laneCells(run.ctx.project, map0);
  const hidden = (c: Cell) => !!strip[c.y * map0.width + c.x] || lanes.has(c.y * map0.width + c.x) || landings.some((l) => Math.abs(l.x - c.x) + Math.abs(l.y - c.y) <= 5);
  // 보스 방(도망 못 치는 싸움·쉼터가 섰거나, 청사진의 싸우는 단계가 이 방을 쓴다)에는 돌아다니는 적을 두지 않는다. 바깥 맵에서는 들어오는 칸과 단계·보스·쉼터 사이의 길을 지켜보는 자리를 피한다.
  const things = storyThings(run.ctx.project, mapId);
  const noFoes = isBossRoom(run.ctx.project, mapId);
  // 길을 비키는 것은 넓은 맵에서만 — 방 한 칸에는 비킬 자리가 없다(보스 방이 아니면 그 장소의 적은 그대로 선다).
  const storyWay = things.length && !isStoryRoom(run.ctx.project, mapId) ? storyLanes(run.ctx.project, mapId, things) : new Set<number>();
  const foeHidden = (c: Cell) => hidden(c) || watchesLane(map0, storyWay, c, NOTICE_RANGE);
  const backdrop = applyThemeBackdrop(run.ctx.project, mapId);
  if (backdrop.gap) onGap?.(backdrop.gap);
  const themed = themeFieldTroops(run.ctx.project, mapId);
  for (const gap of themed.gaps) onGap?.(gap);
  const troops = themed.troopIds.length ? themed.troopIds : pickFittedTroops(run.ctx.project, undefined, map0).field;
  const want = foeCount(map0.width * map0.height);
  let foes = 0;
  for (let n = 1; n <= want && troops.length && !noFoes; n++) {
    const map = run.ctx.project.maps[mapId]!;
    if (map.events.some((e) => e.id === foeId(n))) continue;
    // 들어온 칸에서 중간~먼 쪽으로 퍼뜨린다(문 앞에서 바로 싸우지 않게 최소 6걸음).
    const spot = pickSpot(run.ctx.project, map, origin, taken, 0.45 + (0.4 * (n - 1)) / Math.max(1, want - 1), 6, foeHidden);
    if (!spot) break;
    const troopId = keep?.get(n) ?? troops[(salt + n) % troops.length]!;
    // 세우는 적의 현행 그림을 먼저 넣는다 — 놓는 도구가 그 그림(전투 그림)으로 세운다(옛 걷기 칩이 아니라).
    useCurrentArt(run.ctx.project, leadEnemyId(run.ctx.project, troopId));
    // 보이는 적은 걷는다 — 서 있기만 하는 적은 말 걸 사람으로 읽힌다(«해골 NPC 를 조사하자 전투»). 두 방향 · 한 칸 왕복까지 해 보고 그래도 없을 때만 세워 둔다.
    const walks = [{ length: 2, axis: n % 2 ? "horizontal" : "vertical" }, { length: 2, axis: n % 2 ? "vertical" : "horizontal" }, { length: 1, axis: "any" }];
    // 걷다가 주인공이 가까이(세 칸 안) 오면 알아채고 다가온다 — 순찰만 하는 적은 주인공 바로 옆을 스쳐 지나가고도 싸움을 걸지 않았다.
    const placed = walks.some((patrol) => run.call("place_field_enemy", { mapId, x: spot.x, y: spot.y, troopId, behavior: "chase", sightRange: NOTICE_RANGE, pace: "slow", patrol, id: foeId(n) }).ok)
      || walks.some((patrol) => run.call("place_field_enemy", { mapId, x: spot.x, y: spot.y, troopId, behavior: "patrol", patrol, id: foeId(n) }).ok)
      || run.call("place_field_enemy", { mapId, x: spot.x, y: spot.y, troopId, behavior: "stationary", id: foeId(n) }).ok;
    if (placed) foes += 1;
  }
  let chest = false;
  const map = run.ctx.project.maps[mapId]!;
  if (!map.events.some((e) => e.id === chestId)) {
    const spot = pickSpot(run.ctx.project, map, origin, taken, 0.97, 6, hidden);
    if (spot) chest = !!run.call("place_chest", { mapId, x: spot.x, y: spot.y, id: chestId, name: "깊은 곳의 보물상자", contents: usableLoot(run.ctx.project, salt) }).ok;
  }
  if (!foes && !chest && !backdrop.note) return undefined;
  return `「${map.name ?? mapId}」 ${[foes ? `보이는 적 ${foes}` : "", chest ? "보물상자 1" : "", backdrop.note ?? ""].filter(Boolean).join(" · ")}`;
}

/**
 * 이야기가 지어진 뒤에 한 번 더 본다 — 세계 채우기는 경로(단계 이벤트·보스·쉼터)보다 먼저 돌아 그것들의 자리를 모른다.
 * 보스 방(도망 못 치는 싸움·쉼터가 선 방)의 돌아다니는 적은 걷고, 그 밖의 맵에서 들어오는 칸과 단계·보스·쉼터 사이의 길을 지켜보는 적은 같은 무리로 다른 자리에 다시 놓는다(자리가 없으면 걷는다).
 * 되풀이 안전. 한 일 한 줄씩.
 */
export function clearFoesFromStoryWays(run: BuildRun, onGap?: (line: string) => void): string[] {
  const notes: string[] = [];
  for (const mapId of Object.keys(run.ctx.project.maps)) {
    const project = run.ctx.project;
    const map = project.maps[mapId]!;
    const foes = map.events.flatMap((e) => { const n = worldFoeIndex(mapId, e.id); return n !== undefined ? [{ ev: e, n }] : []; });
    const things = foes.length ? storyThings(project, mapId) : [];
    if (!things.length) continue;
    const room = isBossRoom(project, mapId);
    // 보스 방이 아닌 방의 적은 그대로 둔다 — 그 장소의 싸움이다(비킬 자리가 없다. 보스 밴드는 그 싸움을 «피할 수 없는 전투» 로 센다).
    if (!room && isStoryRoom(project, mapId)) continue;
    const way = room ? undefined : storyLanes(project, mapId, things);
    const off = foes.filter(({ ev }) => room || watchesLane(map, way!, ev, NOTICE_RANGE));
    if (!off.length) continue;
    const keep = new Map(off.flatMap(({ ev, n }) => { const id = findBattleTroopId(ev.pages ?? []); return id ? [[n, id] as const] : []; }));
    // 걷힌 것만 센다 — 걷기가 거절된 적은 제자리에 그대로 있다(«다른 자리로» 라고 적지 않는다).
    const gone = off.filter(({ ev }) => run.call("remove_event", { mapId, eventId: ev.id }).ok);
    if (!gone.length) continue;
    if (!room) populateWorldPlace(run, mapId, undefined, 0, onGap, keep);
    const back = room ? 0 : gone.filter(({ ev }) => run.ctx.project.maps[mapId]!.events.some((e) => e.id === ev.id)).length;
    notes.push(`「${map.name ?? mapId}」 ${room ? `방에 보스·쉼터가 있어 돌아다니는 적 ${gone.length} 걷음` : `단계로 가는 길을 지켜보던 적 ${gone.length} — 다른 자리로 ${back}${back < gone.length ? ` · 걷음 ${gone.length - back}` : ""}`}`);
  }
  return notes;
}

/**
 * 앞선 빌드가 세운 세계 장소의 적·상자가 그 장소의 테마 밖이면 걷고 다시 놓는다 — 적은 앞장선 적의 전투 그림으로 견준다(맞춤 사본도 같은 그림이다).
 * 상자는 제작 재료(쓸 곳 없는 것)를 줄 때만. 이미 맞으면 아무것도 하지 않는다(되풀이 안전).
 */
export function restockOffThemePlaces(run: BuildRun, onGap?: (line: string) => void): string[] {
  const notes: string[] = [];
  for (const mapId of Object.keys(run.ctx.project.maps)) {
    const project = run.ctx.project;
    const map = project.maps[mapId]!;
    if (!placeThemeOf(project, mapId)?.kind?.danger) continue;
    const foes = map.events.filter((e) => worldFoeIndex(mapId, e.id) !== undefined);
    const chest = map.events.find((e) => e.id === `ev_${mapId}_wchest`);
    if (!foes.length && !chest) continue;
    const spriteOf = (troopId: string): string => {
      const troop = project.database.troops.find((t) => t.id === troopId);
      const lead = project.database.enemies.find((e) => e.id === (troop?.members?.[0]?.enemyId ?? troop?.enemyIds?.[0]));
      return String((lead as { monsterResourceId?: string } | undefined)?.monsterResourceId ?? "");
    };
    const themed = new Set(themeFieldTroops(project, mapId).troopIds.map(spriteOf));
    const offFoes = themed.size ? foes.filter((ev) => !themed.has(spriteOf(findBattleTroopId(ev.pages ?? []) ?? ""))) : [];
    const junk = !!chest && collectChangeItemIds(chest.pages ?? []).some((itemId) => project.database.items.find((i) => i.id === itemId)?.type === "normalGoods");
    if (!offFoes.length && !junk) continue;
    for (const ev of [...offFoes, ...(junk ? [chest!] : [])]) run.call("remove_event", { mapId, eventId: ev.id });
    const salt = [...mapId].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7) % 9973;
    const placed = populateWorldPlace(run, mapId, undefined, salt, onGap);
    notes.push(`「${map.name ?? mapId}」 테마 밖 ${[offFoes.length ? `적 ${offFoes.length}` : "", junk ? "상자 보상" : ""].filter(Boolean).join(" · ")} 다시 놓음${placed ? ` — ${placed}` : ""}`);
  }
  return notes;
}
