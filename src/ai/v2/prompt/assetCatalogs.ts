// 모든 에셋 카탈로그 동적 주입기 — NPC 캐릭세트(place/people.ts)와 같은 철학으로,
// 요청 주제가 실제로 그 에셋을 다룰 때만 시트/카테고리 묶음 표를 그대로 보여 주어 모델이 휴리스틱 추측 없이 정확한 ID 를 직접 고르게 한다.
// 관련 없는 턴에는 0 토큰이다.
import type { Project } from "@/project/types";
import type { RequestIntent } from "../request/intent";
import type { GameTopic } from "../request/topics";
import { FALLEN_TIERS } from "../request/toolGroups";
import { CC0_ICON_ASSETS } from "@/assets/cc0IconAssets";
import { listMonsterResources } from "@/assets/monsterResourceCatalog";
import { GENERATED_EFFECT_SHEETS, generatedEffectDatabaseAnimationId } from "@/assets/generatedEffectSheets";
import { BATTLE_SCENERY_CATALOG, BATTLE_SCENERY_STILLS } from "@/assets/battleSceneryCatalog";
import { FIELD_BATTLE_BACKGROUND_ID } from "@/project/databaseEnemyTroopRecordModel";
import { listOpeningStillMoods } from "@/assets/openingStillMoods";
import { listAudioResources } from "@/assets/audioResourceCatalog";
import { usesMonsterSfxSet } from "@/assets/monsterSfxAssets";
import { listDatabaseResourceOptions } from "@/editor/resourceOptions";
import { peopleCharsetCatalog } from "../place/people";
import interactivePropsJson from "@/assets/interactivePropsCatalog.json" with { type: "json" };

// ───────────────────────── 축약 ID 복원기 ─────────────────────────
export { expandIconShorthand, expandMonsterShorthand, expandAudioShorthand } from "@/assets/assetShorthand";

// ───────────────────────── 1. 무기·아이템·장비·스킬·상태 아이콘 (1,057종 + 업로드) ─────────────────────────

let cachedStaticIconLines: readonly string[] | undefined;

function staticIconCatalogLines(): readonly string[] {
  if (cachedStaticIconLines) return cachedStaticIconLines;
  const jetrel: string[] = [];
  const oprnStems = new Map<string, { cat: string; stem: string; nums: number[]; sampleName: string }>();
  const oprnSingles: { cat: string; tail: string; name: string }[] = [];

  for (const x of CC0_ICON_ASSETS) {
    if (x.id.startsWith("cc0-jetrel-")) {
      jetrel.push(x.id.slice("cc0-jetrel-".length));
      continue;
    }
    if (x.id.startsWith("oprn-item-")) {
      const rest = x.id.slice("oprn-item-".length);
      const m = /^([a-z]+)-(.+)-(\d+)$/u.exec(rest);
      if (m) {
        const key = `${m[1]}-${m[2]}`;
        let rec = oprnStems.get(key);
        if (!rec) { rec = { cat: m[1]!, stem: m[2]!, nums: [], sampleName: x.name }; oprnStems.set(key, rec); }
        rec.nums.push(Number(m[3]));
      } else {
        const dash = rest.indexOf("-");
        oprnSingles.push({ cat: dash > 0 ? rest.slice(0, dash) : "etc", tail: dash > 0 ? rest.slice(dash + 1) : rest, name: x.name });
      }
    }
  }

  const lines: string[] = [];
  if (jetrel.length) lines.push(`jetrel[${jetrel.join(",")}]`);
  const byCat = new Map<string, string[]>();
  for (const r of oprnStems.values()) {
    r.nums.sort((a, b) => a - b);
    const rng = r.nums.length > 1 ? `-${r.nums[0]}..${r.nums[r.nums.length - 1]}` : `-${r.nums[0]}`;
    let arr = byCat.get(r.cat);
    if (!arr) { arr = []; byCat.set(r.cat, arr); }
    arr.push(`${r.stem}${rng}:${r.sampleName}`);
  }
  for (const s of oprnSingles) {
    let arr = byCat.get(s.cat);
    if (!arr) { arr = []; byCat.set(s.cat, arr); }
    arr.push(`${s.tail}:${s.name}`);
  }
  for (const [cat, items] of byCat) lines.push(`oprn:${cat}[${items.join(",")}]`);
  cachedStaticIconLines = lines;
  return lines;
}

export function iconCatalogCard(project: Project): string {
  const uploaded: string[] = [];
  for (const [id, asset] of Object.entries(project.assets?.uploaded ?? {})) {
    if (asset?.kind !== "icon") continue;
    uploaded.push(`${id}:${(asset.name ?? id).trim()}`);
  }
  const lines: string[] = [
    `[Available item/weapon/equipment/skill/state icons (${CC0_ICON_ASSETS.length + uploaded.length}) — pass iconResourceId directly in upsert_item/upsert_equipment/upsert_skill/upsert_state: "cc0-jetrel-<slug>" for jetrel[...], "oprn-item-<cat>-<stem>-<n>" for oprn:<cat>[...] (e.g. mugwort-1..8 = -1 through -8), or exact uploaded id. If none fits, omit iconResourceId and call generate_item_icon.]`,
  ];
  if (uploaded.length) lines.push(`uploaded[${uploaded.join(",")}]`);
  lines.push(...staticIconCatalogLines());
  return lines.join("\n");
}

// ───────────────────────── 2. 적·몬스터 배틀러 (JRPG 90종 / 몬스터수집 210종 + 업로드) ─────────────────────────

export function monsterCatalogCard(project: Project, currentMapId?: string): string {
  const map = project.maps[currentMapId ?? project.startMapId];
  const tsLower = (map?.tilesetId ?? "").toLowerCase();
  const monsterCollect = project.system?.battleParty === "monsters"
    || project.system?.monsterBattleParty === true
    || tsLower.startsWith("monster_")
    || tsLower.startsWith("emerald_monster_");
  const all = listMonsterResources(project).filter((m) => monsterCollect || !m.resourceId.startsWith("harness-monster-"));
  if (!all.length) return "";

  const uploaded: string[] = [];
  const byPrefix = new Map<string, string[]>();
  for (const m of all) {
    if (m.origin === "uploaded" || m.origin === "profile") {
      uploaded.push(`${m.resourceId}:${m.name}`);
      continue;
    }
    const prefix = m.resourceId.startsWith("generated-enemy-")
      ? "generated-enemy"
      : m.resourceId.startsWith("scarloxy-monster-")
        ? "scarloxy-monster"
        : m.resourceId.startsWith("harness-monster-")
          ? "harness-monster"
          : "other";
    const tail = prefix === "other" ? m.resourceId : m.resourceId.slice(prefix.length + 1);
    let arr = byPrefix.get(prefix);
    if (!arr) { arr = []; byPrefix.set(prefix, arr); }
    arr.push(`${tail}:${m.name}`);
  }

  const lines: string[] = [
    `[Available enemy/monster sprites (${all.length}) — pass exact monsterResourceId in upsert_enemy (or boss.enemy in add_boss_encounter): "<prefix>-<slug>", e.g. "generated-enemy-skeleton-knight" or exact uploaded id.]`,
  ];
  if (uploaded.length) lines.push(`uploaded[${uploaded.join(",")}]`);
  for (const [prefix, items] of byPrefix) lines.push(`${prefix}[${items.join(",")}]`);
  return lines.join("\n");
}

// ───────────────────────── 3. 전투 이펙트·애니메이션 (34종 + 커스텀 DB) ─────────────────────────

export function battleEffectCatalogCard(project: Project): string {
  const seen = new Set<string>();
  const builtins: string[] = [];
  for (const fx of GENERATED_EFFECT_SHEETS) {
    const id = generatedEffectDatabaseAnimationId(fx.slug);
    seen.add(id);
    builtins.push(`${id}:${fx.name}`);
  }
  const custom: string[] = [];
  for (const anim of project.database?.battleAnimations ?? []) {
    if (!anim?.id || seen.has(anim.id)) continue;
    custom.push(`${anim.id}:${anim.name ?? anim.id}`);
  }
  const lines: string[] = [
    `[Available battle animations (${builtins.length + custom.length}) — pass exact animationId in upsert_skill / upsert_item / upsert_state.]`,
    `fx[${builtins.join(",")}]`,
  ];
  if (custom.length) lines.push(`custom[${custom.join(",")}]`);
  return lines.join("\n");
}

// ───────────────────────── 4. 전투 배경 (17종 + 업로드) ─────────────────────────

export function battleBackdropCatalogCard(project: Project): string {
  const biomes = BATTLE_SCENERY_CATALOG.map((b) => b.resourceId);
  const stills = BATTLE_SCENERY_STILLS.map((s) => `${s.resourceId}:${s.ko}`);
  const uploaded: string[] = [];
  for (const [id, asset] of Object.entries(project.assets?.uploaded ?? {})) {
    if (asset?.kind !== "backdrop" && asset?.kind !== "picture") continue;
    uploaded.push(`${id}:${(asset.name ?? id).trim()}`);
  }
  const lines: string[] = [
    `[Available battle backdrops — pass previewBackgroundResourceId in upsert_troop or battleBackground in set_map_properties. Use ${FIELD_BATTLE_BACKGROUND_ID} to draw over the map itself.]`,
    `biomes[${biomes.join(",")},${FIELD_BATTLE_BACKGROUND_ID}:맵 위 전투]`,
  ];
  if (stills.length) lines.push(`places[${stills.join(",")}]`);
  if (uploaded.length) lines.push(`uploaded[${uploaded.join(",")}]`);
  return lines.join("\n");
}

// ───────────────────────── 5. 오프닝·타이틀·엔딩 스틸 배경 (적합 스틸 + 업로드) ─────────────────────────

export function openingBackdropCatalogCard(project: Project): string {
  const stills = listOpeningStillMoods().filter((s) => s.suitableForOpening !== false);
  const uploaded: string[] = [];
  for (const [id, asset] of Object.entries(project.assets?.uploaded ?? {})) {
    if (asset?.kind !== "backdrop" && asset?.kind !== "picture") continue;
    uploaded.push(`${id}:${(asset.name ?? id).trim()}`);
  }
  if (!stills.length && !uploaded.length) return "";
  const lines: string[] = [
    `[Available title/opening/ending backdrops (${stills.length + uploaded.length}) — pass exact resourceId in set_title_screen / define_ending / set_game_over / place_opening_background.]`,
  ];
  if (uploaded.length) lines.push(`uploaded[${uploaded.join(",")}]`);
  if (stills.length) {
    lines.push(`stills[${stills.map((s) => `${s.id}:${s.name}${s.mood?.length ? `(${s.mood[0]})` : ""}`).join(",")}]`);
  }
  return lines.join("\n");
}

// ───────────────────────── 6. 상호작용 오브젝트 프롭 (시대별 / 전체 156종) ─────────────────────────

type InteractivePropEntry = { readonly id: string; readonly name?: string; readonly era?: string };

const TILESET_ERA: Readonly<Record<string, string>> = {
  jp_city: "modern",
  modern_city: "modern",
  hunter_gate: "modern",
  occult_zombie: "modern",
  joseon_baram: "joseon",
  murim_wuxia: "murim",
  steampunk_city: "steampunk",
  sf_station: "scifi",
  cyberpunk_city: "scifi",
  beodeul_dungeon: "dungeon",
  beodeul_city: "fantasy",
  wizarding_world: "fantasy",
  gothic_manor: "fantasy",
  snow_north: "fantasy",
  desert_east: "fantasy",
  pirate_isles: "fantasy",
  sky_island: "fantasy",
  farm_valley: "fantasy",
  wild_frontier: "fantasy",
};

function mapEraOf(project: Project, currentMapId?: string): string | undefined {
  const ts = project.maps[currentMapId ?? project.startMapId]?.tilesetId ?? "";
  return TILESET_ERA[ts];
}

export function interactivePropCatalogCard(project: Project, currentMapId?: string): string {
  const all = ((interactivePropsJson as { props?: readonly InteractivePropEntry[] }).props ?? []);
  if (!all.length) return "";
  const era = mapEraOf(project, currentMapId);
  const filtered = era
    ? all.filter((p) => p.era === era || p.era === "universal" || p.era === "common" || (era === "fantasy" && p.era === "dungeon") || (era === "dungeon" && p.era === "fantasy"))
    : all;
  const list = filtered.length >= 8 ? filtered : all;
  const byEra = new Map<string, string[]>();
  for (const p of list) {
    const k = p.era ?? "common";
    let arr = byEra.get(k);
    if (!arr) { arr = []; byEra.set(k, arr); }
    arr.push(`${p.id}:${p.name ?? p.id}`);
  }
  const lines: string[] = [
    `[Available interactive props (${list.length}${era ? `, era:${era}` : ""}) — pass exact propId in place_interactive_props{mapId, props:[{propId, x, y, ...}]}]`,
  ];
  for (const [k, items] of byEra) lines.push(`${k}[${items.join(",")}]`);
  return lines.join("\n");
}

// ───────────────────────── 7. BGM & 효과음 SE 카탈로그 (음악/효과음 턴 전용) ─────────────────────────

export function bgmCatalogCard(project: Project): string {
  const tracks = listAudioResources("music", project);
  if (!tracks.length) return "";
  const uploaded: string[] = [];
  const rtpByCat = new Map<string, string[]>();
  const other: string[] = [];
  for (const t of tracks) {
    if (project.assets?.uploaded?.[t.id]) {
      uploaded.push(`${t.id}:${t.name.split(" — ")[0]}`);
      continue;
    }
    if (t.id.startsWith("cc0-bgm-rtp-")) {
      const rest = t.id.slice("cc0-bgm-rtp-".length);
      const cat = rest.split("-")[0] ?? "etc";
      let arr = rtpByCat.get(cat);
      if (!arr) { arr = []; rtpByCat.set(cat, arr); }
      arr.push(`${rest}:${t.name.split(" — ")[0]}`);
      continue;
    }
    other.push(`${t.id}:${t.name.split(" — ")[0]}`);
  }
  const lines: string[] = [
    `[Available BGM tracks in project/catalog (${tracks.length}) — pass exact resourceId in set_game_audio ("cc0-bgm-rtp-<code>" for rtp:*[...], or exact id for uploaded/other). Use store_find_music if you need a genre track not listed here.]`,
  ];
  if (uploaded.length) lines.push(`uploaded[${uploaded.join(",")}]`);
  if (other.length) lines.push(`other[${other.join(",")}]`);
  for (const [cat, items] of rtpByCat) lines.push(`rtp:${cat}[${items.join(",")}]`);
  return lines.join("\n");
}

const SE_CANONICAL_PICKS =
  "canonical-picks[doorOpen=cc0-se-osx-door-open,doorClose=cc0-se-osx-door-close-01,knock=easyrpg-sound-knock,lock=cc0-se-ors-lock-01,key=cc0-se-osx-key-open-01,chest=cc0-se-osx-wooded-box-open,switch=cc0-se-osx-switch-01,bell=cc0-se-osx-bell-01,gong=cc0-se-osx-gong-01,chime=easyrpg-sound-chime1,solvedJingle=cc0-sound-puzzle-secret-solved,itemGet=easyrpg-sound-item1,coin=cc0-se-orp-inventory-coin,potion=cc0-se-orp-inventory-bottle,bookPage=cc0-se-ors-book-01,paper=cc0-se-osx-paper-01,glass=cc0-se-osx-glass-01,chain=cc0-se-ors-chain-01,swordSlash=cc0-se-ors-blade-01,weaponSwing=cc0-se-orp-battle-swing,unsheathe=cc0-se-orp-battle-sword-unsheathe,hit=cc0-se-osx-hit-01,metalClang=cc0-se-ors-metal-01,bowOrShot=cc0-se-osx-shot-01,magic=cc0-se-orp-battle-magic1,heal=easyrpg-sound-recovery5,fire=cc0-se-ors-spell-fire-01,explosion=cc0-se-osx-explosion,thunderFlash=easyrpg-sound-flash1,ice=easyrpg-sound-ice1,wind=easyrpg-sound-wind8,waterSplash=cc0-se-osx-splash-01,wave=easyrpg-sound-wave1,earthQuake=easyrpg-sound-earth2,collapse=easyrpg-sound-collapse1,stonePush=cc0-sound-puzzle-stone-push,stepMove=easyrpg-sound-move,teleport=easyrpg-sound-teleport2,clock=easyrpg-sound-clock,confirm=easyrpg-sound-decision1,cancel=easyrpg-sound-cancel1,buzzer=easyrpg-sound-buzzer1]";

export function seQuickPickCard(project: Project): string {
  const uploaded: string[] = [];
  for (const [id, asset] of Object.entries(project.assets?.uploaded ?? {})) {
    if (asset?.kind === "sound") uploaded.push(`${id}:${(asset.name ?? id).split(" — ")[0]}`);
  }
  return [
    "[Sound effect (SE) selection guide — match the exact physical action/material; NEVER pick monster vocal grunts (cc0-se-orp-npc-*) or spell sounds (cc0-se-ors-spell-*) for doors, footsteps, items, or UI]",
    SE_CANONICAL_PICKS,
    ...(uploaded.length ? [`uploaded[${uploaded.slice(0, 24).join(",")}]`] : []),
  ].join("\n");
}

export function seCatalogCard(project: Project): string {
  const sounds = listAudioResources("sound", project);
  if (!sounds.length) return "";
  const monsterMode = usesMonsterSfxSet(project);
  const uploaded: string[] = [];
  const seByCat = new Map<string, string[]>();
  const monsterVocals: string[] = [];
  const seenVocalStem = new Set<string>();
  const easyrpg: string[] = [];
  const other: string[] = [];
  for (const s of sounds) {
    if (project.assets?.uploaded?.[s.id]) {
      uploaded.push(`${s.id}:${s.name.split(" — ")[0]}`);
      continue;
    }
    if (s.id === "cc0-se-orp-misc-burp") continue;
    if (s.id.startsWith("cc0-sound-mk-op-") || s.id.startsWith("cc0-sound-fs-op-")) continue;
    if (s.id.startsWith("cc0-sound-monster-") && !monsterMode) continue;
    if (s.id.startsWith("cc0-se-")) {
      const rest = s.id.slice("cc0-se-".length);
      const cat = s.tags[s.tags.length - 2] ?? rest.split("-")[0] ?? "etc";
      const label = s.name.split(" — ")[0] ?? rest;
      if (cat === "몬스터 · 음성" || s.id.startsWith("cc0-se-orp-npc-")) {
        const stem = label.replace(/\s+\d+$/u, "");
        if (!seenVocalStem.has(stem)) {
          seenVocalStem.add(stem);
          monsterVocals.push(`${rest}:${label}`);
        }
        continue;
      }
      let arr = seByCat.get(cat);
      if (!arr) { arr = []; seByCat.set(cat, arr); }
      arr.push(`${rest}:${label}`);
      continue;
    }
    if (s.id.startsWith("easyrpg-sound-")) {
      easyrpg.push(`${s.id.slice("easyrpg-sound-".length)}:${s.name.split(" · ")[0]}`);
      continue;
    }
    other.push(`${s.id}:${s.name.split(" — ")[0]}`);
  }
  const lines: string[] = [
    "[Available sound effects — pass exact resourceId in set_game_audio / playAudio (\"cc0-se-<slug>\" for se:*[...], \"easyrpg-sound-<slug>\" for easyrpg[...], or exact id for uploaded/other). Match physical action & material; NEVER use monster-vocals for non-creature events. Use store_find_sound if a needed sound is missing.]",
    SE_CANONICAL_PICKS,
  ];
  if (uploaded.length) lines.push(`uploaded[${uploaded.join(",")}]`);
  for (const [cat, items] of seByCat) lines.push(`se:${cat}[${items.join(",")}]`);
  if (easyrpg.length) lines.push(`easyrpg[${easyrpg.join(",")}]`);
  if (other.length) lines.push(`other[${other.join(",")}]`);
  if (monsterVocals.length) lines.push(`se:몬스터 · 음성(creature/monster voice ONLY)[${monsterVocals.join(",")}]`);
  return lines.join("\n");
}

// ───────────────────────── 8. 아군 측면 전투 시트 (140종 + 스토어/업로드) & 윈도스킨 ─────────────────────────

export function allyBattlerCatalogCard(project: Project): string {
  const opts = listDatabaseResourceOptions("battleCharset", project);
  if (!opts.length) return "";
  const uploaded: string[] = [];
  const dedicated: string[] = [];
  const bySheet = new Map<string, string[]>();
  for (const o of opts) {
    if (project.assets?.uploaded?.[o.id]) {
      uploaded.push(`${o.id}:${o.name}`);
      continue;
    }
    const m = /^(charset-battler-[a-z0-9_]+)-(\d+)$/u.exec(o.id);
    if (m) {
      let arr = bySheet.get(m[1]!);
      if (!arr) { arr = []; bySheet.set(m[1]!, arr); }
      const shortName = o.name.startsWith("걷기 칩 전투 · ") ? o.name.slice("걷기 칩 전투 · ".length) : o.name;
      arr.push(`${m[2]}:${shortName}`);
      continue;
    }
    const cleanName = o.name.startsWith("걷기 칩 전투 · ")
      ? o.name.slice("걷기 칩 전투 · ".length)
      : o.name.startsWith("손 도트 전투 · ")
        ? o.name.slice("손 도트 전투 · ".length)
        : o.name;
    dedicated.push(`${o.id}:${cleanName}`);
  }
  const lines: string[] = [
    `[Available ally side-view battle sheets (${opts.length}) — pass exact battleCharacterResourceId in upsert_actor (e.g. "charset-battler-actor1-2" or exact dedicated/uploaded id; pass "" to use the actor's walking chip instead).]`,
  ];
  if (uploaded.length) lines.push(`uploaded[${uploaded.join(",")}]`);
  if (dedicated.length) lines.push(`dedicated[${dedicated.join(",")}]`);
  for (const [sheet, slots] of bySheet) lines.push(`${sheet}[${slots.join(",")}]`);
  return lines.join("\n");
}

export function windowskinCatalogCard(project: Project): string {
  const uploaded: string[] = [];
  for (const [id, asset] of Object.entries(project.assets?.uploaded ?? {})) {
    if (asset?.kind !== "system" && asset?.kind !== "system2") continue;
    uploaded.push(`${id}:${(asset.name ?? id).trim()}`);
  }
  if (!uploaded.length) return "";
  return `[Available project windowskins (${uploaded.length}) — pass exact id in set_project_settings]\nwindowskins[${uploaded.join(",")}]`;
}

// ───────────────────────── 주제별 자동 선택 디스패처 ─────────────────────────

const ICON_TOPICS: ReadonlySet<GameTopic> = new Set(["items", "equipment", "status", "craft", "chest", "gates", "sellPrice"]);
const MONSTER_TOPICS: ReadonlySet<GameTopic> = new Set(["battle", "boss", "enemy", "fieldEnemy", "actionCombat", "monsters", "starter"]);
const EFFECT_TOPICS: ReadonlySet<GameTopic> = new Set(["battle", "boss", "enemy", "status", "items", "equipment"]);
const BATTLE_BACKDROP_TOPICS: ReadonlySet<GameTopic> = new Set(["battle", "boss", "enemy", "maps"]);
const OPENING_BACKDROP_TOPICS: ReadonlySet<GameTopic> = new Set(["opening", "ending", "gameOver"]);
const PROP_TOPICS: ReadonlySet<GameTopic> = new Set(["search", "examine", "chest", "storage", "door", "lockDoor"]);
const HERO_TOPICS: ReadonlySet<GameTopic> = new Set(["hero"]);
const WINDOWSKIN_TOPICS: ReadonlySet<GameTopic> = new Set(["opening", "readingAids", "gauge"]);
const SE_GUIDE_TOPICS: ReadonlySet<GameTopic> = new Set(["staging", "opening", "door", "lockDoor", "chest", "search", "examine", "flashback", "vanish", "battle", "boss"]);

/**
 * 이번 턴의 선언/의도(wholeGame · topics · audio)에 해당하는 에셋 카탈로그 카드만 돌려준다.
 * 관련 없는 턴에는 빈 배열(0 토큰)을 돌려준다.
 */
export function assetCatalogCardsFor(project: Project, intent: RequestIntent, currentMapId?: string): string[] {
  const out: string[] = [];
  const hasTopic = (set: ReadonlySet<GameTopic>) => intent.topics.some((t) => set.has(t));
  const hasKit = (kit: string) => intent.tools.fallen.some((i) => FALLEN_TIERS[i]?.kit === kit);
  const wantsWindowskin = intent.wholeGame
    || hasTopic(WINDOWSKIN_TOPICS)
    || hasKit("hud_menu")
    || hasKit("speech_bubbles");

  if (!intent.audio.only) {
    if (intent.wholeGame || hasTopic(ICON_TOPICS)) out.push(iconCatalogCard(project));
    if (intent.wholeGame || hasTopic(MONSTER_TOPICS)) out.push(monsterCatalogCard(project, currentMapId));
    if (intent.wholeGame || hasTopic(EFFECT_TOPICS)) out.push(battleEffectCatalogCard(project));
    if (intent.wholeGame || hasTopic(BATTLE_BACKDROP_TOPICS)) out.push(battleBackdropCatalogCard(project));
    if (intent.wholeGame || hasTopic(OPENING_BACKDROP_TOPICS)) out.push(openingBackdropCatalogCard(project));
    if (intent.wholeGame || hasTopic(HERO_TOPICS)) {
      out.push(allyBattlerCatalogCard(project));
      // hero 단독 턴(jobs.people=false)에서도 주인공·동료 걷기 칩을 바로 고를 수 있게 캐릭세트 목록을 함께 싣는다.
      if (!intent.wholeGame && !intent.job.people) out.push(peopleCharsetCatalog(project, currentMapId));
    }
    if (hasTopic(PROP_TOPICS)) out.push(interactivePropCatalogCard(project, currentMapId));
    if (wantsWindowskin) out.push(windowskinCatalogCard(project));
  }
  if (intent.audio.music) out.push(bgmCatalogCard(project));
  if (intent.audio.sound) out.push(seCatalogCard(project));
  else if (!intent.audio.only && (intent.wholeGame || hasTopic(SE_GUIDE_TOPICS) || hasKit("horror") || hasKit("opening"))) {
    out.push(seQuickPickCard(project));
  }
  return out.filter(Boolean);
}
