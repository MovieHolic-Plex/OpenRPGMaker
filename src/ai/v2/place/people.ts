// 조수 v2 — 사람(NPC) 빌더.
//
// 모델은 «누가·어디쯤·무슨 말»만 쓴다(PersonSpec). 칸 번호는 이 파일이 정한다:
//  - 자리 낱말(입구·광장·문 앞·…)을 실제로 걸어 닿는 칸으로 옮기고,
//  - 막힌 칸·문(이동) 칸·외길을 막는 칸은 후보에서 뺀 뒤,
//  - 놓은 칸을 막힌 칸으로 두고 길찾기를 다시 돌려 «전에 닿던 칸에 아직 다 닿는지» 확인한다.
// 놓기는 v1 place_npc, 그림은 graphic.query, 대사는 페이지(첫 만남 / 두 번째부터).
import type { Dir, GameEvent, GameMap, Project } from "@/project/types";
import { applyCharsetLabelOverrides, CHARSET_SEMANTICS, type CharsetSemanticEntry } from "@/assets/charsetSemantics";
import { findNpcGraphicMatches } from "@/assets/charsetQuery";
import { GIANT_BOSS_CHARSET_SEMANTICS, matchGiantBossCharset } from "@/assets/giantBossCharsets";
import { charsetFamilyOf } from "@/project/charsetFamily";
import { sharedCharacterSemantics } from "@/project/sharedCharacters";
import { appearancePrimaryPortrait, findAppearanceForCharset } from "@/project/characterAppearances";
import { parseArtGap } from "@/project/artGap";
import { sharedCharsetRow } from "@/project/sharedCharacterFaceResolver";
import { charsetFrameIndex, decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { activeMonsterTurn } from "@/project/genreLockMonsterAssets";
import { monsterAssetCatalogFilters } from "@/project/genreLockMonsterAssetsDiff";
import type { BuildRun, ContentBuildResult, PersonSpec } from "../shared/types";
import { exitThroats, laneCells, wanderReach } from "./placementRules";
import { Cell, findMap, eventsOf, eventBlockers, walkStart, keepsMapConnected } from "./cells";
import { resolveWhere } from "./where";
import { bustOfChip, lookOfChip } from "../story/speakerBust";

export const PEOPLE_CARD =
  "People spec: {role,name?,chip?,where?,at?,looks?,firstTalk?,laterTalk?,movement?,sells?,mapId?}. " +
  "chip = exact sprite id from [Available NPC chips] below (e.g. 'actor2#6', 'fp1#2', 'people2#7') — pick directly from that list whenever a chip fits the requested species, role, gender and vibe (do NOT invent chip IDs; if no listed chip fits, leave chip empty or search store_search{kind:'character'} first). " +
  "role = a specific role like 대장장이 (blacksmith) · 약초사 (herbalist) · 길드 접수원 (guild receptionist) · 주점 웨이트리스 (barmaid) · 문지기 (gatekeeper) · 촌장 (village chief) · 상인 (merchant) · 연금술사 (alchemist) · 어부 (fisherman) · 음유시인 (bard) · 사서 (librarian) (used as fallback when chip is omitted — villagers never get monster or skeleton art; chips with a matching face & bust come first). looks = specific role/appearance words when chip is omitted (대장장이 · 경비병 guard · 노인 old man · 소녀 girl · old woman · 빙결 마녀 · 성기사). For named protagonists, key cast, bosses, or distinctive user-described looks where no bundle fits closely, do NOT settle for an awkward stand-in — generate a custom bust directly via generate_character_appearance{name, description, slot:'bust', portraitStyle?:'pixel-hd'|'smooth', expressions?, actorIds?, replace:true} (skill 'face-gen', default 144px pixel-hd). " +
  "where words: 입구·성문 (entrance/gate — roadside where the road leaves the map, facing the road) / 광장·가운데 (square/center) / 문 앞 (in front of the door) / «X 옆·앞·뒤» (beside/in front of/behind X: counter, bar, fireplace, well — found by chipset labels) / " +
  "한쪽·벽 쪽 (one side/by the wall) / 북쪽 벽 (north wall; also 남·동·서) / 구석 (corner) / 창가 (by the window) — add a room word (홀 hall · 부엌 kitchen · 침실 bedroom) to stay inside that room («홀 한쪽», «부엌 화덕 옆») / omit (near the start point). English words (entrance, center, behind the counter) also work. " +
  "at:{x,y} only when really needed — a blocked cell moves to the nearest walkable cell. " +
  "firstTalk = lines the first time you talk (array), laterTalk = lines from the second time on (array; omit to repeat the same lines). " +
  "movement: still (default, stays put) · wander (roams — switched to still near exit throats or roads) · patrol (treated as still). " +
  "The builder picks only spots that do not block paths and checks them with pathfinding after placing. Never stand people in the middle of a road or rail track — sidewalk, inside a shop, bench, behind a counter or by a door. " +
  "sells:[{item:'회복약', price?}] makes the person a shopkeeper in the same call (talk → lines → buy/sell shop); item is an item or equipment name or id. " +
  "Shopkeepers and clerks get where «카운터 뒤» (behind the counter) — they stand on the counter's north (owner) side; in front of the counter is the customer spot.";

// ───────────────────────── 칩 ID 축약·카탈로그 주입 ─────────────────────────

const CHIP_SHEET_ALIASES: ReadonlyArray<readonly [string, string]> = [
  ["tex_oprn_charset_fantasy_people", "fp"],
  ["tex_oprn_charset_scarloxy_people", "sc"],
  ["tex_scarloxy_charset_people", "sc0_"],
  ["tex_oprn_charset_wizarding", "wz"],
  ["tex_oprn_charset_modern", "md"],
  ["tex_oprn_charset_heroes", "hr"],
  ["tex_oprn_charset_undead", "ud"],
  ["tex_easyrpg_charset_", ""],
];

export function shortChipSheet(textureKey: string): string {
  for (const [prefix, alias] of CHIP_SHEET_ALIASES) {
    if (textureKey.startsWith(prefix)) return `${alias}${textureKey.slice(prefix.length)}`;
  }
  return textureKey;
}

const isDigits = (s: string): boolean => s.length > 0 && [...s].every((c) => c >= "0" && c <= "9");

const EASYRPG_SHEETS = ["actor", "people", "monster", "animal", "object", "vehicles", "vehicle"] as const;
const EASYRPG_SKIP_PREFIXES = [
  "tex_easyrpg_charset_template",
  "tex_easyrpg_charset_monster",
  "tex_easyrpg_charset_animal",
  "tex_easyrpg_charset_object",
  "tex_easyrpg_charset_vehicle",
] as const;

const isPoseSheet = (tk: string): boolean => tk.toLowerCase().startsWith("tex_oprn_charset_actor_poses");

export function expandChipSheet(sheet: string): string {
  const s = sheet.trim();
  if (!s) return s;
  if (s.startsWith("tex_")) return s;
  const low = s.toLowerCase();
  if (low.startsWith("fp") && isDigits(low.slice(2))) return `tex_oprn_charset_fantasy_people${s.slice(2)}`;
  if (low.startsWith("sc0_") && isDigits(low.slice(4))) return `tex_scarloxy_charset_people${s.slice(4)}`;
  if (low.startsWith("sc") && isDigits(low.slice(2))) return `tex_oprn_charset_scarloxy_people${s.slice(2)}`;
  if (low.startsWith("wz") && isDigits(low.slice(2))) return `tex_oprn_charset_wizarding${s.slice(2)}`;
  if (low.startsWith("md") && isDigits(low.slice(2))) return `tex_oprn_charset_modern${s.slice(2)}`;
  if (low.startsWith("hr") && isDigits(low.slice(2))) return `tex_oprn_charset_heroes${s.slice(2)}`;
  if (low.startsWith("ud") && isDigits(low.slice(2))) return `tex_oprn_charset_undead${s.slice(2)}`;
  for (const base of EASYRPG_SHEETS) {
    if (low === base || (low.startsWith(base) && isDigits(low.slice(base.length)))) {
      return `tex_easyrpg_charset_${low}`;
    }
  }
  return s;
}

function isCatalogWalkablePerson(entry: CharsetSemanticEntry): boolean {
  const tk = entry.textureKey.toLowerCase();
  if (isPoseSheet(tk)) return false;
  if (EASYRPG_SKIP_PREFIXES.some((p) => tk.startsWith(p))) return false;
  if (tk.startsWith("tex_farming_charset_")) return false;
  if (tk.startsWith("tex_oprn_charset_undead") || tk.startsWith("tex_oprn_boss_charset_") || tk.startsWith("tex_oprn_giant_airship")) return false;
  if (tk.startsWith("tex_oprn_charset_wizarding") && entry.gender === "none") return false;
  if (entry.spriteType === "uploaded" && (entry.tags.includes("몬스터") || entry.tags.includes("동물"))) return false;
  return true;
}

function allCharsetEntries(project: Project): readonly CharsetSemanticEntry[] {
  const overrides = (project as unknown as { charsetLabels?: Parameters<typeof applyCharsetLabelOverrides>[1] }).charsetLabels;
  const base = applyCharsetLabelOverrides([...CHARSET_SEMANTICS, ...GIANT_BOSS_CHARSET_SEMANTICS, ...sharedCharacterSemantics()], overrides);
  const seen = new Set(base.map((e) => `${e.textureKey}#${e.characterIndex}`));
  const extras: CharsetSemanticEntry[] = [];
  for (const [id, asset] of Object.entries(project.assets?.uploaded ?? {})) {
    if (asset?.kind !== "charset") continue;
    const key = `${id}#0`;
    if (seen.has(key)) continue;
    seen.add(key);
    extras.push({
      textureKey: id,
      characterIndex: 0,
      spriteType: "uploaded",
      label: (asset.name ?? id).trim() || id,
      tags: ["주민"],
      gender: "none",
    });
  }
  return extras.length ? [...base, ...extras] : base;
}

/**
 * 지금 맵 화풍의 걷기 사람 칩 전체를 시트별 묶음 표로 돌려준다(판타지 280종 ≈ 1.8k tok · 현대 24종 ≈ 210 tok).
 * 모델이 목록을 보고 chip:"actor2#6" 처럼 직접 고르게 해 휴리스틱 오배정을 없앤다.
 */
export function peopleCharsetCatalog(project: Project, currentMapId?: string): string {
  const map = project.maps[currentMapId ?? project.startMapId] ?? Object.values(project.maps ?? {})[0];
  const monsterOk = monsterAssetCatalogFilters(project, activeMonsterTurn())?.charset;
  const entries = allCharsetEntries(project).filter((e) => {
    if (!isCatalogWalkablePerson(e)) return false;
    if (monsterOk && !monsterOk(e)) return false;
    return map ? familyFits(map, e.textureKey, false, project) : true;
  });
  if (!entries.length) return "";
  const uploadedLines: string[] = [];
  const bySheet = new Map<string, string[]>();
  for (const e of entries) {
    const isUp = e.spriteType === "uploaded" || project.assets?.uploaded?.[e.textureKey]?.kind === "charset";
    if (isUp) {
      uploadedLines.push(`${e.textureKey}#${e.characterIndex}:${e.label}`);
      continue;
    }
    const short = shortChipSheet(e.textureKey);
    let list = bySheet.get(short);
    if (!list) { list = []; bySheet.set(short, list); }
    list.push(`${e.characterIndex}:${e.label}`);
  }
  const lines: string[] = [
    `[Available NPC chips for this map (${entries.length}) — pass chip:"sheet#index" directly in add_people, e.g. chip:"actor2#6" or chip:"fp1#2". Use exact listed IDs; leave chip empty or use store_search{kind:"character"} if none fits.]`,
  ];
  if (uploadedLines.length) lines.push(`uploaded[${uploadedLines.join(",")}]`);
  for (const [sheet, slots] of bySheet) lines.push(`${sheet}[${slots.join(",")}]`);
  return lines.join("\n");
}

/** 사람 카드 + 지금 맵 화풍의 사용 가능 칩 목록. project 가 없으면 규칙 카드만 돌려준다. */
export function peopleCardFor(project?: Project, currentMapId?: string): string {
  if (!project) return PEOPLE_CARD;
  const catalog = peopleCharsetCatalog(project, currentMapId);
  return catalog ? `${PEOPLE_CARD}\n${catalog}` : PEOPLE_CARD;
}

/**
 * 모델이 직접 넘긴 chip("actor2#6", "fp1#2", full textureKey#index, 또는 정확한 라벨)을 실존 칩으로 푼다.
 * 포즈 시트·장르 잠금 위반·없는 칩은 undefined 를 돌려주고 호출 쪽이 경고 후 폴백한다.
 */
export function resolveExplicitChip(project: Project, chip: string | undefined): PersonGraphic | undefined {
  const raw = (chip ?? "").trim();
  if (!raw) return undefined;
  const monsterOk = monsterAssetCatalogFilters(project, activeMonsterTurn())?.charset;
  const entries = allCharsetEntries(project);

  const toGraphic = (e: CharsetSemanticEntry): PersonGraphic | undefined => {
    if (isPoseSheet(e.textureKey)) return undefined;
    if (monsterOk && !monsterOk(e)) return undefined;
    const appearance = findAppearanceForCharset(project, e.textureKey, e.characterIndex);
    const row = sharedCharsetRow(e.textureKey, e.characterIndex);
    const face = appearancePrimaryPortrait(appearance, "face")?.resourceId
      ?? (row?.status === "mapped" && row.faceResourceId ? row.faceResourceId : undefined);
    return {
      textureKey: e.textureKey,
      characterIndex: e.characterIndex,
      label: e.label,
      query: raw,
      ...(face ? { faceResourceId: face } : {}),
    };
  };

  // 1) sheet#index (또는 sheet:index / sheet/index) 파싱
  const m = /^([^#:/\s]+)[#:/](\d+)$/u.exec(raw);
  if (m) {
    const tk = expandChipSheet(m[1]!);
    const idx = Number(m[2]);
    if (!Number.isInteger(idx) || idx < 0 || idx > 7) return undefined;
    const hit = entries.find((e) => e.textureKey.toLowerCase() === tk.toLowerCase() && e.characterIndex === idx);
    if (hit) return toGraphic(hit);
    // 프로젝트 업로드 칩(단일 시트)에 인덱스가 직접 지정된 경우
    const uploaded = project.assets?.uploaded?.[tk];
    if (uploaded?.kind === "charset") {
      return toGraphic({ textureKey: tk, characterIndex: idx, spriteType: "uploaded", label: (uploaded.name ?? tk).trim() || tk, tags: ["주민"], gender: "none" });
    }
    return undefined;
  }

  // 2) 업로드 칩 textureKey 단독 지정(인덱스 생략 → 0)
  const uploaded = project.assets?.uploaded?.[raw];
  if (uploaded?.kind === "charset") {
    return toGraphic({ textureKey: raw, characterIndex: 0, spriteType: "uploaded", label: (uploaded.name ?? raw).trim() || raw, tags: ["주민"], gender: "none" });
  }

  // 3) 정확한 라벨 이름 일치
  const lower = raw.toLowerCase();
  const byLabel = entries.find((e) => e.label.trim().toLowerCase() === lower && !isPoseSheet(e.textureKey));
  return byLabel ? toGraphic(byLabel) : undefined;
}

// ───────────────────────── 그림 고르기 ─────────────────────────

interface PersonGraphic {
  readonly textureKey: string;
  readonly characterIndex: number;
  readonly label: string;
  readonly faceResourceId?: string;
  readonly query: string;
  readonly shared?: true;
  readonly wanted?: string;
}

const MODERN_TILESET_TOKENS = ["jp_", "modern", "city_modern", "campus", "school", "office", "cyberpunk", "sf_", "scifi", "hunter_gate", "occult_zombie"] as const;
const EASTERN_TILESET_TOKENS = ["joseon", "murim", "sengoku", "edo"] as const;
const EASTERN_CHAR_RE = /동방|한복|조선|선비|도사|무녀|낭인|무사|약초|다관|산파|승려|스님|주막|가희|포졸|관료|노사부|부적|영술/u;
const NON_EASTERN_CHAR_RE = /스팀펑크|기계|증기|탐정|해적|선장|산호|잠수|우주|사이버|기사|성기사|팔라딘|요정|엘프|드워프|수인|마녀|마법학회|고블린/u;

export function familyFits(map: GameMap, textureKey: string, hostile = false, project?: Pick<Project, "assets">): boolean {
  if (isPoseSheet(textureKey)) return false;
  const family = charsetFamilyOf(project, textureKey);
  const lowKey = textureKey.toLowerCase();
  if (family === "uploaded" || lowKey.startsWith("store_") || lowKey.startsWith("workshop_")) return true;
  const creatureOk = hostile && (family === "rtp-creature" || family === "oprn-creature");
  const ts = map.tilesetId.toLowerCase();
  if (MODERN_TILESET_TOKENS.some((tok) => ts.includes(tok))) return family === "modern" || creatureOk;
  if (ts.startsWith("monster_") || ts.startsWith("emerald_monster_")) return family === "scarloxy-people" || creatureOk;
  if (ts.includes("wizard")) return family === "wizarding" || family === "fantasy-people" || family === "rtp-people" || creatureOk;
  return family === "fantasy-people" || family === "rtp-people" || family === "heroes" || creatureOk;
}

const resKey = (s: string): string => {
  const low = s.toLowerCase();
  const stripped = low.startsWith("tex_") ? low.slice(4) : low;
  return stripped.replaceAll("_", "").replaceAll("-", "");
};

/**
 * 명시적 칩/라벨·거대 보스·카탈로그 검색(업로드/스토어 캐릭터 우선, 맵 화풍·흉상 우선) 순서로 고르고,
 * 없으면 이 맵 화풍의 중립 주민 칩 중에서 아직 안 쓴 칩을 결정론적으로 고른다.
 */
export function pickPersonGraphic(project: Project, map: GameMap, role: string | undefined, looks: string | undefined, ownFace = false): PersonGraphic | undefined {
  for (const candidate of [looks, role]) {
    const exact = resolveExplicitChip(project, candidate);
    if (exact && familyFits(map, exact.textureKey, false, project)) return exact;
  }

  const monsterOk = monsterAssetCatalogFilters(project, activeMonsterTurn())?.charset;
  const asked = `${role ?? ""} ${looks ?? ""}`.trim();

  // 거대 보스(3×3 시트) 일치: add_people/place_npc 에서 리치 대군주·해골 드래곤 등 거대 보스 역할을 놓을 때
  const giant = matchGiantBossCharset(looks) ?? matchGiantBossCharset(role);
  if (giant && (!monsterOk || monsterOk({ textureKey: giant.asset.textureKey }))) {
    const tk = giant.asset.textureKey;
    const appearance = findAppearanceForCharset(project, tk, giant.characterIndex);
    const row = sharedCharsetRow(tk, giant.characterIndex);
    const face = appearancePrimaryPortrait(appearance, "face")?.resourceId
      ?? (row?.status === "mapped" && row.faceResourceId ? row.faceResourceId : undefined);
    return {
      textureKey: tk,
      characterIndex: giant.characterIndex,
      label: giant.semantic.label,
      query: asked || giant.semantic.label,
      ...(face ? { faceResourceId: face } : {}),
    };
  }

  const used = new Map<string, number>();
  for (const e of eventsOf(map)) {
    const g = e.pages?.[0]?.graphic as { sprite?: { id?: string }; pattern?: number } | undefined;
    if (g?.sprite?.id && typeof g.pattern === "number" && g.pattern >= 3) {
      const k = `${g.sprite.id}#${decodeCharsetFrameIndex(g.pattern).characterIndex}`;
      used.set(k, (used.get(k) ?? 0) + 1);
    }
  }
  const usedElsewhere = new Set<string>();
  const heldBusts = new Set<string>();
  for (const other of Object.values(project.maps)) for (const e of eventsOf(other)) {
    const g = e.pages?.[0]?.graphic as { sprite?: { id?: string }; pattern?: number } | undefined;
    if (!g?.sprite?.id || typeof g.pattern !== "number" || g.pattern < 3) continue;
    const index = decodeCharsetFrameIndex(g.pattern).characterIndex;
    const bust = bustOfChip(g.sprite.id, index, project);
    if (other.id !== map.id) usedElsewhere.add(`${g.sprite.id}#${index}`);
    if (bust) heldBusts.add(bust);
  }
  const partyChips = (project.system?.startActorIds ?? []).flatMap((id) => {
    const actor = project.database.actors.find((a) => a.id === id) as { characterResourceId?: string; characterIndex?: number } | undefined;
    return actor?.characterResourceId ? [{ id: actor.characterResourceId, index: actor.characterIndex ?? 0 }] : [];
  });
  const heroes = new Set(partyChips.map((chip) => `${resKey(chip.id)}#${chip.index}`));
  const heroLooks = new Set(partyChips.map((chip) => lookOfChip(chip.id, chip.index)).filter((look): look is string => !!look));
  const heroBusts = new Set(partyChips.map((chip) => bustOfChip(chip.id, chip.index, project)).filter((bust): bust is string => !!bust));

  const isUploadedCharset = (e: CharsetSemanticEntry): boolean => {
    const lowKey = e.textureKey.toLowerCase();
    return e.spriteType === "uploaded"
      || project.assets?.uploaded?.[e.textureKey]?.kind === "charset"
      || lowKey.startsWith("store_")
      || lowKey.startsWith("workshop_");
  };

  const scoreCandidate = (e: CharsetSemanticEntry, rank: number, query: string): PersonGraphic & { score: number } => {
    const key = `${e.textureKey}#${e.characterIndex}`;
    const appearance = findAppearanceForCharset(project, e.textureKey, e.characterIndex);
    const row = sharedCharsetRow(e.textureKey, e.characterIndex);
    const face = appearancePrimaryPortrait(appearance, "face")?.resourceId
      ?? (row?.status === "mapped" && row.faceResourceId ? row.faceResourceId : undefined);
    const bust = bustOfChip(e.textureKey, e.characterIndex, project);
    const mine = used.get(key) ?? 0;
    const held = mine > 0 || usedElsewhere.has(key) || (!!bust && heldBusts.has(bust));
    const heroTwin = heroes.has(`${resKey(e.textureKey)}#${e.characterIndex}`)
      || heroLooks.has(lookOfChip(e.textureKey, e.characterIndex) ?? "")
      || heroBusts.has(bust ?? "");
    const uploadedBonus = isUploadedCharset(e) ? -500 : 0;
    const fam = charsetFamilyOf(project, e.textureKey);
    const familyRank = fam === "fantasy-people" ? 0 : fam === "rtp-people" ? 20 : 10;
    const isEasternMap = EASTERN_TILESET_TOKENS.some((tok) => map.tilesetId.toLowerCase().includes(tok));
    const entryMeta = `${e.label} ${(e.tags ?? []).join(" ")}`;
    const eraAdjust = isEasternMap
      ? (EASTERN_CHAR_RE.test(entryMeta) ? -45 : NON_EASTERN_CHAR_RE.test(entryMeta) ? 140 : 0)
      : 0;
    const score = rank
      + uploadedBonus
      + familyRank
      + eraAdjust
      + (bust ? 0 : face ? 150 : 250)
      + (ownFace ? (held ? 6000 + 15 * Math.min(mine, 3) : 0) : mine ? 15 * Math.min(mine, 4) : usedElsewhere.has(key) ? 8 : 0)
      + (heroTwin ? 96000 : 0);
    return {
      textureKey: e.textureKey,
      characterIndex: e.characterIndex,
      label: e.label,
      query,
      score,
      ...(face ? { faceResourceId: face } : {}),
      ...(ownFace && held ? { shared: true as const } : {}),
    };
  };

  // 역할·외형 카탈로그 검색: 업로드/스토어 커스텀 캐릭터와 맵 화풍 일치(FantasyPeople 등) 칩을 우선 고른다.
  const overrides = (project as unknown as { charsetLabels?: Parameters<typeof applyCharsetLabelOverrides>[1] }).charsetLabels;
  const queries = [...new Set([looks, role].map((s) => (s ?? "").trim()).filter(Boolean))];
  let matchedBest: (PersonGraphic & { score: number }) | undefined;
  queries.forEach((q, qi) => {
    const matches = findNpcGraphicMatches(q, overrides, true)
      .filter((m) => isCatalogWalkablePerson(m.entry) && (!monsterOk || monsterOk(m.entry)) && familyFits(map, m.entry.textureKey, false, project));
    matches.slice(0, ownFace ? 40 : 20).forEach((m, idx) => {
      const scored = scoreCandidate(m.entry, qi * 25 + idx, q);
      if (!matchedBest || scored.score < matchedBest.score) matchedBest = scored;
    });
  });
  if (matchedBest) {
    const { score: _score, ...pick } = matchedBest;
    return pick;
  }

  const all = allCharsetEntries(project).filter((e) => isCatalogWalkablePerson(e) && (!monsterOk || monsterOk(e)));
  const family = all.filter((e) => familyFits(map, e.textureKey, false, project));
  const basePool = family.length ? family : all;
  if (!basePool.length) return undefined;

  const plain = basePool.filter((e) => e.tags.includes("주민") || e.tags.includes("사복"));
  const pool = plain.length ? plain : basePool;

  const nameHash = [...asked].reduce((h, c) => (Math.imul(h, 31) + c.charCodeAt(0)) >>> 0, 7);
  const rotate = pool.length > 1 ? nameHash % pool.length : 0;

  let best: (PersonGraphic & { score: number }) | undefined;
  pool.forEach((e, idx) => {
    const rank = rotate ? (idx - rotate + pool.length) % pool.length : idx;
    const scored = scoreCandidate(e, rank, asked || "villager");
    if (!best || scored.score < best.score) best = scored;
  });
  if (!best) return undefined;
  const { score: _score, ...pick } = best;
  return pick;
}

/** 같은 사람인지 견주는 이름 — 끝의 괄호는 그 사람이 선 자리일 뿐이다(«농부 말순 (집)» = «농부 말순»). */
export const personKey = (name: string | undefined): string => (name ?? "").replace(/\s*[(（][^()（）]*[)）]\s*$/u, "").trim().toLowerCase();

/**
 * 이 게임 어디엔가 같은 이름으로 이미 선 사람의 칩 — 한 사람이 장소마다 다른 얼굴이 되지 않게.
 */
function standingChipOf(project: Project, name: string): PersonGraphic | undefined {
  const key = personKey(name);
  if (!key) return undefined;
  for (const map of Object.values(project.maps)) for (const e of eventsOf(map)) {
    if (personKey(e.name) !== key) continue;
    const g = e.pages?.[0]?.graphic as { sprite?: { id?: string }; pattern?: number } | undefined;
    const spriteId = g?.sprite?.id;
    const lowId = spriteId?.toLowerCase() ?? "";
    const isUploadedCharset = !!spriteId && project.assets.uploaded[spriteId]?.kind === "charset";
    if (!spriteId || typeof g?.pattern !== "number" || g.pattern < 3 || (!isUploadedCharset && (!lowId.includes("charset") || lowId.includes("object")))) continue;
    const characterIndex = decodeCharsetFrameIndex(g.pattern).characterIndex;
    const appearance = findAppearanceForCharset(project, spriteId, characterIndex);
    const row = sharedCharsetRow(spriteId, characterIndex);
    const face = appearancePrimaryPortrait(appearance, "face")?.resourceId
      ?? (row?.status === "mapped" && row.faceResourceId ? row.faceResourceId : undefined);
    return { textureKey: spriteId, characterIndex, label: `${(e.name ?? "").trim()} 의 앞선 모습`, query: "", ...(face ? { faceResourceId: face } : {}) };
  }
  return undefined;
}

/** 놓은 NPC 의 모든 페이지 그림을 그 방향으로 돌려 세운다(문지기는 길 쪽을 본다). */
function faceNpc(run: BuildRun, mapId: string, eventId: string, dir: Dir): void {
  const map = findMap(run.ctx.project, mapId);
  const event = map ? eventsOf(map).find((e) => e.id === eventId) : undefined;
  (event?.pages ?? []).forEach((page, pageIndex) => {
    const g = page.graphic as { sprite?: unknown; pattern?: number; direction?: Dir } | undefined;
    if (!g?.sprite) return;
    const characterIndex = typeof g.pattern === "number" && g.pattern >= 3 ? decodeCharsetFrameIndex(g.pattern).characterIndex : 0;
    run.call("patch_event_page", { mapId, eventId, pageIndex, set: { graphic: { ...g, direction: dir, pattern: charsetFrameIndex({ characterIndex, direction: dir, pattern: 1 }) } } });
  });
}

// ───────────────────────── 사람 놓기 ─────────────────────────

function cleanLines(lines: readonly string[] | undefined): string[] {
  return (lines ?? []).map((s) => String(s).trim()).filter(Boolean);
}

/**
 * place_npc 한 번: 명시적 칩(chip) → 같은 이름의 앞선 칩 → 맵 화풍 기본 주민 칩 순서로 놓는다.
 */
export function placeNpcWithGraphic(run: BuildRun, map: GameMap, baseArgs: Record<string, unknown>, role: string | undefined, looks: string | undefined, label: string, warnings: string[], ownFace = false, explicitChip?: string): { result: ReturnType<BuildRun["call"]>; graphic?: PersonGraphic } {
  const pickedExplicit = explicitChip ? resolveExplicitChip(run.ctx.project, explicitChip) : undefined;
  if (explicitChip && !pickedExplicit) {
    warnings.push(`${label}: 지정한 chip '${explicitChip}' 을 찾지 못해 기본 사람 칩으로 놓았다.`);
  }
  const graphic = pickedExplicit ?? (ownFace ? standingChipOf(run.ctx.project, label) : undefined) ?? pickPersonGraphic(run.ctx.project, map, role, looks, ownFace);
  if (graphic) {
    const result = run.call("place_npc", { ...baseArgs, graphic: { textureKey: graphic.textureKey, characterIndex: graphic.characterIndex } });
    if (result.ok) {
      if (!graphic.faceResourceId) warnings.push(`${label}: 고른 그림 '${graphic.label}' 에 검토된 짝 얼굴이 없어 대화창에 얼굴이 안 나온다.`);
      return { result, graphic };
    }
  } else warnings.push(`${label}: 맞는 사람 그림을 못 찾았다.`);
  const result = run.call("place_npc", baseArgs);
  if (result.ok) warnings.push(`${label}: 그림을 못 골라 도구 기본 그림으로 놓았다.`);
  return { result };
}

/**
 * 사람에게 상점을 단다(sells) — 이름으로 아이템·장비를 찾고, 없는 이름은 값만 있는 잡화로 만든 뒤 set_shop_stock 한 번.
 * 상점 주인 한 명에 호출 4~6번(아이템 조회 → 사람 → 이벤트 조회 → 재고)이 들던 것을 add_people 한 번으로 줄인다.
 */
function openShop(run: BuildRun, mapId: string, eventId: string, sells: PersonSpec["sells"], label: string, warnings: string[]): string {
  const wanted = (sells ?? []).filter((entry) => entry && typeof entry.item === "string" && entry.item.trim());
  if (!wanted.length) return "";
  const stock: { itemId: string; priceOverride?: number }[] = [];
  const made: string[] = [];
  for (const entry of wanted) {
    const key = entry.item.trim().toLowerCase();
    const db = run.ctx.project.database;
    const hit = [...db.items, ...db.equipment].find((record) => record.id.toLowerCase() === key || (record.name ?? "").trim().toLowerCase() === key);
    const price = typeof entry.price === "number" && Number.isFinite(entry.price) && entry.price >= 0 ? Math.trunc(entry.price) : undefined;
    let itemId = hit?.id;
    if (!itemId) {
      const id = `item_shop_${db.items.length + 1}`;
      const created = run.call("upsert_item", { item: { id, name: entry.item.trim(), price: price ?? 50, type: "normalGoods" } });
      if (!created.ok) { warnings.push(`${label}: could not create the item «${entry.item}» to sell — ${String(created.summary).slice(0, 140)}`); continue; }
      itemId = id;
      made.push(entry.item.trim());
    }
    if (!stock.some((s) => s.itemId === itemId)) stock.push({ itemId, ...(price !== undefined ? { priceOverride: price } : {}) });
  }
  if (!stock.length) return "";
  const set = run.call("set_shop_stock", { mapId, eventId, stock });
  if (!set.ok) { warnings.push(`${label}: shop not attached — ${String(set.summary).slice(0, 160)}`); return ""; }
  if (made.length) warnings.push(`${label}: new plain items were created to sell (${made.join(", ")}) — they have a price but no effect; give effects with upsert_item if they should heal or equip.`);
  return ` · shop ${stock.length} items (talk → buy/sell)`;
}

export function buildPeople(run: BuildRun, people: readonly PersonSpec[], mapId?: string): ContentBuildResult {
  const warnings: string[] = [];
  const eventIds: { mapId: string; eventId: string }[] = [];
  const mapIds = new Set<string>();
  const used: Cell[] = [];
  const notes: string[] = [];
  const firstCall = run.calls.length;
  let failed = 0;

  for (const person of people) {
    const targetMapId = person.mapId ?? mapId ?? run.ctx.currentMapId ?? run.ctx.project.startMapId;
    const label = person.name ?? person.role;
    const map = findMap(run.ctx.project, targetMapId);
    if (!map) {
      warnings.push(`${label}: 맵 '${targetMapId}' 이 없다.`);
      failed++;
      continue;
    }
    // 이미 이 맵에 같은 이름의 NPC 가 있으면 새로 세우지 않는다(2026-10-24 스위트: 대장장이 그림이 바뀌고 촌장이 둘이 됐다).
    //   그림·얼굴·자리는 그대로 두고, 대사를 준 경우에만 첫 페이지의 대사를 바꾼다(얼굴 명령은 남김).
    const existing = person.name ? eventsOf(map).find((e) => (e.name ?? "").trim().toLowerCase() === person.name!.trim().toLowerCase()) : undefined;
    if (existing && existing.pages?.length) {
      const lines = [...cleanLines(person.firstTalk), ...cleanLines(person.laterTalk)];
      if (lines.length) {
        const p0 = existing.pages[0]!;
        const keep = (p0.commands ?? []).filter((c) => (c as { kind?: string }).kind !== "text");
        const firstPage = { ...structuredClone(p0), commands: [...structuredClone(keep), ...lines.map((body) => ({ kind: "text", speaker: existing.name, body }))] };
        const up = run.call("upsert_event", { mapId: targetMapId, replacePages: true, event: { id: existing.id, pages: [firstPage, ...existing.pages.slice(1).map((pg) => structuredClone(pg))] } });
        if (!up.ok) warnings.push(`${label}: 기존 NPC 대사 고치기 실패 — ${String(up.summary).slice(0, 160)}`);
      }
      eventIds.push({ mapId: targetMapId, eventId: existing.id });
      mapIds.add(targetMapId);
      const shopNote = openShop(run, targetMapId, existing.id, person.sells, label, warnings);
      notes.push(`${label} — 이미 있는 NPC(${existing.id}) 를 그대로 씀(그림·자리 유지${lines.length ? ", 대사만 바꿈" : ""})${shopNote}`);
      continue;
    }
    // 바깥 맵에서는 같은 부름의 사람끼리 바로 옆에 붙여 세우지 않는다(마을 광장에 둘이 겹쳐 선 줄처럼 보였다) — 실내는 바 앞 손님처럼 붙어도 된다.
    const outdoor = (map as unknown as { climate?: { mode?: string } }).climate?.mode !== "indoor";
    const avoid = outdoor ? used.flatMap((c) => [-1, 0, 1].flatMap((dy) => [-1, 0, 1].map((dx) => ({ x: c.x + dx, y: c.y + dy })))) : used;
    // at {x:0,y:0} 은 모델이 빈 칸을 채운 자리표시다(2026-10-29 room-vig6 tavern: 셋 다 at (0,0) → 맵 왼쪽 위에서 가장 가까운 칸 (6,4)·(7,4)·(6,5) 에 몰렸다).
    // (0,0) 은 어느 맵에서나 벽·가장자리 칸이라 진짜 자리로 쓰지 않는다 — 자리 낱말(where)로 푼다.
    const at = person.at && !(person.at.x === 0 && person.at.y === 0) ? person.at : undefined;
    const where = resolveWhere(run.ctx.project, map, person.where, { at, avoid, role: `${person.role} ${person.name ?? ""}`, lockRegion: run.ctx.lockRegion });
    if (where.note) warnings.push(`${label}: ${where.note}`);
    const cell = where.cell;

    const first = cleanLines(person.firstTalk);
    const later = cleanLines(person.laterTalk);
    const pages: Record<string, unknown>[] = [];
    if (first.length > 0 && later.length > 0) {
      pages.push({ name: "첫 만남", lines: first, commands: [{ kind: "setSelfSwitch", key: "A", value: true }] });
      pages.push({ name: "다시 말 걸면", lines: later, conditions: [{ kind: "selfSwitch", key: "A", value: true }] });
    } else if (first.length > 0 || later.length > 0) {
      pages.push({ name: "대화", lines: first.length > 0 ? first : later });
    }

    let movement = person.movement === "wander" ? "random" : "fixed";
    if (movement === "random") {
      // 배회가 닿는 칸에 하나뿐인 출구 길목·차도가 있으면 제자리로 — 마을 동쪽 외길 출구에서 농부가 배회해 길을 막았다(2026-10-25 J5).
      const roam = wanderReach(run.ctx.project, map, { id: "__new__", x: cell.x, y: cell.y, pages: [] } as unknown as GameEvent);
      const throats = exitThroats(run.ctx.project, map);
      const lanes = laneCells(run.ctx.project, map);
      const hit = [...roam].find((i) => throats.has(i) || lanes.has(i));
      if (hit !== undefined) {
        movement = "fixed";
        warnings.push(`${label}: 배회하면 ${throats.has(hit) ? "하나뿐인 출구 길목" : "차도·선로"} (${hit % map.width},${Math.floor(hit / map.width)})까지 걸어가 길을 막을 수 있어 제자리(still)로 두었다.`);
      } else warnings.push(`${label}: wander 는 걸어 다니다 길목에 설 수 있어 «길을 막지 않는다» 보장이 약해진다.`);
    }
    if (person.movement === "patrol") warnings.push(`${label}: patrol 은 v1 에 순찰 경로 도구가 없어 제자리(fixed)로 두었다.`);

    const baseArgs: Record<string, unknown> = { mapId: targetMapId, name: label, x: cell.x, y: cell.y, movement };
    if (pages.length > 0) baseArgs.pages = pages;
    const placedNpc = placeNpcWithGraphic(run, map, baseArgs, person.role, person.looks, label, warnings, !!person.name?.trim(), person.chip);
    const result = placedNpc.result;
    if (!result.ok) {
      warnings.push(`${label}: 놓기 실패 — ${String(result.summary).slice(0, 160)}`);
      failed++;
      continue;
    }
    for (const w of result.warnings ?? []) warnings.push(`${label}: ${w}`);
    const data = (result.data ?? {}) as { eventId?: string; x?: number; y?: number; adjusted?: boolean };
    const placed = { x: data.x ?? cell.x, y: data.y ?? cell.y };
    used.push(placed);
    mapIds.add(targetMapId);
    if (data.eventId) eventIds.push({ mapId: targetMapId, eventId: data.eventId });
    if (data.eventId && where.face) faceNpc(run, targetMapId, data.eventId, where.face);
    const shopNote = data.eventId ? openShop(run, targetMapId, data.eventId, person.sells, label, warnings) : "";
    notes.push(`${label} (${placed.x},${placed.y})${where.how ? ` ${where.how}` : ""} · 그림 ${placedNpc.graphic ? `${placedNpc.graphic.label}${placedNpc.graphic.faceResourceId ? "+얼굴" : "(짝 얼굴 없음)"}` : "도구 기본"}${where.face ? ` · ${where.face} 를 봄` : ""}${shopNote}`);

    // 놓은 뒤 확인: 이 NPC 칸을 막고도 전에 닿던 칸에 다 닿는가.
    const after = findMap(run.ctx.project, targetMapId);
    if (after && movement === "fixed") {
      const blockers = eventBlockers(after);
      blockers.delete(placed.y * after.width + placed.x);
      const start = walkStart(run.ctx.project, after);
      if (!keepsMapConnected(run.ctx.project, after, start, placed, blockers)) {
        warnings.push(`${label}: (${placed.x},${placed.y}) 에 놓고 보니 길을 막는다 — 도구가 칸을 옮겼을 수 있다. 자리를 다시 정해야 한다.`);
      }
    }
  }

  const ok = failed === 0 && eventIds.length > 0;
  return {
    ok,
    mapIds: [...mapIds],
    summary: ok
      ? `사람 ${eventIds.length}명 놓음: ${notes.join(" / ")}`
      : `사람 ${people.length}명 중 ${failed}명 실패`,
    warnings: warnings.filter((w) => !parseArtGap(w)),
    missingArt: warnings.filter((w) => !!parseArtGap(w)),
    calls: run.calls.slice(firstCall),
    eventIds,
  };
}
