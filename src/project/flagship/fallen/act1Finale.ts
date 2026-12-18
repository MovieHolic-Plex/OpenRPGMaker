/**
 * 『폴른 스타』 제1막 새 뼈대(2026-10-24).
 *
 * 1. 추락지 중간 보스 — 이리스가 합류하자마자 발렌이 숲길을 올라온다. 소환·「심판의 빛」·2페이즈는 그대로(수호상만 뺀 트룹),
 *    앞뒤 장면과 연막 퇴장. 지하의 발렌 결전·등장 신호는 걷어 낸다(발렌은 숲에서 물러난 뒤 마을 포위 때 다시 나온다).
 * 2. 지하 미궁 — 옛 별지기의 방 렌즈가 아래를 비추면 별 봉인이 열린다 → 지하 3층(가라앉은 회랑, 레버·쇠살문·막다른 길 보상·광신도)
 *    → 지하 4층(쉼터: 기록 결정·샘·다친 광신도 / 달빛의 용 / 기계 패널).
 * 3. 달빛의 용 — 마법 무효(damageTypeRates.magic 0). 카엘 「돌진 찌르기」·이리스 「충전 광선포」가 「관통상」을 남기면
 *    마법이 3배로 들어간다(상태 damageTypeRates.magic 300). 전투 중 알림은 enemyState 조건 페이지.
 * 4. 기계 패널 — 「달의 아이」 우화(단말 문체, 여러 쪽). 끝에 카엘이 살아 있는 손으로 대답하고, 소거 안내가 이리스에게 닿는다.
 * 5. 승강 장치로 천문대 → 광장. 기사 수십이 에워싸고, 발렌·하넬, 「잡아라」, 제1막 끝 카드.
 *
 * 사람 그림은 새로 만들지 않는다(RTP 걷기 칩: Actor1 #2 기사 · People3 #7 병사 · Monster2 #1 용 · Actor3 #2 광신도).
 * 모든 대사 편집 뒤, 얼굴(applySpeakerFaces) 앞에서 한 번 부른다.
 */
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { isPassable } from "@/project/collision";
import type { ActorRecord, Command, Condition, EnemyRecord, EventPage, GameEvent, GameMap, Project, SkillRecord, StateRecord, TroopRecord } from "@/project/types";
import { FS_NAMES, FS_PREFIX } from "../fallenStarStory";
import { build, lightRoom } from "../fallenStarRooms";
import { FS_VALEN_CHARSET_ID, FS_VALEN_CHARSET_INDEX } from "../fallenValenChip";
import { B3, B3_ROOM, B4, B4_ROOM, FS_B3_ID, FS_B3_NAME, FS_B4_ID, FS_B4_NAME } from "./vaultLabyrinthRooms";
import { applyFallenVaultCombat, FS_INQ, FS_INQ_CHIPS, FS_VAULT_TROOPS } from "./vaultCombat";

const SAVE_PROMPT = "기록하시겠습니까?";

type Exec = (project: Project, name: string, args: Record<string, unknown>) => void;
type Cell = { x: number; y: number };
type Dir = "up" | "down" | "left" | "right";
type Rec = Record<string, unknown>;

const H = `천문대장 ${FS_NAMES.master}`;
const KAEL = FS_NAMES.hero;
const ELENA = FS_NAMES.mage;
const IRIS = FS_NAMES.android;
const VALEN = FS_NAMES.inquisitor;
const FANATIC = "교단 광신도";

// ── 스위치 ─────────────────────────────────────────────────────────────
const SW_IRIS_JOINED = "sw_fs_iris_joined";
const SW_CRASH_ON = "sw_fs_valen_crash_on";
const SW_CRASH_MET = "sw_fs_valen_crash_met";
const SW_SOLDIERS_GONE = "sw_fs_valen_soldiers_gone";
const SW_VALEN_LOST = "sw_fs_valen_lost";
const SW_SQUAD_DOWN = "sw_fs_valen_squad_down";
const SW_STEP2 = "sw_fs_main_step2";
const SW_STEP3 = "sw_fs_main_step3";
const SW_DONE = "sw_fs_main_done";
const SW_SEAL_OPEN = "sw_fs_vault_seal_open";
const SW_WEST_LEVER = "sw_fs_b3_west_lever";
const SW_SUN_LEVER = "sw_fs_b3_sun_lever";
const SW_MOON_LEVER = "sw_fs_b3_moon_lever";
const SW_ALARM = "sw_fs_b3_alarm_rung";
const SW_ALARM_RUSH = "sw_fs_b3_alarm_rush";
const SW_ALARM_DONE = "sw_fs_b3_alarm_done";
const SW_PATROL_ON = "sw_fs_b3_patrol_on";
const SW_PATROL_DONE = "sw_fs_b3_patrol_done";
const SW_LEDGE_ON = "sw_fs_b3_ledge_on";
const SW_LEDGE_DONE = "sw_fs_b3_ledge_done";
const SW_PRISONER_ON = "sw_fs_b2_prisoner_on";
const SW_PRISONER_DONE = "sw_fs_b2_prisoner_done";
const SW_DRAGON_MET = "sw_fs_dragon_met";
const SW_DRAGON_DOWN = "sw_fs_dragon_down";
const SW_DRAGON_CRACK = "sw_fs_dragon_crack";
const SW_LIFTED = "sw_fs_act1_lifted";
const SW_LIFT_OPEN = "sw_fs_b4_lift_open";
/** 천문대에 승강 장치가 올라와 서는 자리(발판 왼쪽 위 = 주인공 칸). */
const OBS_LIFT = { x: 4, y: 18 } as const;
const SW_SIEGE = "sw_fs_siege_on";
const SW_SIEGE_HANEL = "sw_fs_siege_hanel";
const SW_SIEGE_VALEN = "sw_fs_siege_valen";

// ── 데이터베이스 id ─────────────────────────────────────────────────────
export const FS_PIERCED_STATE = "state_fs_pierced";
export const FS_DRAGON_ENEMY = "enemy_fs_moon_dragon";
export const FS_DRAGON_TROOP = "troop_fs_dragon";
export const FS_VALEN_CRASH_TROOP = "troop_fs_valen_crash";
const PIERCE_SKILLS = ["skill_hero_rush_pierce", "skill_gunner_snipe"];

// ── 명령 조각 ───────────────────────────────────────────────────────────
const say = (speaker: string, body: string, extra: Rec = {}): Command => ({ kind: "text", speaker, body, ...extra } as unknown as Command);
const narrate = (body: string, extra: Rec = {}): Command => ({ kind: "text", body, ...extra } as unknown as Command);
const sign = (who: string, body: string): Command => say(who, body);
const term = (body: string): Command => ({ kind: "text", body, style: "terminal", position: "center" } as unknown as Command);
const wait = (ms: number): Command => ({ kind: "wait", ms } as Command);
const sw = (switchId: string, value = true): Condition => ({ kind: "switch", switchId, value } as Condition);
const fork = (condition: unknown, then: Command[], otherwise: Command[] = []): Command => ({ kind: "fork", condition, then, else: otherwise } as unknown as Command);
const setSw = (switchId: string, value = true): Command => ({ kind: "setSwitch", switchId, value } as Command);
const m2 = (commandId: string, fields: Rec): Command => ({ kind: "m2Command", commandId, fields } as unknown as Command);
const se = (resourceId: string): Command => ({ kind: "playAudio", resourceId, loop: false, channel: "se" } as unknown as Command);
const bgm = (resourceId: string): Command => ({ kind: "playAudio", resourceId, loop: true, channel: "bgm" } as unknown as Command);
const stopBgm = (): Command => ({ kind: "stopAudio", channel: "bgm" } as unknown as Command);
const emote = (target: string, kind: string, durationMs = 800): Command =>
  ({ kind: "showEmote", target: target === "player" ? "player" : { eventId: target }, emote: kind, durationMs } as unknown as Command);
const route = (eventId: string, moves: Rec[], waitFor = true): Command =>
  ({ kind: "moveEvent", eventId, route: { moves, repeat: false, wait: waitFor, skippable: true } } as unknown as Command);
const walk = (dirs: Dir[]): Rec[] => dirs.map((dir) => ({ kind: "move", dir }));
/** 흔들림 세기는 카탈로그 값(1·3·6·10)만 — 1·2 약하게, 3 보통, 4 세게. */
const shake = (level = 3, durationMs = 500): Command =>
  m2("m2-048-shake-screen", { intensity: level <= 1 ? "1" : level <= 3 ? "3" : "6", durationMs, direction: "vertical" });
const flash = (color = "white", durationMs = 300): Command => m2("m2-047-flash-screen", { color, value: "flash", durationMs });
const fx = (preset: string, x: number, y: number, durationMs: number): Command =>
  m2("m2-224-particle-effect", { preset, target: "tile", x, y, durationMs, wait: false });
const letterbox = (): Command => m2("m2-202-screen-effect", { effect: "letterbox", value: "12", durationMs: 600 });
const clearLetterbox = (): Command => m2("m2-202-screen-effect", { effect: "clearLetterbox", value: "", durationMs: 500 });
const fadeOut = (ms = 1200): Command => m2("m2-202-screen-effect", { effect: "fadeOut", value: "", durationMs: ms });
const fadeIn = (ms = 900): Command => m2("m2-202-screen-effect", { effect: "fadeIn", value: "", durationMs: ms });
const scroll = (direction: Dir, distance: number, durationMs = 700): Command =>
  m2("m2-049-scroll-map", { direction, distance: String(distance), durationMs: String(durationMs), wait: "true" });
const scrollBack = (): Command => m2("m2-049-scroll-map", { mode: "return", durationMs: "500", wait: "true" });
const cutBegin = (): Command => ({ kind: "cutsceneControl", mode: "begin", skippable: true } as unknown as Command);
const cutEnd = (): Command => ({ kind: "cutsceneControl", mode: "end" } as unknown as Command);
const cutLabel = (): Command => ({ kind: "label", name: "cutscene_end" } as unknown as Command);
const transfer = (mapId: string, at: Cell, direction: Dir = "down"): Command =>
  ({ kind: "transfer", mapId, x: at.x, y: at.y, direction, fade: "black" } as unknown as Command);
const battle = (troopId: string, canLose: boolean, canEscape = false): Command => ({ kind: "battleProcessing", troopId, canEscape, canLose } as unknown as Command);
const won = (then: Command[], otherwise: Command[] = []): Command => fork({ kind: "battleResult", result: "victory" }, then, otherwise);
const item = (itemId: string, amount = 1): Command => ({ kind: "changeItem", itemId, op: "+=", amount } as unknown as Command);
const look = (eventId: string, fields: Rec): Command =>
  m2("m2-225-sprite-look", Object.fromEntries(Object.entries({ target: eventId ? "event" : "this-event", ...(eventId ? { eventId } : {}), ...fields }).map(([k, v]) => [k, typeof v === "boolean" ? v : String(v)])));

const fixedMove = { type: "fixed", speed: 3, frequency: 3 };
function page(id: string, name: string, conditions: Condition[], commands: Command[], extra: Rec = {}): EventPage {
  return {
    id, name, conditions, graphic: { transparent: true }, trigger: { kind: "action" }, priority: "same", overlapForbidden: false,
    movement: fixedMove, commands, ...extra,
  } as unknown as EventPage;
}
function addEvent(map: GameMap, id: string, name: string, at: Cell, pages: EventPage[]): GameEvent {
  map.events = map.events.filter((e) => e.id !== id);
  const event = { id, name, x: at.x, y: at.y, trigger: { kind: "action" }, commands: [], pages } as unknown as GameEvent;
  map.events.push(event);
  return event;
}
const chip = (sprite: string, characterIndex: number, direction: Dir, uploaded = false): Rec => ({
  sprite: { type: uploaded ? "uploaded" : "bundled", id: sprite }, direction, pattern: charsetFrameIndex({ characterIndex, direction, pattern: 1 }),
});
const valenChip = (direction: Dir): Rec => chip(FS_VALEN_CHARSET_ID, FS_VALEN_CHARSET_INDEX, direction, true);
const KNIGHT: [string, number] = ["tex_easyrpg_charset_actor1", 2];
const SOLDIER: [string, number] = ["tex_easyrpg_charset_people3", 7];
const HANEL_CHIP: [string, number] = ["tex_easyrpg_charset_people3", 4];

function ensureSwitch(project: Project, id: string, name: string): void {
  if (!project.switches.some((s) => s.id === id)) project.switches.push({ id, name });
}
function M(project: Project, id: string): GameMap {
  const map = project.maps[id];
  if (!map) throw new Error(`[fallen-star act1] 맵이 없다: ${id}`);
  return map;
}
function eachList(commands: Command[], visit: (list: Command[]) => void): void {
  visit(commands);
  for (const cmd of commands) {
    const rec = cmd as unknown as Rec;
    for (const key of ["then", "else", "cancelBranch", "commands"]) if (Array.isArray(rec[key])) eachList(rec[key] as Command[], visit);
    for (const option of (rec.options as { branch?: Command[] }[] | undefined) ?? []) if (Array.isArray(option.branch)) eachList(option.branch, visit);
  }
}
const bodyOf = (c: Command | undefined): string => (c && c.kind === "text" ? String((c as { body?: string }).body ?? "") : "");

// ── 길 찾기(칸 통행만 본다) ───────────────────────────────────────────
const STEPS: Array<[Dir, number, number]> = [["up", 0, -1], ["down", 0, 1], ["left", -1, 0], ["right", 1, 0]];
function bfs(project: Project, map: GameMap, from: Cell, blocked: Set<string> = new Set()): Map<string, { d: number; prev?: string; dir?: Dir }> {
  const seen = new Map<string, { d: number; prev?: string; dir?: Dir }>();
  const key = (x: number, y: number) => `${x},${y}`;
  seen.set(key(from.x, from.y), { d: 0 });
  const queue: Cell[] = [from];
  while (queue.length) {
    const c = queue.shift()!;
    const d = seen.get(key(c.x, c.y))!.d;
    for (const [dir, dx, dy] of STEPS) {
      const nx = c.x + dx, ny = c.y + dy;
      if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height) continue;
      const k = key(nx, ny);
      if (seen.has(k) || blocked.has(k) || !isPassable(project, map, nx, ny)) continue;
      seen.set(k, { d: d + 1, prev: key(c.x, c.y), dir });
      queue.push({ x: nx, y: ny });
    }
  }
  return seen;
}
function pathTo(project: Project, map: GameMap, from: Cell, to: Cell, blocked: Set<string> = new Set()): Dir[] {
  const tree = bfs(project, map, from, blocked);
  let k = `${to.x},${to.y}`;
  if (!tree.has(k)) throw new Error(`[fallen-star act1] ${map.id} 에서 ${from.x},${from.y} → ${to.x},${to.y} 길이 없다`);
  const dirs: Dir[] = [];
  while (tree.get(k)!.prev) { dirs.unshift(tree.get(k)!.dir!); k = tree.get(k)!.prev!; }
  return dirs;
}

/** 맵 한 칸의 타일이 몇 층에 있는지(changeTile 층 이름). */
function layerOf(map: GameMap, at: Cell, tile: number): "lower" | "upper" | "lower2" | "upper2" {
  const i = at.y * map.width + at.x;
  const m = map as unknown as Record<string, number[] | undefined>;
  if (m.upperTiles?.[i] === tile) return "upper";
  if (m.lowerTiles?.[i] === tile) return "lower";
  if (m.lowerOverlayTiles?.[i] === tile) return "lower2";
  if (m.upperOverlayTiles?.[i] === tile) return "upper2";
  throw new Error(`[fallen-star act1] ${map.id} ${at.x},${at.y} 에 타일 ${tile} 이 없다`);
}
/** from 그림 칸들을 to 그림으로 바꾸는 changeTile 묶음(같은 순서의 타일 쌍). */
function swapTiles(map: GameMap, cells: Array<Cell & { from: number; to: number }>): Command[] {
  return cells.map((c) => ({ kind: "changeTile", mapId: map.id, layer: layerOf(map, c, c.from), x: c.x, y: c.y, tile: c.to } as unknown as Command));
}

// ════════════════════════════════════════════════════════════════════
// 1. 데이터베이스 — 관통상·용·추락지 발렌 트룹
// ════════════════════════════════════════════════════════════════════

function upsert<T extends { id: string }>(list: T[], record: T): void {
  const at = list.findIndex((r) => r.id === record.id);
  if (at >= 0) list[at] = record; else list.push(record);
}
const act = (skillId: string, priority: number, condition: Rec = { kind: "always" }) =>
  ({ skillId, priority, condition, switchOnAfterAction: { enabled: false }, switchOffAfterAction: { enabled: false } });

function database(project: Project): void {
  const db = project.database;
  // 관통상 — 그 자체로는 아무것도 아니다. 「마법 무효」 비늘(받는 마법 0%)을 이 상태가 300% 로 갈아 끼운다.
  upsert(db.states as StateRecord[], {
    id: FS_PIERCED_STATE, name: "관통상", restriction: "없음", removalCondition: "전투 종료",
    recoverNaturallyFromTurn: 3, recoverNaturallyChance: 100, battleAura: "paralyze-spark",
    runtimeEffects: { damageTypeRates: { magic: 300 }, removeOnBattleEnd: true },
  } as StateRecord);
  for (const id of PIERCE_SKILLS) {
    const skill = db.skills.find((s) => s.id === id) as SkillRecord | undefined;
    if (!skill) throw new Error(`[fallen-star act1] 기술 ${id} 이 없다`);
    skill.stateEffects = [...(skill.stateEffects ?? []).filter((e) => e.stateId !== FS_PIERCED_STATE), { stateId: FS_PIERCED_STATE, chance: 100, operation: "add" }];
    if (!skill.description?.includes("관통상")) skill.description = `${skill.description ?? ""}\n맞으면 「관통상」을 입힌다.`.trim();
  }
  // 다른 적은 관통상에 걸리지 않는다(마법 3배는 용의 비늘에만 뜻이 있다).
  for (const enemy of db.enemies) enemy.stateRates = { ...(enemy.stateRates ?? {}), [FS_PIERCED_STATE]: "E" } as EnemyRecord["stateRates"];

  const base = db.skills.find((s) => s.id === "skill_fs_judgment") as SkillRecord;
  const skill = (id: string, fields: Partial<SkillRecord>): SkillRecord => ({ ...(JSON.parse(JSON.stringify(base)) as SkillRecord), id, stateEffects: [], ...fields } as SkillRecord);
  upsert(db.skills, skill("skill_fs_dragon_bite", {
    name: "물어뜯기", scope: "enemy", power: 90, chargeTurns: undefined, animationId: "anim_gen_claw_rake", elementId: undefined,
    description: "달빛의 용이 한 사람을 문다.", effect: { kind: "damage", statistic: "attack", affects: "hp" },
  } as Partial<SkillRecord>));
  upsert(db.skills, skill("skill_fs_dragon_tail", {
    name: "꼬리 휩쓸기", scope: "allEnemies", power: 50, chargeTurns: undefined, animationId: "anim_gen_tackle_impact", elementId: undefined,
    description: "꼬리로 앞줄을 쓸어 낸다.", effect: { kind: "damage", statistic: "attack", affects: "hp" },
  } as Partial<SkillRecord>));
  upsert(db.skills, skill("skill_fs_dragon_breath", {
    name: "달빛 숨결", scope: "allEnemies", power: 110, chargeTurns: 1, animationId: "anim_gen_ice_shatter", elementId: "ice",
    description: "한 차례 숨을 모았다가 서리를 내뿜는다.\n숨을 모으는 차례에 방어하면 덜 다친다.", effect: { kind: "damage", statistic: "mind", affects: "hp" },
  } as Partial<SkillRecord>));
  upsert(db.skills, skill("skill_fs_dragon_scales", {
    name: "비늘 세우기", scope: "self", power: 0, chargeTurns: undefined, animationId: "anim_gen_power_aura", elementId: undefined,
    description: "갈라진 비늘을 다시 닫고 몸을 굳힌다.", effect: { kind: "support" },
    stateEffects: [{ stateId: FS_PIERCED_STATE, chance: 100, operation: "remove" }, { stateId: "state_defense_up", chance: 100, operation: "add" }],
  } as Partial<SkillRecord>));

  const template = db.enemies.find((e) => e.id === "enemy_dragon_blue") ?? db.enemies.find((e) => e.id === "enemy_fs_guardian");
  if (!template) throw new Error("[fallen-star act1] 용 견본 적이 없다");
  const neutral = Object.fromEntries(Object.keys(template.elementRates ?? {}).map((k) => [k, "C"]));
  upsert(db.enemies, {
    ...(JSON.parse(JSON.stringify(template)) as EnemyRecord),
    id: FS_DRAGON_ENEMY, name: "달빛의 용", level: 10, monsterResourceId: "generated-enemy-dragon-blue", battleScalePercent: 150,
    skillIds: ["skill_fs_dragon_bite", "skill_fs_dragon_tail", "skill_fs_dragon_breath", "skill_fs_dragon_scales"],
    stats: { maxHp: 3200, maxMp: 99, attack: 165, defense: 160, mind: 130, agility: 40 },
    damageTypeRates: { magic: 0 },
    actions: [
      act("skill_fs_dragon_bite", 6), act("skill_fs_dragon_tail", 5),
      act("skill_fs_dragon_breath", 10, { kind: "turn", start: 3, interval: 4 }),
      // 오래 끌면(기믹 없이 평타로 버티면) 숨결이 두 차례마다 — 비늘을 가르지 않으면 이길 수 없게 하는 시계.
      act("skill_fs_dragon_breath", 11, { kind: "turn", start: 14, interval: 2 }),
      act("skill_fs_dragon_scales", 9, { kind: "turn", start: 5, interval: 4 }),
    ],
    stateRates: { [FS_PIERCED_STATE]: "A", state_sleep: "E", state_stop: "E", state_paralysis: "E", state_poison: "D", state_defense_down: "C" },
    elementRates: { ...neutral, ice: "E", fire: "C" },
    collapseEffect: "bossSink",
    rewards: { exp: 520, gold: 420, dropRatePercent: 0, drops: [{ itemId: "item_scale", ratePercent: 100, quantity: 1, condition: { kind: "always" } }] },
  } as unknown as EnemyRecord);
  db.enemies.find((e) => e.id === FS_DRAGON_ENEMY)!.stateRates = { [FS_PIERCED_STATE]: "A", state_sleep: "E", state_stop: "E", state_paralysis: "E", state_poison: "D", state_defense_down: "C" } as EnemyRecord["stateRates"];

  const text = (body: string, speaker?: string): Command => (speaker ? say(speaker, body) : narrate(body));
  upsert(db.troops, {
    id: FS_DRAGON_TROOP, name: "달빛의 용", enemyIds: [FS_DRAGON_ENEMY],
    members: [{ enemyId: FS_DRAGON_ENEMY, x: 0, y: 0, hidden: false }], autoAlign: true, uncapturable: true,
    backdropLayers: [{ preset: "glow", opacity: 70 }, { preset: "fog", opacity: 40 }, { preset: "embers", opacity: 30 }],
    battleEventPages: [
      { id: "troop_fs_dragon_open", name: "시작 — 마력이 미끄러진다", span: "battle", runOnce: true, conditions: [{ kind: "onRound", round: 1 }],
        commands: [text("비늘이 마력을 먹어요.\n이대로는 주문이 미끄러져요.", IRIS), text("…어딘가 틈이 있을 거야.", KAEL)] },
      { id: "troop_fs_dragon_crack", name: "관통상 — 비늘이 갈라졌다", span: "battle", runOnce: false,
        conditions: [{ kind: "enemyState", enemyId: FS_DRAGON_ENEMY, stateId: FS_PIERCED_STATE }, sw(SW_DRAGON_CRACK, false)],
        commands: [setSw(SW_DRAGON_CRACK), text("비늘이 쩍 갈라진다!\n그 틈으로 마력이 먹힌다.")] },
      { id: "troop_fs_dragon_close", name: "관통상 풀림 — 비늘이 닫혔다", span: "battle", runOnce: false,
        conditions: [{ kind: "enemyState", enemyId: FS_DRAGON_ENEMY, stateId: FS_PIERCED_STATE, present: false }, sw(SW_DRAGON_CRACK, true)],
        commands: [setSw(SW_DRAGON_CRACK, false), text("비늘이 다시 닫힌다!\n마력이 또 튕겨 나간다.")] },
      { id: "troop_fs_dragon_phase2", name: "2페이즈 — 체력 절반", span: "battle", runOnce: true,
        conditions: [{ kind: "enemyHpBelow", enemyId: FS_DRAGON_ENEMY, percent: 50 }],
        commands: [text("달빛의 용이 몸을 웅크린다.\n등 비늘이 날을 세운다."),
          m2("m2-100-change-enemy-state", { target: FS_DRAGON_ENEMY, operation: "add", value: "state_agility_up" })] },
    ],
  } as unknown as TroopRecord);

  valenCrash(project, text);
  // 지하 미궁의 심문회 무리·달빛의 용 다시 짜기(fallen/vaultCombat.ts) — 용 트룹 위에 덮는다.
  applyFallenVaultCombat(project);
}

// ── 추락지 발렌 — 두 전투(1: 심문회 병사 넷 · 2: 발렌 → 골렘 → 금단의 주술·기계) ─────────
export const FS_VALEN_ENEMY = "enemy_fs_valen";
export const FS_VALEN_SOLDIER = "enemy_fs_valen_soldier";
/** 창병(People3 #7 — 그림이 창을 든 병사다. 옛 이름 「석궁병」은 그림과 맞지 않았다). */
export const FS_VALEN_SPEARMAN = "enemy_fs_valen_spearman";
/** 1전 — 발렌 없이 심문회 병사 넷(병사 둘·창병 둘). 발렌은 2전부터 직접 나선다. */
export const FS_VALEN_SQUAD_TROOP = "troop_fs_valen_squad";
export const FS_VALEN_GOLEM = "enemy_fs_valen_golem";
export const FS_VALEN_MACHINE_STATE = "state_fs_valen_machine";
export const FS_CIRCUIT_ITEM = "item_fs_circuit";
export const FS_IRIS_SHOCK_SKILL = "skill_fs_iris_shock";
const SW_VALEN_P2 = "sw_fs_valen_p2";
const SW_VALEN_P3 = "sw_fs_valen_p3";

function valenCrash(project: Project, text: (body: string, speaker?: string) => Command): void {
  const db = project.database;
  const clone = <T,>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
  const valen = db.enemies.find((e) => e.id === FS_VALEN_ENEMY);
  if (!valen) throw new Error("[fallen-star act1] enemy_fs_valen 이 없다");
  // 사람 크기(아군과 같은 걷기 칩 비율) · 보스라 HP 를 숨긴다.
  delete (valen as Partial<EnemyRecord>).battleScalePercent;
  (valen as EnemyRecord & { hideHp?: boolean }).hideHp = true;
  valen.stats = { ...valen.stats, maxHp: 1500, attack: 115, defense: 70, mind: 100, agility: 48 };
  // 같은 사람 모양 적(광신도·설교자)도 사람 크기로.
  for (const id of ["enemy_fs_fanatic", "enemy_fs_fanatic_preacher"]) {
    const e = db.enemies.find((x) => x.id === id);
    if (e) delete (e as Partial<EnemyRecord>).battleScalePercent;
  }
  // 심판의 빛 — 얼음이 아니라 빛기둥.
  const judgment = db.skills.find((x) => x.id === "skill_fs_judgment") as SkillRecord | undefined;
  if (!judgment) throw new Error("[fallen-star act1] skill_fs_judgment 가 없다");
  judgment.animationId = "anim_gen_holy_beam";
  judgment.elementId = "holy";

  // 금단의 주술 — 기계의 몸. 물리 무효 · 마법 1/4 · 번개(전기)만 두 배로 들어간다.
  upsert(db.states as StateRecord[], {
    id: FS_VALEN_MACHINE_STATE, name: "기계화", restriction: "없음", removalCondition: "전투 종료", battleAura: "paralyze-spark",
    recoverNaturallyFromTurn: 0, recoverNaturallyChance: 0, recoverWhenHitChance: 0,
    runtimeEffects: {
      transformResourceId: "generated-enemy-valen-machine", removeOnBattleEnd: true,
      damageTypeRates: { physical: 0, magic: 25, elements: { thunder: 200 } },
    },
  } as unknown as StateRecord);

  const base = db.skills.find((x) => x.id === "skill_fs_judgment") as SkillRecord;
  const skill = (id: string, fields: Partial<SkillRecord>): SkillRecord => ({ ...clone(base), id, stateEffects: [], chargeTurns: undefined, ...fields } as SkillRecord);
  upsert(db.skills, skill("skill_fs_valen_piston", {
    name: "강철 주먹", scope: "enemy", power: 70, animationId: "anim_gen_tackle_impact", elementId: undefined,
    description: "쇳덩이가 된 팔로 내리친다.", effect: { kind: "damage", statistic: "attack", affects: "hp" },
  } as Partial<SkillRecord>));
  upsert(db.skills, skill("skill_fs_valen_overload", {
    name: "과부하", scope: "allEnemies", power: 46, chargeTurns: 1, animationId: "anim_gen_thunder_strike", elementId: "thunder",
    description: "몸 안의 회로를 한꺼번에 터뜨린다.\n모으는 차례에 방어하면 덜 다친다.", effect: { kind: "damage", statistic: "mind", affects: "hp" },
  } as Partial<SkillRecord>));
  // 이리스 「전격탄」 — 별빛 사수의 전기 탄환(공격력 계열·번개). 기계의 몸을 태운다.
  const shot = db.skills.find((x) => x.id === "skill_gunner_shot") as SkillRecord | undefined;
  if (!shot) throw new Error("[fallen-star act1] skill_gunner_shot 이 없다");
  upsert(db.skills, {
    ...clone(shot), id: FS_IRIS_SHOCK_SKILL, name: "전격탄", power: 62, elementId: "thunder", animationId: "anim_gen_thunder_strike",
    mpCost: { flat: 5, percentMax: 0 }, criticalRate: 10, weaponAffinity: undefined,
    description: "번개를 실어 쏜다.",
  } as unknown as SkillRecord);
  const iris = db.actors.find((a) => a.id === "actor_fs_iris") as (ActorRecord & { learnedSkills?: { level: number; skillId: string }[] }) | undefined;
  if (!iris) throw new Error("[fallen-star act1] actor_fs_iris 가 없다");
  iris.learnedSkills = [...(iris.learnedSkills ?? []).filter((l) => l.skillId !== FS_IRIS_SHOCK_SKILL), { level: 1, skillId: FS_IRIS_SHOCK_SKILL }];

  // 엘레나도 번개를 일찍 배운다(연쇄 번개 Lv5) — 기계 발렌의 답이 이리스 혼자가 아니게.
  const elena = db.actors.find((a) => a.id === "actor_fs_elena") as (ActorRecord & { learnedSkills?: { level: number; skillId: string }[] }) | undefined;
  if (elena) elena.learnedSkills = [...(elena.learnedSkills ?? []).filter((l) => l.skillId !== "skill_mage_chain_lightning"), { level: 5, skillId: "skill_mage_chain_lightning" }];
  const act3 = (skillId: string, priority: number) => act(skillId, priority, { kind: "status", stateId: FS_VALEN_MACHINE_STATE, present: true });
  valen.skillIds = [...new Set([...(valen.skillIds ?? []), "skill_fs_valen_piston", "skill_fs_valen_overload"])];
  valen.actions = [
    ...(valen.actions ?? []).filter((a) => !["skill_fs_valen_piston", "skill_fs_valen_overload"].includes(a.skillId)),
    act3("skill_fs_valen_piston", 12) as EnemyRecord["actions"][number],
    act3("skill_fs_valen_overload", 11) as EnemyRecord["actions"][number],
  ];
  // 회로 — 발렌이 사라진 자리에 떨어진다(이벤트가 준다). 검은 그대로 떨군다.
  upsert(db.items, {
    ...clone(db.items.find((i) => i.id === "item_fs_star_key")!), id: FS_CIRCUIT_ITEM, name: "회로",
    description: "발렌이 사라진 곳에 떨어져 있었다.\n손바닥만 한 쇠판에\n금빛 선이 희미하게 깜빡인다.",
  } as unknown as typeof db.items[number]);

  // 병사·창병·골렘.
  const fanatic = db.enemies.find((e) => e.id === "enemy_fs_fanatic");
  const golem = db.enemies.find((e) => e.id === "enemy_golem_stone") ?? db.enemies.find((e) => e.id === "enemy_fs_guardian");
  if (!fanatic || !golem) throw new Error("[fallen-star act1] 병사·골렘 견본이 없다");
  const human = (id: string, name: string, battler: string, stats: EnemyRecord["stats"], exp: number): EnemyRecord => {
    const e = clone(fanatic) as EnemyRecord;
    delete (e as Partial<EnemyRecord>).battleScalePercent;
    return { ...e, id, name, monsterResourceId: battler, stats, collapseEffect: "pixelBreak",
      rewards: { exp, gold: 12, dropRatePercent: 0, drops: [{ itemId: "item_potion", ratePercent: 10, quantity: 1, condition: { kind: "always" } }] } } as EnemyRecord;
  };
  upsert(db.enemies, human(FS_VALEN_SOLDIER, "심문회 병사", "charset-battler-actor1-2", { maxHp: 100, maxMp: 0, attack: 40, defense: 20, mind: 10, agility: 36 }, 24));
  upsert(db.enemies, human(FS_VALEN_SPEARMAN, "심문회 창병", "charset-battler-people3-7", { maxHp: 85, maxMp: 0, attack: 43, defense: 14, mind: 10, agility: 44 }, 24));
  upsert(db.enemies, {
    ...clone(golem), id: FS_VALEN_GOLEM, name: "심문회 골렘", monsterResourceId: "generated-enemy-golem-stone", battleScalePercent: undefined,
    stats: { maxHp: 220, maxMp: 0, attack: 58, defense: 55, mind: 20, agility: 20 }, collapseEffect: "pixelBreak",
    rewards: { exp: 40, gold: 0, dropRatePercent: 0, drops: [] },
  } as unknown as EnemyRecord);
  for (const e of db.enemies) if ([FS_VALEN_SOLDIER, FS_VALEN_SPEARMAN, FS_VALEN_GOLEM].includes(e.id)) e.stateRates = { ...(e.stateRates ?? {}), [FS_PIERCED_STATE]: "E" } as EnemyRecord["stateRates"];

  const st = (target: string, operation: "add" | "remove", value: string): Command => m2("m2-100-change-enemy-state", { target, operation, value });
  const appear = (target: string): Command => m2("m2-101-enemy-encounter", { target });
  const anim = (target: string, animationId: string): Command => m2("m2-103-show-animation", { target, animationId });
  const hp = (target: string, value: number): Command => m2("m2-098-change-enemy-hp", { target, operation: "add", value });
  // 1전 — 심문회 병사 넷. 발렌은 필드에서 지켜보고, 이 전투에는 나오지 않는다.
  upsert(db.troops, {
    id: FS_VALEN_SQUAD_TROOP, name: "심문회 병사들",
    enemyIds: [FS_VALEN_SOLDIER, FS_VALEN_SOLDIER, FS_VALEN_SPEARMAN, FS_VALEN_SPEARMAN],
    members: [
      { enemyId: FS_VALEN_SOLDIER, x: 195, y: 82, hidden: false },
      { enemyId: FS_VALEN_SOLDIER, x: 195, y: 162, hidden: false },
      { enemyId: FS_VALEN_SPEARMAN, x: 68, y: 54, hidden: false },
      { enemyId: FS_VALEN_SPEARMAN, x: 68, y: 182, hidden: false },
    ],
    autoAlign: false, uncapturable: true,
    backdropLayers: [{ preset: "fog", opacity: 45 }, { preset: "embers", opacity: 40 }, { preset: "stars", opacity: 40 }],
    battleEventPages: [
      { id: "troop_fs_valen_squad_open", name: "병사들이 먼저", span: "battle", runOnce: true, conditions: [{ kind: "onRound", round: 1 }],
        commands: [text("발렌은 뒤에서 보고만 있어요.\n병사들부터 쓰러뜨려요!", IRIS)] },
    ],
  } as unknown as TroopRecord);
  // 2전 — 발렌이 직접. 85%·55% 에서 골렘을 하나씩 부르고, 30% 아래에서 기계가 된다.
  upsert(db.troops, {
    id: FS_VALEN_CRASH_TROOP, name: "심문관 발렌",
    enemyIds: [FS_VALEN_ENEMY, FS_VALEN_GOLEM, FS_VALEN_GOLEM],
    members: [
      { enemyId: FS_VALEN_ENEMY, x: 130, y: 110, hidden: false },
      { enemyId: FS_VALEN_GOLEM, x: 200, y: 55, hidden: true },
      { enemyId: FS_VALEN_GOLEM, x: 200, y: 170, hidden: true },
    ],
    autoAlign: false, uncapturable: true,
    backdropLayers: [{ preset: "fog", opacity: 45 }, { preset: "embers", opacity: 40 }, { preset: "stars", opacity: 40 }],
    battleEventPages: [
      { id: "troop_fs_valen_crash_open", name: "발렌이 직접", span: "battle", runOnce: true, conditions: [{ kind: "onRound", round: 1 }],
        commands: [setSw(SW_VALEN_P2), setSw(SW_VALEN_P3, false), anim(FS_VALEN_ENEMY, "anim_gen_power_aura"),
          text("발렌이 장검을 고쳐 쥔다."),
          text("이번엔 그 사람이 직접 와요.\n골렘을 부르기 전에 몰아붙여요!", IRIS)] },
      { id: "troop_fs_valen_crash_summon1", name: "2단계 — 골렘 하나", span: "battle", runOnce: true,
        conditions: [sw(SW_VALEN_P2), { kind: "enemyHpBelow", enemyId: FS_VALEN_ENEMY, percent: 85 }],
        commands: [text("일어나 앞을 막아라.", VALEN), appear(FS_VALEN_GOLEM)] },
      { id: "troop_fs_valen_crash_summon2", name: "2단계 — 골렘 둘", span: "battle", runOnce: true,
        conditions: [sw(SW_VALEN_P2), { kind: "enemyHpBelow", enemyId: FS_VALEN_ENEMY, percent: 55 }],
        commands: [text("하나 더.", VALEN), appear(FS_VALEN_GOLEM)] },
      { id: "troop_fs_valen_crash_phase2", name: "2단계 — 장갑을 벗는다", span: "battle", runOnce: true,
        conditions: [sw(SW_VALEN_P2), { kind: "enemyHpBelow", enemyId: FS_VALEN_ENEMY, percent: 50 }],
        commands: [text("…왼손을 써야겠군.", VALEN), st(FS_VALEN_ENEMY, "add", "state_agility_up")] },
      { id: "troop_fs_valen_crash_p3", name: "3단계 — 금단의 주술", span: "battle", runOnce: true,
        conditions: [sw(SW_VALEN_P2), { kind: "enemyHpBelow", enemyId: FS_VALEN_ENEMY, percent: 30 }],
        commands: [
          setSw(SW_VALEN_P3),
          text("…별수 없군.", VALEN),
          text("별지기들이 금한 주술이다.\n살을 내주고, 쇠를 입는다.", VALEN),
          anim(FS_VALEN_ENEMY, "anim_gen_holy_beam"),
          m2("m2-046-tint-screen", { color: "white", durationMs: 120 }), wait(260),
          st(FS_VALEN_ENEMY, "add", FS_VALEN_MACHINE_STATE),
          anim(FS_VALEN_ENEMY, "anim_gen_thunder_strike"),
          hp(FS_VALEN_ENEMY, 1000),
          m2("m2-046-tint-screen", { color: "neutral", durationMs: 700 }),
          text("살갗이 갈라지고, 그 밑으로\n톱니와 금빛 선이 보인다."),
          text("저건… 저랑 같은 몸이에요.\n칼도 주문도 튕겨 나가요!", IRIS),
        ] },
    ],
  } as unknown as TroopRecord);
}

// ════════════════════════════════════════════════════════════════════
// 2. 추락지 — 발렌 중간 보스
// ════════════════════════════════════════════════════════════════════

function crashSite(project: Project, forestId: string): void {
  const forest = M(project, forestId);
  const podId = `ev_${FS_PREFIX}_main_inspect1`;
  const pod = forest.events.find((e) => e.id === podId);
  if (!pod) throw new Error("[fallen-star act1] 떨어진 별 이벤트가 없다");
  // 합류 줄 바로 뒤(진행 스위치 다음)에 「발렌이 올라온다」 스위치를 켠다.
  let hooked = false;
  for (const p of pod.pages ?? []) eachList(p.commands as Command[], (list) => {
    if (hooked) return;
    const joined = list.findIndex((c) => bodyOf(c) === "이리스가 동료가 되었다.");
    if (joined < 0) return;
    let at = joined + 1;
    while (at < list.length && (list[at]!.kind === "setSwitch" || list[at]!.kind === "setVariable")) at += 1;
    list.splice(at, 0, setSw(SW_CRASH_ON));
    hooked = true;
  });
  if (!hooked) throw new Error("[fallen-star act1] 이리스 합류 줄을 찾지 못했다");

  const stop: Cell = { x: pod.x + 1, y: pod.y + 4 };
  const start: Cell = { x: stop.x, y: stop.y + 6 };
  const up = pathTo(project, forest, start, stop);
  const id = `ev_${FS_PREFIX}_valen_crash`;
  const at = stop;
  const puff = (dx: number, dy: number, ms: number): Command => fx("smoke", at.x + dx, at.y + dy, ms);
  const vanish: Command[] = [
    narrate("톱니가 살갗 밑으로 가라앉는다.\n사람 모습이 된 발렌이 무릎을 짚는다."),
    say(VALEN, "삼십 년 전에도 그랬다.\n다들 저만 옳다고 믿었지."),
    say(VALEN, "…네가 틀렸기를 바란다.\n정말로."),
    narrate("발렌이 장갑 낀 왼손으로 땅을 내리친다."),
    se("easyrpg-sound-fog1"),
    fx("dust", at.x, at.y, 700), puff(0, 0, 3200), puff(0, 0, 3000), puff(0, 0, 2800), puff(-1, 0, 2600), puff(1, 0, 2600), puff(0, -1, 2400),
    fx("magic", at.x, at.y, 1200),
    wait(550),
    flash("white", 120),
    look(id, { tint: "gray", opacity: 55 }),
    puff(-1, -1, 2200), puff(1, -1, 2200), puff(0, 0, 2400), puff(0, 1, 2000),
    wait(500),
    look(id, { opacity: 20 }),
    fx("dust", at.x, at.y, 700),
    wait(450),
    setSw(SW_STEP2),
    { kind: "setVariable", variableId: "var_fs_main_progress", op: "+=", value: 1 } as unknown as Command,
    look(id, { reset: true }),
    wait(1500),
    narrate("연기가 걷힌다.\n발렌은 벌써 없다."),
    se("cc0-se-orp-inventory-metal-small2"),
    narrate("발렌이 서 있던 자리에\n손바닥만 한 쇠판이 떨어져 있다."),
    item(FS_CIRCUIT_ITEM),
    narrate("「회로」를 얻었다."),
    say(IRIS, "그 사람 몸에서… 저랑 같은 소리가 났어요.\n이건 거기서 떨어진 거예요."),
    say(ELENA, "새벽샘… 선생님 일지에서 본 이름이야."),
    say(KAEL, "천문대로 가자.\n선생님은 아실 거야."),
  ];
  // 져도 이야기는 이어진다 — 숲지기 브람이 숲에서 기습해 일행을 빼낸다. 회로는 브람이 줍는다(하넬에게 가는 줄은 같다).
  const bramId = `ev_${FS_PREFIX}_bram`;
  const party = ["actor_hero", "actor_fs_elena", "actor_fs_iris"];
  const rescue: Command[] = [
    setSw(SW_VALEN_LOST),
    { kind: "recoverAll" } as unknown as Command,
    ...party.map((actorId) => ({ kind: "changeActorHp", actorId, op: "=", amount: 25, amountMode: "percent" } as unknown as Command)),
    cutBegin(),
    letterbox(),
    narrate("무릎이 꺾인다.\n쇠 손이 이리스 쪽으로 뻗어 오는데…"),
    se("cc0-se-orp-battle-swing"),
    fx("dust", at.x, at.y, 600),
    emote(id, "exclamation", 700),
    narrate("숲에서 화살 한 대가 날아와\n쇠 손등에 박힌다."),
    se("cc0-se-orp-battle-swing2"),
    route(bramId, walk(["up", "up", "up"]), true),
    say("숲지기 브람", "연기 터진다. 숨 참아라!"),
    se("easyrpg-sound-fog1"),
    puff(0, 0, 3200), puff(-1, 1, 3000), puff(1, 1, 3000), puff(0, 2, 2800), puff(-1, 3, 2600), puff(0, 4, 2600),
    wait(500),
    flash("white", 120),
    setSw(SW_SOLDIERS_GONE),
    look(id, { tint: "gray", opacity: 45 }),
    say(VALEN, "…숲지기로군.\n거둬라. 물러간다."),
    look(id, { opacity: 15 }),
    wait(500),
    setSw(SW_STEP2),
    { kind: "setVariable", variableId: "var_fs_main_progress", op: "+=", value: 1 } as unknown as Command,
    look(id, { reset: true }),
    wait(1200),
    narrate("연기가 걷힌다.\n심문회도 발렌도 없다."),
    narrate("브람이 발치에서 뭘 주워\n카엘에게 던져 준다."),
    item(FS_CIRCUIT_ITEM),
    narrate("「회로」를 얻었다."),
    say("숲지기 브람", "사람 몸에서 쇳조각이 떨어지더군.\n사십 년 숲을 지켰어도 저런 건 처음 본다."),
    say("숲지기 브람", "하넬한테 갖다줘라. 그 늙은이는 알 거다.\n…토마 빵값은 이걸로 치자."),
    say(KAEL, "고마워요, 브람 아저씨."),
    say(IRIS, "그 사람 몸에서… 저랑 같은 소리가 났어요."),
    cutLabel(),
    clearLetterbox(),
    cutEnd(),
  ];
  // 1전(병사 넷)에 지면 게임 오버 없이 한 걸음 물러난다 — 발렌에게 다시 말을 걸면 그 1전부터 다시.
  const pushedBack: Command[] = [
    { kind: "recoverAll" } as unknown as Command,
    say(ELENA, "물러서! 숨 고르고 다시 붙자."),
    say(VALEN, "…그게 다냐."),
  ];
  // 1전과 2전 사이 — 병사들이 물러나고 발렌이 직접 나선다. 엘레나가 일행을 추스른다(두 전투를 한 숨에 버티지 않게).
  const squadDown: Command[] = [
    narrate("병사들이 무기를 떨구고\n숲길 아래로 물러난다."),
    setSw(SW_SOLDIERS_GONE),
    emote(id, "ellipsis", 900),
    say(VALEN, "비켜라. 내가 나선다."),
    say(ELENA, "병사들이 물러난 틈이야.\n…숨 돌려, 지금!"),
    se("easyrpg-sound-recovery7"),
    m2("m2-224-particle-effect", { preset: "heal", target: "player", durationMs: 800, wait: false }),
    ...["actor_hero", "actor_fs_elena", "actor_fs_iris"].flatMap((actorId) => [
      { kind: "changeActorHp", actorId, op: "+=", amount: 35, amountMode: "percent" } as unknown as Command,
      { kind: "changeActorMp", actorId, op: "+=", amount: 30, amountMode: "percent" } as unknown as Command,
    ]),
  ];
  const fight = (): Command[] => [
    setSw(SW_CRASH_MET),
    fork(sw(SW_SQUAD_DOWN, false), [
      battle(FS_VALEN_SQUAD_TROOP, true),
      won([setSw(SW_SQUAD_DOWN), ...squadDown], pushedBack),
    ]),
    fork(sw(SW_SQUAD_DOWN), [
      battle(FS_VALEN_CRASH_TROOP, true),
      won([setSw(SW_SOLDIERS_GONE), ...vanish], rescue),
    ]),
  ];
  // 병사 넷 — 발렌 뒤를 따라 올라와 길을 막는다(전투의 병사 여덟 중 앞줄). 전투에 이기면 사라진다.
  const soldierWalks: Command[] = [];
  // 지그재그 한 줄(길 위 세로 줄)은 패배 뒤 병사가 「한 줄로 정렬」해 선 것으로 읽혔다(fs-act1-vqa) — 발렌을 꼭짓점으로 한 쐐기 대열.
  // 앞줄 둘은 발렌 양 어깨 한 칸 뒤, 뒷줄 둘은 한 칸 더 벌린다. 막힌 칸이면 같은 줄 안쪽으로 당긴다.
  const free = (c: Cell) => isPassable(project, forest, c.x, c.y) && !forest.events.some((e) => e.x === c.x && e.y === c.y);
  // 좌우 한 쌍씩 — 쌍의 두 칸이 모두 비어 있는 첫 후보를 쓴다(한쪽만 밀려 비뚤어진 대열이 되지 않게).
  const pair = (cands: ReadonlyArray<readonly [number, number]>): Cell[] => {
    for (const [dx, dy] of cands) {
      const l = { x: stop.x - dx, y: stop.y + dy }, r = { x: stop.x + dx, y: stop.y + dy };
      if (free(l) && free(r)) return [l, r];
    }
    const [dx, dy] = cands[0]!;
    return [{ x: stop.x - dx, y: stop.y + dy }, { x: stop.x + dx, y: stop.y + dy }];
  };
  const soldierSpots: Cell[] = [...pair([[1, 1], [1, 2]]), ...pair([[2, 2], [1, 3], [2, 3]])];
  const usedFrom = new Set<string>();
  soldierSpots.forEach((spot, i) => {
    // 숲길 아래에서 올라온다 — 출발 칸은 같은 열 여섯 칸 아래의 걸을 수 있는 칸(없으면 길 쪽으로 옮긴다). 넷이 한 칸에 겹쳐 서지 않게.
    let from: Cell = { x: spot.x, y: Math.min(forest.height - 1, spot.y + 6) };
    search: for (const dy of [6, 5, 7, 4]) for (const dx of [0, -1, 1, -2, 2, -3, 3]) {
      const c = { x: spot.x + dx, y: Math.min(forest.height - 1, spot.y + dy) };
      if (free(c) && !usedFrom.has(`${c.x},${c.y}`)) { from = c; break search; }
    }
    usedFrom.add(`${from.x},${from.y}`);
    let dirs: Dir[];
    try { dirs = pathTo(project, forest, from, spot); } catch { return; }
    const sid = `ev_${FS_PREFIX}_valen_soldier_${i + 1}`;
    const [sheet, index] = i % 2 === 0 ? KNIGHT : SOLDIER;
    addEvent(forest, sid, "심문회 병사", from, [
      page(`${sid}_hidden`, "아직 오지 않음", [], []),
      page(`${sid}_on`, "발렌을 따라 올라온다", [sw(SW_CRASH_ON), sw(SW_SOLDIERS_GONE, false), sw(SW_STEP2, false)], [],
        { graphic: chip(sheet, index, "up"), priority: "same", overlapForbidden: true, animationType: "normal" }),
    ]);
    soldierWalks.push(route(sid, [...walk(dirs), { kind: "turn", dir: "up" }], false));
  });
  const intro: Command[] = [
    cutBegin(),
    letterbox(),
    se("cc0-se-orp-inventory-metal-small2"),
    narrate("숲길 아래에서 쇠 장화 소리가 올라온다."),
    emote("player", "exclamation", 700),
    scroll("down", 4),
    ...soldierWalks,
    route(id, walk(up)),
    route(id, [{ kind: "turn", dir: "up" }]),
    narrate("발렌 뒤로 심문회 병사들이 숲길을 메운다."),
    scrollBack(),
    route("@player", [{ kind: "turnToward", target: id }]),
    say(VALEN, "쇠 긁는 소리를 따라왔더니\n아이들이 먼저 와 있군."),
    say(VALEN, "그 관에서 나온 인형을 넘겨라.\n하늘에서 온 것은 교단이 거둔다."),
    emote("player", "sweat", 700),
    say(IRIS, "인형이 아니에요. 이리스예요.\n집에 대답만 하면 떠날게요."),
    emote(id, "ellipsis", 900),
    say(VALEN, "…대답. 그 말을 믿은 마을이 있었다.\n새벽샘이라는 곳이었지."),
    say(KAEL, "못 넘겨요.\n그냥 돌아가세요."),
    say(ELENA, "카엘, 상대는 심문관이야.\n…진짜 싸우게?"),
    say(KAEL, "응."),
    say(VALEN, "좋다. 그럼 몸으로 배워라.\n하늘의 것을 감싸면 무슨 값을 치르는지."),
    se("cc0-se-orp-battle-sword-unsheathe"),
    shake(3, 500),
    narrate("발렌이 장검을 뽑는다.\n칼날에 하얀 빛이 맺힌다."),
    say(VALEN, "심문회, 앞으로.\n인형만 데려오면 된다."),
    cutLabel(),
    clearLetterbox(),
    cutEnd(),
    ...fight(),
  ];
  const retry: Command[] = [
    say(VALEN, "숨은 골랐나.\n그 인형만 두고 가면 쫓지 않는다."),
    say(KAEL, "안 둬요."),
    ...fight(),
  ];
  addEvent(forest, id, VALEN, start, [
    page(`${id}_hidden`, "아직 오지 않음", [], []),
    page(`${id}_intro`, "추락지에 올라온다", [sw(SW_CRASH_ON), sw(SW_CRASH_MET, false), sw(SW_STEP2, false)], intro,
      { graphic: valenChip("up"), trigger: { kind: "auto" }, priority: "same", overlapForbidden: true, animationType: "normal" }),
    page(`${id}_retry`, "다시 붙는다", [sw(SW_CRASH_ON), sw(SW_CRASH_MET), sw(SW_STEP2, false)], retry,
      { graphic: valenChip("up"), priority: "same", overlapForbidden: true }),
    page(`${id}_gone`, "물러남", [sw(SW_STEP2)], []),
  ]);
  // 재도전 페이지는 멈춘 자리(stop)에 있어야 한다 — 인트로가 걸어 올린 뒤 그 자리에 남는다. 처음 위치는 start.
}

// ════════════════════════════════════════════════════════════════════
// 3. 옛 별지기의 방 — 발렌 결전 걷기, 렌즈가 별 봉인을 연다
// ════════════════════════════════════════════════════════════════════

const SEAL: Cell = { x: 26, y: 7 };
const SEAL_TILES = { closed: [7482, 7483, 7484, 7485], open: [7486, 7487, 7488, 7489] };
const SEAL_CELLS = [{ x: 0, y: 0 }, { x: 1, y: 0 }, { x: 0, y: 1 }, { x: 1, y: 1 }];

function vaultSeal(project: Project, vaultId: string): void {
  const vault = M(project, vaultId);
  vault.events = vault.events.filter((e) => e.id !== `ev_${FS_PREFIX}_main_kill2` && !e.id.startsWith(`ev_${FS_PREFIX}_valen_cue`));
  const openSeal = swapTiles(vault, SEAL_CELLS.map((d, i) => ({ x: SEAL.x + d.x, y: SEAL.y + d.y, from: SEAL_TILES.closed[i]!, to: SEAL_TILES.open[i]! })));
  const lensId = `ev_${FS_PREFIX}_vault_lens`;
  addEvent(vault, lensId, "별지기의 렌즈", { x: 16, y: 6 }, [
    page(`${lensId}_p0`, "렌즈", [], [narrate("커다란 렌즈가 바닥 쪽으로 기울어 있다.\n먼지 낀 유리 속에 빛이 희미하게 고였다.")]),
    page(`${lensId}_p1`, "렌즈 — 이리스", [sw(SW_IRIS_JOINED)], [
      fork(sw(SW_SEAL_OPEN, false), [
        cutBegin(),
        say(IRIS, "이 렌즈… 아직 살아 있어요.\n하늘 말고 아래를 보고 있어요."),
        say(ELENA, "아래? 여기가 제일 깊은 방인데."),
        say(IRIS, "신호가 아래에서 와요.\n아주 깊은 데서, 아주 작게."),
        se("easyrpg-sound-chime2"),
        fx("sparkle", 15, 5, 1600),
        flash("white", 400),
        narrate("렌즈가 방 안 빛을 모아\n동쪽 바닥 별 봉인에 내리꽂는다."),
        fx("magic", SEAL.x, SEAL.y, 1600), fx("sparkle", SEAL.x + 1, SEAL.y + 1, 1600),
        shake(2, 700),
        se("cc0-se-ors-stones-02"),
        ...openSeal,
        setSw(SW_SEAL_OPEN),
        wait(500),
        narrate("돌뚜껑이 갈라지고 밑으로 돌계단이 보인다."),
        say(KAEL, "천문대 밑에 이런 게 더 있었어?"),
        say(ELENA, "선생님도 이 아래 얘긴 한 번도 안 하셨어."),
        cutLabel(),
        cutEnd(),
      ], [narrate("렌즈 빛이 동쪽 별 봉인을 비춘다.")]),
    ]),
  ]);
  const toB3 = transfer(FS_B3_ID, B3.arrive, "down");
  SEAL_CELLS.forEach((d, i) => {
    const sid = `ev_${FS_PREFIX}_vault_seal_${i}`;
    addEvent(vault, sid, "별 봉인", { x: SEAL.x + d.x, y: SEAL.y + d.y }, [
      page(`${sid}_closed`, "닫힌 봉인", [], [narrate("별 무늬 돌뚜껑이 바닥에 박혀 있다.\n홈마다 빛이 닿아야 열리나 보다.")], { priority: "below" }),
      page(`${sid}_open`, "열린 봉인", [sw(SW_SEAL_OPEN)], [toB3], { priority: "below", trigger: { kind: "playerTouch" } }),
    ]);
  });
}

// ── 지하 2층 · 옛 별지기의 방 — 곁방 셋의 무리를 바꾸고, 가짜 포로 매복을 둔다 ───────────────
function vaultB2(project: Project, vault: GameMap): void {
  const T = FS_VAULT_TROOPS;
  const plan: Record<string, { troop: string; chip: [string, number]; shout: [string, string] }> = {
    [`ev_${FS_PREFIX}_vault_foe1`]: { troop: T.b2Kitchen, chip: FS_INQ_CHIPS[FS_INQ.flagellant]!, shout: ["채찍 고행자", "피가 흐를수록 신께 가까워진다.\n너희 피도 보태라!"] },
    [`ev_${FS_PREFIX}_vault_foe2`]: { troop: T.b2Crypt, chip: FS_INQ_CHIPS[FS_INQ.shield]!, shout: ["심문회 방패병", "설교 중이시다.\n이 방패 뒤로는 한 발짝도 못 온다."] },
    [`ev_${FS_PREFIX}_vault_foe3`]: { troop: T.b2Library, chip: FS_INQ_CHIPS[FS_INQ.crossbow]!, shout: ["심문회 궁수", "책장 사이로 다 보인다.\n움직이면 쏜다."] },
  };
  let changed = 0;
  for (const event of vault.events) {
    const spec = plan[event.id];
    if (!spec) continue;
    event.name = spec.shout[0];
    for (const p of event.pages ?? []) {
      if (p.graphic?.sprite) {
        const direction = (p.graphic.direction ?? "down") as Dir;
        p.graphic = { ...p.graphic, ...chip(spec.chip[0], spec.chip[1], direction) } as EventPage["graphic"];
      }
      eachList(p.commands as Command[], (list) => {
        for (const c of list) {
          const r = c as unknown as Rec;
          if (r.kind === "battleProcessing") { r.troopId = spec.troop; changed += 1; }
          if (r.kind === "text" && r.speaker) { r.speaker = spec.shout[0]; r.body = spec.shout[1]; }
        }
      });
    }
  }
  if (changed < 3) throw new Error(`[fallen-star act1] 지하 2층 곁방 셋 중 ${changed}곳만 바꿨다`);

  // 매복 ③ 가짜 포로 — 남서쪽 작은 서재 구석에 사슬에 묶인 사람이 있다. 풀어 주든 두든, 그는 교단의 첩자다.
  ensureSwitch(project, SW_PRISONER_ON, `${vault.name}: 가짜 포로 정체`);
  ensureSwitch(project, SW_PRISONER_DONE, `${vault.name}: 가짜 포로 이김`);
  const PRISONER = "포로";
  const spyChip = FS_INQ_CHIPS[FS_INQ.spy]!;
  const pid = `ev_${FS_PREFIX}_b2_prisoner`;
  const foes: AmbushFoe[] = [
    { name: "채찍 고행자", chip: FS_INQ_CHIPS[FS_INQ.flagellant]!, from: { x: 5, y: 24 }, to: { x: 6, y: 23 } },
    { name: "교단 광신도", chip: FS_INQ_CHIPS["enemy_fs_fanatic"]!, from: { x: 14, y: 23 }, to: { x: 10, y: 23 } },
  ];
  const ids = ambushFoes(vault, "b2_prisoner", SW_PRISONER_ON, SW_PRISONER_DONE, foes);
  const stage: AmbushStage = {
    cue: [], bark: [PRISONER, "별지기 쥐새끼들은 마음이 물러서 다루기 편하군.\n형제들, 문을 막아라!"], troopId: FS_VAULT_TROOPS.b2Prisoner,
    after: [say(IRIS, "그 사람… 처음부터 사슬이 헐거웠어요."), say(KAEL, "다음엔 사슬부터 볼게.")],
  };
  const turn: Command[] = [
    cutBegin(),
    emote(pid, "ellipsis", 900),
    se("cc0-se-ors-chain-02"),
    narrate("사슬이 저절로 스르륵 풀려 바닥에 떨어진다."),
    look(pid, { tint: "red", opacity: 100 }),
    se("cc0-se-orp-battle-sword-unsheathe"),
    shake(3, 450),
    emote("player", "exclamation", 700),
    setSw(SW_PRISONER_ON),
    ...foeEntrances(project, vault, ids, foes),
    say(stage.bark[0], stage.bark[1]),
    look(pid, { reset: true }),
    cutLabel(),
    cutEnd(),
    textBox("bottom"),
  ];
  const prisonerGfx = { graphic: chip(spyChip[0], spyChip[1], "right"), overlapForbidden: true, animationType: "fixedGraphic" };
  addEvent(vault, pid, PRISONER, { x: 7, y: 22 }, [
    page(`${pid}_p0`, "사슬에 묶인 포로", [sw(SW_PRISONER_DONE, false)], [
      textBox("top"), // 포로는 맵 남쪽 끝 — 아래 대화창이 포로와 문간을 가린다(QA 영상 실측)
      say(PRISONER, "…거기 누구요? 별지기 사람이오?\n교단 놈들이 날 여기 묶어 두고 갔소."),
      say(PRISONER, "사슬만 좀 풀어 주시오.\n물 한 모금 못 마셨소."),
      { kind: "choices", prompt: "사슬을 풀어 줄까?", cancelBehavior: "branch", options: [
        { text: "사슬을 풀어 준다", branch: [narrate("카엘이 녹슨 사슬에 손을 뻗는다."), say(PRISONER, "…고맙군.")] },
        { text: "그냥 둔다", branch: [say(ELENA, "카엘, 저 사람 손목. 사슬이 안 조여 있어."), say(PRISONER, "…눈치 하나는 빠르군.")] },
      ], cancelBranch: [say(PRISONER, "…가지 마시오.")] } as unknown as Command,
      ...turn,
    ], prisonerGfx),
    // 싸움은 정체가 드러난 뒤의 자동 페이지에서 — 대화 페이지에 전투 명령이 있으면 다가가자마자 「Z 전투」 안내가 떠 함정이 들킨다.
    page(`${pid}_fight`, "정체를 드러냄", [sw(SW_PRISONER_ON), sw(SW_PRISONER_DONE, false)], ambushFight(SW_PRISONER_ON, SW_PRISONER_DONE, stage),
      { ...prisonerGfx, trigger: { kind: "auto" } }),
    page(`${pid}_gone`, "사라짐", [sw(SW_PRISONER_DONE)], []),
  ]);
}

// ════════════════════════════════════════════════════════════════════
// 4. 지하 3층 · 가라앉은 회랑
// ════════════════════════════════════════════════════════════════════

function makeMap(project: Project, exec: Exec, id: string, name: string, like: GameMap, bgmId: string): GameMap {
  exec(project, "create_map", { id, name, width: 20, height: 15, tilesetId: like.tilesetId });
  const map = M(project, id);
  const rec = map as unknown as Rec;
  const src = like as unknown as Rec;
  for (const key of ["mapRole", "climate"]) if (src[key] !== undefined) rec[key] = JSON.parse(JSON.stringify(src[key]));
  rec.bgm = { mode: "custom", resourceId: bgmId };
  return map;
}

function stairsTo(map: GameMap, cells: Cell[], key: string, name: string, dest: Command): void {
  cells.forEach((c, i) => {
    const id = `ev_${FS_PREFIX}_${key}_${i}`;
    addEvent(map, id, name, c, [page(`${id}_p`, name, [], [dest], { priority: "below", trigger: { kind: "playerTouch" } })]);
  });
}

function leverEvent(map: GameMap, key: string, name: string, lever: Cell, pages: EventPage[]): void {
  // 레버 그림은 벽면 두 줄(lever.y, lever.y+1) — 이벤트는 아랫줄, 플레이어는 그 아래 바닥에서 위를 보고 당긴다.
  addEvent(map, `ev_${FS_PREFIX}_${key}`, name, { x: lever.x, y: lever.y + 1 }, pages);
}
function pullLever(map: GameMap, lever: Cell): Command[] {
  return [
    se("cc0-se-osx-switch-02"),
    ...swapTiles(map, [{ x: lever.x, y: lever.y, from: 6542, to: 6544 }, { x: lever.x, y: lever.y + 1, from: 6543, to: 6545 }]),
    wait(300),
  ];
}
function openGate(map: GameMap, cells: Cell[]): Command[] {
  return [
    se("cc0-se-osx-machine-01"),
    shake(1, 400),
    // 열린 문 아래 칸(6424)은 칩셋 통행이 막혀 있다 — 들어 올린 문짝(6423)만 남기고 발밑은 비운다(-1).
    ...swapTiles(map, cells.flatMap((c) => [{ x: c.x, y: c.y - 1, from: 6421, to: 6423 }, { x: c.x, y: c.y, from: 6422, to: -1 }])),
    se("cc0-se-osx-metal-04"),
  ];
}

function chest(map: GameMap, key: string, at: Cell, gains: Array<[string, number, string]>): void {
  const id = `ev_${FS_PREFIX}_${key}`;
  const g = { sprite: { type: "bundled", id: "tex_easyrpg_charset_object1" }, direction: "down", pattern: 82 };
  addEvent(map, id, "보물상자", at, [
    page(`${id}_closed`, "던전 상자(닫힘)", [{ kind: "selfSwitch", key: "A", value: false } as unknown as Condition], [
      { kind: "playAudio", resourceId: "cc0-se-osx-wooded-box-open", loop: false } as unknown as Command,
      { kind: "setEventGraphicPattern", eventId: id, pattern: 70 } as unknown as Command, wait(120),
      { kind: "setEventGraphicPattern", eventId: id, pattern: 58 } as unknown as Command, wait(260),
      { kind: "playAudio", resourceId: "cc0-se-osx-bell-01", loop: false } as unknown as Command,
      ...gains.map(([itemId, n]) => item(itemId, n)),
      narrate(`상자를 열었다.\n${gains.map(([, n, label]) => `「${label}」 ${n}개`).join(", ")}를 얻었다.`, { context: "system" }),
      { kind: "setSelfSwitch", key: "A", value: true } as unknown as Command,
    ], { graphic: g, overlapForbidden: true, animationType: "fixedGraphic" }),
    page(`${id}_opened`, "던전 상자(열림)", [{ kind: "selfSwitch", key: "A", value: true } as unknown as Condition],
      [narrate("상자는 비어 있다.", { context: "system" })], { graphic: { ...g, direction: "up", pattern: 58 }, overlapForbidden: true, animationType: "fixedGraphic" }),
  ]);
}

function foe(project: Project, map: GameMap, template: GameEvent, key: string, at: Cell, troopId: string, chipOf: [string, number], shout: [string, string]): void {
  const id = `ev_${FS_PREFIX}_${key}`;
  let json = JSON.stringify(template).split(template.id).join(id);
  const event = JSON.parse(json) as GameEvent & Rec;
  event.x = at.x; event.y = at.y;
  event.name = shout[0];
  ensureSwitch(project, `sw_${id}_clear`, `${map.name}: ${shout[0]} 쓰러짐`);
  // 순찰: 좌우 두 칸이 막혔으면 위아래, 그것도 막혔으면 제자리.
  const free = (dx: number, dy: number) => isPassable(project, map, at.x + dx, at.y + dy) && isPassable(project, map, at.x + 2 * dx, at.y + 2 * dy);
  const axis: [Dir, Dir] | null = free(1, 0) ? ["right", "left"] : free(-1, 0) ? ["left", "right"] : free(0, 1) ? ["down", "up"] : free(0, -1) ? ["up", "down"] : null;
  for (const p of event.pages ?? []) {
    const rec = p as unknown as Rec;
    if (p.graphic?.sprite) {
      const direction = (p.graphic.direction ?? "down") as Dir;
      p.graphic = { ...p.graphic, ...chip(chipOf[0], chipOf[1], direction) } as EventPage["graphic"];
    }
    const mv = rec.movement as Rec | undefined;
    if (mv?.type === "chase" && mv.route) {
      const moves = axis
        ? [axis[0], "w", "w", axis[0], "w", "w", axis[1], "w", "w", axis[1], "w", "w"].map((d) => (d === "w" ? { kind: "wait" } : { kind: "move", dir: d }))
        : [{ kind: "wait" }, { kind: "turnRandom" }, { kind: "wait" }];
      (mv.route as Rec).moves = moves;
    }
    eachList(p.commands as Command[], (list) => {
      for (const c of list) {
        const r = c as unknown as Rec;
        if (r.kind === "battleProcessing") r.troopId = troopId;
        if (r.kind === "text" && r.speaker) { r.speaker = shout[0]; r.body = shout[1]; }
      }
    });
  }
  map.events = map.events.filter((e) => e.id !== id);
  map.events.push(event);
}

/** 두 층의 맵·방·빛을 먼저 짓는다 — 층 사이 이동 이벤트가 목적지 맵을 요구하므로 이벤트보다 앞. */
function shells(project: Project, exec: Exec, vault: GameMap): void {
  makeMap(project, exec, FS_B3_ID, FS_B3_NAME, vault, "cc0-bgm-rtp-dng-001");
  build(project, exec, FS_B3_ID, B3_ROOM);
  lightRoom(project, exec, FS_B3_ID, B3_ROOM, 0.6, "#121a36", [
    { x: 21, y: 4, radius: 3, color: "#a8d8f0", intensity: 0.6 },
    { x: 21, y: 29, radius: 2.6, color: "#88b3ca", intensity: 0.6 },
  ]);
  makeMap(project, exec, FS_B4_ID, FS_B4_NAME, vault, "cc0-bgm-rtp-mys-001");
  build(project, exec, FS_B4_ID, B4_ROOM);
  lightRoom(project, exec, FS_B4_ID, B4_ROOM, 0.55, "#10182e", [
    { x: 14, y: 3, radius: 2.6, color: "#7cf0b0", intensity: 0.8 },
    { x: 11, y: 3, radius: 1.6, color: "#a8d8f0", intensity: 0.7 },
    // 비대칭 홀(vaultLabyrinthRooms B4_HALL) — 동쪽 수정은 걷었다. 서쪽·동쪽 용암 화로와 동쪽 보물 굴에 작은 빛.
    { x: 8, y: 7, radius: 1.8, color: "#ffb060", intensity: 0.6 },
    { x: 21, y: 7, radius: 1.8, color: "#ffb060", intensity: 0.6 },
    { x: 25, y: 11, radius: 2.2, color: "#ffd27a", intensity: 0.5 },
    { x: 15, y: 11, radius: 4.5, color: "#9cc8ff", intensity: 0.5 },
    { x: 10, y: 27, radius: 2.4, color: "#88c8ff", intensity: 0.9 },
    { x: 18, y: 27, radius: 2.4, color: "#88f0e0", intensity: 0.8 },
  ]);
}

function floorB3(project: Project, vault: GameMap): GameMap {
  const map = M(project, FS_B3_ID);
  stairsTo(map, B3.stairsUp, "b3_up", "올라가는 돌계단", transfer(vault.id, { x: SEAL.x, y: SEAL.y + 2 }, "down"));
  const downCells: Cell[] = [];
  for (let dx = 0; dx < 3; dx += 1) for (let dy = 0; dy < 2; dy += 1) downCells.push({ x: B3.stairsDown.x + dx, y: B3.stairsDown.y + dy });
  stairsTo(map, downCells, "b3_down", "내려가는 계단통", transfer(FS_B4_ID, B4.arrive, "up"));

  // 첫걸음 — 층의 이름과 목표 한 줄(한 번만).
  const arriveId = `ev_${FS_PREFIX}_b3_arrive`;
  addEvent(map, arriveId, "회랑 입구", { x: 0, y: 0 }, [
    page(`${arriveId}_p`, "첫걸음", [{ kind: "selfSwitch", key: "A", value: false } as unknown as Condition], [
      narrate("물에 잠겼다 마른 돌 냄새가 난다.\n별지기의 방 밑에 층이 하나 더 있다."),
      say(IRIS, "신호는 더 아래에서 와요.\n이 층을 지나야 해요."),
      say(ELENA, "벽마다 교단 인장이야.\n교단이 우리보다 먼저 내려왔었네."),
      { kind: "setSelfSwitch", key: "A", value: true } as unknown as Command,
    ], { trigger: { kind: "auto" } }),
    page(`${arriveId}_done`, "지남", [{ kind: "selfSwitch", key: "A", value: true } as unknown as Condition], []),
  ]);

  // 읽을거리.
  const read = (key: string, name: string, at: Cell, lines: Command[]) => addEvent(map, `ev_${FS_PREFIX}_lore_${key}`, name, at, [page(`ev_${FS_PREFIX}_lore_${key}_p`, name, [], lines)]);
  read("b3_hall", "층 안내 석판", B3.hallTablet, [
    sign("석판", "가라앉은 회랑.\n아래로 가는 길은 「달의 문」 하나뿐이다."),
    sign("석판", "달의 문은 동쪽 손잡이 방에서 연다.\n동쪽 길은 서쪽 달의 방이 연다."),
  ]);
  read("b3_levers", "손잡이 방 석판", B3.leverTablet, [
    sign("석판", "해가 누운 뒤에야\n달이 길을 연다."),
    sign("석판", "순서를 어긴 손에는 종이 운다."),
  ]);
  read("b3_orders", "심문회 명령서", B3.ordersNE, [
    sign("명령서", "심문회 지하반에 명한다.\n심문관께서 돌아오시기 전에\n「문지기의 방」을 반드시 열 것."),
    sign("명령서", "달의 문 손잡이는 해 먼저, 달 나중이다.\n거꾸로 당기면 경종이 운다. 또 틀리지 마라."),
    sign("명령서", "최하층 짐승에게는 다가가지 말 것.\n성광 주문이 안 먹혀 벌써 셋을 잃었다."),
  ]);
  read("b3_diary", "찢긴 수첩", B3.diarySW, [
    sign("수첩", "아래층 비늘 짐승에게는\n기도도, 불도, 성광도 모두 미끄러진다."),
    sign("수첩", "마르코는 비늘 어딘가에 틈이 있다고 했다.\n그 틈을 본 뒤로는 설교자님 성광이 먹혀들었다."),
    sign("수첩", "틈을 어떻게 냈는지는 끝내 적지 못했다.\n마르코는 돌아오지 못했다."),
    // VQA 2026-10-31: 용의 약점을 수첩·엘레나·다친 광신도·카엘·후퇴 대사가 다섯 번 풀어 줬다.
    // 2026-11-10(fs-boss-hide, 오너 「예고는 해야 맞지만, 약점을 보여줄 필요는 없음」): 「틈이 있다·틈이 열리면 마력이 든다」는
    //   남기고, 무엇으로 틈을 내는지(창·찌르기)와 몇 배인지는 말하지 않는다. 틈을 내는 수단은 싸우며 찾는다.
    say(IRIS, "틈이라… 어디를 어떻게 쳤을까요."),
  ]);

  // 쇠살문과 레버.
  leverEvent(map, "b3_lever_west", "녹슨 손잡이", B3.westLever, [
    page(`ev_${FS_PREFIX}_b3_lever_west_p0`, "손잡이", [], [
      narrate("벽에 녹슨 쇠 손잡이가 박혀 있다.\n윗면에 초승달이 새겨져 있다."),
      ...pullLever(map, B3.westLever),
      setSw(SW_WEST_LEVER),
      narrate("철컥. 멀리 동쪽에서\n쇠살문 올라가는 소리가 난다."),
      ...openGate(map, B3.eastGate),
      say(KAEL, "동쪽 길이 열렸어."),
    ]),
    page(`ev_${FS_PREFIX}_b3_lever_west_p1`, "당긴 손잡이", [sw(SW_WEST_LEVER)], [narrate("손잡이는 이미 내려가 있다.")]),
  ]);
  leverEvent(map, "b3_lever_sun", "해 손잡이", B3.sunLever, [
    page(`ev_${FS_PREFIX}_b3_lever_sun_p0`, "해 손잡이", [], [
      narrate("해 문양이 새겨진 손잡이다."),
      ...pullLever(map, B3.sunLever),
      setSw(SW_SUN_LEVER),
      narrate("깊은 곳에서 톱니 하나가 맞물린다."),
    ]),
    page(`ev_${FS_PREFIX}_b3_lever_sun_p1`, "당긴 해 손잡이", [sw(SW_SUN_LEVER)], [narrate("해 손잡이는 이미 누워 있다.")]),
  ]);
  const ambushTemplate = vault.events.find((e) => e.id === `ev_${FS_PREFIX}_vault_foe1`);
  // 경종 증원 — 순서를 어기면 종이 울리고, 동쪽 홀 쪽 통로로 사냥개지기와 사슬 참회자가 뛰어든다(한 번만).
  const alarmRush = rushIn(project, map, "b3_alarm", SW_ALARM_RUSH, SW_ALARM_DONE, [
    { name: "사냥개지기", chip: FS_INQ_CHIPS[FS_INQ.handler]!, from: { x: 39, y: 23 }, to: { x: 40, y: 27 } },
    { name: "사슬 참회자", chip: FS_INQ_CHIPS[FS_INQ.penitent]!, from: { x: 40, y: 23 }, to: { x: 39, y: 28 } },
  ], {
    cue: [se("cc0-se-orp-npc-misc-wolfman"), narrate("동쪽 통로에서 개 짖는 소리와\n쇠사슬 끌리는 소리가 몰려온다.")],
    bark: ["사냥개지기", "경종이다! 순서도 모르는 쥐새끼들,\n물어뜯어 줘라!"],
    troopId: FS_VAULT_TROOPS.b3Alarm,
    after: [narrate("사슬 참회자가 무릎을 꿇고 웃음을 멈춘다.\n종소리가 잦아든다.")],
  });
  leverEvent(map, "b3_lever_moon", "달 손잡이", B3.moonLever, [
    page(`ev_${FS_PREFIX}_b3_lever_moon_p0`, "달 손잡이", [], [
      narrate("초승달 문양이 새겨진 손잡이다."),
      fork(sw(SW_SUN_LEVER), [
        ...pullLever(map, B3.moonLever),
        setSw(SW_MOON_LEVER),
        narrate("해 다음에 달. 톱니 둘이 맞물린다.\n남쪽 깊은 곳에서 무거운 문이 올라간다."),
        cutBegin(),
        scroll("left", 14, 900),
        ...openGate(map, B3.moonGate),
        wait(600),
        scrollBack(),
        cutLabel(),
        cutEnd(),
        say(ELENA, "달의 문이야. 회랑 남쪽!"),
      ], [
        se("cc0-se-osx-switch-01"),
        narrate("손잡이가 헛돌더니\n천장 어딘가에서 종이 요란하게 울린다."),
        fork(sw(SW_ALARM, false), [
          se("cc0-se-osx-bell-02"),
          shake(2, 600),
          setSw(SW_ALARM),
          ...alarmRush,
          narrate("철컥. 손잡이가 제자리로 돌아간다."),
        ], [narrate("철컥. 손잡이가 제자리로 돌아간다.")]),
      ]),
    ]),
    page(`ev_${FS_PREFIX}_b3_lever_moon_p1`, "당긴 달 손잡이", [sw(SW_MOON_LEVER)], [narrate("달 손잡이는 이미 누워 있다.")]),
  ]);

  // 막다른 길의 보상.
  chest(map, "b3_chest_sw", B3.chestSW, [["item_elixir", 1, "영약"], ["item_phoenix_down", 1, "불사조 깃"]]);
  chest(map, "b3_chest_ne", B3.chestNE, [["item_ether", 2, "마력약"], ["item_hi_potion", 2, "상급 회복약"]]);

  // 광신도 넷 — 지하 2층 견본(추격·도망·쓰러진 자리 페이지)을 그대로 복제.
  if (!ambushTemplate) throw new Error("[fallen-star act1] 광신도 견본(ev_fs_vault_foe1)이 없다");
  // 층마다 다른 무리(fallen/vaultCombat.ts) — 필드에 선 사람이 그 무리의 앞장이다.
  const T = FS_VAULT_TROOPS;
  foe(project, map, ambushTemplate, "b3_foe_gallery", B3.foes.gallery!, T.b3Gallery, FS_INQ_CHIPS[FS_INQ.shield]!, ["심문회 방패병", "방패 줄 앞이다.\n별지기 쥐새끼들은 여기서 멈춘다."]);
  foe(project, map, ambushTemplate, "b3_foe_west", B3.foes.west!, T.b3West, FS_INQ_CHIPS[FS_INQ.priest]!, ["심문 사제", "기도 중이다.\n달의 방에 들어온 죄부터 씻어 주마."]);
  foe(project, map, ambushTemplate, "b3_foe_east", B3.foes.east!, T.b3East, FS_INQ_CHIPS[FS_INQ.handler]!, ["사냥개지기", "냄새가 나더라니.\n얘들아, 저녁거리다."]);
  foe(project, map, ambushTemplate, "b3_foe_levers", B3.foes.levers!, T.b3Levers, FS_INQ_CHIPS[FS_INQ.penitent]!, ["사슬 참회자", "…아프다. 좋다.\n너희도 같이 참회하자."]);

  // 매복 ① 순찰대 — 서쪽 손잡이로 동쪽 쇠살문이 열린 뒤 그 문 앞에 서면, 문 너머 초소에서 순찰대가 문을 박차고 나온다.
  ambush(project, map, {
    key: "b3_patrol", on: SW_PATROL_ON, done: SW_PATROL_DONE, requires: [sw(SW_WEST_LEVER)],
    triggers: [{ x: 32, y: 17 }, { x: 32, y: 18 }, { x: 33, y: 17 }, { x: 33, y: 18 }],
    foes: [
      { name: "채찍 고행자", chip: FS_INQ_CHIPS[FS_INQ.flagellant]!, from: { x: 38, y: 17 }, to: { x: 34, y: 17 }, steps: ["left", "left", "left", "left"] },
      { name: "심문회 방패병", chip: FS_INQ_CHIPS[FS_INQ.shield]!, from: { x: 38, y: 18 }, to: { x: 34, y: 18 }, steps: ["left", "left", "left", "left"] },
      { name: "심문회 궁수", chip: FS_INQ_CHIPS[FS_INQ.crossbow]!, from: { x: 40, y: 18 }, to: { x: 36, y: 18 }, steps: ["left", "left", "left", "left"] },
    ],
    cue: [se("cc0-se-osx-door-01"), shake(3, 450), narrate("쾅! 쇠살문 너머에서 군홧발이 몰려온다.")],
    bark: ["심문회 방패병", "문을 연 놈들이 여기 있다!\n방패 세워, 한 놈도 못 지나간다!"],
    troopId: FS_VAULT_TROOPS.b3Patrol,
    after: [say(KAEL, "…순찰이 돌고 있었네.\n문 여는 소리를 들었나 봐."), say(IRIS, "초소 홀에 더 있어요.\n발소리가 아직 들려요.")],
  });
  // 매복 ② 난간 위 — 달의 문을 지나 계단통 방에 들어서면, 문지기 석상 뒤 난간에서 고행자들이 뛰어내린다.
  ambush(project, map, {
    key: "b3_ledge", on: SW_LEDGE_ON, done: SW_LEDGE_DONE, requires: [sw(SW_MOON_LEVER)],
    triggers: [{ x: 21, y: 25 }, { x: 22, y: 25 }, { x: 21, y: 26 }, { x: 22, y: 26 }],
    foes: [
      { name: "채찍 고행자", chip: FS_INQ_CHIPS[FS_INQ.flagellant]!, from: { x: 19, y: 27 }, to: { x: 19, y: 27 }, drop: true },
      { name: "채찍 고행자", chip: FS_INQ_CHIPS[FS_INQ.flagellant]!, from: { x: 24, y: 26 }, to: { x: 24, y: 26 }, drop: true },
      { name: "심문 사제", chip: FS_INQ_CHIPS[FS_INQ.priest]!, from: { x: 25, y: 29 }, to: { x: 23, y: 28 } },
    ],
    cue: [se("cc0-se-ors-stones-02"), fx("dust", 19, 25, 900), fx("dust", 24, 25, 900), narrate("머리 위에서 돌가루가 후드득 떨어진다.")],
    bark: ["심문 사제", "달의 문을 연 자는 아래로 못 간다.\n형제들, 내려와 정화하라!"],
    troopId: FS_VAULT_TROOPS.b3Ledge,
    after: [say(ELENA, "위에서 내내 보고 있었네.\n…계단 밑은 좀 조용했으면.")],
  });
  return map;
}

/** 대화창 위치 — 장면이 화면 아래쪽에서 벌어질 때 위로 올리고, 끝나면 되돌린다. */
function textBox(position: "top" | "bottom"): Command {
  return { kind: "displayTextSettings", format: "normal", position, preventObscuringPlayer: false, allowEventMovementDuringWait: false } as unknown as Command;
}

// ── 매복·증원 장면 ─────────────────────────────────────────────────────
/** steps: 굽는 때는 닫혀 있다가 장면 중에 열리는 문(쇠살문)을 지나는 걸음 — 길 찾기 대신 그대로 걷는다. */
type AmbushFoe = { name: string; chip: [string, number]; from: Cell; to: Cell; drop?: boolean; steps?: Dir[] };
type AmbushStage = { cue: Command[]; bark: [string, string]; troopId: string; after: Command[] };

/** 매복 인물(보이지 않다가 on 스위치에 나타나고, done 이면 사라진다). */
function ambushFoes(map: GameMap, key: string, on: string, done: string, foes: AmbushFoe[]): string[] {
  return foes.map((f, i) => {
    const id = `ev_${FS_PREFIX}_${key}_foe${i + 1}`;
    addEvent(map, id, f.name, f.from, [
      page(`${id}_hidden`, "숨어 있음", [], [], { priority: "below" }),
      page(`${id}_on`, "덮친다", [sw(on), sw(done, false)], [], { graphic: chip(f.chip[0], f.chip[1], "down"), priority: "same", overlapForbidden: true, animationType: "normal" }),
    ]);
    return id;
  });
}
/** 나타난 인물이 제 자리로 — 걸어 들어오거나(문·통로) 위에서 떨어진다(난간). */
function foeEntrances(project: Project, map: GameMap, ids: string[], foes: AmbushFoe[]): Command[] {
  return foes.map((f, i) => {
    const id = ids[i]!;
    if (f.drop) return route(id, [{ kind: "dropIn", heightPx: 64, durationMs: 420, se: "cc0-se-osx-hit-03", impact: true }, { kind: "turnTowardPlayer" }], i === foes.length - 1);
    let dirs: Dir[] = f.steps ?? [];
    if (!f.steps) try { dirs = pathTo(project, map, f.from, f.to); } catch { dirs = []; }
    return route(id, [...walk(dirs), { kind: "turnTowardPlayer" }], i === foes.length - 1);
  });
}
/** 싸움과 뒤처리 — 이기면 done, 지면 몸을 빼 물러서고(게임 오버 없음) 다시 그 자리에 서면 또 덮친다. */
function ambushFight(on: string, done: string, stage: AmbushStage): Command[] {
  return [
    battle(stage.troopId, true),
    won([setSw(done), ...stage.after], [
      { kind: "recoverAll" } as unknown as Command,
      ...["actor_hero", "actor_fs_elena", "actor_fs_iris"].map((actorId) => ({ kind: "changeActorHp", actorId, op: "=", amount: 30, amountMode: "percent" } as unknown as Command)),
      narrate("간신히 몸을 빼 어둠 속으로 물러선다.\n저들도 쫓아오지는 않는다."),
      setSw(on, false),
    ]),
  ];
}

/** 밟으면 터지는 매복 — 소리·흔들림 → 「!」 → 적이 나타나 막아선다 → 한 줄 → 전투 → 뒤처리. 한 번만(이길 때까지). */
function ambush(project: Project, map: GameMap, spec: AmbushStage & { key: string; on: string; done: string; requires: Condition[]; triggers: Cell[]; foes: AmbushFoe[] }): void {
  ensureSwitch(project, spec.on, `${map.name}: 매복 ${spec.key} 나타남`);
  ensureSwitch(project, spec.done, `${map.name}: 매복 ${spec.key} 이김`);
  const ids = ambushFoes(map, spec.key, spec.on, spec.done, spec.foes);
  const run: Command[] = [
    cutBegin(),
    ...spec.cue,
    emote("player", "exclamation", 700),
    setSw(spec.on),
    ...foeEntrances(project, map, ids, spec.foes),
    say(spec.bark[0], spec.bark[1]),
    cutLabel(),
    cutEnd(),
    ...ambushFight(spec.on, spec.done, spec),
  ];
  spec.triggers.forEach((c, i) => {
    const tid = `ev_${FS_PREFIX}_${spec.key}_trip_${i}`;
    addEvent(map, tid, "매복 자리", c, [
      page(`${tid}_on`, "밟으면 덮친다", [...spec.requires, sw(spec.on, false), sw(spec.done, false)], run, { priority: "below", trigger: { kind: "playerTouch" } }),
      page(`${tid}_off`, "지남", [sw(spec.done)], [], { priority: "below" }),
    ]);
  });
}

/** 이미 돌고 있는 장면(레버 등) 안에 끼우는 증원 — 인물을 깔고 명령 묶음을 돌려준다. */
function rushIn(project: Project, map: GameMap, key: string, on: string, done: string, foes: AmbushFoe[], stage: AmbushStage): Command[] {
  ensureSwitch(project, on, `${map.name}: ${key} 나타남`);
  ensureSwitch(project, done, `${map.name}: ${key} 이김`);
  const ids = ambushFoes(map, key, on, done, foes);
  return [
    ...stage.cue,
    emote("player", "exclamation", 700),
    setSw(on),
    ...foeEntrances(project, map, ids, foes),
    say(stage.bark[0], stage.bark[1]),
    ...ambushFight(on, done, stage),
  ];
}

// ════════════════════════════════════════════════════════════════════
// 5. 지하 4층 · 달빛 용의 자리 — 쉼터·용·기계 패널
// ════════════════════════════════════════════════════════════════════


/** 「달의 아이」 — 기계 패널의 기록. 짧은 우화 → 지워진 쪽 → 수신 대기열(질문만 남긴다). */
export const MOON_CHILD_FABLE: string[] = [
  "[별지기 단말]\n기록 1건 ──「달의 아이」",
  "옛날, 하늘을 건너던 배의 맏딸이\n잠든 이들을 푸른 땅에 내려놓고\n손마다 불씨를 쥐여 주었다.\n빌려 준 불이었다.",
  "맏딸은 배와 함께 하늘로 돌아갔다.\n사람들은 그 흰 배를 달이라 불렀다.",
  "지켜보는 일은 외로웠다.\n달은 가끔 아이를 하나 떨어뜨렸다.\n아이는 한 가지만 물었다.\n\n「잘 지내나요?」",
  "대답을 품은 아이는 달로 돌아가며\n땅에서 본 것을 모두 잊었다.\n대답만 남았다.",
  "첫째 아이에겐 어부의 딸이,\n둘째 아이에겐 숲의 젊은이 셋이 대답했다.",
  "셋째 아이는 샘가 마을의 잠긴 문을\n세 번 두드렸다. ▒▒▒\n대답이 없으면 빌려 준 불을 ▒▒ 돌려받",
  "[이하 삭제 ── 별지기 회의]\n정착 확인 3/4 ▒ 미완료\n넷째 아이 · 중계기 이리스. 응답 대기.",
];

function floorB4(project: Project): GameMap {
  const map = M(project, FS_B4_ID);
  stairsTo(map, B4.upExit, "b4_up", "올라가는 통로", transfer(FS_B3_ID, { x: B3.stairsDown.x + 1, y: B3.stairsDown.y - 1 }, "up"));

  // 쉼터 — 기록 결정(회복 + 기록)·샘(회복)·다친 광신도(힌트).
  const crystalId = `ev_${FS_PREFIX}_b4_crystal`;
  addEvent(map, crystalId, "푸른 별빛 결정", B4.crystal, [page(`${crystalId}_p`, "기록 결정", [], [
    se("easyrpg-sound-recovery7"), flash("blue", 300), m2("m2-224-particle-effect", { preset: "heal", target: "player", durationMs: 800, wait: false }),
    narrate("푸른 결정에 손을 댄다.\n지친 몸에 다시 힘이 돈다."),
    { kind: "recoverAll" } as unknown as Command,
    { kind: "choices", prompt: SAVE_PROMPT, cancelBehavior: "branch", options: [
      { text: "예", branch: [{ kind: "openSaveMenu" } as unknown as Command] },
      { text: "아니오", branch: [] },
    ], cancelBranch: [] } as unknown as Command,
  ], { overlapForbidden: true })]);
  const springId = `ev_${FS_PREFIX}_b4_spring`;
  addEvent(map, springId, "치유의 샘", B4.spring, [page(`${springId}_p`, "샘", [], [
    se("easyrpg-sound-recovery7"), m2("m2-224-particle-effect", { preset: "heal", target: "player", durationMs: 800, wait: false }),
    narrate("손끝에 닿은 샘물이 차갑다.\n상처가 아물고 마력이 다시 차오른다."),
    { kind: "recoverAll" } as unknown as Command,
  ], { overlapForbidden: true })]);
  const woundedId = `ev_${FS_PREFIX}_b4_wounded`;
  addEvent(map, woundedId, "다친 광신도", B4.wounded, [
    page(`${woundedId}_p0`, "다친 광신도", [], [
      say(FANATIC, "…쫓아왔나. 마음대로 해라.\n난 더는 못 걷는다."),
      say(FANATIC, "들어가지 마라. 저놈 비늘은 주문을 삼킨다.\n형제 셋이 불 주문을 외다가 쓰러졌다."),
      say(KAEL, "그럼 어떻게 이겨요?"),
      say(FANATIC, "…비늘이 갈라진 적이 한 번 있었다.\n그 틈으로만 성광이 들어갔다. 잠깐이었지만."),
      say(FANATIC, "틈은 금방 닫힌다.\n열리면 망설이지 마라. …그뿐이다."),
      say(ELENA, "샘물 좀 떠다 줄게요.\n여기서 기다려요."),
      { kind: "setSelfSwitch", key: "A", value: true } as unknown as Command,
    ], { graphic: chip("tex_easyrpg_charset_actor3", 2, "left"), overlapForbidden: true, animationType: "fixedGraphic" }),
    page(`${woundedId}_p1`, "다친 광신도(물 받음)", [{ kind: "selfSwitch", key: "A", value: true } as unknown as Condition], [
      fork(sw(SW_DRAGON_DOWN), [say(FANATIC, "…정말 쓰러뜨렸군.\n그럼 나도 기어서라도 올라가 볼까.")],
        [say(FANATIC, "틈이 열리면 망설이지 마라.\n…살아서 돌아와라.")]),
    ], { graphic: chip("tex_easyrpg_charset_actor3", 2, "left"), overlapForbidden: true, animationType: "fixedGraphic" }),
  ]);

  // 용 — 잠든 모습 / 깨어 쓰러짐.
  const dragonId = `ev_${FS_PREFIX}_b4_dragon`;
  // 필드에도 전투 그림 그대로(걷기 칩이 없는 적은 전투 도트에서 필드 그림을 얻는다) — 보스답게 2.2배.
  const dragonGfx = { sprite: { type: "bundled", id: "generated-enemy-dragon-blue" }, direction: "down", pattern: 0, scale: 2.2, scaleMode: "manual" };
  const dragonFight = (): Command[] => [
    setSw(SW_DRAGON_CRACK, false),
    battle(FS_DRAGON_TROOP, true),
    won([
      se("cc0-se-ors-creature-roar-03"),
      shake(4, 900),
      look(dragonId, { tint: "gray", opacity: 70 }),
      fx("sparkle", B4.dragon.x, B4.dragon.y - 1, 1800), fx("dust", B4.dragon.x, B4.dragon.y, 900),
      wait(700),
      look(dragonId, { opacity: 25 }),
      wait(500),
      setSw(SW_DRAGON_DOWN),
      look(dragonId, { reset: true }),
      narrate("달빛의 용이 비늘을 떨군다.\n몸이 푸른 빛가루로 흩어진다."),
      say(IRIS, "…문지기였어요.\n안쪽에 지키던 게 있어요."),
      say(ELENA, "저 안쪽, 벽에서 빛이 깜빡여."),
    ], [
      { kind: "recoverAll" } as unknown as Command,
      say(ELENA, "물러서! 그냥 주문으론 안 돼."),
      route("@player", walk(["down", "down", "down"])),
    ]),
  ];
  addEvent(map, dragonId, "달빛의 용", B4.dragon, [
    page(`${dragonId}_sleep`, "잠든 용", [], [
      narrate("커다란 짐승이 몸을 말고 잠들어 있다.\n숨 쉴 때마다 비늘 틈으로 푸른 빛이 샌다."),
    ], { graphic: dragonGfx, footprint: { width: 3, height: 2 }, overlapForbidden: true, animationType: "fixedGraphic" }),
    page(`${dragonId}_awake`, "깨어난 용", [sw(SW_DRAGON_MET)], [
      narrate("달빛의 용이 낮게 으르렁거린다."),
      ...dragonFight(),
    ], { graphic: { ...dragonGfx, direction: "down" }, footprint: { width: 3, height: 2 }, overlapForbidden: true, animationType: "step" }),
    page(`${dragonId}_down`, "흩어짐", [sw(SW_DRAGON_DOWN)], []),
  ]);
  B4.wakeLine.forEach((c, i) => {
    const wid = `ev_${FS_PREFIX}_b4_wake_${i}`;
    addEvent(map, wid, "용의 잠자리 앞", c, [
      page(`${wid}_on`, "깨운다", [sw(SW_DRAGON_MET, false)], [
        cutBegin(),
        letterbox(),
        stopBgm(),
        narrate("발밑에서 뼈가 바스락 부서진다."),
        // 홀 북쪽 끝에 잠든 용을 화면에 담는다(깨우는 줄에서는 화면 위 밖이다).
        m2("m2-201-camera-control", { mode: "panTo", targetEventId: dragonId, durationMs: "1100", wait: "true" }),
        wait(600),
        se("cc0-se-ors-creature-roar-02"),
        shake(4, 900),
        emote(dragonId, "exclamation", 900),
        emote("player", "exclamation", 700),
        say(ELENA, "용이잖아. 수첩에 적힌 그 비늘이야."),
        say(IRIS, "저 뒤 기계에서 신호가 나와요."),
        say(KAEL, "어디 틈이 있을 거야.\n보이면 둘이 바로 쳐."),
        setSw(SW_DRAGON_MET),
        m2("m2-201-camera-control", { mode: "return", durationMs: "500", wait: "true" }),
        cutLabel(),
        clearLetterbox(),
        cutEnd(),
        setSw(SW_DRAGON_MET),
        ...dragonFight(),
      ], { priority: "below", trigger: { kind: "playerTouch" } }),
      page(`${wid}_off`, "지남", [sw(SW_DRAGON_MET)], [], { priority: "below" }),
    ]);
  });

  // 기계 패널 — 「달의 아이」.
  const panelCmds: Command[] = [
    fork(sw(SW_STEP3, false), [
      cutBegin(),
      se("cc0-se-osx-machine-02"),
      narrate("카엘이 패널에 손을 얹는다.\n유리 밑에서 녹색 글자가 켜진다."),
      ...MOON_CHILD_FABLE.slice(0, 1).map(term),
      say(ELENA, "이렇게 깊은 데 숨겨 둔 게… 옛날이야기라고?"),
      ...MOON_CHILD_FABLE.slice(1, 4).map(term),
      say(IRIS, "…제가 처음 받은 명령문이에요."),
      ...MOON_CHILD_FABLE.slice(4, 6).map(term),
      say(KAEL, "숲의 젊은이 셋…\n표지석에 하넬 선생님 이름이 있었잖아."),
      ...MOON_CHILD_FABLE.slice(6, 7).map(term),
      say(ELENA, "샘가 마을… 새벽샘이야.\n발렌이 걸어 나왔다는."),
      say(ELENA, "빌려 준 불…? 그럼 우리가 쓰는 마력,\n전부 달한테 빌린 거야?"),
      ...MOON_CHILD_FABLE.slice(7, 8).map(term),
      say(IRIS, "넷째 아이. …저예요."),
      wait(400),
      term("[응답 요청] 이 땅에 사는 손을\n패널에 얹고 대답하십시오.\n「잘 지내나요?」"),
      emote("player", "ellipsis", 900),
      say(KAEL, "…잘 지내.\n오늘은."),
      se("easyrpg-sound-chime2"),
      flash("white", 500),
      fx("sparkle", 14, 3, 1800), fx("sparkle", 15, 3, 1800),
      term("[정착 확인 4/4 접수]\n응답자: 이 땅의 손 하나.\n신호 송신 ── 북방 중계탑."),
      narrate("천장 너머로 가는 빛줄기 하나가\n북쪽 하늘로 솟는다."),
      say(IRIS, "대답이 돌아왔어요.\n북쪽 하늘탑이 아직 살아 있어요."),
      wait(500),
      term("[중계기 이리스 수신 확인]\n귀환 시 현지 기록을 소거합니다."),
      say(KAEL, "기록을 지운다고? …네 기억을?"),
      say(IRIS, "이야기 속 아이들처럼요.\n돌아가면 오늘 일도 지워져요.\n카엘이 해 준 대답까지 전부요."),
      say(KAEL, "…그래도 갈 거야?"),
      say(IRIS, "네. 직접 가 봐야 해요.\n지워지는 게 정말 「저」인지요."),
      say(KAEL, "그럼 가기 전에 일지에 한 줄 더 쓰자.\n네가 잊으면, 내가 읽어 줄게."),
      setSw(SW_STEP3),
      { kind: "setVariable", variableId: "var_fs_main_progress", op: "+=", value: 1 } as unknown as Command,
      se("cc0-se-osx-machine-03"),
      narrate("패널 옆 바닥 판이 덜컹거리기 시작한다."),
      // ↑ 이 줄 뒤에 stage_map_reveal 이 「카메라 → 바닥이 열리며 화물 승강구가 솟는다 → 복귀」를 끼운다(applyFallenAct1Finale).
      narrate("바닥 판이 열린다.\n좁은 승강 장치가 올라온다."),
      say(ELENA, "천문대 쪽으로 이어져 있어.\n올라가서 선생님부터 뵙자."),
      cutLabel(),
      cutEnd(),
    ], [narrate("녹색 글자가 깜빡인다.\n옆에 승강 장치가 서 있다.")]),
  ];
  // 승강 장치 — 드러난 칸(B4.lift, 2×2)에 올라서면 천문대로 오른다. 드러나기 전에는 아무것도 없다.
  // 발판·레일·사슬을 그리고 동료까지 발판에 모아 위로 끌어올린다(Lift Ride — 일반 명령, 조수 도구 place_lift 와 같다).
  const ride: Command[] = [
    narrate("승강 장치에 올라탄다."),
    m2("m2-226-lift-ride", { mode: "depart", direction: "up", distance: 5, durationMs: 3000, x: B4.lift.x, y: B4.lift.y, width: 2, depth: 2, se: "cc0-se-osx-machine-02", wait: true }),
    fadeOut(700),
    wait(700),
    setSw(SW_LIFTED),
    { ...transfer("fs_observatory", OBS_LIFT, "down"), fade: "none" } as unknown as Command,
  ];
  for (let dy = 0; dy < 2; dy += 1) for (let dx = 0; dx < 2; dx += 1) {
    const lid = `ev_${FS_PREFIX}_b4_lift_${dx}${dy}`;
    addEvent(map, lid, "승강 장치", { x: B4.lift.x + dx, y: B4.lift.y + dy }, [
      page(`${lid}_hidden`, "아직 없음", [], [], { priority: "below" }),
      page(`${lid}_on`, "드러난 승강 장치", [sw(SW_LIFT_OPEN)], ride.map((cmd) => JSON.parse(JSON.stringify(cmd)) as Command),
        { priority: "below", trigger: { kind: "playerTouch" } }),
    ]);
  }
  B4.panel.forEach((c, i) => {
    const pid = `ev_${FS_PREFIX}_b4_panel_${i}`;
    addEvent(map, pid, "기계 패널", c, [
      page(`${pid}_off`, "잠긴 패널", [], [narrate("녹색 빛이 짐승 숨소리에 맞춰 깜빡인다.\n유리 밑 글자는 아직 꺼져 있다.")]),
      page(`${pid}_on`, "깨어난 패널", [sw(SW_DRAGON_DOWN)], panelCmds.map((cmd) => JSON.parse(JSON.stringify(cmd)) as Command)),
    ]);
  });
  return map;
}

// ════════════════════════════════════════════════════════════════════
// 6. 하넬 — 추락지 뒤, 결말은 하넬이 아니라 포위다
// ════════════════════════════════════════════════════════════════════

function hanelAfterCrash(project: Project, obsId: string): void {
  const obs = M(project, obsId);
  const hanel = obs.events.find((e) => e.id === `ev_${FS_PREFIX}_hanel`);
  if (!hanel) throw new Error("[fallen-star act1] 하넬 이벤트가 없다");
  let replaced = 0;
  for (const p of hanel.pages ?? []) eachList(p.commands as Command[], (list) => {
    for (let i = 0; i < list.length; i += 1) {
      const rec = list[i] as unknown as Rec;
      const cond = rec.condition as Rec | undefined;
      if (rec.kind !== "fork" || cond?.kind !== "switch" || cond.switchId !== SW_STEP2 || cond.value !== true) continue;
      // step2 갈래(옛 결말) → 하넬이 이리스를 처음 보고, 숲의 발렌 이야기를 듣는다. else 갈래(이리스 합류 전 안내)는 그대로.
      const otherwise = (rec.else as Command[]) ?? [];
      const meet = JSON.parse(JSON.stringify(otherwise)) as Command[];
      let met = false;
      eachList(meet, (l) => {
        const at = l.findIndex((c) => (c as unknown as Rec).kind === "setSwitch" && (c as unknown as Rec).switchId === "sw_fs_hanel_met_iris");
        if (at < 0 || met) return;
        // 하넬 「…그 아이가」·이리스 자기소개 두 줄 뒤, 렌즈 안내 앞에 숲의 발렌 보고를 끼운다.
        const textsBefore = l.slice(0, at).filter((c) => c.kind === "text").length;
        let insertAt = at;
        if (textsBefore >= 2) { let seen = 0; insertAt = l.findIndex((c) => c.kind === "text" && ++seen === 2) + 1; }
        l.splice(insertAt, 0,
          fork(sw(SW_VALEN_LOST), [
            say(KAEL, "선생님, 별 떨어진 데에 발렌이 왔어요.\n브람 아저씨 아니었으면 큰일 날 뻔했어요."),
          ], [
            say(KAEL, "선생님, 별 떨어진 데에 발렌이 왔어요.\n싸워서… 겨우 쫓아냈어요."),
          ]),
          emote(hanel.id, "exclamation", 700),
          say(H, "…발렌이."),
          say(H, "그 아이는 물러설 줄은 알아도\n그만둘 줄은 모른다. 다시 온다."),
          say(ELENA, "새벽샘 얘기를 했어요.\n그 말을 믿은 마을이 있었다고."),
          say(H, "…서른 해 전 일이다.\n우선 아래부터 살피고 오너라."),
          fork(sw(SW_VALEN_LOST), [
            say(H, "브람이?\n…그 친구, 아직 활을 놓지 않았구나."),
            say(KAEL, "브람 아저씨가 이걸 주워 줬어요.\n발렌 몸에서 떨어졌대요."),
          ], [say(KAEL, "발렌이 사라진 자리에 이게 떨어져 있었어요.")]),
          narrate("카엘이 「회로」를 내민다.\n금빛 선이 아직 희미하게 깜빡인다."),
          emote(hanel.id, "exclamation", 700),
          say(H, "…회로로구나. 별지기들은 「옛것」이라 불렀지.\n지금은 이 땅 누구도 못 만든다."),
          say(H, "발렌이 이런 걸 몸에 품고 다녔다면…\n답은 땅 밑에 있겠구나."),
          say(H, "옛 별지기의 방 밑으로 길이 더 나 있다.\n거기 비늘 덮인 짐승이 살지."),
          say(ELENA, "짐승이요…?"),
          say(H, "그래서 여태 아무도 못 내려갔지.\n렌즈가 문을 열거든, 서두르지 말거라."),
        );
        met = true;
      });
      if (!met) throw new Error("[fallen-star act1] 하넬 첫 만남 갈래를 찾지 못했다");
      list[i] = fork(sw(SW_STEP3, false), meet, [say(H, "북쪽이라… 그래. 하늘탑이다.")]);
      replaced += 1;
    }
  });
  if (!replaced) throw new Error("[fallen-star act1] 하넬 step2 갈래를 찾지 못했다");
  // 렌즈 안내 줄 — 이제 아래로 더 내려간다.
  for (const p of hanel.pages ?? []) eachList(p.commands as Command[], (list) => {
    for (const c of list) if (bodyOf(c) === "서고 바닥 돌뚜껑이다.\n조심해 내려가거라.") (c as { body: string }).body = "서고 바닥 돌뚜껑이다.\n렌즈가 뭘 비추는지 보고 오너라.";
  });
}

// ════════════════════════════════════════════════════════════════════
// 7. 승강 장치 → 천문대 → 광장 포위 → 제1막 끝
// ════════════════════════════════════════════════════════════════════

function observatoryAlarm(project: Project, obsId: string, hubId: string, siegeFront: Cell): void {
  const obs = M(project, obsId);
  const hanelId = `ev_${FS_PREFIX}_hanel`;
  const id = `ev_${FS_PREFIX}_lift_arrival`;
  addEvent(obs, id, "승강 장치 도착", { x: 0, y: 0 }, [
    page(`${id}_wait`, "대기", [], []),
    page(`${id}_run`, "도착", [sw(SW_LIFTED), sw(SW_SIEGE, false)], [
      // 같은 발판이 아래 갱도에서 올라와 선다 — 파티가 타고 들어온다.
      m2("m2-226-lift-ride", { mode: "arrive", direction: "up", distance: 4, durationMs: 2600, x: OBS_LIFT.x, y: OBS_LIFT.y, width: 2, depth: 2, se: "cc0-se-osx-machine-02", wait: false }),
      fadeIn(700),
      wait(2600),
      se("cc0-se-osx-gong-02"),
      shake(2, 600),
      emote(hanelId, "exclamation", 800),
      emote("player", "exclamation", 700),
      say(H, "카엘, 엘레나! …살아 있었구나.", { calling: true }),
      say(H, "방금 북쪽으로 빛줄기가 솟았다.\n온 마을이 보았을 게다.", { calling: true }),
      se("cc0-se-osx-bell-02"),
      say(H, "발렌이 기사단을 끌고 왔다.\n천문대를 빙 둘러쌌다.", { calling: true }),
      say(KAEL, "숲에서 순순히 물러가더니…\n여기서 기다리고 있었네요."),
      say(IRIS, "제가 나가면 돼요.\n그럼 아무도 안 다쳐요."),
      say(KAEL, "안 돼."),
      say(H, "먼저 나가거라. 내가 바로 뒤따르마."),
      setSw(SW_SIEGE),
      fadeOut(900),
      wait(900),
      transfer(hubId, siegeFront, "down"),
    ], { trigger: { kind: "auto" } }),
  ]);
}

function siege(project: Project, hubId: string, front: Cell): void {
  const hub = M(project, hubId);
  const door: Cell = { x: front.x, y: front.y - 2 };
  const hanelStop: Cell = { x: front.x, y: front.y - 1 };
  // 발렌 자리: 주인공 남쪽 2~3칸의 빈 칸(아래로 내려가며 첫 통행 칸, 없으면 옆 줄).
  const cand: Cell[] = [];
  for (let dy = 2; dy <= 4; dy += 1) for (const dx of [0, -1, 1, -2, 2]) cand.push({ x: front.x + dx, y: front.y + dy });
  const valenStop = cand.find((c) => isPassable(project, hub, c.x, c.y));
  if (!valenStop) throw new Error("[fallen-star act1] 광장에 발렌이 설 칸이 없다");
  const key = (c: Cell) => `${c.x},${c.y}`;
  const reserved = new Set([key(front), key(hanelStop), key(door), key(valenStop)]);
  const fromFront = bfs(project, hub, front);
  // 발렌이 들어오는 길: 남쪽 먼 칸(거리 13~16)에서.
  const far = [...fromFront.entries()].map(([k, v]) => ({ x: Number(k.split(",")[0]), y: Number(k.split(",")[1]), d: v.d }))
    .filter((c) => c.d >= 13 && c.d <= 17);
  const valenSpawn = far.filter((c) => c.y > front.y + 3).sort((a, b) => Math.abs(a.x - front.x) - Math.abs(b.x - front.x))[0] ?? far[0];
  if (!valenSpawn) throw new Error("[fallen-star act1] 발렌이 걸어 들어올 칸이 없다");
  const valenPath = pathTo(project, hub, valenSpawn, valenStop, new Set([key(front)]));
  const valenCells = new Set<string>();
  { let c: Cell = { x: valenSpawn.x, y: valenSpawn.y }; for (const d of valenPath) { const s = STEPS.find((t) => t[0] === d)!; c = { x: c.x + s[1], y: c.y + s[2] }; valenCells.add(key(c)); } }
  // 에워싸는 자리: 주인공에서 2~4칸, 통행 칸, 위층 가구·머리 위 소품 없음, 발렌 길·이벤트 칸이 아닌 곳을 각도 고르게 24곳.
  const cleanFloor = (x: number, y: number): boolean =>
    (hub.upperTiles[y * hub.width + x] ?? -1) < 0
    && (y === 0 || (hub.upperTiles[(y - 1) * hub.width + x] ?? -1) < 0);
  const occupied = new Set(hub.events.map((e) => key(e)));
  const ringPool = [...fromFront.entries()].map(([k, v]) => ({ x: Number(k.split(",")[0]), y: Number(k.split(",")[1]), d: v.d }))
    .filter((c) => {
      const cheb = Math.max(Math.abs(c.x - front.x), Math.abs(c.y - front.y));
      return cheb >= 2 && cheb <= 4 && c.d <= 7 && !reserved.has(key(c)) && !valenCells.has(key(c)) && !occupied.has(key(c));
    });
  const ringClean = ringPool.filter((c) => cleanFloor(c.x, c.y));
  const ring = (ringClean.length >= 24 ? ringClean : ringPool)
    .map((c) => ({ ...c, a: Math.atan2(c.y - front.y, c.x - front.x) }))
    .sort((a, b) => a.a - b.a);
  const COUNT = 24;
  if (ring.length < COUNT) throw new Error(`[fallen-star act1] 광장에 에워쌀 칸이 ${ring.length}곳뿐이다`);
  const picked: typeof ring = [];
  for (let i = 0; i < COUNT; i += 1) picked.push(ring[Math.floor((i * ring.length) / COUNT)]!);
  // 각 병사는 같은 방향의 먼 칸(거리 12~17)에서 길을 따라 들어온다.
  const spawnPool = [...fromFront.entries()].map(([k, v]) => ({ x: Number(k.split(",")[0]), y: Number(k.split(",")[1]), d: v.d }))
    .filter((c) => c.d >= 11 && c.d <= 20 && (Math.abs(c.x - front.x) > 10 || Math.abs(c.y - front.y) > 7) && !occupied.has(key(c)));
  const spawnClean = spawnPool.filter((c) => cleanFloor(c.x, c.y));
  const spawns = (spawnClean.length >= COUNT ? spawnClean : spawnPool)
    .map((c) => ({ ...c, a: Math.atan2(c.y - front.y, c.x - front.x) }));
  if (!spawns.length) throw new Error("[fallen-star act1] 병사가 걸어 들어올 칸이 없다");
  const used = new Set<string>();
  const soldiers: Array<{ id: string; spawn: Cell; stop: Cell; path: Dir[]; face: Dir; look: [string, number] }> = [];
  picked.forEach((stop, i) => {
    const angDiff = (a: number) => Math.abs(Math.atan2(Math.sin(a - stop.a), Math.cos(a - stop.a)));
    const spawn = spawns.filter((s) => !used.has(key(s))).sort((p, q) => angDiff(p.a) - angDiff(q.a) || p.d - q.d)[0]!;
    used.add(key(spawn));
    const path = pathTo(project, hub, spawn, stop);
    const dx = front.x - stop.x, dy = front.y - stop.y;
    const face: Dir = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? "right" : "left") : (dy > 0 ? "down" : "up");
    soldiers.push({ id: `ev_${FS_PREFIX}_siege_soldier_${String(i).padStart(2, "0")}`, spawn, stop, path, face, look: i % 3 === 2 ? SOLDIER : KNIGHT });
  });
  for (const s of soldiers) {
    addEvent(hub, s.id, s.look === KNIGHT ? "심문회 기사" : "왕도 병사", s.spawn, [
      page(`${s.id}_off`, "아직", [], [], { priority: "below" }),
      page(`${s.id}_on`, "포위", [sw(SW_SIEGE)], [], { graphic: chip(s.look[0], s.look[1], "down"), priority: "same", overlapForbidden: false, animationType: "normal",
        movement: { ...fixedMove, speed: 4 } }),
    ]);
  }
  const hanelId = `ev_${FS_PREFIX}_siege_hanel`;
  addEvent(hub, hanelId, H, hanelStop, [
    page(`${hanelId}_off`, "아직", [], [], { priority: "below" }),
    page(`${hanelId}_on`, "나온다", [sw(SW_SIEGE_HANEL)], [], { graphic: chip(HANEL_CHIP[0], HANEL_CHIP[1], "down"), priority: "same", animationType: "normal" }),
  ]);
  for (const crowdId of ["ev_fs_baker", "ev_fs_crowd_b", "ev_fs_kid_run_c"]) {
    const npc = hub.events.find((e) => e.id === crowdId);
    if (npc?.pages && !npc.pages.some((p) => p.id === `${crowdId}_siege_hide`)) {
      npc.pages.push(page(`${crowdId}_siege_hide`, "포위 시 대피", [sw(SW_SIEGE)], [], { graphic: { transparent: true }, priority: "below" }));
    }
  }
  const valenId = `ev_${FS_PREFIX}_siege_valen`;
  addEvent(hub, valenId, VALEN, valenSpawn, [
    page(`${valenId}_off`, "아직", [], [], { priority: "below" }),
    page(`${valenId}_on`, "들어온다", [sw(SW_SIEGE_VALEN)], [], { graphic: valenChip("up"), priority: "same", animationType: "normal" }),
  ]);

  // 무리별로 걸어 들어온다 — 먼 길부터 출발해 거의 같이 닿게.
  const marching = [...soldiers].sort((a, b) => a.path.length - b.path.length);
  const march: Command[] = [];
  marching.forEach((s, i) => {
    march.push(route(s.id, [{ kind: "setThrough", enabled: true }, ...walk(s.path), { kind: "turn", dir: s.face }, { kind: "setThrough", enabled: false }], i === marching.length - 1));
    if (i % 6 === 5) { march.push(se("cc0-se-orp-inventory-metal-small2")); march.push(wait(250)); }
  });
  march.push(m2("m2-058-wait-for-all-movement", {}));
  const tightenTaken = new Set([...reserved, ...soldiers.map((s) => key(s.stop))]);
  const tighten: Command[] = soldiers.map((s) => {
    const dx = Math.sign(front.x - s.stop.x), dy = Math.sign(front.y - s.stop.y);
    const dir: Dir = Math.abs(front.x - s.stop.x) >= Math.abs(front.y - s.stop.y) ? (dx > 0 ? "right" : "left") : (dy > 0 ? "down" : "up");
    const nx = s.stop.x + (dir === "right" ? 1 : dir === "left" ? -1 : 0), ny = s.stop.y + (dir === "down" ? 1 : dir === "up" ? -1 : 0);
    const nk = `${nx},${ny}`;
    const ok = isPassable(project, hub, nx, ny) && cleanFloor(nx, ny) && !tightenTaken.has(nk) && Math.max(Math.abs(nx - front.x), Math.abs(ny - front.y)) >= 2;
    if (ok) tightenTaken.add(nk);
    return route(s.id, ok ? [{ kind: "move", dir }] : [{ kind: "turn", dir }], false);
  });

  const director = `ev_${FS_PREFIX}_siege_director`;
  addEvent(hub, director, "포위", { x: 0, y: 0 }, [
    page(`${director}_wait`, "대기", [], []),
    page(`${director}_run`, "포위", [sw(SW_SIEGE), sw(SW_DONE, false)], [
      cutBegin(),
      letterbox(),
      stopBgm(),
      fadeIn(900),
      wait(500),
      narrate("천문대 문을 나선다.\n광장이 조용하다. …너무 조용하다."),
      se("cc0-se-osx-gong-02"),
      shake(2, 600),
      bgm("cc0-bgm-rtp-mys-002"),
      emote("player", "exclamation", 700),
      ...march,
      wait(400),
      say(ELENA, "…사방이야."),
      se("cc0-se-orp-battle-sword-unsheathe"), wait(150), se("cc0-se-orp-battle-sword-unsheathe3"), wait(150), se("cc0-se-orp-battle-sword-unsheathe5"),
      narrate("칼 수십 자루가 한꺼번에 뽑힌다."),
      setSw(SW_SIEGE_VALEN),
      route(valenId, [{ kind: "setThrough", enabled: true }, ...walk(valenPath), { kind: "turn", dir: "up" }, { kind: "setThrough", enabled: false }]),
      say(VALEN, "거기 서라. 여기까지다."),
      say(VALEN, "하넬의 제자 카엘, 마도학자 엘레나.\n지하 봉인을 열고 하늘의 것을 숨긴 죄다."),
      say(VALEN, "오늘 밤 누군가 하늘에 대답했다.\n그 빛기둥, 온 마을이 다 봤다."),
      say(IRIS, "…제가 물어서 그런 거예요?"),
      emote(valenId, "ellipsis", 900),
      say(VALEN, "아니. 너는 묻기만 했다.\n대답은 저 아이가 했다."),
      say(KAEL, "「잘 지내」 한마디 한 게\n그렇게 큰 죄예요?"),
      say(VALEN, "새벽샘도 그 한마디를 기다렸다.\n…아무도 하지 않았지. 그래서 탔다."),
      se("cc0-se-osx-door-open"),
      setSw(SW_SIEGE_HANEL),
      route(hanelId, [{ kind: "turn", dir: "down" }]),
      say(H, "그 아이들은 놔둬라, 발렌."),
      emote(valenId, "ellipsis", 1000),
      say(VALEN, "…선생님."),
      say(H, "새벽샘에서 걸어 나온 열 살짜리한테\n내가 가르친 건 별 이름뿐이었다."),
      say(VALEN, "그래서 저는 지금도 별을 셉니다.\n떨어지는 것까지, 하나도 빠짐없이."),
      wait(500),
      say(VALEN, "…잡아라."),
      se("cc0-se-orp-battle-sword-unsheathe2"),
      ...tighten,
      shake(4, 700),
      flash("white", 200),
      fadeOut(1600),
      wait(1600),
      narrate("그날 밤, 별을 보던 마을의 불이\n하나씩 꺼졌다."),
      cutLabel(),
      clearLetterbox(),
      cutEnd(),
      setSw(SW_DONE),
      { kind: "triggerEnding", endingId: "end_fs_act1" } as unknown as Command,
    ], { trigger: { kind: "auto" } }),
  ]);
}

function ending(project: Project): void {
  const end = (project.endings ?? []).find((e) => e.id === "end_fs_act1") as (Rec & { presentation?: Rec }) | undefined;
  if (!end) throw new Error("[fallen-star act1] 제1막 엔딩이 없다");
  end.epilogue = [
    { kind: "say", speaker: KAEL, text: "잘 지내. …오늘은." },
    { kind: "say", speaker: IRIS, text: "북쪽 하늘에서 아직 대답이 들려요. 아주 작게." },
  ];
  // 끝 카드는 「제1막 끝」 머리글 아래 큰 제목이 「제1막 / 떨어진 별」이라 「제1막」을 두 번 읽었다(1막 VQA) — 이름은 막 이름만.
  (end as Rec).name = "떨어진 별";
  end.presentation = {
    ...(end.presentation ?? {}),
    kicker: "제1막 끝",
    credits: [
      "카엘 — 견습 별지기", "엘레나 — 천문대의 마도학자", "이리스 — 넷째 아이, 중계기", "",
      "천문대장 하넬", "숲지기 브람", "심문관 발렌", "교단 광신도들", "달빛의 용 — 문지기", "",
      "그날 밤 북쪽 숲에 떨어진 것은 별이 아니었다.", "달이 보낸 넷째 아이였고,", "누군가 그 아이에게 대답했다.", "",
      "OPRN Studio 공식 데모", "", "Music: OPRN BGM (AI-generated, Google Lyria)", "", "제2막에서 계속됩니다.",
    ].join("\n"),
  };
}

function quest(project: Project): void {
  const q = (project.quests ?? []).find((x) => (x as { key?: string }).key === "fs_main") as Rec | undefined;
  if (!q) throw new Error("[fallen-star act1] 퀘스트 fs_main 이 없다");
  const steps = q.steps as Rec[];
  const kill = steps.find((s) => s.kind === "kill");
  if (!kill) throw new Error("[fallen-star act1] 퀘스트 kill 단계가 없다");
  kill.troopId = FS_VALEN_CRASH_TROOP;
  kill.at = { ...(kill.at as Rec), mapId: "fs_forest", x: 16, y: 11 };
  if (!steps.some((s) => s.kind === "inspect" && (s.at as Rec | undefined)?.mapId === FS_B4_ID)) {
    steps.push({ kind: "inspect", at: { mapId: FS_B4_ID, x: B4.panel[0]!.x, y: B4.panel[0]!.y }, label: "기계 패널", lines: ["녹색 글자가 켜진다. 「달의 아이」."] });
  }
  q.blueprint = ["talk", "inspect", "kill", "inspect"];
  q.summary = "북쪽 숲에 떨어진 별을 심문관보다 먼저 찾고, 천문대 지하 깊은 곳의 신호를 따라간다.";
  const dialogue = (q.dialogue ?? {}) as Rec;
  dialogue.completed = "그 아이들은 놔둬라, 발렌.";
  q.dialogue = dialogue;
}

function mapTree(project: Project, vaultId: string): void {
  const visit = (node: { mapId: string; children: unknown[] } | undefined): boolean => {
    if (!node) return false;
    if (node.mapId === vaultId) {
      node.children = (node.children as Array<{ mapId: string }>).filter((c) => c.mapId !== FS_B3_ID);
      node.children.push({ mapId: FS_B3_ID, children: [{ mapId: FS_B4_ID, children: [] }] });
      return true;
    }
    return (node.children as Array<{ mapId: string; children: unknown[] }>).some((c) => visit(c));
  };
  if (!visit(project.mapTree as unknown as { mapId: string; children: unknown[] })) throw new Error("[fallen-star act1] 맵 나무에서 지하 묘소를 못 찾았다");
}

export interface FallenAct1Ids { hub: string; observatory: string; forest: string; vault: string }

export function applyFallenAct1Finale(project: Project, exec: Exec, ids: FallenAct1Ids): void {
  for (const [id, name] of [
    [SW_CRASH_ON, "추락지: 발렌이 올라온다"], [SW_CRASH_MET, "추락지: 발렌과 맞섰다"], [SW_STEP3, "떨어진 별: 기계 패널"],
    [SW_SEAL_OPEN, "지하: 별 봉인 열림"], [SW_WEST_LEVER, "지하 3층: 서쪽 손잡이"], [SW_SUN_LEVER, "지하 3층: 해 손잡이"],
    [SW_MOON_LEVER, "지하 3층: 달 손잡이"], [SW_ALARM, "지하 3층: 경종"], [SW_DRAGON_MET, "지하 4층: 용이 깼다"],
    [SW_DRAGON_DOWN, "지하 4층: 용 쓰러짐"], [SW_DRAGON_CRACK, "전투: 용 비늘 갈라짐"], [SW_LIFTED, "승강 장치로 올라옴"], [SW_LIFT_OPEN, "지하 4층: 승강 장치 드러남"],
    [SW_SIEGE, "광장 포위"], [SW_SIEGE_HANEL, "포위: 하넬 나옴"], [SW_SIEGE_VALEN, "포위: 발렌 등장"],
    [SW_SOLDIERS_GONE, "추락지: 병사들 물러남"], [SW_SQUAD_DOWN, "추락지: 1전 병사 넷을 이겼다"], [SW_VALEN_LOST, "추락지: 발렌에게 졌다(브람이 구함)"], [SW_VALEN_P2, "전투: 발렌 2단계"], [SW_VALEN_P3, "전투: 발렌 기계화"],
  ] as const) ensureSwitch(project, id, name);
  database(project);
  crashSite(project, ids.forest);
  const vault = M(project, ids.vault);
  shells(project, exec, vault);
  vaultSeal(project, ids.vault);
  vaultB2(project, M(project, ids.vault)); // shells() 의 도구 실행이 맵 객체를 바꿔 끼우므로 다시 읽는다
  floorB3(project, vault);
  floorB4(project);
  // 「승강 장치가 드러났다」를 지도 위에 실제로 — 패널 옆 바닥에 화물 승강구가 솟는다(조수 도구 stage_map_reveal).
  for (let i = 0; i < B4.panel.length; i += 1) {
    exec(project, "stage_map_reveal", {
      mapId: FS_B4_ID, eventId: `ev_${FS_PREFIX}_b4_panel_${i}`, pageId: `ev_${FS_PREFIX}_b4_panel_${i}_on`,
      objectId: "kit:atlas_biome_interior/hand-interior:deck grate", x: B4.lift.x, y: B4.lift.y,
      afterText: "패널 옆 바닥 판이 덜컹거리기", theme: "machine", switchId: SW_LIFT_OPEN,
    });
  }
  // 바닥 판만 바뀌면 「승강 장치가 올라온다」가 그림으로 안 읽혔다(fs-act1-vqa) — 판이 열린 뒤 빈 발판이 갱도에서 솟아
  // 그 자리에 선다(Lift Ride riders:none · 갱도 자르기). 스위치를 켜기 바로 앞에 끼운다.
  {
    const b4 = M(project, FS_B4_ID);
    const rise = m2("m2-226-lift-ride", { mode: "arrive", direction: "up", distance: 2, durationMs: 1800, x: B4.lift.x, y: B4.lift.y, width: 2, depth: 2, riders: "none", se: "cc0-se-osx-machine-02", wait: true });
    for (let i = 0; i < B4.panel.length; i += 1) {
      const ev = b4.events.find((e) => e.id === `ev_${FS_PREFIX}_b4_panel_${i}`);
      for (const p of ev?.pages ?? []) eachList(p.commands as Command[], (list) => {
        const at = list.findIndex((c) => c.kind === "setSwitch" && (c as unknown as { switchId?: string }).switchId === SW_LIFT_OPEN);
        if (at > 0 && list.slice(0, at).some((c) => c.kind === "changeTile")) list.splice(at, 0, JSON.parse(JSON.stringify(rise)) as Command);
      });
    }
  }
  // 보스 HP 숨김 — 용(발렌은 이미 숨김). 조수 도구 upsert_enemy 의 hideHp.
  exec(project, "upsert_enemy", { enemy: { id: FS_DRAGON_ENEMY, hideHp: true } });
  // 보스와 마주 서는 장면 — 동료가 주인공 좌우 한 줄로 서서 같은 쪽(발렌)을 본다. 조수 도구 configure_companion_rules.
  // 동료는 주인공 뒤를 따라 걷고(10-24 의 FF6 식 숨김을 걷음, 사용자 2026-10-25 「동료가 사라졌다」), 컷신에서는 횡대로 선다.
  exec(project, "configure_companion_rules", { display: "follow", sceneFormation: "abreast" });
  hanelAfterCrash(project, ids.observatory);
  const door = M(project, ids.hub).events.find((e) => JSON.stringify(e).includes(`"mapId":"${ids.observatory}"`));
  if (!door) throw new Error("[fallen-star act1] 광장의 천문대 문이 없다");
  const front: Cell = { x: door.x, y: door.y + 2 };
  observatoryAlarm(project, ids.observatory, ids.hub, front);
  siege(project, ids.hub, front);
  ending(project);
  quest(project);
  mapTree(project, ids.vault);
}

/** 시뮬레이터용 — 관통상을 거는 기술 id. */
export const FS_PIERCE_SKILL_IDS = PIERCE_SKILLS;

// ════════════════════════════════════════════════════════════════════
// 필드 규칙(사용자 2026-10-25) — 랜덤 조우 없음·보이는 적만, 적은 멀리서 알아보고 덮친다, 자동 전투 없음,
// 전투 뒤 상태 이상 해제, 저장은 세이브 포인트(마을·사당·지하)에서만. 모두 조수 도구로 — 구역 조우 표가 다 깔린 뒤에 부른다.
// ════════════════════════════════════════════════════════════════════

/** 레벨을 올릴 만큼 보이는 적을 채울 맵과 목표 마릿수(기존 + 다시 나타나는 적). */
const LEVELING_FOES: ReadonlyArray<readonly [string, number]> = [
  ["fs_forest_edge", 5], ["fs_forest_stream", 5], ["fs_forest_thicket", 5], ["fs_forest_glade", 4], ["fs_forest", 4],
  ["fs_vault", 4], ["fs_vault_b3", 5],
];
const FOE_RESPAWN_SEC = 45;

function isFieldFoe(event: GameMap["events"][number]): boolean {
  return (event.pages ?? []).some((page) => page.trigger.kind === "eventTouch" && page.commands.some((c) => c.kind === "battleProcessing"));
}

function foeTroops(map: GameMap): string[] {
  const fromTable = (map.encounterTable ?? []).map((row) => row.troopId).filter((id): id is string => typeof id === "string");
  const fromFoes = map.events.filter(isFieldFoe).flatMap((event) => (event.pages ?? []).flatMap((page) => page.commands.flatMap((c) => (c as unknown as Rec).kind === "battleProcessing" ? [String((c as unknown as Rec).troopId)] : [])));
  return [...new Set([...fromTable, ...fromFoes])].filter((id) => id && id !== "undefined");
}

const SAVE_CRYSTAL_KIT = "kit:beodeul_city/bd-pick-dungeon-theme-crystal-pedestal";
/**
 * 광장 기록석 — 수정 덩이(1×2)의 윗칸. 조사하는 몸통은 한 칸 아래((x, y + 1))다.
 * 포고를 듣는 백성(chronoBell 의 군중 배치)은 기록석보다 먼저 서므로, 그쪽이 이 좌표를 보고 둘레를 비워 둔다.
 */
export const FS_HUB_SAVE_STONE = { x: 37, y: 28 } as const;
/** 기록석 몸통의 네 이웃 가운데 걸어 들어가 설 수 있는 칸(통행 칸이고 길을 막는 이벤트가 없다). */
export function openSidesOfHubSaveStone(project: Project, hubId = "fs_hub"): Cell[] {
  const hub = project.maps[hubId];
  if (!hub) return [];
  const body = { x: FS_HUB_SAVE_STONE.x, y: FS_HUB_SAVE_STONE.y + 1 };
  // 평소 모습(첫 페이지)이 같은 높이로 선 이벤트만 센다 — 포위 장면의 병사는 스위치가 켜질 때만 나타난다.
  const solid = (e: GameEvent): boolean => e.pages?.[0]?.priority === "same";
  return STEPS.map(([, dx, dy]) => ({ x: body.x + dx, y: body.y + dy }))
    .filter((c) => isPassable(project, hub, c.x, c.y) && !hub.events.some((e) => e.x === c.x && e.y === c.y && solid(e)));
}

export function applyFallenFieldRules(project: Project, exec: Exec): void {
  for (const [mapId, target] of LEVELING_FOES) {
    const map = project.maps[mapId];
    if (!map) continue;
    const troops = foeTroops(map);
    let have = map.events.filter(isFieldFoe).length;
    // 빈 칸을 맵 전체에 고르게 훑는다(기존 적에게서 먼 칸부터). 도구가 입구 근처·닿지 않는 칸은 거절한다.
    const foes = map.events.filter(isFieldFoe).map((e) => ({ x: e.x, y: e.y }));
    const cells: Cell[] = [];
    for (let y = 2; y < map.height - 2; y += 3) for (let x = 2; x < map.width - 2; x += 3) cells.push({ x, y });
    const far = (c: Cell): number => Math.min(99, ...foes.map((f) => Math.abs(f.x - c.x) + Math.abs(f.y - c.y)));
    cells.sort((a, b) => far(b) - far(a) || a.y - b.y || a.x - b.x);
    let n = 0;
    for (const cell of cells) {
      if (have >= target || troops.length === 0) break;
      if (far(cell) < 4) break;
      try {
        exec(project, "place_field_enemy", {
          mapId, x: cell.x, y: cell.y, troopId: troops[n % troops.length], behavior: "chase", pace: "fast",
          patrol: { length: 2, axis: n % 2 === 0 ? "horizontal" : "vertical" }, respawnSec: FOE_RESPAWN_SEC,
        });
        have += 1; n += 1; foes.push(cell);
      } catch { /* 그 칸은 도구가 거절 — 다음 칸 */ }
    }
  }
  // 랜덤 조우를 끈다 — 표를 비우고 발생률 0(set_encounter_table 의 「끄기」).
  for (const map of Object.values(project.maps)) {
    if (!map.id.startsWith("fs_") || (!(map.encounterTable?.length) && !(map.encounterRate ?? 0) && !(map.troopIds?.length))) continue;
    exec(project, "set_encounter_table", { mapId: map.id, entries: [], encounterRate: 0 });
  }
  // 보이는 적은 더 멀리서(7칸) 알아보고, 발견 직후 3칸을 주인공 걷기와 같은 빠르기로 덮친다 — 계속 걸으면 피할 수 있다.
  // 이 일괄 조율은 1막 기본값이다. 추격 박자(chaseStepMs)를 직접 정한 적이 있는 맵(2막 detection·탑·추격 장면이 맵마다 정한
  // 알아채기·덮치기)은 건너뛴다 — 예전에는 모든 맵을 덮어 2막 프로필(도깨비 매복 시야 12·35ms/칸, 기사·늑대·탑 수호자)이 전부
  // 시야 7·느린 덮치기로 돌아갔다(2026-10-30 실측: 굽힌 판의 2막 추격 적 중 chaseStepMs 가 남은 것은 B4 추격 장면 둘뿐).
  const authoredChase = (map: GameMap): boolean => map.events.some((e) => (e.pages ?? []).some((pg) => pg.movement?.type === "chase" && pg.movement.chaseStepMs !== undefined));
  exec(project, "tune_field_enemies", { mapIds: Object.values(project.maps).filter((m) => !authoredChase(m)).map((m) => m.id),
    sightRange: 7, vision: "cone", pace: "fast", lungeSteps: 3, lungeSpeed: 6, approachStyle: "auto" });
  exec(project, "set_project_settings", { battle: { allowAutoBattle: false, clearStatesAfterBattle: true }, saveAccess: "savePoints" });
  // 마을 세이브 포인트 — 광장 분수 곁 별빛 결정(사당 제단·지하 4층 푸른 결정과 같은 결정 모양).
  exec(project, "place_savepoint", { mapId: "fs_hub", x: FS_HUB_SAVE_STONE.x, y: FS_HUB_SAVE_STONE.y, id: "ev_fs_hub_savepoint", name: "별빛 기록석", mode: "slot",
    objectId: SAVE_CRYSTAL_KIT, prompt: SAVE_PROMPT, sparkleRadius: 2 });
  // 첫 저장 지점이다 — 네 방향 가운데 둘은 열려 있어야 한다(QA 2026-11-14 minor 10: 군중과 덤불에 둘러싸여 다가갈 칸이 좁았다).
  { const open = openSidesOfHubSaveStone(project);
    if (open.length < 2) throw new Error(`[fallen-star] 광장 기록석 둘레가 막혔다 — 열린 칸 ${open.length}곳(${open.map((c) => `${c.x},${c.y}`).join(" ")})`); }
  // 세 세이브 포인트(마을·숲 사당·지하 4층)는 같은 모습이다 — 받침 위 수정 덩이(빛 3장면), 다가가면 반짝임, 「기록하시겠습니까?」.
  exec(project, "stamp_object", { objectId: SAVE_CRYSTAL_KIT, mapId: "fs_vault_b4", x: 10, y: 26 });
  for (const [mapId, eventId] of [["fs_vault_b4", "ev_fs_b4_crystal"], ["fs_forest_shrine", "ev_fs_forest_shrine_rest"]] as const) {
    const page = project.maps[mapId]?.events.find((event) => event.id === eventId)?.pages?.[0];
    if (page) page.nearSparkle = { radius: 2 };
  }
  // 세 결정 모두 늘 빛난다(page.glow — place_savepoint 기본). 지하 4층 결정은 손으로 만든 이벤트라 직접 켠다(그림은 위 칸 받침 수정).
  for (const mapId of ["fs_hub", "fs_vault_b4"]) {
    const map = project.maps[mapId];
    if (map) map.events = map.events.filter((event) => event.id !== `ev_${mapId}_save_glow`);
  }
  const b4Crystal = project.maps.fs_vault_b4?.events.find((event) => event.id === "ev_fs_b4_crystal")?.pages?.[0];
  if (b4Crystal) b4Crystal.glow = { radius: 2, offsetY: -0.5 };
}

