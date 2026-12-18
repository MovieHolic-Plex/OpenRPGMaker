/**
 * 『폴른 스타』 제2막 「빌린 불」 — 여는 비트(기획 docs/fallen-star/act2-plan.md B1~B6).
 *
 * 모두 조수 도구(exec = runTool)로 짓는다. 이 파일은 도구를 부를 순서·좌표·대사만 가진다 — 새 기능은 도구 쪽에 있다.
 *   - 다리: 제1막 엔딩(end_fs_act1)은 그대로 기록되고, 마지막 화면 버튼이 「제2막으로」가 되어 B1 감방으로 옮긴다
 *     (define_ending continueTo — 막 끝 엔딩이 타이틀 대신 다음 막으로 잇는 일반 기능, 2026-10-26).
 *   - B1 감방의 납작빵: 초소 지하 감방(build_hand_interior_room) → 리노의 빵 → 열쇠 → 쇠살문 → 막사 잠입(author_map_puzzle stealth_guard_patrol)
 *     → 사다리로 광장(통금의 밤 판 fs2_hub_night, duplicate_map).
 *
 * 좌표는 지어진 맵 기준. 감방 평면은 CELL_ROOM 한 곳에서만 고친다.
 */
import { charsetFrameIndex, decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import type { Command, Condition, EnemyRecord, EventPage, GameEvent, GameMap, Project } from "@/project/types";
import { FS_NAMES } from "../fallenStarStory";
import { FS_SILVER_SPOON } from "./townLife";
import { FS_KEEPER_SEAL } from "./battleItems";
import { FS_ACT2_JOIN_LEVEL } from "./mobBalance";
import { canMove, isPassable } from "@/project/collision";
import { paintWoodlandOnto } from "./woodland";
import { layerTileAt, setLayerTileAt } from "@/project/mapLayers";
import { mulberry32 } from "@/util/rng";
import { BEODEUL_PLAIN_GRASS } from "@/editor/tools/wildRouteBeodeul";
import { assertTownAnchors } from "./frozenTowns";
import { buildFallenAct2OpeningAnimatic } from "./act2OpeningAnimatic";
import { applyFallenAct2Tower } from "./act2Tower";
import { WELL as WELL_PLAN, WELL_SHAFT_BRIDGES, WELL_SHAFT_LAYOUT, WELL_SHAFT_LIGHTS, WELL_SHAFT_TILESET } from "./wellShaftRooms";
import { applyFallenWellBeast, wellBeastHanelLine } from "./wellBeast";
import { applySnowLandmarks } from "./snowLandmarks";
import { buildFrostford, FS2_FROST, FS2_FROST_ID, FS2_RELEASE_STOP, SW_FROST_ARRIVE, SW_ICE_DONE, SW_STOP_B9, SW_VALEN_MET } from "./frostford";
import { DAWNWELL_ASH_COLS, DAWNWELL_ASH_LOWER, DAWNWELL_ASH_PASS, DAWNWELL_ASH_PNG, DAWNWELL_ASH_SIZE, DAWNWELL_ASH_UPPER } from "./dawnwellAshSheet";
import act2TitleCard from "./backdrops/act2-title.json" with { type: "json" };
import { primeWavePlaces, ASH_SPOTS, COURT_SPOTS, DAWN_SPOTS, ICE_SPOTS, FS2_ICE_LAKE_ID, WAVE_ASH_PLAIN, WAVE_ICE_AGE_FIELD, WAVE_MOUNTAIN_FORTRESS, WAVE_RUINED_VILLAGE } from "./act2Places";

/** 도구 실행 — 결과 data 를 돌려준다(author_forest_route 처럼 만든 맵 id 가 결과에만 있는 도구). */
type Exec = (project: Project, name: string, args: Record<string, unknown>) => unknown;
type Cell = { x: number; y: number };
type Dir = "up" | "down" | "left" | "right";
type Rec = Record<string, unknown>;

const KAEL = FS_NAMES.hero;
const ELENA = FS_NAMES.mage;
const RINO = "리노";
const IRIS = FS_NAMES.android;
const VALEN = FS_NAMES.inquisitor;

// ── id ─────────────────────────────────────────────────────────────────
export const FS2_CELL_ID = "fs2_cell";
export const FS2_BARRACKS_ID = "fs2_barracks";
export const FS2_HUB_NIGHT_ID = "fs2_hub_night";
export const FS2_BREAD_ITEM = "item_fs2_heavy_bread";
export const FS2_CELL_KEY_ITEM = "item_fs2_cell_key";
export const FS2_GEAR_ITEM = "item_fs2_confiscated";
const SW_ACT2 = "sw_fs2_act2_started";
const SW_BREAD = "sw_fs2_bread_given";
const SW_KEY = "sw_fs2_cell_key_found";
const SW_CELL_OPEN = "sw_fs2_cell_open";
const SW_BARRACKS = "sw_fs2_barracks_cleared";
const SW_OUT = "sw_fs2_out_of_cells";
const SW_MEDS = "sw_fs2_gear_meds";

// ── 감방 평면(21×11) ─────────────────────────────────────────────────────
// 서쪽 = 감방(x1..12, y1..5, 남쪽 y6 쇠창살 줄, 가운데 x7 쇠살문) · 그 아래 복도(y7..9) · 동쪽 = 간수실(x14..19)과 막사로 오르는 돌 계단.
// 칸막이 벽(x13)의 앞면이 y7·y8 까지 내려와 복도와 간수실은 맨 아랫줄 y9 로만 이어진다.
const CELL_PLAN = [
  "#####################",
  "#............#......#",
  "#............#......#",
  "#............#......#",
  "#............#......#",
  "#............#......#",
  "#............#......#",
  "#...................#",
  "#...................#",
  "#...................#",
  "#####################",
];
const CELL = {
  gate: { x: 7, y: 6 } as Cell,
  start: { x: 6, y: 4 } as Cell,
  rino: { x: 9, y: 8 } as Cell,
  /** 리노가 들어와 서는 자리(쇠살문 앞 복도). */
  rinoStop: { x: 7, y: 7 } as Cell,
  stairs: [{ x: 15, y: 3 }, { x: 16, y: 3 }, { x: 17, y: 3 }] as Cell[],
  /** 막사에서 내려오면 서는 칸. */
  arrive: { x: 16, y: 4 } as Cell,
};
const CELL_ROOM = {
  plan: CELL_PLAN,
  floor: "wetstone", // 「dungeon」 바닥은 벽과 같은 벽돌이라 바닥·벽·짚 침대가 한 면으로 읽혔다(첫 플레이 2026-11-01)
  wall: "dungeonw",
  ceiling: "dark",
  objects: [
    { id: "straw bed", x: 2, y: 3 },
    { id: "straw bed", x: 10, y: 3 },
    { id: "slop bucket", x: 12, y: 3 },
    { id: "shackles", x: 5, y: 1 },
    { id: "shackles", x: 8, y: 1 },
    { id: "drip puddle", x: 4, y: 5 },
    // 감방이 한 면으로 읽혔다(B1 검수 2026-11-04: 「감방이 단조롭다」) — 구석마다 다른 것을 둔다:
    // 흩어진 짚·거미줄·금 간 벽·녹은 촛농(감방), 물동이·돌 걸상(복도), 열쇠 꾸러미·술 탁자·무기 상자(간수실).
    { id: "straw pile", x: 3, y: 5 }, // 5,3 은 앞줄 죄수 모자 위에 얹혀 보였다(argon 검수 2026-11-04)
    { id: "straw pile", x: 11, y: 5 },
    { id: "cobweb", x: 1, y: 1 },
    { id: "cracked wall", x: 11, y: 1 },
    { id: "candle stubs", x: 1, y: 3 },
    { id: "stone bench", x: 2, y: 8 },
    { id: "water bucket", x: 11, y: 8 },
    { id: "key ring hook", x: 18, y: 1 },
    { id: "table:mug+bottle", x: 17, y: 7 },
    { id: "weapon crate", x: 19, y: 7 },
    { id: "iron gate", x: CELL.gate.x, y: CELL.gate.y },
    { id: "stairs up stone", x: CELL.stairs[0]!.x, y: CELL.stairs[0]!.y },
    { id: "wall torch", x: 14, y: 1 },
    { id: "wall torch", x: 19, y: 1 },
    { id: "stool", x: 18, y: 8 },
    { id: "barrel", x: 19, y: 5 },
  ],
  lines: [{ id: "bars", cells: Array.from({ length: 12 }, (_, i) => ({ x: i + 1, y: 6 })).filter((c) => c.x !== CELL.gate.x) }],
  // 간수실은 판석 — 감방·복도의 젖은 돌과 갈린다.
  zones: [{ x0: 14, y0: 1, x1: 19, y1: 9, floor: "flag" }],
};

// ── 막사 평면(28×15) ─────────────────────────────────────────────────────
// 북벽에 알코브 넷(침상 셋 x1..4·8..11·15..18, 무기고 x22..26 — 알코브 바닥 y3·y4), 그 사이 벽 기둥(x5..7·12..14·19..21)의 앞면이 y3·y4.
// 홀 y5..13. 순찰병 둘: 북쪽 통로 y7(6↔24, 10·24·6 에서 멈춰 고개를 돌림) · 남쪽 통로 y10(17↔4). 남벽 x3 이 감방으로 내려가는 계단.
const BARRACKS_PLAN = [
  "############################",
  "#....###....###....###.....#",
  "#....###....###....###.....#",
  "#..........................#",
  "#..........................#",
  "#..........................#",
  "#..........................#",
  "#..........................#",
  "#..........................#",
  "#..........................#",
  "#..........................#",
  "#..........................#",
  "#..........................#",
  "#..........................#",
  "###.########################",
];
const BARRACKS = {
  entry: { x: 3, y: 13 } as Cell,
  exit: { x: 3, y: 14 } as Cell,
  /** 첫 침상 알코브 — 중간 지점(여기 닿은 뒤 붙잡히면 이 칸으로). */
  mid: { x: 2, y: 4 } as Cell,
  nooks: [
    { x0: 1, x1: 4, cells: [1, 2, 3, 4].map((x) => ({ x, y: 4 }) as Cell) },
    { x0: 8, x1: 11, cells: [] as Cell[] },
    { x0: 15, x1: 18, cells: [] as Cell[] },
    { x0: 22, x1: 26, cells: [] as Cell[] },
  ],
  /** 압수품 큰 상자(2칸, 발밑 줄 y3). */
  chest: { x: 23, y: 3 } as Cell,
  /** 사다리(벽 가구, 발밑 y3) — 앞 칸 (26,4)에서 조사. */
  ladder: { x: 26, y: 3 } as Cell,
  pillars: [{ x: 9, y: 9 }, { x: 18, y: 9 }] as Cell[],
  guards: [
    { id: "ev_fs2_barracks_watch_n", name: "순찰병(북쪽 통로)", at: { x: 6, y: 7 }, sight: 5, waypoints: [{ x: 10, y: 7 }, { x: 24, y: 7 }, { x: 10, y: 7 }], pauseBeats: 5, lookAround: true, hides: true },
    { id: "ev_fs2_barracks_watch_s", name: "순찰병(남쪽 통로)", at: { x: 17, y: 10 }, sight: 4, waypoints: [{ x: 4, y: 10 }], pauseBeats: 4, lookAround: false, hides: false },
  ],
};
const SW_BARRACKS_MID = "sw_fs2_barracks_mid";
/** 광장(통금의 밤) — 사다리를 오르면 서는 칸: 광장 동쪽 초소 뒤 골목. */
const HUB_ARRIVE: Cell = { x: 52, y: 25 };
/** 뚜껑 문 골목(47..54, 25)에서 광장으로 나가는 유일한 틈 — (49,24)→(49,23). */
const HUB_ALLEY_GAP: Cell = { x: 49, y: 24 };

// ── 명령 조각(act1Finale.ts 와 같은 꼴) ─────────────────────────────────────
const say = (speaker: string, body: string, extra: Rec = {}): Command => ({ kind: "text", speaker, body, ...extra } as unknown as Command);
const narrate = (body: string, extra: Rec = {}): Command => ({ kind: "text", body, ...extra } as unknown as Command);
const m2 = (commandId: string, fields: Rec): Command => ({ kind: "m2Command", commandId, fields } as unknown as Command);
const wait = (ms: number): Command => ({ kind: "wait", ms } as Command);
const sw = (switchId: string, value = true): Condition => ({ kind: "switch", switchId, value } as Condition);
const setSw = (switchId: string, value = true): Command => ({ kind: "setSwitch", switchId, value } as Command);
const se = (resourceId: string): Command => ({ kind: "playAudio", resourceId, loop: false, channel: "se" } as unknown as Command);
const bgm = (resourceId: string): Command => ({ kind: "playAudio", resourceId, loop: true, channel: "bgm" } as unknown as Command);
const emote = (target: string, kind: string, durationMs = 800): Command =>
  ({ kind: "showEmote", target: target === "player" ? "player" : { eventId: target }, emote: kind, durationMs } as unknown as Command);
const route = (eventId: string, moves: Rec[], waitFor = true): Command =>
  ({ kind: "moveEvent", eventId, route: { moves, repeat: false, wait: waitFor, skippable: true } } as unknown as Command);
const walk = (dirs: Dir[]): Rec[] => dirs.map((dir) => ({ kind: "move", dir }));
const shake = (level = 3, durationMs = 500): Command =>
  m2("m2-048-shake-screen", { intensity: level <= 1 ? "1" : level <= 3 ? "3" : "6", durationMs, direction: "vertical" });
const fadeOut = (ms = 1200): Command => m2("m2-202-screen-effect", { effect: "fadeOut", value: "", durationMs: ms });
const fadeIn = (ms = 900): Command => m2("m2-202-screen-effect", { effect: "fadeIn", value: "", durationMs: ms });
const cutBegin = (): Command => ({ kind: "cutsceneControl", mode: "begin", skippable: true } as unknown as Command);
const cutEnd = (): Command => ({ kind: "cutsceneControl", mode: "end" } as unknown as Command);
const cutLabel = (): Command => ({ kind: "label", name: "cutscene_end" } as unknown as Command);
const transfer = (mapId: string, at: Cell, direction: Dir = "down"): Command =>
  ({ kind: "transfer", mapId, x: at.x, y: at.y, direction, fade: "black" } as unknown as Command);
const item = (itemId: string, amount = 1): Command => ({ kind: "changeItem", itemId, op: amount >= 0 ? "+=" : "-=", amount: Math.abs(amount) } as unknown as Command);

const fixedMove = { type: "fixed", speed: 3, frequency: 3 };
function page(id: string, name: string, conditions: Condition[], commands: Command[], extra: Rec = {}): EventPage {
  const out = {
    id, name, conditions, graphic: { transparent: true }, trigger: { kind: "action" }, priority: "same", overlapForbidden: false,
    movement: fixedMove, commands, ...extra,
  } as Rec;
  // 칩이 보이는 사람(같은 층)은 몸으로 막는다 — overlapForbidden 이 없으면 주인공이 그 칸을 걸어 지나간다(QA 2026-10-26 하넬).
  const g = out.graphic as { transparent?: boolean; sprite?: unknown } | undefined;
  if (!("overlapForbidden" in extra) && out.priority === "same" && g?.sprite && !g.transparent) out.overlapForbidden = true;
  return out as unknown as EventPage;
}
function addEvent(map: GameMap, id: string, name: string, at: Cell, pages: EventPage[]): GameEvent {
  map.events = map.events.filter((e) => e.id !== id);
  const event = { id, name, x: at.x, y: at.y, trigger: { kind: "action" }, commands: [], pages } as unknown as GameEvent;
  map.events.push(event);
  return event;
}
const chip = (sprite: string, characterIndex: number, direction: Dir): Rec => ({
  sprite: { type: "bundled", id: sprite }, direction, pattern: charsetFrameIndex({ characterIndex, direction, pattern: 1 }),
});
/** 리노 — 제1막 초소 기사와 같은 칩(Actor1 #2, 파란 갑옷). */
const RINO_CHIP: [string, number] = ["tex_easyrpg_charset_actor1", 2];

/** 도구를 부를 때마다 맵 객체가 새로 바뀐다 — 이벤트는 그때그때 맵을 다시 찾아 붙인다(쥐고 있던 옛 객체에 붙이면 사라진다). */
function addEv(project: Project, mapId: string, id: string, name: string, at: Cell, pages: EventPage[]): GameEvent {
  return addEvent(M(project, mapId), id, name, at, pages);
}
/** 어느 맵에 있든 그 이벤트의 걷기 칩(새 사람 그림 금지 — 1막 칩 재사용). */
function hubChipAny(project: Project, eventId: string): { textureKey: string; characterIndex: number } {
  const ev = Object.values(project.maps).flatMap((m) => m.events).find((e) => e.id === eventId);
  const g = ev?.pages?.find((pg) => (pg.graphic as { sprite?: unknown } | undefined)?.sprite)?.graphic as { sprite?: { id?: string }; pattern?: number } | undefined;
  if (!g?.sprite?.id || typeof g.pattern !== "number") throw new Error(`[fallen-star act2] 칩을 못 찾음: ${eventId}`);
  return { textureKey: g.sprite.id, characterIndex: decodeCharsetFrameIndex(g.pattern).characterIndex };
}
function ensureSwitch(project: Project, id: string, name: string): void {
  if (!project.switches.some((s) => s.id === id)) project.switches.push({ id, name });
}
function M(project: Project, id: string): GameMap {
  const map = project.maps[id];
  if (!map) throw new Error(`[fallen-star act2] 맵이 없다: ${id}`);
  return map;
}
function layerOf(map: GameMap, at: Cell, tile: number): "lower" | "upper" | "lower2" | "upper2" {
  const i = at.y * map.width + at.x;
  const m = map as unknown as Record<string, number[] | undefined>;
  if (m.upperTiles?.[i] === tile) return "upper";
  if (m.lowerTiles?.[i] === tile) return "lower";
  if (m.lowerOverlayTiles?.[i] === tile) return "lower2";
  if (m.upperOverlayTiles?.[i] === tile) return "upper2";
  throw new Error(`[fallen-star act2] ${map.id} ${at.x},${at.y} 에 타일 ${tile} 이 없다`);
}
/** 쇠살문(iron gate, 손 도트 v5 6421 위·6422 아래) 열기 — 제1막 지하 3층 openGate 와 같은 칸 바꾸기. */
function openGate(map: GameMap, at: Cell): Command[] {
  return [
    se("cc0-se-osx-metal-04"),
    { kind: "changeTile", mapId: map.id, layer: layerOf(map, { x: at.x, y: at.y - 1 }, 6421), x: at.x, y: at.y - 1, tile: 6423 } as unknown as Command,
    { kind: "changeTile", mapId: map.id, layer: layerOf(map, at, 6422), x: at.x, y: at.y, tile: -1 } as unknown as Command,
  ];
}

// ════════════════════════════════════════════════════════════════════
// 0. 데이터 — 스위치·물건·일지
// ════════════════════════════════════════════════════════════════════

/**
 * 2막 사람 적 — 난이도 곡선(VQA 2차 2026-10-28): 왕도(B1·B2)는 약한 순찰병만, 순찰 기사는 요새(B6)부터.
 *   순찰병 Lv5 HP140 — B1 막사(붙잡히면 전투 없이 감방)·B2 통금 광장(2인조 둘, 지면 쉬운 전투·이기면 사라짐).
 *   순찰 기사 Lv9 HP300 — B6 요새 첫 등장. 들키면 짧게 몰아쳐 와 덮친다(돌진). 피해 가는 쪽이 이득.
 * 1막 레코드는 그대로 두고 복사해 그림·능력치만 바꾼다. 순찰병 그림은 1막 성문 경비 칩(People3 #7)과 같은 사람.
 */
const FS2_WATCHMAN = "enemy_fs2_watchman";
const FS2_FORT_KNIGHT = "enemy_fs2_fort_knight";
const FS2_BARRACKS_GUARDS = "troop_fs2_barracks_guards";
/** 요새 순찰 기사 무리(1층 순찰)·수문장(1층 중간 보스 자리). */
const FS2_KNIGHT_TROOP = "troop_fs2_fort_knights";
const FS2_GATE_CAPTAIN_TROOP = "troop_fs2_fort_gate";
/** 순찰병 걷기 칩 — 1막 성문 경비(ev_fs_gate)와 같은 People3 #7. 기사(Actor1 #2) 칩이 아니다. */
const WATCHMAN_CHIP = { textureKey: "tex_easyrpg_charset_people3", characterIndex: 7 };
const potionDrop = (rate: number) => ({ itemId: "item_potion", ratePercent: rate, quantity: 1, condition: { kind: "always" } });
const act = (skillId: string, priority: number) => ({ skillId, priority, condition: { kind: "always" }, switchOnAfterAction: { enabled: false }, switchOffAfterAction: { enabled: false } });
/** 1막·앞 비트 적 레코드를 복사해 그림·능력치·기술만 바꾼다(upsert_enemy 가 받는 칸만). */
function copyEnemy(project: Project, exec: Exec, fromId: string, patch: Rec): void {
  const base = project.database.enemies.find((e) => e.id === fromId);
  if (!base) throw new Error(`[fallen-star act2] ${fromId} 가 없다`);
  const rec = { ...(JSON.parse(JSON.stringify(base)) as Rec), ...patch };
  for (const key of Object.keys(rec)) if (!ENEMY_TOOL_FIELDS.has(key)) delete rec[key];
  exec(project, "upsert_enemy", { enemy: rec });
}

function nightSoldiers(project: Project, exec: Exec): void {
  copyEnemy(project, exec, "enemy_fs_valen_spearman", {
    id: FS2_WATCHMAN, name: "순찰병", level: 5, monsterResourceId: "charset-battler-people3-7",
    stats: { maxHp: 140, maxMp: 0, attack: 50, defense: 18, mind: 10, agility: 46 },
    // 몽둥이 휘두르기뿐 — 1막 병사 「검격」을 복사해 쓰지 않는다(VQA: 창병이 검격을 썼다).
    skillIds: ["skill_attack"], actions: [act("skill_attack", 5)],
    rewards: { exp: 30, gold: 8, dropRatePercent: 0, drops: [potionDrop(10)] },
  });
  copyEnemy(project, exec, "enemy_fs_valen_soldier", {
    id: FS2_FORT_KNIGHT, name: "순찰 기사", level: 9, monsterResourceId: "charset-battler-actor1-2",
    stats: { maxHp: 300, maxMp: 20, attack: 80, defense: 46, mind: 20, agility: 54 },
    skillIds: ["skill_attack", "skill_sword_slash"], actions: [act("skill_attack", 6), act("skill_sword_slash", 4)],
    rewards: { exp: 60, gold: 20, dropRatePercent: 0, drops: [potionDrop(15)] },
  });
  exec(project, "upsert_troop", { troop: { id: FS2_BARRACKS_GUARDS, name: "초소 순찰병", enemyIds: [FS2_WATCHMAN, FS2_WATCHMAN], previewBackgroundResourceId: "battle-scenery-cave" } });
}

function database(project: Project, exec: Exec): void {
  nightSoldiers(project, exec);
  for (const [id, name] of [
    [SW_ACT2, "제2막 시작"], [SW_BREAD, "B1: 리노가 빵을 넣어 줌"], [SW_KEY, "B1: 빵 속 열쇠"], [SW_CELL_OPEN, "B1: 감방 쇠살문 열림"],
    [SW_OUT, "B1: 초소를 빠져나옴"],
  ] as const) ensureSwitch(project, id, name);
  exec(project, "upsert_item", { item: {
    id: FS2_BREAD_ITEM, name: "무거운 납작빵", type: "normalGoods", occasion: "never", consumable: false, price: 0,
    description: "토마 아저씨네 납작빵. 이것만 유난히 무겁다.\n손으로는 안 쪼개진다. 침대 모서리에라도 내리쳐 볼까?",
  } });
  exec(project, "upsert_item", { item: {
    id: FS2_UNLIT_LAMP, name: "꺼진 등", type: "special", occasion: "never", consumable: false, price: 0,
    description: "미레 아주머니가 맡긴 등. 불은 꺼져 있다.\n잠긴 집 문고리에 걸어 두면 된다.",
  } });
  exec(project, "upsert_item", { item: {
    id: FS2_CELL_KEY_ITEM, name: "빵 속 감방 열쇠", type: "special", occasion: "never", consumable: false, price: 0,
    description: "납작빵에 넣고 같이 구운 쇠 열쇠. 아직 따뜻하다.",
  } });
}

// ════════════════════════════════════════════════════════════════════
// 1. 다리 — 제1막 끝 → 제2막
// ════════════════════════════════════════════════════════════════════

function bridge(project: Project, exec: Exec): void {
  const end = (project.endings ?? []).find((e) => e.id === "end_fs_act1");
  if (!end) throw new Error("[fallen-star act2] 제1막 엔딩이 없다");
  // 엔딩 기록·크레딧은 그대로, 마지막 버튼만 「제2막으로」 — 조수 도구 define_ending continueTo.
  exec(project, "define_ending", {
    id: end.id, name: end.name, conditions: end.conditions, priority: end.priority,
    continueTo: { mapId: FS2_CELL_ID, x: CELL.start.x, y: CELL.start.y, direction: "down", label: "제2막으로" },
  });
  const now = (project.endings ?? []).find((e) => e.id === "end_fs_act1")!;
  if (now.continueTo) now.continueTo.sequence = buildFallenAct2OpeningAnimatic();
  if (now.presentation?.credits) now.presentation.credits = now.presentation.credits.replace("제2막에서 계속됩니다.", "제2막 「빌린 불」로 이어집니다.");
}

// ════════════════════════════════════════════════════════════════════
// 2. B1 감방 — 리노의 납작빵
// ════════════════════════════════════════════════════════════════════

function cellMap(project: Project, exec: Exec): GameMap {
  exec(project, "build_hand_interior_room", {
    mapId: FS2_CELL_ID, name: "심문회 초소 · 지하 감방", tileset: "atlas_biome_interior", ...CELL_ROOM,
  });
  const map = M(project, FS2_CELL_ID);
  (map as unknown as Rec).bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-mys-002" };
  // 제2막 막 제목 카드(코드 손 그림 backdrops/draw_act2_title.py) — 여는 장면이 showPicture 로 띄운다.
  exec(project, "upsert_resource", { resource: act2TitleCard.resource });
  // 횃불 둘만 밝다 — 감방 쪽은 거의 어둡다.
  exec(project, "set_lighting_volume", {
    mapId: FS2_CELL_ID, ambient: 0.5, color: "#0b0f1a", applyMode: "map",
    sources: [
      { id: "t1", at: { x: 14, y: 2 }, radius: 4, intensity: 0.9, color: "#ffb860", flicker: true },
      { id: "t2", at: { x: 19, y: 2 }, radius: 4, intensity: 0.9, color: "#ffb860", flicker: true },
      { id: "grate", at: { x: 7, y: 2 }, radius: 3, intensity: 0.35, color: "#8fa6d8" },
      // 감방 구석의 녹은 촛농 — 쇠창살 안쪽에도 작은 불 한 점.
      { id: "stub", at: { x: 1, y: 3 }, radius: 1.6, intensity: 0.55, color: "#ffc070", flicker: true },
    ],
  });
  return map;
}

function cellEvents(map: GameMap): void {
  const rinoId = "ev_fs2_cell_rino";
  const director = "ev_fs2_cell_director";
  // 리노 — 처음엔 복도 동쪽 끝(간수실 앞)에 서 있다가, 여는 장면에서 쇠살문 앞으로 와 빵을 넣는다. 빵을 준 뒤엔 사라진다.
  const rinoGraphic = (dir: Dir): Rec => chip(RINO_CHIP[0], RINO_CHIP[1], dir);
  addEvent(map, rinoId, "기사 리노", CELL.rino, [
    page(`${rinoId}_wait`, "간수(빵 전)", [], [say(RINO, "얌전히 있어라. …오늘 밤은 특히.")], { graphic: rinoGraphic("left"), priority: "same" }),
    page(`${rinoId}_gone`, "떠남", [sw(SW_BREAD)], [], { priority: "below" }),
  ]);
  // 여는 장면 — 제2막으로 들어오면 한 번. 1막 에필로그 두 줄 뒤 막 제목 → 감방.
  const toGate: Dir[] = ["left", "left", "up"];
  addEvent(map, director, "제2막 여는 장면", { x: 0, y: 0 }, [
    page(`${director}_run`, "감방의 밤", [sw(SW_ACT2, false)], [
      cutBegin(),
      setSw(SW_ACT2),
      // 제1막 끝 파티에는 이리스가 있다 — 발렌이 따로 데려갔으니 감방에는 둘뿐(이어 하기 검수 2026-11-01: 「이리스가 없어」 하는데 옆에 서 있었다).
      // B11 렌즈 대기실에서 다시 합류한다(act2Tower changeParty add).
      { kind: "changeParty", actorId: "actor_fs_iris", action: "remove" } as unknown as Command,
      fadeOut(1),
      wait(700),
      // 붙잡히던 밤의 회상 — 1막→2막 오프닝 애니매틱이 이미 제2막 제목 카드를 보여 주므로 중복 카드를 빼고 바로 감방으로 잇는다.
      se("cc0-se-orp-inventory-cloth-heavy"),
      narrate("손목에 밧줄이 감긴다.", { position: "center", context: "narration" }),
      say(IRIS, "카엘…!"),
      say(VALEN, "아이는 따로 모셔라.\n선생님은 천문대에."),
      say(HANEL, "…별을 세거라, 카엘. 작은 것부터."),
      wait(700),
      narrate("이튿날 밤, 심문회 초소 지하.", { position: "center", context: "narration" }),
      // 첫 장면 — 카엘이 젖은 바닥에 엎어져 있다가 몸을 일으킨다.
      m2("m2-225-sprite-look", { target: "player", pose: "fallen" }),
      fadeIn(1400),
      wait(1),
      wait(1500),
      se("cc0-se-osx-splash-01"),
      wait(600),
      se("cc0-se-orp-inventory-cloth-heavy"),
      m2("m2-225-sprite-look", { target: "player", reset: true }),
      wait(300),
      emote("player", "ellipsis", 900),
      say(ELENA, "이리스가 없어!"),
      say(KAEL, "선생님도."),
      se("cc0-se-osx-door-open"),
      route(rinoId, [{ kind: "setThrough", enabled: true }, ...walk(toGate), { kind: "setThrough", enabled: false }, { kind: "turn", dir: "up" }]),
      say(RINO, "저녁이다. …토마 아저씨가 구운 거다."),
      say(RINO, "딱딱하니까 꼭꼭 씹어라. 꼭."),
      se("cc0-se-osx-bell-01"),
      item("fs_bread_flat", 1),
      item(FS2_BREAD_ITEM, 1),
      narrate("「납작빵」과 「무거운 납작빵」을 받았다.", { context: "system" }),
      say(RINO, "난 오늘 밤 아무것도 못 봤다.\n…이름은 리노다. 이번엔 잊지 마라."),
      route(rinoId, [{ kind: "setThrough", enabled: true }, { kind: "turn", dir: "right" }, ...walk(["down", "down", "right", "right", "right", "right", "right", "right", "right", "up", "up", "up"]), { kind: "setThrough", enabled: false }]),
      setSw(SW_BREAD),
      say(ELENA, "카엘, 이 빵… 이상하게 무거워."),
      say(KAEL, "반죽이 또 안 부풀었나 봐."),
      cutLabel(),
      cutEnd(),
      // 컷신을 넘겨도 감방 소프트락이 나지 않게 이리스 이탈·포즈 복원·페이드인·무거운 납작빵 지급을 멱등으로 보장한다.
      { kind: "changeParty", actorId: "actor_fs_iris", action: "remove" } as unknown as Command,
      m2("m2-225-sprite-look", { target: "player", reset: true }),
      fadeIn(400),
      { kind: "fork", condition: sw(SW_BREAD, false), then: [
        item("fs_bread_flat", 1),
        item(FS2_BREAD_ITEM, 1),
        setSw(SW_BREAD),
      ] } as unknown as Command,
      setSw(SW_ACT2),
    ], { trigger: { kind: "auto" } }),
  ]);
  // 빵 — 짚 침대 위에서 쪼개 본다(아무 데서나: 감방 쪽 침대 둘 앞). 열쇠가 나온다.
  // 침대 아래 칸(침대 그림의 아랫줄) — 앞(y5)에서 위를 보고 조사한다.
  for (const [i, at] of [{ x: 2, y: 4 }, { x: 10, y: 4 }].entries()) {
    const id = `ev_fs2_cell_bed_${i}`;
    addEvent(map, id, "짚 침대", at, [
      page(`${id}_p`, "짚 침대", [], [narrate("짚이 눅눅하다. 오래 누워 있을 데가 못 된다.")], { priority: "same" }),
      page(`${id}_bread`, "빵을 쪼갠다", [sw(SW_BREAD), sw(SW_KEY, false)], [
        narrate("납작빵을 침대 모서리에 힘껏 내리친다."),
        se("cc0-se-orp-inventory-cloth-heavy"),
        shake(1, 200),
        narrate("빠각! 갈라진 빵 속에서 쇠붙이가 튀어나온다."),
        item(FS2_BREAD_ITEM, -1),
        item(FS2_CELL_KEY_ITEM, 1),
        setSw(SW_KEY),
        narrate("「빵 속 감방 열쇠」를 얻었다.", { context: "system" }),
        say(ELENA, "토마 아저씨…!\n「꼭꼭 씹어라」가 이 뜻이었구나."),
        say(KAEL, "선생님 말씀대로네. 작은 것부터.\n작은 일이 먼저 대답을 해."),
      ], { priority: "same" }),
      page(`${id}_after`, "짚 침대", [sw(SW_KEY)], [narrate("빵 부스러기만 남았다.")], { priority: "same" }),
    ]);
  }
  // 쇠살문 — 열쇠가 있으면 연다. 문 칸 자체가 이벤트(쇠창살 줄 가운데).
  const gateId = "ev_fs2_cell_gate";
  addEvent(map, gateId, "감방 쇠살문", CELL.gate, [
    page(`${gateId}_locked`, "잠김", [], [
      narrate("굵은 쇠살문이 잠겨 있다."),
      say(KAEL, "열쇠 구멍은 있는데…"),
    ]),
    // 빵을 받고도 문만 두드리면 엘레나가 리노의 말을 되짚는다(독립 플레이 판정: 180걸음 동안 문 앞에서 맴돌았다).
    // 해법(침대에 내리친다)은 말하지 않는다 — 첫 플레이 검수(2026-10-31): 정답을 불러 줘 퍼즐이 사라졌다.
    page(`${gateId}_hint`, "잠김(빵 힌트)", [sw(SW_BREAD), sw(SW_KEY, false)], [
      narrate("굵은 쇠살문이 잠겨 있다."),
      say(KAEL, "열쇠 구멍은 있는데…"),
      say(ELENA, "…리노가 왜 「꼭꼭 씹어라」를\n두 번이나 했을까."),
    ]),
    page(`${gateId}_key`, "열쇠로 연다", [sw(SW_KEY), sw(SW_CELL_OPEN, false)], [
      narrate("빵에서 나온 열쇠를 꽂고 돌린다. 딸깍."),
      ...openGate(map, CELL.gate),
      setSw(SW_CELL_OPEN),
      item(FS2_CELL_KEY_ITEM, -1),
      say(ELENA, "열렸어. 발소리 죽이고 가자.\n위는 초소 막사야. 순찰병이 돌 텐데."),
    ]),
    page(`${gateId}_open`, "열림", [sw(SW_CELL_OPEN)], [], { priority: "below" }),
  ]);
  // 돌 계단 — 막사(잠입 퍼즐)로 오른다.
  CELL.stairs.forEach((c, i) => {
    const id = `ev_fs2_cell_stairs_${i}`;
    addEvent(map, id, "막사로 오르는 계단", c, [
      page(`${id}_p`, "계단", [], [transfer(FS2_BARRACKS_ID, BARRACKS.entry, "up")], { priority: "same", trigger: { kind: "playerTouch" } }),
    ]);
  });
}

// ════════════════════════════════════════════════════════════════════
// 3. B1 막사 — 등불 시야를 피해(잠입 퍼즐) 압수품을 되찾고 사다리로 광장
// ════════════════════════════════════════════════════════════════════

function barracks(project: Project, exec: Exec): void {
  // 막사 안 — 북벽에 침상 알코브 넷(서쪽 셋 = 2층 침대, 동쪽 끝 = 무기고: 압수품 상자·사다리), 가운데 넓은 홀, 남쪽은 식탁·무기 걸이.
  // 알코브 사이 벽 기둥이 시야를 끊는다 — 홀을 가로지를 때만 등불에 걸린다.
  const built = exec(project, "build_hand_interior_room", {
    mapId: FS2_BARRACKS_ID, name: "심문회 초소 · 막사", tileset: "atlas_biome_interior",
    plan: BARRACKS_PLAN, floor: "flag", wall: "stone", ceiling: "dark",
    zones: BARRACKS.nooks.map((n) => ({ x0: n.x0, y0: 3, x1: n.x1, y1: 4, floor: "dplank" })),
    objects: [
      ...BARRACKS.nooks.slice(0, 3).flatMap((n) => [{ id: "bunk bed", x: n.x0, y: 3 }, { id: "bunk bed", x: n.x0 + 2, y: 3 }]),
      // 무기고 알코브: 칼 걸이 · 압수품 상자(불빛) · 창 걸이 · 사다리
      { id: "sword rack", x: 22, y: 3 },
      { id: "treasure chest big", x: BARRACKS.chest.x, y: BARRACKS.chest.y },
      { id: "staff rack", x: 25, y: 3 },
      { id: "ship ladder", x: BARRACKS.ladder.x, y: BARRACKS.ladder.y },
      // 알코브 사이 벽 기둥 앞면 — 무기 걸이·횃불·방패, 마지막 기둥엔 근무표
      ...[5, 12, 19].flatMap((x) => [{ id: "weapon rack", x, y: 3 }, { id: "wall torch", x: x + 1, y: 3 }, { id: x === 19 ? "notice board" : "shield", x: x + 2, y: 3 }]),
      // 홀 가운데 돌기둥·작전 탁자·짐 더미 — 등불을 가리는 그늘(두 순찰 길 y7·y10 사이)
      ...BARRACKS.pillars.map((c) => ({ id: "column stone", x: c.x, y: c.y })),
      { id: "war map table", x: 12, y: 8 },
      { id: "sack pile", x: 5, y: 9 }, { id: "crate stack", x: 21, y: 9 }, { id: "barrel", x: 25, y: 9 },
      // 무기고 앞 짐 더미(y6, x23..26) — 북쪽 순찰병이 동쪽 끝(24,7)에서 고개를 들어도 무기고 안(상자·사다리)은 안 보인다.
      // 예전엔 상자 대사를 읽고 사다리로 걷는 사이 그 자리에서 붙잡혔다(목표를 손에 쥔 뒤의 억울한 실패, VQA 2026-10-30). 들어가는 길은 서쪽(22,5).
      { id: "crate", x: 23, y: 6 }, { id: "barrel", x: 24, y: 6 }, { id: "weapon crate", x: 25, y: 6 }, { id: "barrel", x: 26, y: 6 },
      // 남쪽: 식탁 둘과 걸상, 동쪽 훈련 구석
      { id: "stool", x: 6, y: 13 }, { id: "stool", x: 9, y: 13 }, { id: "stool", x: 14, y: 13 }, { id: "stool", x: 17, y: 13 },
      { id: "spear rack", x: 26, y: 11 }, { id: "armor stand", x: 26, y: 12 }, { id: "training dummy", x: 23, y: 13 },
      { id: "barrel stack", x: 20, y: 13 }, { id: "weapon crate", x: 26, y: 13 }, { id: "arrow barrel", x: 1, y: 13 },
    ],
    tables: [{ style: "dining", x: 6, y: 11, w: 4, h: 2 }, { style: "dining", x: 14, y: 11, w: 4, h: 2 }],
    // 두 순찰 길에 깐 긴 깔개 — 순찰병이 오가는 길이 바닥에 보인다
    lines: [{ id: "rug blue", rect: { x0: 6, y0: 7, x1: 24, y1: 7 } }, { id: "rug brown", rect: { x0: 4, y0: 10, x1: 17, y1: 10 } }],
    goods: [{ id: "mug", x: 7, y: 11 }, { id: "bottle", x: 15, y: 11 }],
    start: [BARRACKS.entry],
  }) as { mapId?: string } | undefined;
  void built;
  // 남벽 틈 = 감방으로 내려가는 계단. links 로 주면 계단 맞춤(fitStairTransfers)이 이동을 무기고 사다리 칸으로 옮긴다 — 직접 단다.
  const back = "ev_fs2_barracks_down";
  addEv(project, FS2_BARRACKS_ID, back, "감방으로 내려가는 계단", BARRACKS.exit, [
    page(`${back}_p`, "계단", [], [transfer(FS2_CELL_ID, CELL.arrive, "down")], { priority: "below", trigger: { kind: "playerTouch" } }),
  ]);
  exec(project, "set_map_properties", { mapId: FS2_BARRACKS_ID, battleBackground: "battle-scenery-cave" });
  (M(project, FS2_BARRACKS_ID) as unknown as Rec).bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-mys-002" };
  // 어둠 — 벽 횃불은 작게, 압수품 상자는 무기고에서 노랗게 빛난다(들어서자마자 목표가 보인다).
  exec(project, "set_lighting_volume", {
    mapId: FS2_BARRACKS_ID, ambient: 0.62, color: "#0a0e1c", applyMode: "map",
    sources: [
      ...[6, 13, 20].map((x, i) => ({ id: `torch${i}`, at: { x, y: 4 }, radius: 1.8, intensity: 0.55, color: "#ffb860", flicker: true })),
      { id: "gear", at: { x: BARRACKS.chest.x + 1, y: BARRACKS.chest.y }, radius: 2.6, intensity: 0.95, color: "#ffd780", flicker: true },
      { id: "ladder", at: { x: BARRACKS.ladder.x, y: 2 }, radius: 1.6, intensity: 0.5, color: "#9fb4ff" },
    ],
  });
  ensureItemRecord(project, exec);
  ensureSwitch(project, SW_BARRACKS, "B1: 막사에서 압수품을 되찾음");
  ensureSwitch(project, SW_BARRACKS_MID, "B1: 막사 첫 침상 알코브(중간 지점)");
  // 순찰병 둘 — 정해진 길을 오가며 끝에서 멈춰 고개를 돌린다(규칙이 보이는 순찰). 들키면 「!」 뒤 곧장 덮친다.
  // 붙잡히면: 첫 알코브 전엔 지하 감방으로, 그 뒤엔 첫 알코브 침상 앞으로.
  const caught = {
    text: "「거기 서! 탈옥이다!」",
    sendText: "붙잡혀 지하 감방으로 도로 끌려간다.",
    sendTo: { mapId: FS2_CELL_ID, x: CELL.arrive.x, y: CELL.arrive.y },
    checkpoint: { switchId: SW_BARRACKS_MID, sendTo: { mapId: FS2_BARRACKS_ID, x: BARRACKS.mid.x, y: BARRACKS.mid.y }, text: "뻗어 오는 손을 뿌리치고 침상 밑으로 굴러 들어간다.\n…발소리가 멀어진다." },
  };
  const guardChip = { selectionId: `charset:${WATCHMAN_CHIP.textureKey}:${WATCHMAN_CHIP.characterIndex}` };
  const guardIds: string[] = [];
  for (const g of BARRACKS.guards) {
    const made = exec(project, "make_chase_scene", {
      mapId: FS2_BARRACKS_ID, id: g.id,
      chaser: { at: g.at, graphic: guardChip, speed: 5, sightRange: g.sight },
      patrol: { waypoints: g.waypoints, pauseBeats: g.pauseBeats, lookAround: g.lookAround },
      pursuit: { scope: "map", doorDelayMs: 0, searchMs: 1800, onLost: "return" },
      caughtPenalty: caught,
      // 침상(2층 침대) 앞에서 조사하면 밑으로 숨는다 — 숨는 걸 못 본 순찰병은 지나간다.
      ...(g.hides ? { hidingSpots: BARRACKS.nooks.slice(0, 3).flatMap((n) => [n.x0, n.x0 + 1, n.x0 + 2, n.x0 + 3].map((x) => ({ x, y: 3 }))) } : {}),
      // 숨을 곳 위 ▼ 표식은 달지 않는다 — 침상이 숨을 곳이라는 건 엘레나의 「침상 그늘이면 안 보여」와 침상 모양이 말한다
      // (B1 검수 2026-11-04: 표식·늘 떠 있는 「숨어 있음」 띠가 손잡이였다).
      hidingMarkers: false,
      checkpointOnEntry: false,
      mood: false,
    }) as { eventId?: string } | undefined;
    if (!made?.eventId) throw new Error("[fallen-star act2] 막사 순찰병을 못 만듦");
    guardIds.push(made.eventId);
    const ev = M(project, FS2_BARRACKS_ID).events.find((e) => e.id === made.eventId);
    if (ev) (ev as unknown as Rec).name = g.name;
  }
  // 시야 = 앞쪽 90° 부채꼴. 바닥에 그 부채꼴 등불 빛이 깔려 어디가 위험한지 보인다(visionLight).
  exec(project, "set_field_detection", {
    mapIds: [FS2_BARRACKS_ID], eventIds: guardIds,
    coneDegrees: 90, alertMs: 450, rush: true, rushSteps: 5, rushStepMs: 90, chaseStepMs: 130, searchMs: 1800,
    visionLight: { color: "#ffd27a", intensity: 0.85 },
  });
  // 처음 들어서면 엘레나가 한 줄만 — 짐을 찾자, 등불을 피하자. 길(왼쪽 벽·침상 밑)은 말하지 않는다(첫 플레이 검수 2026-10-31: 해법을 통째로 불렀다).
  // 목표는 무기고 상자의 노란 불빛, 위험은 바닥의 등불 부채꼴이 보여 준다.
  const hintId = "ev_fs2_barracks_enter";
  addEv(project, FS2_BARRACKS_ID, hintId, "막사에 들어섬", { x: 0, y: 0 }, [
    page(`${hintId}_p`, "막사 규칙", [sw("sw_fs2_barracks_entered", false)], [
      setSw("sw_fs2_barracks_entered"),
      say(ELENA, "(속삭임) 우리 짐, 이 안 어디 있을 텐데.\n…순찰병 등불에만 걸리지 말자."),
    ], { trigger: { kind: "auto" } }),
  ]);
  ensureSwitch(project, "sw_fs2_barracks_entered", "B1: 막사에 처음 들어섬(규칙 귀띔)");
  // 중간 지점 — 첫 침상 알코브에 닿으면(한 번) 엘레나가 숨을 고른다. 그 뒤로 붙잡히면 여기서 다시 한다.
  BARRACKS.nooks[0]!.cells.forEach((c, i) => {
    const id = `ev_fs2_barracks_mid_${i}`;
    addEv(project, FS2_BARRACKS_ID, id, "첫 침상 알코브(중간 지점)", c, [
      page(`${id}_p`, "숨 고르기", [sw(SW_BARRACKS_MID, false)], [
        setSw(SW_BARRACKS_MID),
        se("cc0-se-osx-paper-03"),
        say(ELENA, "(속삭임) …휴. 침상 그늘이면 안 보여."),
      ], { priority: "below", trigger: { kind: "playerTouch" } }),
    ]);
  });
  ensureSwitch(project, SW_MEDS, "B1: 되찾은 짐에서 약을 챙김");
  // 압수품 상자 — 열면 뚜껑이 젖혀지고(stage_map_reveal) 짐을 되찾는다. 두 칸 다 조사로 열린다.
  // 닫힌 큰 상자 그림 칸(6533..6536)을 열린 그림(6537..6540)으로 — 지은 맵에서 실제 자리·층을 찾아 stage_map_reveal tiles 로 넘긴다.
  const LAYER_OF = { lowerTiles: "lower", lowerOverlayTiles: "lower2", upperTiles: "upper", upperOverlayTiles: "upper2" } as const;
  const bm = M(project, FS2_BARRACKS_ID) as unknown as Record<string, number[] | undefined>;
  const openTiles: Rec[] = [];
  for (let y = BARRACKS.chest.y - 1; y <= BARRACKS.chest.y; y += 1) for (let x = BARRACKS.chest.x; x <= BARRACKS.chest.x + 1; x += 1) {
    for (const [key, layer] of Object.entries(LAYER_OF)) {
      const tile = bm[key]?.[y * M(project, FS2_BARRACKS_ID).width + x];
      if (tile !== undefined && tile >= 6533 && tile <= 6536) openTiles.push({ x, y, layer, tile: tile + 4 });
    }
  }
  if (openTiles.length !== 4) throw new Error(`[fallen-star act2] 막사 큰 상자 그림 칸을 못 찾음(${openTiles.length}/4)`);
  [0, 1].forEach((dx) => {
    const id = `ev_fs2_barracks_gear_${dx}`;
    addEv(project, FS2_BARRACKS_ID, id, "압수품 상자", { x: BARRACKS.chest.x + dx, y: BARRACKS.chest.y }, [
      page(`${id}_shut`, "닫힘", [sw(SW_BARRACKS, false)], [
        se("cc0-se-osx-wooded-box-open"),
        narrate("상자 뚜껑을 젖힌다."),
        item(FS2_GEAR_ITEM, 1),
        { kind: "changeGold", op: "+=", amount: 200 } as unknown as Command,
        se("cc0-se-orp-battle-sword-unsheathe"),
        narrate("「압수품 꾸러미」와 200G를 되찾았다.\n카엘의 검도, 엘레나의 책도 그대로다.", { context: "system" }),
        setSw(SW_BARRACKS),
        say(KAEL, "(속삭임) 찾았다. 손에 익은 게 제일이지."),
        say(ELENA, "(속삭임) 됐어. 사다리로!"),
      ]),
      page(`${id}_open`, "열림", [sw(SW_BARRACKS)], [narrate("빈 상자다.")]),
    ]);
    exec(project, "stage_map_reveal", {
      mapId: FS2_BARRACKS_ID, eventId: id, pageId: `${id}_shut`, tiles: openTiles,
      afterText: "상자 뚜껑을 젖힌다.", theme: "magic", camera: false,
    });
  });
  // 사다리 — 광장 초소 뒷골목으로. 압수품을 되찾기 전엔 「짐부터」.
  const ladderId = "ev_fs2_barracks_ladder";
  addEv(project, FS2_BARRACKS_ID, ladderId, "광장으로 오르는 사다리", BARRACKS.ladder, [
    page(`${ladderId}_wait`, "짐부터", [], [
      narrate("위로 난 사다리다. 바깥바람이 내려온다."),
      say(ELENA, "잠깐, 우리 짐. 옆 상자에 있을걸.\n빈손으로는 못 나가."),
    ]),
    page(`${ladderId}_go`, "오른다", [sw(SW_BARRACKS)], [
      // 독립 판정: 2막 내내 회복약이 하나도 없어 쓰러진 동료를 못 일으켰다 — 되찾은 짐 속 약을 챙긴다(한 번).
      say(ELENA, "꾸러미에 약 주머니도 그대로 있어.\n…다행이다. 챙겨 가자."),
      se("cc0-se-osx-bell-01"), item("item_potion", 5), item("item_ether", 2), item("item_panacea", 1),
      narrate("「회복약」 5개, 「마력약」 2개,\n「만능약」 1개를 챙겼다.", { context: "system" }),
      setSw(SW_MEDS),
      se("cc0-se-ors-wood-03"),
      narrate("사다리를 올라 뚜껑 문을 밀어 올린다."),
      setSw(SW_OUT),
      transfer(FS2_HUB_NIGHT_ID, HUB_ARRIVE, "down"),
    ]),
    page(`${ladderId}_go2`, "오른다(다시)", [sw(SW_BARRACKS), sw(SW_MEDS)], [
      se("cc0-se-osx-wooded-box-open"),
      narrate("사다리를 올라 뚜껑 문을 밀어 올린다."),
      setSw(SW_OUT),
      transfer(FS2_HUB_NIGHT_ID, HUB_ARRIVE, "down"),
    ]),
  ]);
}

/** 압수품 꾸러미 — 막사 상자에서 되찾는 짐(upsert_item). */
function ensureItemRecord(project: Project, exec: Exec): void {
  exec(project, "upsert_item", { item: { id: FS2_GEAR_ITEM, name: "압수품 꾸러미", description: "초소에서 빼앗긴 짐. 카엘의 검도, 엘레나의 책도 그대로다.", price: 0, type: "special", occasion: "never", consumable: false } });
}

// ════════════════════════════════════════════════════════════════════
// 4. 통금의 밤 — 광장 판(B2 의 무대). B1 에서는 도착 칸·밤 분위기까지만.
// ════════════════════════════════════════════════════════════════════

function hubNight(project: Project, exec: Exec, hubId: string): void {
  // 2막 좌표는 고정 왕도 배치(frozenTowns.ts)에 묶여 있다 — 배치가 바뀌면 커밋 무결성 오류 대신 여기서 어느 칸인지 말한다.
  assertTownAnchors(project, hubId, [
    { what: "B1 사다리 도착 HUB_ARRIVE", ...HUB_ARRIVE }, { what: "뚜껑 문 골목 틈 HUB_ALLEY_GAP", ...HUB_ALLEY_GAP },
    { what: "B2 미레", ...MIRE_AT }, { what: "B2 토비", ...TOBY_AT }, { what: "B2 마르타", ...MARTA_AT },
    { what: "골목 틈 밖", x: HUB_ALLEY_GAP.x, y: HUB_ALLEY_GAP.y - 1 }, { what: "B3 우물 앞", ...WELL_FRONT },
  ]);
  // 같은 광장의 「통금의 밤」 판 — 사람·연출(1막 포위·군중·발렌)은 비우고 문만 남겨 잠근다(duplicate_map events:doors).
  // B2 가 순찰 기사·창틈 주민을, B3·B4 가 천문대 우물·대장간 문을 새로 연다.
  // 천문대 정문만 다른 문구 — 미레 말(기사가 지킨다)과 맞춘다(lockedDoorTexts: 그 맵으로 가는 문).
  const obsMapId = M(project, hubId).events
    .map((e) => JSON.stringify(e.pages ?? []).match(/"kind":"transfer","mapId":"([^"]+)"/)?.[1])
    .find((to) => to && project.maps[to]?.name.includes("천문대"));
  if (!obsMapId) throw new Error("[fallen-star act2] 광장에서 천문대로 가는 문을 못 찾음");
  exec(project, "duplicate_map", {
    mapId: hubId, id: FS2_HUB_NIGHT_ID, name: "왕도 아스텔 · 통금의 밤",
    events: "doors", lockedDoorText: "통금이다. 문이 안에서 굳게 잠겨 있다.",
    lockedDoorTexts: [{ mapId: obsMapId, text: "천문대 정문에 쇠사슬이 감겨 있다.\n문 너머에서 쇠 장화 소리가 오간다." }],
  });
  exec(project, "set_scene_mood", {
    mapId: FS2_HUB_NIGHT_ID, applyMode: "map",
    lighting: { ambient: 0.7, color: "#0a1024", sources: [{ id: "lamp", at: { kind: "player" }, radius: 3, intensity: 0.45, color: "#9fb4ff" }] },
  });
  (M(project, FS2_HUB_NIGHT_ID) as unknown as Rec).bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-mys-002" };
  const arriveId = "ev_fs2_hub_arrive";
  addEv(project, FS2_HUB_NIGHT_ID, arriveId, "뚜껑 문으로 나옴", { x: 0, y: 0 }, [
    page(`${arriveId}_p`, "광장의 밤", [sw(SW_OUT), sw("sw_fs2_hub_arrived", false)], [
      setSw("sw_fs2_hub_arrived"),
      bgm("cc0-bgm-rtp-mys-002"),
      narrate("광장은 캄캄하다. 집집마다 등불이 꺼졌다.\n순찰병들 손등불만 흔들린다."),
      say(KAEL, "통금이야. 순찰병들이 돌고 있어."),
      say(ELENA, "걸리면 바로 덤벼들어.\n그늘로만 가자."),
      // 독립 판정: 뚜껑 문 골목이 캄캄하고 출구가 한 칸이라 40분을 헤맸다 — 골목 틈은 불빛이 짚고(alley_gap 광원), 엘레나는 누구를 찾을지만.
      // 길(어느 틈으로, 어느 쪽으로)은 말하지 않는다 — 첫 플레이 검수(2026-10-31): 안내대로 나가면 3걸음 만에 붙잡혔다.
      say(ELENA, "미레 아주머니는 뭔가 아실 거야.\n서쪽 빵집이었지."),
    ], { trigger: { kind: "auto" } }),
  ]);
  ensureSwitch(project, "sw_fs2_hub_arrived", "B1: 통금의 밤 광장에 나옴");
}


// ════════════════════════════════════════════════════════════════════
// 5. B2 불 꺼진 왕도 — 순찰 기사(보이는 적, 들키면 전투)·창틈 주민(미레·토비·마르타)
// ════════════════════════════════════════════════════════════════════

export const FS2_PATROL_TROOP = "troop_fs2_curfew_patrol";
const SW_SPOON = "sw_fs2_toby_spoon";
const SW_CARRIAGE = "sw_fs2_heard_carriage";
const SW_MIRE = "sw_fs2_mire_well";
/**
 * 순찰병 2인조 둘 — 광장 동쪽(뚜껑 문 골목 앞)과 가운데 우물 길목. 앞쪽 부채꼴 시야라 등 뒤·건물 그늘로 돌면 지나간다.
 * 서쪽 빵집(미레) 길과 남쪽 여관(마르타) 길은 비워 둔다 — 순찰을 피하는 길이 늘 하나는 있게(VQA 2차: 넷이 모든 길목을 막았다).
 */
const PATROLS: { at: Cell; axis: "horizontal" | "vertical"; length: number }[] = [
  // 북쪽 성벽 밑을 돈다 — 도착 칸·골목 틈(49,24)에서 7칸 밖이라, 나오자마자(3걸음 안) 잡히지 않고 광장을 건널 때 시야를 재게 된다.
  // 입구(B4 개구멍에서 붙잡혀 돌아오는 칸 38,16)와 7칸 이내면 set_field_detection 이 시야를 2칸까지 깎는다 —
  // (43,17)에선 시야 2칸이라 바로 옆을 지나가도 못 봤다(첫 플레이 2026-11-01). 8칸 밖(45,17)에서 돌면 시야 6 그대로.
  { at: { x: 45, y: 17 }, axis: "horizontal", length: 4 },
  { at: { x: 27, y: 25 }, axis: "vertical", length: 3 },
];
/** 창틈 주민 — 문간에 서서 길을 알려 준다(place_npc 가 통행 칸으로 옮긴 자리 그대로). */
const MIRE_AT: Cell = { x: 12, y: 12 };
const TOBY_AT: Cell = { x: 34, y: 25 };
const MARTA_AT: Cell = { x: 49, y: 32 };
const MARTA = "여관 주인 마르타";
const MIRE = "빵집 아주머니 미레";
const TOBY = "꼬마 토비";

const FS2_UNLIT_LAMP = "item_fs2_unlit_lamp";
const SW_Q4_TAKEN = "sw_fs2_q4_lamps_taken";
const SW_Q4_DONE = "sw_fs2_q4_lamps_done";
/** 문고리마다 하나 — 뒤에 0·1·2. */
const SW_Q4_LAMP = "sw_fs2_q4_lamp_";

/**
 * Q4 — 기사들이 등을 떼 간 집 셋(늙은 별지기의 집·약방·리사네 집)에 「등 걸기」 페이지를 단다.
 * 잠긴 집 문 가운데 주민이 문간에 선 집(빵집·여관)·천문대·대장간을 빼면 꼭 셋이다 — 미레가 집 이름으로 짚고(문 찾기 헤맴 방지, 2026-10-29 결함 목록),
 * 그 셋은 창이 캄캄하다(다른 집 창엔 불빛이 샌다). 등을 걸면 그 집 창에 불이 든다(병렬 페이지가 맵에 들 때마다 광원을 붙인다).
 */
/** Q4 등 걸 세 집 — 실내로 이어진 잠긴 문 중 천문대·미레·마르타 곁·대장간을 뺀 셋(별지기·약방·리사네). */
function lampQuestPickDoors(project: Project, hubId: string): GameEvent[] {
  const hub = M(project, FS2_HUB_NIGHT_ID);
  const day = M(project, hubId);
  const target = (e: GameEvent): GameMap | undefined => {
    const orig = day.events.find((o) => o.x === e.x && o.y === e.y && JSON.stringify(o.pages ?? []).includes('"kind":"transfer"'));
    const to = JSON.stringify(orig?.pages ?? []).match(/"kind":"transfer","mapId":"([^"]+)"/)?.[1];
    return to ? project.maps[to] : undefined;
  };
  const near = (e: GameEvent, c: Cell) => Math.abs(e.x - c.x) + Math.abs(e.y - c.y) <= 2;
  const picked = hub.events.filter((e) => {
    const text = JSON.stringify(e.pages ?? []);
    const to = target(e);
    return text.includes("통금이다. 문이 안에서 굳게 잠겨 있다.") && !text.includes('"kind":"transfer"') && !(e.x === SMITHY.hubDoor.x && e.y === SMITHY.hubDoor.y)
      && to?.tilesetId === "atlas_biome_interior" && !to.name.includes("천문대") && !near(e, MIRE_AT) && !near(e, MARTA_AT);
  }).sort((a, b) => a.x - b.x || a.y - b.y);
  if (picked.length !== 3) throw new Error(`[fallen-star act2] Q4 등 걸 집이 셋이 아니다: ${picked.map((e) => `${e.x},${e.y}`).join(" ")}`);
  return picked;
}

function ensureLampQuestSwitches(project: Project): void {
  for (const [id, name] of [[SW_Q4_TAKEN, "B2 Q4: 꺼진 등을 맡았다"], [SW_Q4_DONE, "B2 Q4: 꺼진 등 — 보상"],
    [`${SW_Q4_LAMP}0`, "B2 Q4: 등 1"], [`${SW_Q4_LAMP}1`, "B2 Q4: 등 2"], [`${SW_Q4_LAMP}2`, "B2 Q4: 등 3"]] as const) ensureSwitch(project, id, name);
}

/** 등을 건 집 창에만 켜지는 작은 불(스위치 조건 광원) — 큰 원 하나는 벽 전체가 불난 것처럼 보였다(VQA 1·2차). */
function lampQuestGlowSources(doors: readonly GameEvent[]): Rec[] {
  return doors.flatMap((door, i) => (Q4_WINDOWS[`${door.x},${door.y}`] ?? [{ x: door.x, y: door.y - 1 }]).map((c, k) => ({
    id: `q4_glow_${i}_${k}`, at: c, radius: 1, intensity: 0.85, color: "#ffb050", flicker: true, when: { switchId: `${SW_Q4_LAMP}${i}` },
  })));
}

/** 등 걸기 — 잠긴 문에 퀘스트 페이지 둘을 덧붙인다(add_event_page: 문 그림·발동은 첫 페이지에서 물려받는다). */
function lampQuestDoors(project: Project, exec: Exec, doors: readonly GameEvent[], patrolIds: readonly string[]): void {
  const hub = M(project, FS2_HUB_NIGHT_ID);
  doors.forEach((door, i) => {
    const lamp = `${SW_Q4_LAMP}${i}`;
    // 가장 가까운 순찰병이 문고리 소리에 고개를 든다 — 등을 거는 순간이 통금 속 짧은 긴장으로 읽히게(감독 검수: 순찰병이 반응하지 않았다).
    const watcher = [...patrolIds].sort((a, b) => {
      const ea = hub.events.find((e) => e.id === a), eb = hub.events.find((e) => e.id === b);
      return (ea ? Math.abs(ea.x - door.x) + Math.abs(ea.y - door.y) : 999) - (eb ? Math.abs(eb.x - door.x) + Math.abs(eb.y - door.y) : 999);
    })[0];
    exec(project, "add_event_page", { mapId: FS2_HUB_NIGHT_ID, eventId: door.id, page: {
      id: `${door.id}_q4_hang`, name: "등 걸기", conditions: [sw(SW_Q4_TAKEN)], commands: [
        narrate("문고리에 꺼진 등을 건다."),
        item(FS2_UNLIT_LAMP, -1),
        setSw(lamp),
        se("cc0-se-ors-item-wood-01"),
        ...(watcher ? [emote(watcher, "question", 900), wait(500), narrate("…달그락. 멀리서 손등불 하나가\n이쪽을 훑고 지나간다.")] : []),
        narrate("안에서 누가 문을 가만히 두드린다. 똑, 똑, 똑.\n잠시 뒤, 창 안쪽에 작은 불이 켜진다."),
      ] } });
    exec(project, "add_event_page", { mapId: FS2_HUB_NIGHT_ID, eventId: door.id, page: {
      id: `${door.id}_q4_hung`, name: "등이 걸린 문", conditions: [sw(lamp)], commands: [narrate("문고리에 꺼진 등이 걸려 있다.\n창 안쪽에 촛불 하나가 켜져 있다.")] } });
  });
}

/** 창마다 새는 불빛(계획 그림 royal_rain) — 통금에도 사람 사는 집 창은 희미하게 샌다. 등을 뺏긴 Q4 세 집은 캄캄하다. */
const HUB_WINDOWS: Cell[] = [
  // 창 그림이 있는 칸만(2026-10-29 VQA 2차: 지붕·벽 한가운데 놓인 불빛이 「불난 집」처럼 보였다 — 칸마다 그림을 보고 다시 골랐다).
  { x: 3, y: 8 }, { x: 13, y: 9 }, { x: 23, y: 11 }, { x: 24, y: 11 }, { x: 24, y: 14 },
  { x: 3, y: 29 }, { x: 50, y: 29 }, { x: 36, y: 39 }, { x: 39, y: 40 }, { x: 45, y: 39 },
];
/** Q4 세 집의 창(없으면 문 위 틈). 문 칸 → 불이 들 칸. */
const Q4_WINDOWS: Record<string, Cell[]> = {
  "31,31": [{ x: 30, y: 28 }, { x: 32, y: 28 }],   // 약방 — 창 둘
  "4,20": [{ x: 4, y: 19 }],                       // 별지기 할아버지 댁 — 창이 없는 벽, 문 위 틈
  "32,20": [{ x: 32, y: 19 }],                     // 리사네 집 — 벽돌 벽, 문 위 틈
};

/** 제1막 광장 이벤트의 걷기 칩을 그대로 쓴다(새 사람 그림 금지). */
function hubChip(project: Project, hubId: string, eventId: string): { textureKey: string; characterIndex: number } {
  const ev = M(project, hubId).events.find((e) => e.id === eventId);
  const g = ev?.pages?.[0]?.graphic as { sprite?: { id?: string }; pattern?: number } | undefined;
  if (!g?.sprite?.id || typeof g.pattern !== "number") throw new Error(`[fallen-star act2] 칩을 못 찾음: ${eventId}`);
  return { textureKey: g.sprite.id, characterIndex: decodeCharsetFrameIndex(g.pattern).characterIndex };
}

function curfewHub(project: Project, exec: Exec, hubId: string): void {
  for (const [id, name] of [[SW_SPOON, "B2: 토비의 은수저"], [SW_CARRIAGE, "B2: 마르타 — 쇠 마차 북문으로"], [SW_MIRE, "B2: 미레 — 우물 길"]] as const) ensureSwitch(project, id, name);
  exec(project, "upsert_troop", { troop: {
    id: FS2_PATROL_TROOP, name: "순찰병 2인조", enemyIds: [FS2_WATCHMAN, FS2_WATCHMAN],
    // 밤 광장 싸움 — 들판 그림(맵 battleBackground)에 밤 겹(남색·별)을 덮는다. 낮 올리브 들판으로 뜨던 문제(VQA 2차).
    backdropLayers: NIGHT_LAYERS,
  } });
  // 점령된 밤의 광장은 「필드」다 — 마을 판정이면 보이는 적을 거절한다(set_map_properties mapRole).
  exec(project, "set_map_properties", { mapId: FS2_HUB_NIGHT_ID, mapRole: "field", battleBackground: "battle-scenery-plains" });
  PATROLS.forEach((p, i) => {
    exec(project, "place_field_enemy", {
      mapId: FS2_HUB_NIGHT_ID, x: p.at.x, y: p.at.y, troopId: FS2_PATROL_TROOP, behavior: "chase",
      patrol: { length: p.length, axis: p.axis }, sightRange: 6, vision: "cone", pace: "normal", approachStyle: "dash",
      // 순찰병 칩(1막 성문 경비) — 기사 칩이 아니다. 이기면 그 2인조는 사라진다(부활 없음).
      graphic: WATCHMAN_CHIP, alert: "exclamation", respawnSec: 0, clearSwitchId: `sw_fs2_patrol_${i}_down`,
      // 지면 광장 입구(사다리 뚜껑 문)에서 다시 — 타이틀로 내쫓지 않는다(독립 판정: 통금 순찰에 지고 1막부터 다시).
      checkpointOnEntry: true,
    });
  });
  // 남색 밤(계획 그림 royal_fall·royal_rain) — 검은 막이 아니라 푸른 막. 길은 어둡고, 창마다 불빛이 조금씩 샌다.
  // 주민이 선 문간마다 작은 등잔. 등을 뺏긴 Q4 세 집 창만 캄캄하다(등을 걸면 켜진다 — lampQuestDoors).
  // 순찰병 손등불 — 순찰 2인조를 따라다니는 불빛. 「손등불만 흔들린다」는데 등불이 없었다(VQA 1차).
  const patrolIds = M(project, FS2_HUB_NIGHT_ID).events.filter((e) => JSON.stringify(e.pages ?? []).includes(`"troopId":"${FS2_PATROL_TROOP}"`)).map((e) => e.id);
  if (patrolIds.length < PATROLS.length) throw new Error(`[fallen-star act2] 순찰병 이벤트를 못 찾았다(${patrolIds.length})`);
  ensureLampQuestSwitches(project);
  const lampDoors = lampQuestPickDoors(project, hubId);
  exec(project, "set_lighting_volume", {
    mapId: FS2_HUB_NIGHT_ID, applyMode: "map", ambient: 0.78, color: "#0f1a4c",
    sources: [
      { id: "lamp", at: { kind: "player" }, radius: 3, intensity: 0.45, color: "#9fb4ff" },
      ...[MIRE_AT, TOBY_AT, MARTA_AT].map((c, i) => ({ id: `crack${i}`, at: { x: c.x, y: c.y - 1 }, radius: 1.5, intensity: 0.7, color: "#ffc070", flicker: true })),
      ...HUB_WINDOWS.map((c, i) => ({ id: `window${i}`, at: c, radius: 1, intensity: 0.75, color: "#ffb050" })),
      ...patrolIds.map((eventId, i) => ({ id: `patrol_lamp${i}`, at: { eventId }, radius: 2.2, intensity: 0.75, color: "#ffc070", flicker: true })),
      // 뚜껑 문 골목의 출구 틈(한 칸) — 불빛이 새어 나와 보이게(엘레나가 도착 때 이 불빛을 짚는다).
      { id: "alley_gap", at: { x: HUB_ALLEY_GAP.x, y: HUB_ALLEY_GAP.y }, radius: 2, intensity: 0.75, color: "#ffc070", flicker: true },
      // 등을 건 집 창 — 그 집 스위치가 켜져야 켜진다(when).
      ...lampQuestGlowSources(lampDoors),
    ],
  });
  const mire = hubChip(project, hubId, "ev_fs_baker");
  const toby = hubChip(project, hubId, "ev_fs_kid");
  exec(project, "place_npc", {
    mapId: FS2_HUB_NIGHT_ID, id: "ev_fs2_night_mire", name: MIRE, x: MIRE_AT.x, y: MIRE_AT.y, movement: "fixed", graphic: mire,
    pages: [
      { name: "문틈", commands: [
        say(MIRE, "쉿, 너희구나.\n리노가 빵은 잘 넣어 줬니?"),
        say(KAEL, "네. 이가 나갈 뻔했어요.\n덕분에 나왔어요."),
        say(MIRE, "천문대 정문은 기사들이 지키고 있어.\n장터 한가운데 우물로 가렴."),
        say(MIRE, "우물 안쪽 사다리가\n천문대 서고 밑까지 이어져 있단다."),
        setSw(SW_MIRE),
      ] },
      // 잔 일 Q4 「꺼진 등」 — 기사들이 거둬 간 집집 등을 몰래 문고리에 다시 건다(계획 4-6).
      { name: "문틈(다시)·꺼진 등", conditions: [sw(SW_MIRE)], commands: [
        say(MIRE, "우물로 가렴. 등불 든 순찰병 앞으론 가지 말고."),
        say(MIRE, "하나만 더 부탁하자.\n기사들이 집집 등을 죄다 거둬 갔어."),
        say(MIRE, "이 등 셋, 문고리에 몰래 걸어 줄래?\n불은 안 켜도 돼. 걸려만 있으면 다들 알아."),
        say(MIRE, "서쪽 끝 별지기 할아버지 댁,\n장터 옆 약방, 천문대 곁 리사네 집."),
        say(MIRE, "셋 다 창이 캄캄하단다.\n등을 뺏긴 집이거든."),
        { kind: "choices", prompt: "등을 맡을까?", options: [
          { text: "맡는다", branch: [
            se("cc0-se-osx-bell-01"), item(FS2_UNLIT_LAMP, 3),
            narrate("「꺼진 등」 3개를 받았다.\n별지기 할아버지 댁, 약방, 리사네 집\n문고리에 걸자.", { context: "system" }),
            setSw(SW_Q4_TAKEN),
          ] },
          { text: "지금은 못 한다", branch: [say(MIRE, "그래, 너희부터 살아야지.")] },
        ] } as unknown as Command,
      ] },
      { name: "꺼진 등(진행)", conditions: [sw(SW_Q4_TAKEN)], commands: [say(MIRE, "별지기 할아버지 댁, 약방, 리사네 집.\n셋 다 걸고 다시 오렴. 순찰병한테 들키지 말고.")] },
      { name: "꺼진 등(다 걸었다)", conditions: [sw(`${SW_Q4_LAMP}0`), sw(`${SW_Q4_LAMP}1`), sw(`${SW_Q4_LAMP}2`)], commands: [
        say(MIRE, "…봤어. 캄캄하던 창에 불이 들었더라.\n다들 알아들은 게야."),
        say(MIRE, "이거 가져가. 우리 토마가\n숨겨 둔 반죽으로 구운 거야."),
        se("cc0-se-osx-bell-01"), item("fs_bread_starlight", 2),
        narrate("「별빛빵」 2개를 받았다.", { context: "system" }),
        setSw(SW_Q4_DONE),
      ] },
      { name: "꺼진 등(뒤)", conditions: [sw(SW_Q4_DONE)], commands: [say(MIRE, "아침 되면 저 등부터 켜야지. 꼭 돌아오렴.")] },
    ],
  });
  lampQuestDoors(project, exec, lampDoors, patrolIds);
  exec(project, "place_npc", {
    mapId: FS2_HUB_NIGHT_ID, id: "ev_fs2_night_toby", name: TOBY, x: TOBY_AT.x, y: TOBY_AT.y, movement: "fixed", graphic: toby,
    pages: [
      { name: "기둥 뒤", commands: [
        say(TOBY, "형! 여기, 여기."),
        say(TOBY, "형, 이거. 은수저.\n이번엔 말하고 가져가는 거야. 형한테."),
        se("cc0-se-osx-bell-01"),
        item(FS_SILVER_SPOON, 1),
        narrate("「은수저」를 받았다.", { context: "system" }),
        say(TOBY, "별한테 줄 선물. 이번엔 형이 갖다 줘."),
        say(KAEL, "응. 꼭 전할게."),
        setSw(SW_SPOON),
      ] },
      { name: "기둥 뒤(다시)", conditions: [sw(SW_SPOON)], commands: [say(TOBY, "엄마가 깨기 전에 들어가야 해. 형도 조심해.")] },
    ],
  });
  exec(project, "place_npc", {
    mapId: FS2_HUB_NIGHT_ID, id: "ev_fs2_night_marta", name: MARTA, x: MARTA_AT.x, y: MARTA_AT.y, movement: "fixed",
    graphic: { textureKey: "tex_easyrpg_charset_people1", characterIndex: 5 },
    pages: [
      { name: "여관 문간", commands: [
        say(MARTA, "새벽녘에 발렌이 쇠 마차를 몰고\n북문으로 나가더라고요."),
        say(MARTA, "마차 창에 은빛 머리카락이 보였어요.\n…창을 두드리더라고요. 세 번."),
        say(KAEL, "세 번?"),
        say(ELENA, "…「달의 아이」 얘기랑 같아."),
        setSw(SW_CARRIAGE),
      ] },
      { name: "여관 문간(다시)", conditions: [sw(SW_CARRIAGE)], commands: [say(MARTA, "북문엔 오늘 밤 기사가 두 배로 섰어요.\n하넬 선생님부터 찾아가 봐요.")] },
    ],
  });
}

// ════════════════════════════════════════════════════════════════════
// 6. B3 승강구로 들어간 천문대 — 광장 우물 → 서고 밑 승강구 → (1막 승강 장치를 거꾸로) 천문대, 하넬
// ════════════════════════════════════════════════════════════════════

export const FS2_SHAFT_ID = "fs2_well_shaft";
export const FS2_OBS_NIGHT_ID = "fs2_obs_night";
const SW_HANEL = "sw_fs2_hanel_told";
const HANEL = "천문대장 하넬";
/** 광장 우물(2×2 그림의 아랫줄) — 앞(y29)에서 위를 보고 조사. */
const WELL: Cell[] = [{ x: 40, y: 28 }, { x: 41, y: 28 }];
const WELL_FRONT: Cell = { x: 40, y: 29 };
/** 우물 사다리로 올라와 서는 칸 — 우물(y28)에서 두 칸 떨어져 곁 조사 보조가 우물을 잡지 않는다. */
const WELL_CLIMB_LAND: Cell = { x: 40, y: 30 };
// 우물 밑 갱도 — 옛 12×9 승강구(R1)를 그대로 두고 방 다섯을 더했다(wellShaftRooms.ts · 중간 보스 wellBeast.ts, 2026-11-09).
// 옛 방(R1) 좌표 — wellShaftRooms.ts WELL 과 같아야 한다(observatoryNight 가 확인한다).
const SHAFT = { ladder: { x: 4, y: 2 } as Cell, ladderUse: { x: 4, y: 3 } as Cell, arrive: { x: 4, y: 4 } as Cell, lift: { x: 42, y: 23 } as Cell };
/** 천문대 서쪽 서고 — 제1막 승강 장치가 올라오던 칸(3,19), 하넬은 서고 탁자 곁. */
// 하넬은 서고(맵 맨 아래 줄)가 아니라 둥근 지붕 아래 망원경 곁 — 서고에서 이야기하면 흉상 대화창(늘 아래)이
// 하넬과 일행을 통째로 가렸다(첫 플레이 2026-11-01). 승강 장치로 오르면 서고에서 부르는 소리만 듣고 위로 걸어 올라간다.
const OBS = { lift: { x: 3, y: 19 } as Cell, hanel: { x: 17, y: 13 } as Cell, door: { x: 15, y: 22 } as Cell };

function observatoryNight(project: Project, exec: Exec, obsId: string): void {
  ensureSwitch(project, SW_HANEL, "B3: 하넬 — 세린·인장");
  // 우물 밑 승강구 — 서고 지하. 쇠 사다리로 우물과, 승강 장치로 천문대와 잇는다.
  for (const k of ["ladder", "ladderUse", "arrive", "lift"] as const) {
    if (WELL_PLAN[k].x !== SHAFT[k].x || WELL_PLAN[k].y !== SHAFT[k].y) throw new Error(`[fallen-star act2] 우물 밑 ${k} 좌표가 평면(${JSON.stringify(WELL_PLAN[k])})과 다르다`);
  }
  // 옛 상수도 — 물길이 방의 주인이다(바닥의 30%). 버들항 지하 수도교 키트를 칸 그대로 깐다(배치 검사·도달성은 도구가 한다).
  exec(project, "create_map", { id: FS2_SHAFT_ID, name: "우물 밑 · 옛 상수도", width: WELL_SHAFT_LAYOUT.map.w, height: WELL_SHAFT_LAYOUT.map.h, tilesetId: WELL_SHAFT_TILESET });
  exec(project, "lay_dungeon_layout", { mapId: FS2_SHAFT_ID, name: "우물 밑 · 옛 상수도", layout: JSON.parse(JSON.stringify(WELL_SHAFT_LAYOUT)) });
  // 우물에서 내려오는 계단 — 어두운 벽 속으로 오르는 옛 상수도 계단(오너 위임 허용 2026-11-10, Discord 1569382832202186955). 가운데 줄이 걷는 칸, 맨 아래가 착지.
  for (const b of WELL_SHAFT_BRIDGES) exec(project, "stamp_object", { objectId: "kit:beodeul_city/bd-wellboss-bridge-ew", mapId: FS2_SHAFT_ID, x: b.x, y: b.y });
  exec(project, "stamp_object", { objectId: "kit:beodeul_city/bd-wellboss-stairs-up", mapId: FS2_SHAFT_ID, x: SHAFT.ladder.x - 1, y: SHAFT.ladder.y - 2 });
  exec(project, "set_lighting_volume", {
    mapId: FS2_SHAFT_ID, ambient: 0.55, color: "#0b0f1a", applyMode: "map",
    sources: [
      // 승강 발판 — 위(천문대)에서 새는 푸른 별빛. 발판이 어둠에 묻혀 안 보였다(2026-10-29 결함 목록).
      { id: "lift", at: { x: SHAFT.lift.x + 1, y: SHAFT.lift.y + 1 }, radius: 2.5, intensity: 0.7, color: "#9fb8ff" },
      ...WELL_SHAFT_LIGHTS],
  });
  const shaft = M(project, FS2_SHAFT_ID);
  (shaft as unknown as Rec).bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-mys-002" };

  // 천문대 · 연금의 밤 — 같은 방, 사람·연출 없이(문만 남기면 서고 승강 칸의 옛 이동 이벤트가 잠긴 문이 된다 — 다 비운다).
  exec(project, "duplicate_map", { mapId: obsId, id: FS2_OBS_NIGHT_ID, name: "별빛 천문대 · 연금의 밤", events: "none" });
  const obs = M(project, FS2_OBS_NIGHT_ID);
  (obs as unknown as Rec).bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-mys-002" };
  exec(project, "set_lighting_volume", {
    mapId: FS2_OBS_NIGHT_ID, ambient: 0.55, color: "#0c1230", applyMode: "map",
    sources: [
      { id: "slit", at: { x: 15, y: 4 }, radius: 5, intensity: 0.6, color: "#9fb8ff" },
      { id: "lamp", at: { x: OBS.hanel.x, y: OBS.hanel.y - 1 }, radius: 3, intensity: 0.9, color: "#ffc070", flicker: true },
      // 승강 우리(도착 칸) 작은 청백 점광 — ambient 0.55 는 플레이어 존재 빛(minAmbient 0.6) 아래라 내리자마자
      // 파티와 우리가 어둠에 묻혔다(fs-vqa-fix-all). 밤 분위기는 그대로 두고 내린 자리만 보인다.
      { id: "lift", at: { x: OBS.lift.x, y: OBS.lift.y - 1 }, radius: 2.5, intensity: 0.8, color: "#cfe0ff" },
    ],
  });

  // 우물 → 승강구, 승강구 사다리 → 우물.
  WELL.forEach((c, i) => {
    const id = `ev_fs2_well_${i}`;
    addEv(project, FS2_HUB_NIGHT_ID, id, "광장 우물", c, [
      page(`${id}_p`, "우물", [], [narrate("깊은 우물이다. 바닥이 안 보인다.")]),
      page(`${id}_down`, "사다리", [sw(SW_MIRE)], [
        narrate("우물 안쪽 벽에 쇠 사다리가 박혀 있다.\n미레 아주머니 말대로다."),
        se("cc0-se-osx-tools-02"),
        transfer(FS2_SHAFT_ID, SHAFT.arrive, "down"),
      ]),
    ]);
  });
  // 사다리는 위로 걸어 들어가면 오른다(접촉) — 조사형이면 착지(4,4)에서 대사를 넘기던 Enter 를 엔진 곁 조사 보조
  // (nearbyActionTarget)가 등 뒤 사다리로 잡아 마을로 튕겨 냈다(fs-vqa-well D1, 2026-11-10).
  // 올라가면 우물 앞 한 칸 아래(40,30)에 선다 — 우물 앞(40,29)이면 같은 보조가 등 뒤 우물을 잡아 도로 내려갔다.
  if (!walkSteps(project, M(project, FS2_HUB_NIGHT_ID), WELL_FRONT).has(`${WELL_CLIMB_LAND.x},${WELL_CLIMB_LAND.y}`)) throw new Error("[fallen-star act2] 우물에서 올라와 설 칸(40,30)을 걸을 수 없다");
  addEv(project, FS2_SHAFT_ID, "ev_fs2_shaft_ladder", "우물로 오르는 사다리", SHAFT.ladderUse, [
    page("ev_fs2_shaft_ladder_p", "사다리", [], [narrate("사다리를 타고 우물 위로 올라간다."), transfer(FS2_HUB_NIGHT_ID, WELL_CLIMB_LAND, "down")],
      { priority: "same", trigger: { kind: "playerTouch" } }),
  ]);
  // 1막 지하 4층에서 탔던 승강 장치를 이번엔 서고 밑에서 탄다 — 오르면 천문대 서고, 내려오면 다시 여기.
  // 양쪽 다 도착 칸이 발판 위라, 밟으면 타는 방식이면 걸어 나가다 도로 탄다(QA 2026-10-26) — 발판 위에서 조사해야 탄다.
  // 오르는 거리 3칸 — 5칸이면 발판이 천장 벽을 다 넘어 맵 위 끝까지 솟았다(VQA: 승강기가 벽 위로 떠오른다). 짧게 올라가 어두워진다.
  exec(project, "place_lift", {
    mapId: FS2_SHAFT_ID, x: SHAFT.lift.x, y: SHAFT.lift.y, direction: "up", distance: 3, trigger: "action", text: "승강 장치에 올라탄다. 위는 천문대 서고다.",
    toMapId: FS2_OBS_NIGHT_ID, toX: OBS.lift.x, toY: OBS.lift.y, toDirection: "right",
    // 발판 자리는 바닥 쇠 격자 조각(2×2)이 표시한다 — 천문대 칩셋과 달라 발판 그림을 옮겨 칠하지 않는다.
  });
  exec(project, "place_lift", {
    mapId: FS2_OBS_NIGHT_ID, x: OBS.lift.x, y: OBS.lift.y, direction: "down", distance: 3, trigger: "action", text: "승강 장치를 타고 서고 밑으로 내려간다.",
    toMapId: FS2_SHAFT_ID, toX: SHAFT.lift.x, toY: SHAFT.lift.y, toDirection: "down",
  });
  // 우물 밑 갱도 곁가지 — 고패·금 간 벽·비문·상자와 중간 보스(이야기 길 밖). 지면 수문 앞방 승강 발판 곁(쉼터 결정 앞)으로 물러난다 —
  // 착지(4,4)로 물러나면 66걸음을 다시 걸어야 했다(fs-vqa-obs, 승강 장치를 수문 앞방으로 옮기면서).
  applyFallenWellBeast(project, exec, FS2_SHAFT_ID, { mapId: FS2_SHAFT_ID, at: { x: SHAFT.lift.x + 2, y: SHAFT.lift.y + 1 } });
  // 정문 — 연금 중. 기사가 지킨다.
  addEv(project, FS2_OBS_NIGHT_ID, "ev_fs2_obs_door", "천문대 정문", OBS.door, [
    page("ev_fs2_obs_door_p", "정문", [], [narrate("문 밖에서 쇠 장화 소리가 오간다.\n정문으로는 못 나간다.")], { trigger: { kind: "playerTouch" } }),
  ]);
  // 하넬 — 서고 탁자 곁. 처음 올라오면 한 번 이야기한다.
  const hanelChip = { textureKey: "", characterIndex: 0 };
  const hubHanel = Object.values(project.maps).flatMap((m) => m.events).find((e) => e.id === "ev_fs_hanel");
  const hg = hubHanel?.pages?.[0]?.graphic as { sprite?: { id?: string }; pattern?: number } | undefined;
  if (!hg?.sprite?.id || typeof hg.pattern !== "number") throw new Error("[fallen-star act2] 하넬 칩이 없다");
  hanelChip.textureKey = hg.sprite.id; hanelChip.characterIndex = decodeCharsetFrameIndex(hg.pattern).characterIndex;
  const talk: Command[] = [
    cutBegin(),
    emote("ev_fs2_obs_hanel", "exclamation", 700),
    say(HANEL, "…밑으로 올 줄 알았다.\n정문으로 왔으면 혼쭐을 냈을 게다."),
    say(ELENA, "선생님! 이리스가…"),
    say(HANEL, "안다. 발렌이 쇠 마차에 태워 북쪽으로 데려갔다."),
    say(HANEL, "서른 해 전, 둘째 아이에게 대답한 건\n숲에 드나들던 젊은 것 셋이었다.\n나, 브람… 그리고 세린."),
    say(HANEL, "세린은 나보다 별 이름을 잘 외웠다.\n대답하자고 먼저 말한 것도 세린이었지."),
    say(KAEL, "그다음은요?"),
    emote("ev_fs2_obs_hanel", "ellipsis", 900),
    { kind: "fork", condition: { kind: "item", itemId: FS_KEEPER_SEAL, present: true }, then: [
      say(HANEL, "숲 지하에서 별지기 인장을 주웠다지.\n그게 하늘탑 두 번째 렌즈를 여는 열쇠다."),
    ], else: [
      say(HANEL, "내 인장을 가져가거라.\n하늘탑 두 번째 렌즈를 여는 열쇠다."),
      se("cc0-se-osx-bell-01"),
      item(FS_KEEPER_SEAL, 1),
      narrate("「별지기 인장」을 받았다.", { context: "system" }),
    ] } as unknown as Command,
    say(HANEL, "그 인장을 들고 탑으로 가거라.\n나머지 이야기는… 거기서 내 입으로 하마."),
    say(KAEL, "선생님, 또 숙제예요?"),
    say(HANEL, "이번엔 내 숙제다."),
    say(HANEL, "북문은 기사들이 막았다. 로한을 찾아가거라.\n대장간 뒷문은 아무도 안 지킨다."),
    wellBeastHanelLine(HANEL),
    setSw(SW_HANEL),
    cutLabel(),
    cutEnd(),
  ];
  addEv(project, FS2_OBS_NIGHT_ID, "ev_fs2_obs_hanel", HANEL, OBS.hanel, [
    page("ev_fs2_obs_hanel_p", "하넬(연금)", [], talk, { graphic: chip(hanelChip.textureKey, hanelChip.characterIndex, "left") }),
    page("ev_fs2_obs_hanel_after", "하넬(뒤)", [sw(SW_HANEL)], [wellBeastHanelLine(HANEL), say(HANEL, "가거라. 별 이름은 잊지 말고.")], { graphic: chip(hanelChip.textureKey, hanelChip.characterIndex, "left") }),
  ]);
  // 처음 올라오면 하넬이 먼저 부른다(승강 장치 도착 뒤 한 번).
  addEv(project, FS2_OBS_NIGHT_ID, "ev_fs2_obs_call", "하넬이 부른다", { x: 0, y: 0 }, [
    page("ev_fs2_obs_call_wait", "대기", [], [], { priority: "below" }),
    page("ev_fs2_obs_call_run", "부른다", [sw(SW_HANEL, false)], [
      wait(400),
      // 발판에서 한 걸음 내려선다 — 도착 칸이 승강 발판(조사로 탄다)이라, 대사를 넘기는 Enter 가 승강 장치를 다시 태웠다
      // (첫 플레이 검수 2026-10-31: 몇 번씩 오르내렸다).
      route("@player", [{ kind: "move", dir: "right" }, { kind: "turn", dir: "up" }]),
      say(HANEL, "거기 누구냐. …카엘이냐?"),
      say(HANEL, "쉿. 서고 소리는 문밖까지 샌다.\n위로 올라오너라. 망원경 곁이다."),
      { kind: "setSelfSwitch", key: "A", value: true } as unknown as Command,
    ], { trigger: { kind: "auto" } }),
    page("ev_fs2_obs_call_done", "끝", [{ kind: "selfSwitch", key: "A", value: true } as unknown as Condition], [], { priority: "below" }),
  ]);
}

// ════════════════════════════════════════════════════════════════════
// 7. B4 로한의 창, 북문 — 대장간(뒷문) → 로한의 창·새라 소식 → 성벽 개구멍(브람) → 북쪽 숲 어귀
// ════════════════════════════════════════════════════════════════════

export const FS2_SMITHY_ID = "fs2_smithy_night";
export const FS2_ROHAN_SPEAR = "equip_fs2_rohan_spear";
const SW_ROHAN = "sw_fs2_rohan_spear";
const SW_BRAM = "sw_fs2_bram_hole";
/** B4 추격 — 개구멍을 빠지는 순간 등불에 들킨다(경보), 숲 가장자리 브람에게 닿으면 기사들이 돌아선다(끝). */
const SW_B4_ALARM = "sw_fs2_b4_alarm";
const SW_B4_EDGE = "sw_fs2_b4_forest_edge";
/** 브람이 개구멍으로 먼저 빠져나갔다(광장에서 사라진다). */
const SW_B4_BRAM_OUT = "sw_fs2_b4_bram_out";
/** 숲 가장자리에서 등불들이 멈춘 뒤 물러나 사라졌다. */
const SW_B4_GONE = "sw_fs2_b4_watch_gone";
/** 숲 어귀에서 들켰다(외침 컷 한 번) · 순찰병들이 움직이기 시작했다(외침 컷 끝 — 붙잡혔다 다시 나오면 이미 켜져 있다). */
const SW_B4_SPOTTED = "sw_fs2_b4_spotted";
const SW_B4_RUN = "sw_fs2_b4_run";
const SW_B4_BRAM_FOREST = "sw_fs2_b4_bram_forest";
const ROHAN = "대장장이 로한";
const BRAM = "숲지기 브람";
/** 광장 → 대장간 문(1막 문 칸) · 대장간 안 문 칸·로한 자리. */
const SMITHY = { hubDoor: { x: 29, y: 42 } as Cell, hubFront: { x: 29, y: 43 } as Cell, door: { x: 7, y: 10 } as Cell, arrive: { x: 7, y: 9 } as Cell, rohan: { x: 10, y: 6 } as Cell };
/** 북쪽 성벽 개구멍 — 광장 북쪽 돌바닥(38,16)에서 위를 보고 조사. 브람이 그 곁(39,16)에 숨어 있다. */
const HOLE = { wall: { x: 38, y: 15 } as Cell, front: { x: 38, y: 16 } as Cell, bram: { x: 39, y: 16 } as Cell, rubble: { x: 40, y: 16 } as Cell };
/** 버들항 장소 · 돌무더기 — 브람이 빼낸 돌을 내려놓는 자리. */
const HOLE_RUBBLE = 26720;
/** 버들항 장소 · 벽 아치(어두운 아치 윗부분) 왼쪽·오른쪽 칸 — 개구멍 그림. */
const HOLE_ARCH = [26572, 26573] as const;

/** 북쪽 숲 어귀·재의 들판(B5 가 이어 짓는다). 만든 맵 id 는 결과에서 받는다. */
export const FS2_NORTH_ROUTE: { mapIds: string[]; entry: Cell; entries: Cell[]; treeline: number } = { mapIds: [], entry: { x: 0, y: 0 }, entries: [], treeline: 0 };
/** B4 추격 장면 좌표(체크포인트·QA 용). */
export const FS2_B4: { edge: Cell[]; knights: Cell[]; bram: Cell; patrols: { id: string; at: Cell; waypoints: Cell[] }[] } = { edge: [], knights: [], bram: { x: 0, y: 0 }, patrols: [] };

function northGate(project: Project, exec: Exec, smithyId: string): void {
  for (const [id, name] of [[SW_ROHAN, "B4: 로한의 창"], [SW_BRAM, "B4: 브람 — 개구멍"], [SW_B4_ALARM, "B4: 개구멍 — 들켰다"], [SW_B4_EDGE, "B4: 숲 가장자리 — 브람의 고백"], [SW_B4_BRAM_OUT, "B4: 브람이 먼저 빠져나감"], [SW_B4_GONE, "B4: 등불들이 물러남"], [SW_B4_SPOTTED, "B4: 숲 어귀에서 들켰다"], [SW_B4_RUN, "B4: 순찰병들이 움직인다"], [SW_B4_BRAM_FOREST, "B4: 브람이 숲으로 돌아감"]] as const) ensureSwitch(project, id, name);
  exec(project, "upsert_equipment", { equipment: {
    id: FS2_ROHAN_SPEAR, name: "로한의 별쇠 창", slot: "weapon", price: 0, iconResourceId: "cc0-jetrel-bronze-sword", imageResourceId: "cc0-jetrel-bronze-sword",
    description: "공격 40, 상대의 회피를 무시한다.\n로한이 「네가 쓸 몫」으로 벼려 둔 별쇠 창.\n자루 무늬가 새라의 창과 같다.",
    statBonuses: { attack: 40, defense: 0, mind: 0, agility: 2 }, equippableActorIds: ["actor_hero", "actor_fs2_sarah"], equippableClassIds: ["class_hero", "class_guardian", "class_fs2_lancer"],
    attackElementIds: ["spear"], effectFlags: { ignoreDodge: true },
  } });
  // 대장간 · 통금의 밤 — 같은 방, 사람 없이. 문은 밤 광장으로.
  exec(project, "duplicate_map", { mapId: smithyId, id: FS2_SMITHY_ID, name: "로한의 대장간 · 통금의 밤", events: "none" });
  exec(project, "set_lighting_volume", {
    mapId: FS2_SMITHY_ID, ambient: 0.45, color: "#1a1020", applyMode: "map",
    sources: [{ id: "forge", at: { x: 18, y: 4 }, radius: 5, intensity: 0.9, color: "#ff9050", flicker: true }],
  });
  // 북쪽 숲 어귀 → 재의 들판 — 성벽 개구멍에서 이벤트로 들여보낸다(linkFrom:false, 성벽을 허물지 않는다).
  const route = exec(project, "author_forest_route", {
    // 첫 장은 숲 어귀(성벽 밑 풀밭 → 나무 벽 틈으로 숲길, B4 추격 무대), 둘째 장은 트인 들판(재의 들판, B5 가 다시 칠한다).
    fromMapId: FS2_HUB_NIGHT_ID, side: "north", count: 2, terrains: ["edge", "field"], linkFrom: false,
    names: ["북쪽 숲 어귀", "재의 들판"], moods: ["dark", "fog"], seed: 211,
  }) as { maps?: { mapId: string; entry: Cell; exit: Cell | null; treeline?: number }[] } | undefined;
  const maps = route?.maps ?? [];
  if (maps.length !== 2) throw new Error("[fallen-star act2] 북쪽 들판이 두 장이 아니다");
  const { wallY } = reshapeForestEdge(project, maps[0]!.mapId, maps[0]!.entry, maps[0]!.exit);
  FS2_NORTH_ROUTE.mapIds = maps.map((m) => m.mapId);
  FS2_NORTH_ROUTE.entry = maps[0]!.entry;
  FS2_NORTH_ROUTE.entries = maps.map((m) => m.entry);
  // 풀밭 첫 줄 — 그 위(wallY)가 나무 벽 틈 어귀 줄.
  FS2_NORTH_ROUTE.treeline = wallY + 1;
}

function northGateEvents(project: Project, exec: Exec): void {
  // 광장 대장간 문 — 하넬을 만난 뒤엔 뒷문이 열려 있다.
  const hub = M(project, FS2_HUB_NIGHT_ID);
  const door = hub.events.find((e) => e.x === SMITHY.hubDoor.x && e.y === SMITHY.hubDoor.y);
  if (!door?.pages?.length) throw new Error("[fallen-star act2] 대장간 문이 없다");
  exec(project, "add_event_page", { mapId: FS2_HUB_NIGHT_ID, eventId: door.id, page: {
    id: `${door.id}_fs2_open`, name: "뒷문(열림)", conditions: [sw(SW_HANEL)],
    commands: [narrate("대장간 뒷문이 살짝 열려 있다."), transfer(FS2_SMITHY_ID, SMITHY.arrive, "up")] } });
  addEv(project, FS2_SMITHY_ID, "ev_fs2_smithy_door", "대장간 문", SMITHY.door, [
    page("ev_fs2_smithy_door_p", "문", [], [transfer(FS2_HUB_NIGHT_ID, SMITHY.hubFront, "down")], { trigger: { kind: "playerTouch" } }),
  ]);
  const rohanChip = hubChipAny(project, "ev_fs_smith");
  addEv(project, FS2_SMITHY_ID, "ev_fs2_smithy_rohan", ROHAN, SMITHY.rohan, [
    page("ev_fs2_smithy_rohan_p", "로한(창)", [], [
      cutBegin(),
      say(ROHAN, "왔구나. 하넬이 보낼 줄 알았다."),
      say(ROHAN, "약속한 몫이다. 별쇠를 섞었다."),
      se("cc0-se-orp-battle-sword-unsheathe"),
      { kind: "changeEquipment", actorId: "actor_hero", slot: "weapon", equipmentId: FS2_ROHAN_SPEAR } as unknown as Command,
      narrate("카엘이 「로한의 별쇠 창」을 받아 든다.", { context: "system" }),
      say(KAEL, "아저씨, 이거… 자루 무늬가 특이해요."),
      say(ROHAN, "딸년 새라 창이랑 같은 무늬다.\n심문회 견습 창기사가 돼서\n지금 북방 관문 요새에 있지."),
      say(ROHAN, "…그 애를 보거든, 고개 들라고 해라."),
      say(ROHAN, "북문은 막혔다. 장터 북쪽 성벽 밑에서\n브람이 기다린다."),
      setSw(SW_ROHAN),
      cutLabel(),
      cutEnd(),
    ], { graphic: chip(rohanChip.textureKey, rohanChip.characterIndex, "down") }),
    page("ev_fs2_smithy_rohan_after", "로한(뒤)", [sw(SW_ROHAN)], [say(ROHAN, "창끝 내리지 마라. 사람 말고, 앞길을 겨눠.")], { graphic: chip(rohanChip.textureKey, rohanChip.characterIndex, "down") }),
  ]);
  // 개구멍 앞(38,16)·브람 자리(39,16)를 3×3 덤불 그림(37~39, 16~18)이 통째로 막아 닿을 길이 없었다(2026-10-29 결함 목록, 진행 불가).
  // 덤불 윗층만 걷어 성벽 밑 풀밭을 연다 — 남쪽(37~38,19)에서 걸어 들어간다. 좌우 사이프러스는 남겨 그늘진 틈으로 보이게.
  exec(project, "paint_tiles", { mapId: FS2_HUB_NIGHT_ID, layer: "3", mode: "rect", tile: -1, from: { x: 37, y: 16 }, to: { x: 39, y: 18 } });
  if (!walkSteps(project, M(project, FS2_HUB_NIGHT_ID), WELL_FRONT).has(`${HOLE.front.x},${HOLE.front.y}`)) throw new Error("[fallen-star act2] 개구멍 앞 칸에 닿을 수 없다");
  // 브람 — 성벽 밑 그늘. 로한을 만난 뒤에만 나타나 개구멍을 연다.
  const bramChip = hubChipAny(project, "ev_fs_bram");
  addEv(project, FS2_HUB_NIGHT_ID, "ev_fs2_hub_bram", BRAM, HOLE.bram, [
    page("ev_fs2_hub_bram_none", "없음", [], [], { priority: "below" }),
    page("ev_fs2_hub_bram_p", "브람", [sw(SW_ROHAN)], [
      say(BRAM, "쉿. 여기다, 꼬마들."),
      say(BRAM, "이 돌 하나가 쑥 빠진다. 서른 해 전에\n내가 헐겁게 해 둔 거다. 그때도 밤이었지."),
      say(BRAM, "성벽 밖은 순찰병들이 등불 들고 돈다.\n숲에 들어서기 전엔 멈추지 마라."),
      setSw(SW_BRAM),
    ], { graphic: chip(bramChip.textureKey, bramChip.characterIndex, "left") }),
    page("ev_fs2_hub_bram_after", "브람(뒤)", [sw(SW_BRAM)], [say(BRAM, "숲까지. 멈추지 마라.")], { graphic: chip(bramChip.textureKey, bramChip.characterIndex, "left") }),
    page("ev_fs2_hub_bram_gone", "브람(숲으로)", [sw(SW_B4_BRAM_OUT)], [], { priority: "below", graphic: { transparent: true } }),
  ]);
  const [first] = FS2_NORTH_ROUTE.mapIds;
  // 성벽 밖으로 옮기기는 공통 이벤트로 감싼다 — 페이지에 옮기기가 있으면 안내가 「Z 이동 · 북쪽 숲 어귀」(갈 맵 이름)로 떠
  // 성벽 너머가 어딘지 미리 알려 줬다(독립 검수 r10 「남은 안내」). 이제 「Z 조사 · 성벽 개구멍」.
  const crawlOut = "ce_fs2_b4_crawl_out";
  project.commonEvents = [...(project.commonEvents ?? []).filter((c) => c.id !== crawlOut),
    { id: crawlOut, name: "B4: 개구멍으로 기어 나감", trigger: "none", commands: [transfer(first!, { x: FS2_NORTH_ROUTE.entry.x, y: FS2_NORTH_ROUTE.entry.y - 1 }, "up")] } as unknown as (typeof project.commonEvents)[number]];
  const crawl = { kind: "callCommonEvent", commonEventId: crawlOut } as unknown as Command;
  addEv(project, FS2_HUB_NIGHT_ID, "ev_fs2_hub_hole", "성벽 개구멍", HOLE.wall, [
    page("ev_fs2_hub_hole_p", "성벽", [], [narrate("두꺼운 성벽이다. 돌 하나가 조금 튀어나와 있다.")]),
    page("ev_fs2_hub_hole_open", "개구멍", [sw(SW_BRAM)], [
      // 브람이 직접 돌을 뺀다(사용자 지적 2026-10-29: 「성벽 돌 빼는 것도 이상함」 — 대사뿐, 화면에선 아무도 움직이지 않았다).
      // 브람이 제자리(카엘 오른쪽)에서 성벽을 보고 돌에 손을 걸고 두 번 버틴다(긁는 소리) → 카메라가 다가가 먼지와 함께 구멍이 열린다
      // → 브람이 빼낸 돌을 오른쪽에 내려놓는다(돌무더기) → 브람이 먼저 기어 나간다.
      // 예전 판은 카엘이 한 칸 내려서고 브람이 카엘 자리로 왔다 — 뒤따르던 엘레나가 그 칸으로 들어와 브람이 화면에서 가려졌다(VQA, 2026-10-30).
      cutBegin(),
      route("@player", [{ kind: "turn", dir: "up" }]),
      route("ev_fs2_hub_bram", [{ kind: "turn", dir: "up" }]),
      narrate("브람이 성벽 돌 틈에 손가락을 건다."),
      route("ev_fs2_hub_bram", [
        { kind: "setDirectionFix", enabled: true },
        // 제자리에서 두 번 버틴다 — jump 는 dx/dy 0 이면 바라보는 쪽으로 두 칸 뛴다(성벽 너머로 사라졌다, VQA 2026-10-30). dropIn 은 칸 이동이 없다.
        { kind: "dropIn", heightPx: 3, durationMs: 200, se: "cc0-se-ors-item-stone-02", impact: false },
        { kind: "wait" },
        { kind: "dropIn", heightPx: 4, durationMs: 220, se: "cc0-se-ors-item-stone-03", impact: false },
      ]),
      say(BRAM, "끄응……!"),
      narrate("드르륵. 돌 하나가 끌려 나온다."),
      // ← 여기에 stage_map_reveal(가까이 ×2·먼지·흔들림·구멍 칸)이 들어간다.
      se("cc0-se-ors-stones-02"),
      { kind: "changeTile", mapId: FS2_HUB_NIGHT_ID, layer: "upper", x: HOLE.rubble.x, y: HOLE.rubble.y, tile: HOLE_RUBBLE } as unknown as Command,
      route("ev_fs2_hub_bram", [{ kind: "setDirectionFix", enabled: false }, { kind: "turn", dir: "down" }]),
      say(BRAM, "됐다. 내가 먼저 간다. 바로 따라붙어라."),
      se("cc0-se-osx-paper-03"),
      route("ev_fs2_hub_bram", [{ kind: "turn", dir: "up" }, { kind: "setThrough", enabled: true }, { kind: "move", dir: "up" }, { kind: "changeOpacity", delta: -255 }]),
      setSw(SW_B4_BRAM_OUT),
      wait(300),
      // 들키는 외침은 성벽 너머 숲 어귀 맵에서 — 순찰병이 화면에 보일 때(ev_fs2_edge_spotted). 여기선 뒤따라 기어 나갈 뿐.
      setSw(SW_B4_ALARM),
      // 기어 나간다 — 구멍 칸으로 두 걸음(성벽을 통과해) 들어가며 화면이 어두워진다.
      se("cc0-se-osx-paper-03"),
      { kind: "moveEvent", eventId: "@player", route: { moves: [{ kind: "turn", dir: "up" }, { kind: "setThrough", enabled: true }, { kind: "move", dir: "up" }, { kind: "changeSpeed", delta: -1 }, { kind: "move", dir: "up" }, { kind: "changeSpeed", delta: 1 }, { kind: "setThrough", enabled: false }], repeat: false, wait: true, skippable: true } } as unknown as Command,
      cutLabel(),
      cutEnd(),
      crawl,
    ]),
    // 붙잡혀 도로 끌려온 뒤 — 구멍은 이미 뚫려 있다. 조사하면 곧장 다시 기어 나간다(돌 빼기 연출을 되풀이하지 않는다).
    page("ev_fs2_hub_hole_again", "개구멍(다시)", [sw(SW_B4_ALARM)], [
      narrate("등불이 아직 성벽 밖을 훑고 있다.\n숨을 죽이고 다시 기어 나간다."),
      se("cc0-se-osx-paper-03"),
      { kind: "moveEvent", eventId: "@player", route: { moves: [{ kind: "turn", dir: "up" }, { kind: "setThrough", enabled: true }, { kind: "move", dir: "up" }, { kind: "setThrough", enabled: false }], repeat: false, wait: true, skippable: true } } as unknown as Command,
      crawl,
    ]),
  ]);
  const holeMeta = project.tilesets[M(project, FS2_HUB_NIGHT_ID).tilesetId]?.tileMeta ?? [];
  if (HOLE_ARCH.some((t) => holeMeta[t]?.label !== "버들항 장소 · 벽 아치")) throw new Error("[fallen-star act2] 개구멍 아치 칸 번호가 칩셋과 어긋났다");
  if (holeMeta[HOLE_RUBBLE]?.label !== "버들항 장소 · 돌무더기") throw new Error("[fallen-star act2] 돌무더기 칸 번호가 칩셋과 어긋났다");
  // 돌을 빼면 성벽 밑에 어두운 구멍이 드러난다(공용 하수도 벽 아치 윗부분 둘 — 새 그림 없음). 카메라가 두 배로 다가가 먼지·흔들림과 함께.
  exec(project, "stage_map_reveal", {
    mapId: FS2_HUB_NIGHT_ID, eventId: "ev_fs2_hub_hole", pageId: "ev_fs2_hub_hole_open", afterText: "드르륵. 돌 하나가 끌려 나온다.",
    tiles: [{ x: HOLE.wall.x, y: HOLE.wall.y, layer: "upper", tile: HOLE_ARCH[0] }, { x: HOLE.wall.x + 1, y: HOLE.wall.y, layer: "upper", tile: HOLE_ARCH[1] }],
    theme: "stone", camera: true, zoom: 2,
  });
  forestEdgeChase(project, exec, first!, bramChip, FS2_NORTH_ROUTE.treeline);
  addEv(project, first!, "ev_fs2_north_back", "성벽 개구멍으로", FS2_NORTH_ROUTE.entry, [
    page("ev_fs2_north_back_p", "돌아간다", [], [narrate("개구멍으로 도로 기어 들어가 광장으로 돌아간다."), transfer(FS2_HUB_NIGHT_ID, HOLE.front, "down")], { priority: "below", trigger: { kind: "playerTouch" } }),
  ]);
}

/**
 * B4 숲 어귀를 다시 칠한다 — 맵 아래 2/3 은 긴 달빛 풀밭(길 없음, 낱 나무 몇 그루), 그 위 끝은 맵 폭 전체를 같은 줄에서 막는 나무 벽,
 * 벽 한가운데 두 칸 틈으로만 숲길이 들어가 북쪽 출구로 이어진다.
 * 독립 VQA(2026-10-31, 5/10): 타원 빈터라 좌우 숲 끝 줄이 25/29 로 어긋나 틈이 「숲 사이 큰길」로 읽혔고, 풀밭을 가로지르는 모랫길이
 * 길처럼 보였으며, 풀밭은 14줄뿐(위 24줄은 배경), 나무 섬 둘이 네모난 짙은 풀 덩이로 남았다. 이제:
 *  · 풀밭은 곧은 가장자리 마스크(open) — 나무 벽 밑 줄(wallY)이 좌우 같고, 옆 가장자리만 잡음으로 1~3칸 들쭉날쭉.
 *  · 모랫길은 벽 틈에서 시작한다(풀밭엔 길이 없다). 틈 위 네 줄은 길섶을 닫아(closed) 두 칸 폭 그대로.
 *  · 나무 섬(groves) 대신 밑동이 보이는 낱 나무 다섯 그루 — 숨을 그늘이자 시선 가림.
 * 출입 칸(도구의 문 이벤트)은 그대로 쓴다. 돌려주는 wallY 는 나무 벽 맨 아랫줄(틈 어귀 줄).
 */
function reshapeForestEdge(project: Project, mapId: string, entry: Cell, exit: Cell | null): { wallY: number; gapX: number } {
  const map = M(project, mapId);
  const W = map.width, H = map.height;
  if (!exit || exit.y !== 0 || entry.y !== H - 1) throw new Error(`[fallen-star act2] 숲 어귀 출입 칸이 북·남 가장자리가 아니다(${JSON.stringify({ entry, exit })})`);
  map.lowerTiles = Array.from({ length: W * H }, () => BEODEUL_PLAIN_GRASS);
  map.upperTiles = Array.from({ length: W * H }, () => -1);
  delete map.lowerTileStacks;
  delete map.upperTileStacks;
  if (map.lowerOverlayTiles) map.lowerOverlayTiles = Array.from({ length: W * H }, () => -1);
  if (map.upperOverlayTiles) map.upperOverlayTiles = Array.from({ length: W * H }, () => -1);
  if (map.shadowBits) map.shadowBits = Array.from({ length: W * H }, () => 0);
  const wallY = Math.round(H * 0.33); // 40줄 맵 → 13: 풀밭 14~38(25줄), 벽 10~13, 그 위 숲길(들개·까마귀 자리)
  const gapX = Math.floor(W / 2) - 1; // 틈 왼쪽 칸(두 칸 폭: gapX, gapX+1)
  const nx = exit.x + 0.5;
  // 옆 가장자리 들쭉날쭉(0~4칸) — 줄마다 부드럽게. 0~2칸이면 풀밭이 반듯한 상자로 읽혔다(VQA r8 「좌우 직선 띠」).
  // 맨 아래 다섯 줄(성벽 밑, 등 뒤 추격자 둘이 서는 자리)은 0~1칸 — 가장자리가 안으로 들어오면 추격자가 그만큼 가까이 서서
  // 곧게 달려도 틈 바로 앞에서 따라잡혔다(r9 녹화).
  // 위쪽 줄은 숲 띠를 2칸 이상 남긴다(맵 끝 칸 포함 3칸) — 두 칸 폭 띠에는 2×2 덤불만 들어가 오른쪽 가장자리에 같은 덤불이 세로로 줄지었다(검수 r10).
  const side = (y: number, k: number) => Math.max(y >= H - 6 ? 0 : 2, Math.min(y >= H - 6 ? 1 : 5, Math.round(2.4 + Math.sin(y * 0.47 + k) * 1.4 + Math.sin(y * 0.19 + k * 2.3) * 1.0)));
  const meadow = (x: number, y: number) => y > wallY && y < H - 1 && x >= 1 + side(y, 1.3) && x <= W - 2 - side(y, 4.1);
  paintWoodlandOnto(project, map, {
    id: mapId, name: map.name, width: W, height: H, seed: 4211,
    // 길은 벽 틈 뒤 한 줄부터 — 풀밭·길돌 사이엔 흙길이 없다(길돌 사이로 흙길이 지나면 틈이 큰길 어귀로 읽혔다, VQA r7). 숲 속을 살짝 굽어 북쪽 출구.
    paths: [{ pts: [{ x: gapX + 0.5, y: wallY - 2 }, { x: gapX + 0.5, y: wallY - 3 }, { x: gapX - 1.5, y: wallY - 6 }, { x: (gapX + nx) / 2, y: 2.5 }, { x: nx, y: 0 }], w: [1.7, 2.3] }],
    exits: [entry, exit],
    open: (x, y) => meadow(x, y) || (y >= wallY - 1 && y <= wallY && x >= gapX - 1 && x <= gapX + 2),
    // 벽 네 줄(틈 어귀 줄 포함)은 길 두 칸만 — 길섶이 벌어지면 틈이 큰길로 읽힌다. 어귀 줄 양옆 한 칸은 길돌 자리.
    // 길돌은 두 칸 높이(밑동 wallY, 머리 wallY-1)라 그 두 칸도 비운다.
    closed: (x, y) => y >= wallY - 3 && y <= wallY && !(x >= gapX && x <= gapX + 1) && !(y >= wallY - 1 && (x === gapX - 1 || x === gapX + 2)),
    undergrowth: 0,
    // 틈 뒤 숲길에도 흙을 깔지 않는다 — 나무 사이 풀 틈만(모랫길이 숲 안까지 이어져 숲 어귀가 등산로 입구로 읽혔다, 검수 r10).
    bareTrail: true,
    // 숲 가장자리 덩이에 덤불(B2)을 덜 — 오른쪽 가장자리에 같은 덤불이 세로로 줄지어 반복됐다(검수 r10). 줄기 있는 나무를 더.
    look: { forest: { rim: [["T3", 0.45], ["T4", 0.25], ["B2", 0.12], ["D2", 0.18]] }, loose: { every: 1, reach: 99, at: [{ x: 5, y: wallY + 6 }, { x: W - 7, y: wallY + 5 }, { x: 10, y: wallY + 13 }, { x: 6, y: H - 4 }, { x: W - 7, y: H - 4 }] } },
  }, () => true);
  meadowDecor(project, mapId, meadow, wallY);
  return { wallY, gapX };
}

/**
 * 풀밭 덤불·꽃 — 낱 칸을 고르게 흩지 않고 잡음 덩이로 모은다(독립 VQA: 네모난 풀 덩이). 1×1 깊은 숲길 소품 중 걷는 칸만, 네모 그림(heath)은 뺀다.
 * 덩이 중심 둘레 반지름 1~2.2칸 안에서 가운데일수록 촘촘하다.
 */
function meadowDecor(project: Project, mapId: string, meadow: (x: number, y: number) => boolean, wallY: number): void {
  const map = M(project, mapId);
  const ts = project.tilesets[map.tilesetId]!;
  const W = map.width, H = map.height;
  const pool = (re: RegExp) => (ts.structureKits ?? [])
    .filter((k) => k.width === 1 && k.height === 1 && re.test(k.id))
    .map((k) => k.rows[0]?.upperTiles?.[0] ?? -1)
    .filter((t) => t >= 0 && (() => { const ps = ts.passability[t]; return !ps || ps.up || ps.down || ps.left || ps.right; })());
  // fern-a·b 는 네모난 덤불 덩이로 보여 뺀다(VQA r7 「한 칸짜리 연두 사각 덤불」).
  const green = pool(/^bd-pick-deep-forest-path-(fern-c|wild-)/), small = pool(/^bd-pick-deep-forest-path-(toadstools|stones)-/);
  if (!green.length) throw new Error("[fallen-star act2] 풀밭 덤불 소품이 칩셋에 없다");
  const rng = mulberry32(0xb4d3c0);
  const clusters = [[4, wallY + 9], [W - 5, wallY + 10], [8, wallY + 20], [W - 10, wallY + 22], [13, wallY + 4], [W - 12, wallY + 14], [3, H - 4], [W - 4, H - 3], [15, wallY + 16], [W - 7, wallY + 4], [20, H - 6], [5, wallY + 14]];
  for (const [cx, cy] of clusters) {
    const r = 1.2 + rng() * 1.0;
    for (let y = Math.floor(cy! - 3); y <= cy! + 3; y += 1) for (let x = Math.floor(cx! - 3); x <= cx! + 3; x += 1) {
      if (x < 0 || y < 0 || x >= W || y >= H || !meadow(x, y)) continue;
      const d = Math.hypot((x - cx!) * 0.9, y - cy!) / r;
      if (d > 1 || rng() > 0.85 - d * 0.55) continue;
      const i = y * W + x;
      if (layerTileAt(map, 3, i) >= 0 || layerTileAt(map, 2, i) >= 0 || layerTileAt(map, 4, i) >= 0) continue;
      const pick = small.length && rng() < 0.15 ? small : green;
      setLayerTileAt(map, 3, i, pick[Math.floor(rng() * pick.length)]!);
    }
  }
}

/** 걸어서 닿는 칸까지의 걸음 수(문·이벤트는 무시) — 장면 자리를 맵 모양에서 고른다. */
function walkSteps(project: Project, map: GameMap, from: Cell): Map<string, number> {
  const dist = new Map<string, number>([[`${from.x},${from.y}`, 0]]);
  const queue: Cell[] = [from];
  while (queue.length) {
    const c = queue.shift()!;
    const d = dist.get(`${c.x},${c.y}`)!;
    for (const [dx, dy] of [[0, -1], [1, 0], [-1, 0], [0, 1]] as const) {
      const n = { x: c.x + dx, y: c.y + dy };
      if (dist.has(`${n.x},${n.y}`) || !canMove(project, map, c.x, c.y, n.x, n.y)) continue;
      dist.set(`${n.x},${n.y}`, d + 1);
      queue.push(n);
    }
  }
  return dist;
}

/** 되살린 웨이브 장소를 새 맵으로 가져온다(조수와 같은 import_region_reference). 번들 웨이브 칩셋을 그대로 써야 한다. */
function importWavePlace(project: Project, exec: Exec, placeId: string, mapId: string, name: string): GameMap {
  primeWavePlaces();
  const d = exec(project, "import_region_reference", { id: placeId, newMapId: mapId, name }) as { tileset?: { mode?: string; tilesetId?: string } } | undefined;
  if (d?.tileset?.mode === "copied") throw new Error(`[fallen-star act2] ${placeId}: 프로젝트의 웨이브 칩셋이 번들과 달라 사본(${d.tileset.tilesetId})이 생겼다`);
  return M(project, mapId);
}

/**
 * 도구가 이미 지은 맵(숲길 도구의 두 번째 들판)을 같은 id 의 웨이브 장소로 바꾼다 — remove_map 뒤 import_region_reference.
 * 그 맵으로 들어오던 다른 맵의 출구 칸을 돌려준다(remove_map 이 이동 명령을 지운 빈 이벤트는 걷는다; 다시 잇는 건 부르는 쪽).
 */
function replaceWithWavePlace(project: Project, exec: Exec, mapId: string, placeId: string, name: string): { mapId: string; x: number; y: number }[] {
  const into = (e: GameEvent) => JSON.stringify(e.pages ?? []).includes(`"mapId":"${mapId}"`);
  const gates = Object.values(project.maps).filter((m) => m.id !== mapId)
    .flatMap((m) => m.events.filter(into).map((e) => ({ mapId: m.id, id: e.id, x: e.x, y: e.y })));
  exec(project, "remove_map", { mapId });
  for (const g of gates) exec(project, "remove_event", { mapId: g.mapId, eventId: g.id });
  importWavePlace(project, exec, placeId, mapId, name);
  return gates.map(({ mapId: from, x, y }) => ({ mapId: from, x, y }));
}

/** 앵커 칸이 모두 그 칸에서 걸어 닿는지(canMove BFS) — 웨이브 장소 좌표를 잘못 짚으면 굽기에서 바로 멈춘다. */
function requireReach(project: Project, mapId: string, from: Cell, targets: Record<string, Cell>, blocked: readonly Cell[] = []): Map<string, number> {
  const map = M(project, mapId);
  const wall = new Set(blocked.map((c) => `${c.x},${c.y}`));
  const dist = new Map<string, number>([[`${from.x},${from.y}`, 0]]);
  const queue: Cell[] = [from];
  for (let h = 0; h < queue.length; h += 1) {
    const c = queue[h]!;
    for (const [dx, dy] of [[0, -1], [1, 0], [-1, 0], [0, 1]] as const) {
      const n = { x: c.x + dx, y: c.y + dy };
      const k = `${n.x},${n.y}`;
      if (dist.has(k) || wall.has(k) || !canMove(project, map, c.x, c.y, n.x, n.y)) continue;
      dist.set(k, dist.get(`${c.x},${c.y}`)! + 1);
      queue.push(n);
    }
  }
  const miss = Object.entries(targets).filter(([, c]) => !dist.has(`${c.x},${c.y}`)).map(([k, c]) => `${k}(${c.x},${c.y})`);
  if (miss.length) throw new Error(`[fallen-star act2] ${mapId}: (${from.x},${from.y}) 에서 걸어 닿지 않는 칸 — ${miss.join(", ")}`);
  return dist;
}

/**
 * B4 숲 어귀 추격 — 개구멍을 빠지자 광장 순찰에 들켰다. 성벽 밑 풀밭(맵 남쪽 절반)을 가로질러 북쪽 숲 벽 틈까지 뛰는 장면.
 * 사용자 지적(2026-10-29): 「숲 그늘도 이상하고 … 추격씬도 이상함」 — 트인 들판 한복판에 그림자 띠만 칠해 「숲 그늘」이라 불렀고,
 * 기사 둘은 뒤에서 느리게 따라와 몇 초 만에 끝났다. 이제:
 *  · 맵은 숲 어귀 — 남쪽 달빛 풀밭, 맵 폭 전체를 막는 나무 벽, 그 틈 하나로 숲길(reshapeForestEdge 가 다시 칠함).
 *  · 틈 양옆에 숲 길돌(룬 선돌) 둘 + 브람의 등불 — 처음 화면 위쪽 끝에서부터 「저기까지」가 보인다.
 *  · 그늘 칠 없음 — 달빛은 풀밭에만, 북쪽으로 갈수록 조명만으로 차츰 어두워진다(2026-10-31: 네모 그늘 띠·틈 안 검은 판·북쪽 회색 자갈 계단을 걷어 냄).
 *  · 순찰병 둘, 손등불: 등 뒤 양옆(성벽 밑 양 끝)에서 깨어 주인공보다 빨리 몰아온다. 곧장 뛰면 틈 앞에서 뒤꿈치, 머뭇대면 붙잡힌다.
 *  · 틈에 닿으면 등불들이 멈칫 → 「숲지기 땅이다」 → 뒤로 물러나며 꺼진다. 브람의 고백.
 * 붙잡히면 전투 없이 개구멍 안쪽(광장)으로 도로 기어든다 — 개구멍을 다시 조사하면 곧장 다시 시작.
 */
function forestEdgeChase(project: Project, exec: Exec, mapId: string, bramChip: { textureKey: string; characterIndex: number }, treeline: number): void {
  const map = M(project, mapId);
  const arrive = { x: FS2_NORTH_ROUTE.entry.x, y: FS2_NORTH_ROUTE.entry.y - 1 };
  const dist = walkSteps(project, map, arrive);
  const open = (x: number, y: number) => dist.has(`${x},${y}`);
  const row = (y: number) => [...dist.keys()].map((k) => { const [x, yy] = k.split(",").map(Number); return { x: x!, y: yy! }; }).filter((c) => c.y === y).sort((a, b) => a.x - b.x);
  // 도착선 — 풀밭 끝(treeline) 위로 처음 좁아지는 줄(나무 벽 틈). 그 줄 칸을 밟으면 숲지기 땅.
  let edgeY = -1;
  for (let y = treeline; y >= Math.max(1, treeline - 4); y -= 1) if (row(y).length && row(y).length <= 9) { edgeY = y; break; }
  if (edgeY < 0) throw new Error(`[fallen-star act2] 숲 어귀 나무 벽 틈을 못 찾았다(treeline ${treeline})`);
  const edge = row(edgeY);
  FS2_B4.edge = edge;
  const gapL = edge[0]!.x, gapR = edge[edge.length - 1]!.x, gapC = Math.round((gapL + gapR) / 2);
  // 그늘 칠(paint_shadow)은 하지 않는다 — 트인 풀밭 위에 네모 그늘 띠·틈 안 검은 판만 떠서 「숲 그늘」이 얼룩으로 보였다(VQA 2026-10-31).
  // 나무 키트가 이미 제 낙하 그림자를 얹는다. 북쪽으로 어두워지는 건 아래 조명(달빛은 풀밭에만)이 맡는다.
  void open;
  // 숲 길돌 — 틈 양 끝 칸(도착선 줄)에 하나씩, 문기둥처럼. 서른 해 전 브람이 세운 「여기부터 숲지기 땅」 표지. 자리가 막히면 가까운 칸으로.
  // 한 칸만 시도하던 판은 오른쪽 길돌이 도장에 거절당해 하나만 섰다 — 가까운 칸부터 차례로 시도한다.
  const stones: Cell[] = [];
  for (const want of [gapL, gapR]) {
    const cands = [...row(edgeY), ...row(edgeY + 1), ...row(edgeY + 2), ...row(edgeY + 3)]
      .filter((c) => Math.abs(c.x - (gapL + gapR) / 2) >= 1.5 && (want === gapL ? c.x <= gapL + 1 : c.x >= gapR - 1))
            .sort((a, b) => Math.abs(a.x - want) + Math.abs(a.y - edgeY) * 3 - (Math.abs(b.x - want) + Math.abs(b.y - edgeY) * 3));
    const why: string[] = [];
    let placedThisSide = false;
    for (const at of cands.slice(0, 14)) {
      // 길섶 덤불·고사리(걸을 수 있는 3층 장식)가 길돌 두 칸에 있으면 도장이 거절한다 — 걷어 낸다. 나무(못 걷는 칸)는 그대로.
      const m = M(project, mapId);
      const ts = project.tilesets[m.tilesetId];
      for (const yy of [at.y - 1, at.y]) {
        const i = yy * m.width + at.x;
        const t = m.upperTiles[i] ?? -1;
        const ps = t >= 0 ? ts?.passability[t] : undefined;
        if (t >= 0 && (!ps || ps.up || ps.down || ps.left || ps.right) && !(ts?.tileMeta?.[t]?.tags ?? []).includes("tree")) m.upperTiles[i] = -1;
      }
      try { exec(project, "stamp_object", { objectId: "kit:beodeul_city/bd-pick-dungeon-theme-waystone", mapId, x: at.x, y: at.y - 1 }); stones.push(at); placedThisSide = true; break; } catch (e) { why.push(`(${at.x},${at.y}) ${String((e as Error).message).slice(0, 120)}`); }
    }
    if (!placedThisSide && why.length) console.warn(`[fallen-star act2] 길돌(${want}) 거절: ${why.slice(0, 3).join(" | ")}`);
  }
  if (stones.length < 2) throw new Error(`[fallen-star act2] 숲 어귀 길돌이 ${stones.length}개만 섰다 — 틈 ${gapL}~${gapR}@${edgeY}, 줄 ${[edgeY, edgeY + 1, edgeY + 2].map((y) => row(y).map((c) => c.x).join(".")).join(" / ")}`);
  // ── 순찰병 넷 ───────────────────────────────────────────────────────
  // 들키는 순간은 이 맵에서 — 성벽 밑 양 끝 순찰병이 등불을 쳐들고 「누구냐!」(주인공이 화면에서 그들을 본다). 광장 쪽에서 외치던 판은
  // 화면에 아무도 없이 목소리만 들렸다(독립 VQA 2026-10-31 「대사가 엉뚱한 때」). 외침 컷이 끝나야(SW_B4_RUN) 모두 움직인다.
  //  · 등 뒤 둘(성벽 밑 양 끝) — 경보 뒤 끝까지 따라붙는 추격(벽 너머도 안다). 주인공(0.16초)보다 조금 느린 0.175초.
  //  · 앞 둘 — 손등불 순찰. 앞을 막는 몫이 없어 「뒤에서 느리게 따라올 뿐」이던 판(VQA 5/10)을 고친다.
  //      아래 순찰: 풀밭 아래쪽을 서쪽 끝에서 동쪽으로 가로질러 오간다.
  //      위 순찰: 틈 아래 풀밭 위쪽 띠에서 서쪽·동쪽으로 내려오며 훑는다(주인공 쪽으로 다가온다). 틈 어귀 자체는 지키지 않는다.
  //    둘 다 사방을 보되 손등불 빛만큼(3칸)만 본다 — 빛 = 시야. 빛에 들면 「!」 뒤 덮친다. 나무 밑동이 시선을 가린다.
  //    곧장 가운데로 뛰면 내려오는 위 순찰의 빛에 걸리고, 머뭇대면 뒤의 둘이 따라잡는다. 아래 순찰이 오기 전에 동쪽으로 빠져 올라가면 산다.
  const knight = { selectionId: `charset:${WATCHMAN_CHIP.textureKey}:${WATCHMAN_CHIP.characterIndex}` };
  const cells = [...dist.keys()].map((k) => { const [x, y] = k.split(",").map(Number); return { x: x!, y: y! }; });
  const near = (want: Cell, ok: (c: Cell) => boolean = () => true): Cell => {
    const c = cells.filter(ok).sort((a, b) => Math.abs(a.x - want.x) + Math.abs(a.y - want.y) - (Math.abs(b.x - want.x) + Math.abs(b.y - want.y)))[0];
    if (!c) throw new Error(`[fallen-star act2] 숲 어귀 순찰병 자리가 없다(${want.x},${want.y})`);
    return c;
  };
  const meadow = (c: Cell) => c.y > edgeY + 1;
  const lowY = edgeY + 17, highY = edgeY + 8;
  const rowCells = (y: number) => cells.filter((c) => c.y === y).map((c) => c.x);
  const lowW = Math.min(...rowCells(lowY)) + 1, lowE = Math.max(...rowCells(lowY)) - 1;
  const spots: { role: "chase" | "patrol"; at: Cell; patrol?: Cell[] }[] = [
    { role: "chase", at: near({ x: 2, y: arrive.y }, meadow) },
    { role: "chase", at: near({ x: map.width - 3, y: arrive.y }, meadow) },
    { role: "patrol", at: near({ x: lowW, y: lowY }), patrol: [near({ x: lowE, y: lowY })] },
    // 위 순찰은 틈 어귀까지 올라가지 않는다 — 들를 칸 고리가 출발 칸으로 돌아오므로 틈 어귀에서 출발하면 결승선 앞을 지켜 서서
    // 다 건너온 일행을 길돌 한 칸 앞에서 붙잡았다(r6 녹화). 풀밭 위쪽 띠(틈에서 6칸 아래)를 서·동으로 훑는다.
    // 출발하면 틈 줄을 따라 주인공 쪽으로 두 칸 내려와 정면을 막고(검수 r10 「앞 순찰이 길목을 정면으로 막지 않는다」), 고개를 돌린 뒤 서쪽·동쪽으로 훑는다.
    // 곧장 틈 줄로 뛰면 이 등불에 걸린다 — 옆으로 돌아 올라가야 한다.
    { role: "patrol", at: near({ x: gapC, y: highY - 1 }), patrol: [near({ x: gapC, y: highY + 1 }), near({ x: gapC - 8, y: highY + 1 }), near({ x: gapC + 8, y: highY + 1 })] },
  ];
  FS2_B4.patrols = [];
  const chaserIds: string[] = [];
  const patrolIds: string[] = [];
  for (const s of spots) {
    const made = exec(project, "make_chase_scene", {
      mapId,
      // speed 3 = 걸음 320ms + 쉼 80ms — 순찰은 주인공(160ms)보다 훨씬 느리게 걷는다. 쫓는 빠르기는 아래 set_field_detection 이 정한다.
      chaser: { at: s.at, graphic: knight, speed: s.patrol ? 3 : 5, sightRange: s.patrol ? 3 : 10 },
      ...(s.patrol ? { patrol: { waypoints: s.patrol, pauseBeats: 2, lookAround: true } } : {}),
      pursuit: { scope: "map", doorDelayMs: 0, searchMs: s.patrol ? 2500 : 3000, onLost: s.patrol ? "return" : "wait" },
      // 끌려가는 곳(광장 개구멍 앞)은 아래에서 직접 잇는다 — 도구의 통행 검사가 그 칸(돌아가는 이벤트와 같은 칸)을 막힌 칸으로 본다.
      caughtPenalty: { text: "「잡았다, 이 쥐새끼들!」\n순찰병 손을 뿌리치고\n개구멍으로 도로 기어든다." },
      activateSwitch: SW_B4_RUN,
      checkpointOnEntry: false,
      mood: false,
    }) as { eventId?: string; x?: number; y?: number } | undefined;
    if (!made?.eventId) throw new Error(`[fallen-star act2] 숲 어귀 순찰병(${s.at.x},${s.at.y})을 못 세웠다`);
    const ev = M(project, mapId).events.find((e) => e.id === made.eventId)!;
    (ev as unknown as Rec).name = s.patrol ? "순찰병(등불)" : "순찰병";
    const look = (dir: Dir): Rec => ({ graphic: chip(WATCHMAN_CHIP.textureKey, WATCHMAN_CHIP.characterIndex, dir) });
    // 외침 전(경보 컷) — 제자리에 서서 등불을 든다. 페이지는 뒤쪽이 이기므로 맨 앞에 둔다.
    ev.pages = [
      page(`${made.eventId}_stand`, "서 있음", [], [], { priority: "same", ...look(s.patrol ? (s.at.y > edgeY + 3 ? "right" : "down") : "up") }) as EventPage,
      ...(ev.pages ?? []),
      // 숲지기 땅에 닿으면 멈칫(그 자리에 서서 숲을 본다) → 물러나며 사라진다.
      page(`${made.eventId}_halt`, "멈칫", [sw(SW_B4_EDGE)], [], { priority: "same", ...look("up") }) as EventPage,
      page(`${made.eventId}_gone`, "물러남", [sw(SW_B4_GONE)], [], { priority: "below", graphic: { transparent: true } }) as EventPage,
    ];
    FS2_B4.knights.push({ x: ev.x, y: ev.y });
    if (s.patrol) { patrolIds.push(made.eventId); FS2_B4.patrols.push({ id: made.eventId, at: { x: ev.x, y: ev.y }, waypoints: s.patrol }); } else chaserIds.push(made.eventId);
  }
  const allIds = [...chaserIds, ...patrolIds];
  // 브람 — 틈 안쪽 한 걸음. 경보 뒤에만 나타나 등을 든다.
  const beyond = [...row(edgeY - 1), ...row(edgeY - 2)];
  const bramAt = beyond.sort((a, b) => Math.abs(a.x - gapC) - Math.abs(b.x - gapC))[0];
  if (!bramAt) throw new Error("[fallen-star act2] 숲 가장자리 브람 자리가 없다");
  FS2_B4.bram = bramAt;
  const bramPage = (dir: Dir): Rec => ({ graphic: chip(bramChip.textureKey, bramChip.characterIndex, dir) });
  addEv(project, mapId, "ev_fs2_edge_bram", BRAM, bramAt, [
    page("ev_fs2_edge_bram_none", "없음", [], [], { priority: "below" }),
    page("ev_fs2_edge_bram_wait", "숲 그늘", [sw(SW_B4_ALARM)], [say(BRAM, "어서.")], bramPage("down")),
    page("ev_fs2_edge_bram_after", "브람(뒤)", [sw(SW_B4_EDGE)], [say(BRAM, "가라. 여기서부턴 내 숲이 아니다.")], bramPage("down")),
    // 고백 끝에 등을 돌려 숲으로 걸어 들어간다 — 말을 마치고 장면이 닫힌다(「Z 대화 · 숲지기 브람」만 남아 장면이 열린 채 끝나던 판, VQA r4).
    page("ev_fs2_edge_bram_forest", "브람(숲으로)", [sw(SW_B4_BRAM_FOREST)], [], { priority: "below", graphic: { transparent: true } }),
  ]);
  // 밤 숲 조명 — 손등불 빛이 또렷이 떠야 「어디가 보이는 자리인지」 읽힌다.
  // 순찰 손등불 = 시야. set_field_detection visionLight 가 반지름 3.5(시야 3 + 0.5)의 또렷한 테두리 빛을 달고, 시야도 같은 원으로 잰다
  // (예전: 번지는 3.6 빛 + 맨해튼 3칸 시야 — 빛 안 대각선은 안전하고 빛 끝 곧은 칸에서 잡혔다, 검수 r10). 흔들리지 않는다.
  // 뒤쫓는 둘도 같은 등불(아래 주석), 브람의 등은 틈 안에서 작게(가야 할 곳은 길돌·나무 벽 틈이 말한다).
  // 달빛 웅덩이는 깔지 않는다 — 큰 흐린 원들이 손등불 빛과 섞여 「어디가 빛인지」 흐려졌다(r2 녹화). 풀밭 전체를 고른 어둠으로.
  exec(project, "set_lighting_volume", {
    // 0.78 은 1배 화면에서 풀밭 꽃·돌·나무가 거의 안 보였다(VQA r8) — 엄폐로 쓸 나무가 읽히게 조금 밝힌다.
    mapId, applyMode: "map", ambient: 0.66, color: "#0a1024",
    sources: [
      { id: "player", at: { kind: "player" }, radius: 2.5, intensity: 0.3, color: "#9fb4ff" },
      // 순찰병 넷 모두 같은 등불 — 빛이 두 가지면 「작은 빛은 안전」으로 읽혀, 등불 밖에서 뒤의 추격꾼에게 붙잡히는 게 규칙 위반처럼 보였다(VQA r8).
      // 세기 0.5 — 1 이면 빛 한가운데 순찰병 그림이 하얗게 날아가 사람으로 안 보였고, 0.7 도 풀밭 위 누런 원판으로 읽혔다(감독 검수 r7).
      // 뒤쫓는 둘은 시야와 상관없이 쫓지만(벽 너머도 안다) 등불 모양은 순찰과 같게 — 반지름·테두리·색이 같다.
      ...chaserIds.map((eventId, i) => ({ id: `watch_lamp${i}`, at: { eventId }, radius: 3.5, intensity: 0.5, color: "#ffc468", edge: "hard" })),
      { id: "bram_lamp", at: { eventId: "ev_fs2_edge_bram" }, radius: 2.4, intensity: 0.75, color: "#ffe08a", flicker: true, when: { switchId: SW_B4_ALARM } },
    ],
  });
  // 등 뒤 둘 — 「거기 서라!」 1.1초 뒤 움직이고, 칸당 0.175초·돌진 없음 — 주인공 걷기(0.16초)보다 조금 느리다. 멈칫하거나 돌아가면 잡힌다.
  // 옛 방식(classic) — 영리함은 느낌표에서 서지 않아(alertHoldCapMs 0) 외침 컷이 끝나자마자 열 칸을 달려와 첫 걸음에 붙잡았다(r2 녹화).
  // 벽 너머도 아는 추격(persistent)이라 시야와 상관없이 쫓는다.
  exec(project, "set_field_detection", { mapIds: [mapId], eventIds: chaserIds, sightRange: 10, allRound: true, brain: "classic", alertMs: 1100, chaseStepMs: 175, rush: false, searchMs: 3000, giveUpRange: 20 });
  // 앞 순찰 둘 — 손등불 빛만큼(3칸) 사방을 본다(옛 방식: 발소리로 알아채지 않는다 — 보이는 빛이 곧 규칙). 들키면 「!」 0.4초 뒤 주인공만큼 빠르게.
  exec(project, "set_field_detection", { mapIds: [mapId], eventIds: patrolIds, sightRange: 3, allRound: true, lineOfSight: true, brain: "classic", alertMs: 400, chaseStepMs: 165, rush: false, searchMs: 2500, giveUpRange: 9,
    visionLight: { color: "#ffc468", intensity: 0.5 } });
  for (const id of patrolIds) {
    const sight = M(project, mapId).events.find((e) => e.id === id)?.pages?.find((pg) => pg.movement?.type === "chase")?.movement.sight;
    if (sight?.shape !== "circle") throw new Error(`[fallen-star act2] ${id}: 순찰 시야가 등불과 같은 원이 아니다(${JSON.stringify(sight)})`);
  }
  // 붙잡히면 개구멍 앞(광장)으로 — 도구 검사 뒤에 직접 붙인다(위 caughtPenalty 주석).
  // 옮기기를 순찰병 페이지에 직접 넣으면 출구 이름표(3칸 안 이벤트의 transfer → 「→ 광장」)가 순찰병 발밑을 따라다녔다(VQA r4).
  // 옮기기는 공통 이벤트로 감싸 같은 실행 안에서 부른다. 스위치 + 따로 도는 자동 이벤트로 나눈 판(r5)은 순찰병이 대사 뒤 한 번 더 닿아
  // 다시 기어 나오자마자 「잡았다」가 또 떴다.
  const ceId = "ce_fs2_b4_caught";
  project.commonEvents = [...(project.commonEvents ?? []).filter((c) => c.id !== ceId),
    { id: ceId, name: "B4: 숲 어귀에서 끌려감", trigger: "none", commands: [transfer(FS2_HUB_NIGHT_ID, HOLE.front, "down")] } as unknown as (typeof project.commonEvents)[number]];
  for (const id of allIds) {
    const chasePage = M(project, mapId).events.find((e) => e.id === id)?.pages?.find((pg) => pg.movement?.type === "chase");
    if (!chasePage) throw new Error(`[fallen-star act2] ${id}: 추격 페이지가 없다`);
    chasePage.commands = [...(chasePage.commands ?? []), { kind: "callCommonEvent", commonEventId: ceId } as unknown as Command];
  }
  // 들키는 순간 — 이 맵에 처음 기어 나왔을 때 한 번(SW_B4_SPOTTED). 붙잡혔다 다시 나오면 곧장 달린다.
  addEv(project, mapId, "ev_fs2_edge_spotted", "들켰다", { x: 0, y: map.height - 1 }, [
    page("ev_fs2_edge_spotted_wait", "대기", [], [], { priority: "below" }),
    page("ev_fs2_edge_spotted_run", "들켰다", [sw(SW_B4_ALARM)], [
      // 갈 곳을 비추는 카메라는 없다(검수 r10 「정답 위치를 비추는 카메라」) — 풀밭 위 끝 나무 벽과 브람의 말(「숲까지」)이 방향을 말한다.
      wait(500),
      se("cc0-se-osx-metal-01"),
      ...chaserIds.map((id) => emote(id, "exclamation", 700)),
      emote("player", "exclamation", 500),
      say("순찰병", "저기, 풀밭에 누가 있다! 거기 서라!"),
      say(ELENA, "뛰어!"),
      setSw(SW_B4_SPOTTED),
      setSw(SW_B4_RUN),
    ], { priority: "below", trigger: { kind: "auto" } }),
    page("ev_fs2_edge_spotted_done", "끝", [sw(SW_B4_SPOTTED)], [], { priority: "below" }),
  ]);
  // 순찰병들이 멈칫해 설 자리 — 길돌 아래 다섯째 줄에 한 줄로. 화면을 틈과 그 줄 사이로 내려 둘 다 보이게 하고, 대사창은 위에 띄운다
  // (검수 r10: 「…숲지기 땅이다」와 물러나는 장면이 화면 밖이거나 대화창 밑이었다).
  const haltY = edgeY + 5;
  const haltAt = [gapC - 4, gapC - 1, gapC + 2, gapC + 5].map((x) => near({ x, y: haltY }, meadow));
  const top = { position: "top" } as const;
  const confess: Command[] = [
    cutBegin(),
    setSw(SW_B4_EDGE),
    // 화면 가운데를 길돌 두 줄 아래로 — 넷째 줄 아래였을 때는 위 대사창이 길돌 앞 일행·브람을 덮었다(독립 검수 r4).
    m2("m2-201-camera-control", { mode: "panTo", target: "screen", x: gapC, y: edgeY + 2, durationMs: "900", wait: "false" }),
    // 넷이 그 줄로 몰려와 숲 쪽을 본다(먼 순찰은 조금 빨리). 길을 찾아 걷는다(approach) — 칸 수를 손으로 늘어놓지 않는다.
    ...allIds.map((id, i) => route(id, [{ kind: "setThrough", enabled: true }, { kind: "changeSpeed", delta: 2 },
      { kind: "approach", x: haltAt[i % haltAt.length]!.x, y: haltAt[i % haltAt.length]!.y, distance: 0 }, { kind: "turn", dir: "up" }], false)),
    // 멈춘 순찰병은 더는 보는 빛(또렷한 시야 원)이 아니라 손에 든 작은 등불 — 시야 원 넷이 겹쳐 화면 가운데 큰 노란 덩어리가 됐다
    // (독립 검수 r4 「벤다이어그램처럼 겹친 원」). 쫓는 동안만 원이 「들키는 자리」다.
    ...allIds.flatMap((id, i) => [
      { kind: "removeLight", id: `vision_${id}` } as unknown as Command,
      { kind: "removeLight", id: `watch_lamp${i}` } as unknown as Command,
      { kind: "addLight", source: { id: `halt_lamp${i}`, at: { eventId: id }, radius: 1.6, intensity: 0.6, color: "#ffc468", flicker: true } } as unknown as Command,
    ]),
    wait(2400),
    ...allIds.map((id) => emote(id, "question", 700)),
    { kind: "setLighting", ambient: 0.8, color: "#0a1024", transitionMs: 1200 } as unknown as Command,
    say("순찰병", "숲지기 땅이다. 더는 못 들어가.", top),
    // 물러나며 꺼진다 — 얼굴은 숲 쪽 그대로 다섯 걸음 뒷걸음질, 걸음마다 흐려져 끝에 0(들고 있던 등불도 같이 꺼진다).
    ...allIds.map((id, i) => route(id, [{ kind: "setDirectionFix", enabled: true }, { kind: "setThrough", enabled: true },
      ...[0, 1, 2, 3, 4].flatMap(() => [{ kind: "move", dir: "down" }, { kind: "changeOpacity", delta: -51 }])], i === allIds.length - 1)),
    setSw(SW_B4_GONE),
    narrate("등불들이 하나씩 풀밭 너머로 멀어진다.", top),
    m2("m2-201-camera-control", { mode: "return", durationMs: "700", wait: "true" }),
    say(BRAM, "순찰병 놈들은 숲에 못 들어온다.\n여기까진 아직 내 숲이니까."),
    say(BRAM, "…그 가락 말이다. 쇠 긁는 소리.\n둘째 아이가 부르던 거다."),
    say(BRAM, "서른 해 전 그 밤에도 들었다.\n알았으면서 모른 척했다. 늙으면 겁이 많아져."),
    say(KAEL, "…이번엔 모른 척 안 하셨잖아요."),
    say(BRAM, "그러느라 숨이 턱에 찼다. 가거라.\n여기서부턴 내 숲이 아니다."),
    // 브람이 등을 돌려 숲 안으로 — 걸음마다 흐려져 끝에 0, 등불도 같이 꺼진다.
    route("ev_fs2_edge_bram", [{ kind: "setThrough", enabled: true },
      ...[0, 1, 2, 3].flatMap(() => [{ kind: "move", dir: "up" }, { kind: "changeOpacity", delta: -64 }])]),
    // 걸어 들어간 즉시 투명 페이지로 — 이동 경로가 끝나면 엔진이 그 흐림을 잊고 브람을 다시 진하게 그려, 맺음 대사 동안
    // 나무 사이에 브람과 등불이 다시 떠 있었다(r4 녹화 78~86초, 「브람이 떠난 뒤에도 빛이 남는다」).
    setSw(SW_B4_BRAM_FOREST),
    // 맺음 — 성벽 쪽을 한 번 돌아본 뒤 숲길로 들어선다(검수 r10 「끝 5초가 정지 화면, 마무리가 없다」).
    route("@player", [{ kind: "turn", dir: "down" }]),
    wait(600),
    narrate("성벽 위 마지막 등불이 꺼진다."),
    say(ELENA, "가자, 카엘. 날 밝기 전에."),
    // 두 걸음만 — 세 걸음이면 숲 안 들개 무리(도착선 열 줄 안쪽)의 시야에 들어 컷이 끝나자마자 싸움이 붙었다(r4 녹화 86초).
    route("@player", [{ kind: "turn", dir: "up" }, { kind: "move", dir: "up" }, { kind: "move", dir: "up" }]),
    cutLabel(),
    cutEnd(),
  ];
  edge.forEach((c, i) => {
    addEv(project, mapId, `ev_fs2_edge_${i}`, "숲지기 땅", c, [
      page(`ev_fs2_edge_${i}_idle`, "대기", [], [], { priority: "below" }),
      page(`ev_fs2_edge_${i}_run`, "숲지기 땅", [sw(SW_B4_ALARM)], confess, { priority: "below", trigger: { kind: "playerTouch" } }),
      page(`ev_fs2_edge_${i}_done`, "끝", [sw(SW_B4_EDGE)], [], { priority: "below" }),
    ]);
  });
  void stones;
}

/**
 * 숲길 문턱 — 고백·맺음 자리(숲지기 땅 줄)에서 숲길로 두 줄 넘게 걸어 들어가야 숲 어귀 짐승(들개·까마귀)이 깨어난다.
 * 맺음 「성벽 위 마지막 등불이 꺼졌다 — 가자」 바로 뒤 5초 만에 들개가 덮쳐 조용한 끝이 곧장 싸움이 됐다(감독 검수 2026-11-04).
 * 문턱 전에는 짐승이 그 자리에 없다(첫 페이지가 이긴다 — 싸움 페이지들이 문턱 스위치를 기다린다). 문턱은 숲길 한 줄 전체를 덮는 닿기 칸.
 */
const SW_B5_FOREST_PATH = "sw_fs2_b5_forest_path";
const FOREST_BEASTS: { mapId: string; cells: Cell[] } = { mapId: "", cells: [] };
function forestPathGate(project: Project, mapId: string, foes: readonly Cell[]): void {
  ensureSwitch(project, SW_B5_FOREST_PATH, "B5: 숲 어귀 숲길에 들어섬(짐승이 깨어남)");
  const map = M(project, mapId);
  const lineY = Math.min(...FS2_B4.edge.map((c) => c.y)) - 3;
  const open = walkSteps(project, map, { x: FS2_NORTH_ROUTE.entry.x, y: FS2_NORTH_ROUTE.entry.y - 1 });
  const cells = [...open.keys()].map((k) => { const [x, y] = k.split(",").map(Number); return { x: x!, y: y! }; }).filter((c) => c.y === lineY);
  if (!cells.length) throw new Error(`[fallen-star act2] 숲길 문턱 줄(${lineY})에 걷는 칸이 없다`);
  // 문턱 줄을 안 밟고 짐승 쪽으로 가는 길이 있으면 문턱이 아니다 — 그 줄을 막고 다시 걸어 짐승 칸에 못 닿아야 한다.
  const cut = new Set(cells.map((c) => `${c.x},${c.y}`));
  const seen = new Set<string>(); const q: Cell[] = [...FS2_B4.edge];
  for (const c of q) seen.add(`${c.x},${c.y}`);
  while (q.length) {
    const c = q.shift()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const k = `${c.x + dx},${c.y + dy}`;
      if (!open.has(k) || seen.has(k) || cut.has(k)) continue;
      seen.add(k); q.push({ x: c.x + dx, y: c.y + dy });
    }
  }
  const leak = foes.filter((f) => seen.has(`${f.x},${f.y}`));
  if (leak.length) throw new Error(`[fallen-star act2] 숲길 문턱(${lineY}줄)을 돌아 짐승(${leak.map((f) => `${f.x},${f.y}`).join(" ")})에 닿는 길이 있다`);
  cells.forEach((c, i) => {
    addEv(project, mapId, `ev_fs2_forest_path_${i}`, "숲길 문턱", c, [
      page(`ev_fs2_forest_path_${i}_wait`, "대기", [], [setSw(SW_B5_FOREST_PATH)], { priority: "below", trigger: { kind: "playerTouch" } }),
      page(`ev_fs2_forest_path_${i}_done`, "끝", [sw(SW_B5_FOREST_PATH)], [], { priority: "below" }),
    ]);
  });
  // 짐승 이벤트 — 「필드 적」 계열 페이지(싸움·숨 고르기)가 문턱 스위치를 기다리고, 그 앞에 「없음」 페이지를 둔다. 쓰러진 자리는 그대로.
  const m = M(project, mapId);
  for (const f of foes) {
    const ev = m.events.find((e) => e.x === f.x && e.y === f.y && e.pages?.some((pg) => pg.id.endsWith("_fight")));
    if (!ev) throw new Error(`[fallen-star act2] 숲 어귀 짐승(${f.x},${f.y})을 못 찾았다`);
    for (const pg of ev.pages ?? []) if (pg.id.endsWith("_fight") || pg.id.endsWith("_stun")) pg.conditions = [...(pg.conditions ?? []), sw(SW_B5_FOREST_PATH)];
    ev.pages = [page(`${ev.id}_asleep`, "숲길 전(없음)", [], [], { priority: "below" }), ...(ev.pages ?? [])];
  }
}

// ════════════════════════════════════════════════════════════════════
// 8. B5 새벽샘 터 — 재의 들판의 적(잿불 도깨비·재까마귀·숯덩이 골렘·굶은 들개·재뱀), 불탄 마을, 잠긴 집, 정착 확인서
// ════════════════════════════════════════════════════════════════════

export const FS2_DAWNWELL_ID = "fs2_dawnwell";
export const FS2_CERT_ITEM = "item_fs2_serin_form";
const SW_CERT = "sw_fs2_serin_form";
const SW_MEMS = ["sw_fs2_dawn_mem_0", "sw_fs2_dawn_mem_1", "sw_fs2_dawn_mem_2"] as const;
/**
 * 재의 들판 적 — 이미 있는 몬스터 도트를 쓴다(새 그림 없음). 난이도 곡선(VQA 2차): 2막 시작 Lv6 → 새벽샘 끝 Lv8.
 * 모의전(simulate_battle n=40, 카엘+엘레나, 카엘 로한의 창, 2026-10-28) — 기술 자동 전투 / 통상 공격만:
 *   들개 셋(Lv6)  승 100%·남은 HP 69% / 승 100%·회복약 1.7   까마귀 셋(Lv6) 100%·59% / 70%·1.1
 *   재뱀 둘+까마귀(Lv7) 100%·83% / 100%·2.0   도깨비 셋(Lv7) 100%·69%·약 0.4 / 100%·2.3
 *   숯덩이 골렘+도깨비(Lv7, 피할 수 있는 정예) 100%·68% / 100%·회복약 4.0
 * 경험치 — 한 번씩 다 싸우면(들개·까마귀·도깨비·재뱀·마을 도깨비) 935 → Lv6 바닥 1145 + 935 = 2080 ≥ Lv8 문턱 2070.
 */
const ASH_FOES: { id: string; name: string; art: string; level: number; stats: Rec; style: string; elementRates?: Rec; skills: string[]; exp: number }[] = [
  // 잿불 도깨비 — 불의 정령. 얼음 구체가 아니라 불(화염)을 쓴다(VQA: 도깨비가 얼음 기술).
  // 그림은 도깨비불(작은 불꽃 덩이, wisp-blue) — 불 해마(spirit-fire)는 다른 짐승으로 읽혔다(2026-10-31 첫 플레이 검수).
  // 밸런스(감독 2차, 2026-10-31): 「공격만 누르면 아슬아슬하게 이기거나 가끔 진다, 회복·방어를 쓰면 넉넉」 —
  //   모의전 n=200 카엘+엘레나: 공격만·회복약 없음 Lv6 70%/Lv7 80%, 공격+회복약 셋 91%/97%, 기술 자동 전투 100%.
  { id: "enemy_fs2_ash_wisp", name: "잿불 도깨비", art: "generated-enemy-wisp-blue", level: 7, style: "float", stats: { maxHp: 200, maxMp: 40, attack: 66, defense: 20, mind: 96, agility: 48 }, elementRates: { fire: "E", ice: "A", water: "A" }, skills: ["skill_attack", "skill_fire"], exp: 70 },
  { id: "enemy_fs2_ash_crow", name: "재까마귀", art: "generated-enemy-bird-hawk", level: 6, style: "swoop", stats: { maxHp: 130, maxMp: 0, attack: 76, defense: 18, mind: 20, agility: 78 }, skills: ["skill_attack"], exp: 55 },
  { id: "enemy_fs2_cinder_golem", name: "숯덩이 골렘", art: "generated-enemy-golem-clay", level: 8, style: "lumber", stats: { maxHp: 700, maxMp: 0, attack: 118, defense: 72, mind: 60, agility: 30 }, elementRates: { fire: "E", water: "A" }, skills: ["skill_attack", "skill_earth"], exp: 280 },
  { id: "enemy_fs2_starved_dog", name: "굶은 들개", art: "generated-enemy-hound-hell", level: 6, style: "dash", stats: { maxHp: 150, maxMp: 0, attack: 74, defense: 20, mind: 20, agility: 66 }, skills: ["skill_attack"], exp: 55 },
  { id: "enemy_fs2_ash_snake", name: "재뱀", art: "generated-enemy-snake-viper", level: 7, style: "slither", stats: { maxHp: 180, maxMp: 0, attack: 78, defense: 30, mind: 30, agility: 40 }, skills: ["skill_attack"], exp: 65 },
];
/** 무리 — 숲 어귀(밤 숲)의 들개·까마귀는 밤 겹, 재의 들판·마을 터의 도깨비·뱀·골렘은 잿빛 연기 겹. 배경 그림(숲·들판)은 맵 battleBackground 가 정한다. */
const ASH_TROOPS: { id: string; name: string; members: string[]; night?: boolean }[] = [
  { id: "troop_fs2_ash_wisps", name: "잿불 도깨비 떼", members: ["enemy_fs2_ash_wisp", "enemy_fs2_ash_wisp", "enemy_fs2_ash_wisp"] },
  // 마을 터 길목은 둘 — 들판 셋을 공격만으로 겨우 넘기면(엘레나가 쓰러진 채) 곧바로 다시 셋을 만나 꼼짝없이 졌다(2026-10-31 실측).
  { id: "troop_fs2_ash_wisps_pair", name: "잿불 도깨비 둘", members: ["enemy_fs2_ash_wisp", "enemy_fs2_ash_wisp"] },
  { id: "troop_fs2_ash_crows", name: "재까마귀 떼", members: ["enemy_fs2_ash_crow", "enemy_fs2_ash_crow", "enemy_fs2_ash_crow"], night: true },
  { id: "troop_fs2_cinder_golem", name: "숯덩이 골렘", members: ["enemy_fs2_cinder_golem", "enemy_fs2_ash_wisp"] },
  { id: "troop_fs2_starved_dogs", name: "굶은 들개", members: ["enemy_fs2_starved_dog", "enemy_fs2_starved_dog", "enemy_fs2_starved_dog"], night: true },
  { id: "troop_fs2_ash_snakes", name: "재뱀", members: ["enemy_fs2_ash_snake", "enemy_fs2_ash_snake", "enemy_fs2_ash_crow"] },
];
/** 잿빛 들판·불탄 마을 터 전투 — 들판 그림에 잿빛 연기·불티를 덮는다(낮 올리브 들판으로 뜨던 문제). */
const ASH_LAYERS = [{ preset: "smoke" }, { preset: "embers", opacity: 60 }];
/** 밤 광장 전투 — 남색 밤 겹 + 별. */
const NIGHT_LAYERS = [{ preset: "night" }, { preset: "stars", opacity: 70 }];

const ENEMY_TOOL_FIELDS = new Set(["id", "name", "speciesId", "monsterResourceId", "battleScalePercent", "collapseEffect", "hideHp", "damageTypeRates", "criticalHit", "attackOptions", "skillIds", "level", "stats", "rewards", "actions", "reactions", "stealItems", "stateRates", "elementRates"]);
function ashFoes(project: Project, exec: Exec): void {
  const base = project.database.enemies.find((e) => e.id === "enemy_fs_wolf");
  if (!base) throw new Error("[fallen-star act2] enemy_fs_wolf 가 없다");
  for (const f of ASH_FOES) {
    const rec = JSON.parse(JSON.stringify(base)) as Rec;
    Object.assign(rec, {
      id: f.id, name: f.name, level: f.level, monsterResourceId: f.art, stats: f.stats, skillIds: f.skills,
      actions: f.skills.map((skillId, i) => ({ skillId, priority: i === 0 ? 7 : 8, condition: { kind: "always" }, switchOnAfterAction: { enabled: false }, switchOffAfterAction: { enabled: false } })),
      rewards: { exp: f.exp, gold: 14, dropRatePercent: 0, drops: [{ itemId: "item_potion", ratePercent: 8, quantity: 1, condition: { kind: "always" } }] },
      ...(f.elementRates ? { elementRates: { ...(base as unknown as Rec).elementRates as Rec, ...f.elementRates } } : {}),
    });
    delete rec.lungeSpeedPercent;
    // upsert_enemy 가 받는 칸만 넘긴다(graphicHue·transparent·flying 은 도구 밖 — 전투가 읽지 않는다).
    for (const key of Object.keys(rec)) if (!ENEMY_TOOL_FIELDS.has(key)) delete rec[key];
    exec(project, "upsert_enemy", { enemy: rec });
  }
  for (const t of ASH_TROOPS) exec(project, "upsert_troop", { troop: { id: t.id, name: t.name, enemyIds: t.members, backdropLayers: t.night ? NIGHT_LAYERS : ASH_LAYERS } });
}

/**
 * 「불탄」 새벽샘 — 웨이브 장소 「폐허 마을」은 초록 풀밭에 멀쩡한 집이라 「마을은 불탔다」는 글과 어긋났다(2026-10-31 첫 플레이·감독 검수).
 * scripts/content/fallen-dawnwell-ash/recolor.py 가 원본 칸 화소를 옮기고 칠만 바꾼 시트를 만든다(새 그림 없음):
 *   땅·풀 → 재의 들판 밝기의 중립 회색, 흙길 → 밝은 잿빛 흙(땅과 대비), 지붕 → 숯, 벽 → 그을음,
 *   광장 둘레 집 넷은 지붕이 내려앉음(잘린 가장자리 숯·불씨, 벽에 흘러내린 그을음), 바깥에서 잠긴 집만 지붕이 남는다(이야기 그대로),
 *   북쪽 출구까지 이어진 흙길(길 자리 고목 한 그루 걷음), 서쪽 길 한가운데 시커먼 잿더미(기억 셋째).
 * 그 시트를 이 맵 전용 타일셋으로 넣고 1층·3층을 생성 배열로 바꾼다. 통행·층은 각 시트 칸이 온 원래 칸 값을 그대로 쓴다.
 */
const FS2_DAWN_ASH_TILESET = "fs2_dawnwell_ash";
function ashDawnwell(project: Project, map: GameMap): void {
  const wave = project.tilesets[map.tilesetId];
  if (!wave) throw new Error(`[fallen-star act2] ${map.id}: 타일셋 ${map.tilesetId} 이 없다`);
  if (map.width !== DAWNWELL_ASH_SIZE.width || map.height !== DAWNWELL_ASH_SIZE.height) {
    throw new Error(`[fallen-star act2] 새벽샘 재 시트(${DAWNWELL_ASH_SIZE.width}×${DAWNWELL_ASH_SIZE.height})와 맵(${map.width}×${map.height}) 크기가 다르다 — recolor.py 를 다시 돌릴 것`);
  }
  const cols = DAWNWELL_ASH_COLS;
  const count = Math.ceil(DAWNWELL_ASH_PASS.length / cols) * cols;
  const src = (i: number): number => DAWNWELL_ASH_PASS[i] ?? -1;
  project.assets.uploaded[FS2_DAWN_ASH_TILESET] ??= { id: FS2_DAWN_ASH_TILESET, name: "새벽샘 터 · 재 (웨이브 폐허 마을 다시 칠함)", kind: "tileset", dataUrl: DAWNWELL_ASH_PNG, meta: { tileSize: 16 } } as never;
  const open = { up: true, down: true, left: true, right: true };
  project.tilesets[FS2_DAWN_ASH_TILESET] = {
    id: FS2_DAWN_ASH_TILESET, name: "새벽샘 터 · 재", image: { type: "uploaded", id: FS2_DAWN_ASH_TILESET }, kind: "custom",
    ...(wave.family ? { family: wave.family } : {}), tileSize: 16, tilesPerRow: cols, count,
    passability: Array.from({ length: count }, (_, i) => structuredClone(src(i) >= 0 ? wave.passability[src(i)] ?? open : open)),
    priority: Array.from({ length: count }, (_, i) => (src(i) >= 0 ? wave.priority[src(i)] ?? "lower" : "lower")),
    terrain: Array.from({ length: count }, (_, i) => (src(i) >= 0 ? wave.terrain[src(i)] ?? 0 : 0)),
    tileMeta: Array.from({ length: count }, () => ({ label: "새벽샘 터 · 재", description: "웨이브 폐허 마을 칸을 불탄 마을로 다시 칠함" })),
  } as unknown as Project["tilesets"][string];
  map.lowerTiles = [...DAWNWELL_ASH_LOWER];
  map.upperTiles = [...DAWNWELL_ASH_UPPER];
  map.lowerOverlayTiles = map.lowerTiles.map(() => -1);
  map.upperOverlayTiles = map.lowerTiles.map(() => -1);
  map.tilesetId = FS2_DAWN_ASH_TILESET;
}

function dawnwell(project: Project, exec: Exec): void {
  ensureSwitch(project, SW_CERT, "B5: 세린의 정착 확인서");
  SW_MEMS.forEach((id, i) => ensureSwitch(project, id, `B5: 새벽샘 기억 ${i + 1}`));
  exec(project, "upsert_item", { item: {
    id: FS2_CERT_ITEM, name: "반쯤 탄 정착 확인서", type: "special", occasion: "never", consumable: false, price: 0,
    description: "천문대 서랍의 것과 같은 양식이다.\n서명란에 「기록자 세린」, 그 밑에\n삐뚤빼뚤한 아이 글씨로 「엄마 문 열어」.",
  } });
  ashFoes(project, exec);
  // 새벽샘 터 — 되살린 버들항 웨이브 장소 「폐허 마을」을 그대로 가져온다(무너진 예배당·마른 우물 광장·반쯤 무너진 집 여섯).
  // 바깥에서 잠긴 집은 광장 남동쪽 돌집 — 지붕이 남은 단 한 채. 칸 좌표는 act2Places.ts DAWN_SPOTS.
  importWavePlace(project, exec, WAVE_RUINED_VILLAGE, FS2_DAWNWELL_ID, "새벽샘 터");
  ashDawnwell(project, M(project, FS2_DAWNWELL_ID));
  DAWN.kept = { ...DAWN_SPOTS.kept };
  DAWN.front = { ...DAWN_SPOTS.front };
  exec(project, "set_map_properties", { mapId: FS2_DAWNWELL_ID, mapRole: "field" });
  exec(project, "set_scene_mood", {
    mapId: FS2_DAWNWELL_ID, applyMode: "map",
    lighting: { ambient: 0.45, color: "#45444c" }, weather: { kind: "fog", intensity: 0.22 },
  });
  // 재의 들판(두 번째 들판) — 숲길 도구가 지은 들판을 되살린 웨이브 장소 「재의 들판」(화산 지대 필드의 남쪽 재 평원)으로 바꾼다.
  // 숲 어귀 북쪽 끝 출구는 그 자리 그대로 새 들판 남쪽 오솔길에 다시 잇는다.
  const [north1, field] = FS2_NORTH_ROUTE.mapIds;
  const gates = replaceWithWavePlace(project, exec, field!, WAVE_ASH_PLAIN, "재의 들판");
  if (!gates.length) throw new Error("[fallen-star act2] 숲 어귀에서 재의 들판으로 가는 출구가 없었다");
  exec(project, "create_transfer_pair", { a: { mapId: gates[0]!.mapId, x: gates[0]!.x, y: gates[0]!.y }, b: { mapId: field!, ...ASH_SPOTS.entry } });
  FS2_NORTH_ROUTE.entries[1] = { ...ASH_SPOTS.entry };
  // 재의 들판 북쪽 끝 오솔길 → 마을 터 남쪽 문기둥.
  exec(project, "create_transfer_pair", { a: { mapId: field!, ...ASH_SPOTS.north }, b: { mapId: FS2_DAWNWELL_ID, ...DAWN_SPOTS.entry } });
  DAWN.entry = { ...DAWN_SPOTS.entry };
  requireReach(project, field!, ASH_SPOTS.entry, { 북쪽: ASH_SPOTS.north, 도깨비: ASH_SPOTS.wisps, 재뱀: ASH_SPOTS.snakes, 골렘: ASH_SPOTS.golem });
  requireReach(project, FS2_DAWNWELL_ID, DAWN_SPOTS.entry, {
    북쪽: DAWN_SPOTS.north, "잠긴 집 앞": DAWN_SPOTS.front, 도깨비: DAWN_SPOTS.wisps, 결정: DAWN_SPOTS.save,
    ...Object.fromEntries(DAWN_SPOTS.memStand.map((c, i) => [`기억${i + 1} 앞`, c])),
  });
  // 보이는 적 — 난이도는 들판 남쪽(도깨비 Lv7) → 북쪽 고원(재뱀 Lv7, 비켜 가도 되는 골렘 Lv8 정예가 짐 상자를 지킨다) → 마을 터(도깨비).
  // 알아채기·돌진은 detection() 이 종류별로 정한다(들짐승·도깨비는 보면 달려와 덮치고, 뱀·골렘은 느린 정예).
  const foe = (mapId: string, troopId: string, x: number, y: number, style: string, respawnSec = 90): void => {
    exec(project, "place_field_enemy", { mapId, x, y, troopId, behavior: "chase", patrol: { length: 2, axis: x % 2 ? "horizontal" : "vertical" },
      sightRange: 6, vision: "cone", pace: "normal", approachStyle: style, respawnSec, checkpointOnEntry: true });
  };
  for (const mapId of [north1!, field!]) exec(project, "set_map_properties", { mapId, mapRole: "field" });
  // 전투 배경 — 밤 숲 어귀는 숲, 재의 들판·마을 터는 바위 그림(황무지·화산지대와 같은 갈래 — 들판 그림은 초록 풀이라 잿빛 땅과 어긋났다).
  // 무리마다 밤·잿빛 연기·불티 겹이 덮는다.
  exec(project, "set_map_properties", { mapId: north1!, battleBackground: "battle-scenery-forest" });
  for (const mapId of [field!, FS2_DAWNWELL_ID]) exec(project, "set_map_properties", { mapId, battleBackground: "battle-scenery-cave" });
  // 재의 들판 — 옅은 연기 + 해 질 녘 잿빛 빛(짙은 안개는 잿빛 땅을 하얗게 덮었다).
  exec(project, "set_scene_mood", { mapId: field!, applyMode: "map", weather: { kind: "fog", intensity: 0.22 }, lighting: { ambient: 0.4, color: "#4c4c54" } });
  const W = (id: string) => M(project, id).width;
  // 숲 어귀 — 숲지기 땅(B4 도착선) 너머 숲길에. 맵이 숲 어귀(남쪽 풀밭·북쪽 숲)라 맵 가운데 칸은 나무일 수 있다 — 걸어 닿는 가장 가까운 칸으로.
  const northOpen = walkSteps(project, M(project, north1!), { x: FS2_NORTH_ROUTE.entry.x, y: FS2_NORTH_ROUTE.entry.y - 1 });
  // 가까운 칸부터 차례로 세워 본다 — 도구가 거절하면(출입구 2칸 안·이미 선 무리 곁) 다음 칸으로. 숲 어귀가 넓어진 뒤(2026-11-01)
  // 안쪽 줄이 좁아져 까마귀가 들개 칸·북쪽 출구 곁을 골라 조용히 빠졌다 — 그러면 뒤 싸움 도착 레벨이 한 단 낮아져 승률표가 어긋난다.
  const near1 = (x: number, y: number, avoid: readonly Cell[] = []): Cell[] => [...northOpen.keys()].map((k) => { const [cx, cy] = k.split(",").map(Number); return { x: cx!, y: cy! }; })
    // 도착선에서 여덟 줄 넘게 안쪽 — 네 줄이면 브람의 고백이 끝나자마자 들개가 덮쳤다(VQA 2026-10-30).
    .filter((c) => c.y < FS2_NORTH_ROUTE.treeline - 1 - 8)
    .filter((c) => avoid.every((a) => Math.abs(a.x - c.x) + Math.abs(a.y - c.y) >= 3))
    .sort((a, b) => Math.abs(a.x - x) + Math.abs(a.y - y) - (Math.abs(b.x - x) + Math.abs(b.y - y)));
  const placeNear = (troopId: string, x: number, y: number, style: string, avoid: readonly Cell[] = []): Cell | undefined => {
    let last = "";
    for (const at of near1(x, y, avoid).slice(0, 24)) {
      try { foe(north1!, troopId, at.x, at.y, style); return at; } catch (error) { last = String((error as Error).message).slice(0, 160); }
    }
    console.warn(`[fallen-star act2] 숲 어귀 ${troopId} 세울 칸 없음: ${last}`);
    return undefined;
  };
  const dogs = placeNear("troop_fs2_starved_dogs", Math.floor(W(north1!) / 2) - 2, 3, "dash");
  const crows = placeNear("troop_fs2_ash_crows", Math.floor(W(north1!) / 2) - 5, 2, "swoop", dogs ? [dogs] : []);
  // 숲길 문턱은 B4 숲지기 땅 줄이 정해진 뒤(northGateEvents)에 건다 — applyFallenAct2Opening.
  FOREST_BEASTS.mapId = north1!;
  FOREST_BEASTS.cells = [dogs, crows].filter((c): c is Cell => !!c);
  foe(field!, "troop_fs2_ash_wisps", ASH_SPOTS.wisps.x, ASH_SPOTS.wisps.y, "float");
  foe(field!, "troop_fs2_ash_snakes", ASH_SPOTS.snakes.x, ASH_SPOTS.snakes.y, "slither");
  // 골렘은 하나 — 이기면 다시 안 나온다. 피해 갈 수 있는 정예(느리고 돌진 없음). 동쪽 유황 벌판의 짐 상자 앞에 선다.
  foe(field!, "troop_fs2_cinder_golem", ASH_SPOTS.golem.x, ASH_SPOTS.golem.y, "lumber", 0);
  exec(project, "place_chest", { mapId: field!, x: ASH_SPOTS.chest.x, y: ASH_SPOTS.chest.y, contents: { itemId: "item_hi_potion", gold: 150 }, name: "타다 남은 짐 상자", id: "ev_fs2_ash_chest" });
  // 마을 터 — 서쪽 무너진 집들 사이 길목에 도깨비 한 무리.
  foe(FS2_DAWNWELL_ID, "troop_fs2_ash_wisps_pair", DAWN_SPOTS.wisps.x, DAWN_SPOTS.wisps.y, "float");
  // 별빛 결정 — 마을 터 입구 곁. 들판 도깨비불(공격만이면 아슬아슬)을 넘긴 뒤 숨 고르는 자리라 파티를 회복한다 —
  // 쓰러진 엘레나를 일으킬 길이 없던 채 마을 길목 도깨비불을 만나 지던 것(2026-10-31 실측). 웨이브 칩셋에는 버들항 받침 수정 조각이 없어 기본 크리스탈 칩으로 세운다.
  exec(project, "place_savepoint", { mapId: FS2_DAWNWELL_ID, x: DAWN_SPOTS.save.x, y: DAWN_SPOTS.save.y, id: "ev_fs2_dawnwell_save", name: "별빛 결정", mode: "slot",
    prompt: "기록하시겠습니까?", sparkleRadius: 2, heal: true });
}
/** 버들항 구역 키트 가운데 칸 — 그을린 바닥 칠하기용. */
function kitCenterTile(project: Project, tilesetId: string, kitId: string): number {
  const kit = project.tilesets[tilesetId]?.structureKits?.find((k) => k.id === kitId) as { width: number; height: number; rows: { tiles: number[] }[] } | undefined;
  const tile = kit?.rows[Math.floor(kit.height / 2)]?.tiles[Math.floor(kit.width / 2)];
  if (tile === undefined || tile < 0) throw new Error(`[fallen-star act2] 키트 ${kitId} 가 없다`);
  return tile;
}

/**
 * 재의 들판 — 들불이 숲 사이 빈터를 태웠다. 숲 덩이(두 겹 수관·줄기)는 그대로 두고, 나무가 없는 빈터 땅만 그을린 흙·잿빛 마당 얼룩으로,
 * 풀꽃·고사리는 덩어리 진 곳에서만 불씨 자국·자갈로(나머지는 지운다), 빈터 가장자리에 마른 고목 덩이 몇(고목 + 그루터기·숯더미).
 * 북쪽 숲 어귀는 바닥을 태우지 않는다(2026-10-31) — 마른 고목 덩이는 자리가 나는 빈터에만(지금 판은 0곳). 불탄 땅은 재의 들판(B5)이 맡는다.
 * (v1.25 1차 시도: 마을용 그을림 도구를 숲길 맵에 그대로 썼더니 위층 나무만 걷혀 수관 사이에 통나무·숯더미가 박혔다 — 그래서 빈터만 다룬다.)
 */
function scorchAshFields(project: Project, exec: Exec): void {
  const [north1] = FS2_NORTH_ROUTE.mapIds;
  const edgeY = FS2_B4.edge[0]?.y ?? 0;
  // 이 함수는 숲 어귀(north1)만 칠한다 — 재의 들판은 웨이브 칩셋이라 그 칩셋을 읽으면 버들항 키트가 없다.
  const tileset = project.tilesets[M(project, north1!).tilesetId];
  const meta = tileset?.tileMeta ?? [];
  const grafts = new Map((tileset?.tileGrafts ?? []).map((g) => [g.targetTile, g.sourceChipset]));
  const tags = (t: number | undefined): readonly string[] => (t === undefined || t < 0 ? [] : meta[t]?.tags ?? []);
  const isTreeish = (t: number | undefined): boolean => t !== undefined && t >= 0 && (tags(t).includes("tree") || grafts.get(t) === "tex_beodeul_forest_trunks" || grafts.get(t) === "tex_beodeul_nature");
  const base = kitCenterTile(project, M(project, north1!).tilesetId, "bd-pick-temple-ruins-floor-dirt");
  const gravel = kitCenterTile(project, M(project, north1!).tilesetId, "bd-pick-mining-valley-ground-rock");
  const kitUpper = (id: string): number => {
    const kit = tileset?.structureKits?.find((k) => k.id === id) as { rows: { upperTiles?: number[] }[] } | undefined;
    return kit?.rows[0]?.upperTiles?.find((t) => t >= 0) ?? -1;
  };
  const embers = ["bd-pick-volcano-cave-ember-a", "bd-pick-mountain-pass-scree-a", "bd-pick-mountain-pass-scree-b"].map(kitUpper).filter((t) => t >= 0);
  const hash = (a: number, b: number, c: number): number => (((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) >>> 0) % 100;
  // 재의 들판은 dawnwell() 이 되살린 웨이브 장소로 바꾼다 — 여기는 숲 어귀(north1)만.
  for (const [mapId, seed] of [[north1!, 11]] as const) {
    const map = M(project, mapId);
    const W = map.width;
    const yMax = mapId === north1 ? Math.max(0, edgeY - 4) : map.height;
    const layers = [map.lowerTiles, map.lowerOverlayTiles, map.upperTiles, map.upperOverlayTiles];
    // 바꾸기 전에 빈터 칸을 정해 둔다(바꾼 뒤엔 풀 칸이 아니라 고목 자리를 못 찾았다).
    const openMask = new Uint8Array(W * map.height);
    for (let i = 0; i < W * map.height; i += 1) {
      const lo = map.lowerTiles[i];
      if (!layers.some((l) => isTreeish(l?.[i])) && lo !== undefined && lo >= 0 && (tags(lo).includes("grass") || grafts.get(lo) === "tex_beodeul_ground")) openMask[i] = 1;
    }
    const open = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < W && y < map.height && openMask[y * W + x] === 1;
    // 바닥은 칠하지 않는다(2026-10-31) — 모랫길을 자갈로, 빈터를 탄 흙으로 바꾸던 판은 경계 오토타일이 없어 회색 계단·갈색 네모 판이
    // 숲 한가운데 박혔다(사용자: 「엉망진창」). 들불 자국은 북쪽 출구 가까이 마른 고목 덩이로만 예고하고, 재의 들판은 다음 맵(B5)이 맡는다.
    void base; void gravel; void embers;
    // 마른 고목 덩이 — 빈터 가장자리(숲에서 한두 칸) 세 곳, 서로 8칸 넘게 떨어뜨린다.
    const anchors: Cell[] = [];
    const spots: Cell[] = [];
    for (let y = 2; y < yMax - 5; y += 1) for (let x = 2; x < W - 4; x += 1) spots.push({ x, y });
    spots.sort((a, b) => hash(a.x, a.y, seed + 3) - hash(b.x, b.y, seed + 3) || a.y - b.y || a.x - b.x);
    for (const { x, y } of spots) {
      if (anchors.length >= 3) break;
      if (anchors.some((a) => Math.abs(a.x - x) + Math.abs(a.y - y) < 9)) continue;
      let ok = true;
      for (let dy = 0; dy < 4 && ok; dy += 1) for (let dx = 0; dx < 3 && ok; dx += 1) ok = open(x + dx, y + dy) && isPassable(project, map, x + dx, y + dy) && (map.upperTiles[(y + dy) * W + x + dx] ?? -1) < 0;
      if (!ok || map.events.some((e) => Math.abs(e.x - (x + 1)) + Math.abs(e.y - (y + 2)) <= 4)) continue;
      // 길(모랫길)에서 두 칸 떼고, 숲에서 세 칸 안쪽 — 빈터 한가운데 혼자 서지 않게.
      let nearPath = false, nearForest = false;
      for (let dy = -2; dy <= 5; dy += 1) for (let dx = -2; dx <= 4; dx += 1) {
        const xx = x + dx, yy = y + dy;
        if (xx < 0 || yy < 0 || xx >= W || yy >= map.height) continue;
        const ii = yy * W + xx;
        if (tags(map.lowerTiles[ii]).includes("sand")) nearPath = true;
        if (layers.some((l) => isTreeish(l?.[ii]))) nearForest = true;
      }
      if (nearPath || !nearForest) continue;
      try {
        exec(project, "stamp_object", { objectId: "kit:beodeul_city/bd-pick-swamp-stilt-snag", mapId, x, y });
        anchors.push({ x, y });
        for (const [dx, dy, id] of [[3, 3, "bd-pick-deep-forest-path-stump"], [-1, 3, "bd-pick-volcano-cave-coal-pile"]] as const) {
          try { exec(project, "stamp_object", { objectId: `kit:beodeul_city/${id}`, mapId, x: x + dx, y: y + dy }); } catch { /* 곁가지 — 자리 없으면 건너뛴다 */ }
        }
      } catch { /* 도장이 거절 — 다음 자리 */ }
    }
  }
}

const DAWN: { kept: { x: number; y: number; w: number; h: number; kitId?: string }; entry: Cell; front: Cell } = { kept: { x: 0, y: 0, w: 0, h: 0 }, entry: { x: 0, y: 0 }, front: { x: 0, y: 0 } };

function dawnwellEvents(project: Project): void {
  const town = M(project, FS2_DAWNWELL_ID);
  // 남은 집의 문 — 문 앞 칸 바로 위(문 그림 칸). 그 칸에 원본 이벤트가 있으면 대신한다.
  const door: Cell = { x: DAWN.front.x, y: DAWN.front.y - 1 };
  town.events = town.events.filter((e) => !(e.x === door.x && e.y === door.y));
  // 기억 셋(Q7) — 마을 터 세 곳. 다 보면 잠긴 문을 연다.
  const mems: { at: Cell; lines: [string, string][]; again: string }[] = [
    { at: DAWN_SPOTS.mems[0]!, lines: [["", "그을린 우물 둘레에 작은 손자국이 찍혀 있다."], [ELENA, "아이가… 여기서 물을 마셨나 봐."]], again: "마른 우물. 작은 손자국." },
    { at: DAWN_SPOTS.mems[1]!, lines: [["", "잿더미에 반쯤 묻힌 종이 등.\n물에 띄우는 등이다."], [KAEL, "대답의 등이야. 여기서도 띄웠구나."]], again: "잿더미 속 종이 등." },
    { at: DAWN_SPOTS.mems[2]!, lines: [["", "길 한가운데 잿더미에 장갑 한 짝.\n안쪽에 실로 「ㅅ」을 떠 놓았다."], [KAEL, "…발렌 장갑이랑 같은 실이야."]], again: "잿더미. 장갑 한 짝이 있던 자리." },
  ];
  mems.forEach((m, i) => {
    const id = `ev_fs2_dawn_mem_${i}`;
    // 우물·잿더미 그 자체가 조사 칸이다 — 그 앞에서 몸을 대고 조사한다(풀숲 위 보이지 않는 칸이던 것을 고침).
    addEvent(town, id, "새벽샘의 흔적", m.at, [
      page(`${id}_p`, "흔적", [], [...m.lines.map(([who, body]) => who ? say(who, body) : narrate(body)), setSw(SW_MEMS[i]!)]),
      page(`${id}_seen`, "본 흔적", [sw(SW_MEMS[i]!)], [narrate(m.again)]),
    ]);
  });
  const allMems: Condition[] = SW_MEMS.map((id) => sw(id));
  addEvent(town, "ev_fs2_dawn_door", "바깥에서 잠긴 문", door, [
    page("ev_fs2_dawn_door_p", "잠긴 문", [], [
      narrate("이 집만 무너지지 않았다.\n빗장이 바깥에 걸려 있다."),
      narrate("문 아래쪽, 아이 키 높이에 작은 주먹 자국 셋."),
      say(ELENA, "문이 바깥에서 잠겨 있었어.\n안에 있는 사람이 못 나오게."),
      say(KAEL, "마을부터 둘러보자."),
    ]),
    page("ev_fs2_dawn_door_open", "빗장을 연다", [...allMems, sw(SW_CERT, false)], [
      cutBegin(),
      se("cc0-se-osx-door-open"),
      narrate("빗장을 들어 올린다. 서른 해 만에 문이 열린다."),
      narrate("안은 텅 비어 있다. 탁자 위에 반쯤 탄 종이 한 장."),
      se("cc0-se-osx-bell-01"),
      item(FS2_CERT_ITEM, 1),
      narrate("「반쯤 탄 정착 확인서」를 얻었다.", { context: "system" }),
      say(ELENA, "천문대 서랍에 있던 양식이랑 같아.\n서명란에… 「기록자 세린」."),
      say(ELENA, "그 밑에 아이 글씨가 있어.\n「엄마 문 열어」."),
      say(KAEL, "대답하려던 사람을 가둔 거야.\n…규약 넷째 줄대로."),
      emote("player", "ellipsis", 900),
      say(ELENA, "「ㅅ」. 장갑 안쪽 첫 획이랑 같아."),
      setSw(SW_CERT),
      cutLabel(),
      cutEnd(),
    ]),
    page("ev_fs2_dawn_door_after", "빈 집", [sw(SW_CERT)], [narrate("빈 집이다. 재 냄새만 남았다.")]),
  ]);
  void DAWN.entry;
}

// ════════════════════════════════════════════════════════════════════
// 9. B6 새라 — 북방 관문 요새: 새벽샘 북쪽 → 요새(경비견·순찰 기사) → 성벽 위 새라 + 경비견 둘. 지면 감방에서 다시. 이기면 선택 1, 합류.
// ════════════════════════════════════════════════════════════════════

export const FS2_FORTRESS_ID = "fs2_fortress";
export const FS2_SARAH_ACTOR = "actor_fs2_sarah";
const FS2_SARAH_ENEMY = "enemy_fs2_sarah";
const FS2_FORT_DOG = "enemy_fs2_fort_dog";
const FS2_SARAH_TROOP = "troop_fs2_sarah";
const FS2_CROSSBOW = "enemy_fs2_fort_crossbow";
const FS2_CROSSBOW_TROOP = "troop_fs2_fort_crossbows";
const FS2_FORT_DOGS = "troop_fs2_fort_dogs";
/** 안뜰(바깥 눈밭) 무리 — 요새 안 무리와 적은 같고 전투 배경만 눈밭. */
const FS2_FORT_DOGS_OUT = "troop_fs2_fort_dogs_out";
const FS2_KNIGHT_TROOP_OUT = "troop_fs2_fort_knights_out";
const SW_SARAH = "sw_fs2_sarah_joined";
const SW_SPEAR_BACK = "sw_fs2_spear_returned";
const SW_SPEAR_KEPT = "sw_fs2_spear_kept";
const SW_SARAH_LOST = "sw_fs2_sarah_lost_once";
/** 2층 성벽 문으로 성벽 위(앞뜰 서쪽 망루 앞)에 막 나왔다 — 새라가 그 자리에서 막아선다(2026-10-30 사용자: 「성벽 위에서 바로 전투」). */
const SW_ON_WALL = "sw_fs2_fort_on_wall";
const VAR_BOND_SARAH = "var_fs2_bond_sarah";
const FS2_STAR_IRON = "item_fs2_star_iron";
const SARAH = "새라";
/** 새라 걷기 칩 — Actor1 #3(붉은 갑옷 창기사). 새 사람 그림은 만들지 않는다. */
const SARAH_CHIP: [string, number] = ["tex_easyrpg_charset_actor1", 3];
/** 요새 방(author_dungeon rooms 문법) — 성문 홀 → 안뜰 → (감방·무기고) → 계단 홀 → 성벽 위. */
/** 2층 요새(계획 B6): 1층 정문 → 안뜰 → 감방·무기고 → 계단 홀 / 2층 막사(레버) → 성벽 위 결투장. */
const FORT_FLOORS = [
  [{ id: "gate", kind: "entrance" }, { id: "yard", kind: "hall" }, { id: "cells", kind: "cell", from: "yard" },
    { id: "armory", kind: "storage", from: "yard" }, { id: "stair", kind: "hall" }],
  [{ id: "landing", kind: "entrance" }, { id: "barracks", kind: "storage" }, { id: "watch", kind: "hall", from: "landing" }, { id: "rampart", kind: "boss", from: "watch" }],
];
export const FS2_FORT_TOP_ID = "fs2_fortress_f2";
type FortRoom = { id: string; kind: string; x: number; y: number; w: number; h: number; spots: Cell[] };
const FORT: { sarah: Cell; cell: Cell; rooms: FortRoom[]; top: FortRoom[] } = { sarah: { x: 0, y: 0 }, cell: { x: 0, y: 0 }, rooms: [], top: [] };

// ── 새라의 기술·직업·연계기 (계획 4-2) ──────────────────────────────
const FS2_LANCER_CLASS = "class_fs2_lancer";
export const FS2_SKILL_PIERCE = "skill_fs2_pierce_lance";
export const FS2_SKILL_HOLD = "skill_fs2_hold_line";
export const FS2_SKILL_COVER = "skill_fs2_cover";
/** 유대 3 에 새라가 배우는 기술 — 쌍창 돌파의 열쇠. */
const FS2_SKILL_HEADS_UP = "skill_fs2_heads_up";
/** 유대 3 에 엘레나가 배우는 기술 — 불꽃 십자참·겹의 열쇠. */
const FS2_SKILL_EMBER_KEEP = "skill_fs2_ember_keep";
export const FS2_COMBO_TWIN_LANCE = "combo_fs2_twin_lance";
export const FS2_COMBO_THUNDER_LANCE = "combo_fs2_thunder_lance";
export const FS2_COMBO_EMBER_WALL = "combo_fs2_ember_wall";
export const FS2_COMBO_FROST_STARS = "combo_fs2_frost_stars";
export const FS2_COMBO_FLAME_CROSS_TWIN = "combo_fs2_flame_cross_twin";
const PIERCED = "state_fs_pierced";

/**
 * 새라의 관통상이 2막 잡목에 걸리게 한다. 1막은 「다른 적은 관통상에 걸리지 않는다」(act1Finale.ts)로 그때 있던 모든 적에 E 를 거는데,
 * 2막 적은 1막 기록(숲늑대 등)을 복제해 그 E 를 물려받았다 — 꿰뚫는 창·쌍창 돌파·뇌창·서리 별무리가 약속한 관통상이
 * 2막 적 51종 어디에도 안 걸렸다(fs-vqa-fix-all). 보통 적만 기본 배율로 되돌린다.
 * 남기는 E: 우물 보스(피해 숫자가 번개를 가리켜야 한다, #4517)·새라 결투·재의 회수자와 그 부분·우두머리(정예) —
 * 마법 3배가 보스·우두머리 배율을 바꾸지 않게. 1막 적(달빛의 용 퍼즐)은 그대로다.
 * 잡목 무리 나누기·우두머리 복제가 끝난 뒤(applyFallenMobBalance 다음)에 부른다.
 */
export const FS2_PIERCE_IMMUNE = [
  "enemy_fs2_well_beast", "enemy_fs2_sarah",
  "enemy_fs2_ash_collector", "enemy_fs2_collector_eye_grab", "enemy_fs2_collector_eye_burn", "enemy_fs2_swallowed_fire",
] as const;
export function letAct2PierceWoundLand(project: Project): string[] {
  const keep = new Set<string>(FS2_PIERCE_IMMUNE);
  const changed: string[] = [];
  for (const enemy of project.database.enemies) {
    if (!enemy.id.startsWith("enemy_fs2_") || keep.has(enemy.id)) continue;
    const rates = { ...(enemy.stateRates ?? {}) } as Record<string, string>;
    if (rates.state_fs_elite_aura === "A" || rates[PIERCED] !== "E") continue;
    delete rates[PIERCED];
    enemy.stateRates = rates as EnemyRecord["stateRates"];
    changed.push(enemy.id);
  }
  return changed;
}

function sarahKit(project: Project, exec: Exec): void {
  exec(project, "upsert_skill", { skill: {
    id: FS2_SKILL_PIERCE, name: "꿰뚫는 창", scope: "enemy", type: "normal", power: 72, variance: 12, hitRate: 98, criticalRate: 15,
    description: "창끝에 온 체중을 싣는다.\n단단한 적도 꿰뚫어 「관통상」을 남긴다.",
    mpCost: { flat: 4, percentMax: 0 }, effect: { kind: "damage", statistic: "attack", affects: "hp" }, elementId: "spear",
    stateEffects: [{ stateId: PIERCED, chance: 100, operation: "add" }], animationId: "anim_gen_slash_steel", retroChoreographyId: "skill_dragoon_lance_thrust",
  } });
  exec(project, "upsert_skill", { skill: {
    id: FS2_SKILL_HOLD, name: "막아서기", scope: "self", type: "normal", power: 0, variance: 0, hitRate: 100,
    description: "창을 가로로 들고 앞을 막아선다.\n3턴 동안 적의 공격을 새라가 받고\n방어가 오른다.",
    mpCost: { flat: 3, percentMax: 0 }, effect: { kind: "support" },
    stateEffects: [{ stateId: "state_taunt", chance: 100, operation: "add" }, { stateId: "state_defense_up", chance: 100, operation: "add" }],
    animationId: "anim_gen_power_aura", retroChoreographyId: "skill_guard_taunt",
  } });
  const cover = project.database.skills.find((s) => s.id === "skill_motion_cover");
  exec(project, "upsert_skill", { skill: {
    id: FS2_SKILL_COVER, name: "감싸기", scope: "self", type: "normal", power: 20, variance: 10, hitRate: 96,
    description: "동료 앞으로 몸을 던진다.\n2턴 동안 동료 하나에게 가는 공격을\n새라가 대신 맞는다.",
    mpCost: { flat: 6, percentMax: 0 }, effect: { kind: "support" }, stateEffects: [],
    ...(cover?.battleGimmick ? { battleGimmick: cover.battleGimmick } : {}), retroChoreographyId: "chor_builtin_cover",
  } });
  exec(project, "upsert_skill", { skill: {
    id: FS2_SKILL_HEADS_UP, name: "고개 들어라", scope: "ally", type: "normal", power: 0, variance: 0, hitRate: 100,
    description: "동료 어깨를 툭 치며 공격을 올린다.\n「고개 들어라」는 새라의 말버릇이다.\n익히면 카엘과 「쌍창 돌파」를 쓴다.",
    mpCost: { flat: 4, percentMax: 0 }, effect: { kind: "support" }, stateEffects: [{ stateId: "state_attack_up", chance: 100, operation: "add" }],
    animationId: "anim_gen_power_aura",
  } });
  exec(project, "upsert_skill", { skill: {
    id: FS2_SKILL_EMBER_KEEP, name: "불씨 지키기", scope: "ally", type: "normal", power: 0, variance: 0, hitRate: 100,
    description: "손바닥 불씨를 동료에게 건넨다.\n몇 턴 동안 HP가 조금씩 찬다.\n익히면 카엘과 「불꽃 십자참·겹」을 쓴다.",
    mpCost: { flat: 6, percentMax: 0 }, effect: { kind: "support" }, stateEffects: [{ stateId: "state_regen", chance: 100, operation: "add" }],
    animationId: "anim_gen_power_aura",
  } });
  // 창기사 — 용기사 레코드를 복사해 습득표만 북문 기사답게 바꾼다(용 숨결·용혼 대신 막아서기·감싸기).
  // 직업 능력치 곡선은 직업 변경 뒤에만 쓰이고, 새라의 전투 능력치는 배우 곡선이 정한다.
  const dragoon = project.database.classes.find((c) => c.id === "class_dragoon");
  if (!dragoon) throw new Error("[fallen-star act2] class_dragoon 이 없다");
  const lancer = JSON.parse(JSON.stringify(dragoon)) as Rec;
  exec(project, "upsert_class", { class: {
    ...lancer, id: FS2_LANCER_CLASS, name: "창기사",
    learnedSkills: [
      { level: 1, skillId: "skill_attack" }, { level: 1, skillId: FS2_SKILL_PIERCE }, { level: 1, skillId: FS2_SKILL_HOLD },
      // 1막에서 이어 하면 새라는 Lv16 에 들어와 하늘탑에서 Lv18~19 — 감싸기는 합류 다음 레벨, 휩쓸기·높이뛰기는 탑에서(2026-11-01).
      { level: 1, skillId: "skill_dragoon_jump" }, { level: FS_ACT2_JOIN_LEVEL.sarah + 1, skillId: FS2_SKILL_COVER },
      { level: FS_ACT2_JOIN_LEVEL.sarah + 2, skillId: "skill_dragoon_sweeping_lance" },
      { level: FS_ACT2_JOIN_LEVEL.sarah + 2, skillId: "skill_dragoon_high_jump" },
    ],
  } });
}

function sarahCombos(project: Project, exec: Exec): void {
  const HERO = "actor_hero", MAGE = "actor_fs_elena", GUNNER = "actor_fs_iris";
  // 듀얼 — 카엘+새라. 새라 유대 3(고개 들어라)이 열쇠.
  exec(project, "upsert_combo_tech", {
    id: FS2_COMBO_TWIN_LANCE, name: "쌍창 돌파",
    description: "카엘의 돌진 찌르기와 새라의 꿰뚫는 창이\n한 점에 꽂힌다. 적 하나를 두 번 찌르고\n「관통상」을 반드시 남긴다.",
    actorIds: [HERO, FS2_SARAH_ACTOR],
    requires: [{ actorId: HERO, skillId: "skill_hero_rush_pierce" }, { actorId: FS2_SARAH_ACTOR, skillId: FS2_SKILL_HEADS_UP }],
    mpCosts: [{ actorId: HERO, mp: 4 }, { actorId: FS2_SARAH_ACTOR, mp: 5 }],
    scope: "enemy", kind: "damage", statistic: "attack", power: 84, elementId: "spear", hits: 2, combinedStats: true,
    stateEffects: [{ stateId: PIERCED, chance: 100, operation: "add" }],
    choreographyId: "skill_hero_rush_pierce",
  });
  // 듀얼 — 엘레나+새라. 새라가 앞을 막는 동안 엘레나의 불이 창날에 감긴다.
  exec(project, "upsert_combo_tech", {
    id: FS2_COMBO_EMBER_WALL, name: "불씨 창벽",
    description: "새라가 창을 세우고 엘레나가 방벽을 덧씌운다.\n아군 전체에 방어 상승과 물리 반격을 건다.",
    actorIds: [MAGE, FS2_SARAH_ACTOR],
    requires: [{ actorId: MAGE, skillId: "skill_mage_fireball" }, { actorId: FS2_SARAH_ACTOR, skillId: FS2_SKILL_HOLD }],
    mpCosts: [{ actorId: MAGE, mp: 6 }, { actorId: FS2_SARAH_ACTOR, mp: 4 }],
    scope: "allAllies", kind: "support",
    stateEffects: [{ stateId: "state_counter", chance: 100, operation: "add" }, { stateId: "state_defense_up", chance: 100, operation: "add" }],
    choreographyId: "skill_guard_counter",
  });
  // 듀얼 — 새라+이리스(이리스가 돌아온 뒤). 창에 전격을 실어 꽂는다.
  exec(project, "upsert_combo_tech", {
    id: FS2_COMBO_THUNDER_LANCE, name: "뇌창",
    description: "이리스의 광선이 새라의 창끝에 번개를 싣는다.\n적 하나에 큰 번개 피해 · 60% 확률로 관통상. 기계에게 특히 잘 듣는다.",
    actorIds: [FS2_SARAH_ACTOR, GUNNER],
    requires: [{ actorId: FS2_SARAH_ACTOR, skillId: FS2_SKILL_PIERCE }, { actorId: GUNNER, skillId: "skill_gunner_shot" }],
    mpCosts: [{ actorId: FS2_SARAH_ACTOR, mp: 5 }, { actorId: GUNNER, mp: 5 }],
    scope: "enemy", kind: "damage", statistic: "attack", power: 145, elementId: "thunder", combinedStats: true,
    stateEffects: [{ stateId: PIERCED, chance: 60, operation: "add" }],
    choreographyId: "skill_mage_chain_lightning",
  });
  // 트리플 — 엘레나+새라+이리스. 회수자 3단계의 열쇠.
  exec(project, "upsert_combo_tech", {
    id: FS2_COMBO_FROST_STARS, name: "서리 별무리",
    description: "엘레나의 눈보라에 창과 광선이 별처럼 박힌다.\n적 전체에 큰 얼음 피해 · 관통상 60% · 둔화 100%.",
    actorIds: [MAGE, FS2_SARAH_ACTOR, GUNNER],
    requires: [{ actorId: MAGE, skillId: "skill_mage_blizzard" }, { actorId: FS2_SARAH_ACTOR, skillId: FS2_SKILL_PIERCE }, { actorId: GUNNER, skillId: "skill_gunner_snipe" }],
    mpCosts: [{ actorId: MAGE, mp: 9 }, { actorId: FS2_SARAH_ACTOR, mp: 6 }, { actorId: GUNNER, mp: 6 }],
    scope: "allEnemies", kind: "damage", statistic: "mind", power: 140, elementId: "ice", combinedStats: true,
    stateEffects: [{ stateId: PIERCED, chance: 60, operation: "add" }, { stateId: "state_agility_down", chance: 100, operation: "add" }],
    choreographyId: "skill_ranger_storm_arrow",
  });
  // 듀얼 — 카엘+엘레나 강화판. 엘레나 유대(불씨 지키기)가 열쇠.
  exec(project, "upsert_combo_tech", {
    id: FS2_COMBO_FLAME_CROSS_TWIN, name: "불꽃 십자참·겹",
    description: "엘레나가 지켜 온 불씨를\n카엘의 검에 통째로 옮긴다.\n불로 세 번 베고 화상을 반드시 입힌다.",
    actorIds: [HERO, MAGE],
    requires: [{ actorId: HERO, skillId: "skill_hero_cross_slash" }, { actorId: MAGE, skillId: FS2_SKILL_EMBER_KEEP }],
    mpCosts: [{ actorId: HERO, mp: 4 }, { actorId: MAGE, mp: 7 }],
    scope: "enemy", kind: "damage", statistic: "attack", power: 54, elementId: "fire", hits: 3, combinedStats: true,
    stateEffects: [{ stateId: "fs_state_burn", chance: 100, operation: "add" }],
    choreographyId: "skill_hero_cross_slash",
  });
}

export const FS2_FORT_COURT_ID = "fs2_fort_court";
/**
 * 요새 바깥 칸 — 되살린 웨이브 장소 「산악 요새」 원본 좌표(act2Places.ts COURT_SPOTS). B7 서리 가도가 gate·north 를 읽는다
 * (gate = 북쪽 석문 왼쪽 문짝 열, north = 서리 가도에서 돌아오면 서는 칸).
 */
const COURT: { gate: number; north: Cell; keep: Cell; arrive: Cell; sarah: Cell } = {
  gate: COURT_SPOTS.door[0]!.x, north: { ...COURT_SPOTS.north }, keep: { ...COURT_SPOTS.gate[0]! }, arrive: { ...COURT_SPOTS.arrive }, sarah: { ...COURT_SPOTS.sarah },
};

/**
 * 북방 관문 요새 바깥 — 되살린 웨이브 장소 「산악 요새」(남쪽 산길 → 지그재그 오르막 → 골짜기 위 도개교 → 성문 → 앞뜰 → 거대 석문)를 그대로 쓴다.
 * 성문은 쇠창살이 내려져 있다. 도개교 꼭대기에서 성문 망루(요새 안 던전 1층)로 들어가 2층 성벽 문으로 나오면 앞뜰 서쪽 망루 위 —
 * 앞뜰은 성벽 위 높이라 그대로 「성벽 위 결투장」이고, 새라는 거대 석문(북문) 앞을 지킨다.
 */
function fortCourt(project: Project, exec: Exec): void {
  importWavePlace(project, exec, WAVE_MOUNTAIN_FORTRESS, FS2_FORT_COURT_ID, "북방 관문 요새");
  exec(project, "set_map_properties", { mapId: FS2_FORT_COURT_ID, mapRole: "field", battleBackground: "battle-scenery-snow" });
  exec(project, "set_scene_mood", { mapId: FS2_FORT_COURT_ID, applyMode: "map", weather: { kind: "snow", intensity: 0.35 }, lighting: { ambient: 0.35, color: "#5a6478" } });
  // 새벽샘 북쪽 길 ↔ 요새 남쪽 산길 입구.
  exec(project, "create_transfer_pair", { a: { mapId: FS2_DAWNWELL_ID, ...DAWN_SPOTS.north }, b: { mapId: FS2_FORT_COURT_ID, ...COURT_SPOTS.entry } });
  // 산길 입구에서 도개교 꼭대기·바깥 적 자리까지, 쇠창살을 내리면 앞뜰(망루·새라·석문)에는 닿지 않는다.
  const outside = requireReach(project, FS2_FORT_COURT_ID, COURT_SPOTS.entry, {
    ...Object.fromEntries(COURT_SPOTS.gate.map((c, i) => [`성문 앞${i}`, c])), 경비견: COURT_SPOTS.dogs, 순찰기사: COURT_SPOTS.knight,
  }, COURT_SPOTS.portcullis);
  if (outside.has(`${COURT_SPOTS.arrive.x},${COURT_SPOTS.arrive.y}`)) throw new Error("[fallen-star act2] 요새 앞뜰이 성문을 거치지 않고 바깥과 이어진다");
  requireReach(project, FS2_FORT_COURT_ID, COURT_SPOTS.arrive, {
    망루: COURT_SPOTS.tower, 새라: COURT_SPOTS.sarah, 개: COURT_SPOTS.dog, ...Object.fromEntries(COURT_SPOTS.doorFront.map((c, i) => [`석문 앞${i}`, c])),
  }, COURT_SPOTS.portcullis);
  // 개 무리 — 가운데 단 길. 순찰 기사는 northFortress 가 도개교 앞 눈 턱에 세운다.
  exec(project, "place_field_enemy", { mapId: FS2_FORT_COURT_ID, x: COURT_SPOTS.dogs.x, y: COURT_SPOTS.dogs.y, troopId: FS2_FORT_DOGS_OUT, behavior: "chase",
    patrol: { length: 2, axis: "horizontal" }, sightRange: 6, vision: "cone", pace: "normal", approachStyle: "dash", respawnSec: 90, checkpointOnEntry: true });
}

function northFortress(project: Project, exec: Exec, hubId: string): void {
  for (const [id, name] of [[SW_ON_WALL, "B6: 성벽 위에 나왔다"], [SW_SARAH, "B6: 새라 합류"], [SW_SPEAR_BACK, "B6 선택1: 창을 돌려줬다"], [SW_SPEAR_KEPT, "B6 선택1: 창을 맡아 뒀다"], [SW_SARAH_LOST, "B6: 성벽 위에서 한 번 졌다"]] as const) ensureSwitch(project, id, name);
  exec(project, "upsert_item", { item: {
    id: FS2_STAR_IRON, name: "별쇠 조각", type: "special", occasion: "never", consumable: false, price: 0,
    iconResourceId: "cc0-jetrel-gem-sapphire", imageResourceId: "cc0-jetrel-gem-sapphire",
    description: "새라의 창끝에서 떼어 낸 별쇠.\n서리 가도의 행상 베른 공방에서 창 강화 재료로 쓸 수 있다.",
  } });
  sarahKit(project, exec);
  // 새라 — 창기사(꿰뚫는 창·막아서기는 합류 때, 감싸기는 합류 +1). 합류 레벨 = 1막에서 이어 한 파티가 새라에게 닿는 레벨
  // (FS_ACT2_JOIN_LEVEL.sarah = 16, mobBalance). 예전 값 8 은 2막을 Lv6 에서 새로 센 판이었다.
  // 능력치 곡선은 카엘 곡선을 따라간다(HP 6% 많고 방어 +3, 마력 −6) — 예전엔 직업 기본 곡선이라 Lv10 공격 95(카엘 1.8배)였다.
  // 경험 곡선도 파티와 같게(예전 값 1/677/40 은 다른 동료와 레벨이 따로 놀았다).
  const hero = project.database.actors.find((a) => a.id === "actor_hero");
  if (!hero?.parameterCurves || !hero.expCurve) throw new Error("[fallen-star act2] 카엘 곡선이 없다");
  const hc = hero.parameterCurves as unknown as Record<string, number[]>;
  const tweak: Record<string, (v: number) => number> = { maxHp: (v) => Math.round(v * 1.06), defense: (v) => v + 3, mind: (v) => Math.max(1, v - 6) };
  const sarahCurves = Object.fromEntries(Object.entries(hc).map(([k, arr]) => [k, arr.map((v) => (tweak[k] ?? ((x: number) => x))(v))]));
  exec(project, "upsert_actor", { actor: {
    id: FS2_SARAH_ACTOR, name: SARAH, nickname: "북문의 창", classId: FS2_LANCER_CLASS, initialLevel: FS_ACT2_JOIN_LEVEL.sarah, maxLevel: 99,
    faceResourceId: "easyrpg-faceset-actor1-03", characterResourceId: "easyrpg-charset-actor1", characterIndex: 3,
    battleCharacterResourceId: "charset-battler-actor1-3",
    parameterCurves: sarahCurves, expCurve: hero.expCurve,
    initialEquipment: { weapon: "equip_gen_spear_iron", armor: "equip_leather_armor", helmet: "equip_traveler_hat" },
    learnedSkills: [],
  } });
  sarahCombos(project, exec);
  // 적 판 새라·요새 경비견·쇠뇌병 — 1막 창병·B5 들개·병사 레코드를 복사해 그림·능력치만 바꾼다.
  // 모의전(n=40, 카엘+엘레나 Lv8, 카엘 로한의 창, 2026-10-28): 새라+경비견 — 기술 자동 전투 승 100%·파티 행동 11.7(≈6턴)·회복약 1.1·남은 HP 39%,
  //   통상 공격만이면 0% — 기술(엘레나 불·카엘 돌진 찌르기)을 써야 이기는 보스. 지면 요새 감방에서 다시(게임 오버 아님).
  //   VQA 표의 HP ~900 은 6~8턴을 못 채웠다(4턴) — 턴 목표를 따라 1400.
  copyEnemy(project, exec, "enemy_fs_valen_spearman", {
    id: FS2_SARAH_ENEMY, name: SARAH, level: 10, monsterResourceId: "charset-battler-actor1-3",
    stats: { maxHp: 1400, maxMp: 60, attack: 66, defense: 50, mind: 30, agility: 64 },
    stateRates: { state_sleep: "E", state_stop: "E", state_paralysis: "D", state_silence: "D" },
    skillIds: ["skill_attack", "skill_dragoon_lance_thrust", "skill_fs_taunt"],
    actions: [act("skill_attack", 6), act("skill_dragoon_lance_thrust", 5), act("skill_fs_taunt", 3)],
    rewards: { exp: 450, gold: 0, dropRatePercent: 0, drops: [] },
  });
  // 요새 적 경험치는 낮게 — 다 싸워도 새라 앞에서 Lv9 를 넘지 않게(피해 가면 Lv8). 경비견 둘 70 · 기사 둘 120 · 쇠뇌병 둘 90 · 수문장 95.
  copyEnemy(project, exec, "enemy_fs2_starved_dog", {
    id: FS2_FORT_DOG, name: "요새 경비견", level: 8, stats: { maxHp: 200, maxMp: 0, attack: 80, defense: 28, mind: 20, agility: 72 },
    rewards: { exp: 35, gold: 10, dropRatePercent: 0, drops: [potionDrop(8)] },
  });
  copyEnemy(project, exec, "enemy_fs2_watchman", {
    id: FS2_CROSSBOW, name: "요새 쇠뇌병", level: 8, monsterResourceId: "charset-battler-actor1-2",
    stats: { maxHp: 180, maxMp: 0, attack: 82, defense: 26, mind: 10, agility: 66 },
    rewards: { exp: 45, gold: 16, dropRatePercent: 0, drops: [potionDrop(10)] },
  });
  const stone = { previewBackgroundResourceId: "battle-scenery-cave" };
  exec(project, "upsert_troop", { troop: { id: FS2_FORT_DOGS, name: "요새 경비견", enemyIds: [FS2_FORT_DOG, FS2_FORT_DOG], ...stone } });
  exec(project, "upsert_troop", { troop: { id: FS2_KNIGHT_TROOP, name: "순찰 기사", enemyIds: [FS2_FORT_KNIGHT, FS2_FORT_KNIGHT], ...stone } });
  exec(project, "upsert_troop", { troop: { id: FS2_GATE_CAPTAIN_TROOP, name: "요새 수문장", enemyIds: [FS2_FORT_KNIGHT, FS2_FORT_DOG], ...stone } });
  exec(project, "upsert_troop", { troop: { id: FS2_CROSSBOW_TROOP, name: "요새 쇠뇌병", enemyIds: [FS2_CROSSBOW, FS2_CROSSBOW], ...stone } });
  const snowField = { previewBackgroundResourceId: "battle-scenery-snow", backdropLayers: [{ preset: "clouds", opacity: 40 }] };
  exec(project, "upsert_troop", { troop: { id: FS2_FORT_DOGS_OUT, name: "요새 경비견", enemyIds: [FS2_FORT_DOG, FS2_FORT_DOG], ...snowField } });
  exec(project, "upsert_troop", { troop: { id: FS2_KNIGHT_TROOP_OUT, name: "순찰 기사", enemyIds: [FS2_FORT_KNIGHT, FS2_FORT_KNIGHT], ...snowField } });
  // 성벽 위 결투 — 바깥 하늘 아래 눈 덮인 성벽(눈밭 그림 + 밤 겹). 새라 + 경비견 하나(VQA 2차: 개 둘이면 Lv8 파티가 전멸).
  exec(project, "upsert_troop", { troop: { id: FS2_SARAH_TROOP, name: "성벽 위의 새라", enemyIds: [FS2_SARAH_ENEMY, FS2_FORT_DOG], uncapturable: true,
    previewBackgroundResourceId: "battle-scenery-snow", backdropLayers: [{ preset: "night", opacity: 65 }, { preset: "clouds", opacity: 45 }] } });
  exec(project, "upsert_troop_battle_page", { troopId: FS2_SARAH_TROOP, page: {
    id: "fs2_sarah_open", name: "새라 — 시작", span: "battle", conditions: [{ kind: "onRound", round: 1 }],
    commands: [say(SARAH, "물지는 마라. 넘어뜨리기만 해."), say(ELENA, "개부터 떼어 놓자!\n새라 씨 창은 길어. 너무 붙지 마!")],
  } });
  exec(project, "upsert_troop_battle_page", { troopId: FS2_SARAH_TROOP, page: {
    id: "fs2_sarah_half", name: "새라 — 반", span: "battle", conditions: [{ kind: "enemyHpBelow", enemyId: FS2_SARAH_ENEMY, percent: 50 }],
    commands: [say(SARAH, "…그 창, 아버지가 벼린 거지.\n자루 무늬가 내 창이랑 같아."), say(KAEL, "네. 아저씨가 새라 씨 걱정을 많이 하셨어요.")],
  } });
  // 요새 바깥 안뜰(새벽샘 북쪽 길 → 남문) — 본채 문이 요새 안(아래 성 던전)으로 들어간다.
  fortCourt(project, exec);
  // 요새 안 — 안뜰 본채 문으로 들어간다. 2층으로 짓고(층마다 방 목록), 2층 성주 홀(성벽으로 나가는 문) 앞을 레버 쇠창살로 막는다.
  // 보이는 적(경비견)·상자·쉼터·1층 수문장(경비 병사+창병)은 도구가 채운다. 사람 순찰·쇠뇌병은 아래에서 칩을 주고 따로 놓는다.
  const d = exec(project, "author_dungeon", {
    type: "castle", adapter: "beodeul", genre: "rpg", name: "북방 관문 요새", id: FS2_FORTRESS_ID, floors: 2, direction: "up", floorRooms: FORT_FLOORS,
    populate: true, troops: { field: [FS2_FORT_DOGS], midBoss: FS2_GATE_CAPTAIN_TROOP, boss: FS2_FORT_DOGS }, gimmick: "lever", gateStyle: "portcullis",
    entrance: { fromMapId: FS2_FORT_COURT_ID, x: COURT.keep.x, y: COURT.keep.y }, seed: 61,
  }) as { floors?: string[]; floorData?: { rooms?: FortRoom[] }[] } | undefined;
  if (d?.floors?.[1] !== FS2_FORT_TOP_ID) throw new Error(`[fallen-star act2] 요새 2층 id 가 ${FS2_FORT_TOP_ID} 가 아니다(${d?.floors?.join(",")})`);
  FORT.rooms = d.floorData?.[0]?.rooms ?? [];
  FORT.top = d.floorData?.[1]?.rooms ?? [];
  // 도개교 폭(세 칸) 어디로 다가가도 성문 망루로 들어간다 — 도구가 단 입구 이동을 양옆 칸에 복사한다. 돌아 나오면 도개교 위(쇠창살 바깥)에 선다.
  {
    const court = M(project, FS2_FORT_COURT_ID);
    const into = (e: GameEvent) => JSON.stringify(e.pages ?? []).includes(`"mapId":"${FS2_FORTRESS_ID}"`);
    // 도구는 입구를 가장 가까운 문 놓을 칸으로 옮길 수 있다(실측: (35,20) → (36,20)) — 도개교 세 칸 중 어디든 받는다.
    const door = court.events.find((e) => into(e) && COURT_SPOTS.gate.some((c) => c.x === e.x && c.y === e.y));
    if (!door) throw new Error(`[fallen-star act2] 요새 성문(${COURT.keep.x},${COURT.keep.y})에 요새 안으로 가는 문이 없다: ${court.events.filter(into).map((e) => `${e.x},${e.y}`).join(" ")}`);
    for (const c of COURT_SPOTS.gate) {
      if (!court.events.some((e) => e.x === c.x && e.y === c.y)) court.events.push({ ...structuredClone(door), id: `${door.id}_${c.x}`, x: c.x, y: c.y });
    }
    const back = M(project, FS2_FORTRESS_ID).events.flatMap((e) => (e.pages ?? []).flatMap((pg) => pg.commands))
      .find((cmd) => cmd.kind === "transfer" && (cmd as { mapId?: string }).mapId === FS2_FORT_COURT_ID) as { x?: number; y?: number } | undefined;
    if (!back || back.y === undefined || back.y < COURT_SPOTS.gate[0]!.y || Math.abs((back.x ?? 0) - COURT.keep.x) > 1) {
      throw new Error(`[fallen-star act2] 요새 안에서 나오는 자리가 도개교 위가 아니다: ${JSON.stringify(back)}`);
    }
  }
  const top = M(project, FS2_FORT_TOP_ID);
  // 마지막 방(성주 홀)의 보스 자리는 비우고, 북쪽 벽 가운데에 성벽으로 나가는 문을 단다(결투는 바깥 성벽 위 — fortressEvents).
  const rampart = FORT.top.find((r) => r.id === "rampart");
  if (!rampart) throw new Error("[fallen-star act2] 요새 성주 홀이 없다");
  top.events = top.events.filter((e) => e.id !== `ev_${FS2_FORT_TOP_ID}_boss`);
  {
    const door = (project.tilesets[top.tilesetId]?.structureKits ?? []).find((k) => k.id === "bd-dg-door-closed") as { rows: { upperTiles?: number[] }[] } | undefined;
    if (!door) throw new Error("[fallen-star act2] 던전 문 조각이 없다");
    const cx = rampart.x + Math.floor(rampart.w / 2);
    const xs = [0, 1, -1, 2, -2, 3, -3].map((d) => cx + d);
    // 문 칸 = 방 윗줄 바로 위 벽 앞면 두 줄, 문 앞 칸 = 방 윗줄(걸을 수 있고 위층이 비어야).
    const x = xs.find((xx) => isPassable(project, top, xx, rampart.y) && (top.upperTiles[rampart.y * top.width + xx] ?? -1) < 0
      && !isPassable(project, top, xx, rampart.y - 1) && !top.events.some((e) => e.x === xx && e.y === rampart.y));
    if (x === undefined) throw new Error("[fallen-star act2] 성주 홀 북쪽 벽에 문 자리가 없다");
    door.rows.forEach((row, dy) => { const t = row.upperTiles?.[0] ?? -1; if (t >= 0) top.upperTiles[(rampart.y - 2 + dy) * top.width + x] = t; });
    FORT.sarah = { x, y: rampart.y };
  }
  const cells = FORT.rooms.find((r) => r.id === "cells");
  if (!cells) throw new Error("[fallen-star act2] 요새 감방이 없다");
  FORT.cell = { x: cells.x + 1, y: cells.y + cells.h - 2 };
  for (const mapId of [FS2_FORTRESS_ID, FS2_FORT_TOP_ID]) {
    // 날씨는 맵을 넘어 남는다 — 새벽샘 안개가 요새 안까지 따라 들어왔다(QA). 요새는 맑게. 성벽 위는 바깥 바람이라 조금 더 밝다.
    exec(project, "set_scene_mood", { mapId, applyMode: "map", weather: { kind: "none" }, lighting: { ambient: mapId === FS2_FORT_TOP_ID ? 0.4 : 0.55, color: "#40485a" } });
    // 돌 요새 안 싸움 — 풀밭 배경 대신 돌 배경(측면 전투 겹 배경 종류에 성채가 없어 동굴 돌벽이 가장 가깝다).
    exec(project, "set_map_properties", { mapId, battleBackground: "battle-scenery-cave" });
  }
  // 순찰 기사 — 2막에서 처음 맞닥뜨리는 기사(난이도 곡선: 왕도엔 순찰병뿐). 1층 안뜰·계단 홀에 하나씩. 보면 몰아쳐 온다(detection 돌진).
  // 쇠뇌병 — 2층 막사·망루 홀에 고정 보초. 이기면 다시 안 나온다.
  const knight = hubChip(project, hubId, "ev_fs_knight");
  let k = 0;
  const post = (mapId: string, rooms: FortRoom[], roomIds: string[], want: number, args: (n: number) => Record<string, unknown>): void => {
    let count = 0;
    let why = "빈 자리 없음";
    for (const room of roomIds) {
      if (count >= want) break;
      let placed = false;
      for (const near of [3, 2]) {
        for (const at of rooms.find((r) => r.id === room)?.spots ?? []) {
          // 경비견·상자·레버 곁은 피한다 — 붙어 서면 한 무리로 읽힌다(3칸, 자리가 없으면 2칸).
          if (M(project, mapId).events.some((e) => e.x + e.y > 0 && Math.max(Math.abs(e.x - at.x), Math.abs(e.y - at.y)) <= near)) continue;
          try {
            exec(project, "place_field_enemy", { mapId, x: at.x, y: at.y, graphic: knight, alert: "exclamation", respawnSec: 0, clearSwitchId: `sw_fs2_fort_knight_${k}_down`, checkpointOnEntry: true, ...args(k) });
            k += 1;
            count += 1;
            placed = true;
            break;
          } catch (e) { why = String((e as Error).message).slice(0, 200); /* 그 칸은 도구가 거절 — 다음 자리 */ }
        }
        if (placed) break;
      }
    }
    if (count === 0) throw new Error(`[fallen-star act2] ${mapId} 에 보초를 하나도 못 세웠다(${roomIds.join("·")}): ${why}`);
  };
  // 바깥 순찰 기사 — 도개교 들머리를 세로로 오간다(양옆 가로등 사이). 성문으로 가려면 이 기사를 지나야 한다.
  exec(project, "place_field_enemy", { mapId: FS2_FORT_COURT_ID, x: COURT_SPOTS.knight.x, y: COURT_SPOTS.knight.y, graphic: knight, troopId: FS2_KNIGHT_TROOP_OUT, behavior: "chase",
    patrol: { length: 2, axis: "vertical" }, sightRange: 5, vision: "cone", pace: "normal", approachStyle: "dash", alert: "exclamation",
    respawnSec: 0, clearSwitchId: "sw_fs2_fort_knight_court_down", checkpointOnEntry: true });
  post(FS2_FORTRESS_ID, FORT.rooms, ["yard", "stair"], 2, (n) => ({
    troopId: FS2_KNIGHT_TROOP, behavior: "chase", patrol: { length: 2, axis: n % 2 ? "vertical" : "horizontal" },
    sightRange: 5, vision: "cone", pace: "normal", approachStyle: "dash",
  }));
  post(FS2_FORT_TOP_ID, FORT.top, ["watch", "barracks", "landing"], 2, () => ({
    troopId: FS2_CROSSBOW_TROOP, behavior: "chase", sightRange: 7, vision: "cone", coneDegrees: 70, alertMs: 450, chaseStepMs: 200, approachStyle: "dash",
  }));
  fortressDress(project, exec);
}

/**
 * 요새 방마다 쓰임새(v1.25 VQA: 2층 결투장이 왕좌·붉은 융단 알현실이었고, 1층 방들이 다 같은 빈 돌방이었다).
 * - 2층 성벽 위(rampart): 옥좌·융단·갑옷 거치대를 걷어 내고 봉화대 둘·돌 부스러기 더미 — 바람 부는 성벽 위 결투장.
 * - 1층 감방(cells): 볏짚 침상·바닥 쇠창살·양동이·매달린 새장. 무기고(armory): 갑옷 거치대 줄·모루 탁자·선반·통.
 * - 2층 막사(barracks): 짚 침상 줄·통·상자 더미.
 * 모두 버들항 칩셋에 있는 조각(새 그림 없음). 자리가 막히면 그 조각은 건너뛴다.
 */
function fortressDress(project: Project, exec: Exec): void {
  const tileset = project.tilesets[M(project, FS2_FORT_TOP_ID).tilesetId];
  const kits = new Map((tileset?.structureKits ?? []).map((k) => [k.id, k as unknown as { width: number; height: number; rows: { tiles: number[]; upperTiles?: number[] }[] }]));
  const rampart = FORT.top.find((r) => r.id === "rampart");
  const stampAt = (mapId: string, kitId: string, x: number, y: number): boolean => {
    const kit = kits.get(kitId);
    const map = M(project, mapId);
    if (!kit) return false;
    for (let dy = 0; dy < kit.height; dy += 1) for (let dx = 0; dx < kit.width; dx += 1) {
      const cx = x + dx, cy = y + dy;
      if (cx < 1 || cy < 1 || cx >= map.width - 1 || cy >= map.height - 1 || !isPassable(project, map, cx, cy) || (map.upperTiles[cy * map.width + cx] ?? -1) >= 0) return false;
      if (map.events.some((e) => e.x + e.y > 0 && Math.abs(e.x - cx) + Math.abs(e.y - cy) <= 1)) return false;
    }
    try { exec(project, "stamp_object", { objectId: `kit:beodeul_city/${kitId}`, mapId, x, y }); return true; } catch { return false; }
  };
  /** 방 윗줄(벽에 등 댄 줄)을 왼쪽부터 훑으며 n 개, 아니면 방 안 아무 곳. */
  const along = (mapId: string, room: FortRoom | undefined, kitId: string, n: number, where: "north" | "south" | "any", step = 2): number => {
    if (!room) return 0;
    const kit = kits.get(kitId);
    if (!kit) return 0;
    let placed = 0;
    const rows = where === "north" ? [room.y] : where === "south" ? [room.y + room.h - kit.height] : Array.from({ length: room.h }, (_, i) => room.y + i);
    for (const y of rows) for (let x = room.x + 1; x + kit.width <= room.x + room.w - 1 && placed < n; x += 1) {
      if (stampAt(mapId, kitId, x, y)) { placed += 1; x += step - 1 + kit.width - 1; }
    }
    return placed;
  };
  const room1 = (id: string) => FORT.rooms.find((r) => r.id === id);
  const room2 = (id: string) => FORT.top.find((r) => r.id === id);
  // 성주 홀(2층 마지막 방) — 도구가 깐 옥좌·붉은 융단은 그대로 두고, 성벽으로 나가는 문 양옆에 봉화대, 북벽에 붉은 깃발.
  // 1층 안뜰 홀도 북벽에 붉은 깃발 — 교단이 차지한 요새(참고 지도 「요새 홀」).
  const wallBanners = (mapId: string, room: FortRoom | undefined, every: number): void => {
    let map = M(project, mapId);
    if (!room) return;
    const kit = kits.get("bd-pick-dungeon-theme-royal-banner");
    if (!kit) return;
    for (let x = room.x + 1; x < room.x + room.w - 1; x += every) {
      const cells = [room.y - 2, room.y - 1].map((y) => y * map.width + x);
      if (cells.some((i) => i < 0 || (map.upperTiles[i] ?? -1) >= 0) || isPassable(project, map, x, room.y - 1) || isPassable(project, map, x, room.y - 2)) continue;
      if (Math.abs(x - FORT.sarah.x) <= 1 && map.id === FS2_FORT_TOP_ID) continue;
      const col = kit.rows.map((row) => [row.upperTiles?.[0] ?? -1]);
      exec(project, "stamp_layer_block", { mapId: map.id, x, y: room.y - 2, layers: { "3": col }, reshape: false });
      map = M(project, map.id);
    }
  };
  if (rampart) {
    for (const dx of [-2, 2]) stampAt(FS2_FORT_TOP_ID, "bd-pick-mountain-pass-brazier", FORT.sarah.x + dx, FORT.sarah.y);
    wallBanners(FS2_FORT_TOP_ID, rampart, 4);
  }
  wallBanners(FS2_FORTRESS_ID, FORT.rooms.find((r) => r.id === "yard"), 5);
  // 감방 — 짚 침상·쇠창살·양동이·새장.
  along(FS2_FORTRESS_ID, room1("cells"), "bd-pick-castle-catacombs-straw-bed", 3, "south", 2);
  along(FS2_FORTRESS_ID, room1("cells"), "bd-pick-aqueduct-sewer-grate-floor", 1, "any", 3);
  along(FS2_FORTRESS_ID, room1("cells"), "bd-pick-aqueduct-sewer-bucket", 1, "any", 3);
  along(FS2_FORTRESS_ID, room1("cells"), "bd-pick-castle-catacombs-cage-hanging", 1, "north", 3);
  // 무기고 — 갑옷 거치대 줄·모루 탁자·선반·통.
  along(FS2_FORTRESS_ID, room1("armory"), "bd-pick-dungeon-theme-armor-stand", 3, "north", 1);
  along(FS2_FORTRESS_ID, room1("armory"), "bd-pick-castle-catacombs-anvil-table", 1, "any", 2);
  along(FS2_FORTRESS_ID, room1("armory"), "bd-pick-mining-valley-rack", 1, "north", 2);
  along(FS2_FORTRESS_ID, room1("armory"), "bd-pick-aqueduct-sewer-barrel", 2, "south", 0);
  // 2층 막사 — 짚 침상 줄·통·상자 더미.
  along(FS2_FORT_TOP_ID, room2("barracks"), "bd-pick-aqueduct-sewer-straw-bed", 4, "north", 1);
  along(FS2_FORT_TOP_ID, room2("barracks"), "bd-pick-mining-valley-crates", 1, "south", 2);
  along(FS2_FORT_TOP_ID, room2("barracks"), "bd-pick-aqueduct-sewer-barrel", 2, "south", 0);
}

function fortressEvents(project: Project, exec: Exec): void {
  // 서리 가도(B7)가 요새 맵 북쪽 끝 줄에 둔 「서리 가도로」 칸은 이 요새에서는 산 바위 속이다 — 걷고 아래에서 석문 앞 칸에 다시 둔다.
  // 도구 호출은 프로젝트를 새로 바꾸므로 맵을 잡기 전에 먼저.
  for (const dx of [0, 1]) {
    if (M(project, FS2_FORT_COURT_ID).events.some((e) => e.id === `ev_fs2_fort_to_snow_${dx}`)) exec(project, "remove_event", { mapId: FS2_FORT_COURT_ID, eventId: `ev_fs2_fort_to_snow_${dx}` });
  }
  const fort = M(project, FS2_FORTRESS_ID);
  const top = M(project, FS2_FORT_TOP_ID);
  const court = M(project, FS2_FORT_COURT_ID);
  // 성 던전 도구가 요새 안 두 층에 구름 바다 배경을 깔았다 — 돌방 벽 너머로 하늘이 보여 공중 성처럼 읽혔다. 요새 안은 벽 너머가 어둡다.
  for (const map of [fort, top]) delete (map as unknown as Rec).background;
  // 2층 성주 홀 북쪽 문 → 바깥 앞뜰 서쪽 망루 앞(성벽 위). 그 망루 칸을 밟으면 다시 요새 안으로.
  addEvent(top, "ev_fs2_fort_wall_door", "성벽으로 나가는 문", FORT.sarah, [
    page("ev_fs2_fort_wall_door_p", "성벽으로", [], [se("cc0-se-osx-door-open"), setSw(SW_ON_WALL), transfer(FS2_FORT_COURT_ID, COURT.arrive, "right")], { trigger: { kind: "playerTouch" }, priority: "below" }),
  ]);
  addEvent(court, "ev_fs2_fort_wall_back", "망루 안으로", COURT_SPOTS.tower, [
    page("ev_fs2_fort_wall_back_p", "요새 안으로", [], [transfer(FS2_FORT_TOP_ID, { x: FORT.sarah.x, y: FORT.sarah.y + 1 }, "down")], { trigger: { kind: "playerTouch" }, priority: "below" }),
  ]);
  // 성문 쇠창살 — 앞뜰에서 성문 통로로 내려가지 못한다(바깥에서 앞뜰로 오르려면 요새 안을 지나야 한다).
  COURT_SPOTS.portcullis.forEach((c, i) => {
    addEvent(court, `ev_fs2_fort_portcullis_${i}`, "성문 쇠창살", c, [
      page(`ev_fs2_fort_portcullis_${i}_p`, "잠김", [], [narrate("성문 쇠창살이 내려져 있다.\n도르래는 망루 안쪽에 있다.")]),
    ]);
  });
  // 북문(거대 석문) — 새라와 결판나기 전엔 안쪽 빗장이 걸려 있다. 합류 뒤에는 석문 앞 칸을 밟으면 서리 가도로 나간다.
  COURT_SPOTS.door.forEach((c, i) => {
    addEvent(court, `ev_fs2_fort_north_gate_${i}`, "북문", c, [
      page(`ev_fs2_fort_north_gate_${i}_p`, "잠김", [], [narrate("거대한 석문이다. 빗장이 걸려 꿈쩍도 않는다.\n이 문 너머가 북쪽, 서리 가도다.")]),
      page(`ev_fs2_fort_north_gate_${i}_open`, "열림", [sw(SW_SARAH)], [narrate("석문이 반쯤 열려 있다. 찬바람이 새어 든다.")]),
    ]);
  });
  COURT_SPOTS.doorFront.forEach((c, i) => {
    addEvent(court, `ev_fs2_fort_to_snow_${i}`, "서리 가도", c, [
      page(`ev_fs2_fort_to_snow_${i}_idle`, "닫힘", [], [], { priority: "below" }),
      page(`ev_fs2_fort_to_snow_${i}_p`, "서리 가도로", [sw(SW_SARAH)], [se("cc0-se-osx-door-open"), transfer(FS2_SNOW.mapIds[0]!, FS2_SNOW.entry, "up")], { trigger: { kind: "playerTouch" }, priority: "below" }),
    ]);
  });
  const sarahChip = chip(SARAH_CHIP[0], SARAH_CHIP[1], "down");
  const lose: Command[] = [
    fadeOut(900),
    { kind: "recoverAll" } as unknown as Command,
    setSw(SW_SARAH_LOST),
    transfer(FS2_FORTRESS_ID, FORT.cell, "up"),
    // 이동 뒤 명령은 돌지 않는다 — 감방 도착 장면은 감방 자동 이벤트가 맡는다.
  ];
  const win: Command[] = [
    cutBegin(),
    narrate("새라가 창을 내린다. 경비견이 발치에 엎드린다."),
    say(SARAH, "…졌다. 명령은 지켰고."),
    say(SARAH, "쇠 마차는 사흘 전에 여길 지나갔다.\n안에 탄 아이가 내내 뭘 쓰고 있었다. 공책에."),
    say(ELENA, "이리스 일지예요."),
    say(SARAH, "창살 사이로 한 줄 보여 주더라.\n「오늘은 아무도 대답하지 않았다」."),
    emote("player", "ellipsis", 900),
    say(SARAH, "그 창, 아버지가 너한테 줬구나.\n…나한텐 편지 한 줄 없더니."),
    cutLabel(),
    cutEnd(),
    { kind: "choices", prompt: "창을 어떻게 할까?", cancelBehavior: "disallow", options: [
      { text: "창을 돌려준다", branch: [
        say(KAEL, "아저씨는 처음부터 새라 씨 주라고\n저한테 맡기셨나 봐요."),
        say(SARAH, "…고개 들어라. 아버지 말버릇이야."),
        // 돌려준다 = 새라가 아버지 창을 들고, 카엘은 1막 초보자 검이 아닌 강철 검을 쥔다(유대 +1).
        { kind: "changeEquipment", actorId: "actor_hero", slot: "weapon", equipmentId: "equip_gen_sword_steel" } as unknown as Command,
        { kind: "changeEquipment", actorId: FS2_SARAH_ACTOR, slot: "weapon", equipmentId: FS2_ROHAN_SPEAR } as unknown as Command,
        narrate("카엘이 「로한의 별쇠 창」을 새라에게 건네고 강철 검을 다시 쥔다.", { context: "system" }),
        setSw(SW_SPEAR_BACK),
        { kind: "setVariable", variableId: VAR_BOND_SARAH, op: "+=", value: 1 } as unknown as Command,
        narrate("새라와의 유대가 깊어졌다.", { context: "system" }),
        { kind: "callCommonEvent", commonEventId: "ce_party_bond_check" } as unknown as Command,
      ] },
      { text: "창을 맡아 둔다", branch: [
        say(KAEL, "북쪽까지는 제가 들고 갈게요.\n돌려드리는 건 그다음에."),
        say(SARAH, "…그래. 대신 내 창끝 별쇠는 떼어 가라.\n북쪽 공방이라면 그걸로 창을 한 번 더 벼려 줄 거다."),
        se("cc0-se-osx-bell-01"),
        item(FS2_STAR_IRON, 1),
        narrate("「별쇠 조각」을 받았다.", { context: "system" }),
        setSw(SW_SPEAR_KEPT),
      ] },
    ] } as unknown as Command,
    say(SARAH, "발렌 님한테 가는 길이면 나도 간다.\n물어볼 게 있어. 왜 날 북문에 세웠는지."),
    se("cc0-se-osx-bell-02"),
    { kind: "changeParty", actorId: FS2_SARAH_ACTOR, action: "add" } as unknown as Command,
    narrate("새라가 동료가 되었다.", { context: "system" }),
    setSw(SW_SARAH),
    say(SARAH, "북문 쇠창살은 내가 올리지. 따라와."),
    fadeOut(900),
    transfer(FS2_SNOW.mapIds[0]!, FS2_SNOW.entry, "up"),
  ];
  addEvent(court, "ev_fs2_fort_sarah", SARAH, COURT.sarah, [
    page("ev_fs2_fort_sarah_p", "성벽 위의 새라", [], [
      cutBegin(),
      emote("ev_fs2_fort_sarah", "exclamation", 700),
      say(SARAH, "별지기 꼬마들. 여기서 돌아가라.\n명령이다. …내 명령이 아니라서 미안하다."),
      say(KAEL, "로한 아저씨가 전해 달래요.\n「고개 들어라」."),
      say(SARAH, "…그 말, 발렌 님이 늘 하던 말인데.\n아버지한테서 배운 거였구나."),
      say(SARAH, "그래도 길은 못 비켜 준다.\n할 말 있으면 창으로 해라."),
      cutLabel(),
      cutEnd(),
      { kind: "battleProcessing", troopId: FS2_SARAH_TROOP, canEscape: false, canLose: true, branchOnResult: true, victoryBranch: win, defeatBranch: lose, escapeBranch: [] } as unknown as Command,
    ], { graphic: sarahChip }),
    // 성벽 문으로 막 나오면 — 새라가 바로 앞에서 막아서고 그 자리에서 싸운다(앞뜰을 가로질러 북문까지 걸어가지 않는다).
    page("ev_fs2_fort_sarah_wall", "성벽 위에서 막아선다", [sw(SW_ON_WALL)], [
      cutBegin(),
      emote("ev_fs2_fort_sarah", "exclamation", 700),
      say(SARAH, "별지기 꼬마들. 여기서 돌아가라.\n명령이다. …내 명령이 아니라서 미안하다."),
      say(KAEL, "로한 아저씨가 전해 달래요.\n「고개 들어라」."),
      say(SARAH, "…그 말, 발렌 님이 늘 하던 말인데.\n아버지한테서 배운 거였구나."),
      say(SARAH, "그래도 길은 못 비켜 준다.\n할 말 있으면 창으로 해라."),
      cutLabel(),
      cutEnd(),
      { kind: "battleProcessing", troopId: FS2_SARAH_TROOP, canEscape: false, canLose: true, branchOnResult: true, victoryBranch: win, defeatBranch: lose, escapeBranch: [] } as unknown as Command,
    ], { graphic: chip(SARAH_CHIP[0], SARAH_CHIP[1], "left"), trigger: { kind: "auto" } }),
    // 합류 뒤 — 새라가 서 있던 자리는 빈 성벽 길(북문은 열렸다 — 안뜰로 내려가 북문으로 나간다).
    page("ev_fs2_fort_sarah_gone", "빈 성벽", [sw(SW_SARAH)], [], { graphic: { transparent: true }, priority: "below" }),
  ]);
  // 새라 발치의 경비견 — 전투 무리(새라+경비견)가 맵에서도 보이게. 안뜰 개 무리와 같은 그림을 쓴다.
  const houndPage = court.events.find((e) => e.pages?.[0]?.graphic && JSON.stringify(e.pages[0].graphic).includes("hound"))?.pages?.[0];
  if (!houndPage) throw new Error("[fallen-star act2] 안뜰 경비견 그림을 못 찾았다");
  addEvent(court, "ev_fs2_fort_sarah_dog", "새라의 경비견", COURT_SPOTS.dog, [
    page("ev_fs2_fort_sarah_dog_p", "새라 발치", [], [narrate("새라 발치의 경비견이 낮게 으르렁거린다.")],
      { graphic: { ...(houndPage.graphic as Rec), direction: "left" }, ...(houndPage.animationType ? { animationType: houndPage.animationType } : {}) }),
    page("ev_fs2_fort_sarah_dog_gone", "빈 성벽", [sw(SW_SARAH)], [], { graphic: { transparent: true }, priority: "below" }),
  ]);
  // 졌을 때 — 요새 감방에서 깬다(게임 오버 아님). 창살 문은 새라가 열어 두었다.
  addEvent(fort, "ev_fs2_fort_cell_wake", "감방에서 깬다", { x: 0, y: 0 }, [
    page("ev_fs2_fort_cell_wait", "대기", [], [], { priority: "below" }),
    page("ev_fs2_fort_cell_run", "깬다", [sw(SW_SARAH_LOST)], [
      fadeIn(900),
      narrate("차가운 돌바닥. 요새 감방이다."),
      say(ELENA, "창살이 열려 있어. 일부러 안 잠갔나 봐."),
      say(KAEL, "한 번 더 가 보자. 이번엔 개부터."),
      setSw(SW_SARAH_LOST, false),
      setSw(SW_ON_WALL, false),
    ], { trigger: { kind: "auto" }, priority: "below" }),
  ]);
}

// ════════════════════════════════════════════════════════════════════
// 10. B7 서리 가도 — 요새 북문 → 설원 길 두 장(눈 → 눈보라), 얼음 틈 둘(새라 장대 도약), 고개 모닥불(유대 — 한 사람과 이야기)
// ════════════════════════════════════════════════════════════════════

export const FS2_SNOW: { mapIds: string[]; entry: Cell; back: Cell; exit: Cell | null; clearing: Cell } = { mapIds: [], entry: { x: 0, y: 0 }, back: { x: 0, y: 0 }, exit: null, clearing: { x: 0, y: 0 } };
const VAR_BOND_ELENA = "var_fs2_bond_elena";
/** 엘레나 필드 기술 — 얼음 덩이를 녹인다. */
const FS2_SKILL_EMBER_MELT = "skill_fs2_ember_melt";
/** 버들항 던전 「얼음 수정 덩이 1×2」 — 아래 칸(막힘)·윗머리. 칸 번호는 이름표로 찾는다. */
function iceBlockTiles(project: Project, mapId: string): { foot: number; head: number } {
  const meta = project.tilesets[M(project, mapId).tilesetId]?.tileMeta ?? [];
  const find = (label: string) => meta.findIndex((m) => m?.label === label);
  const foot = find("버들항 던전 · 얼음 수정 덩이 1×2 기본 (0,1)"), head = find("버들항 던전 · 얼음 수정 덩이 1×2 기본 (0,0)");
  if (foot < 0 || head < 0) throw new Error("[fallen-star act2] 버들항 칩셋에 얼음 수정 덩이가 없다");
  return { foot, head };
}
const SW_SNOW_ARRIVE = "sw_fs2_snow_arrived";

function snowPass(project: Project, exec: Exec): void {
  ensureSwitch(project, SW_SNOW_ARRIVE, "B7: 서리 가도에 들어섰다");
  const d = exec(project, "author_snow_route", {
    fromMapId: FS2_FORT_COURT_ID, side: "north", count: 2, names: ["서리 가도", "눈보라 고개"], moods: ["snow", "blizzard"],
    gapCount: 2, gapWidth: 1, paintGaps: true, linkFrom: false, openEnd: true, seed: 71,
  }) as { maps?: { mapId: string; entry: Cell; exit: Cell | null; clearing: Cell; gaps: { cells: Cell[]; from: Cell; to: Cell; seals: boolean }[] }[] } | undefined;
  const maps = d?.maps ?? [];
  if (maps.length < 2) throw new Error("[fallen-star act2] 설원 길이 두 장이 아니다");
  FS2_SNOW.mapIds = maps.map((m) => m.mapId);
  // 입구 칸(맵 남쪽 끝)은 요새로 돌아가는 칸 — 들어올 때는 그 한 칸 위에 선다.
  FS2_SNOW.back = maps[0]!.entry;
  FS2_SNOW.entry = { x: maps[0]!.entry.x, y: maps[0]!.entry.y - 1 };
  FS2_SNOW.exit = maps[1]!.exit;
  FS2_SNOW.clearing = maps[1]!.clearing;
  for (const m of maps) exec(project, "set_map_properties", { mapId: m.mapId, battleBackground: "battle-scenery-snow" });
  // 얼음 틈 — 새라가 파티에 있으면 창을 장대 삼아 뛰어넘는다(새 일반 기능: 틈 칠하기 + 배우 조건 도약).
  maps.forEach((m) => m.gaps.forEach((g, k) => {
    exec(project, "place_field_obstacle", {
      mapId: m.mapId, kind: "gap", x: g.from.x, y: g.from.y, requiresActorId: FS2_SARAH_ACTOR, id: `ev_fs2_snow_gap_${m.mapId}_${k}`, name: "얼음 틈",
      hint: "새라가 틈 앞에서 창을 고쳐 쥔다.\n「…이 정도 폭이면.」", blockedText: "얼음이 길을 가로질러 쩍 갈라져 있다.\n맨몸으로 뛰기엔 너무 넓다.",
    });
  }));
  // 얼음 덩이 — 첫 틈을 건넌 뒤 좁은 눈길을 막는다. 엘레나의 불씨로 녹인다(계획 4-3 불씨 녹이기, 필드 기술 게이트).
  // 틈 둘레는 도구가 길 칸만 남기고 숲으로 좁혀 두었다 — 착지 칸에서 두 줄 더 나아간 줄이 아직 그 좁은 목이다.
  const g0 = maps[0]!.gaps[0];
  if (!g0) throw new Error("[fallen-star act2] 서리 가도 첫 틈이 없다");
  const dx = g0.to.x - g0.from.x, dy = g0.to.y - g0.from.y;
  const fwd = Math.abs(dy) >= Math.abs(dx) ? { x: 0, y: Math.sign(dy) } : { x: Math.sign(dx), y: 0 };
  const ICE_BLOCK = iceBlockTiles(project, maps[0]!.mapId);
  let iced = false;
  for (const step of [1, 2, 3]) {
    try {
      exec(project, "place_field_obstacle", {
        mapId: maps[0]!.mapId, kind: "rock", x: g0.to.x + fwd.x * step, y: g0.to.y + fwd.y * step, fullWidth: true, direction: fwd.y !== 0 ? "right" : "down",
        tile: ICE_BLOCK.foot, tileAbove: ICE_BLOCK.head, requiresSkillId: FS2_SKILL_EMBER_MELT, skillName: "불씨 녹이기", machine: "none",
        id: "ev_fs2_snow_ice", name: "얼음 덩이",
        hint: "엘레나가 얼음에 손바닥을 대 본다.\n「…손바닥만 한 불이라도.」",
        blockedText: "길 한가운데 얼음 덩이가 솟아 있다.\n밀어도 꿈쩍 않는다.",
        // 녹이는 연출 — 불티·김이 오르고 잠시 뒤 얼음이 걷힌다(순간 교체였다, 감독 검수).
        openEffect: { particles: ["fire", "smoke"], se: "cc0-se-ors-spell-fire-03", durationMs: 1600, text: "엘레나 손바닥에서 불씨가 번진다.\n얼음이 김을 뿜으며 녹아내린다." },
      });
      iced = true;
      break;
    } catch (e) { if (step === 3) throw e; }
  }
  if (!iced) throw new Error("[fallen-star act2] 얼음 덩이 자리가 없다");
  // 첫 맵 입구 — 요새 북문 밖 눈길로 돌아간다. 요새 북쪽 끝 길은 서리 가도로 나간다(북문은 새라 합류 뒤에 열린다).
  addEv(project, FS2_SNOW.mapIds[0]!, "ev_fs2_snow_back", "요새 북문", FS2_SNOW.back, [
    page("ev_fs2_snow_back_p", "요새로", [], [transfer(FS2_FORT_COURT_ID, COURT.north, "down")], { trigger: { kind: "playerTouch" }, priority: "below" }),
  ]);
  for (const dx of [0, 1]) addEv(project, FS2_FORT_COURT_ID, `ev_fs2_fort_to_snow_${dx}`, "서리 가도", { x: COURT.gate + dx, y: 0 }, [
    page(`ev_fs2_fort_to_snow_${dx}_p`, "서리 가도로", [], [transfer(FS2_SNOW.mapIds[0]!, FS2_SNOW.entry, "up")], { trigger: { kind: "playerTouch" }, priority: "below" }),
  ]);
  // 들어서면 한 번 — 이리스 없는 눈길.
  addEv(project, FS2_SNOW.mapIds[0]!, "ev_fs2_snow_arrive", "서리 가도", { x: 1, y: 0 }, [
    page("ev_fs2_snow_arrive_idle", "대기", [], [], { priority: "below" }),
    page("ev_fs2_snow_arrive_run", "들어선다", [sw(SW_SARAH)], [
      // 요새에서 화면을 덮고(fadeOut) 넘어온다 — 여기서 걷어야 눈길이 보인다(검은 화면 대사, QA 2026-10-26).
      fadeIn(800),
      wait(300),
      say(SARAH, "이 바람엔 길이 안 보여."),
      say(KAEL, "그럼 별을 보고 가요. 저기, 북쪽 끝."),
      say(ELENA, "이리스가 있었으면 손끝에 불 켜 줬을 텐데."),
      say(KAEL, "그러니까 데리러 가는 거야."),
      say(ELENA, "…불이라면 나도 있어. 손바닥만 한 거지만."),
      { kind: "learnSkill", actorId: "actor_fs_elena", skillId: FS2_SKILL_EMBER_MELT, action: "learn" } as unknown as Command,
      narrate("엘레나가 「불씨 녹이기」를 익혔다.", { context: "system" }),
      setSw(SW_SNOW_ARRIVE),
    ], { trigger: { kind: "auto" }, priority: "below" }),
    // 뒤 페이지가 이긴다 — 한 번 본 뒤에는 멈춘다.
    page("ev_fs2_snow_arrive_done", "끝", [sw(SW_SNOW_ARRIVE)], [], { priority: "below" }),
  ]);
  // 고개 위 바위 그늘 — 모닥불(설원 키트) 앞에서 한 사람과 이야기한다.
  // 빈터 둘레에서 눈길이 아닌 칸을 고른다(도구가 길 위·막힌 칸을 거절하면 다음 자리).
  const c0 = FS2_SNOW.clearing;
  let fire: Cell | null = null;
  for (const [dx, dy] of [[2, -2], [-3, -2], [2, 0], [-3, 0], [2, 2], [-3, 2], [0, -3], [0, 2]] as const) {
    const at = { x: c0.x + dx, y: c0.y + dy };
    try { exec(project, "stamp_tileset_object", { mapId: FS2_SNOW.mapIds[1]!, objectId: "bd-pick-snowfield-bonfire", at }); fire = at; break; } catch { /* 다음 자리 */ }
  }
  if (!fire) throw new Error("[fallen-star act2] 고개 모닥불 자리가 없다");
  exec(project, "configure_party_bonds", {
    members: [
      { actorId: "actor_fs_elena", variableId: VAR_BOND_ELENA, talk: ["불씨는 내가 지킬게. 넌 별이나 세.", "이리스 몫까지 세어 줘."] },
      { actorId: FS2_SARAH_ACTOR, variableId: VAR_BOND_SARAH, talk: ["아버지는 망치를 쥐라고 했어. 난 창을 골랐고.\n…그 뒤로 서로 말을 잘 안 했지.", "발렌 님이 날 북문에 세우면서 그러더라.\n「고개 들어라」. …아버지가 하던 말인데."] },
    ],
    // 모닥불과 여관 밤(B8 여관 주인)이 같은 장면을 쓴다 — 어느 불가에도 맞는 한 줄.
    intro: ["불가에 둘러앉는다. 장작이 탁 튄다."],
    // 유대 3 — 듀얼 연계기 해금(계획 4-4). 새라는 창을 돌려줬으면(B6 +1)·모닥불·장작(Q6)·여관 밤으로 닿는다.
    unlocks: [
      { actorId: FS2_SARAH_ACTOR, atLeast: 3, comboTechId: FS2_COMBO_TWIN_LANCE, message: "새라가 「고개 들어라」를 익혔다!\n카엘과의 연계기 「쌍창 돌파」가 열렸다." },
      { actorId: "actor_fs_elena", atLeast: 2, comboTechId: FS2_COMBO_FLAME_CROSS_TWIN, message: "엘레나가 「불씨 지키기」를 익혔다!\n카엘과의 연계기 「불꽃 십자참·겹」이 열렸다." },
    ],
    campfires: [{ mapId: FS2_SNOW.mapIds[1]!, x: fire.x, y: fire.y + 1, id: "ev_fs2_snow_fire", name: "모닥불" }],
  });
  // 적은 요새 → 설원 이동(새라 합류 뒤 transfer)이 생긴 뒤에 세운다 — 그 전엔 서리 가도 입구가 「걸어 닿지 못하는 칸」이라 도구가 거절했다.
  FS2_SNOW_PLAN.maps = maps.map((m) => ({ mapId: m.mapId, entry: m.entry, exit: m.exit, gaps: m.gaps.map((g) => g.cells) }));
  FS2_SNOW_PLAN.fire = fire;
}
const FS2_SNOW_PLAN: { maps: { mapId: string; entry: Cell; exit: Cell | null; gaps: Cell[][] }[]; fire: Cell } = { maps: [], fire: { x: 0, y: 0 } };

/**
 * B7 서리 가도의 적·갈림길 보물·얼음 틈 그늘(v1.25 VQA: 두 장이 같은 길로 보였고 적이 없었으며 틈이 얼음판으로 읽혔다).
 * 난이도 곡선 — 새라 합류 뒤 Lv9 셋이 싸운다. 서리늑대(Lv9, HP 240, 공 84, EXP 80)·서리박쥐(Lv9, HP 200, 민 92, 냉기 구슬, EXP 65).
 * 모의전(n=40, 카엘 Lv9 검·엘레나·새라): 박쥐 셋 승 100% / 통상 공격만 78%, 늑대+박쥐 둘 승 100% / 73%.
 * 무리 셋 모두 잡으면 EXP 160+195+210=565 — 요새 끝 Lv9(2629) 에서 탑 앞 Lv10(3252) 근처.
 * - 서리 가도(눈): 길 곁 막다른 빈터에 보물(불사조 깃) 하나, 그 앞을 박쥐 떼가 지킨다. 늑대 둘은 첫 굽이.
 * - 눈보라 고개: 서쪽 갈림 고리에 늑대+박쥐, 고개 위에 늑대 둘. 모닥불 곁은 비운다.
 * 얼음 틈 칸은 그림자로 덮고 앞뒤 칸 절반을 어둡게 — 길을 가로지르는 검은 금으로 읽힌다(새 그림 없음).
 */
const FS2_FROST_WOLF = "enemy_fs2_frost_wolf";
const FS2_FROST_BAT = "enemy_fs2_frost_bat";
/** 서리예티 — 얼음 호수 동쪽 뼈 벌판의 큰 짐승. 시트는 있었지만 적이 없어 게임에 안 나왔다(fs-monster-regen 2026-11-09). */
const FS2_FROST_YETI = "enemy_fs2_frost_yeti";
const FROST_LAYERS = [{ preset: "snow" }, { preset: "mist", opacity: 50 }];
function frostFoes(project: Project, exec: Exec, maps: { mapId: string; entry: Cell; exit: Cell | null; gaps: Cell[][] }[], fire: Cell): void {
  copyEnemy(project, exec, "enemy_fs_wolf", {
    id: FS2_FROST_WOLF, name: "서리늑대", monsterResourceId: "generated-enemy-wolf-dire", level: 9,
    stats: { maxHp: 240, maxMp: 0, attack: 84, defense: 32, mind: 20, agility: 70 },
    skillIds: ["skill_attack", "skill_mon_savage_maul"], actions: [act("skill_attack", 5), act("skill_mon_savage_maul", 3)],
    rewards: { exp: 80, gold: 16, dropRatePercent: 0, drops: [potionDrop(10)] },
  });
  copyEnemy(project, exec, "enemy_bat_cave", {
    id: FS2_FROST_BAT, name: "서리박쥐", monsterResourceId: "generated-enemy-bat-cave", level: 9,
    stats: { maxHp: 200, maxMp: 20, attack: 76, defense: 24, mind: 60, agility: 92 },
    skillIds: ["skill_attack", "skill_mon_frost_orb"], actions: [act("skill_attack", 5), act("skill_mon_frost_orb", 3)],
    rewards: { exp: 65, gold: 14, dropRatePercent: 0, drops: [potionDrop(8)] },
  });
  copyEnemy(project, exec, "enemy_fs_wolf", {
    id: FS2_FROST_YETI, name: "서리예티", monsterResourceId: "generated-enemy-yeti-frost", level: 11,
    stats: { maxHp: 420, maxMp: 20, attack: 96, defense: 40, mind: 30, agility: 40 },
    skillIds: ["skill_attack", "skill_mon_quake_stomp", "skill_mon_frost_nova"],
    actions: [act("skill_attack", 5), act("skill_mon_quake_stomp", 3), act("skill_mon_frost_nova", 2)],
    rewards: { exp: 140, gold: 30, dropRatePercent: 0, drops: [potionDrop(20)] },
  });
  for (const [id, name, members] of [
    ["troop_fs2_frost_wolves", "서리늑대 한 쌍", [FS2_FROST_WOLF, FS2_FROST_WOLF]],
    ["troop_fs2_frost_bats", "서리박쥐 떼", [FS2_FROST_BAT, FS2_FROST_BAT, FS2_FROST_BAT]],
    ["troop_fs2_frost_mixed", "늑대와 박쥐", [FS2_FROST_WOLF, FS2_FROST_BAT, FS2_FROST_BAT]],
    // 예티는 필드 걷기 그림이 없다(place_field_enemy 가 선두 그림을 요구) — 늑대가 앞장서고 예티가 뒤따른다.
    ["troop_fs2_frost_yeti", "서리늑대와 서리예티", [FS2_FROST_WOLF, FS2_FROST_YETI]],
  ] as const) {
    exec(project, "upsert_troop", { troop: { id, name, enemyIds: [...members], previewBackgroundResourceId: "battle-scenery-snow", backdropLayers: FROST_LAYERS } });
  }
  // 얼음 틈 — 틈 칸은 그림자 가득, 진행 방향 앞뒤 칸은 틈 쪽 절반만.
  for (const m of maps) {
    const cells: Rec[] = [];
    for (const band of m.gaps) {
      const inBand = new Set(band.map((c) => `${c.x},${c.y}`));
      const map = M(project, m.mapId);
      for (const c of band) {
        cells.push({ x: c.x, y: c.y, bits: 15 });
        for (const [dx, dy, bits] of [[0, -1, 12], [0, 1, 3], [-1, 0, 10], [1, 0, 5]] as const) {
          const n = { x: c.x + dx, y: c.y + dy };
          if (n.x < 0 || n.y < 0 || n.x >= map.width || n.y >= map.height || inBand.has(`${n.x},${n.y}`)) continue;
          cells.push({ x: n.x, y: n.y, bits });
        }
      }
    }
    if (cells.length) exec(project, "paint_shadow", { mapId: m.mapId, cells, mode: "add" });
  }
  // 걸어 닿는 칸 — 틈은 건넌다고 치고(새라 도약), 입구에서 센 걸음 수.
  const reach = (mapId: string, from: Cell, gapCells: Set<string>): Map<string, number> => {
    const map = M(project, mapId);
    const dist = new Map<string, number>([[`${from.x},${from.y}`, 0]]);
    const queue: Cell[] = [from];
    while (queue.length) {
      const c = queue.shift()!;
      const d = dist.get(`${c.x},${c.y}`)!;
      for (const [dx, dy] of [[0, -1], [1, 0], [-1, 0], [0, 1]] as const) {
        const n = { x: c.x + dx, y: c.y + dy };
        const key = `${n.x},${n.y}`;
        if (dist.has(key) || n.x < 0 || n.y < 0 || n.x >= map.width || n.y >= map.height) continue;
        if (!gapCells.has(key) && !gapCells.has(`${c.x},${c.y}`) && !canMove(project, map, c.x, c.y, n.x, n.y)) continue;
        dist.set(key, d + 1);
        queue.push(n);
      }
    }
    return dist;
  };
  const cellOf = (k: string): Cell => { const [x, y] = k.split(",").map(Number); return { x: x!, y: y! }; };
  const foe = (mapId: string, troopId: string, at: Cell, style: string): boolean => {
    try {
      exec(project, "place_field_enemy", { mapId, x: at.x, y: at.y, troopId, behavior: "chase", patrol: { length: 2, axis: at.x % 2 ? "horizontal" : "vertical" },
        sightRange: 7, vision: "cone", pace: "normal", approachStyle: style, respawnSec: 120, checkpointOnEntry: true });
      return true;
    } catch (e) {
      if (typeof process !== "undefined" && process.env?.FS_DEBUG) console.error(`[fs2-frost] ${mapId} ${troopId} (${at.x},${at.y}) 거절: ${String((e as Error).message).slice(0, 160)}`);
      return false;
    }
  };
  /** 입구→출구 걸음 비율 t 근처(본길 위)에서 무리를 세운다 — 거절되면 이웃 걸음으로. */
  const onRoute = (mapId: string, dist: Map<string, number>, route: Set<string>, t: number, troopId: string, style: string, avoid: Cell[], quiet: (c: Cell) => boolean = () => true): Cell | null => {
    const total = Math.max(...[...route].map((k) => dist.get(k) ?? 0));
    const want = Math.round(total * t);
    const cands = [...route].map(cellOf).filter((c) => avoid.every((a) => Math.abs(a.x - c.x) + Math.abs(a.y - c.y) > 5) && quiet(c))
      .sort((a, b) => Math.abs((dist.get(`${a.x},${a.y}`) ?? 0) - want) - Math.abs((dist.get(`${b.x},${b.y}`) ?? 0) - want));
    // 입구 시야(매복 금지)·이벤트 곁은 도구가 거절한다 — 가까운 걸음부터 넉넉히 시도한다.
    if (typeof process !== "undefined" && process.env?.FS_DEBUG) console.error(`[fs2-frost] ${mapId} ${troopId} route=${route.size} total=${total} want=${want} first=${JSON.stringify(cands.slice(0, 4))}`);
    for (const c of cands.slice(0, 80)) if (foe(mapId, troopId, c, style)) return c;
    return null;
  };
  maps.forEach((m, i) => {
    // 틈(새라 도약)과 얼음 덩이(엘레나 불씨)는 건넌다고 친다 — 막힌 칸으로 세면 첫 틈 너머가 「닿지 않는 곳」이 됐다.
    const gapSet = new Set([...m.gaps.flat(), ...M(project, m.mapId).events.filter((e) => e.id.startsWith("ev_fs2_snow_ice")).map((e) => ({ x: e.x, y: e.y }))].map((c) => `${c.x},${c.y}`));
    const start = i === 0 ? FS2_SNOW.entry : { x: m.entry.x, y: m.entry.y - 1 };
    const dist = reach(m.mapId, start, gapSet);
    // 본길 — 출구(없으면 가장 먼 칸)에서 걸음 수를 거꾸로 따라 내려온 칸들.
    const far = m.exit && dist.has(`${m.exit.x},${m.exit.y}`) ? m.exit : cellOf([...dist.entries()].sort((a, b) => b[1] - a[1])[0]![0]);
    const route = new Set<string>();
    let cur = far;
    while (cur) {
      route.add(`${cur.x},${cur.y}`);
      const d = dist.get(`${cur.x},${cur.y}`)!;
      if (d === 0) break;
      const next: Cell | undefined = [[0, -1], [1, 0], [-1, 0], [0, 1]].map(([dx, dy]) => ({ x: cur.x + dx!, y: cur.y + dy! })).find((n) => dist.get(`${n.x},${n.y}`) === d - 1);
      if (!next) break;
      cur = next;
    }
    // 본길에서 떨어진 정도 — 막다른 빈터·갈림 고리를 찾는다.
    const offRoute = new Map<string, number>();
    const q: string[] = [...route];
    for (const k of route) offRoute.set(k, 0);
    while (q.length) {
      const k = q.shift()!; const c = cellOf(k); const d = offRoute.get(k)!;
      for (const [dx, dy] of [[0, -1], [1, 0], [-1, 0], [0, 1]] as const) {
        const nk = `${c.x + dx},${c.y + dy}`;
        if (!dist.has(nk) || offRoute.has(nk)) continue;
        offRoute.set(nk, d + 1); q.push(nk);
      }
    }
    const nooks = [...offRoute.entries()].filter(([k, d]) => d >= 3 && (dist.get(k) ?? 0) > 6).sort((a, b) => b[1] - a[1]).map(([k]) => cellOf(k));
    const avoid: Cell[] = [start, ...(i === 1 ? [fire] : [])];
    // 모닥불 둘레는 넓게 비운다 — 정담이 끝나자마자 늑대가 덮쳐 여운이 사라졌다(첫 플레이 검수 2026-10-31). 불에서 12걸음 안엔 무리를 안 세운다.
    const fireQuiet = (c: Cell): boolean => i !== 1 || Math.abs(c.x - fire.x) + Math.abs(c.y - fire.y) > 12;
    if (i === 0) {
      // 서리 가도 — 첫 굽이 늑대 둘, 막다른 빈터 보물 + 그 앞 박쥐 떼.
      const w = onRoute(m.mapId, dist, route, 0.3, "troop_fs2_frost_wolves", "dash", avoid);
      if (w) avoid.push(w);
      let chest: Cell | null = null;
      for (const at of nooks.slice(0, 10)) {
        try { exec(project, "place_chest", { mapId: m.mapId, x: at.x, y: at.y, contents: { itemId: "item_phoenix_down", gold: 120 }, name: "눈에 묻힌 짐 상자", id: "ev_fs2_snow_chest" }); chest = at; break; } catch { /* 다음 자리 */ }
      }
      if (!chest) throw new Error("[fallen-star act2] 서리 가도 곁길 보물 자리가 없다");
      FS2_SNOW_EXTRA.chest = chest;
      // 상자와 본길 사이(곁길 중간)에 박쥐 떼.
      const mid = [...offRoute.entries()].filter(([k, d]) => d >= 1 && d <= 2 && avoid.every((a) => { const c = cellOf(k); return Math.abs(a.x - c.x) + Math.abs(a.y - c.y) > 4; }))
        .map(([k]) => cellOf(k)).sort((a, b) => (Math.abs(a.x - chest!.x) + Math.abs(a.y - chest!.y)) - (Math.abs(b.x - chest!.x) + Math.abs(b.y - chest!.y)));
      let bats = false;
      for (const at of mid.slice(0, 40)) if (foe(m.mapId, "troop_fs2_frost_bats", at, "swoop")) { avoid.push(at); bats = true; break; }
      if (!bats) onRoute(m.mapId, dist, route, 0.65, "troop_fs2_frost_bats", "swoop", avoid);
    } else {
      // 눈보라 고개 — 갈림 고리(본길에서 먼 칸)에 늑대+박쥐, 고개 위(본길 70%)에 늑대 둘.
      let mixed = false;
      for (const at of nooks.slice(0, 40)) if (avoid.every((a) => Math.abs(a.x - at.x) + Math.abs(a.y - at.y) > 5) && fireQuiet(at) && foe(m.mapId, "troop_fs2_frost_mixed", at, "dash")) { avoid.push(at); mixed = true; break; }
      if (!mixed) { const at = onRoute(m.mapId, dist, route, 0.4, "troop_fs2_frost_mixed", "dash", avoid, fireQuiet); if (at) avoid.push(at); }
      onRoute(m.mapId, dist, route, 0.7, "troop_fs2_frost_wolves", "dash", avoid, fireQuiet);
    }
  });
  for (const m of maps) {
    const n = M(project, m.mapId).events.filter((e) => JSON.stringify(e.pages ?? []).includes("troop_fs2_frost_")).length;
    if (n < 2) throw new Error(`[fallen-star act2] ${m.mapId} 에 서리 무리를 둘 이상 못 세웠다(${n})`);
  }
}
/** B7 곁길 보물 자리(QA·체크포인트). */
export const FS2_SNOW_EXTRA: { chest: Cell } = { chest: { x: 0, y: 0 } };

// ════════════════════════════════════════════════════════════════════
// 11~12. B8 서리나루 · B9 얼음 위의 밤 — frostford.ts(마을 그림은 frostfordMap.ts)가 짓는다.
// ════════════════════════════════════════════════════════════════════

// ════════════════════════════════════════════════════════════════════

// ════════════════════════════════════════════════════════════════════
// 얼음 호수 — 눈보라 고개(B7) 끝과 서리나루(B8) 사이. 되살린 웨이브 장소 「빙하기 설원」: 남쪽 모피 천막 야영지 → 언 호수 얼음 다리 →
// 북쪽 빙벽 얼음 굴 → 서리나루 남쪽 어귀. 서리나루 마을(frostford.ts)은 그대로 두고 그 사이 이동만 다시 잇는다.
// ════════════════════════════════════════════════════════════════════

/**
 * 되살린 장소에서 밟는 바닥인데 「늘 사람 위에 그리는」(★) 상층 조각 — 도개교·나무다리·석문 앞 돌계단·얼음 다리 가장자리.
 * 원본 그림은 그대로 두고 그 조각의 그리기 순서만 ○(사람 아래)로 고친다(사용자: 「성문에 들어설 때 충돌·우선순위가 틀렸다」).
 * 성문 아치·쇠창살 통로(★)와 벽 윗단(×, 줄 정렬)은 그대로 — 지나가는 사람 머리 위에 그려진다.
 */
const WAVE_FLOOR_RECTS: Record<string, { x: number; y: number; w: number; h: number }[]> = {
  fs2_fort_court: [{ x: 34, y: 20, w: 3, h: 4 }, { x: 29, y: 12, w: 13, h: 1 }, { x: 29, y: 49, w: 4, h: 2 }],
  [FS2_ICE_LAKE_ID]: [{ x: 36, y: 21, w: 1, h: 5 }],
};
/**
 * 웨이브 장소 BGM — import_region_reference 로 새로 만든 맵은 BGM 이 비어(create_map 과 달리 자동 선택이 없다) 소리 없이 걷는다.
 * 되살리기 전 같은 자리 맵이 쓰던 곡을 그대로 돌려놓고, 새로 끼운 얼음 호수는 앞뒤 설원 길과 같은 곡으로 잇는다.
 * 요새 두 층도 성 던전 시공기가 곡을 다시 고르므로 예전 곡으로 고정한다.
 */
const WAVE_BGM: Record<string, string> = {
  fs2_smithy_night: "cc0-bgm-rtp-mys-002",
  map_field_north_2: "cc0-bgm-rtp-vlc-001", [FS2_DAWNWELL_ID]: "cc0-bgm-rtp-orc-001",
  [FS2_FORT_COURT_ID]: "cc0-bgm-rtp-mys-002", [FS2_FORTRESS_ID]: "cc0-bgm-rtp-mys-002", [FS2_FORT_TOP_ID]: "cc0-bgm-rtp-mys-002",
  map_snow_north_2: "cc0-bgm-rtp-orc-001", [FS2_ICE_LAKE_ID]: "cc0-bgm-rtp-orc-001",
};
function waveBgm(project: Project, exec: Exec): void {
  for (const [mapId, resourceId] of Object.entries(WAVE_BGM)) {
    if (project.maps[mapId]) exec(project, "set_map_properties", { mapId, bgm: { mode: "custom", resourceId } });
  }
}

function waveFloorUnderFeet(project: Project, exec: Exec): void {
  const tiles = new Set<number>();
  let tilesetId = "";
  for (const [mapId, rects] of Object.entries(WAVE_FLOOR_RECTS)) {
    const map = M(project, mapId);
    const ts = project.tilesets[map.tilesetId]!;
    tilesetId = map.tilesetId;
    for (const r of rects) for (let y = r.y; y < r.y + r.h; y += 1) for (let x = r.x; x < r.x + r.w; x += 1) {
      const t = map.upperTiles[y * map.width + x] ?? -1;
      if (t < 0 || ts.priority[t] !== "upper") continue;
      const pass = ts.passability[t];
      if (pass && (pass.up || pass.down || pass.left || pass.right)) tiles.add(t);
    }
  }
  if (tiles.size === 0) throw new Error("[fallen-star act2] 되살린 장소에 고칠 바닥 ★ 조각이 없다 — 칸 좌표를 다시 확인");
  exec(project, "set_tile_rules", { tilesetId, confirmedByUser: true, entries: [...tiles].map((tile) => ({ tile, layer: "lower" })) });
}

/**
 * B6 요새 안(성 던전 도구가 지은 두 층) 손질 — 사용자 지적(2026-10-30):
 * - 「돌덩이가 왜 계속 반복되나, 왜 움직이나」: 층마다 도구가 둔 쉼터 결정이 옛 캐릭터 시트의 보라 수정 덩이(돌처럼 보임)에 반짝임을 단 것이었다
 *   → 손 도트 받침 수정(다른 세이브 포인트와 같은 모습)으로 바꾼다. 레버 옆 감방 칸마다 하나씩 줄지어 깐 짚 침상도 한 줄에 하나만 남긴다.
 * - 「레버를 당기면 소리가 나니 위쪽 기사가 바로 쫓아와야」: 레버 스위치가 켜지면 2층 사람 순찰이 맵 어디서든 알아채고 달려온다.
 */
function fortressFixes(project: Project, exec: Exec): void {
  for (const mapId of [FS2_FORTRESS_ID, FS2_FORT_TOP_ID]) {
    const rest = M(project, mapId).events.find((e) => e.id === `ev_${mapId}_rest`);
    // 쉼터는 층마다 있지는 않다. 도구(#3925)가 받침 수정 키트로 세웠으면 그대로 — 위 칸이 막혀 옛 캐릭터 수정으로 떨어졌을 때만 바꾼다.
    if (rest && /charset_object2/.test(JSON.stringify(rest.pages?.[0]?.graphic ?? {}))) {
      const at = { x: rest.x, y: rest.y };
      exec(project, "remove_event", { mapId, eventId: rest.id });
      exec(project, "place_savepoint", { mapId, x: at.x, y: at.y, heal: true, name: "쉼터 결정", id: rest.id, objectId: "kit:beodeul_city/bd-pick-dungeon-theme-crystal-pedestal", sparkleRadius: 2 });
    }
    // 짚 침상 줄 — 가로로 붙은 같은 침상은 첫 하나만 남긴다.
    const map = M(project, mapId);
    const kits = (project.tilesets[map.tilesetId] as unknown as { structureKits?: { id: string; rows: { upperTiles?: number[] }[] }[] }).structureKits ?? [];
    const straw = new Set(kits.filter((k) => /straw-bed$/.test(k.id)).flatMap((k) => k.rows.flatMap((r) => r.upperTiles ?? [])).filter((t) => t >= 0));
    if (straw.size === 0) throw new Error("[fallen-star act2] 짚 침상 조각을 못 찾았다");
    for (let y = 0; y < map.height; y += 1) for (let x = 1; x < map.width; x += 1) {
      const i = y * map.width + x;
      if (straw.has(map.upperTiles[i]!) && map.upperTiles[i - 1] === map.upperTiles[i]) {
        // 줄의 둘째부터 지운다(왼쪽 끝 하나가 남는다) — 지운 칸은 아래층 돌바닥.
        let k = x; while (k < map.width && map.upperTiles[y * map.width + k] === map.upperTiles[i]) { map.upperTiles[y * map.width + k] = -1; k += 1; }
        x = k;
      }
    }
  }
  // 레버 → 2층 사람 순찰이 곧장 쫓아온다.
  const top = M(project, FS2_FORT_TOP_ID);
  const lever = top.events.find((e) => e.id === `ev_${FS2_FORT_TOP_ID}_lever`);
  const leverSw = JSON.stringify(lever?.pages ?? []).match(/"switchId":"(sw_[^"]*lever)"/)?.[1];
  if (!lever || !leverSw) throw new Error("[fallen-star act2] 2층 레버·스위치를 못 찾았다");
  lever.pages![0]!.commands.push(narrate("쇠사슬 감기는 소리가 요새 안에 쩌렁쩌렁 울린다!"));
  const guards = top.events.filter((e) => {
    const p0 = e.pages?.[0];
    return p0?.movement?.type === "chase" && /tex_easyrpg_charset_actor1/.test(JSON.stringify(p0.graphic ?? {}));
  });
  if (guards.length === 0) throw new Error("[fallen-star act2] 2층 사람 순찰이 없다");
  for (const g of guards) {
    const fight = g.pages![0]!;
    const alarm = structuredClone(fight);
    alarm.id = `${fight.id}_alarm`;
    alarm.name = "레버 소리에 달려온다";
    alarm.conditions = [sw(leverSw)];
    const mv = alarm.movement as unknown as Rec;
    mv.sightRange = 40; mv.giveUpRange = 60;
    mv.sight = { range: 40, lineOfSight: false, facing: "any" };
    mv.sightAlert = { emote: "exclamation", holdMs: 150 };
    mv.chaseLunge = { steps: 16, speed: 7, stepMs: 80 };
    mv.chaseStepMs = 110;
    mv.pursuit = { ...((mv.pursuit as Rec | undefined) ?? { scope: "map", doorDelayMs: 0, onLost: "return" }), searchMs: 9000 };
    g.pages!.splice(1, 0, alarm);
  }
}

function iceLake(project: Project, exec: Exec): void {
  const snowEnd = FS2_SNOW.mapIds[1]!;
  const exit = FS2_SNOW.exit;
  if (!exit) throw new Error("[fallen-star act2] 눈보라 고개 출구가 없다");
  // 눈보라 고개 출구 ↔ 서리나루 어귀 이동(frostford.ts 의 create_transfer_pair 한 쌍)을 걷는다.
  const toward = (mapId: string, target: string) => M(project, mapId).events
    .filter((e) => JSON.stringify(e.pages ?? []).includes(`"mapId":"${target}"`)).map((e) => ({ mapId, id: e.id }));
  const links = [...toward(snowEnd, FS2_FROST_ID), ...toward(FS2_FROST_ID, snowEnd)];
  if (links.length !== 2) throw new Error(`[fallen-star act2] 눈보라 고개 ↔ 서리나루 이동이 한 쌍이 아니다: ${links.map((l) => l.id).join(", ")}`);
  for (const l of links) exec(project, "remove_event", { mapId: l.mapId, eventId: l.id });
  importWavePlace(project, exec, WAVE_ICE_AGE_FIELD, FS2_ICE_LAKE_ID, "얼음 호수");
  exec(project, "set_map_properties", { mapId: FS2_ICE_LAKE_ID, mapRole: "field", battleBackground: "battle-scenery-snow" });
  // 해 질 녘 얼음 호수 — 서리나루에 닿기 직전이라 마을과 같은 저녁빛. 0.55 회청 덮기 막은 밝은 색이라 0.35 색조로 묶여 한낮처럼 보였다.
  // 곱하기 막(보랏빛 그늘)에 서쪽 낮은 해가 호수 서쪽을 주홍으로 물들이고, 가장자리는 비네트로 저문다(B8 적대 검수 r2 「그림자·분위기 부족」).
  {
    const lake = M(project, FS2_ICE_LAKE_ID);
    const sun = [] as { id: string; at: { x: number; y: number }; radius: number; intensity: number; color: string }[];
    for (let y = 4, i = 0; y <= lake.height; y += 8, i += 1) sun.push({ id: `lake_low_sun_${i}`, at: { x: 2, y }, radius: 7.5, intensity: 0.45, color: "#ff7a2a" });
    exec(project, "set_scene_mood", { mapId: FS2_ICE_LAKE_ID, applyMode: "map", weather: { kind: "snow", intensity: 0.25 }, lighting: {
      ambient: 0.55, color: "#5e4a8c", blend: "multiply", vignette: 0.45,
      sources: [...sun, { id: "player", at: { kind: "player" }, radius: 3.4, intensity: 0.38, color: "#ffc890" }],
    } });
  }
  requireReach(project, FS2_ICE_LAKE_ID, ICE_SPOTS.entry, {
    ...Object.fromEntries(ICE_SPOTS.cave.map((c, i) => [`얼음 굴${i}`, c])), 늑대: ICE_SPOTS.wolves, 박쥐: ICE_SPOTS.bats, 섞인무리: ICE_SPOTS.mixed, 예티: ICE_SPOTS.yeti, 결정: ICE_SPOTS.save,
  });
  exec(project, "create_transfer_pair", { a: { mapId: snowEnd, ...exit }, b: { mapId: FS2_ICE_LAKE_ID, ...ICE_SPOTS.entry } });
  exec(project, "create_transfer_pair", { a: { mapId: FS2_ICE_LAKE_ID, ...ICE_SPOTS.cave[0]! }, b: { mapId: FS2_FROST_ID, ...FS2_FROST.entry } });
  // 얼음 굴 입구는 두 칸 폭 — 오른쪽 칸에도 같은 이동.
  {
    const ice = M(project, FS2_ICE_LAKE_ID);
    const cave = ice.events.find((e) => e.x === ICE_SPOTS.cave[0]!.x && e.y === ICE_SPOTS.cave[0]!.y && JSON.stringify(e.pages ?? []).includes(`"mapId":"${FS2_FROST_ID}"`));
    if (!cave) throw new Error("[fallen-star act2] 얼음 굴 이동이 없다");
    for (const c of ICE_SPOTS.cave.slice(1)) if (!ice.events.some((e) => e.x === c.x && e.y === c.y)) ice.events.push({ ...structuredClone(cave), id: `${cave.id}_${c.x}`, x: c.x, y: c.y });
  }
  // 보이는 적 — 서리 가도와 같은 무리(서리늑대·서리박쥐). 알아채기는 detection() 이 정한다.
  for (const [troopId, at, axis] of [["troop_fs2_frost_wolves", ICE_SPOTS.wolves, "horizontal"], ["troop_fs2_frost_bats", ICE_SPOTS.bats, "horizontal"], ["troop_fs2_frost_mixed", ICE_SPOTS.mixed, "vertical"], ["troop_fs2_frost_yeti", ICE_SPOTS.yeti, "horizontal"]] as const) {
    exec(project, "place_field_enemy", { mapId: FS2_ICE_LAKE_ID, x: at.x, y: at.y, troopId, behavior: "chase", patrol: { length: 2, axis },
      sightRange: 6, vision: "cone", pace: "normal", approachStyle: troopId === "troop_fs2_frost_bats" ? "swoop" : "dash", respawnSec: 90, checkpointOnEntry: true });
  }
  // 별빛 결정 — 야영지 모닥불 곁(서리나루 앞 마지막 쉼).
  exec(project, "place_savepoint", { mapId: FS2_ICE_LAKE_ID, x: ICE_SPOTS.save.x, y: ICE_SPOTS.save.y, id: "ev_fs2_ice_lake_save", name: "별빛 결정", mode: "slot",
    prompt: "기록하시겠습니까?", sparkleRadius: 2, heal: true });
  // 처음 들어서면 한 번.
  addEv(project, FS2_ICE_LAKE_ID, "ev_fs2_ice_lake_arrive", "얼음 호수", { x: 1, y: 0 }, [
    page("ev_fs2_ice_lake_arrive_idle", "대기", [], [], { priority: "below" }),
    page("ev_fs2_ice_lake_arrive_run", "들어선다", [sw(SW_SARAH)], [
      wait(300),
      say(SARAH, "호수가 통째로 얼었군.\n서리나루는 저 빙벽 굴 너머다."),
      say(ELENA, "검은 물길은 얼음 다리로만 건너자."),
      { kind: "setSelfSwitch", key: "A", value: true } as unknown as Command,
    ], { trigger: { kind: "auto" }, priority: "below" }),
    page("ev_fs2_ice_lake_arrive_done", "끝", [{ kind: "selfSwitch", key: "A", value: true } as unknown as Condition], [], { priority: "below" }),
  ]);
}

export interface FallenAct2Ids { hub: string; observatory: string; smithy: string }

export function applyFallenAct2Opening(project: Project, exec: Exec, ids: FallenAct2Ids): void {
  database(project, exec);
  cellMap(project, exec);
  barracks(project, exec);
  hubNight(project, exec, ids.hub);
  curfewHub(project, exec, ids.hub);
  observatoryNight(project, exec, ids.observatory);
  northGate(project, exec, ids.smithy);
  dawnwell(project, exec);
  cellEvents(M(project, FS2_CELL_ID));
  bridge(project, exec);
  northGateEvents(project, exec);
  if (FOREST_BEASTS.mapId) forestPathGate(project, FOREST_BEASTS.mapId, FOREST_BEASTS.cells);
  // B4 도착선이 정해진 뒤에 — 그 너머 빈터에만 마른 고목(바닥은 칠하지 않는다).
  scorchAshFields(project, exec);
  dawnwellEvents(project);
  northFortress(project, exec, ids.hub);
  snowPass(project, exec);
  buildFrostford(project, exec, ids.hub);
  fortressEvents(project, exec);
  frostFoes(project, exec, FS2_SNOW_PLAN.maps, FS2_SNOW_PLAN.fire);
  iceLake(project, exec);
  // B7 두 장이 같은 눈길로 보였다(7/10) — 장마다 랜드마크 하나와 길 목적 하나: 서리 가도 = 버려진 보급 수레·쇠바퀴 홈·이정표,
  // 눈보라 고개 = 회색 돌 옛 초소 폐허·얼음 속 파수꾼·고갯마루 전망(하늘탑 빛). 적·틈·모닥불을 세운 뒤에 깔아 그 칸을 피한다.
  applySnowLandmarks(project, exec, {
    mapIds: FS2_SNOW_PLAN.maps.map((m) => m.mapId),
    starts: FS2_SNOW_PLAN.maps.map((m) => m.entry),
    gaps: FS2_SNOW_PLAN.maps.map((m) => m.gaps.flat()),
    speakers: { kael: KAEL, elena: ELENA, sarah: SARAH },
  });
  detection(project, exec);
  curfewPatrolGait(project);
  courtKnightSight(project);
  fortressFixes(project, exec);
  waveFloorUnderFeet(project, exec);
  waveBgm(project, exec);
  widenEdgeGates(project);
  act2Quest(project, exec);
  applyFallenAct2Tower(project, exec);
}

/**
 * 임무 일지 — 2막 줄기. 독립 판정 세 판 모두 「기록 → 임무」에 1막 「떨어진 별 완료」만 있고 지금 할 일이 없다고 했다.
 * 노드는 이미 있는 줄기 스위치로 찬다(새 플래그 없음). 첫 노드(리노의 빵)는 여는 장면에서 차서 처음부터 「진행 중」이다.
 */
function act2Quest(project: Project, exec: Exec): void {
  const steps: [string, string][] = [
    [SW_BREAD, "리노가 감방에 넣어 준 납작빵을 받는다"],
    [SW_CELL_OPEN, "감방 쇠살문을 연다. 유난히 무거운 빵이 수상하다"],
    [SW_OUT, "순찰병 등불을 피해 막사 무기고에서 짐을 되찾고, 북동쪽 사다리로 광장에 오른다"],
    [SW_MIRE, "광장 서쪽 빵집에서 미레 아주머니를 찾는다"],
    [SW_HANEL, "광장 우물 사다리로 천문대에 숨어 들어가 하넬 선생님을 만난다"],
    [SW_ROHAN, "대장간 뒷문으로 들어가 로한을 만난다"],
    [SW_BRAM, "광장 북쪽 성벽 밑에서 브람 아저씨를 찾는다"],
    [SW_B4_EDGE, "개구멍으로 빠져나가 북쪽 숲 그늘까지 달아난다"],
    [SW_CERT, "재의 들판을 지나 북쪽 새벽샘 터에서 세린의 흔적을 찾는다"],
    [SW_SARAH, "북방 관문 요새를 뚫고 올라가 새라를 만난다"],
    [SW_FROST_ARRIVE, "요새 북문으로 나가 서리 가도를 넘어 서리나루에 닿는다"],
    [SW_VALEN_MET, "밤이 되면 얼어붙은 호수 섬 사당에서 발렌을 만난다"],
    [SW_ICE_DONE, "갈라지는 얼음을 건너 북쪽 돌계단에 오른다"],
    ...(FS2_RELEASE_STOP === "B9" ? [[SW_STOP_B9, "하늘탑에 들어선다"] as [string, string]] : []),
  ];
  const nodes = steps.map(([switchId, description], i) => ({ id: `fs2-${i + 1}`, description, completesWhen: { kind: "switch", switchId, value: true } }));
  exec(project, "define_quest", {
    id: "fs2_main", title: "빌린 불",
    summary: "제2막. 점령된 왕도를 빠져나가, 발렌이 데려간 이리스를 쫓아 북쪽 하늘탑으로 간다.",
    nodes, edges: nodes.slice(1).map((n, i) => ({ from: nodes[i]!.id, to: n.id })),
  });
}

/**
 * 맵 가장자리 출구가 한 칸뿐이면 길 폭 전체로 넓힌다 — 같은 가장자리에서 출구와 이어진(안쪽 칸에서 걸어 들어갈 수 있는) 칸마다
 * 출구 이벤트의 쌍둥이를 둔다. 독립 판정(2026-10-28): 재의 들판 북쪽 길은 x16~17 두 칸인데 출구 이벤트는 (15,0) 한 칸이라
 * 길 끝까지 걸어도 아무 일이 없었다(「북쪽 길이 막혔다」로 60걸음을 헤맸다).
 */
function widenEdgeGates(project: Project): void {
  const maps = Object.keys(project.maps).filter((id) => id.startsWith("fs2_") || FS2_NORTH_ROUTE.mapIds.includes(id) || FS2_SNOW.mapIds.includes(id));
  for (const mapId of maps) {
    const map = M(project, mapId);
    const gates = map.events.filter((e) => {
      const pg = e.pages?.[0];
      return pg?.trigger?.kind === "playerTouch" && (e.pages ?? []).length === 1 && pg.commands.some((c) => c.kind === "transfer")
        && (e.y === 0 || e.y === map.height - 1 || e.x === 0 || e.x === map.width - 1);
    });
    const taken = new Set(map.events.map((e) => `${e.x},${e.y}`));
    for (const gate of gates) {
      const horizontal = gate.y === 0 || gate.y === map.height - 1;
      const inward = horizontal ? { x: 0, y: gate.y === 0 ? 1 : -1 } : { x: gate.x === 0 ? 1 : -1, y: 0 };
      const enterable = (x: number, y: number) => x >= 0 && y >= 0 && x < map.width && y < map.height
        && canMove(project, map, x + inward.x, y + inward.y, x, y);
      let n = 0;
      for (const sign of [1, -1]) {
        for (let k = 1; k < 6; k += 1) {
          const x = horizontal ? gate.x + sign * k : gate.x, y = horizontal ? gate.y : gate.y + sign * k;
          const prevX = horizontal ? x - sign : x, prevY = horizontal ? y : y - sign;
          if (!enterable(x, y) || !canMove(project, map, prevX, prevY, x, y)) break;
          if (taken.has(`${x},${y}`)) continue;
          map.events.push({ ...structuredClone(gate), id: `${gate.id}_w${sign > 0 ? "p" : "m"}${k}`, x, y });
          taken.add(`${x},${y}`);
          n += 1;
        }
      }
      void n;
    }
  }
}

/**
 * 알아채기·다가오기(set_field_detection) — v1.25 무리별 성격(난이도 곡선 VQA). 주인공 걷기는 칸당 160ms.
 * - 짐승(들개·재까마귀·요새 사냥개·서리 늑대): 시야 7, 놀람 0.15초, 네 칸 돌진(칸당 0.1초), 평소 160ms.
 * - 도깨비·박쥐: 놀람 0.2초, 세 칸 돌진(칸당 0.11초), 평소 170ms.
 * - 순찰병(B2): 시야 6, 놀람 0.25초, 세 칸 돌진(0.11초), 평소 170ms — 약한 경비, 남북 길은 비워 둔다.
 * - 순찰 기사(B6 부터): 시야 7, 놀람 0.2초, 다섯 칸 돌진(0.1초), 평소 170ms.
 * - 재뱀·숯덩이 골렘: 느린 정예 — 돌진 없음, 뱀 300ms·골렘 400ms/칸, 골렘은 0.6초 늦게 알아챈다(피해 갈 수 있다).
 * 막사(시야 3 잠입 퍼즐)·B4 개구멍 기사·쇠뇌병(보초 값)은 놓을 때 정한 값을 그대로 쓴다. 닿으면 곧바로 전투다(place_field_enemy).
 */
const DETECTION_PROFILES: { troops: string[]; args: Rec }[] = [
  { troops: [FS2_PATROL_TROOP], args: { sightRange: 6, coneDegrees: 120, alertMs: 250, rush: true, rushSteps: 3, rushStepMs: 110, chaseStepMs: 170, searchMs: 4000, giveUpRange: 12 } },
  { troops: ["troop_fs2_starved_dogs", "troop_fs2_ash_crows", "troop_fs2_fort_dogs", "troop_fs2_frost_wolves", "troop_fs2_frost_mixed"], args: { sightRange: 7, coneDegrees: 110, alertMs: 150, rush: true, rushSteps: 4, rushStepMs: 100, chaseStepMs: 160 } },
  // 잿불 도깨비(B5) — 트인 재 들판의 매복꾼(2026-10-30 사용자: 「10칸 넘게 밖에서 알아보고 3배 이상 빨리, 닿는 순간 전투」).
  // 사방을 보고(allRound) 바위·고목이 시선을 안 가린다(lineOfSight:false). 알아챔 멈춤 없이 35ms/칸으로 끝까지 덮친다(예전 부유 110~170ms/칸의 3~5배).
  { troops: ["troop_fs2_ash_wisps", "troop_fs2_ash_wisps_pair"], args: { sightRange: 12, allRound: true, lineOfSight: false, alertMs: 0, rush: true, rushSteps: 30, rushStepMs: 35, chaseStepMs: 90, searchMs: 3000, giveUpRange: 22 } },
  { troops: ["troop_fs2_frost_bats"], args: { sightRange: 7, coneDegrees: 120, alertMs: 200, rush: true, rushSteps: 3, rushStepMs: 110, chaseStepMs: 170 } },
  // 요새 바깥 순찰 기사(B6) — 도개교 앞 눈 턱에서 멀리 보고 곧장 달려든다(사용자: 「더 빨리 알아보고 멀리서 덤비게」).
  { troops: [FS2_KNIGHT_TROOP_OUT], args: { sightRange: 12, allRound: true, alertMs: 100, rush: true, rushSteps: 16, rushStepMs: 70, chaseStepMs: 110, searchMs: 6000, giveUpRange: 22 } },
  { troops: [FS2_KNIGHT_TROOP, FS2_GATE_CAPTAIN_TROOP], args: { sightRange: 7, coneDegrees: 120, alertMs: 200, rush: true, rushSteps: 5, rushStepMs: 100, chaseStepMs: 170, searchMs: 5000, giveUpRange: 14 } },
  { troops: ["troop_fs2_ash_snakes"], args: { sightRange: 6, coneDegrees: 100, alertMs: 350, rush: false, chaseStepMs: 300 } },
  { troops: ["troop_fs2_cinder_golem"], args: { sightRange: 6, coneDegrees: 90, alertMs: 600, rush: false, chaseStepMs: 400, giveUpRange: 8 } },
];
/**
 * B2 통금 순찰병의 순찰 걸음(2026-11-01). set_field_detection 이 추격 박자(170ms/칸)를 맞추며 순찰 경로의 걸음마다 쉼을 늘려
 * 놓아(빠른 걸음 80ms + 쉼 다섯 번) 순찰병이 한 칸 튀고 0.5초 서기를 되풀이했다 — 길의 대부분을 서 있어 위협이 없었다.
 * 시야 밖 순찰만 고친다: 칸 사이 쉼 없이 보통 걸음(속도 4, 240ms/칸)으로 끝까지 걷고, 끝에서만 양옆을 한 번씩 둘러본다
 * (걷기 → 둘러보기 → 되돌아 걷기 — 길과 쉬는 자리가 읽힌다). 쫓기·덮치기 박자(chaseStepMs·chaseLunge)는 그대로다.
 */
function curfewPatrolGait(project: Project): void {
  const hub = M(project, FS2_HUB_NIGHT_ID);
  const side: Record<Dir, [Dir, Dir]> = { left: ["down", "up"], right: ["down", "up"], up: ["left", "right"], down: ["left", "right"] };
  let fixed = 0;
  for (const e of hub.events) {
    if (!JSON.stringify(e.pages ?? []).includes(`"troopId":"${FS2_PATROL_TROOP}"`)) continue;
    for (const pg of e.pages ?? []) {
      const mv = pg.movement as unknown as (Rec & { route?: { moves: { kind: string; dir?: Dir }[] } }) | undefined;
      if (mv?.type !== "chase" || !mv.route) continue;
      const dirs = mv.route.moves.filter((m) => m.kind === "move").map((m) => m.dir!) as Dir[];
      const moves: Rec[] = [];
      dirs.forEach((dir, i) => {
        moves.push({ kind: "move", dir });
        if (dirs[i + 1] === dir) return;
        // 길 끝 — 양옆을 둘러보고(각 0.45초) 돌아선다.
        const [a, b] = side[dir];
        moves.push({ kind: "turn", dir: a }, ...Array.from({ length: 4 }, () => ({ kind: "wait" })), { kind: "turn", dir: b }, ...Array.from({ length: 4 }, () => ({ kind: "wait" })));
      });
      mv.route = { ...mv.route, moves } as typeof mv.route;
      mv.speed = 4;
      fixed += 1;
    }
  }
  if (fixed < PATROLS.length) throw new Error(`[fallen-star act2] 통금 순찰병 순찰 걸음을 못 고쳤다(${fixed})`);
}

/**
 * 요새 바깥 순찰 기사의 시야를 12칸으로 되돌린다(B6 다듬기 2026-10-31 첫 플레이 녹화: 9칸 앞 탁 트인 흙길에 서 있는데도 16초 동안 움직이지 않았다).
 * set_field_detection 은 맵 입구 칸에서 가까운 추격자의 시야를 깎는다(입구 매복 방지) — 이 맵에서는 성문 망루에서 도로 나오는
 * 도개교 칸(35,20~21)이 입구로 잡혀 기사(35,27) 시야가 12 → 5 로 줄었다. 그 입구는 요새 안에서 돌아 나오는 길이라 들어서자마자
 * 붙잡히는 매복이 아니다(기사는 성문 앞 길목을 지키고, 지나가려면 어차피 마주친다). 시야만 저작 값으로 되돌리고 나머지(돌진·수색)는 그대로.
 */
function courtKnightSight(project: Project): void {
  const knight = M(project, FS2_FORT_COURT_ID).events.find((e) => JSON.stringify(e.pages ?? []).includes("sw_fs2_fort_knight_court_down")
    && (e.pages ?? []).some((pg) => pg.movement?.type === "chase"));
  if (!knight) throw new Error("[fallen-star act2] 요새 바깥 순찰 기사가 없다");
  for (const pg of knight.pages ?? []) {
    if (pg.movement?.type !== "chase") continue;
    const mv = pg.movement as unknown as Rec;
    mv.sightRange = 12;
    mv.sight = { ...((mv.sight as Rec | undefined) ?? {}), range: 12, facing: "any" };
    mv.giveUpRange = Math.max(Number(mv.giveUpRange ?? 0), 22);
  }
}

function detection(project: Project, exec: Exec): void {
  const routeMaps = [...FS2_NORTH_ROUTE.mapIds, ...FS2_SNOW.mapIds];
  // 막사는 시야 3칸의 잠입 퍼즐이다. 야외 적 설정으로 덮으면 순찰에서 떨어진 동쪽 통로까지 감지한다.
  const act2Maps = Object.keys(project.maps).filter((id) => id !== FS2_BARRACKS_ID && (id.startsWith("fs2_") || routeMaps.includes(id)));
  const byTroop = new Map<string, string[]>();
  for (const id of act2Maps) for (const e of M(project, id).events) {
    const pages = e.pages ?? [];
    if (!pages.some((p) => p.movement?.type === "chase")) continue;
    const troop = JSON.stringify(pages).match(/"troopId":"([^"]+)"/)?.[1];
    if (!troop || troop === FS2_CROSSBOW_TROOP) continue;   // 쇠뇌병은 놓을 때 준 보초 값(좁은 부채꼴·긴 시야)을 그대로 쓴다
    byTroop.set(troop, [...(byTroop.get(troop) ?? []), e.id]);
  }
  for (const profile of DETECTION_PROFILES) {
    const ids = profile.troops.flatMap((t) => byTroop.get(t) ?? []);
    for (const t of profile.troops) byTroop.delete(t);
    if (ids.length) exec(project, "set_field_detection", { mapIds: act2Maps, eventIds: ids, ...profile.args });
  }
  // 목록에 없는 무리(새로 더한 적)는 짐승 기본값 — 빠뜨려도 느린 옛 추격으로 남지 않게.
  const rest = [...byTroop.values()].flat();
  if (rest.length) exec(project, "set_field_detection", { mapIds: act2Maps, eventIds: rest, ...DETECTION_PROFILES[1]!.args });
}
