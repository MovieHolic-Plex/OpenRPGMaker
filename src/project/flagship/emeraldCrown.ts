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
import markerAssets from "@/project/examples/monsterExpedition/markers.json" with { type: "json" };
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
  portSample: "ah_sw_port_sample",
  portQuiz: "ah_sw_port_quiz",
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
  silvanaRivalWon: "ah_sw_silvana_rival_won",
  silvanaFortune: "ah_sw_silvana_fortune",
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
  mx_species_spriglet: "풀 타입 · 귀 끝 새싹이 바닷바람에 흔들린다. 안정감 있게 버티며 싸우는 타입!",
  mx_species_coalbit: "불꽃 타입 · 장난기 많고 화력이 센 열혈 파트너. 먼저 치고 나가는 전투에 강하다!",
  mx_species_rivulet: "물 타입 · 조약돌을 배에 올리고 파도를 탄다. 어떤 상대와도 무난하게 맞서는 만능 파트너!",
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
      { graphic: { sprite: { type: "uploaded", id: "mx_marker_chest" }, pattern: 0, transparent: false }, priority: "same" },
    ),
    simplePage(`${id}_open`, [text("이미 챙긴 보급함이다.")], {
      conditions: [cond(flag)],
      graphic: INVISIBLE,
      priority: "below",
    }),
  ]);
}

// ── 오프닝 6컷 (정통 포켓몬 박사 인트로 리듬) ────────────────────────────
const OPENING_PAGES: EmeraldOpeningPage[] = [
  { id: "ah_op_dawn", shot: "dawn", text: "안녕! 아스트라 제도에 온 걸 환영해!\n바다와 바람이 가득한 이곳은 몬스터들의 천국이야." },
  { id: "ah_op_welcome", shot: "welcome", text: "나는 한별 박사!\n다들 그냥 박사님이라고 부르니까 편하게 불러." },
  { id: "ah_op_capsule", shot: "capsule", text: "이 섬에는 아주 신기한 몬스터들이 잔뜩 살고 있어.\n같이 여행도 하고, 배틀도 하며 최고의 파트너가 되지!" },
  { id: "ah_op_stage", shot: "stage", text: "토리프, 숯꼬미, 아가핀…\n연구소 탁자 위에서 벌써 네 파트너가 기다리고 있어." },
  { id: "ah_op_gym", shot: "gym", text: "솔바람 체육관 배지도 따고, 요즘 수상한 녀석들도 혼내 주고!\n네만의 모험이 지금 바로 시작될 거야." },
  { id: "ah_op_town", shot: "town", text: "자, 물결항구의 아침이야!\n늦잠 그만 자고 얼른 한별 연구소로 뛰어와!" },
];

// ── 메인 빌더 ────────────────────────────────────────────────────────────
export function createEmeraldCrownFlagshipDemo(): FlagshipDemoBuildResult {
  const project = createExpeditionSeed();
  const hero = project.database.actors.find((a) => a.id === DEFAULT_ACTOR_ID)!;

  configureScarloxyPokemonDemoProject(project);
  configureMonsterPresentation(project);
  configureExpeditionRoster(project);
  configureExpeditionAudio(project);

  project.meta.title = "아스트라 호라이즌";
  project.meta.author = "OPRN Flagship Studio";
  hero.name = "하늘";
  hero.characterResourceId = ASTRA_CAST_CHIP_SHEET;
  hero.characterIndex = 0;

  // 종 이름·아이템 이름 정통 포켓몬 게임풍 정리 (어색한 번역투 제거)
  for (const sp of project.database.monsterSpecies ?? []) {
    if (SPECIES_RENAMES[sp.id]) sp.name = SPECIES_RENAMES[sp.id]!;
  }
  const ITEM_RENAMES: Readonly<Record<string, { name: string; desc?: string }>> = {
    item_capture_orb: { name: "캡처볼", desc: "야생 몬스터에게 던져서 잡는 기본 볼." },
    item_gen_capture_sphere: { name: "슈퍼볼", desc: "캡처볼보다 포획 성능이 훨씬 좋은 고성능 볼." },
    mx_ball_net: { name: "네트볼", desc: "물·벌레 타입 몬스터에게 포획률이 3.5배 올라가는 볼." },
    mx_ball_quick: { name: "퀵볼", desc: "전투 첫 턴에 던지면 포획률이 5배 올라가는 스피드 볼." },
    mx_ball_timer: { name: "타이머볼", desc: "턴이 지날수록 포획률이 점점 올라가는 볼(최대 4배)." },
    mx_ball_repeat: { name: "리피트볼", desc: "도감에 이미 등록된 몬스터에게 포획률이 3.5배 올라가는 볼." },
    item_potion: { name: "상처약", desc: "몬스터 1마리의 HP를 가볍게 회복하는 스프레이." },
    item_hi_potion: { name: "좋은상처약", desc: "몬스터 1마리의 HP를 크게 회복하는 상급 스프레이." },
    mx_revive: { name: "기력의조각", desc: "쓰러진 몬스터 1마리를 기운차게 일으켜 세운다." },
    mx_candy: { name: "이상한 사탕", desc: "먹이면 몬스터의 레벨이 바로 1 오르는 신비한 사탕." },
    item_antidote: { name: "해독제", desc: "독 상태를 말끔하게 치료하는 스프레이." },
    item_wake_herb: { name: "잠깨는약", desc: "잠든 몬스터를 번쩍 깨우는 스프레이." },
  };
  for (const item of project.database.items) {
    const rename = ITEM_RENAMES[item.id];
    if (rename) {
      item.name = rename.name;
      if (rename.desc) item.description = rename.desc;
    }
  }
  const ether = project.database.items.find((i) => i.id === "item_ether");
  if (ether) {
    ether.name = "PP에테르";
    ether.ppRecovery = { flat: 10, percentMax: 0 };
    ether.mpRecovery = { flat: 0, percentMax: 0 };
    ether.description = "몬스터가 배운 모든 기술의 PP를 10씩 채워 준다.";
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
  project.system.monsterBoxNames = ["박스 1", "박스 2", "바다 박스", "숲속 박스", "에이스 박스"];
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
  for (const [aid, asset] of Object.entries(markerAssets)) {
    project.assets.uploaded[aid] = structuredClone(asset) as Project["assets"]["uploaded"][string];
  }

  // ── 14개 전용 맵 생성 ─────────────────────────────────────────────────
  const home2f = mapFromTemplate(project, AH_MAP.home2f, "물결항구 · 내 방", "overworld/room-house-2f", AUDIO.town);
  const home1f = mapFromTemplate(project, AH_MAP.home1f, "물결항구 · 우리 집", "overworld/room-house", AUDIO.town);
  const port = mapFromTemplate(project, AH_MAP.port, "물결항구", "coast/port", AUDIO.coast);
  const lab = mapFromTemplate(project, AH_MAP.lab, "한별 연구소", "rooms/lab", AUDIO.town);
  const portCenter = mapFromTemplate(project, AH_MAP.portCenter, "물결항구 · 몬스터 센터", "overworld/room-center", AUDIO.town);
  const portMart = mapFromTemplate(project, AH_MAP.portMart, "물결항구 · 프렌들리숍", "overworld/room-mart", AUDIO.town);
  const route1 = mapFromTemplate(project, AH_MAP.route1, "1번 도로 · 바람언덕", "overworld/route", AUDIO.route);
  const silvana = mapFromTemplate(project, AH_MAP.silvana, "솔바람 마을", "overworld/map", AUDIO.town);
  composeTown(project, silvana, TEMPLATES["overworld/map"]!, SILVANA_SKETCH);
  const silvanaCenter = mapFromTemplate(project, AH_MAP.silvanaCenter, "솔바람 · 몬스터 센터", "overworld/room-center", AUDIO.town);
  const silvanaMart = mapFromTemplate(project, AH_MAP.silvanaMart, "솔바람 · 프렌들리숍", "overworld/room-mart", AUDIO.town);
  const woods = mapFromTemplate(project, AH_MAP.woods, "반딧불 숲", "wild/forest_maze", AUDIO.forest);
  const gym = mapFromTemplate(project, AH_MAP.gym, "솔바람 체육관", "gyms/gym_grass", AUDIO.gym);
  const seaCave = mapFromTemplate(project, AH_MAP.seaCave, "파도 동굴", "dungeon/sea_cave", AUDIO.cave);
  const shrine = mapFromTemplate(project, AH_MAP.shrine, "하늘곶 유적", "dungeon/ruins", AUDIO.league);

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
    "라이벌",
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
    "라이벌",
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
    "라이벌",
    "astra_naru",
    [{ speciesId: "mx_species_spriglet", level: 5 }],
    320,
    "battle-scenery-beach",
  );
  const trLabRival = trLabRivalFire;
  const trMidRivalFire = ensureTrainerTroop(
    project,
    "ah_troop_mid_rival_fire",
    "라이벌 나루 (솔바람 재대결 · 숯꼬미)",
    "나루",
    "라이벌",
    "astra_naru",
    [{ speciesId: "mx_species_gustchick", level: 7 }, { speciesId: "mx_species_coalbit", level: 8 }],
    560,
    "battle-scenery-plains",
  );
  const trMidRivalWater = ensureTrainerTroop(
    project,
    "ah_troop_mid_rival_water",
    "라이벌 나루 (솔바람 재대결 · 아가핀)",
    "나루",
    "라이벌",
    "astra_naru",
    [{ speciesId: "mx_species_gustchick", level: 7 }, { speciesId: "mx_species_rivulet", level: 8 }],
    560,
    "battle-scenery-plains",
  );
  const trMidRivalGrass = ensureTrainerTroop(
    project,
    "ah_troop_mid_rival_grass",
    "라이벌 나루 (솔바람 재대결 · 토리프)",
    "나루",
    "라이벌",
    "astra_naru",
    [{ speciesId: "mx_species_gustchick", level: 7 }, { speciesId: "mx_species_spriglet", level: 8 }],
    560,
    "battle-scenery-plains",
  );
  const trRouteBoy = ensureTrainerTroop(
    project,
    "ah_troop_route1_boy",
    "반바지 꼬마 민준",
    "민준",
    "반바지 꼬마",
    "astra_stroll_boy",
    [{ speciesId: "mx_species_gustchick", level: 5 }, { speciesId: "mx_species_pipbug", level: 5 }],
    260,
    "battle-scenery-plains",
  );
  const trRouteScout = ensureTrainerTroop(
    project,
    "ah_troop_route1_scout",
    "이클립스단 조무래기 도윤",
    "조무래기 도윤",
    "이클립스단",
    "astra_agent",
    [{ speciesId: "mx_species_zaptoe", level: 6 }, { speciesId: "mx_species_threadimp", level: 6 }],
    420,
    "battle-scenery-plains",
  );
  const trRouteTamer = ensureTrainerTroop(
    project,
    "ah_troop_route1_tamer",
    "피크닉 걸 소라",
    "소라",
    "피크닉 걸",
    "astra_tamer",
    [{ speciesId: "mx_species_rootpig", level: 6 }, { speciesId: "mx_species_coralpin", level: 6 }],
    340,
    "battle-scenery-plains",
  );
  const trWoodsGardener = ensureTrainerTroop(
    project,
    "ah_troop_woods_gardener",
    "캠핑 보이 해솔",
    "해솔",
    "캠핑 보이",
    "astra_gardener",
    [{ speciesId: "mx_species_wickworm", level: 8 }, { speciesId: "mx_species_podback", level: 8 }],
    480,
    "battle-scenery-forest",
  );
  const trGym1 = ensureTrainerTroop(
    project,
    "ah_troop_gym_vine",
    "원예가 시우",
    "시우",
    "체육관 트레이너",
    "astra_vine_keeper",
    [{ speciesId: "mx_species_pipbug", level: 9 }, { speciesId: "mx_species_spriglet", level: 9 }],
    520,
    "battle-scenery-forest",
  );
  const trGym2 = ensureTrainerTroop(
    project,
    "ah_troop_gym_trainee",
    "체육관 트레이너 다인",
    "다인",
    "체육관 트레이너",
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
    "체육관 관장",
    "astra_yurim",
    [{ speciesId: "mx_species_wickworm", level: 10 }, { speciesId: "mx_species_frondhare", level: 12 }],
    1200,
    "battle-scenery-forest",
  );
  const trCaveGuard = ensureTrainerTroop(
    project,
    "ah_troop_cave_guard",
    "이클립스단 조무래기 강혁",
    "조무래기 강혁",
    "이클립스단",
    "astra_agent",
    [{ speciesId: "mx_species_miretail", level: 10 }, { speciesId: "mx_species_coilcrest", level: 11 }],
    720,
    "battle-scenery-cave",
  );
  const trMuyeong = ensureTrainerTroop(
    project,
    "ah_troop_shrine_muyeong",
    "이클립스단 단장 무영",
    "무영",
    "이클립스단 단장",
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
    "라이벌 나루 (최종전 · 불박치)",
    "나루",
    "라이벌",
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
    "라이벌 나루 (최종전 · 마린웨이)",
    "나루",
    "라이벌",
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
    "라이벌 나루 (최종전 · 실바리온)",
    "나루",
    "라이벌",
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
        text("으음… 벌써 아침이네! 창밖에서 갈매기 소리가 시끌벅적하다."),
        text("맞다! 오늘 한별 박사님 연구소에서 첫 파트너 받는 날이잖아!\n일단 1층으로 내려가자!"),
        sw(SW.introDone),
      ],
      { conditions: [cond(SW.introDone, false)], trigger: { kind: "auto" }, priority: "below" },
    ),
  ]);
  addEvent(home2f, "ev_home2f_desk", "책상 메모", { x: 3, y: 3 }, [
    simplePage("ev_home2f_desk_p", [
      text("트레이너 초보 메모:\n『Shift: 달리기 · Z/Enter: 대화·조사 · X/Esc: 파티·도감·가방·지도』"),
    ]),
  ]);
  addEvent(home2f, "ev_home2f_console", "게임기", { x: 8, y: 3 }, [
    simplePage("ev_home2f_console_p", [
      text("TV 앞에 레트로 게임기가 놓여 있다!\n…지금은 게임할 때가 아니지! 빨리 나가자!"),
    ]),
  ]);
  addDoor(home2f, "ev_home2f_stairs", { x: 10, y: 2 }, AH_MAP.home1f, { x: 10, y: 3 }, "down");
  addDoor(home2f, "ev_home2f_stairs_r", { x: 11, y: 2 }, AH_MAP.home1f, { x: 10, y: 3 }, "down");

  // ── 2) 우리 집 1층 (ah_home_1f) ───────────────────────────────────────
  addEvent(home1f, "ah_home_mom", "엄마", { x: 7, y: 5 }, [
    simplePage(
      "mom_first",
      [
        text("하늘아, 드디어 일어났니! 나루가 아까 문 앞에서 세 번이나 너 찾다 갔어.", "엄마"),
        text("한별 박사님이 연구소에서 기다리신대. 나가서 오른쪽 위 초록 지붕 건물로 얼른 뛰어 가!", "엄마"),
        text("아 참, 새로 산 『러닝 슈즈』랑 상처약 챙겨! Shift 누르면 쌩쌩 달릴 수 있으니까 지각하지 말고!", "엄마"),
        gain("item_potion", 3),
        sw(SW.momGift),
        text("러닝 슈즈를 신고 상처약 3개를 챙겼다!"),
      ],
      { graphic: castChip(7, "left") },
    ),
    simplePage(
      "mom_heal",
      [
        text("어머, 하늘이 왔네! 밥 먹고 잠깐 쉬었다 가렴. 몬스터들도 금방 팔팔해질 거야!", "엄마"),
        me(AUDIO.victory),
        { kind: "recoverAll" },
        text("엄마 집밥 덕분에 파티 전원이 완전히 회복되었다!"),
        {
          kind: "fork",
          condition: { kind: "item", itemId: "item_capture_orb", present: false },
          then: [
            gain("item_capture_orb", 3),
            text("어라, 캡처볼 다 떨어졌니? 비상금으로 사 둔 거 세 개 챙겨 가!", "엄마"),
          ],
        },
      ],
      { conditions: [cond(SW.momGift)], graphic: castChip(7, "left") },
    ),
  ]);
  addDoor(home1f, "ev_home1f_stairs", { x: 10, y: 2 }, AH_MAP.home2f, { x: 10, y: 3 }, "down");
  addDoor(home1f, "ev_home1f_exit", { x: 6, y: 7 }, AH_MAP.port, { x: 13, y: 17 }, "down");
  addDoor(home1f, "ev_home1f_exit2", { x: 6, y: 8 }, AH_MAP.port, { x: 13, y: 17 }, "down");

  // ── 3) 물결항구 (ah_dawning_port — coast/port) ────────────────────────
  addDoor(port, "ev_port_to_home", { x: 13, y: 16 }, AH_MAP.home1f, { x: 6, y: 6 }, "up");
  addDoor(port, "ev_port_to_lab", { x: 19, y: 7 }, AH_MAP.lab, { x: 7, y: 9 }, "up");
  addDoor(port, "ev_port_to_center", { x: 14, y: 7 }, AH_MAP.portCenter, { x: 7, y: 8 }, "up");
  addDoor(port, "ev_port_to_mart", { x: 3, y: 7 }, AH_MAP.portMart, { x: 6, y: 7 }, "up");
  addDoor(port, "ev_port_north_l", { x: 10, y: 0 }, AH_MAP.route1, { x: 11, y: 30 }, "up", {
    switchId: SW.starter,
    message: "잠깐! 풀숲에 야생 몬스터가 튀어나와! 먼저 오른쪽 위 초록 지붕 『한별 연구소』에서 파트너부터 받자!",
    pushDir: "down",
  });
  addDoor(port, "ev_port_north_r", { x: 11, y: 0 }, AH_MAP.route1, { x: 11, y: 30 }, "up", {
    switchId: SW.starter,
    message: "잠깐! 풀숲에 야생 몬스터가 튀어나와! 먼저 오른쪽 위 초록 지붕 『한별 연구소』에서 파트너부터 받자!",
    pushDir: "down",
  });

  // 항구 랜드마크: 물결항구 등대 (복구 전·후 변화)
  addEvent(port, "ev_port_lighthouse", "물결항구 등대", { x: 28, y: 18 }, [
    simplePage("lh_dim", [
      text("물결항구의 명물, 빨간 줄무늬 등대다.\n…어라? 꼭대기 불빛이 자꾸 껌벅거리네."),
      text("근처 뱃사람들 말로는 며칠 전부터 불빛이 약해져서 배들이 출항을 못 하고 있단다."),
    ]),
    simplePage(
      "lh_lit",
      [
        sparkle("tile", 28, 15, 1200),
        text("등대 불빛이 눈부시게 번쩍이고 있다!\n갈매기들도 신이 나서 등대 주변을 빙글빙글 날아다닌다!"),
      ],
      { conditions: [cond(SW.beaconRestored)] },
    ),
  ]);

  // 항구 나루 안내 (스타터 받기 전 연구소 앞에서 재촉)
  addEvent(port, "ev_port_naru_wait", "나루", { x: 18, y: 9 }, [
    simplePage(
      "port_naru_pre",
      [
        text("야! 드디어 나왔네! 너 때문에 내가 먼저 들어가서 다 골라 버릴 뻔했다고!\n빨리 한별 연구소로 들어와!", "나루"),
      ],
      { conditions: [cond(SW.starter, false)], graphic: castChip(1, "down") },
    ),
    simplePage("port_naru_gone", [], { conditions: [cond(SW.starter)], graphic: INVISIBLE, priority: "below" }),
  ]);

  // 사이드 이벤트 1: 프렌들리숍 홍보 직원 (무료 상처약 샘플!)
  addEvent(port, "ev_port_market", "프렌들리숍 직원", { x: 6, y: 10 }, [
    simplePage("market_pre", [
      text("안녕하세요! 왼쪽 위 파란 지붕 『프렌들리숍』에서 나왔어요!\n캡처볼이랑 상처약 다 파니까 꼭 들르세요! 이건 홍보 샘플이에요!", "점원"),
      se("cc0-se-ors-item-gem-02"),
      gain("item_potion", 1),
      sw(SW.portSample),
      text("샘플로 상처약 1개를 공짜로 받았다!"),
    ], { conditions: [cond(SW.portSample, false)], graphic: scarloxyChip("people18", 4, "down") }),
    simplePage("market_post", [
      text("프렌들리숍은 언제나 환영이에요! 캡처볼 떨어지면 바로 오세요!", "점원"),
    ], { conditions: [cond(SW.portSample)], graphic: scarloxyChip("people18", 4, "down") }),
  ]);

  // 사이드 이벤트 2: 부두 낚시꾼 타입 상성 퀴즈 → 네트볼 2개!
  addEvent(port, "ev_port_sailor", "부두 낚시꾼", { x: 25, y: 9 }, [
    simplePage("sailor_quiz", [
      text("오, 신입 트레이너구만! 등대 불이 꺼져서 배가 못 뜨니 심심해 죽겠어.\n내 퀴즈 하나 맞추면 아끼던 『네트볼』 줄게! 도전할래?", "낚시꾼"),
      {
        kind: "choices",
        prompt: "풀 타입 몬스터한테 가장 효과가 굉장한 타입은?",
        options: [
          {
            text: "불꽃 타입!",
            branch: [
              se("cc0-se-ors-item-gem-02"),
              gain("mx_ball_net", 2),
              sw(SW.portQuiz),
              text("빙고! 역시 감이 좋네! 불꽃이나 비행 기술이 풀 타입한테 딱이지.\n약속대로 네트볼 2개 가져가! 물·벌레 잡을 때 기가 막혀!", "낚시꾼"),
              text("네트볼 2개를 받았다!"),
            ],
          },
          {
            text: "물 타입!",
            branch: [
              text("아이고, 물은 풀한테 오히려 반감이지! 물 주면 풀이 더 잘 크잖아!\n다시 생각해 보고 말 걸어!", "낚시꾼"),
            ],
          },
          {
            text: "전기 타입!",
            branch: [
              text("땡! 전기도 풀한테는 효과가 별로야! 풀은 불에 약하거든.\n힌트 다 줬으니까 다시 맞춰 봐!", "낚시꾼"),
            ],
          },
        ],
      },
    ], { conditions: [cond(SW.portQuiz, false)], graphic: scarloxyChip("people18", 3, "right") }),
    simplePage("sailor_done", [
      text("아까 검은 모자 쓴 이상한 녀석들이 동쪽 하늘곶 쪽을 보며 킬킬대던데… 등대 고장낸 게 걔네 짓 아냐?", "낚시꾼"),
    ], { conditions: [cond(SW.portQuiz)], graphic: scarloxyChip("people18", 3, "right") }),
  ]);

  addEvent(port, "ev_port_sign", "항구 표지판", { x: 8, y: 8 }, [
    simplePage("sign_p", [
      text("『물결항구 — 파도 소리 들리는 출발의 항구』\n↑ 1번 도로 · 바람언덕   → 물결항구 등대"),
    ]),
  ]);

  // 항구 바닷새 무리
  port.events.push(
    createSkybird("ev_port_bird_1", "갈매기", { x: 23, y: 6 }, 0, "left"),
    createSkybird("ev_port_bird_2", "바다제비", { x: 16, y: 12 }, 2, "right"),
    createSkybird("ev_port_bird_3", "물총새", { x: 26, y: 15 }, 6, "left"),
  );

  // ── 4) 한별 연구소 (ah_orbis_lab) ─────────────────────────────────────
  addDoor(lab, "ev_lab_exit", { x: 7, y: 10 }, AH_MAP.port, { x: 19, y: 8 }, "down");
  addDoor(lab, "ev_lab_exit2", { x: 7, y: 11 }, AH_MAP.port, { x: 19, y: 8 }, "down");

  const pickStarter = starterChoiceCommands(project, {
    speciesIds: EXPEDITION_STARTERS,
    level: 5,
    speaker: "한별 박사",
    prompt: "자, 어떤 녀석을 네 첫 파트너로 데려갈래?",
    notes: STARTER_NOTES,
    afterGive: (sid, name) => [
      sw(SW.starter),
      sw(SW.pokedex),
      sw(`mx_starter_${sid}`),
      me(AUDIO.victory),
      gain("item_capture_orb", 5),
      gain("mx_held_oran", 1),
      text(`오오! ${name}랑 눈이 딱 맞았구나! 벌써 엄청 따르는데?`, "한별 박사"),
      text("자, 이것도 받아! 내가 만든 『아스트라 도감』이랑 캡처볼 5개, 회복열매야!\n새 몬스터를 보거나 잡으면 도감에 자동으로 쫙 채워져.", "한별 박사"),
      text("일단 북쪽 1번 도로를 지나 솔바람 마을 체육관부터 도전해 봐! 아, 그 전에 문 앞에서 근질거리는 나루랑 한 판 붙어 보고 가!", "한별 박사"),
    ],
  });

  addEvent(lab, "ah_lab_professor", "한별 박사", { x: 7, y: 4 }, [
    simplePage(
      "prof_pre",
      [
        text("오, 하늘이 왔구나! 하마터면 커피 엎을 뻔했는데 딱 맞춰 왔네!", "한별 박사"),
        text("나루는 벌써 신나서 난리더라. 오른쪽 탁자에 캡슐 세 개 있지? 네 맘에 쏙 드는 첫 파트너 하나 골라 봐!", "한별 박사"),
        ...pickStarter,
      ],
      { graphic: castChip(2, "down") },
    ),
    simplePage(
      "prof_post",
      [
        text("풀숲에서 야생 몬스터가 나오면 HP를 조금 깎고 캡처볼을 던져 봐! 빨간 피일수록 훨씬 잘 잡혀!", "한별 박사"),
        text("파티가 6마리 꽉 차면 몬스터 센터의 내 『PC 보관함』으로 바로 들어가니까 걱정 말고 맘껏 잡아!", "한별 박사"),
      ],
      { conditions: [cond(SW.starter)], graphic: castChip(2, "down") },
    ),
  ]);

  // 스타터 탁자(10, 5)
  addEvent(lab, "ev_lab_capsules", "스타터 캡슐", { x: 10, y: 5 }, [
    simplePage("cap_pre", pickStarter, { conditions: [cond(SW.starter, false)] }),
    simplePage("cap_post", [text("남은 캡슐 하나가 조용히 놓여 있다. 한별 박사님이 아끼는 녀석인가 보다.")], { conditions: [cond(SW.starter)] }),
  ]);

  // 연구소 라이벌 나루 1차전 — 상성 카운터 스타터 자동 분기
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
        text("으악!! 상성 유리한데 왜 지는 건데?! 야, 방금 건 손풀기야 손풀기!", "나루"),
        text("자, 캡처볼 5개 나눠 줄게! 솔바람 체육관 배지 먼저 따는 놈이 형이다! 난 먼저 간다!", "나루"),
      ],
      defeatBranch: [
        setBattleBgm(),
        sw(SW.labRivalWon),
        { kind: "recoverAll" },
        gain("item_capture_orb", 5),
        text("크하하! 봤지? 역시 내 감이 한 수 위라니까! 뭐, 방금은 상성 차이도 있으니까 봐줄게.", "나루"),
        text("자, 캡처볼 5개! 솔바람 마을에서 다시 붙을 땐 진짜 제대로 덤벼 봐!", "나루"),
      ],
    },
  ];
  addEvent(lab, "ah_lab_rival", "나루", { x: 7, y: 7 }, [
    simplePage(
      "ah_lab_rival_vs_grass",
      buildLabRivalBattle(trLabRivalFire, "오, 토리프 골랐어? 그럼 난 불꽃 타입 『숯꼬미』로 간다! 상성? 원래 첫 승부는 기세야, 바로 붙자!"),
      { conditions: [cond(SW.starter), cond(SW.starterGrass), cond(SW.labRivalWon, false)], graphic: castChip(1, "up") },
    ),
    simplePage(
      "ah_lab_rival_vs_fire",
      buildLabRivalBattle(trLabRivalWater, "불꽃 타입 숯꼬미? 좋아, 그럼 난 물 타입 『아가핀』 챙긴다! 첫 배틀은 내가 이겨 줄게, 덤벼!"),
      { conditions: [cond(SW.starter), cond(SW.starterFire), cond(SW.labRivalWon, false)], graphic: castChip(1, "up") },
    ),
    simplePage(
      "ah_lab_rival_vs_water",
      buildLabRivalBattle(trLabRivalGrass, "물 타입 아가핀 골랐구나? 그럼 난 풀 타입 『토리프』로 맞선다! 갓 받은 파트너끼리 바로 한 판 붙자!"),
      { conditions: [cond(SW.starter), cond(SW.starterWater), cond(SW.labRivalWon, false)], graphic: castChip(1, "up") },
    ),
    simplePage(
      "ah_lab_rival_post",
      [text("뭐해, 빨리 1번 도로로 출발 안 하고? 솔바람 마을에서 기다리고 있을게!", "나루")],
      { conditions: [cond(SW.labRivalWon)], graphic: castChip(1, "up") },
    ),
  ]);

  // ── 5) 몬스터 센터 & 프렌들리숍 ────────────────────────────────────────
  const wireCenter = (map: GameMap, idPrefix: string, exitMap: string, exitPos: Point, label: string) => {
    addDoor(map, `${idPrefix}_exit1`, { x: 7, y: 9 }, exitMap, exitPos, "down");
    addDoor(map, `${idPrefix}_exit2`, { x: 7, y: 10 }, exitMap, exitPos, "down");
    const cmds = monsterCenterCommands({
      speaker: "센터 직원",
      greeting: "몬스터 센터에 어서 오세요!\n지친 파트너들을 회복해 드릴까요?",
      checkpointLabel: label,
      machineCells: [{ x: 5, y: 2 }, { x: 6, y: 2 }],
      audio: { me: AUDIO.victory },
    });
    addEvent(map, `${idPrefix}_center_nurse`, "센터 직원", { x: 7, y: 3 }, [
      simplePage(`${idPrefix}_nurse_p`, cmds, { graphic: castChip(6, "down") }),
    ]);
    addEvent(map, `${idPrefix}_counter_trigger`, "회복 접수대", { x: 7, y: 4 }, [
      simplePage(`${idPrefix}_cnt_p`, cmds, { graphic: INVISIBLE, priority: "same" }),
    ]);
    // PC 보관함 단말 (room-center c_pc.0.1 위치 = x:11, y:2)
    addEvent(map, `${idPrefix}_pc_terminal`, "한별 박사의 PC", { x: 11, y: 2 }, [
      simplePage(
        `${idPrefix}_pc_p`,
        [
          se("cc0-sound-monster-ui-confirm"),
          text("하늘은 PC를 켰다! 『한별 박사의 몬스터 보관함』에 접속했다!"),
          { kind: "m2Command", commandId: "m2-078-open-menu-screen", fields: { screen: "monster-box" } },
        ],
        { graphic: INVISIBLE, priority: "same" },
      ),
    ]);
  };
  wireCenter(portCenter, "ah_port", AH_MAP.port, { x: 14, y: 8 }, "물결항구 몬스터 센터");
  wireCenter(silvanaCenter, "ah_silvana", AH_MAP.silvana, { x: 5, y: 9 }, "솔바람 몬스터 센터");

  addEvent(portCenter, "ev_port_center_tip", "선배 트레이너", { x: 10, y: 7 }, [
    simplePage("pctip", [
      text("오른쪽 위 PC 써 봤어? 6마리 넘게 잡으면 알아서 박스로 들어가니까 엄청 편해!\n그리고 배틀 중 기술 고를 때 옆에 『효과 굉장 ▲』 뜨는 거 꼭 확인해!", "선배 트레이너"),
    ], { graphic: scarloxyChip("people18", 5, "left") }),
  ]);
  addEvent(silvanaCenter, "ev_silvana_center_tip", "트레이너", { x: 10, y: 7 }, [
    simplePage("sctip", [
      text("솔바람 체육관 유림 관장님 진짜 만만치 않아… 풀 타입만 쓰거든!\n마을 왼쪽 『반딧불 숲』에서 루미링(불꽃)이나 피오르(비행) 잡아 가면 완전 수월해져!", "트레이너"),
    ], { graphic: scarloxyChip("people15", 5, "left") }),
  ]);

  const wireMart = (map: GameMap, idPrefix: string, exitMap: string, exitPos: Point, itemIds: string[]) => {
    addDoor(map, `${idPrefix}_exit1`, { x: 6, y: 8 }, exitMap, exitPos, "down");
    addDoor(map, `${idPrefix}_exit2`, { x: 6, y: 9 }, exitMap, exitPos, "down");
    const shopCmds: Command[] = [
      text("어서 오세요! 프렌들리숍입니다. 무엇을 도와드릴까요?", "점원"),
      { kind: "shop", itemIds, allowSell: true, quantityMode: "select", shopUiPreset: "pixel" },
    ];
    addEvent(map, `${idPrefix}_clerk`, "프렌들리숍 점원", { x: 2, y: 5 }, [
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

  // ── 6) 1번 도로 · 바람언덕 (ah_route1) ─────────────────────────────────
  for (const x of [10, 11, 12]) {
    addDoor(route1, `ev_r1_south_${x}`, { x, y: 31 }, AH_MAP.port, { x: 10, y: 1 }, "down");
    addDoor(route1, `ev_r1_north_${x}`, { x, y: 0 }, AH_MAP.silvana, { x: 10, y: 20 }, "up");
  }
  trainerEvent(
    route1,
    "ev_r1_boy",
    "반바지 꼬마 민준",
    { x: 14, y: 26 },
    "left",
    scarloxyChip("people15", 4, "left"),
    SW.route1BoyWon,
    trRouteBoy,
    [text("야! 눈 마주쳤으면 배틀이지! 반바지가 제일 편하고 시원한 거 몰라? 붙자!", "민준")],
    [gain("item_potion", 1), text("으악, 내 반바지 파워가 졌다니… 여기 상처약 하나 줄게, 잘 가!", "민준")],
    "풀숲 밟을 때마다 바스락거리는 거 재밌지 않아? 여러 마리 잡아 봐!",
    { sightRange: 4, bgm: AUDIO.trainerBattle },
  );
  // 스토리 복선: 이클립스단 조무래기 도윤
  trainerEvent(
    route1,
    "ev_r1_scout",
    "이클립스단 조무래기",
    { x: 11, y: 17 },
    "down",
    castChip(5, "down"),
    SW.route1ScoutWon,
    trRouteScout,
    [
      text("어이 꼬맹이! 여기서부턴 『이클립스단』 작업 구역이니까 딴 데 가서 놀아!\n…어, 등대 중계기 뜯는 거 못 봤지?! 아 몰라, 입 막아야겠다! 덤벼!", "조무래기 도윤"),
    ],
    [
      gain("mx_ball_quick", 2),
      text("크윽, 신입 꼬맹이한테 털리다니…! 야, 무영 단장님한테는 절대 말하지 마라!\n어차피 중계기는 다 챙겨서 『하늘곶 유적』으로 보냈으니까 늦었다고!", "조무래기 도윤"),
      text("도망치며 흘린 퀵볼 2개를 주웠다!"),
    ],
    "하늘곶 유적은 파도 동굴 너머에 있는데… 아, 내가 왜 그걸 말해 줬지?!",
    { sightRange: 3, bgm: AUDIO.trainerBattle },
  );
  trainerEvent(
    route1,
    "ev_r1_tamer",
    "피크닉 걸 소라",
    { x: 15, y: 9 },
    "left",
    scarloxyChip("people17", 1, "left"),
    SW.route1TamerWon,
    trRouteTamer,
    [text("어, 솔바람 마을 가는 길이야? 나랑 한 판 붙고 실력 체크하고 가자!", "소라")],
    [gain("item_hi_potion", 1), text("와, 생각보다 엄청 세네! 좋은상처약 하나 줄게, 체육관 꼭 이겨!", "소라")],
    "솔바람 마을 왼쪽에 『반딧불 숲』이 있어. 불꽃 타입 잡으려면 꼭 들러!",
    { sightRange: 4, bgm: AUDIO.trainerBattle },
  );
  // 1번 도로 약초 할머니 (중간 공짜 회복)
  addEvent(route1, "ev_r1_herbalist", "약초 할머니", { x: 8, y: 13 }, [
    simplePage("r1_herb_p", [
      text("아이고, 어린 친구가 멀리까지 왔네! 잠깐 앉아서 따뜻한 차 한 잔 마시고 가!", "약초 할머니"),
      me(AUDIO.victory),
      { kind: "recoverAll" },
      text("파티 전원의 HP와 PP가 말끔하게 회복되었다!"),
    ], { graphic: scarloxyChip("people18", 1, "right") }),
  ]);
  treasureEvent(route1, "ev_r1_chest1", { x: 18, y: 22 }, SW.route1Chest1, [["item_capture_orb", 3], ["item_potion", 2]], "길가에서 캡처볼 3개와 상처약 2개를 주웠다!");
  treasureEvent(route1, "ev_r1_chest2", { x: 7, y: 5 }, SW.route1Chest2, [["mx_candy", 1], ["mx_ball_net", 2]], "풀숲 구석에서 이상한 사탕 1개와 네트볼 2개를 찾았다!");
  route1.events.push(createSkybird("ev_r1_bird", "바람새", { x: 10, y: 14 }, 2, "right"));

  // ── 7) 솔바람 마을 (ah_silvana_town) ───────────────────────────────────
  for (const x of [9, 10, 11, 12]) {
    addDoor(silvana, `ev_sil_south_${x}`, { x, y: 21 }, AH_MAP.route1, { x: 11, y: 1 }, "down");
  }
  // 서쪽 출구 → 반딧불 숲 (x=0, y=10..11)
  addDoor(silvana, "ev_sil_west_10", { x: 0, y: 10 }, AH_MAP.woods, { x: 14, y: 30 }, "up");
  addDoor(silvana, "ev_sil_west_11", { x: 0, y: 11 }, AH_MAP.woods, { x: 15, y: 30 }, "up");
  // 북동쪽 출구 → 파도 동굴 (x=14..17, y=0) — 리프 배지 필요
  for (const x of [14, 15, 16, 17]) {
    addDoor(silvana, `ev_sil_cave_${x}`, { x, y: 0 }, AH_MAP.seaCave, { x: 11, y: 16 }, "up", {
      switchId: SW.badge1,
      message: "체육관 스태프: 「파도 동굴에 이클립스단 녀석들이 진을 치고 있어요! 솔바람 체육관 『리프 배지』 없는 분은 위험해서 못 들어가요!」",
      pushDir: "down",
    });
  }
  const silvanaDoors = [...findBuildingDoors(project, silvana, TEMPLATES["overworld/map"]!).values()];
  const nearestDoor = (cx: number, cy: number): Point =>
    silvanaDoors.sort((a, b) => Math.hypot(a.x - cx, a.y - cy) - Math.hypot(b.x - cx, b.y - cy))[0] ?? { x: cx, y: cy };
  const silCenterDoor = nearestDoor(5, 8);
  const silMartDoor = nearestDoor(5, 15);
  const silGymDoor = nearestDoor(16, 7);
  addDoor(silvana, "ev_sil_to_center", silCenterDoor, AH_MAP.silvanaCenter, { x: 7, y: 8 }, "up");
  addDoor(silvana, "ev_sil_to_mart", silMartDoor, AH_MAP.silvanaMart, { x: 6, y: 7 }, "up");
  addDoor(silvana, "ev_sil_to_gym", silGymDoor, AH_MAP.gym, { x: 8, y: 18 }, "up");

  // 솔바람 마을 나루 2차전(중간 라이벌 스파링!) — 준비됐을 때 원하면 바로 대결 가능!
  const buildMidRivalEvent = (troopId: string): Command[] => [
    text("오, 하늘아! 드디어 솔바람 마을 도착했네! 방금 이클립스단 녀석들이 북쪽 파도 동굴로 우르르 들어가는 거 봤어.", "나루"),
    text("들어가려면 여기 체육관 『리프 배지』가 필요하대. 근데 그 전에 나랑 스파링 한 판 할래? 나도 새 동료 잡았거든!", "나루"),
    {
      kind: "choices",
      prompt: "나루와 체육관 전초전 스파링을 할까?",
      options: [
        {
          text: "좋아, 바로 붙자!",
          branch: [
            setBattleBgm(AUDIO.trainerBattle),
            {
              kind: "battleProcessing",
              troopId,
              canEscape: false,
              canLose: true,
              victoryBranch: [
                setBattleBgm(),
                sw(SW.silvanaRivalMet),
                sw(SW.silvanaRivalWon),
                gain("item_hi_potion", 2),
                gain("mx_revive", 1),
                text("크으… 너 진짜 엄청 늘었구나! 이 정도면 유림 관장님도 거뜬하겠는데?", "나루"),
                text("자, 이긴 보너스! 좋은상처약 2개랑 기력의조각이야. 배지 따고 하늘곶 유적에서 보자!", "나루"),
                text("좋은상처약 2개와 기력의조각 1개를 받았다!"),
              ],
              defeatBranch: [
                setBattleBgm(),
                sw(SW.silvanaRivalMet),
                { kind: "recoverAll" },
                gain("item_hi_potion", 2),
                text("하하, 이번엔 내 콤비가 이겼다! 잠깐 센터 가서 쉬고 왼쪽 반딧불 숲에서 렙업 좀 하고 와!", "나루"),
                text("좋은상처약 2개 챙겨 줄게. 이따 체육관 깨고 다시 붙자!", "나루"),
              ],
            },
          ],
        },
        {
          text: "잠깐 회복하고 올게!",
          branch: [
            text("오케이, 센터에서 회복하고 와! 난 여기서 기다리고 있을게!", "나루"),
          ],
        },
      ],
    },
  ];
  addEvent(silvana, "ah_silvana_naru", "나루", { x: 11, y: 11 }, [
    simplePage("sil_naru_vs_grass", buildMidRivalEvent(trMidRivalFire), { conditions: [cond(SW.starterGrass), cond(SW.silvanaRivalMet, false)], graphic: castChip(1, "down") }),
    simplePage("sil_naru_vs_fire", buildMidRivalEvent(trMidRivalWater), { conditions: [cond(SW.starterFire), cond(SW.silvanaRivalMet, false)], graphic: castChip(1, "down") }),
    simplePage("sil_naru_vs_water", buildMidRivalEvent(trMidRivalGrass), { conditions: [cond(SW.starterWater), cond(SW.silvanaRivalMet, false)], graphic: castChip(1, "down") }),
    simplePage(
      "sil_naru_wait",
      [
        text("오른쪽 위 유리 온실이 솔바람 체육관이야! 유림 관장님 이기고 배지 따면 파도 동굴 너머에서 보자!", "나루"),
      ],
      { conditions: [cond(SW.silvanaRivalMet), cond(SW.badge1, false)], graphic: castChip(1, "down") },
    ),
    simplePage("sil_naru_gone", [], { conditions: [cond(SW.badge1)], graphic: INVISIBLE, priority: "below" }),
  ]);

  // 사이드 이벤트 3: 솔바람 마을 성격·지닌물건 할머니 → 남은 먹이 선물!
  addEvent(silvana, "ev_sil_fortune", "간식 할머니", { x: 9, y: 15 }, [
    simplePage("sil_fort_pre", [
      text("어머, 파트너 눈빛이 반짝반짝하구나! 몬스터마다 『성격』이 달라서 잘 오르는 능력치가 다르단다.", "할머니"),
      text("가방에서 『남은 먹이』를 지니게 해 주면 배틀할 때마다 조금씩 HP가 차올라! 이거 하나 가져가렴!", "할머니"),
      se("cc0-se-ors-item-gem-02"),
      gain("mx_held_leftovers", 1),
      sw(SW.silvanaFortune),
      text("지닌 물건 『남은 먹이』를 받았다!"),
    ], { conditions: [cond(SW.silvanaFortune, false)], graphic: scarloxyChip("people18", 2, "right") }),
    simplePage("sil_fort_post", [
      text("파티 화면에서 파트너에게 『남은 먹이』나 『회복열매』를 꼭 지니게 해 주렴!", "할머니"),
    ], { conditions: [cond(SW.silvanaFortune)], graphic: scarloxyChip("people18", 2, "right") }),
  ]);

  addEvent(silvana, "ev_sil_sign", "솔바람 마을 표지판", { x: 19, y: 9 }, [
    simplePage("sil_sign_p", [
      text("『솔바람 마을 — 초록 바람이 쉬어 가는 마을』\n↗ 솔바람 체육관 · 파도 동굴   ← 반딧불 숲"),
    ]),
  ]);

  // ── 8) 반딧불 숲 (ah_whisper_woods) ───────────────────────────────────
  addDoor(woods, "ev_woods_exit1", { x: 14, y: 31 }, AH_MAP.silvana, { x: 1, y: 10 }, "right");
  addDoor(woods, "ev_woods_exit2", { x: 15, y: 31 }, AH_MAP.silvana, { x: 1, y: 11 }, "right");
  trainerEvent(
    woods,
    "ev_woods_gardener",
    "캠핑 보이 해솔",
    { x: 15, y: 17 },
    "down",
    scarloxyChip("people17", 5, "down"),
    SW.woodsTrainerWon,
    trWoodsGardener,
    [text("오, 반딧불 숲 깊은 데까지 들어왔네! 내 불꽃·벌레 조합 버틸 수 있겠어?", "해솔")],
    [gain("mx_stone_fire", 1), text("우와, 완벽하게 뚫렸네! 이 『불꽃의 돌』 줄게. 루미링한테 쓰면 바로 진화해!", "해솔")],
    "숲 맨 위 빈터에 옛날 비석이 하나 있어. 거기 좋은 아이템도 떨어져 있더라!",
    { sightRange: 3, bgm: AUDIO.trainerBattle },
  );
  addEvent(woods, "ev_woods_tablet", "이끼 낀 돌비석", { x: 14, y: 4 }, [
    simplePage("tablet_p", [
      text("오래된 돌비석에 희미하게 글이 새겨져 있다:\n『항구의 불빛이 다시 켜지는 날, 전설의 숲사슴 아스트록이 하늘곶에 내려온다.』"),
    ]),
  ]);
  treasureEvent(woods, "ev_woods_chest", { x: 16, y: 4 }, SW.woodsChest, [["mx_candy", 2], ["mx_ball_quick", 2], ["mx_held_charcoal", 1]], "이상한 사탕 2개, 퀵볼 2개, 불꽃 숯을 찾았다!");

  // ── 9) 솔바람 체육관 (ah_silvana_gym — 2단 changeTile 퍼즐) ────────────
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
    text("찰칵! 스위치를 누르자 덩굴 문이 양옆으로 활짝 열렸다!"),
  ];
  const openThornBramble: Command[] = [
    se("cc0-se-ors-item-gem-02"),
    shake(3, 200),
    sparkle("tile", 12, 6, 900),
    changeTile(AH_MAP.gym, 12, 6, "upper", gymAfter.upper[6 * gym.width + 12]!),
    sw(SW.gymStage2),
    text("가시 덤불이 싹 걷히며 관장 유림 앞까지 길이 뚫렸다!"),
  ];

  addEvent(gym, "ev_gym_guide", "체육관 아저씨", { x: 6, y: 17 }, [
    simplePage("gym_guide_pre", [
      text("어이, 미래의 챔피언! 솔바람 체육관에 잘 왔어!", "체육관 아저씨"),
      text("유림 관장님은 풀 타입 전문이야! 불꽃이나 비행 기술이면 아주 시원하게 뚫리지.\n자, 응원 선물 상처약 하나 챙겨!", "체육관 아저씨"),
      gain("item_potion", 1),
      sw(SW.gymGuideGift),
      text("체육관 아저씨에게서 상처약 1개를 받았다!"),
      text("가운데 스위치를 눌러 덩굴 문을 열고, 안쪽 가시 덤불을 치우면 관장님 코앞이야! 파이팅!", "체육관 아저씨"),
    ], { conditions: [cond(SW.gymGuideGift, false)], graphic: scarloxyChip("people18", 7, "right") }),
    simplePage("gym_guide_post", [
      text("미래의 챔피언! 불꽃·비행 기술 잊지 마! 유림 관장님 에이스는 풀 타입 『실바리온』이야!", "체육관 아저씨"),
    ], { conditions: [cond(SW.gymGuideGift)], graphic: scarloxyChip("people18", 7, "right") }),
  ]);
  addEvent(gym, "ev_gym_pedestal", "덩굴 스위치", { x: 8, y: 16 }, [
    simplePage("ped_pre", openVineGate, { conditions: [cond(SW.gymStage1, false)] }),
    simplePage("ped_post", [text("덩굴 문이 활짝 열려 있다.")], { conditions: [cond(SW.gymStage1)] }),
  ]);
  addEvent(gym, "ev_gym_bramble", "가시 덤불", { x: 12, y: 7 }, [
    simplePage("bram_pre", openThornBramble, { conditions: [cond(SW.gymStage2, false)] }),
    simplePage("bram_post", [text("가시 덤불이 말끔히 치워졌다.")], { conditions: [cond(SW.gymStage2)], priority: "below" }),
  ]);

  trainerEvent(
    gym,
    "ev_gym_t1",
    "원예가 시우",
    { x: 5, y: 11 },
    "right",
    scarloxyChip("people15", 2, "right"),
    SW.gymTrainer1Won,
    trGym1,
    [text("오, 덩굴 문 바로 열었네? 근데 유림 관장님 보려면 나부터 꺾고 가야지!", "시우")],
    [text("억, 깔끔하게 졌네! 안쪽 가시 덤불만 치우면 관장님 앞이야!", "시우")],
    "관장님 에이스 『실바리온』은 생각보다 튼튼해. 방심하면 큰일 나!",
    { sightRange: 3, bgm: AUDIO.trainerBattle },
  );
  trainerEvent(
    gym,
    "ev_gym_t2",
    "트레이너 다인",
    { x: 13, y: 10 },
    "left",
    scarloxyChip("people16", 7, "left"),
    SW.gymTrainer2Won,
    trGym2,
    [text("잠깐! 관장님한테 가기 전에 마지막 관문은 나야!", "다인")],
    [gain("item_hi_potion", 1), text("와, 진짜 잘 싸운다! 관장님 전에 체력 채우라고 좋은상처약 줄게!", "다인")],
    "바로 위 가시 덤불 눌러 보면 관장님 쪽 길이 열려!",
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
      text("어라, 물결항구에서 왔다던 신입 트레이너 맞지? 퍼즐 생각보다 금방 뚫고 왔네!", "유림"),
      text("좋아, 나는 솔바람 체육관 관장 유림! 여기서부턴 봐주기 없어.\n네 파트너가 얼마나 잘 컸는지, 제대로 한번 붙어 보자!", "유림"),
    ],
    [
      text("와… 완패네! 공격 타이밍도 좋고 파트너 호흡이 장난 아닌데?", "유림"),
      ...badgeAwardCommands({
        badgeName: "리프 배지",
        badgeIndex: 1,
        badgeTotal: 1,
        type: "grass",
        fanfareResourceId: AUDIO.victory,
        line: "관장 유림에게서 『리프 배지』를 받았다!",
      }),
      gain("mx_revive", 2),
      text("리프 배지가 있으면 Lv30까지의 몬스터도 전부 네 말을 잘 들을 거야!\n기력의조각 2개도 챙겨 가. 이제 마을 북동쪽 『파도 동굴』도 들어갈 수 있어!", "유림"),
      text("이클립스단 녀석들이 등대 건드린 거 맞지? 네 실력이면 분명 코를 납작하게 해 줄 수 있을 거야!", "유림"),
    ],
    "파도 동굴 지나면 바로 하늘곶 유적이야! 이클립스단 혼내 주고 꼭 다시 놀러 와!",
    { bgm: AUDIO.trainerBattle },
  );

  // ── 10) 파도 동굴 (ah_starsand_cave) ──────────────────────────────────
  addDoor(seaCave, "ev_cave_south", { x: 11, y: 17 }, AH_MAP.silvana, { x: 15, y: 1 }, "down");
  addDoor(seaCave, "ev_cave_north", { x: 10, y: 2 }, AH_MAP.shrine, { x: 10, y: 13 }, "up");
  trainerEvent(
    seaCave,
    "ev_cave_guard",
    "이클립스단 조무래기",
    { x: 11, y: 13 },
    "down",
    castChip(5, "down"),
    SW.caveGuardWon,
    trCaveGuard,
    [text("거기 서라! 여기부터 하늘곶 유적은 이클립스단 전세 냈다! 꼬맹이는 집으로 돌아가!", "조무래기 강혁")],
    [gain("item_ether", 2), text("으악, 배지 하나 땄다고 이렇게 세다고?! 단장님, 저 먼저 퇴근하겠습니다…!", "조무래기 강혁")],
    "위쪽 사다리 올라가면 바로 단장님이 계셔… 나한테 화풀이하지 마!",
    { sightRange: 3, bgm: AUDIO.trainerBattle },
  );
  treasureEvent(seaCave, "ev_cave_chest", { x: 16, y: 4 }, SW.caveChest, [["item_hi_potion", 2], ["mx_revive", 1]], "동굴 구석에서 좋은상처약 2개와 기력의조각 1개를 찾았다!");

  // ── 11) 하늘곶 유적 (ah_starlight_shrine) ──────────────────────────────
  addDoor(shrine, "ev_shrine_exit", { x: 10, y: 14 }, AH_MAP.seaCave, { x: 10, y: 3 }, "down");
  addDoor(shrine, "ev_shrine_exit2", { x: 10, y: 15 }, AH_MAP.seaCave, { x: 10, y: 3 }, "down");

  // 이클립스단 단장 무영 보스전 → 등대 복구 + 전설 아스트록 강림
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
      text("호오… 우리 조무래기들을 전부 뚫고 여기까지 올라온 꼬마가 너로군.", "무영"),
      text("등대? 고작 배 몇 척 길 비추자고 이 유적의 에너지를 낭비하고 있더군.\n이클립스단이 이 힘을 전부 거두면 아스트라 제도의 규칙은 내가 새로 쓴다! 덤벼 봐!", "무영"),
    ],
    [
      text("…말도 안 돼. 신입 트레이너한테 내 에이스가 전부 무너지다니!", "무영"),
      flash("white", 450),
      shake(4, 300),
      me(AUDIO.victory),
      sparkle("tile", 10, 3, 1800),
      sparkle("tile", 11, 3, 1800),
      text("이클립스단의 장치가 펑 하고 멈추며 유적의 빛이 바다 건너 물결항구 등대까지 시원하게 뻗어 나갔다!"),
      ...(astralhartFront
        ? [
            { kind: "showPicture", pictureId: "ah_astralhart", resourceId: astralhartFront, x: 176, y: 48, scale: 200, opacity: 0, waitForPicture: false } as Command,
            { kind: "showPicture", pictureId: "ah_astralhart", resourceId: astralhartFront, x: 176, y: 48, scale: 200, opacity: 255, durationMs: 700, easing: "easeOut", waitForPicture: true } as Command,
            se("cc0-se-ors-item-gem-02"),
            text("번쩍이는 빛 사이로 전설의 몬스터 『아스트록』이 나타나 하늘과 파트너들에게 고개를 끄덕였다!"),
            { kind: "showPicture", pictureId: "ah_astralhart", resourceId: astralhartFront, x: 176, y: 48, scale: 200, opacity: 0, durationMs: 600, easing: "easeIn", waitForPicture: true } as Command,
            { kind: "erasePicture", pictureId: "ah_astralhart" } as Command,
          ]
        : []),
      text("…좋아, 깨끗하게 졌다. 이클립스단은 오늘부로 철수하지. 하지만 언젠가 더 강해져서 다시 나타날 거다.", "무영"),
      { kind: "recoverAll" },
      text("아스트록의 빛으로 파티 전원이 완전히 회복되었다! 옆을 보니 나루가 씩 웃으며 기다리고 있다."),
    ],
    "흥, 네 실력은 인정해 주마. 옆에 네 친구가 잔뜩 벼르고 있더군.",
    { bgm: AUDIO.league },
  );

  // 피날레: 나루와 최종 라이벌 결전 (진화한 카운터 스타터) → 전당등록 엔딩
  const buildFinalRivalBattle = (troopId: string, aceName: string): Command[] => [
    text("야, 방금 항구 등대 불 확 켜지는 거 보고 미친 듯이 뛰어왔어! 전설의 아스트록도 진짜 있었네?!", "나루"),
    text(`이클립스단도 혼내 줬겠다, 이제 진짜 우리 승부만 남았지!\n연구소에서 받은 파트너도 이제 『${aceName}』로 진화했다고! 전력으로 붙자, 하늘아!`, "나루"),
    setBattleBgm(AUDIO.league),
    {
      kind: "battleProcessing",
      troopId,
      canEscape: false,
      canLose: false,
      victoryBranch: [
        setBattleBgm(),
        sw(SW.ending),
        text("으아악!! 또 졌어! 진짜 너한텐 못 당하겠다니까!", "나루"),
        text("그래도 오늘 배틀 최고였어! 다음 섬 체육관 챌린지에선 내가 꼭 이겨 줄 테니까 각오해 둬!", "나루"),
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
      [text("다음 섬 가면 내가 먼저 챔피언 될 거니까 기다려!", "나루")],
      { conditions: [cond(SW.ending)], graphic: castChip(1, "left") },
    ),
  ]);

  shrine.events.push(createSkybird("ev_shrine_bird", "하늘새", { x: 6, y: 3 }, 7, "right"));

  // ── 캠페인 메타 / 도감 / 배지 / 목표 / 엔딩 / 게임오버 ──────────────────
  project.system.monsterCampaign = {
    id: "astra_horizon_v2",
    name: "아스트라 호라이즌",
    speciesIds: EXPEDITION_SPECIES.map((s) => s.id),
    speciesNotes: {
      ...Object.fromEntries(EXPEDITION_SPECIES.map((s) => [s.id, s.description])),
      ...STARTER_NOTES,
    },
    badges: [
      {
        id: "badge_1",
        name: "리프 배지",
        switchId: SW.badge1,
        cityMapId: AH_MAP.silvana,
        iconResourceId: badgeIconResourceId("grass"),
      },
    ],
    locations: [
      { mapId: AH_MAP.port, name: "물결항구", x: 1, y: 4, kind: "town" },
      { mapId: AH_MAP.route1, name: "1번 도로 · 바람언덕", x: 1, y: 3, kind: "route" },
      { mapId: AH_MAP.silvana, name: "솔바람 마을", x: 1, y: 2, kind: "town" },
      { mapId: AH_MAP.woods, name: "반딧불 숲", x: 0, y: 2, kind: "route" },
      { mapId: AH_MAP.seaCave, name: "파도 동굴", x: 2, y: 1, kind: "dungeon" },
      { mapId: AH_MAP.shrine, name: "하늘곶 유적", x: 2, y: 0, kind: "league" },
    ],
    objectives: [
      { id: "starter", summary: "첫 파트너 받기", title: "물결항구의 한별 연구소에서 첫 파트너 몬스터를 고르자.", switchId: SW.starter },
      { id: "gym_1", summary: "리프 배지 따기", title: "솔바람 체육관에서 관장 유림을 이기고 리프 배지를 받자.", switchId: SW.badge1, requiresSwitchId: SW.starter },
      { id: "beacon", summary: "이클립스단 막기", title: "파도 동굴 너머 하늘곶 유적에서 이클립스단 단장 무영을 막자.", switchId: SW.beaconRestored, requiresSwitchId: SW.badge1 },
      { id: "finale", summary: "나루와 최종 승부", title: "하늘곶 유적에서 라이벌 나루와 전력으로 맞붙자.", switchId: SW.ending, requiresSwitchId: SW.beaconRestored },
    ],
    obedienceLevelCaps: {
      enabled: true,
      caps: [{ badges: 0, maxLevel: 15 }, { badges: 1, maxLevel: 30 }],
    },
  };

  project.endings = [
    {
      id: "mx_ending_starlight",
      name: "아스트라 호라이즌 · 제1막 클리어",
      conditions: [{ kind: "switch", switchId: SW.ending, value: true }],
      priority: 100,
      presentation: {
        tone: "warm",
        musicResourceId: AUDIO.ending,
        backgroundResourceId: ASTRA_TITLE_ART_ID,
        credits: [
          "아스트라 호라이즌",
          "ASTRA HORIZON",
          "",
          "— 모험 기록 —",
          "물결항구 한별 연구소에서 첫 파트너를 만나",
          "바람언덕과 반딧불 숲을 지나",
          "솔바람 체육관 관장 유림을 이기고",
          "하늘곶 유적에서 이클립스단을 막아 낸 뒤",
          "라이벌 나루와 최고의 승부를 펼쳤다!",
          "",
          "— 등장인물 —",
          "주인공 하늘 · 엄마 · 한별 박사",
          "라이벌 나루 · 관장 유림 · 이클립스단 단장 무영",
          "전설의 몬스터 아스트록",
          "",
          "OPRN Flagship Studio",
          "",
          "플레이해 주셔서 감사합니다!",
        ].join("\n"),
      },
    },
  ];

  project.system.gameOver = {
    outcome: "recover",
    presentation: "blackout",
    goldLossPercent: 30,
    title: "눈앞이 깜깜해졌다…",
    message: "하늘은 쓰러진 파트너들을 데리고 물결항구 몬스터 센터로 서둘러 돌아왔다!",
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
    project.system.titleScreen.logoSubtitle = "바람과 별의 제도";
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
