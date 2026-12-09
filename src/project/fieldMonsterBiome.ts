// 맵의 필드 환경(바이옴·칩셋·이름·전투 배경·메모)에 어울리는 일반 몬스터(잡몹)를 판별·선별한다.
// 슬라임 일색 폴백뿐 아니라 들판에 동굴 박쥐·유령·드래곤이 서는 환경 불일치를 막기 위한 단일 정본.
import type { EnemyRecord, GameMap, Project, TroopRecord } from "./types";
import { tilesetEraGroup } from "./mapSettingIntent";
import { standInOriginalArt } from "./defaults/currentMonsterStandIns";

export type FieldBiome =
  | "plains"
  | "forest"
  | "cave"
  | "crypt"
  | "snow"
  | "desert"
  | "water"
  | "volcano"
  | "east-asia"
  | "scifi-steam"
  | "modern"
  | "sky";

export interface FieldBiomeSpec {
  readonly id: FieldBiome;
  readonly label: string;
  /** 이 필드에 자연스럽게 어울리는 일반 잡몹(enemy_ 접두 제거 꼬리, 앞쪽일수록 대표 종). */
  readonly foes: readonly string[];
}

export const FIELD_BIOME_SPECS: Readonly<Record<FieldBiome, FieldBiomeSpec>> = {
  plains: {
    id: "plains",
    label: "들판·초원",
    foes: ["wolf_grey", "boar_tusk", "bee_giant", "goblin_scout", "mantis_blade", "beetle_horn", "snake_viper", "slime_green", "slime"],
  },
  forest: {
    id: "forest",
    label: "숲",
    foes: ["wolf_grey", "boar_tusk", "bee_giant", "plant_carnivore", "bear_brown", "goblin_scout", "spider_cave", "moth_dust", "slime_green"],
  },
  cave: {
    id: "cave",
    label: "동굴·광산",
    foes: ["cave_bat", "bat_cave", "spider_cave", "mine_skel_archer", "rat_giant", "moth_dust", "kobold_digger", "bear_brown", "slime_green"],
  },
  crypt: {
    id: "crypt",
    label: "묘지·폐허·성",
    foes: ["rune_warden", "cursed_grimoire", "dark_wizard", "ghost_pale", "skeleton_bone", "mine_skel_archer", "zombie_rot", "ghoul_grave", "wraith_dark", "bat_cave", "spider_cave", "armor_living", "eye_floating"],
  },
  snow: {
    id: "snow",
    label: "설원·빙굴",
    foes: ["blizzard_wolf", "frost_wraith", "frost_knight", "yeti_frost", "wolf_grey", "wolf_dire", "bear_brown", "wisp_blue", "ghost_pale", "bird_hawk", "golem_crystal"],
  },
  desert: {
    id: "desert",
    label: "사막·황무지",
    foes: ["dune_raider", "scarab_beetle", "anubis_guard", "rust_marauder", "rad_scorpion", "scrap_hound", "beetle_horn", "snake_viper", "bandit_mask", "spirit_fire", "golem_clay", "centipede_fire", "scorpion_sand", "worm_sand"],
  },
  water: {
    id: "water",
    label: "해안·늪·물가",
    foes: ["pirate_deckhand", "pirate_gunner", "corsair_raider", "crab_rock", "eel_electric", "spirit_water", "snake_viper", "lizardman_spear", "slime_green"],
  },
  volcano: {
    id: "volcano",
    label: "화산·용암",
    foes: ["centipede_fire", "hound_hell", "spirit_fire", "salamander_flame", "imp_mischief"],
  },
  "east-asia": {
    id: "east-asia",
    label: "동양 전통(조선·무림)",
    foes: ["boar_tusk", "wolf_grey", "bandit_mask", "bear_brown", "snake_viper", "dokkaebi_club", "gumiho", "mantis_blade"],
  },
  "scifi-steam": {
    id: "scifi-steam",
    label: "SF·스팀펑크",
    foes: ["steam_drone", "furnace_trooper", "bronze_golem", "cyber_punk", "cyber_drone", "cyber_enforcer", "security_bot", "clockwork_soldier", "steam_golem", "eye_floating"],
  },
  modern: {
    id: "modern",
    label: "현대 도심·외곽",
    foes: ["bandit_mask", "hound_hell", "rat_giant", "ghost_pale", "eye_floating", "security_bot"],
  },
  sky: {
    id: "sky",
    label: "하늘·고산",
    foes: ["bird_hawk", "bee_giant", "moth_dust", "wisp_blue", "harpy_cliff", "dragon_whelp"],
  },
};

const NAME_BIOME_RULES: readonly [RegExp, FieldBiome][] = [
  [/화산|용암|마그마|불타는|지옥|심연|\b(?:volcano|volcanic|lava|magma|inferno|abyss)\b/iu, "volcano"],
  [/설원|눈밭|눈길|빙굴|빙하|서리|얼음|겨울|만년설|\b(?:snow|snowy|ice|icy|frost|frozen|glacier|blizzard)\b/iu, "snow"],
  [/사막|모래|오아시스|피라미드|왕묘|황무지|협곡|\b(?:desert|sand|sandy|oasis|pyramid|dunes?|wasteland)\b/iu, "desert"],
  [/묘지|무덤|납골|카타콤|폐허|고딕|저택|유령|망령|마법탑|어둠의\s*성|마왕성|성채|\b(?:crypt|grave|graveyard|catacombs?|ruins?|gothic|manor|haunted|castle|tower)\b/iu, "crypt"],
  [/동굴|광산|폐광|갱도|지하|하수도|굴\b|\b(?:caves?|caverns?|mines?|sewers?|underground|tunnels?|dungeons?)\b/iu, "cave"],
  [/하늘|구름|천공|부유섬|\b(?:sky|clouds?|floating)\b/iu, "sky"],
  [/해안|해변|바다|항구|포구|늪|습지|호수|강가|섬|난파선|\b(?:beach|coast|coastal|sea|harbor|harbour|swamp|marsh|lake|river|islands?|shipwreck)\b/iu, "water"],
  [/숲|수풀|밀림|우림|삼림|나무숲|\b(?:forest|woods?|woodland|jungle|grove)\b/iu, "forest"],
  [/들판|초원|평원|가도|길목|목초|언덕|야외|\b(?:plains?|fields?|meadows?|roads?|routes?|hills?|grasslands?)\b/iu, "plains"],
];

/** 맵의 칩셋·이름·메모·전투 배경·날씨로부터 필드 바이옴을 추론한다. */
export function inferFieldBiome(project: Project, map: GameMap | undefined): FieldBiome {
  if (!map) return "plains";
  const tileset = project.tilesets[map.tilesetId];
  const tsId = (map.tilesetId ?? "").toLowerCase();
  const text = `${map.name ?? ""} ${map.note ?? ""} ${(map.locations ?? []).map((l) => l.name ?? "").join(" ")}`;

  // 1) 이름·메모의 명시적 세부 지형(예: 사막 안 지하 묘실, 조선 안 동굴)이 있으면 먼저 존중
  for (const [re, biome] of NAME_BIOME_RULES) {
    if (re.test(text)) {
      // 동양·SF·현대 전용 칩셋에서 '들판/길'처럼 흔한 말만 있으면 시대 테마를 유지한다.
      if (biome === "plains") break;
      return biome;
    }
  }

  // 2) 전용 월드/시대 칩셋 ID
  if (/snow|ice|frost/u.test(tsId)) return "snow";
  if (/desert|pyramid/u.test(tsId)) return "desert";
  if (/pirate|coast|water|swamp/u.test(tsId)) return "water";
  if (/sky_island/u.test(tsId)) return "sky";
  if (/gothic|catacomb|crypt/u.test(tsId)) return "crypt";
  if (/cave|mine|dungeon/u.test(tsId)) return "cave";

  const era = tilesetEraGroup(tileset ?? map.tilesetId);
  if (era === "east-asia-trad") return "east-asia";
  if (era === "scifi-steam") return "scifi-steam";
  if (era === "modern") return "modern";

  // 3) 맵 전투 배경·날씨
  const bg = (map.battleBackground ?? "").toLowerCase();
  if (bg.includes("volcano")) return "volcano";
  if (bg.includes("snow") || bg.includes("ice")) return "snow";
  if (bg.includes("desert")) return "desert";
  if (bg.includes("cave") || bg.includes("tomb")) return "cave";
  if (bg.includes("beach") || bg.includes("swamp")) return "water";
  if (bg.includes("forest")) return "forest";
  if (bg.includes("plains")) return "plains";

  if (map.climate?.mode === "fixed" && map.climate.weather === "snow") return "snow";

  return "plains";
}

export function leadEnemyOfTroop(project: Project, troop: TroopRecord | string | undefined): EnemyRecord | undefined {
  const record = typeof troop === "string" ? project.database.troops.find((t) => t.id === troop) : troop;
  if (!record) return undefined;
  const leadId = record.members?.[0]?.enemyId ?? record.enemyIds?.[0];
  return leadId ? project.database.enemies.find((e) => e.id === leadId) : undefined;
}

export function isSlimeEnemy(enemy: Pick<EnemyRecord, "id" | "name" | "monsterResourceId"> | undefined): boolean {
  if (!enemy) return false;
  return /(?:slime|ooze|슬라임|점액)/iu.test(`${enemy.id} ${enemy.name ?? ""} ${enemy.monsterResourceId ?? ""}`);
}

export function isBossLikeTroop(project: Project, troop: TroopRecord): boolean {
  if (/(?:^|_)boss(?:_|$)|dragon|golem_guard/iu.test(troop.id)) return true;
  const lead = leadEnemyOfTroop(project, troop);
  if (!lead) return false;
  if (lead.role === "boss") return true;
  if ((lead.rewards?.exp ?? 0) >= 200) return true;
  if (/(?:dragon|demon_lord|lich_frost|behemoth|archdemon|kraken|hydra|minotaur)/iu.test(`${lead.id} ${lead.monsterResourceId ?? ""}`)) return true;
  return false;
}

/** 적이 주어진 바이옴의 선호 목록에서 몇 순위인지 (0 = 최고 적합, -1 = 목록에 없음). */
export function biomeEnemyRank(enemy: Pick<EnemyRecord, "id" | "monsterResourceId"> | undefined, biome: FieldBiome): number {
  if (!enemy) return -1;
  const spec = FIELD_BIOME_SPECS[biome];
  const tail = enemy.id.replace(/^enemy_(?:v2_field_|dg_[a-z]+_field\d*_|fit_|biome_)?/u, "").replace(/-/gu, "_");
  const artTail = (enemy.monsterResourceId ?? "").replace(/^generated-enemy-/u, "").replace(/-/gu, "_");
  for (let i = 0; i < spec.foes.length; i += 1) {
    const want = spec.foes[i]!;
    if (tail === want || artTail === want || tail.endsWith(`_${want}`) || artTail.endsWith(`_${want}`)) return i;
  }
  return -1;
}

/**
 * 프로젝트의 기존 트룹 목록을 주어진 맵 바이옴에 어울리는 순으로 정렬한다.
 * - 보스급 트룹 제외(옵션)
 * - 바이옴 선호 목록에 맞는 비슬라임 트룹 > 바이옴 선호 슬라임 > 기타 비슬라임 > 기타 슬라임
 * - 선두 그림(monsterResourceId) 중복 제거(옵션)
 */
export function rankFieldTroopsForBiome(
  project: Project,
  troopIds: readonly string[],
  biome: FieldBiome,
  options: { readonly excludeBoss?: boolean; readonly uniqueArt?: boolean } = {},
): string[] {
  const { excludeBoss = true, uniqueArt = true } = options;
  const scored = troopIds
    .map((id, order) => {
      const troop = project.database.troops.find((t) => t.id === id);
      if (!troop) return null;
      if (excludeBoss && isBossLikeTroop(project, troop)) return null;
      const lead = leadEnemyOfTroop(project, troop);
      const rank = biomeEnemyRank(lead, biome);
      const slime = isSlimeEnemy(lead);
      const tier = rank >= 0 ? (slime ? 1 : 0) : (slime ? 3 : 2);
      const art = lead?.monsterResourceId || lead?.id || id;
      return { id, tier, rank: rank >= 0 ? rank : 999, order, art };
    })
    .filter((entry): entry is NonNullable<typeof entry> => entry !== null);

  scored.sort((a, b) => a.tier - b.tier || a.rank - b.rank || a.order - b.order);

  if (!uniqueArt) return scored.map((entry) => entry.id);
  const seen = new Set<string>();
  const out: string[] = [];
  for (const entry of scored) {
    if (seen.has(entry.art)) continue;
    seen.add(entry.art);
    out.push(entry.id);
  }
  return out;
}

/** 주어진 바이옴에 어울리는 프로젝트 DB 적 레코드(고유 현행 그림·비슬라임 우선, 중복 그림 제거). */
export function biomeEnemyCandidates(project: Project, biome: FieldBiome): EnemyRecord[] {
  const spec = FIELD_BIOME_SPECS[biome];
  const byTail = new Map<string, EnemyRecord>();
  for (const enemy of project.database.enemies) {
    if (/^enemy_(?:v2|dg|fit|path|biome)_/u.test(enemy.id)) continue;
    const tail = enemy.id.replace(/^enemy_/u, "").replace(/-/gu, "_");
    if (!byTail.has(tail)) byTail.set(tail, enemy);
  }
  const matched: EnemyRecord[] = [];
  for (const want of spec.foes) {
    const enemy = byTail.get(want);
    if (!enemy) continue;
    // 보스 티어 적(exp >= 200 또는 role === "boss")은 일반 필드 잡몹 자동 생성에서 제외한다.
    if (enemy.role === "boss" || (enemy.rewards?.exp ?? 0) >= 200) continue;
    matched.push(enemy);
  }
  // 대역 그림(예: 미라 → 창백한 유령)보다 자기 고유 현행 그림을 가진 종을 먼저 세워 시각 불일치를 막는다.
  const ordered = [
    ...matched.filter((e) => !isSlimeEnemy(e) && !standInOriginalArt(e)),
    ...matched.filter((e) => !isSlimeEnemy(e) && !!standInOriginalArt(e)),
    ...matched.filter((e) => isSlimeEnemy(e)),
  ];
  const out: EnemyRecord[] = [];
  const seenArt = new Set<string>();
  for (const enemy of ordered) {
    const art = enemy.monsterResourceId || enemy.id;
    if (seenArt.has(art)) continue;
    seenArt.add(art);
    out.push(enemy);
  }
  return out;
}
