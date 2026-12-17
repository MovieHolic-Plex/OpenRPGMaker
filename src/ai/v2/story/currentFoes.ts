// v2 가 세우는 적은 현행 그림(『폴른 스타』가 쓰는 새 전투 시트 — @/assets/currentMonsterArt)이 있는 종에서만 고른다.
// 왜(2026-11-12 오너, r1w-fun): 기본 DB 적 106종의 번들 3×3 그림(구형)이 그대로 섰다 — 폴른 스타와 다른 그림체, 맵에는 옛 걷기 칩.
// 고르는 함수들(place/placeTheme · place/builders/dungeonFoes · story/sceneVerbs · blueprintPath.foeTroop)이 여기 하나에 묻는다:
//   currentFoe(적 id) → 그 적의 그림이 현행이면 그 적, 아니면 가장 가까운 현행 종(대역) + 바란 그림 이름(없는 그림 줄에 싣는다 — 그릴 목록).
// 고른 적의 그림은 그 자리에서 프로젝트에 넣는다(전투·맵 그림이 같은 새 그림이 된다). 옛 판은 끝맺음 current-monster-art 단계가 맞춘다.
import { hasCurrentMonsterArt, installCurrentMonsterArt, isCurrentMonsterArt } from "@/assets/currentMonsterArt";
import { fieldGraphicForBattler } from "@/editor/tools/fieldEnemyGraphics";
import { decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import type { Project } from "@/project/types";
import { isGeneratedMonsterSprite } from "@/assets/generatedMonsterSprites";
import { RETRO_MONSTER_PLAN } from "@/assets/retroMonsterPlan";
import { CURRENT_MONSTER_STAND_IN, standInOriginalArt } from "@/project/defaults/currentMonsterStandIns";

type Obj = Record<string, unknown>;

/** 현행 그림이 없는 종 → 가장 가까운 현행 종(기본 DB 적 id 의 enemy_ 뺀 꼬리). 표는 새 프로젝트 기본 적 대역과 같은 것(defaults/currentMonsterStandIns). */
const STAND_IN = CURRENT_MONSTER_STAND_IN;

const enemyOf = (project: Project, enemyId: string | undefined) => project.database.enemies.find((e) => e.id === enemyId);
const artOf = (project: Project, enemyId: string | undefined): string | undefined => (enemyOf(project, enemyId) as { monsterResourceId?: string } | undefined)?.monsterResourceId;

/** 그 무리에서 앞장선 적. */
export const leadEnemyId = (project: Project, troopId: string | undefined): string | undefined => {
  const troop = project.database.troops.find((t) => t.id === troopId);
  return troop?.members?.length ? troop.members[0]!.enemyId : troop?.enemyIds?.[0];
};

const stripPrefix = (value: string, prefix: string): string => (value.startsWith(prefix) ? value.slice(prefix.length) : value);

/** 바란 그림의 이름 — 그 적 그림 id 의 꼬리(lizardman-spear). 같은 종은 늘 같은 이름이다. */
export const wantedArtName = (project: Project, enemyId: string): string => {
  const raw = standInOriginalArt(enemyOf(project, enemyId) as { id: string; monsterResourceId?: string } | undefined) ?? artOf(project, enemyId) ?? enemyId;
  return stripPrefix(stripPrefix(raw, "generated-enemy-"), "enemy_").replaceAll("_", "-");
};

/** 그 적의 그림이 현행 세트인가. */
/** 그 적의 그림이 현행 세트인가 — 새 프로젝트가 대역 그림을 실어 둔 기본 적(standInOriginalArt)은 제 그림이 아니므로 아니다. */
export const hasCurrentArt = (project: Project, enemyId: string | undefined): boolean =>
  isCurrentMonsterArt(artOf(project, enemyId)) && !standInOriginalArt(enemyOf(project, enemyId) as { id: string; monsterResourceId?: string } | undefined);

export interface CurrentFoe {
  /** 세울 적(현행 그림이 있는 기본 DB 적). */
  readonly enemyId: string;
  /** 대역일 때 — 정말 바란 그림의 이름. */
  readonly wanted?: string;
}

/**
 * 이 적을 세우려 할 때 실제로 세울 적 — 그림이 현행이면 그대로, 아니면 대역(가장 가까운 현행 종). 둘 다 없으면 undefined(부르는 쪽이 다른 후보로 간다).
 * 고른 적의 그림을 프로젝트에 넣는다.
 */
export function currentFoe(project: Project, enemyId: string | undefined): CurrentFoe | undefined {
  if (!enemyId || !enemyOf(project, enemyId)) return undefined;
  if (hasCurrentArt(project, enemyId)) { useCurrentArt(project, enemyId); return { enemyId }; }
  const standIn = `enemy_${STAND_IN[stripPrefix(enemyId, "enemy_")] ?? ""}`;
  if (!hasCurrentArt(project, standIn)) return undefined;
  useCurrentArt(project, standIn);
  return { enemyId: standIn, wanted: wantedArtName(project, enemyId) };
}

/**
 * 모델이 글로 짚은 적 — 그 적의 그림이 어느 묶음에든 있으면(현행 세트가 아닌 옛 묶음이어도) 그 적 그대로, 없으면 currentFoe(가장 가까운 현행 종 + 바란 그림).
 * 한 화풍(현행 세트)은 구성기가 스스로 고를 때의 기본값이다 — 모델이 고른 것이 실제로 있으면 쓴다(오너 2026-11-16 «에셋을 자유롭게»).
 * 옛 묶음 그림으로 선 적은 끝맺음 step-foes 가 «old-set picture» 없는 그림 줄로 알린다.
 * 왜(2026-11-16 확인 빌드 r6a P6 · r7a): «거대한 해골 종지기» 가 던전의 푸른 용으로 서고 싸웠다 — 해골 그림은 옛 묶음에 있었다.
 */
export function namedFoe(project: Project, enemyId: string | undefined): CurrentFoe | undefined {
  const art = artOf(project, enemyId);
  if (enemyId && art && !isCurrentMonsterArt(art) && isGeneratedMonsterSprite(art)) return { enemyId };
  return currentFoe(project, enemyId);
}

/** 그 적의 현행 그림을 프로젝트에 넣는다(그림 데이터를 읽어 둔 뒤에만 — 아니면 끝맺음 단계가 넣는다). */
export function useCurrentArt(project: Project, enemyId: string | undefined): void {
  const art = artOf(project, enemyId);
  if (art && isCurrentMonsterArt(art) && !hasCurrentMonsterArt(project, art)) installCurrentMonsterArt(project, [art]);
}

function walk(node: unknown, visit: (cmd: Obj) => void): void {
  if (Array.isArray(node)) { for (const n of node) walk(n, visit); return; }
  if (!node || typeof node !== "object") return;
  visit(node as Obj);
  for (const v of Object.values(node as Obj)) if (v && typeof v === "object") walk(v, visit);
}

/** 맵에서 실제로 싸우게 되는 무리(이벤트의 전투 명령 · 조우 표) → 그 무리가 쓰이는 맵 이름. */
function battleTroops(project: Project): Map<string, string> {
  const used = new Map<string, string>();
  for (const map of Object.values(project.maps)) {
    const where = map.name ?? map.id;
    for (const entry of map.encounterTable ?? []) if (entry.troopId && !used.has(entry.troopId)) used.set(entry.troopId, where);
    walk(map.events ?? [], (c) => { if (c.kind === "battleProcessing" && typeof c.troopId === "string" && !used.has(c.troopId)) used.set(c.troopId, where); });
  }
  return used;
}

/**
 * 옛 판 맞추기 — 맵에서 싸우는 무리의 적마다 현행 그림을 넣고, 그 적이 옛 걷기 칩(같은 종류의 charset)으로 서 있으면 전투 그림으로 세운다.
 * 현행 그림이 없는 종은 그대로 두고 바란 그림을 돌려준다(없는 그림 줄 — 그릴 목록). 되풀이 안전.
 */
export function settleCurrentArtIn(project: Project): { readonly notes: string[]; readonly missing: { readonly wanted: string; readonly where: string; readonly name: string }[] } {
  const notes: string[] = [];
  const missing = new Map<string, { wanted: string; where: string; name: string }>();
  const installed: string[] = [];
  const troops = battleTroops(project);
  for (const [troopId, where] of troops) {
    const troop = project.database.troops.find((t) => t.id === troopId);
    const ids = new Set([...(troop?.enemyIds ?? []), ...(troop?.members ?? []).map((m) => m.enemyId)]);
    for (const enemyId of ids) {
      const art = artOf(project, enemyId);
      if (!art) continue;
      // 제 그림이 없는 종: 옛 그림(올리지 않은 generated-enemy-*)이거나, 새 프로젝트가 대역 현행 그림을 실어 둔 기본 적(2026-11-24 qa1124 — 바란 그림은 원래 그림).
      const ownArtMissing = !!standInOriginalArt(enemyOf(project, enemyId) as { id: string; monsterResourceId?: string } | undefined)
        || (!isCurrentMonsterArt(art) && art.startsWith("generated-enemy-") && !project.assets.uploaded[art]);
      if (ownArtMissing) { const wanted = wantedArtName(project, enemyId); if (!missing.has(wanted)) missing.set(wanted, { wanted, where, name: String(enemyOf(project, enemyId)?.name ?? enemyId) }); }
      if (!isCurrentMonsterArt(art)) continue;
      if (hasCurrentMonsterArt(project, art)) continue;
      useCurrentArt(project, enemyId);
      if (hasCurrentMonsterArt(project, art)) installed.push(stripPrefix(art, "generated-enemy-"));
    }
  }
  if (installed.length) notes.push(`적 그림 ${[...new Set(installed)].length}종을 현행 그림으로(${[...new Set(installed)].join("·")})`);
  // 맵 위 그림: 현행 그림이 든 적이 같은 종류의 옛 걷기 칩으로 서 있으면 전투 그림 그대로 세운다(런타임이 그 그림에서 걷기 칩을 뽑는다).
  let restood = 0;
  for (const map of Object.values(project.maps)) {
    map.events = (map.events ?? []).map((ev) => {
      let changed = false;
      const pages = (ev.pages ?? []).map((page) => {
        let troopId = "";
        walk(page.commands ?? [], (c) => { if (c.kind === "battleProcessing" && typeof c.troopId === "string") troopId ||= c.troopId; });
        const art = troopId ? artOf(project, leadEnemyId(project, troopId)) : undefined;
        if (!art || !hasCurrentMonsterArt(project, art)) return page;
        const chip = fieldGraphicForBattler(art);
        const graphic = (page.graphic ?? {}) as { sprite?: { id?: unknown }; pattern?: unknown };
        if (!chip || graphic.sprite?.id !== chip.textureKey) return page;
        if (typeof graphic.pattern !== "number" || decodeCharsetFrameIndex(graphic.pattern).characterIndex !== chip.characterIndex) return page;
        changed = true; restood += 1;
        return { ...page, graphic: { sprite: { type: "bundled", id: art }, direction: "down", pattern: 0 } } as typeof page;
      });
      return changed ? { ...ev, pages } : ev;
    });
  }
  if (restood) notes.push(`맵 위 적 ${restood}곳을 옛 걷기 칩에서 전투 그림으로`);
  return { notes, missing: [...missing.values()] };
}

// ---------------------------------------------------------------- 보스 그림은 게임 안에서 하나씩
// 왜(2026-11-15 버들항 던전): 현행 그림이 있는 종이 서른여덟뿐이라 주제 보스가 대역으로 접히면 한 그림에 몰린다 — 리치·마왕·대마법사가 모두
// 어둠 망령, 붉은 용·얼음 용·본 드래곤이 모두 푸른 용. 던전 둘을 지은 게임에서 두 보스가 같은 그림이었다(planTroops 의 taken 은 한 번 부를 때만 살았다).
// 이 게임의 다른 곳 보스가 이미 쓰는 그림은 «쓴 그림» 이고, 새 보스는 남은 그림 가운데 가장 가까운 종(BOSS_KIN) → 센 종 순으로 고른다.

/** 보스 그림이 이미 쓰였을 때 대신 설 가까운 종(적 id 의 enemy_ 뺀 꼬리, 앞이 가깝다). */
const BOSS_KIN: Readonly<Record<string, readonly string[]>> = {
  dragon_blue: ["elder_chimera", "archdemon", "dragon_whelp", "spirit_fire", "basilisk"],
  archdemon: ["elder_chimera", "fallen_commander", "lich_sovereign", "dragon_blue", "wraith_dark"],
  lich_sovereign: ["sun_pharaoh", "winter_archon", "wraith_dark", "mummy_priest", "hex_witch", "fallen_commander"],
  wraith_dark: ["ghost_captain", "lich_sovereign", "jiangshi", "eye_floating", "ghost_pale"],
  ghost_captain: ["kraken", "corsair_raider", "eel_electric", "jelly_lantern"],
  winter_archon: ["yeti_frost", "frost_knight", "lich_sovereign", "golem_crystal"],
  chronos_colossus: ["ruin_behemoth", "steam_golem", "bronze_golem", "clockwork_soldier", "omega_mech"],
  omega_mech: ["security_bot", "cyber_enforcer", "chronos_colossus", "steam_golem"],
  sun_pharaoh: ["mummy_priest", "anubis_guard", "lich_sovereign", "gargoyle_sentinel", "golem_stone"],
  ruin_behemoth: ["steam_golem", "chronos_colossus", "troll_cave", "golem_iron", "security_bot"],
  elder_chimera: ["dragon_blue", "archdemon", "lich_sovereign", "gargoyle_sentinel", "dragon_whelp"],
  steam_golem: ["ruin_behemoth", "chronos_colossus", "bronze_golem", "clockwork_soldier", "security_bot"],
  security_bot: ["omega_mech", "cyber_enforcer", "cyber_drone", "steam_golem", "clockwork_soldier"],
  golem_iron: ["ruin_behemoth", "chronos_colossus", "steam_golem", "bronze_golem", "clockwork_soldier", "golem_stone"],
  golem_stone: ["ruin_behemoth", "gargoyle_sentinel", "golem_crystal", "troll_cave", "golem_clay"],
  golem_crystal: ["winter_archon", "golem_stone", "gargoyle_sentinel", "yeti_frost"],
  yeti_frost: ["winter_archon", "frost_knight", "blizzard_wolf", "bear_brown", "wolf_dire"],
  kraken: ["ghost_captain", "eel_electric", "jelly_lantern", "crab_rock", "spirit_water"],
  gumiho: ["dokkaebi_club", "jiangshi", "baram_dokkaebi", "hex_witch"],
  dokkaebi_club: ["baram_dokkaebi", "troll_cave", "orc_warrior", "jiangshi"],
  fallen_commander: ["archdemon", "dokkaebi_club", "battle_mage", "orc_warrior"],
  spider_cave: ["basilisk", "mantis_blade", "centipede_fire", "bear_brown"],
  slime_green: ["jelly_lantern", "leafling_01", "crab_rock", "spirit_water"],
  spirit_water: ["kraken", "jelly_lantern", "eel_electric", "crab_rock"],
  goblin_scout: ["orc_warrior", "bandit_archer", "imp_trickster", "bandit_mask"],
  wolf_dire: ["yeti_frost", "bear_brown", "hound_hell"],
  hound_hell: ["wolf_dire", "basilisk", "spirit_fire"],
};

const isBossId = (id: string): boolean => id.endsWith("_boss") || id.includes("_boss_");

/**
 * 이 게임의 보스들이 이미 쓰는 적 그림 — 도망 불가 보스전 또는 _boss 식별자의 전투 무리에서 앞장선 적의 그림. skip 맵은 뺀다.
 */
export function bossArtInUse(project: Project, skip: (map: { id: string; name?: string }) => boolean = () => false): Set<string> {
  const used = new Set<string>();
  for (const map of Object.values(project.maps)) {
    if (skip(map)) continue;
    for (const ev of map.events ?? []) walk(ev.pages ?? [], (c) => {
      if (c.kind !== "battleProcessing" || typeof c.troopId !== "string") return;
      if (c.canEscape !== false && !isBossId(ev.id) && !isBossId(c.troopId)) return;
      const a = artOf(project, leadEnemyId(project, c.troopId));
      if (a) used.add(a);
    });
  }
  return used;
}

const keyHash = (key: string): number => [...key].reduce((h, ch) => (Math.imul(h, 31) + ch.charCodeAt(0)) >>> 0, 17);

/**
 * 보스로 설 적 — want(이미 현행 그림으로 접힌 적)의 그림이 이 게임의 다른 보스와 겹치면 남은 그림의 종으로 바꾼다.
 * 순서: 가까운 종(BOSS_KIN) → 기본 DB 의 현행 그림 종을 센 순으로(위 여섯은 게임 열쇠로 돌린다 — 게임마다 다른 종이 먼저). avoid = 잡몹과 닮은 종 등 부르는 쪽 금지.
 * 남은 그림이 없으면 want 그대로(겹침을 받아들인다).
 */
export function distinctBossFoe(project: Project, want: string, used: ReadonlySet<string>, avoid: (enemyId: string) => boolean, key: string): string {
  const free = (id: string): boolean => { const a = artOf(project, id); return !!a && hasCurrentArt(project, id) && !used.has(a) && !avoid(id); };
  if (!used.has(artOf(project, want) ?? "")) return want;
  const kin = (BOSS_KIN[stripPrefix(want, "enemy_")] ?? []).map((t) => `enemy_${t}`).filter((id) => enemyOf(project, id));
  const strength = (id: string): number => { const s = enemyOf(project, id)?.stats; return (s?.maxHp ?? 0) + 4 * (s?.attack ?? 0); };
  const pool = project.database.enemies.map((e) => e.id).filter((id) => id.startsWith("enemy_") && !id.startsWith("enemy_v2_") && !id.startsWith("enemy_dg_") && hasCurrentArt(project, id))
    .sort((a, b) => strength(b) - strength(a) || a.localeCompare(b));
  const head = pool.slice(0, 6), turn = head.length ? keyHash(key) % head.length : 0;
  const order = [...kin, ...head.slice(turn), ...head.slice(0, turn), ...pool.slice(6)];
  const pick = order.find(free);
  if (!pick) return want;
  useCurrentArt(project, pick);
  return pick;
}

/**
 * 글(모델이 적은 이름·생김새)이 이름과 그림 설계 글로 짚은 적 — 그 적의 그림이 어느 묶음에든 있으면(현행 세트가 아니어도) 그 적. 겹치는 낱말이 둘 이상이고
 * 그런 적이 하나로 갈릴 때만(«해골» 한 낱말은 해골·해골 궁수·해골 기사를 가르지 못한다). 낱말 표가 아니라 적 이름과 그림 설계 글(retroMonsterPlan)을 읽는다.
 * 왜(2026-11-16 확인 빌드 r6a P6 · 오너 «에셋을 자유롭게»): «녹슨 갑옷과 방패를 든 해골 병사» 의 그림(해골 기사 — 설계 글 «녹슨 갑옷·방패·장검의 해골»)이
 * 옛 세트에 있는데 현행 세트에 없다고 «창백한 유령» 이 대신 섰다. 한 화풍은 구성기가 스스로 고를 때의 기본값이다 — 모델이 짚은 그림은 그대로 쓴다.
 */
export function namedFoeArt(project: Project, text: string): string | undefined {
  const said = text.normalize("NFC");
  const design = new Map(RETRO_MONSTER_PLAN.map((plan) => [`generated-enemy-${plan.slug}`, plan.design]));
  const scored = project.database.enemies.flatMap((enemy) => {
    // 대역 그림으로 선 기본 적은 원래 그림의 설계 글로 이름을 맞춘다(«해골 병사» 는 대역 유령이 아니라 해골 적을 가리킨다).
    const art = standInOriginalArt(enemy as { id: string; monsterResourceId?: string }) ?? (enemy as { monsterResourceId?: string }).monsterResourceId;
    if (!art || enemy.id.startsWith("enemy_v2_") || enemy.id.startsWith("enemy_path_") || enemy.id.startsWith("enemy_fit_") || !(isCurrentMonsterArt(art) || isGeneratedMonsterSprite(art))) return [];
    const words = new Set(`${enemy.name ?? ""} ${design.get(art) ?? ""}`.split(/[\s·,()]+/u).filter((w) => w.length >= 2 && said.includes(w)));
    return words.size >= 2 ? [{ id: enemy.id, art, hits: words.size }] : [];
  }).sort((a, b) => b.hits - a.hits);
  const [best, next] = scored;
  return best && (!next || next.hits < best.hits || next.art === best.art) ? best.id : undefined;
}

/** 세계 타일셋별 고유 보스 5×4 시트 우선 목록(잡몹 스프라이트를 185% 확대 중복하는 현상 방지 — JRPG R4). */
const WORLD_BOSS_SHEETS: Readonly<Record<string, readonly string[]>> = {
  steampunk_city: ["generated-enemy-chronos-colossus", "generated-enemy-steam-golem", "generated-enemy-bronze-golem", "generated-enemy-security-bot", "generated-enemy-golem-crystal"],
  pirate_isles: ["generated-enemy-ghost-captain", "generated-enemy-kraken", "generated-enemy-fallen-commander", "generated-enemy-eel-electric"],
  snow_north: ["generated-enemy-winter-archon", "generated-enemy-lich-sovereign", "generated-enemy-yeti-frost", "generated-enemy-golem-crystal"],
  joseon_baram: ["generated-enemy-gumiho", "generated-enemy-dokkaebi-club", "generated-enemy-jiangshi", "generated-enemy-baram-bear"],
  murim_wuxia: ["generated-enemy-fallen-commander", "generated-enemy-dokkaebi-club", "generated-enemy-gumiho", "generated-enemy-jiangshi"],
  cyberpunk_city: ["generated-enemy-omega-mech", "generated-enemy-security-bot", "generated-enemy-steam-golem", "generated-enemy-archdemon"],
  sf_station: ["generated-enemy-omega-mech", "generated-enemy-security-bot", "generated-enemy-steam-golem", "generated-enemy-golem-iron", "generated-enemy-archdemon"],
  desert_east: ["generated-enemy-sun-pharaoh", "generated-enemy-mummy-priest", "generated-enemy-anubis-guard", "generated-enemy-lich-sovereign", "generated-enemy-gargoyle-sentinel", "generated-enemy-golem-stone"],
  wasteland_ruins: ["generated-enemy-ruin-behemoth", "generated-enemy-steam-golem", "generated-enemy-golem-iron", "generated-enemy-troll-cave"],
  wasteland: ["generated-enemy-ruin-behemoth", "generated-enemy-steam-golem", "generated-enemy-golem-iron", "generated-enemy-troll-cave"],
  gothic_manor: ["generated-enemy-lich-sovereign", "generated-enemy-archdemon", "generated-enemy-gargoyle-sentinel", "generated-enemy-fallen-commander"],
  wizarding_world: ["generated-enemy-elder-chimera", "generated-enemy-lich-sovereign", "generated-enemy-archdemon", "generated-enemy-gargoyle-sentinel", "generated-enemy-dragon-blue"],
};

const DEFAULT_BOSS_SHEETS: readonly string[] = [
  "generated-enemy-sun-pharaoh",
  "generated-enemy-ruin-behemoth",
  "generated-enemy-elder-chimera",
  "generated-enemy-chronos-colossus",
  "generated-enemy-omega-mech",
  "generated-enemy-winter-archon",
  "generated-enemy-ghost-captain",
  "generated-enemy-golem-crystal",
  "generated-enemy-fallen-commander",
  "generated-enemy-lich-sovereign",
  "generated-enemy-dragon-blue",
  "generated-enemy-archdemon",
  "generated-enemy-steam-golem",
  "generated-enemy-kraken",
];

const BOSS_NAME_RE = /(?:boss|final|chronos|kraken|lord|king|emperor|sovereign|guardian|omega|pharaoh|behemoth|chimera|보스|최종|군주|수호자|거신|거수|마왕|여왕|대장|선장|크라켄|구미호|오메가|파라오|키메라)/iu;
const HUMANOID_BOSS_RE = /(?:bandit|raider|pirate|captain|commander|knight|assassin|chief|general|mage|witch|soldier|guard|samurai|ronin|lord|noble|magistrate|도적|두령|산적|기사|장군|사령관|대장|선장|관원|자객|검사|무사|마법사|주술사|병사|현감|군관|부하|수장)/iu;
const HUMANOID_BOSS_SHEETS: readonly string[] = [
  "generated-enemy-fallen-commander",
  "generated-enemy-ghost-captain",
  "generated-enemy-winter-archon",
  "generated-enemy-sun-pharaoh",
  "generated-enemy-lich-sovereign",
  "generated-enemy-mummy-priest",
  "generated-enemy-anubis-guard",
];
const BEAST_MONSTER_ART_RE = /(?:gumiho|wolf|fox|bear|boar|snake|dragon|kraken|golem|spider|slime|bat|crab|beetle|mantis|chimera|behemoth|yeti|troll|hound|basilisk|scarab|eel|jelly|moth|bird|rat|worm)/i;

/**
 * 게임 안에서 보스 적이 잡몹(순찰/필드 적)과 같은 전투 스프라이트를 중복 사용(예: 스팀펑크 보스가 clockwork-soldier 를 185% 확대 재사용)하면
 * 해당 세계의 미사용 고유 보스 5×4 시트(steam-golem·kraken·gumiho·lich-sovereign·security-bot 등)로 교체한다.
 */
export function dedupeBossSpritesIn(project: Project): string[] {
  const bossEnemyIds = new Set<string>();
  const mobEnemyIds = new Set<string>();
  const enemyMapTileset = new Map<string, string>();
  const troopsById = new Map(project.database.troops.map((t) => [t.id, t]));

  const addTroopEnemies = (troopId: string, isBossFight: boolean, tilesetId: string): void => {
    const troop = troopsById.get(troopId);
    if (!troop) return;
    const ids = [...new Set([...(troop.members ?? []).map((m) => m.enemyId), ...(troop.enemyIds ?? [])])];
    for (const enemyId of ids) {
      if (!enemyMapTileset.has(enemyId)) enemyMapTileset.set(enemyId, tilesetId);
      const enemy = enemyOf(project, enemyId);
      const looksBoss = isBossFight
        || enemy?.role === "boss"
        || isBossId(enemyId)
        || isBossId(troopId)
        || (ids.length === 1 && BOSS_NAME_RE.test(`${enemy?.id ?? ""} ${enemy?.name ?? ""} ${troop.name ?? ""}`));
      if (looksBoss) bossEnemyIds.add(enemyId);
      else mobEnemyIds.add(enemyId);
    }
  };

  for (const map of Object.values(project.maps)) {
    const ts = map.tilesetId ?? "";
    for (const enc of map.encounterTable ?? []) if (enc.troopId) addTroopEnemies(enc.troopId, false, ts);
    for (const sp of map.fieldSpawns ?? []) if (sp.troopId) addTroopEnemies(sp.troopId, false, ts);
    for (const ev of map.events ?? []) {
      walk(ev.pages ?? [], (c) => {
        if ((c.kind === "battleProcessing" || c.kind === "battle") && typeof c.troopId === "string") {
          const isBossFight = c.canEscape === false || isBossId(ev.id) || isBossId(c.troopId);
          addTroopEnemies(c.troopId, isBossFight, ts);
        }
      });
    }
  }
  for (const enemy of project.database.enemies) {
    if (enemy.role === "boss") bossEnemyIds.add(enemy.id);
  }
  // 보스로도 지정된 적은 잡몹 집합에서 제외
  for (const id of bossEnemyIds) mobEnemyIds.delete(id);
  if (bossEnemyIds.size === 0) return [];

  const mobArts = new Set<string>();
  for (const id of mobEnemyIds) {
    const a = artOf(project, id);
    if (a) mobArts.add(a);
  }

  const usedBossArts = new Set<string>();
  const notes: string[] = [];
  for (const bossId of bossEnemyIds) {
    const enemy = enemyOf(project, bossId) as (ReturnType<typeof enemyOf> & { monsterResourceId?: string; scale?: number }) | undefined;
    if (!enemy) continue;
    const curArt = enemy.monsterResourceId ?? "";
    // 업로드된 커스텀 그림은 건드리지 않는다.
    if (curArt && project.assets?.uploaded?.[curArt]) {
      usedBossArts.add(curArt);
      continue;
    }
    const duplicatedMob = Boolean(curArt && mobArts.has(curArt));
    const duplicatedBoss = Boolean(curArt && usedBossArts.has(curArt));
    if (!duplicatedMob && !duplicatedBoss) {
      if (curArt) usedBossArts.add(curArt);
      continue;
    }
    const ts = enemyMapTileset.get(bossId) ?? project.maps[project.startMapId]?.tilesetId ?? "";
    const curTail = stripPrefix(curArt, "generated-enemy-").replaceAll("-", "_");
    const kinSheets = (BOSS_KIN[curTail] ?? []).map((t) => `generated-enemy-${t.replaceAll("_", "-")}`);
    // 인간형 보스(도적 두령·지휘관·자객 등)를 구미호·크라켄·드래곤 같은 짐승/괴물 시트로 바꿔치기하면
    // 필드 걷기 칩(사람)과 전투 스프라이트(요괴)가 완전히 불일치한다 — 인간형 보스는 인간형 시트 또는 색조 변형만 허용한다.
    const looksHumanoid = HUMANOID_BOSS_RE.test(`${enemy.id ?? ""} ${enemy.name ?? ""}`) || (Boolean(curArt) && !BEAST_MONSTER_ART_RE.test(curArt));
    const rawCandidates = [
      ...(WORLD_BOSS_SHEETS[ts] ?? []),
      ...kinSheets,
      ...DEFAULT_BOSS_SHEETS,
    ];
    const candidates = looksHumanoid
      ? [...HUMANOID_BOSS_SHEETS, ...rawCandidates.filter((art) => !BEAST_MONSTER_ART_RE.test(art))]
      : rawCandidates;
    const replacement = candidates.find((art) => isCurrentMonsterArt(art) && !mobArts.has(art) && !usedBossArts.has(art));
    if (!replacement) {
      if (looksHumanoid && curArt && (enemy as { graphicHue?: number }).graphicHue === 0) {
        (enemy as { graphicHue?: number }).graphicHue = 28;
      }
      if (curArt) usedBossArts.add(curArt);
      continue;
    }
    enemy.monsterResourceId = replacement;
    // 잡몹 시트를 보스처럼 보이게 억지로 키운 배율(예: 185%)은 고유 대형 보스 5×4 시트에 맞게 원복한다.
    if (typeof enemy.scale === "number" && enemy.scale > 1.45) {
      delete enemy.scale;
    }
    usedBossArts.add(replacement);
    notes.push(`보스 '${enemy.name}' 스프라이트 중복 해소: ${curArt} → ${replacement}`);
  }
  return notes;
}
