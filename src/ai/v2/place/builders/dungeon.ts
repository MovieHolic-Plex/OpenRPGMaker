// 조수 v2 던전·동굴 빌더 — PlaceSpec(dungeon|cave) → v1 author_dungeon 인자. 모델은 칸·좌표를 쓰지 않는다.
// 명세 낱말(한·영)을 도구 손잡이(type·direction·gimmick·troops·inspiration)로 옮기고, 도구가 손잡이로 못 하는 것만
// 기존 도구(upsert_enemy·upsert_troop·place_field_enemy·place_chest·remove_event)로 뒤에서 채운다:
// 층마다 보이는 적 수, 가장 깊은 곳 상자, 보스 그림이 잡몹·수문장과 다르게.
import { blankCurrentMap } from "../placeTarget";
import { findGiantBossCharsetAsset, giantBossPageGraphic, matchGiantBossCharset } from "@/assets/giantBossCharsets";
import { ensureBossRest, ensureHealingAccess } from "../../story/healingAccess";
import { DUNGEON_TYPES, type DungeonType } from "@/editor/dungeonKit/types";
import { isPassable } from "@/project/collision";
import { standGroundCoverTile } from "@/assets/tilesetStands";
import { terrainReachability } from "@/project/terrainReachability";
import { cloneProjectSharingSharedDictionaries } from "@/project/projectClone";
import type { GameMap, Project } from "@/project/types";
import { createBuildRun } from "../../shared/buildRun";
import { carryFloorEvents, retargetIncoming } from "./dungeonRebuildCarry";
import type { BuildRun, BuilderCall, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec } from "../../shared/types";
import { FOE_WORDS, BOSS_WORDS, DungeonPlan, Pt, art, planTroops } from "./dungeonFoes";
import { avoidGrammars, grammarDesign, grammarKindOf, pickGrammar, type GrammarPick } from "../placeGrammar";
import { VARIETY_GATE, closestTwin, type Twin } from "../structureSimilarity";

/** v2 계획 모델에게 주는 유일한 던전 지식(≤900자). */
export const DUNGEON_CARD =
  "[Dungeon/cave type:dungeon|cave] Beodeul chipset. theme = exactly one of: forest · swamp · volcano · ice · pyramid · tower · otherworld (demon realm) · castle · catacomb · temple (ruins) · " +
  "mine · sewer · labyrinth · cave · sunken (drowned temple) · hideout (bandit cave); omitted = chosen per game. size small|medium|large, floors 1–5 (towers go up, the rest go down; the boss is in the innermost room of the last floor). " +
  "features: name foes that should appear here (늑대 wolf · 유령 ghost · 미라 mummy · 전갈 scorpion · 눈알 eyeball · 갑옷 armor · 박쥐 bat) and bosses (히드라 hydra · 붉은 용 red dragon · 얼음 용 ice dragon · 대마법사 archmage · 마계의 군주 demon lord). Leave place names in name. " +
  "Also supports boss · chests · enemies · empty (no foes), trap devices (sand trap), bridge, magic circle, lever, ice slide, minecart, flooded (flooded room), goblin lair. " +
  "You design the floor: spec.dungeonDesign = {entrance side, rooms[{id, role(entrance·boss·treasure·lake·camp·shrine·hall·grotto), size, shape(blob·cavern·long·shaft·ring·twin), at spot in the map, water(none·pool·lake·stream), features}], links[{from,to,kind}]} — vocabulary and sample pictures in dungeon_parts; the function only fixes overlap, paths and reachability (a call without a design is sent back once). " +
  "hints: variant (another layout) · direction (up|down) · gimmick · inspiration (a game name, e.g. «like Elden Ring»). For towers pick each floor yourself: floorShapes «cross,spiral,hall» (bottom floor first — middle ring·gallery·cross·spiral·twin, top ring·hall·observatory), floorGimmicks «none,teleporter» (middle-floor devices lever·bridge·teleporter·minecart·iceslide·sandpit·none). Fix with edit_place set.dungeonDesign (the whole fixed design) · variant · features — single props cannot be edited.";

const KNOWN_HINTS = new Set(["type", "size", "floors", "direction", "seed", "variant", "width", "height", "populate", "flooded", "lair", "puzzle", "style", "gimmick", "inspiration", "layout", "floorShapes", "floorGimmicks"]);
const BEODEUL_TILESET = "beodeul_city";
const GRAMMAR_HINTS = new Set(["grammar", "avoidGrammars"]);
const TYPES: readonly DungeonType[] = DUNGEON_TYPES;

interface DungeonState { readonly args: Record<string, unknown>; readonly seed?: number; readonly variant?: number; readonly floors: readonly string[] }

const num = (v: unknown): number | undefined => (typeof v === "number" && Number.isFinite(v) ? v : undefined);

/**
 * 조수가 고르는 던전 종류 — 닫힌 집합(카드에 그대로 적힌다): 시공기 종류 14 + 깃발이 붙은 둘(sunken = 물에 잠긴 신전, hideout = 도적 소굴 동굴).
 * 2026-11-15 감독: 종류는 이 집합의 값(spec.theme · hints.type)과 게임 열쇠·장소의 이야기 역할로 정한다 — 모델이 쓴 자유 낱말·이름을 정규식 표로 읽지 않는다.
 */
export const DUNGEON_KINDS = [...DUNGEON_TYPES, "sunken", "hideout"] as const;
export type DungeonKind = (typeof DUNGEON_KINDS)[number];
const KIND_FLAGS: Partial<Record<DungeonKind, { readonly type: DungeonType; readonly flag: "flooded" | "lair" }>> = { sunken: { type: "temple", flag: "flooded" }, hideout: { type: "cave", flag: "lair" } };
/** 종류를 안 준 「던전」을 게임 열쇠로 고를 후보 — 이야기 역할마다: 보스가 있는 끝 던전(final)과 곁 던전(side). 숲·늪·이계·미궁은 말해야 나온다. */
const KEY_KINDS: Readonly<Record<"final" | "side", readonly DungeonKind[]>> = {
  final: ["castle", "tower", "volcano", "pyramid", "catacomb", "temple"],
  side: ["catacomb", "sewer", "mine", "ice", "temple", "sunken", "castle", "cave", "hideout"],
};
const token = (v: unknown): string => String(v ?? "").trim().toLowerCase();
/** 장소의 이야기 역할: features 에 boss 가 있거나 3층 이상이면 끝 던전. */
export const dungeonRole = (spec: PlaceSpec): "final" | "side" => ((spec.features ?? []).some((f) => token(f) === "boss") || (spec.floors ?? 1) >= 3 ? "final" : "side");

/** 종류 고르기: hints.type → theme(닫힌 값) → 다시 지을 때 앞 종류 → cave 장소는 동굴 → 게임 열쇠(variety)|이름 해시로 역할 후보 중 하나(열쇠가 없으면 salt). */
export function pickDungeonKind(spec: PlaceSpec, keep?: DungeonType): DungeonKind {
  const hinted = token(spec.hints?.type);
  if ((TYPES as readonly string[]).includes(hinted)) return hinted as DungeonType;
  const said = token(spec.theme);
  if ((DUNGEON_KINDS as readonly string[]).includes(said)) return said as DungeonKind;
  if (keep) return keep;
  if (spec.type === "cave") return "cave";
  const pool = KEY_KINDS[dungeonRole(spec)];
  const pick = spec.variety !== undefined ? [...`kind|${spec.variety}|${spec.name}`].reduce((h, c) => (Math.imul(h, 31) + c.charCodeAt(0)) >>> 0, 23) : spec.salt ?? Math.floor(Math.random() * 1_000_000);
  return pool[pick % pool.length]!;
}
/** 장치 — features 의 닫힌 값(카드에 적힌 그대로) → gimmick. */
const GIMMICK_FEATURES: Readonly<Record<string, string>> = { "sand trap": "sandpit", sandpit: "sandpit", "magic circle": "teleporter", teleporter: "teleporter", "ice slide": "iceslide", iceslide: "iceslide", minecart: "minecart", lever: "lever", bridge: "bridge" };

/** 명세 → author_dungeon 인자 + 요청한 적·보스 + 표현 못 하는 요청·경고. */
export function dungeonArgs(spec: PlaceSpec, keepType?: DungeonType): DungeonPlan {
  const args: Record<string, unknown> = {};
  const missing: string[] = [];
  const warnings: string[] = [];
  const kind = pickDungeonKind(spec, keepType);
  const type: DungeonType = KIND_FLAGS[kind]?.type ?? (kind as DungeonType);
  const feats = new Set((spec.features ?? []).map(token));
  args.type = type;
  if (spec.size) args.size = spec.size;
  const floors = Math.max(1, Math.min(5, Math.round(spec.floors ?? 1)));
  // 층 방향·적 없음은 이름 낱말로 읽지 않는다(AUDIT §7): 탑은 위로, 나머지는 아래로 — hints.direction 이 덮는다. 적 없는 던전은 features «empty»(또는 hints.populate:false).
  if (floors > 1) { args.floors = floors; args.direction = type === "tower" ? "up" : "down"; }
  args.populate = !(feats.has("empty") || feats.has("no enemies"));
  if (KIND_FLAGS[kind]?.flag === "flooded" || feats.has("flooded") || feats.has("flooded room")) {
    if (["cave", "volcano", "ice", "forest", "swamp", "otherworld", "labyrinth"].includes(type)) warnings.push(`${type} 은 물에 잠기지 않는다(flooded 는 방 문법 던전만) — 무시했다`);
    else args.flooded = true;
  }
  for (const f of feats) if (GIMMICK_FEATURES[f]) { args.gimmick = GIMMICK_FEATURES[f]; break; }
  // 장치를 말하지 않았으면 요청에 맞는 것으로: 늪·화산 「건너가는」 길 = 다리, 탑 = 마법진(레버 쇠창살은 좁은 탑 통로에 떠 보였다 — 2026-10-23 비교 검수).
  if (args.gimmick === undefined) {
    if (type === "swamp" || type === "volcano") args.gimmick = "bridge";
    else if (type === "tower" || (type === "castle" && args.direction === "up")) args.gimmick = "teleporter";
    else if (type === "pyramid") args.gimmick = "sandpit";
    else if (type === "ice") args.gimmick = "iceslide";
  }
  if (KIND_FLAGS[kind]?.flag === "lair" || feats.has("goblin lair") || feats.has("lair")) {
    if (type === "cave") args.lair = true;
    else warnings.push("고블린 소굴은 동굴 type 에서만 된다 — 무시했다");
  }
  for (const [key, value] of Object.entries(spec.hints ?? {})) {
    // 스키마 칸을 0·빈 값으로 다 채우는 모델(terra)이 있다 — 빈 값은 「안 줬다」로 읽는다. 마을의 hints.layout(자리 객체)이 던전 layout(배치 가족 낱말)으로
    // 넘어가 author_dungeon 인자 검증에 걸렸다(2026-10-30 dd1030 terra 같은 요청 3판 모두 실패).
    if (value === "" || value === 0 || value === null || (typeof value === "object" && !Array.isArray(value))) continue;
    if (value === false && !KNOWN_HINTS.has(key)) continue;
    if (GRAMMAR_HINTS.has(key)) continue;
    if (!KNOWN_HINTS.has(key)) { warnings.push(`알 수 없는 hints.${key} 는 무시했다`); continue; }
    if (key === "variant" || key === "style") continue;
    if (key === "type" && !(TYPES as readonly string[]).includes(String(value))) { warnings.push(`알 수 없는 type ${String(value)} → ${type}`); continue; }
    if (key === "floorShapes" || key === "floorGimmicks") { args[key] = String(value).split(/[,\s·]+/).map((x) => x.trim().toLowerCase()).filter(Boolean); continue; }
    args[key] = value;
  }
  // 적·보스는 features 에서만 읽는다. 이름의 「마왕성」이나 설계의 boss 역할은 적 종을 지정하지 않는다.
  let rest = [...feats].join(" ");
  let boss: [string, string] | undefined;
  for (const [re, id, name] of BOSS_WORDS) if (re.test(rest)) { boss ??= [id, name]; rest = rest.replace(new RegExp(re.source, "g"), " "); }
  const foes: string[] = [];
  for (const [re, id] of FOE_WORDS) if (re.test(rest)) { if (!foes.includes(id)) foes.push(id); rest = rest.replace(new RegExp(re.source, "g"), " "); }
  // 조수가 설계한 층(2026-10-29): 방·길·입구 쪽은 설계 그대로 도구에 넘긴다 — 함수는 조화(겹침·길·도달)만 하고 「고침:」으로 알린다.
  if (spec.dungeonDesign && typeof spec.dungeonDesign === "object") args.design = spec.dungeonDesign;
  if (Array.isArray(spec.floorDesigns) && spec.floorDesigns.length) args.floorDesigns = spec.floorDesigns;
  // 설계 없는 한 층 동굴·숲(청사진 build_places·설계를 안 쓴 make_place): 구성 문법 하나로 설계를 만들어 넘긴다(placeGrammar.ts) —
  // 없으면 늘 «남쪽 입구 + 뭉친 방 셋» 한 꼴로 수렴했다(2026-11-23 map-variety 전 측정).
  let grammar: GrammarPick | undefined;
  const gk = grammarKindOf(spec);
  if (!args.design && !args.floorDesigns && floors === 1 && args.lair !== true && (gk === "cave" || gk === "forest") && (type === "cave" || type === "forest")) {
    grammar = pickGrammar(spec, gk, avoidGrammars(spec));
    args.design = grammarDesign(grammar);
  }
  return { args, type: args.type as DungeonType, foes, boss, missing, warnings, ...(grammar ? { grammar } : {}) };
}

/** 지을 맵 고르기: 이전 기록의 첫 층 → 명세 mapId → 현재 맵이 빈 버들항 맵이면 그 맵 → 새 맵. */
function targetMapId(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): string | undefined {
  if (previous?.result.mapIds[0]) return previous.result.mapIds[0];
  if (spec.mapId) return spec.mapId;
  return blankCurrentMap(run, spec, (cur) => cur.tilesetId === BEODEUL_TILESET);
}

interface FloorRoom { id: string; kind: string; x: number; y: number; w: number; h: number }
const roomsOf = (d: Record<string, unknown> | undefined): FloorRoom[] =>
  (Array.isArray(d?.rooms) ? (d!.rooms as Record<string, unknown>[]) : []).flatMap((r) => (typeof r.id === "string" && Number.isFinite(r.x) ? [{ id: r.id, kind: String(r.kind), x: Number(r.x), y: Number(r.y), w: Number(r.w), h: Number(r.h) }] : []));
const inRoom = (r: FloorRoom, p: Pt): boolean => p.x >= r.x && p.y >= r.y && p.x < r.x + r.w && p.y < r.y + r.h;

/** 출발 칸에서 걸어서 닿는 칸들의 걸음 거리(BFS). 닿지 않는 칸은 -1. */
function walkDistance(project: Project, map: GameMap, start: Pt): Int32Array {
  const dist = new Int32Array(map.width * map.height).fill(-1);
  const reach = terrainReachability(project, map, start);
  const q: Pt[] = [start];
  if (!reach[start.y * map.width + start.x]) return dist;
  dist[start.y * map.width + start.x] = 0;
  for (let i = 0; i < q.length; i++) {
    const c = q[i]!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const x = c.x + dx, y = c.y + dy, k = y * map.width + x;
      if (x < 0 || y < 0 || x >= map.width || y >= map.height || dist[k]! >= 0 || !reach[k]) continue;
      dist[k] = dist[c.y * map.width + c.x]! + 1;
      q.push({ x, y });
    }
  }
  return dist;
}

const isFoe = (id: string): boolean => /_foe\d|_v2foe\d/.test(id);
const isChest = (id: string): boolean => /_chest\d|_v2chest/.test(id);
const isBoss = (id: string): boolean => /_boss$|_guardian$/.test(id);

/**
 * 보스를 크게 그린다(2026-10-23 3·4차 눈가림: 두 쪽 다 «붉은 용»·«숲의 주인»이 1칸 잡몹 크기라 보스로 안 읽혔다).
 * 그림 배율(graphic.scale, 자동 맞춤에 곱함)은 충돌과 따로라, 몸 사각(footprint 3×2, 발밑 한 줄만 막음)을 같이 줘서
 * 큰 몸이 벽을 뚫고 보이거나 플레이어가 몸 위를 걸어 지나가지 않게 한다. 몸 여섯 칸이 모두 걸을 수 있는 바닥이고 다른 이벤트가 없으며
 * 발밑 줄을 막아도 전에 닿던 칸이 모두 닿는 자리여야 한다 — 지금 자리가 안 되면 같은 방(없으면 4칸 안)에서 가장 가까운 자리로 옮긴다.
 */
export function enlargeBoss(run: BuildRun, mapId: string, d: Record<string, unknown> | undefined, eventRe: RegExp, scale: number, warnings: string[], allowMove = true, bossHint?: string): string | undefined {
  const project = run.ctx.project;
  const map = project.maps[mapId];
  const ev = map?.events.find((e) => eventRe.test(e.id));
  if (!map || !ev || !(ev.pages ?? []).some((pg) => pg.graphic?.sprite)) return undefined;
  const w = map.width;
  const front = (d?.entryStair as { front?: Pt } | null | undefined)?.front ?? (d?.entrance as Pt | undefined);
  let start: Pt | undefined = project.startMapId === mapId && project.startPos ? { x: project.startPos.x, y: project.startPos.y } : front ? { x: front.x, y: front.y } : undefined;
  let reach = start ? terrainReachability(project, map, start) : undefined;
  // 장치(다리·레버·마법진)로만 이어지는 보스방은 입구에서 땅으로 안 닿는다 — 그때는 보스 자리가 속한 덩이 안에서 보스에서 가장 먼 칸을 기준으로 잰다.
  if (!reach || !reach[ev.y * w + ev.x]) {
    const local = terrainReachability(project, map, { x: ev.x, y: ev.y });
    let far: Pt | undefined, best = -1;
    for (let k = 0; k < local.length; k++) if (local[k]) { const x = k % w, y = Math.floor(k / w), dd = Math.abs(x - ev.x) + Math.abs(y - ev.y); if (dd > best) { best = dd; far = { x, y }; } }
    start = far; reach = far ? local : undefined;
  }
  const occupied = new Set(map.events.filter((e) => e.id !== ev.id).map((e) => e.y * w + e.x));
  const free = (x: number, y: number) => x >= 0 && y >= 0 && x < w && y < map.height && isPassable(project, map, x, y) && !occupied.has(y * w + x)
    && (map.upperTiles?.[y * w + x] ?? -1) < 0;
  const bossTroopId = JSON.stringify(ev).match(/troop_[a-z0-9_]+/)?.[0];
  const bossTroopName = project.database.troops.find((t) => t.id === bossTroopId)?.name ?? "";
  const genericEventName = /^(?:보스|던전\s*보스|수문장|중간\s*보스|필드\s*적|적|boss|guardian|enemy)$/iu;
  const primaryBossLabel = (bossHint ?? "").trim()
    || (ev.name && !genericEventName.test(ev.name.trim()) ? ev.name.trim() : "")
    || bossTroopName.trim();
  const matchedGiant = matchGiantBossCharset(primaryBossLabel, { bossContext: Boolean(bossHint) });
  const giantMeta = (ev.pages ?? []).map((pg) => findGiantBossCharsetAsset(pg.graphic?.sprite?.id)).find(Boolean) ?? matchedGiant?.asset;
  const bodyW = giantMeta ? giantMeta.footprint.width : 3;
  const bodyH = giantMeta ? giantMeta.footprint.height : 2;
  const stillConnected = (bx: number, by: number, blockRows: number): boolean => {
    if (!reach || !start) return true;
    const blocked = new Set<number>();
    for (let r = 0; r < blockRows; r++) {
      const ry = by - r;
      if (ry < 0 || ry >= map.height) return false;
      for (const dx of [-1, 0, 1]) {
        const rx = bx + dx;
        if (rx < 0 || rx >= w) return false;
        blocked.add(ry * w + rx);
      }
    }
    if (blocked.has(start.y * w + start.x)) return false;
    const seen = new Uint8Array(reach.length);
    const q = [start]; seen[start.y * w + start.x] = 1;
    for (let i = 0; i < q.length; i++) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const x = q[i]!.x + dx, y = q[i]!.y + dy, k = y * w + x;
      if (x < 0 || y < 0 || x >= w || y >= map.height || seen[k] || !reach[k] || blocked.has(k)) continue;
      seen[k] = 1; q.push({ x, y });
    }
    // 보스 앞(발밑 줄 아래 한 칸)이나 막힌 충돌 행 옆에 설 수 있어야 싸움을 건다.
    for (let k = 0; k < reach.length; k++) if (reach[k] && !blocked.has(k) && !seen[k]) return false;
    const canStandFront = by + 1 < map.height && [bx - 1, bx, bx + 1].some((x) => x >= 0 && x < w && seen[(by + 1) * w + x] === 1);
    const canStandSide = Array.from({ length: blockRows }, (_, r) => by - r).some(
      (ry) => ry >= 0 && ((bx - 2 >= 0 && seen[ry * w + bx - 2] === 1) || (bx + 2 < w && seen[ry * w + bx + 2] === 1)),
    );
    return canStandFront || canStandSide;
  };
  const fits = (x: number, y: number, blockRows: number) =>
    [-1, 0, 1].every((dx) => Array.from({ length: bodyH }, (_, r) => free(x + dx, y - r)).every(Boolean)) && stillConnected(x, y, blockRows);
  const room = roomsOf(d).find((r) => inRoom(r, ev));
  const findSpot = (blockRows: number): Pt | undefined => {
    if (fits(ev.x, ev.y, blockRows)) return { x: ev.x, y: ev.y };
    if (!allowMove) return undefined;
    const cands: (Pt & { dd: number })[] = [];
    for (let y = bodyH - 1; y < map.height - 1; y++) for (let x = 1; x < w - 1; x++) {
      const dd = Math.abs(x - ev.x) + Math.abs(y - ev.y);
      if ((room ? inRoom(room, { x, y }) && inRoom(room, { x: x - 1, y: y - (bodyH - 1) }) && inRoom(room, { x: x + 1, y }) : dd <= 4) && fits(x, y, blockRows)) cands.push({ x, y, dd });
    }
    cands.sort((a, b) => a.dd - b.dd);
    for (const c of cands.slice(0, 6)) {
      const moved = run.call("move_event", { mapId, eventId: ev.id, x: c.x, y: c.y });
      const now = run.ctx.project.maps[mapId]?.events.find((e) => e.id === ev.id);
      if (moved.ok && now && now.x === c.x && now.y === c.y) return c;
    }
    return undefined;
  };
  let effPassRows = giantMeta ? giantMeta.passRows : 1;
  let at = findSpot(effPassRows);
  if (!at && giantMeta && effPassRows > 1) {
    effPassRows = 1;
    at = findSpot(1);
  }
  if (!at) {
    if (giantMeta) {
      const curEv = run.ctx.project.maps[mapId]?.events.find((e) => e.id === ev.id);
      (curEv?.pages ?? []).forEach((page, pageIndex) => {
        if (!page.footprint || (page.footprint.width === 1 && page.footprint.height === 1 && (page.passRows ?? 1) === 1)) return;
        run.call("patch_event_page", { mapId, eventId: curEv!.id, pageIndex, set: { footprint: { width: 1, height: 1 }, passRows: 1 } });
      });
    }
    warnings.push(`보스(${ev.name ?? ev.id}): ${bodyW}×${bodyH} 몸이 들어갈 빈 바닥이 없어 1칸 크기 그대로 둔다`);
    return undefined;
  }
  const cur = run.ctx.project.maps[mapId]!.events.find((e) => e.id === ev.id)!;
  (cur.pages ?? []).forEach((page, pageIndex) => {
    if (!page.graphic?.sprite) return;
    const giantBoss = findGiantBossCharsetAsset(page.graphic.sprite.id) ?? matchedGiant?.asset;
    const nextGraphic = findGiantBossCharsetAsset(page.graphic.sprite.id)
      ? { ...page.graphic, scale: 1, scaleMode: "auto" }
      : matchedGiant
        ? giantBossPageGraphic(matchedGiant.characterIndex, page.graphic.direction ?? "down")
        : { ...page.graphic, scale, scaleMode: "auto" };
    const patchSet = giantBoss
      ? { graphic: nextGraphic, footprint: giantBoss.footprint, passRows: effPassRows }
      : { graphic: nextGraphic, footprint: { width: 3, height: 2 }, passRows: 1 };
    const res = run.call("patch_event_page", { mapId, eventId: cur.id, pageIndex, set: patchSet });
    if (!res.ok) warnings.push(`보스 크게 그리기 실패: ${String(res.summary).slice(0, 140)}`);
  });
  return `${cur.name ?? cur.id} ${giantMeta ? 1 : scale}배·몸 ${bodyW}×${bodyH} (${at.x},${at.y})`;
}

/** 층마다 보이는 적 수·가장 깊은 곳 상자를 맞춘다(도구 손잡이가 없는 것만). */
function topUp(run: BuildRun, floors: readonly string[], floorData: readonly Record<string, unknown>[], fieldTroops: readonly string[], wantsFoes: boolean, wantsChest: boolean, tower: boolean, warnings: string[]): void {
  const project = run.ctx.project;
  let addedFoes = 0;
  floors.forEach((floorId, i) => {
    const map = project.maps[floorId];
    if (!map) return;
    const d = floorData[i];
    const front = (d?.entryStair as { front?: Pt } | null | undefined)?.front ?? (d?.entrance as Pt | undefined);
    const start = project.startMapId === floorId && project.startPos ? { x: project.startPos.x, y: project.startPos.y } : front ? { x: front.x, y: front.y } : { x: Math.floor(map.width / 2), y: map.height - 2 };
    const dist = walkDistance(project, map, start);
    const rooms = roomsOf(d);
    const bossRoomId = typeof (d?.anchors as Record<string, unknown> | undefined)?.boss === "string" ? String((d!.anchors as Record<string, unknown>).boss) : undefined;
    const bossRoom = rooms.find((r) => r.id === bossRoomId);
    const last = i === floors.length - 1;
    const near = (p: Pt, r: number) => map.events.some((e) => Math.abs(e.x - p.x) + Math.abs(e.y - p.y) <= r);
    const groundCover = standGroundCoverTile(project.tilesets[map.tilesetId]);
    const cells: (Pt & { d: number; clean: boolean })[] = [];
    for (let y = 1; y < map.height - 1; y++) for (let x = 1; x < map.width - 1; x++) {
      const dd = dist[y * map.width + x]!;
      if (dd < 0 || !isPassable(project, map, x, y)) continue;
      // 머리 위 층(수관·처마)에 덮인 칸은 뺀다 — 숲 큰 나무 수관 위에 상자가 그려졌다.
      const k = y * map.width + x;
      if ((map.upperTiles?.[k] ?? -1) >= 0 || (map.upperOverlayTiles?.[k] ?? -1) >= 0) continue;
      // 1칸 통로 막지 않게: 네 이웃 중 셋 이상 걸을 수 있는 칸만(방 안).
      const open = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => dist[(y + dy!) * map.width + x + dx!]! >= 0).length;
      if (open < 3) continue;
      // 바닥 덧칠(수관 가장자리·잎 그늘 등)이 없는 칸을 먼저 쓴다 — 큰 나무 수관 끝에 상자가 겹쳐 보였다.
      // 숲 바닥·풀밭 얼룩(게임 겉모습의 2층 덧그림)은 바닥의 한 부분이다 — 덧칠로 치면 겉모습을 고른 게임만 적·상자 자리가 달라진다.
      const over = map.lowerOverlayTiles?.[k] ?? -1;
      cells.push({ x, y, d: dd, clean: over < 0 || groundCover(over) });
    }
    // 보이는 적: 탑 층 2마리, 그 밖 3마리 이상(보스방 밖, 입구에서 6걸음 넘게, 서로 떨어지게).
    if (wantsFoes && fieldTroops.length) {
      const target = tower ? 2 : 3;
      let have = map.events.filter((e) => isFoe(e.id)).length;
      const picks: Pt[] = map.events.filter((e) => isFoe(e.id) || isBoss(e.id)).map((e) => ({ x: e.x, y: e.y }));
      let k = 0;
      while (have < target) {
        const all = cells.filter((c) => c.d >= 6 && !(bossRoom && inRoom(bossRoom, c)) && !near(c, 2));
        const pool = all.some((c) => c.clean) ? all.filter((c) => c.clean) : all;
        if (!pool.length) break;
        const anchors = [start, ...picks];
        const score = (c: Pt) => Math.min(...anchors.map((p) => Math.abs(p.x - c.x) + Math.abs(p.y - c.y)));
        const best = pool.reduce((a, b) => (score(b) > score(a) ? b : a));
        if (score(best) < 4) break;
        const troopId = fieldTroops[(have + i) % fieldTroops.length];
        const r = run.call("place_field_enemy", { mapId: floorId, x: best.x, y: best.y, troopId, behavior: "patrol", patrol: { length: 2, axis: k % 2 ? "vertical" : "horizontal" }, id: `ev_${floorId}_v2foe${++k}` });
        const r2 = r.ok ? r : run.call("place_field_enemy", { mapId: floorId, x: best.x, y: best.y, troopId, behavior: "stationary", id: `ev_${floorId}_v2foe${k}` });
        cells.splice(cells.indexOf(best), 1);
        if (r2.ok) { have++; addedFoes++; picks.push(best); }
      }
    }
    // 가장 깊은 곳 상자: 마지막 층(한 층이면 그 층)에서 입구에서 가장 먼 쪽(보스방이 있으면 보스 뒤 그 방 안 가장 먼 칸).
    if (wantsChest && last) {
      const maxD = Math.max(0, ...cells.map((c) => c.d));
      const deepZone = (c: Pt & { d: number }) => (bossRoom ? inRoom(bossRoom, c) && c.d >= maxD * 0.6 : c.d >= maxD * 0.8);
      const chests = map.events.filter((e) => isChest(e.id));
      const deepChest = chests.some((e) => { const dd = dist[e.y * map.width + e.x]!; return dd >= maxD * (bossRoom ? 0.6 : 0.8) && (!bossRoom || inRoom(bossRoom, e)); });
      if (!deepChest) {
        const zone = [...cells].filter((c) => deepZone(c) && !near(c, 1));
        // 벽을 등진 상자 자리(조립기 chestSpots: 물에서 떨어진 칸)가 먼저 — 트인 바닥 한가운데·물길 옆 상자는 떠 있어 보였다(2026-10-29 야외 VQA).
        const backedSet = new Set(((d?.rooms ?? []) as { chestSpots?: Pt[] }[]).flatMap((r) => r.chestSpots ?? []).map((c) => c.y * map.width + c.x));
        const rank = (c: Pt) => (backedSet.has(c.y * map.width + c.x) ? 0 : 1);
        const pool = zone.some((c) => c.clean) ? zone.filter((c) => c.clean) : zone;
        const spot = pool.sort((a, b) => rank(a) - rank(b) || b.d - a.d)[0];
        if (spot) {
          // 같은 그림 상자 셋부터는 「임시 표식」 린트 — 둘이면 얕은 상자 하나를 깊은 곳으로 옮긴다.
          if (chests.length >= 2) {
            const shallow = [...chests].sort((a, b) => dist[a.y * map.width + a.x]! - dist[b.y * map.width + b.x]!)[0]!;
            run.call("remove_event", { mapId: floorId, eventId: shallow.id });
          }
          const r = run.call("place_chest", { mapId: floorId, x: spot.x, y: spot.y, id: `ev_${floorId}_v2chest`, name: "깊은 곳의 보물상자", contents: { gold: 500 } });
          if (r.ok) warnings.push(`${map.name}: 맨 안쪽(${spot.x},${spot.y})에 보물상자를 두었다`);
        }
      }
    }
  });
  if (addedFoes) warnings.push(`보이는 적이 적은 층에 ${addedFoes}마리를 입구에서 먼 방에 더 세웠다`);
}

const SEED_TRIALS = 4;

/** 배치 점수(높을수록 요청에 맞다): 건너는 다리·요청 장치·보이는 적·상자·맨바닥 넓이. */
function layoutScore(data: Record<string, unknown>, type: DungeonType, args: Record<string, unknown>): number {
  const floors = (Array.isArray(data.floorData) ? data.floorData : [data]) as Record<string, unknown>[];
  let score = 0;
  for (const d of floors) {
    const liquid = (d.liquid ?? {}) as { kind?: string; cells?: number; bridges?: number };
    if (type === "swamp" || type === "volcano") score += 4 * Math.min(3, liquid.bridges ?? 0) + Math.min(3, (liquid.cells ?? 0) / 60);
    const placed = (d.placed ?? {}) as { enemies?: number; chests?: number };
    score += Math.min(4, placed.enemies ?? 0) + Math.min(2, placed.chests ?? 0);
    score -= (Number(d.width) * Number(d.height)) / 900; // 같은 방 수면 작은 판이 덜 휑하다
  }
  if (args.gimmick && data.gimmick === args.gimmick) score += 4;
  return score;
}

function build(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const plan = dungeonArgs(spec, (previous?.result.state as DungeonState | undefined)?.args?.type as DungeonType | undefined);
  const { args, type, missing, warnings } = plan;
  const prev = previous?.result.state as DungeonState | undefined;
  const mapId = targetMapId(run, spec, previous);
  // 다시 짓기 전에: 던전 밖 맵(숲·마을)에서 이 던전 층으로 들어오는 이동을 조수가 따로 이었으면, 층을 다시 지으면 크기가 바뀌어
  // 그 이동 좌표가 맵 밖이 되고 커밋이 거부된다(2026-10-25 조수 단독 게임 G5: 「transfer 목적지가 맵 경계 밖 (29,50)」).
  // 다시 짓기 전에: 던전 밖 맵(숲·마을)에서 이 던전 층으로 들어오는 문이 이미 이어져 있으면, 층을 다시 지을 때 크기가 바뀌어
  // 그 이동 좌표가 맵 밖이 되고 커밋이 거부된다(2026-10-25 G5). 1층으로 들어오는 바깥 문이 한 맵에서 하나면 그 문을 지우고
  // 같은 칸에 다시 잇는다(author_dungeon entrance) — 짓기가 문을 잇고 나면 던전을 못 고치던 것(G26)을 푼다. 더 깊은 층으로 들어오는 문은 그대로 거절.
  let relink: { readonly fromMapId: string; readonly x: number; readonly y: number; readonly eventIds: readonly string[] } | undefined;
  // 남겨 두고 다시 가리킬 바깥 문(다시 잇는 문 빼고) — 「맵 id:이벤트 id」.
  let incomingKeep = new Set<string>();
  if (previous) {
    const floorList = [...(prev?.floors ?? previous.result.mapIds)];
    const floors = new Set<string>(floorList);
    const linked: { mapId: string; mapName: string; event: { id: string; name?: string; x: number; y: number }; floor: string }[] = [];
    for (const m of Object.values(run.ctx.project.maps)) {
      if (floors.has(m.id)) continue;
      for (const ev of m.events) {
        const text = JSON.stringify(ev.pages ?? []);
        for (const hit of text.matchAll(/\{[^{}]*"kind":"transfer"[^{}]*\}/gu)) {
          const to = /"mapId":"([^"]+)"/u.exec(hit[0])?.[1] ?? "";
          if (floors.has(to)) { linked.push({ mapId: m.id, mapName: m.name, event: ev, floor: to }); break; }
        }
      }
    }
    // 1층으로 들어오는 바깥 문 하나(맵 하나)는 지우고 다시 지은 입구에 그 칸 그대로 다시 잇는다(relink). 나머지 문(다른 맵·아래층으로 들어오는 문)은
    // 거절하지 않고 남겨 두었다가 다시 지은 층의 가장 가까운 걸어 닿는 칸으로 다시 가리킨다(dungeonRebuildCarry — 2026-10-30 omo-loop-1030b boss-room:
    // 마을·지하 던전 두 곳에서 들어오는 보스 방을 «여러 맵에서 이어져 있다»로 세 판 모두 못 고쳤다).
    const head = linked.find((l) => l.floor === floorList[0]);
    if (head) {
      const gate = head.event;
      relink = { fromMapId: head.mapId, x: gate.x, y: gate.y, eventIds: linked.filter((l) => l.mapId === head.mapId && l.floor === floorList[0]).map((l) => l.event.id) };
      warnings.push(`바깥 ${head.mapName}(${gate.x},${gate.y})의 던전 문을 다시 지은 입구와 다시 이었다`);
    }
    const others = linked.filter((l) => !relink?.eventIds.includes(l.event.id));
    incomingKeep = new Set(others.map((l) => `${l.mapId}:${l.event.id}`));
    if (others.length) warnings.push(`다른 곳에서 들어오는 문 ${others.length}개(${others.slice(0, 3).map((l) => `${l.mapName}의 ${l.event.name ?? l.event.id}`).join(", ")})는 그대로 두고 다시 지은 층의 가까운 칸으로 다시 가리켰다`);
  }
  // 다시 짓기 전 층 사본 — 짓기 도구 밖에서 붙은 이벤트(사람·컷신·상자…)를 다시 지은 층으로 옮겨 싣는다(rebuild:true 는 층 이벤트를 비운다).
  const oldFloorMaps: GameMap[] = previous ? [...((previous.result.state as DungeonState | undefined)?.floors ?? previous.result.mapIds)].map((id) => run.ctx.project.maps[id]).filter((m): m is GameMap => !!m).map((m) => structuredClone(m)) : [];
  /** 사본에서 바깥 문과 이 던전 층을 가리키는 월드 그래프 연결을 지운다 — 다시 지은 던전에 새로 잇는다(옛 착지 좌표가 새 맵 밖·벽이 된다). */
  const oldFloors = new Set<string>(previous ? [...(prev?.floors ?? previous.result.mapIds)] : []);
  const dropOldGate = (trial: BuildRun) => {
    if (!previous) return;
    if (relink) { const m = trial.ctx.project.maps[relink.fromMapId]; if (m) m.events = m.events.filter((e) => !relink!.eventIds.includes(e.id)); }
    const graph = (trial.ctx.project as unknown as { worldGraph?: { edges?: { from?: { mapId?: string }; to?: { mapId?: string } }[] } }).worldGraph;
    if (graph?.edges) graph.edges = graph.edges.filter((e) => !oldFloors.has(String(e.to?.mapId)) && !oldFloors.has(String(e.from?.mapId)));
  };
  const variant = num(spec.hints?.variant);
  // 다른 배치(variant): 앞 씨앗이 없으면(도구가 맵 id 로 정함) 이름에서 씨앗을 만들어 variant 만큼 민다 — 안 그러면 세 번 고쳐도 같은 모양이었다(2026-10-23 v2 실조수).
  if (args.seed === undefined && (prev || variant)) {
    const base0 = prev?.seed ?? [...spec.name].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 11) % 90000;
    args.seed = base0 + (variant ?? 0) * 7919;
  }
  const base: Record<string, unknown> = { name: spec.name, ...args };
  let grammar = plan.grammar;
  let varietyNote = "";
  // 바깥 문 자리를 make_place·make_game 이 정해 주면(세계 방향 가장자리 길 칸) 짓기가 그 칸과 바로 잇는다 — 기본 출구(시작점 곁 갱구 자리)를 쓰지 않는다.
  if (spec.gate && run.ctx.project.maps[spec.gate.fromMapId]) base.entrance = { fromMapId: spec.gate.fromMapId, x: spec.gate.x, y: spec.gate.y };
  // 다시 짓기: 옛 바깥 문 칸에 짓기가 바로 잇는다(entrance) — 기본 출구 + 나중 create_transfer_pair 로 문이 둘 생기던 것.
  else if (relink) base.entrance = { fromMapId: relink.fromMapId, x: relink.x, y: relink.y };
  const gateAt = base.entrance as { x: number; y: number } | undefined;
  const firstCall = run.calls.length;
  // 요청 확인은 명세 칸만 본다(이름 낱말 아님): features 의 장치·적·보스와 계획(plan.foes·plan.boss).
  const feats = new Set((spec.features ?? []).map(token));
  const wantsFoes = args.populate !== false;
  const wantsChest = args.populate !== false;
  let usedTroops: Record<string, unknown> | undefined;
  const exec = (target: BuildRun, extra: Record<string, unknown> = {}, notes: string[] = warnings) => {
    const callArgs: Record<string, unknown> = { ...base, ...extra };
    const troops = wantsFoes ? planTroops(target, plan, callArgs, notes) : undefined;
    if (troops) callArgs.troops = troops;
    usedTroops = troops;
    return target.call("author_dungeon", callArgs);
  };
  // 씨앗 고르기: 같은 명세를 사본 위에서 씨앗 몇 개로 지어 보고 요청에 가장 맞는 배치를 쓴다(늪·화산은 건너는 다리, 요청한 장치가 실제로 놓였나,
  // 보이는 적·상자 수, 너무 넓은 맨바닥). 마을 빌더가 집 수를 고르는 것과 같은 방식이다. 씨앗을 명시하면 건너뛴다.
  if (spec.hints?.seed === undefined) {
    // 새로 지을 때는 이름 해시에 무작위를 더한다 — 이름만 쓰면 같은 요청이 늘 같은 던전이었다(2026-10-23 사용자 「던전 만들어 줘가 늘 비슷하다」).
    // 고치기(prev·variant)는 앞 씨앗에서 밀어 재현된다.
    const nameHash = [...spec.name].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 11);
    // 씨앗은 요청·게임 열쇠(variety)와 이름에서 — 모델이 준 seed 는 make_place 가 버린다(2026-10-29 terra 가 seed 0·1·2 만 보내 동굴 8장이 세 무리로 같았다).
    const keyHash = spec.variety ? [...`${spec.variety}|${spec.name}`].reduce((h, c) => (Math.imul(h, 31) + c.charCodeAt(0)) >>> 0, 17) : undefined;
    const seed0 = num(args.seed) ?? (keyHash !== undefined ? keyHash % 90000 : (nameHash + (spec.salt ?? Math.floor(Math.random() * 90000))) % 90000);
    let best = undefined as { seed: number; score: number; gimmick?: unknown; twin?: Twin } | undefined;
    const requestedLever = feats.has("lever") || spec.hints?.gimmick === "lever" || spec.hints?.puzzle === "lever";
    // 생성물끼리 유사도 관문(structureSimilarity.ts): 시험판 맵이 이 게임에 이미 있는 맵과 구조가 VARIETY_GATE 이상 같으면 그 씨앗은 뒤로 미루고,
    // 모든 씨앗이 걸리면 코드가 고른 문법을 다른 문법으로 한 번 바꿔 다시 지어 본다(모델이 준 설계·문법은 바꾸지 않는다).
    const before = new Set(Object.keys(run.ctx.project.maps));
    const own = new Set<string>(previous ? [...(prev?.floors ?? previous.result.mapIds)] : []);
    const trySeeds = () => {
      best = undefined;
      for (let i = 0; i < (Number(args.floors) > 1 ? SEED_TRIALS - 1 : SEED_TRIALS); i++) {
        const seed = seed0 + i * 104729;
        const trial = createBuildRun({ ...run.ctx, project: cloneProjectSharingSharedDictionaries(run.ctx.project) });
        if (previous) {
          for (const id of [...(prev?.floors ?? previous.result.mapIds)].slice(1).reverse()) if (trial.ctx.project.maps[id]) trial.call("remove_map", { mapId: id });
          dropOldGate(trial);
        }
        const r = exec(trial, { seed, ...(mapId ? { mapId } : {}), ...(previous && mapId ? { rebuild: true } : {}) }, []);
        const built = r.ok ? trial.ctx.project.maps[mapId ?? Object.keys(trial.ctx.project.maps).find((id) => !before.has(id)) ?? ""] : undefined;
        const twin = built ? closestTwin(trial.ctx.project, built, (id) => before.has(id) && !own.has(id) && id !== built.id) : undefined;
        const gated = twin !== undefined && twin.similarity >= VARIETY_GATE;
        const score = r.ok ? layoutScore(r.data as Record<string, unknown>, type, args) - (gated ? 1000 : 0) : -Infinity;
        if (!best || score > best.score) best = { seed, score, gimmick: (r.data as Record<string, unknown> | undefined)?.gimmick, ...(twin ? { twin } : {}) };
      }
    };
    trySeeds();
    const stuck = () => !!best && best.twin !== undefined && best.twin.similarity >= VARIETY_GATE;
    // 다른 문법은 두 번까지, 해 본 문법은 모두 피한다(하나만 피하면 셋째 호수 동굴이 둘째와 같은 corridor 로 돌아가 91% 같았다).
    const tried: string[] = [];
    for (let k = 0; k < 2 && stuck() && grammar && grammar.why !== "plan" && grammar.kind !== "village"; k++) {
      const was = grammar.grammar, twinName = run.ctx.project.maps[best!.twin?.mapId ?? ""]?.name ?? "?";
      tried.push(was);
      grammar = pickGrammar(spec, grammar.kind, [...avoidGrammars(spec), ...tried]);
      if (tried.includes(grammar.grammar)) break;
      args.design = base.design = grammarDesign(grammar);
      trySeeds();
      varietyNote = `구조가 «${twinName}» 와 너무 같아 문법을 ${tried.join(" → ")} → ${grammar.grammar} 로 바꿔 지었다`;
    }
    if (stuck()) varietyNote = `구조가 «${run.ctx.project.maps[best!.twin!.mapId]?.name ?? "?"}» 와 ${Math.round(best!.twin!.similarity * 100)}% 같다(다른 문법·씨앗도 모두 걸렸다)`;
    if (best && Number.isFinite(best.score)) args.seed = base.seed = best.seed;
    // 레버 쇠창살은 요청했을 때만: 장치 자리가 없어 도구가 레버로 바꾸면 좁은 탑·동굴 통로를 쇠창살이 막아 「통로에 뜬 쇠창살」로 읽혔다(2026-10-23 비교 검수).
    if (best && best.gimmick === "lever" && !requestedLever) args.gimmick = base.gimmick = "none";
  }
  // 고치기: 첫 층은 author_dungeon rebuild:true 로 그 자리에서(시작 맵은 지울 수 없다), 나머지 층은 지우고 다시 만든다.
  let result: ReturnType<BuildRun["call"]>;
  let into: BuildRun = run;
  if (previous) {
    // 다시 짓기는 사본 위에서 통째로 — 위층을 지운 뒤 짓기가 무결성 검사로 거부되면 위층만 사라진 반쪽 탑이 남았다(2026-10-23 v2 실조수).
    const trial = createBuildRun({ ...run.ctx, project: cloneProjectSharingSharedDictionaries(run.ctx.project) });
    const old = prev?.floors ?? previous.result.mapIds;
    for (const id of [...old].slice(1).reverse()) if (trial.ctx.project.maps[id]) trial.call("remove_map", { mapId: id });
    dropOldGate(trial);
    if (mapId) { base.mapId = mapId; base.rebuild = true; }
    result = exec(trial);
    if (!result.ok && base.entrance) { warnings.push(`바깥 문 자리 (${gateAt!.x},${gateAt!.y}) 와 잇지 못해 기본 출구로 지었다`); delete base.entrance; result = exec(trial); }
    // 지운 바깥 문을 다시 지은 1층 입구와 다시 잇는다 — 짓기(make_game)가 처음 이은 방식(create_transfer_pair, 던전 쪽은 입구 칸) 그대로.
    // 바깥 문 자리(entrance)를 짓기에 넘겼으면 짓기가 이미 이었다 — 또 이으면 문이 둘이 된다(2026-10-30 dd1030 opus 마을+동굴: (19,0)·(30,19)).
    if (result.ok && relink && !base.entrance) {
      const d = (result.data ?? {}) as { floors?: string[]; entrance?: { x: number; y: number } };
      const first = d.floors?.[0];
      const fm = first ? trial.ctx.project.maps[first] : undefined;
      if (fm && d.entrance) {
        fm.events = fm.events.filter((e) => e.id !== `ev_${fm.id}_exit_placeholder`);
        const pair = trial.call("create_transfer_pair", { a: { mapId: relink.fromMapId, x: relink.x, y: relink.y }, b: { mapId: first, x: d.entrance.x, y: d.entrance.y } });
        if (!pair.ok) result = { ...result, ok: false, summary: `다시 지은 던전을 바깥 문과 다시 잇지 못했다: ${pair.summary}` };
      } else result = { ...result, ok: false, summary: "다시 지은 던전의 입구 칸을 몰라 바깥 문과 다시 잇지 못했다" };
    }
    if (result.ok) {
      const d = (result.data ?? {}) as { floors?: unknown[] };
      const newFloors = Array.isArray(d.floors) ? d.floors.filter((f): f is string => typeof f === "string") : [];
      if (newFloors.length) {
        const oldToNew = new Map(oldFloorMaps.map((m, k) => [m.id, newFloors[Math.min(k, newFloors.length - 1)]!] as const));
        const moved = retargetIncoming(trial.ctx.project, oldToNew, incomingKeep);
        if (moved) warnings.push(`다른 맵에서 이 던전으로 들어오던 이동 ${moved}개를 다시 지은 층의 가까운 걸어 닿는 칸으로 다시 가리켰다`);
        warnings.push(...carryFloorEvents(trial.ctx.project, oldFloorMaps, newFloors, new Set(relink ? [relink.fromMapId] : [])));
      }
      into = trial;
    }
    else run.calls.push(...trial.calls);
  } else {
    if (mapId) base.mapId = mapId;
    result = exec(run);
    if (!result.ok && base.entrance) { warnings.push(`바깥 문 자리 (${gateAt!.x},${gateAt!.y}) 와 잇지 못해 기본 출구로 지었다`); delete base.entrance; result = exec(run); }
  }
  const data = (result.data ?? {}) as Record<string, unknown>;
  const floors = Array.isArray(data.floors) ? (data.floors as unknown[]).filter((f): f is string => typeof f === "string") : [];
  if (!result.ok || floors.length === 0) {
    const refused = (result.issues ?? []).some((i) => i.code === "type-unsupported-by-tileset");
    if (refused) missing.push(`${type} 던전 그림이 이 칩셋에 없다 — 가장 가까운 대체: cave 동굴(type 을 cave 로 바꿔 다시 요청)`);
    return { ok: false, mapIds: [], summary: `던전 짓기 실패: ${result.summary}`, warnings: [...warnings, ...(result.issues ?? []).map((i) => i.message)], missingArt: missing, calls: run.calls.slice(firstCall), state: prev };
  }
  // 쓰기 도구의 경고(「고침:」 줄 포함)는 diff.warnings 로 온다 — result.warnings 만 읽어 설계 조화 보고가 조수에게 가지 않았다(2026-10-30).
  warnings.push(...(result.warnings ?? []), ...((result as { diff?: { warnings?: string[] } }).diff?.warnings ?? []).filter((w) => !(result.warnings ?? []).includes(w)));
  // 도구가 손잡이로 못 하는 것: 층마다 보이는 적 수, 맨 안쪽 상자. 잡몹 그룹은 실제로 놓인 적에서 읽는다.
  const floorData = (Array.isArray(data.floorData) ? data.floorData : [data]) as Record<string, unknown>[];
  const project = into.ctx.project;
  const placedTroops = floors.flatMap((id) => (project.maps[id]?.events ?? []).filter((e) => isFoe(e.id)).flatMap((e) => JSON.stringify(e).match(/troop_[a-z0-9_]+/g)?.slice(0, 1) ?? []));
  const givenField = ((usedTroops as { field?: string[] } | undefined)?.field ?? []);
  const fieldTroops = [...new Set([...givenField, ...placedTroops])];
  if (!fieldTroops.length && plan.foes.length > 0) warnings.push("요청한 적 그룹을 찾지 못했다");
  topUp(into, floors, floorData, fieldTroops, wantsFoes, wantsChest, type === "tower" || (args.direction === "up" && floors.length > 1), warnings);
  if (into !== run) { run.calls.push(...into.calls); run.ctx.project = into.ctx.project; }
  // 보스만 크게(2.5배). 중간 수문장은 파티와 같은 크기로 둔다 — 2배로 키운 24px 칩은 도트가 뭉툭해져
  // 16px 파티 옆에서 확대한 그림으로 읽혔다(2026-10-25 심사 J23 jrpg-herb 동굴 수문장).
  {
    const lastIdx = floors.length - 1;
    const big = enlargeBoss(run, floors[lastIdx]!, floorData[lastIdx], /_boss$/, 2.5, warnings, true, plan.boss?.[1]);
    if (big) warnings.push(`보스를 크게: ${big}`);
  }
  // 보스 그림 확인: 보스가 잡몹·수문장과 같은 그림이면 보고한다.
  const last = floors[floors.length - 1]!;
  const bossEv = run.ctx.project.maps[last]?.events.find((e) => /_boss$/.test(e.id));
  if (bossEv) {
    const bossTroop = JSON.stringify(bossEv).match(/troop_[a-z0-9_]+/)?.[0];
    const others = floors.flatMap((id) => (run.ctx.project.maps[id]?.events ?? []).filter((e) => isFoe(e.id) || /_guardian$/.test(e.id))).map((e) => art(run.ctx.project, JSON.stringify(e).match(/troop_[a-z0-9_]+/)?.[0]));
    if (others.includes(art(run.ctx.project, bossTroop))) warnings.push("보스 그림이 잡몹·수문장 그림과 같다");
  } else if (plan.boss || feats.has("boss")) warnings.push("보스를 놓지 못했다");
  // 적을 둔 던전인데 이 게임에 회복할 길이 하나도 없으면 시작 맵에 회복의 샘·시작 회복약(2026-10-29 vm1 flash jrpg 「전투 못 이김」).
  let healNote = "";
  try { const heal = ensureHealingAccess(run); if (heal.length) healNote = ` · 회복 길을 넣었다: ${heal.join(", ")}`; } catch { /* 회복 넣기 실패는 던전을 깨지 않는다 */ }
  try { const rest = ensureBossRest(run); if (rest.length) healNote += ` · ${rest.join(", ")}`; } catch { /* 쉼터 넣기 실패는 던전을 깨지 않는다 */ }
  const calls: BuilderCall[] = run.calls.slice(firstCall);
  const first = floors[0]!;
  const ent = data.entrance as { x?: number; y?: number } | undefined;
  const start = run.ctx.project.startPos;
  const entrance = run.ctx.project.startMapId === first && start
    ? { mapId: first, x: start.x, y: start.y }
    : { mapId: first, x: ent?.x ?? Math.floor((num(data.width) ?? 40) / 2), y: ent?.y ?? Math.floor((num(data.height) ?? 30) / 2) };
  const seed = num(data.seed) ?? num(args.seed);
  const state: DungeonState = { args, seed, variant, floors };
  const summary = `${spec.name}: ${type} ${floors.length}층${args.direction === "up" ? "(위로)" : ""}${args.flooded ? " · 물에 잠김" : ""}${args.lair ? " · 고블린 소굴" : ""}${data.gimmick ? ` · 장치 ${String(data.gimmick)}` : ""}${grammar ? ` · 문법 ${grammar.grammar}(${grammar.why})` : ""}${varietyNote ? ` · ${varietyNote}` : ""} (${num(data.width)}×${num(data.height)})${healNote}`;
  return { ok: true, mapIds: floors, entrance, summary, warnings, missingArt: missing, calls, state };
}

export const DUNGEON_BUILDER: PlaceBuilder = {
  id: "dungeon",
  accepts: (spec) => spec.type === "dungeon" || spec.type === "cave",
  build,
};
