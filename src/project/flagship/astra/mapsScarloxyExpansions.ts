/**
 * Astra Horizon v2 — Scarloxy GBA-Pokemon Expansion World, Field HM Polish & Archipelago World Atlas.
 *
 * Builds 3 brand-new showcase maps using the official Scarloxy GBA-Pokemon chipsets:
 *   1. `ah_silvana_metro`  (솔바람 메트로 · 대도시 지구 — `scarloxy_city` 34×26)
 *   2. `ah_marsh_route`    (안개 늪지 & 풍력 발전소 — `scarloxy_marsh_factory` 32×24)
 *   3. `ah_volcano_ridge`  (화산 협곡 & 노천온천 — `scarloxy_volcano` 34×26)
 *
 * Also provides:
 *   - `enhanceCoreAstraMaps(project, ctx)`: HM `cut` / `rockSmash` obstacles + atmospheric overlays
 *     (`sunbeams`, `fireflies`, `ash`) and `sunlight` on core maps without altering existing quests.
 *   - `buildAstraWorldAtlas()`: 9-node / 8-hub Pokémon Town Map (`M` key) for the Astra Archipelago.
 */
import { ASTRA_AUDIO } from "@/assets/astraOstAssets";
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { isPassable } from "@/project/collision";
import { GRASS_TERRAIN_ID, GRASS_TERRAIN_TAG } from "@/project/defaults/defaultDatabaseUtilityRecords";
import { charsetGraphic, demoEnemy, demoTroop } from "@/project/defaults/scarloxyDemoGame";
import {
  createScarloxyTileset,
  SCARLOXY_TERRAIN_TAGS,
  scarloxyBlockTileId,
  scarloxyTilesetId,
  stampScarloxyBlock,
} from "@/project/defaults/scarloxyTileset";
import { expeditionEnemyActions } from "@/project/examples/monsterExpedition/enemyActions";
import {
  EXPEDITION_BALL_IDS,
  EXPEDITION_FIELD_ITEM_IDS,
  EXPEDITION_HELD_ITEM_IDS,
  EXPEDITION_STONE_IDS,
} from "@/project/examples/monsterExpedition/roster";
import { createFieldObstacleEvent } from "@/project/fieldObstacles";
import { monsterBattleStatsForSpecies, monsterSkillIdsAtLevel } from "@/project/monsterCollection";
import type {
  Command,
  Dir,
  EventPage,
  EventPageCondition,
  EventPageGraphic,
  GameEvent,
  GameMap,
  Project,
  TroopRecord,
} from "@/project/types";
import type { WorldAtlas } from "@/project/worldAtlas";
import { ASTRA_CAST_CHIP_SHEET } from "../emeraldCrownCast";

type Point = { readonly x: number; readonly y: number };

export const AH_EXPANSION_MAP = {
  silvanaMetro: "ah_silvana_metro",
  marshRoute: "ah_marsh_route",
  volcanoRidge: "ah_volcano_ridge",
} as const;

export const AH_EXPANSION_SWITCHES = {
  metroGift: "ah_sw_metro_gift",
  marshGuardWon: "ah_sw_marsh_guard_won",
  marshChest: "ah_sw_marsh_chest",
  volcanoChest: "ah_sw_volcano_chest",
  route1CutCleared: "ah_sw_route1_cut_cleared",
  route1CutCache: "ah_sw_route1_cut_cache",
  caveSmashCleared: "ah_sw_cave_smash_cleared",
  caveSmashCache: "ah_sw_cave_smash_cache",
  atlasVisitPort: "ah_atlas_visit_port",
  atlasVisitRoute1: "ah_atlas_visit_route1",
  atlasVisitSilvana: "ah_atlas_visit_silvana",
  atlasVisitMetro: "ah_atlas_visit_metro",
  atlasVisitWoods: "ah_atlas_visit_woods",
  atlasVisitMarsh: "ah_atlas_visit_marsh",
  atlasVisitCave: "ah_atlas_visit_cave",
  atlasVisitVolcano: "ah_atlas_visit_volcano",
  atlasVisitShrine: "ah_atlas_visit_shrine",
} as const;

export interface AstraExpansionContext {
  readonly coreMapIds: {
    readonly port: string;
    readonly route1: string;
    readonly silvana: string;
    readonly woods: string;
    readonly gym: string;
    readonly seaCave: string;
    readonly shrine: string;
  };
  readonly badge1SwitchId: string;
  readonly starterSwitchId: string;
  readonly beaconRestoredSwitchId: string;
  readonly endingSwitchId: string;
}

const FIXED = { type: "fixed" as const, speed: 3, frequency: 3 };
const INVISIBLE: EventPageGraphic = { transparent: true };
const text = (body: string, speaker?: string): Command => ({ kind: "text", body, ...(speaker ? { speaker } : {}) });
const sw = (switchId: string, value = true): Command => ({ kind: "setSwitch", switchId, value });
const cond = (switchId: string, value = true): EventPageCondition => ({ kind: "switch", switchId, value });
const gain = (itemId: string, amount: number): Command => ({ kind: "changeItem", itemId, op: "+=", amount });
const se = (resourceId: string): Command => ({ kind: "playAudio", resourceId, channel: "se", loop: false });
const me = (resourceId: string): Command => ({ kind: "playAudio", resourceId, channel: "me", loop: false });
const sparkle = (target: "player" | "tile", x = 0, y = 0, durationMs = 800): Command => ({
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

function castChip(slot: number, dir: Dir = "down"): EventPageGraphic {
  return {
    sprite: { type: "bundled", id: `tex_${ASTRA_CAST_CHIP_SHEET.replace(/-/gu, "_")}` },
    pattern: charsetFrameIndex({ characterIndex: slot, direction: dir, pattern: 1 }),
    direction: dir,
    transparent: false,
  };
}

function scarloxyChip(
  sheet: "people14" | "people15" | "people16" | "people17" | "people18",
  index: number,
  dir: Dir = "down",
): EventPageGraphic {
  const id = `tex_oprn_charset_scarloxy_${sheet}`;
  return {
    ...charsetGraphic(id, index),
    direction: dir,
    pattern: charsetFrameIndex({ characterIndex: index, direction: dir, pattern: 1 }),
  };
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

function addEvent(map: GameMap, id: string, name: string, at: Point, pages: EventPage[]): GameEvent {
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
        {
          kind: "moveEvent",
          eventId: "@player",
          route: { moves: [{ kind: "move", dir: blocked.pushDir }], repeat: false, wait: true, skippable: true },
        },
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

function addChest(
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

function fillRect(map: GameMap, layer: "lower" | "upper", x0: number, y0: number, w: number, h: number, tileId: number): void {
  const arr = layer === "lower" ? map.lowerTiles : map.upperTiles;
  for (let y = Math.max(0, y0); y < Math.min(map.height, y0 + h); y += 1) {
    for (let x = Math.max(0, x0); x < Math.min(map.width, x0 + w); x += 1) {
      arr[y * map.width + x] = tileId;
    }
  }
}

function paintNineSlice(
  map: GameMap,
  blockId: string,
  packId: string,
  x0: number,
  y0: number,
  w: number,
  h: number,
  originLocalCol = 0,
  originLocalRow = 0,
): void {
  for (let dy = 0; dy < h; dy += 1) {
    const ly = dy === 0 ? 0 : dy === h - 1 ? 2 : 1;
    const my = y0 + dy;
    if (my < 0 || my >= map.height) continue;
    for (let dx = 0; dx < w; dx += 1) {
      const lx = dx === 0 ? 0 : dx === w - 1 ? 2 : 1;
      const mx = x0 + dx;
      if (mx < 0 || mx >= map.width) continue;
      map.lowerTiles[my * map.width + mx] = scarloxyBlockTileId(blockId, originLocalCol + lx, originLocalRow + ly, packId);
    }
  }
}

function createBlankMap(
  id: string,
  name: string,
  width: number,
  height: number,
  tilesetId: string,
  fillTileId: number,
  bgmResourceId: string,
  battleBackground: string,
): GameMap {
  return {
    id,
    name,
    width,
    height,
    tileSize: 16,
    tilesetId,
    lowerTiles: Array.from({ length: width * height }, () => fillTileId),
    upperTiles: Array.from({ length: width * height }, () => -1),
    events: [],
    bgm: { mode: "custom", resourceId: bgmResourceId },
    battleBackground,
    mapRole: "field",
  };
}

function makeExpansionWildTable(
  project: Project,
  prefix: string,
  slots: readonly { readonly speciesId: string; readonly level: number; readonly weight: number }[],
  backdropId: string,
): NonNullable<GameMap["encounterTable"]> {
  const speciesMap = new Map((project.database.monsterSpecies ?? []).map((s) => [s.id, s]));
  const entries: NonNullable<GameMap["encounterTable"]> = [];
  slots.forEach((slot, idx) => {
    const sp = speciesMap.get(slot.speciesId);
    if (!sp) throw new Error(`[astra-expansion] unknown wild species: ${slot.speciesId}`);
    const enemyId = `${prefix}_we_${idx}`;
    const troopId = `${prefix}_wt_${idx}`;
    const stats = monsterBattleStatsForSpecies(sp, slot.level, { hp: 12, atk: 12, def: 12, spd: 12 });
    const skillIds = monsterSkillIdsAtLevel(sp, slot.level);
    const enemy = demoEnemy(
      enemyId,
      sp.name,
      sp.graphic.monsterResourceId ?? "",
      { maxHp: stats.maxHp, maxMp: 24, attack: stats.attack, defense: stats.defense, mind: stats.mind, agility: stats.agility },
      { exp: Math.max(22, slot.level * 13), gold: slot.level * 7 },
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
      conditions: { terrainId: GRASS_TERRAIN_ID },
    });
  });
  return entries;
}

function makeExpansionTrainerTroop(
  project: Project,
  troopId: string,
  name: string,
  trainerSpriteFront: string,
  party: readonly { readonly speciesId: string; readonly level: number }[],
  rewardGold: number,
  backdropId: string,
): string {
  const speciesMap = new Map((project.database.monsterSpecies ?? []).map((s) => [s.id, s]));
  const members: { enemyId: string; x: number; y: number }[] = [];
  party.forEach((slot, idx) => {
    const sp = speciesMap.get(slot.speciesId);
    if (!sp) throw new Error(`[astra-expansion] unknown trainer species: ${slot.speciesId}`);
    const enemyId = `${troopId}_m${idx}`;
    const stats = monsterBattleStatsForSpecies(sp, slot.level, { hp: 12, atk: 12, def: 12, spd: 12 });
    const skillIds = monsterSkillIdsAtLevel(sp, slot.level);
    const enemy = demoEnemy(
      enemyId,
      sp.name,
      sp.graphic.monsterResourceId ?? "",
      { maxHp: stats.maxHp, maxMp: 30, attack: stats.attack, defense: stats.defense, mind: stats.mind, agility: stats.agility },
      { exp: Math.max(26, slot.level * 16), gold: idx === 0 ? rewardGold : 0 },
      skillIds,
      { level: slot.level, speciesId: sp.id },
    );
    enemy.actions = expeditionEnemyActions(skillIds, project.database.skills);
    project.database.enemies.push(enemy);
    members.push({ enemyId, x: 240, y: 120 });
  });
  const troop = demoTroop(troopId, name, backdropId, members, {
    uncapturable: true,
    trainerBattle: true,
  }) as TroopRecord & { aiTier?: "trainer" };
  troop.trainerSprite = { front: trainerSpriteFront, back: "astra_hero", backThrow: "astra_hero" };
  troop.aiTier = "trainer";
  project.database.troops.push(troop);
  return troopId;
}

function assertPassablePoints(project: Project, map: GameMap, points: readonly { readonly label: string; readonly x: number; readonly y: number }[]): void {
  for (const pt of points) {
    if (!isPassable(project, map, pt.x, pt.y)) {
      throw new Error(`[astra-expansion] tile (${pt.x}, ${pt.y}) for "${pt.label}" is NOT passable on map "${map.id}"`);
    }
  }
}

/**
 * Mount the 3 official Scarloxy GBA-Pokemon tilesets used by the Astra Horizon v2 expansion maps.
 * Remaps Scarloxy `TALL_GRASS` terrain tags to `GRASS_TERRAIN_TAG` (5) so wild encounter tables
 * keyed on `GRASS_TERRAIN_ID` fire authentically inside marsh & volcanic ash tall grass only.
 */
export function mountScarloxyExpansionTilesets(project: Project): void {
  for (const packId of ["city", "marsh-factory", "volcano"] as const) {
    const ts = createScarloxyTileset(packId);
    if (packId !== "city" && Array.isArray(ts.terrain)) {
      for (let i = 0; i < ts.terrain.length; i += 1) {
        if (ts.terrain[i] === SCARLOXY_TERRAIN_TAGS.TALL_GRASS) {
          ts.terrain[i] = GRASS_TERRAIN_TAG;
        }
      }
    }
    project.tilesets[ts.id] = ts;
  }
}

/**
 * Build & mount the 3 Scarloxy GBA-Pokemon showcase maps (`ah_silvana_metro`, `ah_marsh_route`,
 * `ah_volcano_ridge`), wire clean bidirectional transfers with core Astra maps, and assert
 * `isPassable()` on every spawn, transfer landing, door, and NPC position.
 */
export function buildScarloxyExpansionMaps(
  project: Project,
  ctx: AstraExpansionContext,
): { readonly silvanaMetro: GameMap; readonly marshRoute: GameMap; readonly volcanoRidge: GameMap } {
  mountScarloxyExpansionTilesets(project);

  // ── 1) 솔바람 메트로 · 대도시 지구 (ah_silvana_metro, 34×26, scarloxy_city) ──
  const cityTs = scarloxyTilesetId("city");
  const brickSidewalk = scarloxyBlockTileId("city-road-kit", 7, 1, "city");
  const parkGrass = scarloxyBlockTileId("city-road-kit", 6, 1, "city");
  const roadTop = scarloxyBlockTileId("city-road-kit", 1, 0, "city");
  const roadMid = scarloxyBlockTileId("city-road-kit", 1, 1, "city");
  const roadBot = scarloxyBlockTileId("city-road-kit", 1, 2, "city");
  const roadStripeV = scarloxyBlockTileId("city-road-kit", 3, 1, "city");
  const crosswalkHTop = scarloxyBlockTileId("city-road-kit", 4, 0, "city");
  const crosswalkHBot = scarloxyBlockTileId("city-road-kit", 5, 0, "city");
  const plazaCompass = scarloxyBlockTileId("city-plaza-tiles", 3, 1, "city");
  const plazaStairL = scarloxyBlockTileId("city-plaza-tiles", 0, 3, "city");
  const plazaStairM = scarloxyBlockTileId("city-plaza-tiles", 1, 3, "city");
  const plazaStairR = scarloxyBlockTileId("city-plaza-tiles", 2, 3, "city");

  const silvanaMetro = createBlankMap(
    AH_EXPANSION_MAP.silvanaMetro,
    "솔바람 메트로 · 대도시 지구",
    34,
    26,
    cityTs,
    brickSidewalk,
    ASTRA_AUDIO.silvana,
    "emerald:city",
  );
  silvanaMetro.mapRole = "town";
  silvanaMetro.sunlight = { enabled: true, azimuth: 315, altitude: 68, opacity: 0.22, softness: 1.2 };

  // Lush park green borders top & bottom
  fillRect(silvanaMetro, "lower", 0, 0, 34, 2, parkGrass);
  fillRect(silvanaMetro, "lower", 0, 24, 34, 2, parkGrass);

  // Main East-West Avenue (y=11..13) with crosswalks
  fillRect(silvanaMetro, "lower", 0, 11, 34, 1, roadTop);
  fillRect(silvanaMetro, "lower", 0, 12, 34, 1, roadMid);
  fillRect(silvanaMetro, "lower", 0, 13, 34, 1, roadBot);
  for (const cx of [4, 15, 27]) {
    silvanaMetro.lowerTiles[11 * 34 + cx] = crosswalkHTop;
    silvanaMetro.lowerTiles[12 * 34 + cx] = crosswalkHBot;
    silvanaMetro.lowerTiles[13 * 34 + cx] = crosswalkHTop;
    silvanaMetro.lowerTiles[11 * 34 + cx + 1] = crosswalkHBot;
    silvanaMetro.lowerTiles[12 * 34 + cx + 1] = crosswalkHTop;
    silvanaMetro.lowerTiles[13 * 34 + cx + 1] = crosswalkHBot;
  }

  // Sunlit Central Plaza (x=10..22, y=14..22) with ornate blue-gold trim & stairs
  paintNineSlice(silvanaMetro, "city-plaza-tiles", "city", 10, 14, 13, 9, 0, 0);
  silvanaMetro.lowerTiles[14 * 34 + 15] = plazaStairL;
  silvanaMetro.lowerTiles[14 * 34 + 16] = plazaStairM;
  silvanaMetro.lowerTiles[14 * 34 + 17] = plazaStairR;
  silvanaMetro.lowerTiles[17 * 34 + 12] = plazaCompass;
  silvanaMetro.lowerTiles[17 * 34 + 20] = plazaCompass;
  // South service lane tile accent
  fillRect(silvanaMetro, "lower", 23, 14, 2, 10, roadStripeV);

  // Major landmarks on north commercial row (all doors open cleanly onto y=9 sidewalk!)
  stampScarloxyBlock(silvanaMetro, "city-dept-store", 2, 2);      // x=2..8, y=2..8
  stampScarloxyBlock(silvanaMetro, "city-radio-tower", 11, 2);    // x=11..16, y=2..8
  stampScarloxyBlock(silvanaMetro, "city-subway-station", 19, 4); // x=19..24, y=4..8
  stampScarloxyBlock(silvanaMetro, "city-cafe-shop", 27, 4);      // x=27..31, y=4..8

  // Centerpiece fountain & south district buildings
  stampScarloxyBlock(silvanaMetro, "city-fountain", 15, 16);      // x=15..17, y=16..18
  stampScarloxyBlock(silvanaMetro, "city-apartment", 2, 16);      // x=2..7, y=16..22
  stampScarloxyBlock(silvanaMetro, "city-pokemart", 27, 16);      // x=27..31, y=16..20

  // Urban polish: planters, streetlights, traffic signals, vending machines, bus shelter, benches, vehicles
  stampScarloxyBlock(silvanaMetro, "city-tree-planter", 9, 6);
  stampScarloxyBlock(silvanaMetro, "city-tree-planter", 17, 6);
  stampScarloxyBlock(silvanaMetro, "city-tree-planter", 25, 6);
  stampScarloxyBlock(silvanaMetro, "city-lamp", 1, 7);
  stampScarloxyBlock(silvanaMetro, "city-lamp", 32, 7);
  stampScarloxyBlock(silvanaMetro, "city-traffic-light", 10, 7);
  stampScarloxyBlock(silvanaMetro, "city-traffic-light", 18, 7);
  stampScarloxyBlock(silvanaMetro, "city-vending", 9, 9);
  stampScarloxyBlock(silvanaMetro, "city-kiosk", 25, 9);
  stampScarloxyBlock(silvanaMetro, "city-postbox-trash", 31, 9);
  stampScarloxyBlock(silvanaMetro, "city-bus-shelter", 6, 14);
  stampScarloxyBlock(silvanaMetro, "city-flowerbox", 11, 15);
  stampScarloxyBlock(silvanaMetro, "city-flowerbox", 20, 15);
  stampScarloxyBlock(silvanaMetro, "city-bench", 12, 20);
  stampScarloxyBlock(silvanaMetro, "city-bench", 19, 20);
  stampScarloxyBlock(silvanaMetro, "city-car-red", 7, 11);
  stampScarloxyBlock(silvanaMetro, "city-bus", 19, 11);
  stampScarloxyBlock(silvanaMetro, "city-car-blue-front", 23, 20);

  // Bidirectional transfers for Silvana Metro
  for (const y of [10, 11, 12, 13]) {
    addDoor(silvanaMetro, `ev_metro_west_${y}`, { x: 0, y }, ctx.coreMapIds.silvana, { x: 22, y: Math.min(11, Math.max(10, y)) }, "left");
    addDoor(silvanaMetro, `ev_metro_east_${y}`, { x: 33, y }, AH_EXPANSION_MAP.marshRoute, { x: 1, y: 12 }, "right");
  }

  // Department Store TM & Held-Item Vendor
  const deptShopCmds: Command[] = [
    text("솔바람 백화점 특설 매장에 어서 오세요!\n진화의 돌, 특수 캡처볼, 지닌 물건까지 전부 갖추고 있습니다!", "백화점 점원"),
    {
      kind: "shop",
      itemIds: [
        "item_capture_orb",
        "item_gen_capture_sphere",
        ...EXPEDITION_BALL_IDS,
        "item_potion",
        "item_hi_potion",
        "item_ether",
        ...EXPEDITION_FIELD_ITEM_IDS,
        ...EXPEDITION_STONE_IDS,
        ...EXPEDITION_HELD_ITEM_IDS,
      ],
      allowSell: true,
      quantityMode: "select",
      shopUiPreset: "pixel",
    },
  ];
  addEvent(silvanaMetro, "ev_metro_dept_vendor", "백화점 특설 점원", { x: 5, y: 9 }, [
    simplePage("dept_vendor_p", deptShopCmds, { graphic: scarloxyChip("people18", 0, "down") }),
  ]);

  // Radio Tower Producer (gifts Focus Sash + lore about Eclipse at the Power Plant)
  addEvent(silvanaMetro, "ev_metro_radio_producer", "라디오국 PD", { x: 14, y: 9 }, [
    simplePage(
      "radio_pd_pre",
      [
        text("아스트라 FM 라디오 타워에 잘 왔어! 요즘 동쪽 『안개 늪지 풍력 발전소』 쪽 전파가 이상하게 끊기더라고.", "라디오 PD"),
        text("이클립스단 녀석들이 발전소 전력을 몰래 빼돌리고 있다는 제보가 들어왔어. 취재 협조 선물로 『끈기 띠』 챙겨 가!", "라디오 PD"),
        se("cc0-se-ors-item-gem-02"),
        gain("mx_held_sash", 1),
        sw(AH_EXPANSION_SWITCHES.metroGift),
        text("지닌 물건 『끈기 띠』 1개를 받았다!"),
      ],
      { conditions: [cond(AH_EXPANSION_SWITCHES.metroGift, false)], graphic: scarloxyChip("people15", 6, "down") },
    ),
    simplePage(
      "radio_pd_post",
      [text("동쪽 안개 늪지를 지나 화산 협곡까지 가면 케이블카로 우리 메트로 역 앞까지 단숨에 돌아올 수 있어!", "라디오 PD")],
      { conditions: [cond(AH_EXPANSION_SWITCHES.metroGift)], graphic: scarloxyChip("people15", 6, "down") },
    ),
  ]);

  // Subway Station Conductor (transit lore)
  addEvent(silvanaMetro, "ev_metro_conductor", "메트로 역무원", { x: 22, y: 9 }, [
    simplePage(
      "metro_cond_p",
      [
        text("여기는 솔바람 메트로 중앙역입니다! 화산 협곡 케이블카 하행선과 직결되어 있어 모험 뒤 복귀가 아주 편리하죠.", "역무원"),
      ],
      { graphic: scarloxyChip("people18", 5, "down") },
    ),
  ]);

  // Café Barista (cozy recovery spot)
  addEvent(silvanaMetro, "ev_metro_cafe_barista", "카페 바리스타", { x: 28, y: 9 }, [
    simplePage(
      "cafe_barista_p",
      [
        text("솔바람 카페에 어서 오세요! 갓 우린 허브티 한 잔 드시고 파트너들과 잠시 쉬어 가세요.", "바리스타"),
        me(ASTRA_AUDIO.centerHeal),
        { kind: "recoverAll" },
        text("향긋한 허브티 덕분에 파티 전원의 HP와 PP가 모두 회복되었다!"),
      ],
      { graphic: scarloxyChip("people17", 2, "down") },
    ),
  ]);

  // Plaza Resident near the fountain
  addEvent(silvanaMetro, "ev_metro_plaza_npc", "광장 여행객", { x: 16, y: 20 }, [
    simplePage(
      "plaza_npc_p",
      [
        text("중앙 분수대 물소리가 시원하지? 여기서 동쪽으로 나가면 『안개 늪지』와 『화산 협곡 노천온천』으로 이어져!", "여행객"),
      ],
      { graphic: scarloxyChip("people16", 3, "up") },
    ),
  ]);

  // Interactive vending machine tile just south of vending prop
  addEvent(silvanaMetro, "ev_metro_vending", "자판기", { x: 9, y: 10 }, [
    simplePage("vending_p", [
      text("시원한 음료가 가득한 자판기다. 회복약을 구매할까?"),
      { kind: "shop", itemIds: ["item_potion", "item_hi_potion", "item_ether"], allowSell: false, quantityMode: "select", shopUiPreset: "pixel" },
    ]),
  ]);

  project.maps[silvanaMetro.id] = silvanaMetro;
  assertPassablePoints(project, silvanaMetro, [
    { label: "metro west gate", x: 0, y: 10 },
    { label: "metro west arrival", x: 1, y: 10 },
    { label: "metro east gate", x: 33, y: 12 },
    { label: "metro east arrival", x: 32, y: 12 },
    { label: "metro cable landing", x: 21, y: 10 },
    { label: "metro dept vendor", x: 5, y: 9 },
    { label: "metro radio pd", x: 14, y: 9 },
    { label: "metro conductor", x: 22, y: 9 },
    { label: "metro cafe barista", x: 28, y: 9 },
    { label: "metro plaza npc", x: 16, y: 20 },
  ]);

  // ── 2) 안개 늪지 & 풍력 발전소 (ah_marsh_route, 32×24, scarloxy_marsh_factory) ──
  const marshTs = scarloxyTilesetId("marsh-factory");
  const mudA = scarloxyBlockTileId("marsh-boardwalk-kit", 6, 0, "marsh-factory");
  const mudB = scarloxyBlockTileId("marsh-boardwalk-kit", 7, 1, "marsh-factory");
  const marshGrassA = scarloxyBlockTileId("marsh-boardwalk-kit", 6, 2, "marsh-factory");
  const marshGrassB = scarloxyBlockTileId("marsh-boardwalk-kit", 7, 3, "marsh-factory");
  const deckMid = scarloxyBlockTileId("marsh-boardwalk-kit", 4, 1, "marsh-factory");

  const marshRoute = createBlankMap(
    AH_EXPANSION_MAP.marshRoute,
    "안개 늪지 & 풍력 발전소",
    32,
    24,
    marshTs,
    mudA,
    ASTRA_AUDIO.woods,
    "emerald:swamp",
  );
  marshRoute.atmosphereEffects = [
    { kind: "fireflies", amount: 0.45, speed: 0.7, size: 1.0, opacity: 0.75, sound: "insects", volume: 0.2 },
    { kind: "steam", amount: 0.28, speed: 0.3, size: 1.2, opacity: 0.32, sound: "none", volume: 0 },
  ];

  // Subtle mud variation across base
  for (let y = 0; y < 24; y += 1) {
    for (let x = 0; x < 32; x += 1) {
      if ((x * 7 + y * 11) % 5 === 0) marshRoute.lowerTiles[y * 32 + x] = mudB;
    }
  }

  // Framing wetland lily ponds (top/bottom edges + scenic pools)
  paintNineSlice(marshRoute, "marsh-boardwalk-kit", "marsh-factory", 0, 0, 12, 3, 0, 0);
  paintNineSlice(marshRoute, "marsh-boardwalk-kit", "marsh-factory", 0, 21, 14, 3, 0, 0);
  paintNineSlice(marshRoute, "marsh-boardwalk-kit", "marsh-factory", 15, 21, 17, 3, 0, 0);
  paintNineSlice(marshRoute, "marsh-boardwalk-kit", "marsh-factory", 5, 15, 6, 5, 0, 0);
  paintNineSlice(marshRoute, "marsh-boardwalk-kit", "marsh-factory", 17, 15, 6, 5, 0, 0);

  // Lush Safari Tall Grass Encounter Zones
  const paintMarshGrass = (x0: number, y0: number, w: number, h: number) => {
    for (let y = y0; y < y0 + h; y += 1) {
      for (let x = x0; x < x0 + w; x += 1) {
        marshRoute.lowerTiles[y * 32 + x] = (x + y) % 2 === 0 ? marshGrassA : marshGrassB;
      }
    }
  };
  paintMarshGrass(3, 4, 8, 5);
  paintMarshGrass(1, 15, 4, 5);
  paintMarshGrass(24, 15, 6, 5);

  // Elevated Wooden Boardwalk connecting West -> Central Yard -> East
  paintNineSlice(marshRoute, "marsh-boardwalk-kit", "marsh-factory", 0, 11, 32, 3, 3, 0);
  fillRect(marshRoute, "lower", 14, 9, 10, 3, deckMid);
  fillRect(marshRoute, "lower", 7, 9, 2, 2, deckMid);

  // Landmarks & industrial props
  stampScarloxyBlock(marshRoute, "safari-gate-arch", 6, 7);       // x=6..9, y=7..9 (center x=7..8 open north-south!)
  stampScarloxyBlock(marshRoute, "power-plant-bldg", 17, 3);      // x=17..22, y=3..8
  stampScarloxyBlock(marshRoute, "wind-turbine", 13, 2);
  stampScarloxyBlock(marshRoute, "wind-turbine", 24, 2);
  stampScarloxyBlock(marshRoute, "wind-turbine", 28, 3);
  stampScarloxyBlock(marshRoute, "factory-transformers", 12, 7);  // x=12..15, y=7..8
  stampScarloxyBlock(marshRoute, "factory-transformers", 24, 7);  // x=24..27, y=7..8
  stampScarloxyBlock(marshRoute, "cargo-container-red", 28, 8);   // x=28..31, y=8..9
  stampScarloxyBlock(marshRoute, "cargo-container-blue", 12, 16); // x=12..15, y=16..17
  stampScarloxyBlock(marshRoute, "marsh-willow-tree", 1, 4);
  stampScarloxyBlock(marshRoute, "marsh-willow-tree", 10, 4);
  stampScarloxyBlock(marshRoute, "marsh-willow-tree", 29, 15);
  stampScarloxyBlock(marshRoute, "marsh-reeds-lilies", 6, 14);
  stampScarloxyBlock(marshRoute, "marsh-reeds-lilies", 18, 14);
  stampScarloxyBlock(marshRoute, "factory-pipes-cones", 16, 9);

  // Wild swamp & wind-farm encounters
  marshRoute.encounterRate = 18;
  marshRoute.encounterTable = makeExpansionWildTable(
    project,
    "ah_marsh",
    [
      { speciesId: "mx_species_reedpeep", level: 9, weight: 28 },
      { speciesId: "mx_species_miretail", level: 9, weight: 24 },
      { speciesId: "mx_species_zaptoe", level: 10, weight: 22 },
      { speciesId: "mx_species_podback", level: 10, weight: 14 },
      { speciesId: "mx_species_sandnip", level: 10, weight: 12 },
    ],
    "battle-scenery-forest",
  );

  // Bidirectional transfers for Marsh Route
  for (const y of [11, 12, 13]) {
    addDoor(marshRoute, `ev_marsh_west_${y}`, { x: 0, y }, AH_EXPANSION_MAP.silvanaMetro, { x: 32, y: 12 }, "left");
    addDoor(marshRoute, `ev_marsh_east_${y}`, { x: 31, y }, AH_EXPANSION_MAP.volcanoRidge, { x: 1, y: 13 }, "right");
  }

  // Eclipse Grunt Guarding the Power Plant
  const trMarshGuard = makeExpansionTrainerTroop(
    project,
    "ah_troop_marsh_eclipse",
    "조무래기 태호",
    "astra_agent",
    [
      { speciesId: "mx_species_zaptoe", level: 10 },
      { speciesId: "mx_species_coilcrest", level: 11 },
    ],
    640,
    "battle-scenery-forest",
  );
  const restoreMarshBgm: Command[] = [{ kind: "playAudio", resourceId: ASTRA_AUDIO.woods, channel: "bgm", loop: true }];
  const marshGuardPre = simplePage(
    "marsh_guard_pre",
    [
      text("어이! 여기 풍력 발전소는 이클립스단이 접수했다!\n하늘곶 유적에 보낼 전력을 모으는 중이니까 방해 마라!", "조무래기 태호"),
      setBattleBgm(ASTRA_AUDIO.trainerBattle),
      {
        kind: "battleProcessing",
        troopId: trMarshGuard,
        canEscape: false,
        canLose: false,
        branchOnResult: true,
        victoryBranch: [
          setBattleBgm(),
          sw(AH_EXPANSION_SWITCHES.marshGuardWon),
          gain("mx_stone_thunder", 1),
          text("으악, 변압기보다 더 찌릿하게 당했네…!\n이 『번개의 돌』 놓고 갈 테니까 무영 단장님한텐 비밀이다!", "조무래기 태호"),
          text("번개의 돌 1개를 얻었다!"),
          ...restoreMarshBgm,
        ],
        escapeBranch: [setBattleBgm(), ...restoreMarshBgm],
      },
    ],
    { graphic: castChip(5, "down"), trigger: { kind: "action" }, priority: "same" },
  );
  marshGuardPre.detectionEncounter = {
    sight: { range: 2, lineOfSight: true, facing: "forward" },
    emote: "exclamation",
    emoteMs: 550,
    approachSpeed: 4,
  };
  addEvent(marshRoute, "ev_marsh_eclipse_guard", "이클립스단 발전소 경비", { x: 20, y: 9 }, [
    marshGuardPre,
    simplePage(
      "marsh_guard_post",
      [text("동쪽 화산 협곡 노천온천에서 좀 쉬다 가려고… 단장님 무섭단 말이야.", "조무래기 태호")],
      { conditions: [cond(AH_EXPANSION_SWITCHES.marshGuardWon)], graphic: castChip(5, "down") },
    ),
  ]);

  addEvent(marshRoute, "ev_marsh_ranger", "습지 레인저", { x: 10, y: 11 }, [
    simplePage(
      "marsh_ranger_p",
      [
        text("목조 데크 위는 빠르고 안전하지만, 진흙 늪지 풀숲으로 들어가면 청비오나 볼트온 같은 희귀 몬스터가 나온단다!", "습지 레인저"),
      ],
      { graphic: scarloxyChip("people17", 4, "down") },
    ),
  ]);

  addChest(
    marshRoute,
    "ev_marsh_chest",
    { x: 5, y: 5 },
    AH_EXPANSION_SWITCHES.marshChest,
    [["mx_ball_net", 3], ["mx_ball_quick", 2], ["item_hi_potion", 2]],
    "습지 사파리 구석에서 네트볼 3개, 퀵볼 2개, 좋은상처약 2개를 찾았다!",
  );

  project.maps[marshRoute.id] = marshRoute;
  assertPassablePoints(project, marshRoute, [
    { label: "marsh west gate", x: 0, y: 12 },
    { label: "marsh west arrival", x: 1, y: 12 },
    { label: "marsh east gate", x: 31, y: 12 },
    { label: "marsh east arrival", x: 30, y: 12 },
    { label: "marsh safari arch passage", x: 7, y: 8 },
    { label: "marsh eclipse guard", x: 20, y: 9 },
    { label: "marsh ranger", x: 10, y: 11 },
    { label: "marsh chest", x: 5, y: 5 },
  ]);

  // ── 3) 화산 협곡 & 노천온천 (ah_volcano_ridge, 34×26, scarloxy_volcano) ──
  const volcanoTs = scarloxyTilesetId("volcano");
  const canyonDirt = scarloxyBlockTileId("volcano-ash-kit", 4, 1, "volcano");
  const ashGrassA = scarloxyBlockTileId("volcano-ash-kit", 6, 2, "volcano");
  const ashGrassB = scarloxyBlockTileId("volcano-ash-kit", 7, 2, "volcano");
  const stairTL = scarloxyBlockTileId("volcano-ash-kit", 6, 0, "volcano");
  const stairTR = scarloxyBlockTileId("volcano-ash-kit", 7, 0, "volcano");
  const stairBL = scarloxyBlockTileId("volcano-ash-kit", 6, 1, "volcano");
  const stairBR = scarloxyBlockTileId("volcano-ash-kit", 7, 1, "volcano");

  const volcanoRidge = createBlankMap(
    AH_EXPANSION_MAP.volcanoRidge,
    "화산 협곡 & 노천온천",
    34,
    26,
    volcanoTs,
    canyonDirt,
    ASTRA_AUDIO.cave,
    "emerald:volcano",
  );
  volcanoRidge.atmosphereEffects = [
    { kind: "ash", amount: 0.6, speed: 0.85, size: 1.0, opacity: 0.72, sound: "breeze", volume: 0.2 },
    { kind: "embers", amount: 0.42, speed: 1.05, size: 1.0, opacity: 0.78, sound: "fire", volume: 0.16 },
  ];
  volcanoRidge.sunlight = { enabled: true, azimuth: 295, altitude: 58, opacity: 0.2, softness: 1.0 };

  // Upper volcanic ash terrace
  paintNineSlice(volcanoRidge, "volcano-ash-kit", "volcano", 3, 2, 28, 8, 0, 0);

  // Volcanic ash tall grass patches (wild encounter areas)
  const paintAshGrass = (x0: number, y0: number, w: number, h: number) => {
    for (let y = y0; y < y0 + h; y += 1) {
      for (let x = x0; x < x0 + w; x += 1) {
        volcanoRidge.lowerTiles[y * 34 + x] = (x + y) % 2 === 0 ? ashGrassA : ashGrassB;
      }
    }
  };
  paintAshGrass(3, 5, 5, 4);
  paintAshGrass(25, 16, 6, 5);

  // Volcanic stone stairs connecting lower onsen terrace & upper ash caldera
  volcanoRidge.lowerTiles[10 * 34 + 16] = stairTL;
  volcanoRidge.lowerTiles[10 * 34 + 17] = stairTR;
  volcanoRidge.lowerTiles[11 * 34 + 16] = stairBL;
  volcanoRidge.lowerTiles[11 * 34 + 17] = stairBR;

  // Glowing Lava Pools (solid LAVA)
  paintNineSlice(volcanoRidge, "volcano-lava-pool", "volcano", 10, 3, 4, 3, 0, 0);
  paintNineSlice(volcanoRidge, "volcano-lava-pool", "volcano", 20, 3, 4, 3, 0, 0);
  paintNineSlice(volcanoRidge, "volcano-lava-pool", "volcano", 4, 22, 7, 3, 0, 0);

  // Lavaridge-style Hot Spring Recovery Spot (pool at x=14..16, deck at x=17..19 y=16..17)
  stampScarloxyBlock(volcanoRidge, "onsen-hotspring-kit", 14, 15, "lower");

  // Landmarks & canyon scenery
  stampScarloxyBlock(volcanoRidge, "canyon-arch", 15, 3);            // center x=16, y=4..5 passable!
  stampScarloxyBlock(volcanoRidge, "volcano-onsen-inn", 20, 11);     // x=20..25, y=11..16
  stampScarloxyBlock(volcanoRidge, "volcano-cable-station", 4, 14);  // x=4..9, y=14..18
  stampScarloxyBlock(volcanoRidge, "volcano-vent-geyser", 9, 6);
  stampScarloxyBlock(volcanoRidge, "volcano-vent-geyser", 25, 6);
  stampScarloxyBlock(volcanoRidge, "volcano-vent-geyser", 29, 11);
  stampScarloxyBlock(volcanoRidge, "ash-pine-tree", 1, 3);
  stampScarloxyBlock(volcanoRidge, "ash-pine-tree", 31, 3);
  stampScarloxyBlock(volcanoRidge, "ash-pine-tree", 1, 17);
  stampScarloxyBlock(volcanoRidge, "ash-pine-tree", 31, 18);
  stampScarloxyBlock(volcanoRidge, "desert-cacti-strip", 2, 10);
  stampScarloxyBlock(volcanoRidge, "desert-cacti-strip", 28, 22);
  stampScarloxyBlock(volcanoRidge, "onsen-props-strip", 14, 18);

  // Wild volcanic encounters
  volcanoRidge.encounterRate = 18;
  volcanoRidge.encounterTable = makeExpansionWildTable(
    project,
    "ah_volc",
    [
      { speciesId: "mx_species_pebblekid", level: 10, weight: 28 },
      { speciesId: "mx_species_wickworm", level: 10, weight: 24 },
      { speciesId: "mx_species_craghoof", level: 11, weight: 20 },
      { speciesId: "mx_species_dunestalk", level: 11, weight: 16 },
      { speciesId: "mx_species_coilcrest", level: 11, weight: 12 },
    ],
    "battle-scenery-cave",
  );

  // West canyon pass <-> Marsh Route
  for (const y of [12, 13, 14]) {
    addDoor(volcanoRidge, `ev_volc_west_${y}`, { x: 0, y }, AH_EXPANSION_MAP.marshRoute, { x: 30, y: 12 }, "left");
  }

  // North canyon arch pass -> Starlight Shrine (badge-gated to preserve story progression!)
  addDoor(volcanoRidge, "ev_volc_north_shrine", { x: 16, y: 0 }, ctx.coreMapIds.shrine, { x: 10, y: 8 }, "left", {
    switchId: ctx.badge1SwitchId,
    message: "산악 경비대원: 「하늘곶 유적 정상 길은 위험합니다! 솔바람 체육관 『리프 배지』를 따고 올라가세요!」",
    pushDir: "down",
  });
  addDoor(volcanoRidge, "ev_volc_north_shrine_2", { x: 17, y: 0 }, ctx.coreMapIds.shrine, { x: 10, y: 8 }, "left", {
    switchId: ctx.badge1SwitchId,
    message: "산악 경비대원: 「하늘곶 유적 정상 길은 위험합니다! 솔바람 체육관 『리프 배지』를 따고 올라가세요!」",
    pushDir: "down",
  });

  // Lavaridge-style Hot Spring Caretaker (full party recovery on the onsen deck!)
  addEvent(volcanoRidge, "ev_volcano_onsen_caretaker", "노천온천 관리인", { x: 18, y: 16 }, [
    simplePage(
      "onsen_heal_p",
      [
        text("화산 협곡 노천온천에 잘 왔네! 유황 온천수에 몸을 담그면 파트너들 피로가 싹 풀릴 걸세!", "온천 관리인"),
        me(ASTRA_AUDIO.centerHeal),
        sparkle("player", 0, 0, 1000),
        { kind: "recoverAll" },
        text("따끈한 노천온천 덕분에 파티 전원의 HP·PP·상태 이상이 완전히 회복되었다!"),
      ],
      { graphic: scarloxyChip("people18", 2, "down") },
    ),
  ]);

  // Cable Car Station Shortcut -> directly back to Silvana Metro!
  const cableCarCommands: Command[] = [
    text("솔바람 메트로 직통 케이블카 승강장이다!\n지금 바로 『솔바람 메트로 · 대도시 지구』로 돌아갈까?"),
    {
      kind: "choices",
      prompt: "케이블카를 타고 솔바람 메트로로 이동할까?",
      options: [
        {
          text: "응, 바로 타고 가자!",
          branch: [
            se("cc0-sound-monster-ui-confirm"),
            text("덜컹—! 붉은 케이블카가 화산 협곡 구름 위를 가로질러 솔바람 메트로로 내려간다!"),
            transfer(AH_EXPANSION_MAP.silvanaMetro, 21, 10, "down"),
          ],
        },
        {
          text: "조금 더 둘러볼래",
          branch: [text("언제든 케이블카 승강장에서 바로 돌아갈 수 있다.")],
        },
      ],
    },
  ];
  addEvent(volcanoRidge, "ev_volcano_cable_car", "케이블카 승강장", { x: 6, y: 19 }, [
    simplePage("cable_p", cableCarCommands, { graphic: scarloxyChip("people18", 4, "down") }),
  ]);
  addEvent(volcanoRidge, "ev_volcano_cable_car_door", "케이블카 탑승구", { x: 7, y: 19 }, [
    simplePage("cable_door_p", cableCarCommands, { graphic: INVISIBLE, priority: "below" }),
  ]);

  addEvent(volcanoRidge, "ev_volcano_hiker", "등산가 철수", { x: 13, y: 12 }, [
    simplePage(
      "volc_hiker_p",
      [
        text("북쪽 협곡 바위 아치를 지나면 바로 『하늘곶 유적』으로 이어진다네! 내려갈 땐 서쪽 케이블카를 타면 솔바람 메트로까지 한 방이야!", "등산가 철수"),
      ],
      { graphic: scarloxyChip("people15", 7, "right") },
    ),
  ]);

  addChest(
    volcanoRidge,
    "ev_volcano_chest",
    { x: 27, y: 18 },
    AH_EXPANSION_SWITCHES.volcanoChest,
    [["mx_stone_fire", 1], ["mx_held_charcoal", 1], ["mx_revive", 1]],
    "화산재 풀숲에서 불꽃의 돌 1개, 불꽃 숯 1개, 기력의조각 1개를 발견했다!",
  );

  project.maps[volcanoRidge.id] = volcanoRidge;
  assertPassablePoints(project, volcanoRidge, [
    { label: "volcano west gate", x: 0, y: 13 },
    { label: "volcano west arrival", x: 1, y: 13 },
    { label: "volcano north shrine gate", x: 16, y: 0 },
    { label: "volcano north landing", x: 16, y: 2 },
    { label: "volcano canyon arch passage", x: 16, y: 4 },
    { label: "volcano onsen caretaker", x: 18, y: 16 },
    { label: "volcano cable station", x: 6, y: 19 },
    { label: "volcano cable door", x: 7, y: 19 },
    { label: "volcano hiker", x: 13, y: 12 },
    { label: "volcano chest", x: 27, y: 18 },
  ]);

  // ── Bidirectional hooks back onto core maps (`ah_silvana_town` & `ah_starlight_shrine`) ──
  const silvana = project.maps[ctx.coreMapIds.silvana];
  if (silvana) {
    addDoor(silvana, "ev_sil_east_10", { x: 23, y: 10 }, AH_EXPANSION_MAP.silvanaMetro, { x: 1, y: 10 }, "right");
    addDoor(silvana, "ev_sil_east_11", { x: 23, y: 11 }, AH_EXPANSION_MAP.silvanaMetro, { x: 1, y: 11 }, "right");
    assertPassablePoints(project, silvana, [
      { label: "silvana east gate 10", x: 23, y: 10 },
      { label: "silvana east gate 11", x: 23, y: 11 },
      { label: "silvana east return landing", x: 22, y: 10 },
    ]);
  }

  const shrine = project.maps[ctx.coreMapIds.shrine];
  if (shrine) {
    addDoor(shrine, "ev_shrine_to_volcano", { x: 11, y: 8 }, AH_EXPANSION_MAP.volcanoRidge, { x: 16, y: 2 }, "down");
    assertPassablePoints(project, shrine, [
      { label: "shrine volcano return gate", x: 11, y: 8 },
      { label: "shrine volcano arrival", x: 10, y: 8 },
    ]);
  }

  return { silvanaMetro, marshRoute, volcanoRidge };
}

/**
 * Enhance existing core Astra maps with genuine Pokémon field interaction polish
 * WITHOUT disturbing any existing quest, door, or NPC coordinates:
 *   - `ah_route1`: HM `cut` obstacle guarding a bonus Quick Ball + Oran Berry cache.
 *   - `ah_starsand_cave`: HM `rockSmash` obstacle guarding a bonus Moon Stone + Hi-Potion cache.
 *   - Atmospheric overlays & sunlight:
 *       - `sunbeams` (`sunrays` + warm `sunlight`) on `ah_whisper_woods` & `ah_silvana_gym`
 *       - `fireflies` on `ah_starlight_shrine`
 *       - `ash` + `embers` on `ah_volcano_ridge` (already configured above)
 */
export function enhanceCoreAstraMaps(project: Project, ctx: AstraExpansionContext): void {
  // 1. HM Cut obstacle + bonus cache on Route 1 (eastern grass alcove clear of main path)
  const route1 = project.maps[ctx.coreMapIds.route1];
  if (route1) {
    const cutPos: Point = { x: 17, y: 15 };
    const cachePos: Point = { x: 18, y: 15 };
    assertPassablePoints(project, route1, [
      { label: "route1 cut obstacle", ...cutPos },
      { label: "route1 cut bonus cache", ...cachePos },
    ]);
    const cutEv = createFieldObstacleEvent("ev_r1_cut_tree", cutPos.x, cutPos.y, "cut", {
      name: "가느다란 덤불 나무",
      targetSwitchId: AH_EXPANSION_SWITCHES.route1CutCleared,
      allowEitherRequirement: true,
      requiredElementTypes: ["grass", "bug", "steel", "normal"],
      graphic: { sprite: { type: "uploaded", id: "mx_marker_chest" }, pattern: 0, transparent: false },
      promptText: "베어낼 수 있을 것 같은 가느다란 덤불 나무다! 『풀베기』로 베어낼까?",
      successText: "풀베기로 덤불을 말끔히 베어냈다! 안쪽에 보급함이 보인다!",
    });
    route1.events.push(cutEv);
    addChest(
      route1,
      "ev_r1_cut_cache",
      cachePos,
      AH_EXPANSION_SWITCHES.route1CutCache,
      [["mx_ball_quick", 2], ["mx_held_oran", 2]],
      "풀베기 너머 비밀 구석에서 퀵볼 2개와 회복 열매 2개를 찾았다!",
    );
  }

  // 2. HM Rock Smash obstacle + bonus cache on Starsand Cave (northeast dry alcove)
  const seaCave = project.maps[ctx.coreMapIds.seaCave];
  if (seaCave) {
    const rockPos: Point = { x: 17, y: 5 };
    const cachePos: Point = { x: 18, y: 5 };
    assertPassablePoints(project, seaCave, [
      { label: "seaCave rockSmash obstacle", ...rockPos },
      { label: "seaCave rockSmash bonus cache", ...cachePos },
    ]);
    const rockEv = createFieldObstacleEvent("ev_cave_rock_smash", rockPos.x, rockPos.y, "rockSmash", {
      name: "금 간 해식 바위",
      targetSwitchId: AH_EXPANSION_SWITCHES.caveSmashCleared,
      allowEitherRequirement: true,
      requiredSwitchId: ctx.badge1SwitchId,
      requiredElementTypes: ["fighting", "rock", "ground", "steel", "fire"],
      graphic: { sprite: { type: "uploaded", id: "mx_marker_chest" }, pattern: 0, transparent: false },
      promptText: "금이 가 있는 해식 바위다! 『바위깨기』로 부술까?",
      successText: "바위깨기로 바위를 산산조각 냈다! 안쪽 숨겨진 보물이 드러났다!",
    });
    seaCave.events.push(rockEv);
    addChest(
      seaCave,
      "ev_cave_smash_cache",
      cachePos,
      AH_EXPANSION_SWITCHES.caveSmashCache,
      [["mx_stone_moon", 1], ["item_hi_potion", 2]],
      "부서진 바위 뒤에서 달빛의 돌 1개와 좋은상처약 2개를 발견했다!",
    );
  }

  // 3. Atmospheric overlays & sunlight across iconic biomes
  const woods = project.maps[ctx.coreMapIds.woods];
  if (woods) {
    woods.atmosphereEffects = [
      { kind: "sunrays", amount: 0.55, speed: 0.65, size: 1.1, opacity: 0.65, sound: "none", volume: 0, tint: "#fff2c2" },
      { kind: "fireflies", amount: 0.35, speed: 0.7, size: 1.0, opacity: 0.72, sound: "insects", volume: 0.18 },
    ];
    woods.sunlight = { enabled: true, azimuth: 305, altitude: 60, opacity: 0.28, softness: 1.4 };
  }

  const gym = project.maps[ctx.coreMapIds.gym];
  if (gym) {
    gym.atmosphereEffects = [
      { kind: "sunrays", amount: 0.62, speed: 0.55, size: 1.25, opacity: 0.7, sound: "none", volume: 0, tint: "#fff4cc" },
    ];
    gym.sunlight = { enabled: true, azimuth: 320, altitude: 66, opacity: 0.24, softness: 1.3 };
  }

  const shrine = project.maps[ctx.coreMapIds.shrine];
  if (shrine) {
    shrine.atmosphereEffects = [
      { kind: "fireflies", amount: 0.68, speed: 0.75, size: 1.15, opacity: 0.88, sound: "chimes", volume: 0.22, tint: "#fff08a" },
    ];
  }
}

/**
 * Build the official Astra Archipelago Pokémon Town Map (`WorldAtlas`, `M` key overlay)
 * covering all 8 adventure hubs from Dawning Port to Starlight Shrine.
 */
export function buildAstraWorldAtlas(ctx: AstraExpansionContext): WorldAtlas {
  return {
    version: 1,
    id: "atlas_astra_archipelago",
    name: "아스트라 제도 지역 지도",
    structure: "region-routes",
    seed: 2026,
    width: 320,
    height: 240,
    startNodeId: "node_port",
    abilities: [
      { switchId: ctx.starterSwitchId, name: "첫 파트너" },
      { switchId: ctx.badge1SwitchId, name: "리프 배지" },
    ],
    pins: [
      { nodeId: "node_silvana", switchId: ctx.badge1SwitchId },
      { nodeId: "node_shrine", switchId: ctx.beaconRestoredSwitchId },
    ],
    nodes: [
      {
        id: "node_port",
        name: "물결항구",
        mapId: ctx.coreMapIds.port,
        kind: "town",
        x: 68,
        y: 186,
        w: 44,
        h: 28,
        entry: { x: 13, y: 17 },
        visitSwitchId: AH_EXPANSION_SWITCHES.atlasVisitPort,
        clearSwitchId: ctx.starterSwitchId,
        grants: [ctx.starterSwitchId],
      },
      {
        id: "node_route1",
        name: "1번 도로 · 바람언덕",
        mapId: ctx.coreMapIds.route1,
        kind: "route",
        x: 74,
        y: 142,
        w: 32,
        h: 28,
        entry: { x: 11, y: 30 },
        visitSwitchId: AH_EXPANSION_SWITCHES.atlasVisitRoute1,
        clearSwitchId: AH_EXPANSION_SWITCHES.atlasVisitSilvana,
        grants: [],
      },
      {
        id: "node_silvana",
        name: "솔바람 마을",
        mapId: ctx.coreMapIds.silvana,
        kind: "town",
        x: 68,
        y: 96,
        w: 44,
        h: 28,
        entry: { x: 10, y: 20 },
        visitSwitchId: AH_EXPANSION_SWITCHES.atlasVisitSilvana,
        clearSwitchId: ctx.badge1SwitchId,
        grants: [ctx.badge1SwitchId],
      },
      {
        id: "node_woods",
        name: "반딧불 숲",
        mapId: ctx.coreMapIds.woods,
        kind: "field",
        x: 10,
        y: 96,
        w: 42,
        h: 28,
        entry: { x: 14, y: 30 },
        visitSwitchId: AH_EXPANSION_SWITCHES.atlasVisitWoods,
        clearSwitchId: AH_EXPANSION_SWITCHES.atlasVisitWoods,
        grants: [],
      },
      {
        id: "node_metro",
        name: "솔바람 메트로",
        mapId: AH_EXPANSION_MAP.silvanaMetro,
        kind: "town",
        x: 134,
        y: 96,
        w: 48,
        h: 28,
        entry: { x: 1, y: 10 },
        visitSwitchId: AH_EXPANSION_SWITCHES.atlasVisitMetro,
        clearSwitchId: AH_EXPANSION_SWITCHES.atlasVisitMetro,
        grants: [],
      },
      {
        id: "node_marsh",
        name: "안개 늪지 & 발전소",
        mapId: AH_EXPANSION_MAP.marshRoute,
        kind: "route",
        x: 202,
        y: 96,
        w: 46,
        h: 28,
        entry: { x: 1, y: 12 },
        visitSwitchId: AH_EXPANSION_SWITCHES.atlasVisitMarsh,
        clearSwitchId: AH_EXPANSION_SWITCHES.marshGuardWon,
        grants: [],
      },
      {
        id: "node_cave",
        name: "별모래 해식동굴",
        mapId: ctx.coreMapIds.seaCave,
        kind: "dungeon",
        x: 104,
        y: 48,
        w: 44,
        h: 28,
        entry: { x: 11, y: 16 },
        visitSwitchId: AH_EXPANSION_SWITCHES.atlasVisitCave,
        clearSwitchId: AH_EXPANSION_SWITCHES.atlasVisitShrine,
        grants: [],
      },
      {
        id: "node_volcano",
        name: "화산 협곡 & 온천",
        mapId: AH_EXPANSION_MAP.volcanoRidge,
        kind: "field",
        x: 248,
        y: 48,
        w: 48,
        h: 28,
        entry: { x: 1, y: 13 },
        visitSwitchId: AH_EXPANSION_SWITCHES.atlasVisitVolcano,
        clearSwitchId: AH_EXPANSION_SWITCHES.atlasVisitVolcano,
        grants: [],
      },
      {
        id: "node_shrine",
        name: "하늘곶 유적",
        mapId: ctx.coreMapIds.shrine,
        kind: "boss",
        x: 174,
        y: 12,
        w: 50,
        h: 26,
        entry: { x: 7, y: 12 },
        visitSwitchId: AH_EXPANSION_SWITCHES.atlasVisitShrine,
        clearSwitchId: ctx.endingSwitchId,
        grants: [ctx.beaconRestoredSwitchId],
      },
    ],
    edges: [
      { id: "e_port_r1", from: "node_port", to: "node_route1", requires: [ctx.starterSwitchId], oneWay: false },
      { id: "e_r1_silvana", from: "node_route1", to: "node_silvana", requires: [], oneWay: false },
      { id: "e_silvana_woods", from: "node_silvana", to: "node_woods", requires: [], oneWay: false },
      { id: "e_silvana_metro", from: "node_silvana", to: "node_metro", requires: [], oneWay: false },
      { id: "e_metro_marsh", from: "node_metro", to: "node_marsh", requires: [], oneWay: false },
      { id: "e_marsh_volcano", from: "node_marsh", to: "node_volcano", requires: [], oneWay: false },
      { id: "e_volcano_metro_cable", from: "node_volcano", to: "node_metro", requires: [], oneWay: true },
      { id: "e_silvana_cave", from: "node_silvana", to: "node_cave", requires: [ctx.badge1SwitchId], oneWay: false },
      { id: "e_cave_shrine", from: "node_cave", to: "node_shrine", requires: [], oneWay: false },
      { id: "e_volcano_shrine", from: "node_volcano", to: "node_shrine", requires: [ctx.badge1SwitchId], oneWay: false },
    ],
  };
}
