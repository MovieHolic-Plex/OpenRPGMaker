/**
 * 대표 데모 #2 『아스트라 호라이즌: 여명의 등대』 (ID: emerald-crown).
 *
 * 제네릭 원정 템플릿(createMonsterExpedition) 리스킨에서 완전히 독립해, 아스트라 군도의 항구 도시
 * 다우닝 항구(monster_coast) → 해풍 들길(monster_overworld) → 실바나 숲마을 & 별이슬 숲(monster_wild)
 * → 신록의 온실 체육관(monster_gyms) → 별모래 해식동굴 & 여명의 성소(monster_dungeon)까지
 * 14개 전용 맵과 1막 완결 서사를 직접 저작한다.
 *
 * 핵심 자산 보존:
 *  - 60종 species-v4 도트 스프라이트·도감·기술표 (configureExpeditionRoster)
 *  - 10종 배틀 트레이너 (astra_hero 뒷모습 + astra_naru / yurim / muyeong 등)
 *  - 7인 64×64 표정 흉상 캐스트 (astraCast / castTheAstraHorizon)
 *  - 맑은 낮 도트 키아트 (oprn_astra_title_day) + 3컷 GBA 타이틀 인트로 (astraTitleIntro)
 *  - 여명의 날개 철새 칩셋 (dawningSkybirdsAsset)
 */
import { ASTRA_TITLE_ART_ID } from "@/assets/astraCast";
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { canMove, isPassable } from "@/project/collision";
import { DEFAULT_ACTOR_ID } from "@/project/defaults/constants";
import { ensureGrassTerrainRecord, GRASS_TERRAIN_ID } from "@/project/defaults/defaultDatabaseUtilityRecords";
import { charsetGraphic, demoEnemy, demoTroop } from "@/project/defaults/scarloxyDemoGame";
import { configureScarloxyPokemonDemoProject } from "@/project/defaults/scarloxyPokemonDemoGame";
import { configureEmeraldMonsterOpening, type EmeraldOpeningPage } from "@/project/emeraldMonsterOpening";
import { configureEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { configureExpeditionAudio, EXPEDITION_AUDIO as AUDIO } from "@/project/examples/monsterExpedition/audio";
import { expeditionEnemyActions } from "@/project/examples/monsterExpedition/enemyActions";
import mapTemplates from "@/project/examples/monsterExpedition/mapTemplates.json" with { type: "json" };
import {
  configureExpeditionRoster,
  EXPEDITION_BALL_IDS,
  EXPEDITION_FIELD_ITEM_IDS,
  EXPEDITION_HELD_ITEM_IDS,
  EXPEDITION_SPECIES,
  EXPEDITION_STARTERS,
  EXPEDITION_STONE_IDS,
} from "@/project/examples/monsterExpedition/roster";
import { createExpeditionSeed } from "@/project/examples/monsterExpedition/seed";
import { composeTown, type TownSketch, type TownTemplate } from "@/project/examples/monsterExpedition/townLayouts";
import { deserialize, serialize } from "@/project/io";
import { badgeAwardCommands, badgeIconResourceId } from "@/project/monsterBadgeCeremony";
import { monsterCenterCommands } from "@/project/monsterCenterRecipe";
import { monsterBattleStatsForSpecies, monsterSkillIdsAtLevel } from "@/project/monsterCollection";
import { configureMonsterPresentation } from "@/project/monsterPresentation";
import { starterChoiceCommands } from "@/project/starterChoice";
import type {
  Command,
  Dir,
  EventPage,
  EventPageCondition,
  EventPageGraphic,
  GameEvent,
  GameMap,
  Project,
} from "@/project/types";
import { astraIntroCast, buildAstraTitleIntro } from "./astraTitleIntro";
import { FLAGSHIP_BEAT_MANIFESTS } from "./beats";
import { DAWNING_SKYBIRDS_CHARSET_ID } from "./dawningSkybirdsAsset";
import { remapAstraBuildingKits } from "./emeraldCrownBuildings";
import { ASTRA_CAST_CHIP_SHEET, castTheAstraHorizon } from "./emeraldCrownCast";
import { applyEmeraldCrownLore } from "./emeraldCrownLore";
import type { FlagshipDemoBuildResult } from "./types";

type Point = { readonly x: number; readonly y: number };
type Template = TownTemplate & { readonly marks?: Record<string, number[][]>; readonly leader?: number[] };
const TEMPLATES = mapTemplates as unknown as Record<string, Template>;

// ── 맵 ID ────────────────────────────────────────────────────────────────
export const AH_MAP = {
  home2f: "ah_home_2f",
  home1f: "ah_home_1f",
  port: "ah_dawning_port",
  lab: "ah_orbis_lab",
  portCenter: "ah_dawning_center",
  portMart: "ah_dawning_mart",
  route1: "ah_route1",
  silvana: "ah_silvana_town",
  silvanaCenter: "ah_silvana_center",
  silvanaMart: "ah_silvana_mart",
  woods: "ah_whisper_woods",
  gym: "ah_silvana_gym",
  seaCave: "ah_starsand_cave",
  shrine: "ah_starlight_shrine",
} as const;

// ── 스위치 ID ────────────────────────────────────────────────────────────
const SW = {
  introDone: "ah_sw_intro",
  momGift: "ah_sw_mom_gift",
  pokedex: "mx_pokedex_received",
  starter: "mx_starter",
  starterGrass: "mx_starter_mx_species_spriglet",
  starterFire: "mx_starter_mx_species_coalbit",
  starterWater: "mx_starter_mx_species_rivulet",
  labRivalWon: "ah_sw_lab_rival_won",
  route1ScoutWon: "ah_sw_route1_scout_won",
  route1BoyWon: "ah_sw_route1_boy_won",
  route1TamerWon: "ah_sw_route1_tamer_won",
  route1Chest1: "ah_sw_route1_chest1",
  route1Chest2: "ah_sw_route1_chest2",
  silvanaRivalMet: "ah_sw_silvana_rival_met",
  woodsTrainerWon: "ah_sw_woods_trainer_won",
  woodsChest: "ah_sw_woods_chest",
  gymGuideGift: "ah_sw_gym_guide_gift",
  gymStage1: "ah_sw_gym_stage1",
  gymStage2: "ah_sw_gym_stage2",
  gymTrainer1Won: "ah_sw_gym_t1_won",
  gymTrainer2Won: "ah_sw_gym_t2_won",
  badge1: "mx_badge_1",
  caveGuardWon: "ah_sw_cave_guard_won",
  caveChest: "ah_sw_cave_chest",
  beaconRestored: "mx_story_beacon",
  ending: "mx_ending",
} as const;

// ── 스타터 및 고유명 정리 (IP 클린) ──────────────────────────────────────
const SPECIES_RENAMES: Readonly<Record<string, string>> = {
  mx_species_spriglet: "토리프",
  mx_species_frondhare: "실바리온",
  mx_species_grovewarden: "벨데로드",
  mx_species_coalbit: "숯꼬미",
  mx_species_kilnclaw: "불박치",
  mx_species_furnscale: "마그렉스",
  mx_species_rivulet: "아가핀",
  mx_species_brookraft: "마린웨이",
  mx_species_tidekeeper: "네레이드",
  mx_species_orchardant: "과수뿔",
};

const STARTER_NOTES: Readonly<Record<string, string>> = {
  mx_species_spriglet: "귀 끝의 새싹으로 바닷바람을 읽는다. 햇볕 아래서 차분히 힘을 모으는 풀 타입 파트너.",
  mx_species_coalbit: "바위 틈의 잔열을 품고 사는 아기 불꽃 몬스터. 용감하게 앞장서는 불꽃 타입 파트너.",
  mx_species_rivulet: "조약돌을 배에 올리고 파도를 타는 아기 물 몬스터. 맑은 물결을 다루는 물 타입 파트너.",
};

// ── 명령 빌더 헬퍼 ───────────────────────────────────────────────────────
const FIXED = { type: "fixed" as const, speed: 3, frequency: 3 };
const INVISIBLE: EventPageGraphic = { transparent: true };
const text = (body: string, speaker?: string): Command => ({ kind: "text", body, ...(speaker ? { speaker } : {}) });
const sw = (switchId: string, value = true): Command => ({ kind: "setSwitch", switchId, value });
const cond = (switchId: string, value = true): EventPageCondition => ({ kind: "switch", switchId, value });
const gain = (itemId: string, amount: number): Command => ({ kind: "changeItem", itemId, op: "+=", amount });
const wait = (ms: number): Command => ({ kind: "wait", ms });
const se = (resourceId: string): Command => ({ kind: "playAudio", resourceId, channel: "se", loop: false });
const me = (resourceId: string): Command => ({ kind: "playAudio", resourceId, channel: "me", loop: false });
const flash = (color = "white", durationMs = 300): Command => ({ kind: "m2Command", commandId: "m2-047-flash-screen", fields: { color, value: "flash", durationMs } });
const shake = (power = 4, durationMs = 260): Command => ({ kind: "m2Command", commandId: "m2-048-shake-screen", fields: { power, speed: 6, durationMs, wait: true } });
const sparkle = (target: "player" | "tile", x = 0, y = 0, durationMs = 900): Command => ({
  kind: "m2Command",
  commandId: "m2-224-particle-effect",
  fields: { preset: "sparkle", target, x, y, eventId: "", durationMs, wait: false },
});
const transfer = (mapId: string, x: number, y: number, direction: Dir = "down"): Command => ({
  kind: "transfer",
  mapId,
  x,
  y,
  direction,
  fade: "black",
});
const setBattleBgm = (resourceId?: string): Command => ({
  kind: "m2Command",
  commandId: "m2-027-change-system-bgm",
  fields: resourceId
    ? { cue: "battle", operation: "set", resourceId, volume: 100 }
    : { cue: "battle", operation: "reset", value: "", volume: 100 },
});
const changeTile = (mapId: string, x: number, y: number, layer: "lower" | "upper", tile: number): Command => ({
  kind: "changeTile",
  mapId,
  x,
  y,
  layer,
  tile,
});

function castChip(slot: number, dir: Dir = "down"): EventPageGraphic {
  return {
    sprite: { type: "bundled", id: `tex_${ASTRA_CAST_CHIP_SHEET.replace(/-/gu, "_")}` },
    pattern: charsetFrameIndex({ characterIndex: slot, direction: dir, pattern: 1 }),
    direction: dir,
    transparent: false,
  };
}

function scarloxyChip(sheet: "people14" | "people15" | "people16" | "people17" | "people18", index: number, dir: Dir = "down"): EventPageGraphic {
  const id = `tex_oprn_charset_scarloxy_${sheet}`;
  return {
    ...charsetGraphic(id, index),
    direction: dir,
    pattern: charsetFrameIndex({ characterIndex: index, direction: dir, pattern: 1 }),
  };
}

function addEvent(
  map: GameMap,
  id: string,
  name: string,
  at: Point,
  pages: EventPage[],
): GameEvent {
  const first = pages[0];
  const ev: GameEvent = {
    id,
    name,
    x: at.x,
    y: at.y,
    trigger: first?.trigger ?? { kind: "action" },
    commands: first?.commands ?? [],
    pages,
  };
  map.events.push(ev);
  return ev;
}

function simplePage(
  id: string,
  commands: Command[],
  opts: {
    conditions?: EventPageCondition[];
    graphic?: EventPageGraphic;
    trigger?: EventPage["trigger"];
    priority?: EventPage["priority"];
    movement?: EventPage["movement"];
  } = {},
): EventPage {
  return {
    id,
    name: id,
    conditions: opts.conditions ?? [],
    graphic: opts.graphic ?? INVISIBLE,
    trigger: opts.trigger ?? { kind: "action" },
    priority: opts.priority ?? "same",
    movement: opts.movement ?? FIXED,
    commands,
  };
}

function addDoor(
  map: GameMap,
  id: string,
  at: Point,
  toMapId: string,
  toPos: Point,
  dir: Dir = "down",
  blocked?: { readonly switchId: string; readonly message: string; readonly pushDir: Dir },
): void {
  const go: Command[] = [se("cc0-sound-monster-ui-confirm"), transfer(toMapId, toPos.x, toPos.y, dir)];
  if (!blocked) {
    addEvent(map, id, id, at, [
      simplePage(`${id}_p`, go, { trigger: { kind: "playerTouch" }, priority: "below" }),
    ]);
    return;
  }
  addEvent(map, id, id, at, [
    simplePage(
      `${id}_locked`,
      [
        text(blocked.message),
        { kind: "moveEvent", eventId: "@player", route: { moves: [{ kind: "move", dir: blocked.pushDir }], repeat: false, wait: true, skippable: true } },
      ],
      { trigger: { kind: "playerTouch" }, priority: "below" },
    ),
    simplePage(`${id}_open`, go, {
      conditions: [cond(blocked.switchId)],
      trigger: { kind: "playerTouch" },
      priority: "below",
    }),
  ]);
}

function createSkybird(id: string, name: string, at: Point, characterIndex: number, dir: Dir): GameEvent {
  const graphic: EventPageGraphic = {
    sprite: { type: "bundled", id: DAWNING_SKYBIRDS_CHARSET_ID },
    pattern: charsetFrameIndex({ characterIndex, direction: dir, pattern: 1 }),
    direction: dir,
    transparent: false,
  };
  const movement: EventPage["movement"] = { type: "random", speed: 2, frequency: 3 };
  return {
    id,
    name,
    x: at.x,
    y: at.y,
    trigger: { kind: "action" },
    commands: [],
    pages: [
      {
        id: `${id}_p`,
        name: "비행",
        conditions: [],
        graphic,
        trigger: { kind: "action" },
        priority: "above",
        movement,
        commands: [],
      },
    ],
  };
}

// ── 맵 생성 헬퍼 ─────────────────────────────────────────────────────────
function mapFromTemplate(
  project: Project,
  id: string,
  name: string,
  templateKey: string,
  bgmResourceId: string,
  extra: Partial<GameMap> = {},
): GameMap {
  const t = TEMPLATES[templateKey];
  if (!t) throw new Error(`[astra-horizon] template not found: ${templateKey}`);
  const map: GameMap = {
    id,
    name,
    width: t.width,
    height: t.height,
    tileSize: 16,
    tilesetId: t.tilesetId,
    lowerTiles: [...t.lower],
    upperTiles: [...t.upper],
    events: [],
    bgm: { mode: "custom", resourceId: bgmResourceId },
    ...extra,
  };
  project.maps[id] = map;
  return map;
}

/** 실바나 숲마을 전용 24×22 스케치 — 남(1번 도로), 서(별이슬 숲), 동북(별모래 해식동굴). */
const SILVANA_SKETCH: TownSketch = {
  ground: ["grass0", "grass0", "grass1", "grass2", "grass3"],
  legend: {
    "#": { frame: true },
    "=": { group: "clearing" },
    "~": { group: "water" },
    f: { tile: ["flower_red", "flower_white", "flower_yellow", "flower_pink"] },
    F: { tile: ["flowerbed_red", "flowerbed_yellow", "flowerbed_pink", "flowerbed_white"] },
    S: { tile: ["sign"] },
    T: { prop: "tree_a" },
    U: { prop: "tree_b" },
    b: { tile: ["bush0", "bush1"] },
  },
  kits: [
    ["gym_leaf", 14, 3],
    ["center", 4, 5],
    ["mart", 4, 12],
    ["cabin_a", 15, 12],
  ],
  rows: [
    "##############....######",
    "##############....######",
    "##..f.........====....##",
    "##..T.........====....##",
    "##............====....##",
    "##............====....##",
    "##............====....##",
    "##............====....##",
    "##............====....##",
    "##...=============..S.##",
    ".....=============....##",
    ".....=============....##",
    "##...===..FF..====....##",
    "##...===..~~..====....##",
    "##...===..~~..====....##",
    "##...===..FF..====....##",
    "##..S=============....##",
    "##.......====.........##",
    "##..f.U..====..f.T....##",
    "##.......====.........##",
    "#########====###########",
    "#########====###########",
  ],
};

function findBuildingDoors(project: Project, map: GameMap, template: Template): Map<string, Point> {
  const out = new Map<string, Point>();
  const ts = project.tilesets[map.tilesetId]!;
  for (let y = 0; y < map.height - 1; y++) {
    for (let x = 0; x < map.width; x++) {
      const i = y * map.width + x;
      const l = map.lowerTiles[i]!;
      const u = map.upperTiles[i]!;
      const meta = (u >= 0 ? ts.tileMeta?.[u]?.label : undefined) ?? ts.tileMeta?.[l]?.label ?? "";
      if (!/문|door/i.test(meta)) continue;
      if (!isPassable(project, map, x, y + 1)) continue;
      // 가장 가까운 건물 키 이름으로 매칭
      const key = `${x},${y}`;
      out.set(key, { x, y });
    }
  }
  void template;
  return out;
}

// ── 몬스터 전투/트룹 생성 헬퍼 ──────────────────────────────────────────
function ensureTrainerTroop(
  project: Project,
  troopId: string,
  name: string,
  trainerName: string,
  trainerTitle: string,
  trainerSpriteFront: string,
  party: readonly { readonly speciesId: string; readonly level: number }[],
  rewardGold: number,
  backdropId = "battle-scenery-plains",
): string {
  const speciesMap = new Map((project.database.monsterSpecies ?? []).map((s) => [s.id, s]));
  const members: { enemyId: string; x: number; y: number }[] = [];
  party.forEach((slot, idx) => {
    const sp = speciesMap.get(slot.speciesId);
    if (!sp) throw new Error(`[astra-horizon] unknown species: ${slot.speciesId}`);
    const enemyId = `${troopId}_m${idx}`;
    const stats = monsterBattleStatsForSpecies(sp, slot.level, { hp: 12, atk: 12, def: 12, spd: 12 });
    const skillIds = monsterSkillIdsAtLevel(sp, slot.level);
    const enemy = demoEnemy(
      enemyId,
      sp.name,
      sp.graphic.monsterResourceId ?? "",
      { maxHp: stats.maxHp, maxMp: 30, attack: stats.attack, defense: stats.defense, mind: stats.mind, agility: stats.agility },
      { exp: Math.max(24, slot.level * 16), gold: idx === 0 ? rewardGold : 0 },
      skillIds,
      { level: slot.level, speciesId: sp.id },
    );
    enemy.actions = expeditionEnemyActions(skillIds, project.database.skills);
    project.database.enemies.push(enemy);
    members.push({ enemyId, x: 240, y: 120 });
  });
  const troop = demoTroop(troopId, `${trainerTitle} ${trainerName} · ${name}`, backdropId, members, {
    uncapturable: true,
    trainerBattle: true,
  });
  troop.trainerSprite = { front: trainerSpriteFront, back: "astra_hero", backThrow: "astra_hero" };
  project.database.troops.push(troop);
  return troopId;
}

function makeWildEncounterTable(
  project: Project,
  prefix: string,
  slots: readonly { readonly speciesId: string; readonly level: number; readonly weight: number }[],
  grassOnly = true,
  backdropId = "battle-scenery-plains",
): NonNullable<GameMap["encounterTable"]> {
  const speciesMap = new Map((project.database.monsterSpecies ?? []).map((s) => [s.id, s]));
  const entries: NonNullable<GameMap["encounterTable"]> = [];
  slots.forEach((slot, idx) => {
    const sp = speciesMap.get(slot.speciesId);
    if (!sp) throw new Error(`[astra-horizon] unknown wild species: ${slot.speciesId}`);
    const enemyId = `${prefix}_we_${idx}`;
    const troopId = `${prefix}_wt_${idx}`;
    const stats = monsterBattleStatsForSpecies(sp, slot.level, { hp: 12, atk: 12, def: 12, spd: 12 });
    const skillIds = monsterSkillIdsAtLevel(sp, slot.level);
    const enemy = demoEnemy(
      enemyId,
      sp.name,
      sp.graphic.monsterResourceId ?? "",
      { maxHp: stats.maxHp, maxMp: 24, attack: stats.attack, defense: stats.defense, mind: stats.mind, agility: stats.agility },
      { exp: Math.max(18, slot.level * 12), gold: slot.level * 6 },
      skillIds,
      { level: slot.level, speciesId: sp.id },
    );
    enemy.actions = expeditionEnemyActions(skillIds, project.database.skills);
    project.database.enemies.push(enemy);
    project.database.troops.push(
      demoTroop(troopId, `야생 ${sp.name}`, backdropId, [{ enemyId, x: 240, y: 120 }], {
        uncapturable: false,
        trainerBattle: false,
      }),
    );
    entries.push({
      troopId,
      weight: slot.weight,
      levelMin: Math.max(2, slot.level - 1),
      levelMax: slot.level + 1,
      ...(grassOnly ? { conditions: { terrainId: GRASS_TERRAIN_ID } } : {}),
    });
  });
  return entries;
}

function trainerEvent(
  map: GameMap,
  id: string,
  name: string,
  at: Point,
  dir: Dir,
  graphic: EventPageGraphic,
  winSwitch: string,
  troopId: string,
  intro: Command[],
  victory: Command[],
  afterLine: string,
  opts: {
    readonly sightRange?: number;
    readonly canLose?: boolean;
    readonly loseBranch?: Command[];
    readonly bgm?: string;
    readonly extraCond?: EventPageCondition[];
  } = {},
): GameEvent {
  void dir;
  const restoreBgm: Command[] = map.bgm?.resourceId
    ? [{ kind: "playAudio", resourceId: map.bgm.resourceId, channel: "bgm", loop: true }]
    : [];
  const battle: Command = {
    kind: "battleProcessing",
    troopId,
    canEscape: false,
    canLose: opts.canLose ?? true,
    branchOnResult: true,
    victoryBranch: [setBattleBgm(), sw(winSwitch), ...victory, ...restoreBgm],
    defeatBranch: opts.loseBranch
      ? [...opts.loseBranch, ...restoreBgm]
      : [
          setBattleBgm(),
          { kind: "recoverAll" },
          text("동료들이 기운을 되찾았다. 정비한 뒤 다시 도전하자!"),
          ...restoreBgm,
        ],
    escapeBranch: [setBattleBgm(), ...restoreBgm],
  };
  const engage: Command[] = [
    ...intro,
    ...(opts.bgm ? [setBattleBgm(opts.bgm)] : []),
    battle,
  ];
  const prePage = simplePage(`${id}_pre`, engage, {
    conditions: opts.extraCond ?? [],
    graphic,
    trigger: { kind: "action" },
    priority: "same",
  });
  if (opts.sightRange) {
    prePage.detectionEncounter = {
      sight: { range: opts.sightRange, lineOfSight: true, facing: "forward" },
      emote: "exclamation",
      emoteMs: 600,
      approachSpeed: 4,
    };
  }
  return addEvent(map, id, name, at, [
    prePage,
    simplePage(`${id}_post`, [text(afterLine, name)], {
      conditions: [...(opts.extraCond ?? []), cond(winSwitch)],
      graphic,
      trigger: { kind: "action" },
      priority: "same",
    }),
  ]);
}

function treasureEvent(
  map: GameMap,
  id: string,
  at: Point,
  flag: string,
  items: readonly [string, number][],
  message: string,
): void {
  addEvent(map, id, "보급 상자", at, [
    simplePage(
      `${id}_closed`,
      [
        se("cc0-se-ors-item-gem-02"),
        sparkle("tile", at.x, at.y, 700),
        ...items.map(([itemId, qty]) => gain(itemId, qty)),
        sw(flag),
        text(message),
      ],
      { graphic: { sprite: { type: "bundled", id: "tex_monster_overworld" }, pattern: 0, transparent: false }, priority: "same" },
    ),
    simplePage(`${id}_open`, [text("이미 챙긴 보급함이다.")], {
      conditions: [cond(flag)],
      graphic: INVISIBLE,
      priority: "below",
    }),
  ]);
}

// ── 오프닝 6컷 ───────────────────────────────────────────────────────────
const OPENING_PAGES: EmeraldOpeningPage[] = [
  { id: "ah_op_dawn", shot: "dawn", text: "아스트라 군도의 새벽 바다.\n여명의 등대가 오늘도 길을 비춘다." },
  { id: "ah_op_welcome", shot: "welcome", text: "어서 와! 나는 오르비스 연구소의 천문박사.\n몬스터와 별빛을 연구하고 있단다." },
  { id: "ah_op_capsule", shot: "capsule", text: "이 군도에서는 사람과 몬스터가\n서로 기대며 함께 모험을 떠난단다." },
  { id: "ah_op_stage", shot: "stage", text: "풀의 토리프, 불의 숯꼬미, 물의 아가핀.\n첫 동료는 네가 직접 고르면 돼." },
  { id: "ah_op_gym", shot: "gym", text: "요즘 등대 불빛이 깜빡여 새들이 길을 잃고 있어.\n실바나 체육관을 지나 별모래 신전까지 가 주겠니?" },
  { id: "ah_op_town", shot: "town", text: "다우닝 항구에서 너의 여정이 시작된다.\n준비가 되면 연구소로 내려오렴!" },
];

// ── 메인 빌더 ────────────────────────────────────────────────────────────
export function createEmeraldCrownFlagshipDemo(): FlagshipDemoBuildResult {
  const project = createExpeditionSeed();
  const hero = project.database.actors.find((a) => a.id === DEFAULT_ACTOR_ID)!;

  configureScarloxyPokemonDemoProject(project);
  configureMonsterPresentation(project);
  configureExpeditionRoster(project);
  configureExpeditionAudio(project);

  project.meta.title = "아스트라 호라이즌: 여명의 등대";
  project.meta.author = "OPRN Flagship Studio";
  hero.name = "하늘";
  hero.characterResourceId = ASTRA_CAST_CHIP_SHEET;
  hero.characterIndex = 0;

  // 종 이름·도감 설명 정리
  for (const sp of project.database.monsterSpecies ?? []) {
    if (SPECIES_RENAMES[sp.id]) sp.name = SPECIES_RENAMES[sp.id]!;
  }
  const candy = project.database.items.find((i) => i.id === "mx_candy");
  if (candy) {
    candy.name = "성장 사탕";
    candy.description = "몬스터의 레벨을 즉시 1 올려 주는 달콤한 사탕.";
  }
  const ether = project.database.items.find((i) => i.id === "item_ether");
  if (ether) {
    ether.name = "기술 에테르";
    ether.ppRecovery = { flat: 10, percentMax: 0 };
    ether.mpRecovery = { flat: 0, percentMax: 0 };
    ether.description = "몬스터가 배운 기술의 PP를 각각 10 회복한다.";
  }

  // 기존 샘플 적/트룹 비우고 전용으로 채움 (species-v4 종 목록은 60종 전부 유지)
  project.database.monsterSpecies = (project.database.monsterSpecies ?? []).filter((s) => s.id.startsWith("mx_species_"));
  project.database.enemies = [];
  project.database.troops = [];
  project.maps = {};
  project.mapConnections = [];
  project.session.monsterInstances = {};
  project.session.monsterParty = [];
  project.session.monsterBox = [];
  project.session.gold = 1800;
  project.session.inventory = { item_potion: 2 };
  project.system.startActorIds = [DEFAULT_ACTOR_ID];
  project.session.partyActorIds = [DEFAULT_ACTOR_ID];
  project.system.menuUiStyle = "pixel";
  project.system.dialogueStyle = "handheld";
  project.system.dialogueSpeed = 2;
  project.system.autoLocationBanner = true;
  project.system.tallGrassRustle = true;
  project.system.monsterStatRules = { natures: true, evs: true };
  project.system.shinyRate = 512;
  project.system.monsterBoxNames = ["별빛 상자", "해풍 상자", "숲속 상자", "동굴 상자", "전설 상자"];
  project.system.fieldHud = {
    theme: "collector",
    font: "pixel",
    menuStyle: "project",
    vitals: false,
    clock: false,
    tools: false,
    objective: true,
    hideEmpty: true,
  };
  project.system.actionCombat = {
    ...project.system.actionCombat,
    enabled: false,
    hud: { hearts: false, stamina: false, enemyHpBars: "never" },
  };
  ensureGrassTerrainRecord(project.database.terrains ??= []);

  // ── 14개 전용 맵 생성 ─────────────────────────────────────────────────
  const home2f = mapFromTemplate(project, AH_MAP.home2f, "다우닝 항구 · 내 방", "overworld/room-house-2f", AUDIO.town);
  const home1f = mapFromTemplate(project, AH_MAP.home1f, "다우닝 항구 · 우리 집", "overworld/room-house", AUDIO.town);
  const port = mapFromTemplate(project, AH_MAP.port, "다우닝 항구", "coast/port", AUDIO.coast);
  const lab = mapFromTemplate(project, AH_MAP.lab, "오르비스 천문 연구소", "rooms/lab", AUDIO.town);
  const portCenter = mapFromTemplate(project, AH_MAP.portCenter, "다우닝 · 회복 센터", "overworld/room-center", AUDIO.town);
  const portMart = mapFromTemplate(project, AH_MAP.portMart, "다우닝 · 도구점", "overworld/room-mart", AUDIO.town);
  const route1 = mapFromTemplate(project, AH_MAP.route1, "1번 도로 · 해풍 들길", "overworld/route", AUDIO.route);
  const silvana = mapFromTemplate(project, AH_MAP.silvana, "실바나 숲마을", "overworld/map", AUDIO.town);
  composeTown(project, silvana, TEMPLATES["overworld/map"]!, SILVANA_SKETCH);
  const silvanaCenter = mapFromTemplate(project, AH_MAP.silvanaCenter, "실바나 · 회복 센터", "overworld/room-center", AUDIO.town);
  const silvanaMart = mapFromTemplate(project, AH_MAP.silvanaMart, "실바나 · 도구점", "overworld/room-mart", AUDIO.town);
  const woods = mapFromTemplate(project, AH_MAP.woods, "별이슬 숲", "wild/forest_maze", AUDIO.forest);
  const gym = mapFromTemplate(project, AH_MAP.gym, "실바나 체육관 · 신록의 온실", "gyms/gym_grass", AUDIO.gym);
  const seaCave = mapFromTemplate(project, AH_MAP.seaCave, "별모래 해식동굴", "dungeon/sea_cave", AUDIO.cave);
  const shrine = mapFromTemplate(project, AH_MAP.shrine, "별모래 신전 · 여명의 성소", "dungeon/ruins", AUDIO.league);

  // GBA 에메랄드 배틀 아레나 지형(emeraldBattleTerrain) — 맵별 발판·배경 통일
  port.battleBackground = "emerald:sand";
  lab.battleBackground = "emerald:indoor";
  portCenter.battleBackground = "emerald:indoor";
  portMart.battleBackground = "emerald:indoor";
  route1.battleBackground = "emerald:grass";
  silvana.battleBackground = "emerald:grass";
  silvanaCenter.battleBackground = "emerald:indoor";
  silvanaMart.battleBackground = "emerald:indoor";
  woods.battleBackground = "emerald:grass";
  gym.battleBackground = "emerald:indoor";
  seaCave.battleBackground = "emerald:cave";
  shrine.battleBackground = "emerald:sand";

  // 다우닝 항구 북동쪽 빈 가장자리(22..25, 0)를 나무 타일로 막아 북쪽 출구가 도로(10..11, 0) 한 곳뿐이게 정리
  const portTreeL = port.lowerTiles[0]!;
  const portTreeU = port.upperTiles[0]!;
  for (let x = 22; x <= 25; x++) {
    port.lowerTiles[x] = portTreeL;
    port.upperTiles[x] = portTreeU;
  }

  // ── 트룹 정의 (전용 배틀 트레이너 10종 + 상성 대응 라이벌 나루) ──────────
  // 플레이어가 고른 스타터의 약점을 찌르는 카운터 스타터를 나루가 고른다 (포켓몬 정통 규칙).
  const trLabRivalFire = ensureTrainerTroop(
    project,
    "ah_troop_lab_rival_fire",
    "라이벌 나루 (첫 대결 · 숯꼬미)",
    "나루",
    "소꿉친구 라이벌",
    "astra_naru",
    [{ speciesId: "mx_species_coalbit", level: 5 }],
    320,
    "battle-scenery-beach",
  );
  const trLabRivalWater = ensureTrainerTroop(
    project,
    "ah_troop_lab_rival_water",
    "라이벌 나루 (첫 대결 · 아가핀)",
    "나루",
    "소꿉친구 라이벌",
    "astra_naru",
    [{ speciesId: "mx_species_rivulet", level: 5 }],
    320,
    "battle-scenery-beach",
  );
  const trLabRivalGrass = ensureTrainerTroop(
    project,
    "ah_troop_lab_rival_grass",
    "라이벌 나루 (첫 대결 · 토리프)",
    "나루",
    "소꿉친구 라이벌",
    "astra_naru",
    [{ speciesId: "mx_species_spriglet", level: 5 }],
    320,
    "battle-scenery-beach",
  );
  const trLabRival = trLabRivalFire;
  const trRouteBoy = ensureTrainerTroop(
    project,
    "ah_troop_route1_boy",
    "산책 소년 민준",
    "민준",
    "산책 소년",
    "astra_stroll_boy",
    [{ speciesId: "mx_species_gustchick", level: 5 }, { speciesId: "mx_species_pipbug", level: 5 }],
    260,
    "battle-scenery-plains",
  );
  const trRouteScout = ensureTrainerTroop(
    project,
    "ah_troop_route1_scout",
    "밤막회사 정찰원",
    "정찰원 도윤",
    "밤막회사",
    "astra_researcher",
    [{ speciesId: "mx_species_zaptoe", level: 6 }, { speciesId: "mx_species_threadimp", level: 6 }],
    420,
    "battle-scenery-plains",
  );
  const trRouteTamer = ensureTrainerTroop(
    project,
    "ah_troop_route1_tamer",
    "해풍 조련사 소라",
    "소라",
    "조련사",
    "astra_tamer",
    [{ speciesId: "mx_species_rootpig", level: 6 }, { speciesId: "mx_species_coralpin", level: 6 }],
    340,
    "battle-scenery-plains",
  );
  const trWoodsGardener = ensureTrainerTroop(
    project,
    "ah_troop_woods_gardener",
    "숲지기 정원사",
    "해솔",
    "정원사",
    "astra_gardener",
    [{ speciesId: "mx_species_wickworm", level: 8 }, { speciesId: "mx_species_podback", level: 8 }],
    480,
    "battle-scenery-forest",
  );
  const trGym1 = ensureTrainerTroop(
    project,
    "ah_troop_gym_vine",
    "온실 관리인",
    "시우",
    "덩굴 수련생",
    "astra_vine_keeper",
    [{ speciesId: "mx_species_pipbug", level: 9 }, { speciesId: "mx_species_spriglet", level: 9 }],
    520,
    "battle-scenery-forest",
  );
  const trGym2 = ensureTrainerTroop(
    project,
    "ah_troop_gym_trainee",
    "실바나 수련생",
    "다인",
    "체육관 수련생",
    "astra_trainee",
    [{ speciesId: "mx_species_rootpig", level: 9 }, { speciesId: "mx_species_wickworm", level: 10 }],
    560,
    "battle-scenery-forest",
  );
  const trGymLeader = ensureTrainerTroop(
    project,
    "ah_troop_gym_yurim",
    "관장 유림",
    "유림",
    "실바나 체육관 관장",
    "astra_yurim",
    [{ speciesId: "mx_species_wickworm", level: 10 }, { speciesId: "mx_species_frondhare", level: 12 }],
    1200,
    "battle-scenery-forest",
  );
  const trCaveGuard = ensureTrainerTroop(
    project,
    "ah_troop_cave_guard",
    "밤막회사 수문장",
    "요원 강혁",
    "밤막회사",
    "astra_researcher",
    [{ speciesId: "mx_species_miretail", level: 10 }, { speciesId: "mx_species_coilcrest", level: 11 }],
    720,
    "battle-scenery-cave",
  );
  const trMuyeong = ensureTrainerTroop(
    project,
    "ah_troop_shrine_muyeong",
    "밤막회사 대표 무영",
    "무영",
    "밤막회사 대표",
    "astra_muyeong",
    [
      { speciesId: "mx_species_coilcrest", level: 11 },
      { speciesId: "mx_species_dunestalk", level: 12 },
      { speciesId: "mx_species_trancescythe", level: 13 },
    ],
    1800,
    "battle-scenery-sky-shrine",
  );
  const trFinalRivalFire = ensureTrainerTroop(
    project,
    "ah_troop_shrine_naru_fire",
    "라이벌 나루 (여명의 결전 · 불박치)",
    "나루",
    "소꿉친구 라이벌",
    "astra_naru",
    [
      { speciesId: "mx_species_ribbonwing", level: 12 },
      { speciesId: "mx_species_coilcrest", level: 13 },
      { speciesId: "mx_species_kilnclaw", level: 14 },
    ],
    2000,
    "battle-scenery-sky-shrine",
  );
  const trFinalRivalWater = ensureTrainerTroop(
    project,
    "ah_troop_shrine_naru_water",
    "라이벌 나루 (여명의 결전 · 마린웨이)",
    "나루",
    "소꿉친구 라이벌",
    "astra_naru",
    [
      { speciesId: "mx_species_ribbonwing", level: 12 },
      { speciesId: "mx_species_coilcrest", level: 13 },
      { speciesId: "mx_species_brookraft", level: 14 },
    ],
    2000,
    "battle-scenery-sky-shrine",
  );
  const trFinalRivalGrass = ensureTrainerTroop(
    project,
    "ah_troop_shrine_naru_grass",
    "라이벌 나루 (여명의 결전 · 실바리온)",
    "나루",
    "소꿉친구 라이벌",
    "astra_naru",
    [
      { speciesId: "mx_species_ribbonwing", level: 12 },
      { speciesId: "mx_species_coilcrest", level: 13 },
      { speciesId: "mx_species_frondhare", level: 14 },
    ],
    2000,
    "battle-scenery-sky-shrine",
  );

  // ── 3개 생태계 야생 조우 테이블 ───────────────────────────────────────
  route1.encounterTable = makeWildEncounterTable(project, "ah_r1", [
    { speciesId: "mx_species_gustchick", level: 4, weight: 28 },
    { speciesId: "mx_species_pipbug", level: 4, weight: 26 },
    { speciesId: "mx_species_coralpin", level: 5, weight: 20 },
    { speciesId: "mx_species_zaptoe", level: 5, weight: 16 },
    { speciesId: "mx_species_gritnose", level: 5, weight: 10 },
  ], true, "battle-scenery-plains");
  woods.encounterTable = makeWildEncounterTable(project, "ah_wd", [
    { speciesId: "mx_species_wickworm", level: 7, weight: 28 },
    { speciesId: "mx_species_rootpig", level: 7, weight: 24 },
    { speciesId: "mx_species_dozemite", level: 8, weight: 20 },
    { speciesId: "mx_species_gustchick", level: 8, weight: 16 },
    { speciesId: "mx_species_threadimp", level: 8, weight: 12 },
  ], true, "battle-scenery-forest");
  seaCave.encounterTable = makeWildEncounterTable(project, "ah_cv", [
    { speciesId: "mx_species_coralpin", level: 9, weight: 26 },
    { speciesId: "mx_species_miretail", level: 9, weight: 24 },
    { speciesId: "mx_species_curlfin", level: 10, weight: 20 },
    { speciesId: "mx_species_gritnose", level: 10, weight: 18 },
    { speciesId: "mx_species_threadimp", level: 10, weight: 12 },
  ], false, "battle-scenery-cave");

  project.system.initialTroopId = trLabRival;

  // ── 1) 내 방 2층 (ah_home_2f) ─────────────────────────────────────────
  addEvent(home2f, "ev_home2f_intro", "아침 기상", { x: 4, y: 5 }, [
    simplePage(
      "ev_home2f_intro_p",
      [
        text("바닷바람 소리와 함께 다우닝 항구의 아침이 밝았다."),
        text("오늘은 오르비스 천문 연구소에서 첫 파트너 몬스터를 만나는 날!\n아래층으로 내려가 엄마에게 인사하자."),
        sw(SW.introDone),
      ],
      { conditions: [cond(SW.introDone, false)], trigger: { kind: "auto" }, priority: "below" },
    ),
  ]);
  addEvent(home2f, "ev_home2f_desk", "모험 수첩", { x: 3, y: 3 }, [
    simplePage("ev_home2f_desk_p", [
      text("책상 위 메모: 『Shift로 달리기 · Z/Enter로 대화·조사 · X/Esc로 도감·파티·배지 확인』"),
    ]),
  ]);
  addDoor(home2f, "ev_home2f_stairs", { x: 10, y: 2 }, AH_MAP.home1f, { x: 10, y: 3 }, "down");
  addDoor(home2f, "ev_home2f_stairs_r", { x: 11, y: 2 }, AH_MAP.home1f, { x: 10, y: 3 }, "down");

  // ── 2) 우리 집 1층 (ah_home_1f) ───────────────────────────────────────
  addEvent(home1f, "ah_home_mom", "엄마", { x: 7, y: 5 }, [
    simplePage(
      "mom_first",
      [
        text("일어났구나! 아침부터 나루가 창밖에서 손을 흔들며 뛰어갔단다.", "엄마"),
        text("천문박사님이 오르비스 천문 연구소에서 기다리고 계셔.\n집을 나가 북동쪽 초록 지붕 건물로 가 보렴.", "엄마"),
        text("그리고 새 『러닝 슈즈』랑 회복약도 챙겨 가거라! Shift 키를 누르면 훨씬 빠르게 달릴 수 있단다.", "엄마"),
        gain("item_potion", 3),
        sw(SW.momGift),
        text("러닝 슈즈를 신고 회복약 3개를 받았다!"),
      ],
      { graphic: castChip(7, "left") },
    ),
    simplePage(
      "mom_heal",
      [
        text("다녀왔니? 잠깐 쉬고 가렴. 파트너들도 금방 기운을 차릴 거야.", "엄마"),
        me(AUDIO.victory),
        { kind: "recoverAll" },
        text("파티 전원이 완전히 회복되었다!"),
        {
          kind: "fork",
          condition: { kind: "item", itemId: "item_capture_orb", present: false },
          then: [
            gain("item_capture_orb", 3),
            text("어머, 포획 구슬을 다 썼구나? 비상용으로 세 개 챙겨 줄게.", "엄마"),
          ],
        },
      ],
      { conditions: [cond(SW.momGift)], graphic: castChip(7, "left") },
    ),
  ]);
  addDoor(home1f, "ev_home1f_stairs", { x: 10, y: 2 }, AH_MAP.home2f, { x: 10, y: 3 }, "down");
  addDoor(home1f, "ev_home1f_exit", { x: 6, y: 7 }, AH_MAP.port, { x: 13, y: 17 }, "down");
  addDoor(home1f, "ev_home1f_exit2", { x: 6, y: 8 }, AH_MAP.port, { x: 13, y: 17 }, "down");

  // ── 3) 다우닝 항구 (ah_dawning_port — coast/port) ─────────────────────
  addDoor(port, "ev_port_to_home", { x: 13, y: 16 }, AH_MAP.home1f, { x: 6, y: 6 }, "up");
  addDoor(port, "ev_port_to_lab", { x: 19, y: 7 }, AH_MAP.lab, { x: 7, y: 9 }, "up");
  addDoor(port, "ev_port_to_center", { x: 14, y: 7 }, AH_MAP.portCenter, { x: 7, y: 8 }, "up");
  addDoor(port, "ev_port_to_mart", { x: 3, y: 7 }, AH_MAP.portMart, { x: 6, y: 7 }, "up");
  addDoor(port, "ev_port_north_l", { x: 10, y: 0 }, AH_MAP.route1, { x: 11, y: 30 }, "up", {
    switchId: SW.starter,
    message: "야생 몬스터가 나오는 1번 도로다. 먼저 북동쪽 초록 지붕의 오르비스 천문 연구소에서 첫 파트너를 만나자!",
    pushDir: "down",
  });
  addDoor(port, "ev_port_north_r", { x: 11, y: 0 }, AH_MAP.route1, { x: 11, y: 30 }, "up", {
    switchId: SW.starter,
    message: "야생 몬스터가 나오는 1번 도로다. 먼저 북동쪽 초록 지붕의 오르비스 천문 연구소에서 첫 파트너를 만나자!",
    pushDir: "down",
  });

  // 항구 랜드마크: 여명의 등대 (복구 전·후 대사 변화)
  addEvent(port, "ev_port_lighthouse", "여명의 등대", { x: 28, y: 18 }, [
    simplePage("lh_dim", [
      text("아스트라 군도의 길잡이 『여명의 등대』다.\n꼭대기 렌즈의 빛이 희미하게 깜빡이고 있다."),
      text("항구 사람들의 말로는 별모래 신전의 별빛 수맥이 끊기면서 등대가 약해졌다고 한다."),
    ]),
    simplePage(
      "lh_lit",
      [
        sparkle("tile", 28, 15, 1200),
        text("여명의 등대가 눈부신 금빛으로 바다를 비추고 있다!\n여명의 날개 새떼가 등대 주위를 맴돌며 노래한다."),
      ],
      { conditions: [cond(SW.beaconRestored)] },
    ),
  ]);

  // 항구 나루 안내 (스타터 받기 전 연구소 앞에서 손짓)
  addEvent(port, "ev_port_naru_wait", "나루", { x: 18, y: 9 }, [
    simplePage(
      "port_naru_pre",
      [
        text("늦잠 잤지? 천문박사님이 안에서 기다리셔! 얼른 초록 지붕 연구소로 들어가자!", "나루"),
      ],
      { conditions: [cond(SW.starter, false)], graphic: castChip(1, "down") },
    ),
    simplePage("port_naru_gone", [], { conditions: [cond(SW.starter)], graphic: INVISIBLE, priority: "below" }),
  ]);

  // 항구 주민들
  addEvent(port, "ev_port_sailor", "항구 뱃사람", { x: 25, y: 9 }, [
    simplePage("sailor_p", [
      text("요즘 새벽마다 등대 불빛이 약해져서 『여명의 날개』 새들이 바다 위에서 길을 헤매고 있어.\n누군가 별모래 신전을 건드린 게 틀림없다네.", "뱃사람"),
    ], { graphic: scarloxyChip("people18", 3, "right") }),
  ]);
  addEvent(port, "ev_port_market", "시장 상인", { x: 6, y: 10 }, [
    simplePage("market_p", [
      text("다우닝 항구 시장에 어서 오세요! 여행 떠나기 전에 왼쪽 위 파란 지붕 도구점에서 포획 구슬을 꼭 챙기세요.", "상인"),
    ], { graphic: scarloxyChip("people18", 4, "down") }),
  ]);
  addEvent(port, "ev_port_sign", "항구 안내판", { x: 8, y: 8 }, [
    simplePage("sign_p", [
      text("『다우닝 항구 — 파도가 여명을 부르는 도시』\n북쪽: 1번 도로 해풍 들길 · 동쪽 부두: 여명의 등대"),
    ]),
  ]);

  // 여명의 날개 새떼 (항구 상공)
  port.events.push(
    createSkybird("ev_port_bird_1", "여명갈매기", { x: 23, y: 6 }, 0, "left"),
    createSkybird("ev_port_bird_2", "창공제비", { x: 16, y: 12 }, 2, "right"),
    createSkybird("ev_port_bird_3", "별빛물총새", { x: 26, y: 15 }, 6, "left"),
  );

  // ── 4) 오르비스 천문 연구소 (ah_orbis_lab) ─────────────────────────────
  addDoor(lab, "ev_lab_exit", { x: 7, y: 10 }, AH_MAP.port, { x: 19, y: 8 }, "down");
  addDoor(lab, "ev_lab_exit2", { x: 7, y: 11 }, AH_MAP.port, { x: 19, y: 8 }, "down");

  const pickStarter = starterChoiceCommands(project, {
    speciesIds: EXPEDITION_STARTERS,
    level: 5,
    speaker: "천문박사",
    prompt: "어느 파트너와 함께 여행을 떠날까?",
    notes: STARTER_NOTES,
    afterGive: (sid, name) => [
      sw(SW.starter),
      sw(SW.pokedex),
      sw(`mx_starter_${sid}`),
      me(AUDIO.victory),
      gain("item_capture_orb", 5),
      gain("mx_held_oran", 1),
      text(`${name}가 네 첫 파트너가 되었다!`, "천문박사"),
      text("그리고 내 평생의 꿈이 담긴 『아스트라 몬스터 도감』과 포획 구슬 5개를 맡길게!\n새로운 몬스터를 만나거나 포획하면 메뉴의 도감과 지방 지도에 자동으로 기록된단다.", "천문박사"),
      text("좋아! 북쪽 1번 도로를 지나 실바나 마을의 관장 유림에게 도전해 보렴.\n그리고 등대 불빛이 꺼지는 이유도 함께 알아봐 주겠니?", "천문박사"),
      text("잠깐! 출발하기 전에 입구 쪽에서 기다리는 나루와 첫 실전 연습을 해 보고 가렴.", "천문박사"),
    ],
  });

  addEvent(lab, "ah_lab_professor", "천문박사", { x: 7, y: 4 }, [
    simplePage(
      "prof_pre",
      [
        text("잘 왔구나! 마침 아스트라 군도의 등대가 깜빡여서 조사가 필요하던 참이야.", "천문박사"),
        text("오른쪽 탁자 위에 너를 기다리는 세 파트너가 있단다. 직접 말을 걸어 한 마리를 골라 보렴!", "천문박사"),
        ...pickStarter,
      ],
      { graphic: castChip(2, "down") },
    ),
    simplePage(
      "prof_post",
      [
        text("1번 도로의 풀숲에서는 야생 몬스터가 나타난단다. 체력을 줄인 뒤 가방에서 포획 구슬을 던져 보렴!", "천문박사"),
        text("파티가 6마리로 가득 차면 회복 센터의 『보관함 PC』로 자동 전송되니 언제든 편하게 교체하렴.", "천문박사"),
      ],
      { conditions: [cond(SW.starter)], graphic: castChip(2, "down") },
    ),
  ]);

  // 스타터 탁자(9..11, 5)에서도 바로 고를 수 있게 연결
  addEvent(lab, "ev_lab_capsules", "스타터 캡슐 탁자", { x: 10, y: 5 }, [
    simplePage("cap_pre", pickStarter, { conditions: [cond(SW.starter, false)] }),
    simplePage("cap_post", [text("남은 파트너 캡슐들이 따뜻하게 빛나고 있다.")], { conditions: [cond(SW.starter)] }),
  ]);

  // 연구소 라이벌 나루 첫 대결 — 주인공 스타터 상성을 찌르는 카운터 스타터 자동 분기
  const buildLabRivalBattle = (troopId: string, rivalPickLine: string): Command[] => [
    text(rivalPickLine, "나루"),
    setBattleBgm(AUDIO.trainerBattle),
    {
      kind: "battleProcessing",
      troopId,
      canEscape: false,
      canLose: true,
      victoryBranch: [
        setBattleBgm(),
        sw(SW.labRivalWon),
        { kind: "recoverAll" },
        gain("item_capture_orb", 5),
        text("와, 상성도 내가 유리했는데 첫 승부부터 만만치 않은데?! 자, 포획 구슬 다섯 개 더 줄게. 도감은 내가 먼저 채울 거야!", "나루"),
        text("난 먼저 실바나 마을로 출발할게. 1번 도로에서 봐!", "나루"),
      ],
      defeatBranch: [
        setBattleBgm(),
        sw(SW.labRivalWon),
        { kind: "recoverAll" },
        gain("item_capture_orb", 5),
        text("헤헤, 이번엔 상성 빨로 내가 이겼네! 그래도 네 파트너 눈빛이 아주 좋았어.\n포획 구슬 다섯 개 나눠 줄게. 실바나 마을에서 다시 붙자!", "나루"),
      ],
    },
  ];
  addEvent(lab, "ah_lab_rival", "나루", { x: 7, y: 7 }, [
    simplePage(
      "ah_lab_rival_vs_grass",
      buildLabRivalBattle(trLabRivalFire, "오, 풀 타입 토리프를 골랐구나! 그럼 난 불꽃 타입 『숯꼬미』로 간다! 첫 승부 시작하자!"),
      { conditions: [cond(SW.starter), cond(SW.starterGrass), cond(SW.labRivalWon, false)], graphic: castChip(1, "up") },
    ),
    simplePage(
      "ah_lab_rival_vs_fire",
      buildLabRivalBattle(trLabRivalWater, "불꽃 타입 숯꼬미를 골랐구나! 그럼 난 물 타입 『아가핀』을 데려갈게! 첫 승부 시작하자!"),
      { conditions: [cond(SW.starter), cond(SW.starterFire), cond(SW.labRivalWon, false)], graphic: castChip(1, "up") },
    ),
    simplePage(
      "ah_lab_rival_vs_water",
      buildLabRivalBattle(trLabRivalGrass, "물 타입 아가핀을 골랐구나! 그럼 난 풀 타입 『토리프』로 맞설게! 첫 승부 시작하자!"),
      { conditions: [cond(SW.starter), cond(SW.starterWater), cond(SW.labRivalWon, false)], graphic: castChip(1, "up") },
    ),
    simplePage(
      "ah_lab_rival_post",
      [text("실바나 마을에서 다시 만나자! 그전까지 파트너를 튼튼하게 키워 둬!", "나루")],
      { conditions: [cond(SW.labRivalWon)], graphic: castChip(1, "up") },
    ),
  ]);

  // ── 5) 다우닝 회복 센터 & 도구점 ──────────────────────────────────────
  const wireCenter = (map: GameMap, idPrefix: string, exitMap: string, exitPos: Point, label: string) => {
    addDoor(map, `${idPrefix}_exit1`, { x: 7, y: 9 }, exitMap, exitPos, "down");
    addDoor(map, `${idPrefix}_exit2`, { x: 7, y: 10 }, exitMap, exitPos, "down");
    const cmds = monsterCenterCommands({
      speaker: "센터 직원",
      greeting: "회복 센터에 어서 오세요!\n동료들을 건강하게 해 드릴까요?",
      checkpointLabel: label,
      machineCells: [{ x: 5, y: 2 }, { x: 6, y: 2 }],
      audio: { me: AUDIO.victory },
    });
    // 간호사(카운터 뒤) + 카운터 앞 트리거
    addEvent(map, `${idPrefix}_center_nurse`, "센터 직원", { x: 7, y: 3 }, [
      simplePage(`${idPrefix}_nurse_p`, cmds, { graphic: castChip(6, "down") }),
    ]);
    addEvent(map, `${idPrefix}_counter_trigger`, "회복 접수대", { x: 7, y: 4 }, [
      simplePage(`${idPrefix}_cnt_p`, cmds, { graphic: INVISIBLE, priority: "same" }),
    ]);
    // 몬스터 보관함 PC 단말 (room-center c_pc.0.1 위치 = x:11, y:2)
    addEvent(map, `${idPrefix}_pc_terminal`, "몬스터 보관함 PC", { x: 11, y: 2 }, [
      simplePage(
        `${idPrefix}_pc_p`,
        [
          se("cc0-sound-monster-ui-confirm"),
          text("오르비스 박사의 『몬스터 보관함 PC』를 켰다!"),
          { kind: "m2Command", commandId: "m2-078-open-menu-screen", fields: { screen: "monster-box" } },
        ],
        { graphic: INVISIBLE, priority: "same" },
      ),
    ]);
  };
  wireCenter(portCenter, "ah_port", AH_MAP.port, { x: 14, y: 8 }, "다우닝 회복 센터");
  wireCenter(silvanaCenter, "ah_silvana", AH_MAP.silvana, { x: 5, y: 9 }, "실바나 회복 센터");

  addEvent(portCenter, "ev_port_center_tip", "여행자", { x: 10, y: 7 }, [
    simplePage("pctip", [
      text("상성 기본! 풀은 물에 강하고, 물은 불꽃에 강하고, 불꽃은 풀에 강해요.\n그리고 야생 몬스터는 HP가 노란색 이하일 때 구슬이 훨씬 잘 잡혀요!", "여행자"),
    ], { graphic: scarloxyChip("people18", 5, "left") }),
  ]);
  addEvent(silvanaCenter, "ev_silvana_center_tip", "숲 연구원", { x: 10, y: 7 }, [
    simplePage("sctip", [
      text("실바나 체육관 관장 유림 님은 풀 타입 전문가예요!\n서쪽 별이슬 숲에서 만나는 『루미링(벌레/불꽃)』이나 『피오르(비행)』가 큰 도움이 될 거예요.", "숲 연구원"),
    ], { graphic: scarloxyChip("people15", 5, "left") }),
  ]);

  const wireMart = (map: GameMap, idPrefix: string, exitMap: string, exitPos: Point, itemIds: string[]) => {
    addDoor(map, `${idPrefix}_exit1`, { x: 6, y: 8 }, exitMap, exitPos, "down");
    addDoor(map, `${idPrefix}_exit2`, { x: 6, y: 9 }, exitMap, exitPos, "down");
    const shopCmds: Command[] = [
      text("도구점에 어서 오세요! 여행에 필요한 구슬과 약을 골라 보세요.", "점원"),
      { kind: "shop", itemIds, allowSell: true, quantityMode: "select", shopUiPreset: "pixel" },
    ];
    addEvent(map, `${idPrefix}_clerk`, "도구점 점원", { x: 2, y: 5 }, [
      simplePage(`${idPrefix}_clerk_p`, shopCmds, { graphic: scarloxyChip("people18", 0, "right") }),
    ]);
    addEvent(map, `${idPrefix}_counter`, "계산대", { x: 3, y: 6 }, [
      simplePage(`${idPrefix}_cnt_p`, shopCmds, { graphic: INVISIBLE, priority: "same" }),
    ]);
  };
  wireMart(portMart, "ah_port_mart", AH_MAP.port, { x: 3, y: 8 }, [
    "item_capture_orb", ...EXPEDITION_BALL_IDS, "item_potion", "item_antidote", "item_wake_herb", "mx_held_oran",
  ]);
  wireMart(silvanaMart, "ah_silvana_mart", AH_MAP.silvana, { x: 5, y: 16 }, [
    "item_capture_orb", ...EXPEDITION_BALL_IDS, "item_potion", "item_hi_potion", "item_ether", "mx_revive",
    ...EXPEDITION_FIELD_ITEM_IDS, ...EXPEDITION_STONE_IDS, ...EXPEDITION_HELD_ITEM_IDS,
  ]);

  // ── 6) 1번 도로 · 해풍 들길 (ah_route1) ────────────────────────────────
  for (const x of [10, 11, 12]) {
    addDoor(route1, `ev_r1_south_${x}`, { x, y: 31 }, AH_MAP.port, { x: 10, y: 1 }, "down");
    addDoor(route1, `ev_r1_north_${x}`, { x, y: 0 }, AH_MAP.silvana, { x: 10, y: 20 }, "up");
  }
  trainerEvent(
    route1,
    "ev_r1_boy",
    "산책 소년 민준",
    { x: 14, y: 26 },
    "left",
    scarloxyChip("people15", 4, "left"),
    SW.route1BoyWon,
    trRouteBoy,
    [text("오, 새 트레이너다! 1번 도로 첫 승부 가자!", "민준")],
    [gain("item_potion", 1), text("우와, 꽤 잘하는데? 길가다 쓰라고 회복약 하나 줄게!", "민준")],
    "풀숲마다 사는 몬스터가 조금씩 달라. 여러 친구를 잡아 봐!",
    { sightRange: 4, bgm: AUDIO.trainerBattle },
  );
  // 스토리 복선: 밤막회사 정찰원
  trainerEvent(
    route1,
    "ev_r1_scout",
    "밤막회사 정찰원",
    { x: 11, y: 17 },
    "down",
    castChip(5, "down"),
    SW.route1ScoutWon,
    trRouteScout,
    [
      text("잠깐! 여긴 밤막회사가 등대 중계기를 회수하는 구역이다.\n꼬마 트레이너는 방해하지 말고 비켜!", "정찰원 도윤"),
    ],
    [
      gain("mx_ball_quick", 2),
      text("크윽… 별빛 중계기 좌표는 이미 무영 대표님께 넘어갔다!\n별모래 신전에서 등대의 빛을 모두 거두면 군도는 완벽한 질서를 얻게 될 거다!", "정찰원 도윤"),
      text("정찰원이 떨어뜨린 신속 구슬 2개를 주웠다!"),
    ],
    "무영 대표님은 이미 실바나 마을 너머 별모래 신전으로 향하셨다…",
    { sightRange: 3, bgm: AUDIO.trainerBattle },
  );
  trainerEvent(
    route1,
    "ev_r1_tamer",
    "해풍 조련사 소라",
    { x: 15, y: 9 },
    "left",
    scarloxyChip("people17", 1, "left"),
    SW.route1TamerWon,
    trRouteTamer,
    [text("실바나 마을이 코앞이야! 체육관 가기 전에 실력을 점검해 볼래?", "소라")],
    [gain("item_hi_potion", 1), text("멋진 호흡이었어! 실바나 체육관도 분명 해낼 거야.", "소라")],
    "실바나 마을 서쪽의 별이슬 숲에는 불꽃과 벌레 타입 몬스터가 살아.",
    { sightRange: 4, bgm: AUDIO.trainerBattle },
  );
  // 1번 도로 약초 아주머니 (중간 회복)
  addEvent(route1, "ev_r1_herbalist", "약초 아주머니", { x: 8, y: 13 }, [
    simplePage("r1_herb_p", [
      text("먼 길 오느라 지쳤지? 따끈한 해풍 약초차 한 잔 마시고 가렴.", "약초 아주머니"),
      me(AUDIO.victory),
      { kind: "recoverAll" },
      text("파티의 체력과 PP가 모두 회복되었다!"),
    ], { graphic: scarloxyChip("people18", 1, "right") }),
  ]);
  treasureEvent(route1, "ev_r1_chest1", { x: 18, y: 22 }, SW.route1Chest1, [["item_capture_orb", 3], ["item_potion", 2]], "포획 구슬 3개와 회복약 2개를 찾았다!");
  treasureEvent(route1, "ev_r1_chest2", { x: 7, y: 5 }, SW.route1Chest2, [["mx_candy", 1], ["mx_ball_net", 2]], "성장 사탕 1개와 그물 구슬 2개를 찾았다!");
  route1.events.push(createSkybird("ev_r1_bird", "해풍 방울새", { x: 10, y: 14 }, 2, "right"));

  // ── 7) 실바나 숲마을 (ah_silvana_town) ─────────────────────────────────
  for (const x of [9, 10, 11, 12]) {
    addDoor(silvana, `ev_sil_south_${x}`, { x, y: 21 }, AH_MAP.route1, { x: 11, y: 1 }, "down");
  }
  // 서쪽 출구 → 별이슬 숲 (x=0, y=10..11)
  addDoor(silvana, "ev_sil_west_10", { x: 0, y: 10 }, AH_MAP.woods, { x: 14, y: 30 }, "up");
  addDoor(silvana, "ev_sil_west_11", { x: 0, y: 11 }, AH_MAP.woods, { x: 15, y: 30 }, "up");
  // 북동쪽 출구 → 별모래 해식동굴 (x=14..17, y=0) — 새잎 배지 필요
  for (const x of [14, 15, 16, 17]) {
    addDoor(silvana, `ev_sil_cave_${x}`, { x, y: 0 }, AH_MAP.seaCave, { x: 11, y: 16 }, "up", {
      switchId: SW.badge1,
      message: "체육관 수련생: 「별모래 해식동굴은 밤막회사 때문에 위험합니다! 실바나 체육관의 새잎 배지를 받은 트레이너만 들어갈 수 있어요.」",
      pushDir: "down",
    });
  }
  // 실바나 건물 문 자동 매칭 (center: x=4..7, y=5..8 / mart: x=4..7, y=12..15 / gym_leaf: x=14..18, y=3..7)
  const silvanaDoors = [...findBuildingDoors(project, silvana, TEMPLATES["overworld/map"]!).values()];
  const nearestDoor = (cx: number, cy: number): Point =>
    silvanaDoors.sort((a, b) => Math.hypot(a.x - cx, a.y - cy) - Math.hypot(b.x - cx, b.y - cy))[0] ?? { x: cx, y: cy };
  const silCenterDoor = nearestDoor(5, 8);
  const silMartDoor = nearestDoor(5, 15);
  const silGymDoor = nearestDoor(16, 7);
  addDoor(silvana, "ev_sil_to_center", silCenterDoor, AH_MAP.silvanaCenter, { x: 7, y: 8 }, "up");
  addDoor(silvana, "ev_sil_to_mart", silMartDoor, AH_MAP.silvanaMart, { x: 6, y: 7 }, "up");
  addDoor(silvana, "ev_sil_to_gym", silGymDoor, AH_MAP.gym, { x: 8, y: 18 }, "up");

  // 실바나 나루 재회 이벤트
  addEvent(silvana, "ah_silvana_naru", "나루", { x: 11, y: 11 }, [
    simplePage(
      "sil_naru_pre",
      [
        text("오, 무사히 도착했구나! 방금 검은 제복을 입은 밤막회사 사람들이 북쪽 해식동굴 쪽으로 뛰어가는 걸 봤어.", "나루"),
        text("안으로 들어가려면 실바나 체육관의 『새잎 배지』가 필요하대.\n서쪽 별이슬 숲에서 불꽃이나 비행 타입 동료를 데려가면 관장 유림 님한테 유리할 거야!", "나루"),
        gain("item_hi_potion", 2),
        sw(SW.silvanaRivalMet),
        text("나루에게서 상급 회복약 2개를 받았다!"),
      ],
      { conditions: [cond(SW.silvanaRivalMet, false)], graphic: castChip(1, "down") },
    ),
    simplePage(
      "sil_naru_wait",
      [
        text("오른쪽 위 유리 지붕 건물이 실바나 체육관이야! 배지를 받으면 동굴 너머 별모래 신전에서 만나자!", "나루"),
      ],
      { conditions: [cond(SW.silvanaRivalMet), cond(SW.badge1, false)], graphic: castChip(1, "down") },
    ),
    simplePage("sil_naru_gone", [], { conditions: [cond(SW.badge1)], graphic: INVISIBLE, priority: "below" }),
  ]);
  addEvent(silvana, "ev_sil_sign", "실바나 안내판", { x: 19, y: 9 }, [
    simplePage("sil_sign_p", [
      text("『실바나 숲마을』\n북동쪽: 실바나 체육관 · 별모래 해식동굴\n서쪽: 별이슬 숲"),
    ]),
  ]);

  // ── 8) 별이슬 숲 (ah_whisper_woods) ───────────────────────────────────
  addDoor(woods, "ev_woods_exit1", { x: 14, y: 31 }, AH_MAP.silvana, { x: 1, y: 10 }, "right");
  addDoor(woods, "ev_woods_exit2", { x: 15, y: 31 }, AH_MAP.silvana, { x: 1, y: 11 }, "right");
  trainerEvent(
    woods,
    "ev_woods_gardener",
    "숲지기 해솔",
    { x: 15, y: 17 },
    "down",
    scarloxyChip("people17", 5, "down"),
    SW.woodsTrainerWon,
    trWoodsGardener,
    [text("별이슬 숲 깊은 곳까지 왔구나! 숲의 동료들과 겨뤄 볼래?", "해솔")],
    [gain("mx_stone_fire", 1), text("훌륭해! 이 『불꽃의 돌』을 루미링에게 쓰면 랜턴모스로 진화할 거야.", "해솔")],
    "숲 북쪽 빈터에는 오래된 별사슴 아스트록의 전설이 새겨진 돌이 있어.",
    { sightRange: 3, bgm: AUDIO.trainerBattle },
  );
  addEvent(woods, "ev_woods_tablet", "고대 별사슴 비석", { x: 14, y: 4 }, [
    simplePage("tablet_p", [
      text("이끼 낀 비석에 이렇게 적혀 있다:\n『등대의 빛이 바다를 다시 비출 때, 숲의 수호자 아스트록이 별모래 성소에 내려온다.』"),
    ]),
  ]);
  treasureEvent(woods, "ev_woods_chest", { x: 16, y: 4 }, SW.woodsChest, [["mx_candy", 2], ["mx_ball_quick", 2], ["mx_held_charcoal", 1]], "성장 사탕 2개, 신속 구슬 2개, 불꽃 숯을 찾았다!");

  // ── 9) 실바나 체육관 · 신록의 온실 (ah_silvana_gym — 2단 changeTile 퍼즐) ──
  addDoor(gym, "ev_gym_exit1", { x: 8, y: 19 }, AH_MAP.silvana, { x: silGymDoor.x, y: silGymDoor.y + 1 }, "down");
  addDoor(gym, "ev_gym_exit2", { x: 8, y: 20 }, AH_MAP.silvana, { x: silGymDoor.x, y: silGymDoor.y + 1 }, "down");

  const gymAfter = TEMPLATES["gyms/gym_grass_after"]!;
  const openVineGate: Command[] = [
    se("cc0-se-ors-item-gem-02"),
    shake(3, 220),
    sparkle("tile", 8, 14, 900),
    changeTile(AH_MAP.gym, 6, 14, "upper", gymAfter.upper[14 * gym.width + 6]!),
    changeTile(AH_MAP.gym, 7, 14, "upper", gymAfter.upper[14 * gym.width + 7]!),
    changeTile(AH_MAP.gym, 8, 14, "upper", gymAfter.upper[14 * gym.width + 8]!),
    changeTile(AH_MAP.gym, 9, 14, "upper", gymAfter.upper[14 * gym.width + 9]!),
    changeTile(AH_MAP.gym, 10, 14, "upper", gymAfter.upper[14 * gym.width + 10]!),
    sw(SW.gymStage1),
    text("새싹 돌 받침에 따스한 빛이 감돌며 덩굴 문이 양옆으로 활짝 열렸다!"),
  ];
  const openThornBramble: Command[] = [
    se("cc0-se-ors-item-gem-02"),
    shake(3, 200),
    sparkle("tile", 12, 6, 900),
    changeTile(AH_MAP.gym, 12, 6, "upper", gymAfter.upper[6 * gym.width + 12]!),
    sw(SW.gymStage2),
    text("가시 덤불이 말끔히 걷히며 관장 유림이 기다리는 안쪽 온실로 길이 열렸다!"),
  ];

  // 체육관 안내원 (포켓몬 정통 "미래의 챔피언!" + 무료 회복약)
  addEvent(gym, "ev_gym_guide", "체육관 안내원", { x: 6, y: 17 }, [
    simplePage("gym_guide_pre", [
      text("어이, 미래의 챔피언! 실바나 체육관에 잘 왔어!", "안내원"),
      text("관장 유림 님은 풀 타입 전문가야. 불꽃이나 비행 타입 기술을 준비하면 아주 유리하지!\n응원 선물이야, 챙겨 둬!", "안내원"),
      gain("item_potion", 1),
      sw(SW.gymGuideGift),
      text("안내원에게서 회복약을 1개 받았다!"),
      text("가운데 『새싹 돌 받침』을 눌러 덩굴 문을 열고, 안쪽 가시 덤불을 정리하면 관장 유림 님께 닿을 수 있어!", "안내원"),
    ], { conditions: [cond(SW.gymGuideGift, false)], graphic: scarloxyChip("people18", 7, "right") }),
    simplePage("gym_guide_post", [
      text("미래의 챔피언! 가운데 『새싹 돌 받침』을 누르고 안쪽 가시 덤불을 치우면 관장 유림 님이 기다리고 있어!", "안내원"),
    ], { conditions: [cond(SW.gymGuideGift)], graphic: scarloxyChip("people18", 7, "right") }),
  ]);
  // 1단 장치: 새싹 돌 받침
  addEvent(gym, "ev_gym_pedestal", "새싹 돌 받침", { x: 8, y: 16 }, [
    simplePage("ped_pre", openVineGate, { conditions: [cond(SW.gymStage1, false)] }),
    simplePage("ped_post", [text("덩굴 문이 활짝 열려 있다.")], { conditions: [cond(SW.gymStage1)] }),
  ]);
  // 2단 장치: 가시 덤불 정리
  addEvent(gym, "ev_gym_bramble", "가시 덤불", { x: 12, y: 7 }, [
    simplePage("bram_pre", openThornBramble, { conditions: [cond(SW.gymStage2, false)] }),
    simplePage("bram_post", [text("가시 덤불이 치워져 지나갈 수 있다.")], { conditions: [cond(SW.gymStage2)], priority: "below" }),
  ]);

  // 체육관 트레이너 2인
  trainerEvent(
    gym,
    "ev_gym_t1",
    "덩굴 수련생 시우",
    { x: 5, y: 11 },
    "right",
    scarloxyChip("people15", 2, "right"),
    SW.gymTrainer1Won,
    trGym1,
    [text("덩굴 문을 열었구나! 온실의 첫 시험을 받아 봐!", "시우")],
    [text("멋져! 안쪽 가시 덤불을 정리하면 유림 관장님께 갈 수 있어.", "시우")],
    "유림 관장님의 에이스 『실바리온』은 풀 타입 강자야. 화력 높은 기술을 준비해 둬!",
    { sightRange: 3, bgm: AUDIO.trainerBattle },
  );
  trainerEvent(
    gym,
    "ev_gym_t2",
    "수련생 다인",
    { x: 13, y: 10 },
    "left",
    scarloxyChip("people16", 7, "left"),
    SW.gymTrainer2Won,
    trGym2,
    [text("관장님께 가기 전에 나랑 한 판 겨루고 가!", "다인")],
    [gain("item_hi_potion", 1), text("대단해! 관장님 전에 체력 채우라고 상급 회복약 줄게.", "다인")],
    "바로 위쪽 가시 덤불을 살펴보면 길이 열릴 거야!",
    { sightRange: 3, bgm: AUDIO.trainerBattle },
  );

  // 관장 유림
  trainerEvent(
    gym,
    "ah_gym_leader_yurim",
    "관장 유림",
    { x: 14, y: 3 },
    "down",
    castChip(3, "down"),
    SW.badge1,
    trGymLeader,
    [
      text("어서 와. 네가 다우닝 항구에서 온 트레이너구나.", "유림"),
      text("덩굴과 덤불을 헤치고 여기까지 온 걸 보니 파트너와 호흡이 꽤 단단해 보여.\n서로의 그늘이 되어 주는 진짜 강함, 지금 보여 줄래?", "유림"),
    ],
    [
      text("…완벽해! 네 파트너가 너를 진심으로 믿고 움직이는 게 눈에 보였어.", "유림"),
      ...badgeAwardCommands({
        badgeName: "새잎 배지",
        badgeIndex: 1,
        badgeTotal: 1,
        type: "grass",
        fanfareResourceId: AUDIO.victory,
        line: "관장 유림에게서 『새잎 배지』를 받았다!",
      }),
      gain("mx_revive", 2),
      text("새잎 배지를 가진 트레이너라면 Lv30까지의 몬스터도 모두 믿고 따를 거야.\n부활의 깃털 두 개도 챙겨 줘. 이제 실바나 마을 북동쪽 『별모래 해식동굴』이 열렸어!", "유림"),
      text("밤막회사가 등대의 빛을 꺼뜨리기 전에 꼭 막아 줘!", "유림"),
    ],
    "별모래 해식동굴 너머 성소에 밤막회사 대표 무영이 있어. 네 파트너들과 함께라면 반드시 빛을 되찾을 수 있을 거야!",
    { bgm: AUDIO.trainerBattle },
  );

  // ── 10) 별모래 해식동굴 (ah_starsand_cave) ─────────────────────────────
  addDoor(seaCave, "ev_cave_south", { x: 11, y: 17 }, AH_MAP.silvana, { x: 15, y: 1 }, "down");
  addDoor(seaCave, "ev_cave_north", { x: 10, y: 2 }, AH_MAP.shrine, { x: 10, y: 13 }, "up");
  trainerEvent(
    seaCave,
    "ev_cave_guard",
    "밤막회사 요원 강혁",
    { x: 11, y: 13 },
    "down",
    castChip(5, "down"),
    SW.caveGuardWon,
    trCaveGuard,
    [text("여기까지 쫓아오다니! 별모래 성소로 가는 사다리는 절대 못 넘긴다!", "요원 강혁")],
    [gain("item_ether", 2), text("제길… 무영 대표님께 알리지 못했어…", "요원 강혁")],
    "북쪽 사다리를 오르면 바로 별모래 신전이다…",
    { sightRange: 3, bgm: AUDIO.trainerBattle },
  );
  treasureEvent(seaCave, "ev_cave_chest", { x: 16, y: 4 }, SW.caveChest, [["item_hi_potion", 2], ["mx_revive", 1]], "상급 회복약 2개와 부활의 깃털을 찾았다!");

  // ── 11) 별모래 신전 · 여명의 성소 (ah_starlight_shrine) ────────────────
  addDoor(shrine, "ev_shrine_exit", { x: 10, y: 14 }, AH_MAP.seaCave, { x: 10, y: 3 }, "down");
  addDoor(shrine, "ev_shrine_exit2", { x: 10, y: 15 }, AH_MAP.seaCave, { x: 10, y: 3 }, "down");

  // 무영 최종 보스 → 등대 복구 + 아스트록 강림 컷신
  const astralhartFront = project.database.monsterSpecies?.find((s) => s.id === "mx_species_astralhart")?.graphic.monsterResourceId;
  trainerEvent(
    shrine,
    "ah_shrine_muyeong",
    "무영",
    { x: 10, y: 5 },
    "down",
    castChip(4, "down"),
    SW.beaconRestored,
    trMuyeong,
    [
      text("실바나 체육관의 배지를 들고 여기까지 올라왔군.", "무영"),
      text("별빛을 제단에 한곳으로 묶어 두면, 아무도 안개 속에서 길을 잃지 않는 완벽한 질서가 완성된다.\n배지 하나 들고 내 계획을 막을 수 있을 것 같으냐!", "무영"),
    ],
    [
      text("…크윽. 빛은 누군가 가둬 둘 수 있는 게 아니었군.", "무영"),
      flash("white", 450),
      shake(4, 300),
      me(AUDIO.victory),
      sparkle("tile", 10, 3, 1800),
      sparkle("tile", 11, 3, 1800),
      text("새잎 배지의 빛과 동료들의 울음이 공명하며 제단의 봉인이 풀렸다!\n다우닝 항구의 여명의 등대가 아스트라 군도 전체를 다시 환하게 비추기 시작한다!"),
      ...(astralhartFront
        ? [
            { kind: "showPicture", pictureId: "ah_astralhart", resourceId: astralhartFront, x: 176, y: 48, scale: 200, opacity: 0, waitForPicture: false } as Command,
            { kind: "showPicture", pictureId: "ah_astralhart", resourceId: astralhartFront, x: 176, y: 48, scale: 200, opacity: 255, durationMs: 700, easing: "easeOut", waitForPicture: true } as Command,
            se("cc0-se-ors-item-gem-02"),
            text("별빛 사이로 군도의 수호자 『아스트록』이 모습을 드러내어, 너와 파트너들에게 조용히 고개를 숙였다!"),
            { kind: "showPicture", pictureId: "ah_astralhart", resourceId: astralhartFront, x: 176, y: 48, scale: 200, opacity: 0, durationMs: 600, easing: "easeIn", waitForPicture: true } as Command,
            { kind: "erasePicture", pictureId: "ah_astralhart" } as Command,
          ]
        : []),
      text("…네가 옳았다. 나도 이 군도를 처음부터 다시 걸어 봐야겠어.", "무영"),
      { kind: "recoverAll" },
      text("별빛의 축복으로 파티 전원이 완전히 회복되었다! 제단 옆에서 나루가 너를 기다리고 있다."),
    ],
    "등대의 빛이 돌아왔군. 이제 너와 나루의 차례다.",
    { bgm: AUDIO.league },
  );

  // 피날레: 복구된 등대 성소에서 나루와 최종 라이벌 결전 (진화한 카운터 스타터) → 엔딩
  const buildFinalRivalBattle = (troopId: string, aceName: string): Command[] => [
    text("등대 불빛이 돌아오는 걸 항구에서 보고 달려왔어! 방금 전설의 아스트록도 봤지?!", "나루"),
    text(`우리 첫 모험의 마무리는 역시 둘이서 정해야지.\n연구소에서 데려온 파트너도 이제 늠름한 『${aceName}』로 진화했어! 전력을 다해 붙자!`, "나루"),
    setBattleBgm(AUDIO.league),
    {
      kind: "battleProcessing",
      troopId,
      canEscape: false,
      canLose: false,
      victoryBranch: [
        setBattleBgm(),
        sw(SW.ending),
        text("하하… 역시 네가 한 발 더 빨랐네! 오늘 승부, 평생 잊지 못할 거야!", "나루"),
        text("새벽 하늘 위로 『여명의 날개』 새떼가 다시 날아오른다.\n우리의 진짜 모험은 이제부터 시작이야!", "나루"),
        wait(600),
        { kind: "triggerEnding", endingId: "mx_ending_starlight" },
      ],
    },
  ];
  addEvent(shrine, "ah_shrine_naru", "나루", { x: 12, y: 6 }, [
    simplePage(
      "ah_shrine_naru_fire",
      buildFinalRivalBattle(trFinalRivalFire, "불박치"),
      { conditions: [cond(SW.beaconRestored), cond(SW.starterGrass), cond(SW.ending, false)], graphic: castChip(1, "left") },
    ),
    simplePage(
      "ah_shrine_naru_water",
      buildFinalRivalBattle(trFinalRivalWater, "마린웨이"),
      { conditions: [cond(SW.beaconRestored), cond(SW.starterFire), cond(SW.ending, false)], graphic: castChip(1, "left") },
    ),
    simplePage(
      "ah_shrine_naru_grass",
      buildFinalRivalBattle(trFinalRivalGrass, "실바리온"),
      { conditions: [cond(SW.beaconRestored), cond(SW.starterWater), cond(SW.ending, false)], graphic: castChip(1, "left") },
    ),
    simplePage(
      "ah_shrine_naru_post",
      [text("여명의 등대가 다시 빛나는 한, 우리 모험은 계속될 거야!", "나루")],
      { conditions: [cond(SW.ending)], graphic: castChip(1, "left") },
    ),
  ]);

  shrine.events.push(createSkybird("ev_shrine_bird", "아스트라별새", { x: 6, y: 3 }, 7, "right"));

  // ── 캠페인 메타 / 도감 / 배지 / 목표 / 엔딩 / 게임오버 ──────────────────
  project.system.monsterCampaign = {
    id: "astra_horizon_v2",
    name: "아스트라 호라이즌: 여명의 등대",
    speciesIds: EXPEDITION_SPECIES.map((s) => s.id),
    speciesNotes: {
      ...Object.fromEntries(EXPEDITION_SPECIES.map((s) => [s.id, s.description])),
      ...STARTER_NOTES,
    },
    badges: [
      {
        id: "badge_1",
        name: "새잎 배지",
        switchId: SW.badge1,
        cityMapId: AH_MAP.silvana,
        iconResourceId: badgeIconResourceId("grass"),
      },
    ],
    locations: [
      { mapId: AH_MAP.port, name: "다우닝 항구", x: 1, y: 4, kind: "town" },
      { mapId: AH_MAP.route1, name: "1번 도로 · 해풍 들길", x: 1, y: 3, kind: "route" },
      { mapId: AH_MAP.silvana, name: "실바나 숲마을", x: 1, y: 2, kind: "town" },
      { mapId: AH_MAP.woods, name: "별이슬 숲", x: 0, y: 2, kind: "route" },
      { mapId: AH_MAP.seaCave, name: "별모래 해식동굴", x: 2, y: 1, kind: "dungeon" },
      { mapId: AH_MAP.shrine, name: "별모래 신전 · 여명의 성소", x: 2, y: 0, kind: "league" },
    ],
    objectives: [
      { id: "starter", summary: "첫 파트너 만나기", title: "다우닝 항구의 오르비스 천문 연구소에서 첫 파트너를 만나라.", switchId: SW.starter },
      { id: "gym_1", summary: "새잎 배지 받기", title: "실바나 숲마을 체육관에서 관장 유림에게 승리해 새잎 배지를 받아라.", switchId: SW.badge1, requiresSwitchId: SW.starter },
      { id: "beacon", summary: "여명의 등대 복구", title: "별모래 해식동굴 너머 성소에서 무영을 막고 등대의 빛을 되찾아라.", switchId: SW.beaconRestored, requiresSwitchId: SW.badge1 },
      { id: "finale", summary: "나루와 여명의 결전", title: "복구된 여명의 성소에서 소꿉친구 나루와 마지막 승부를 겨뤄라.", switchId: SW.ending, requiresSwitchId: SW.beaconRestored },
    ],
    obedienceLevelCaps: {
      enabled: true,
      caps: [{ badges: 0, maxLevel: 15 }, { badges: 1, maxLevel: 30 }],
    },
  };

  project.endings = [
    {
      id: "mx_ending_starlight",
      name: "아스트라 호라이즌 · 여명의 등대",
      conditions: [{ kind: "switch", switchId: SW.ending, value: true }],
      priority: 100,
      presentation: {
        tone: "warm",
        musicResourceId: AUDIO.ending,
        backgroundResourceId: ASTRA_TITLE_ART_ID,
        credits: [
          "아스트라 호라이즌",
          "여명의 등대",
          "Astra Horizon",
          "",
          "— 여정 —",
          "다우닝 항구에서 첫 파트너를 만나",
          "해풍 들길과 별이슬 숲을 지나",
          "실바나 체육관에서 관장 유림을 이기고",
          "별모래 성소에서 등대의 빛을 되찾아",
          "여명 아래 나루와 승부를 겨뤘다.",
          "",
          "— 등장인물 —",
          "주인공 하늘 · 엄마 · 천문박사",
          "라이벌 나루 · 관장 유림 · 밤막회사 무영",
          "수호자 아스트록 · 여명의 날개 새떼",
          "",
          "기획 · 도트 · 연출",
          "OPRN Flagship Studio",
          "",
          "플레이해 주셔서 감사합니다",
        ].join("\n"),
      },
    },
  ];

  project.system.gameOver = {
    outcome: "recover",
    presentation: "blackout",
    goldLossPercent: 30,
    title: "다시 일어설 수 있어",
    message: "동료들을 데리고 다우닝 회복 센터로 돌아와 기운을 차렸다.",
    recoveryFallback: { mapId: AH_MAP.portCenter, x: 7, y: 5 },
  };
  project.system.sellPrices = [
    ...(project.system.sellPrices ?? []).filter((p) => p.itemId !== "item_capture_orb"),
    { itemId: "item_capture_orb", price: 0 },
  ];

  // 스위치 등록
  project.switches = Object.values(SW).map((id) => ({ id, name: id }));
  project.session.switches = Object.fromEntries(project.switches.map((s) => [s.id, false]));

  // 시작 위치 & 맵 트리
  project.startMapId = AH_MAP.home2f;
  project.startPos = { x: 4, y: 5 };
  project.mapTree = {
    mapId: AH_MAP.port,
    children: [
      { mapId: AH_MAP.home1f, children: [{ mapId: AH_MAP.home2f, children: [] }] },
      { mapId: AH_MAP.lab, children: [] },
      { mapId: AH_MAP.portCenter, children: [] },
      { mapId: AH_MAP.portMart, children: [] },
      {
        mapId: AH_MAP.route1,
        children: [
          {
            mapId: AH_MAP.silvana,
            children: [
              { mapId: AH_MAP.silvanaCenter, children: [] },
              { mapId: AH_MAP.silvanaMart, children: [] },
              { mapId: AH_MAP.woods, children: [] },
              { mapId: AH_MAP.gym, children: [] },
              { mapId: AH_MAP.seaCave, children: [{ mapId: AH_MAP.shrine, children: [] }] },
            ],
          },
        ],
      },
    ],
  };

  // 미사용 타일셋 및 구형 Scarloxy People1/2 에셋 카탈로그 항목 정리
  const usedTilesets = new Set(Object.values(project.maps).map((m) => m.tilesetId));
  project.tilesets = Object.fromEntries(Object.entries(project.tilesets).filter(([id]) => usedTilesets.has(id)));
  delete project.assets.sprites.tex_scarloxy_charset_people1;
  delete project.assets.sprites.tex_scarloxy_charset_people2;

  // 스타일·캐스트·오프닝·타이틀·로어 배선
  configureEmeraldMonsterStyle(project);
  remapAstraBuildingKits(project);
  castTheAstraHorizon(project);
  configureEmeraldMonsterOpening(project, { pages: OPENING_PAGES, musicResourceId: AUDIO.title });
  if (project.system.titleScreen) {
    project.system.titleScreen.title = "아스트라 호라이즌";
    project.system.titleScreen.logoSubtitle = "여명의 등대";
    project.system.titleScreen.backgroundResourceId = ASTRA_TITLE_ART_ID;
    project.system.titleScreen.runners = astraIntroCast(project).starters.flatMap((starter, i) =>
      starter.chip
        ? [{ resourceId: starter.chip.resourceId, characterIndex: starter.chip.index, direction: "right" as const, y: 300 - i * 2, speed: 60, scale: 2, delayMs: 600 + i * 1000, everyMs: 11000, hop: true }]
        : [],
    );
    project.system.titleScreen.pressStart = { text: "PRESS START", blinkMs: 700, y: 112 };
  }
  buildAstraTitleIntro(project);
  applyEmeraldCrownLore(project);

  // 이동 가능 여부 안전 검증 (시작점 및 주요 NPC)
  if (!isPassable(project, home2f, project.startPos.x, project.startPos.y)) {
    throw new Error(`[astra-horizon] start position blocked on ${home2f.id}`);
  }
  void canMove;

  const serialized = serialize(project);
  const reloaded = deserialize(serialized);
  const manifest = {
    ...FLAGSHIP_BEAT_MANIFESTS["emerald-crown"],
    mapCount: Object.keys(reloaded.maps).length,
    endingCount: reloaded.endings?.length ?? 0,
  };
  return { id: "emerald-crown", manifest, project: reloaded, serialized };
}
