// 타일 팔레트의 지형·프리팹 카탈로그.
//
// 수천 칸 격자 대신 TilesetDef 에 이미 있는 autotileGroups · terrain 계열 tileGroups ·
// structureKits 를 카드로 꺼낸다. 칠하기는 여기서 다시 구현하지 않는다 — 카드는
// 대표 칸(오토타일은 variantMap["255"])과 킷 참조만 고르고, 기존 오토타일 엔진과
// paletteStampFromKit 이 배치한다.
//
// 메타데이터가 없는 타일셋은 카드가 0장이다. 호출부가 그때 예전 격자만 보여 준다.

import { autotileRepresentativeTile } from "@/editor/panels/tilePaletteGrid";
import { autotileGroupLayer, autotileVariantForMask, AUTOTILE_DIR, canonicalAutotileMask8 } from "@/project/defaults/autotileEngine";
import { autotileGroupsForTileset } from "@/project/defaults/autotileGroups";
import { isFreshBundledTileset } from "@/project/bundledTilesetLazy";
import { isStoreOwnedEntry } from "@/project/projectClone";
import { isRetiredObject } from "@/project/retiredObjects";
import { store } from "@/project/store";
import { tilesetArtStyleGroup } from "@/project/tilesetArtStyleGroup";
import type {
  AutotileGroup,
  SectionStructureKitDef,
  TileGroupMetadata,
  TilesetDef,
} from "@/project/types";

export const TERRAIN_CHIPS = [
  { id: "all", label: "전체" },
  { id: "ground", label: "땅" },
  { id: "road", label: "길" },
  { id: "water", label: "물" },
  { id: "wall", label: "벽" },
  { id: "fence", label: "울타리" },
  { id: "roof", label: "지붕" },
] as const;

export type TerrainChipId = (typeof TERRAIN_CHIPS)[number]["id"];

export const PREFAB_ROLE_LABELS: Readonly<Record<string, string>> = {
  building: "건물",
  castle: "성",
  fence: "울타리",
  ground: "땅",
  path: "길",
  prop: "소품",
  roof: "지붕",
  terrain: "지형",
  wall: "벽",
  water: "물",
};

const TERRAIN_ROLES = new Set(["terrain", "water", "wall", "fence", "roof", "ground", "path"]);

export type TerrainCardKind = "autotile" | "group";

export type TerrainCard = {
  readonly id: string;
  readonly kind: TerrainCardKind;
  readonly name: string;
  readonly chip: Exclude<TerrainChipId, "all">;
  readonly paintTile: number;
  readonly layer: "lower" | "upper";
  readonly memberCount: number;
  readonly autotileGroupId?: string;
  readonly tileGroupId?: string;
  readonly searchBlob: string;
};

export type PrefabCard = {
  readonly id: string;
  readonly name: string;
  readonly role: string;
  readonly roleLabel: string;
  readonly themes: readonly string[];
  readonly tags: readonly string[];
  readonly width: number;
  readonly height: number;
  readonly paintTile: number;
  readonly kit: SectionStructureKitDef;
  readonly searchBlob: string;
};

export type GroupSearchCard = {
  readonly id: string;
  readonly name: string;
  readonly paintTile: number;
  readonly role: string;
  readonly searchBlob: string;
};

export type PaletteCatalog = {
  readonly terrain: readonly TerrainCard[];
  readonly prefabs: readonly PrefabCard[];
  /** 지형 탭에 올리지 않는 묶음. 검색에서 프리팹·낱칸보다 앞에 둔다. */
  readonly otherGroups: readonly GroupSearchCard[];
};

export type CatalogSearchHit =
  | { readonly kind: "terrain"; readonly card: TerrainCard; readonly score: number }
  | { readonly kind: "group"; readonly card: GroupSearchCard; readonly score: number }
  | { readonly kind: "prefab"; readonly card: PrefabCard; readonly score: number }
  | { readonly kind: "tile"; readonly index: number; readonly label: string; readonly score: number };

export type CatalogSearchResult = {
  readonly terrain: readonly CatalogSearchHit[];
  readonly groups: readonly CatalogSearchHit[];
  readonly prefabs: readonly CatalogSearchHit[];
  readonly tiles: readonly CatalogSearchHit[];
  readonly terrainTotal: number;
  readonly groupTotal: number;
  readonly prefabTotal: number;
  readonly tileTotal: number;
};

const SEARCH_CAP = 40;

type CacheEntry = { readonly token: string; readonly catalog: PaletteCatalog };
const catalogCache = new WeakMap<TilesetDef, CacheEntry>();
const tileIndexCache = new WeakMap<TilesetDef, { readonly token: string; readonly entries: readonly TileSearchEntry[] }>();

type TileSearchEntry = { readonly index: number; readonly label: string; readonly blob: string };

export function paletteCatalogFor(tileset: TilesetDef): PaletteCatalog {
  const token = catalogToken(tileset);
  const cached = catalogCache.get(tileset);
  if (cached && cached.token === token) return cached.catalog;
  const catalog = buildPaletteCatalog(tileset);
  catalogCache.set(tileset, { token, catalog });
  return catalog;
}

export function paletteHasSmartCatalog(tileset: TilesetDef): boolean {
  const catalog = paletteCatalogFor(tileset);
  return catalog.terrain.length > 0 || catalog.prefabs.length > 0 || tilesetArtStyleGroup(tileset) !== null;
}

export function defaultPaletteView(tileset: TilesetDef): "terrain" | "prefab" | "tiles" {
  const catalog = paletteCatalogFor(tileset);
  if (catalog.terrain.length > 0) return "terrain";
  if (catalog.prefabs.length > 0) return "prefab";
  return "tiles";
}

/** 오토타일 대표 칸. 꽉 찬 이웃(mask 255)이 지면의 속 그림이라 카드·붓이 그 칸을 쓴다. */
export function autotilePaintTile(group: AutotileGroup): number {
  const full = group.variantMap["255"];
  if (typeof full === "number") return full;
  return autotileRepresentativeTile(group);
}

export function terrainChipCounts(cards: readonly TerrainCard[]): ReadonlyMap<TerrainChipId, number> {
  const counts = new Map<TerrainChipId, number>(TERRAIN_CHIPS.map((chip) => [chip.id, 0]));
  counts.set("all", cards.length);
  for (const card of cards) counts.set(card.chip, (counts.get(card.chip) ?? 0) + 1);
  return counts;
}

export type PrefabChip = { readonly id: string; readonly label: string };

/** 프리팹 테마 태그(영문 원시 값)의 화면 이름. 이름이 없는 영문 태그는 칩으로 내놓지 않는다(검색으로는 찾힌다). */
const PREFAB_THEME_LABELS: Readonly<Record<string, string>> = {
  floor: "바닥", structure: "구조물", wall: "벽", roof: "지붕", house: "집", home: "집", building: "건물", interior: "실내",
  exterior: "야외", outdoor: "야외", indoor: "실내", nature: "자연", tree: "나무", trees: "나무", plant: "식물", water: "물",
  road: "길", path: "길", street: "거리", fence: "울타리", decor: "장식", decoration: "장식", furniture: "가구", market: "시장",
  harbor: "항구", harbour: "항구", port: "항구", dock: "부두", pier: "부두", ship: "배", boat: "배", church: "교회", temple: "신전",
  castle: "성", fort: "요새", town: "마을", village: "마을", city: "도시", garden: "정원", farm: "농장", field: "들판", forest: "숲",
  stone: "돌", rock: "바위", wood: "나무", wooden: "나무", bridge: "다리", door: "문", gate: "문", window: "창문", stairs: "계단",
  plaza: "광장", square: "광장", shop: "가게", store: "가게", inn: "여관", tavern: "주점", flower: "꽃", flowers: "꽃", lamp: "등",
  light: "조명", sign: "간판", crate: "상자", barrel: "통", cart: "수레", well: "우물", statue: "조각상", fountain: "분수", tower: "탑",
  bench: "벤치", table: "탁자", chair: "의자", bed: "침대", roman: "로마풍", medieval: "중세", ruin: "폐허", ruins: "폐허", cave: "동굴",
  dungeon: "던전", prop: "소품", props: "소품", ground: "땅", grass: "풀밭", sand: "모래", snow: "눈", dirt: "흙",
};

function prefabThemeLabel(theme: string): string | null {
  if (/[가-힣]/.test(theme)) return theme;
  return PREFAB_THEME_LABELS[theme.trim().toLowerCase()] ?? null;
}

export function prefabChips(cards: readonly PrefabCard[]): readonly PrefabChip[] {
  const roles = new Map<string, number>();
  const themes = new Map<string, number>();
  for (const card of cards) {
    if (card.role) roles.set(card.role, (roles.get(card.role) ?? 0) + 1);
    for (const theme of card.themes) themes.set(theme, (themes.get(theme) ?? 0) + 1);
  }
  const chips: PrefabChip[] = [{ id: "all", label: "전체" }];
  const used = new Set<string>(["전체"]);
  for (const [role] of [...roles.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "ko"))) {
    const label = PREFAB_ROLE_LABELS[role] ?? prefabThemeLabel(role);
    if (!label || used.has(label)) continue;
    used.add(label);
    chips.push({ id: `role:${role}`, label });
  }
  const hangul = [...themes.entries()].filter(([theme]) => /[가-힣]/.test(theme));
  const themeSource = hangul.length > 0 ? hangul : [...themes.entries()];
  themeSource.sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "ko"));
  for (const [theme] of themeSource) {
    if (chips.length >= 13) break;
    const label = prefabThemeLabel(theme);
    // 화면 이름이 없거나 이미 같은 이름의 칩이 있으면 내놓지 않는다 — 「floor」 같은 원시 태그가 칩에 보이지 않게.
    if (!label || used.has(label)) continue;
    used.add(label);
    chips.push({ id: `theme:${theme}`, label });
  }
  return chips;
}

export function prefabMatchesChip(card: PrefabCard, chip: string): boolean {
  if (!chip || chip === "all") return true;
  if (chip.startsWith("role:")) return card.role === chip.slice(5);
  if (chip.startsWith("theme:")) return card.themes.includes(chip.slice(6));
  return true;
}

/** 브러시·낱장 타일이 함께 쓰는 용도. 메타데이터로 못 나누면 `special`(특수)이다. */
export const PALETTE_USE_CHIPS = [
  { id: "all", label: "전체" },
  { id: "earth", label: "풀·흙" },
  { id: "water", label: "물" },
  { id: "path", label: "길·바닥" },
  { id: "structure", label: "벽·지붕" },
  { id: "decor", label: "장식" },
  { id: "special", label: "특수" },
] as const;

export type PaletteUseId = (typeof PALETTE_USE_CHIPS)[number]["id"];
export type PaletteUseGroupId = Exclude<PaletteUseId, "all">;

const USE_LABEL: Readonly<Record<PaletteUseGroupId, string>> = {
  earth: "풀·흙",
  water: "물",
  path: "길·바닥",
  structure: "벽·지붕",
  decor: "장식",
  special: "특수",
};

export function paletteUseLabel(id: PaletteUseId): string {
  if (id === "all") return "전체";
  return USE_LABEL[id];
}

/**
 * 이름·역할·태그로 용도를 가른다. 타일셋마다 다른 낱말을 받아도 되고,
 * 어디에도 안 맞으면 특수(폴백)다.
 * 흙·모래·풀이 길과 함께 있으면 풀·흙이 이긴다(모랫길·흙길은 땅). 포석·판석·광장은 길이다.
 */
export function classifyPaletteUse(input: {
  readonly name?: string;
  readonly id?: string;
  readonly role?: string;
  readonly tags?: readonly string[];
}): PaletteUseGroupId {
  const role = (input.role ?? "").trim().toLowerCase();
  const tags = (input.tags ?? []).map((tag) => tag.toLowerCase());
  if (role === "water") return "water";
  if (role === "wall" || role === "roof" || role === "fence") return "structure";
  if (tags.some((tag) => tag === "wall" || tag === "roof" || tag === "brick" || tag === "ceiling" || tag === "fence")) return "structure";
  if (role === "stairs") return "special";
  if (role === "building" || role === "prop" || role === "object") return "decor";
  const short = shortPaletteName(input.name ?? "");
  const hay = `${short} ${input.id ?? ""} ${tags.join(" ")}`;
  // 「건물」「기물」 안의 물 글자는 물이 아니다. 물 태그인 칸만 물로 둔다.
  if (/기물|건물|소품/.test(short) && !tags.includes("water")) return "decor";
  // 벽·지붕·벽돌은 풀 이름에 붙어도 구조다. 「절벽」은 땅 가장자리라 풀·흙에 남긴다.
  if (/벽돌|brick|기와|지붕|roof|성벽|천장|ceiling|울타리|fence|담장/i.test(hay)) return "structure";
  if (/(?<!절)벽/.test(hay) || /\bwall\b/i.test(hay)) return "structure";
  if (/water|river|lake|sea|canal|lava|pond|shore|brook|stream|marsh|bog|surf|rapid|hotspring|onsen|mire|강|호수|바다|운하|연못|용암|호숫가|폭포|여울|습지|탁수|파도|급류|온천|마력샘|독늪|독물|(?<![건기])물/i.test(hay)) return "water";
  if (/돌밭|자갈밭|강변\s*자갈|river_gravel/i.test(hay)) return "earth";
  if (/포석|판석|광장|자갈|대리석|백대리석|marble|plaza|cobble|flagstone|gravel/i.test(hay)) return "path";
  if (role === "path" || role === "floor") return "path";
  if (/grass|ground|dirt|sand|soil|farm|yard|cliff|clover|moss|heath|ochre|mud|humus|limestone|moonflower|scorched|snow|miasma|풀|흙|잔디|모래|땅|경작|마당|들판|절벽|토끼풀|수풀|이끼|들풀|황토|적토|진흙|개펄|백사장|부엽토|낙엽|석회암|암반|푸른 달맞이꽃|꽃밭|전장|잿더미|만년설|눈밭|독기/i.test(hay)) return "earth";
  if (role === "terrain" || role === "ground") return "earth";
  if (/road|path|street|floor|paved|길|도로|바닥|마루/i.test(hay)) return "path";
  if (/tree|prop|decor|plant|flower|furniture|bench|sign|나무|숲|수풀|덤불|장식|소품|기물|꽃|가구|벤치/i.test(hay)) return "decor";
  return "special";
}

/** 「버들항 · 풀밭」, 「버들항 길 포석」처럼 칩셋 앞말을 뺀 짧은 이름. */
export function shortPaletteName(name: string): string {
  const parts = name.split(" · ").map((part) => part.trim()).filter((part) => part.length > 0);
  const body = parts.find((part) => part !== "버들항") ?? name.trim();
  const stripped = body
    .replace(/^버들항\s+/u, "")
    .replace(/\s*오토타일\b.*$/u, "")
    .replace(/\s+\d+×\d+$/u, "")
    .trim();
  return stripped || name.trim() || "타일";
}

export type BrushBadge = "auto" | "stamp";

export type BrushCard = {
  readonly id: string;
  readonly title: string;
  readonly subtitle: string;
  readonly badge: BrushBadge | null;
  readonly use: PaletteUseGroupId;
  readonly kind: "autotile" | "group" | "prefab";
  readonly paintTile: number;
  readonly terrain?: TerrainCard;
  readonly prefab?: PrefabCard;
};

const brushCache = new WeakMap<TilesetDef, { readonly token: string; readonly cards: readonly BrushCard[] }>();

export function paletteBrushCards(tileset: TilesetDef): readonly BrushCard[] {
  const token = catalogToken(tileset);
  const cached = brushCache.get(tileset);
  if (cached && cached.token === token) return cached.cards;
  const cards = buildBrushCards(tileset);
  brushCache.set(tileset, { token, cards });
  return cards;
}

export function brushMatchesUse(card: BrushCard, use: PaletteUseId): boolean {
  return use === "all" || card.use === use;
}

const tileUseCache = new WeakMap<TilesetDef, { readonly token: string; readonly groups: ReadonlyMap<PaletteUseGroupId, readonly number[]> }>();
const retiredTilesCache = new WeakMap<TilesetDef, { readonly token: string; readonly tiles: ReadonlySet<number> }>();

function retiredOnlyTiles(tileset: TilesetDef): ReadonlySet<number> {
  const token = `${catalogToken(tileset)}|${tileset.tileMeta?.length ?? 0}`;
  const cached = retiredTilesCache.get(tileset);
  if (cached && cached.token === token) return cached.tiles;
  const active = new Set<number>();
  for (const ag of autotileGroupsForTileset(tileset)) {
    for (const id of ag.memberTileIds) if (id >= 0) active.add(id);
  }
  for (const tg of tileset.tileGroups ?? []) {
    for (const id of tg.tileIds) if (id >= 0) active.add(id);
  }
  const retiredCandidates = new Set<number>();
  for (const kit of tileset.structureKits ?? []) {
    if (kit.kind !== "section") continue;
    const retired = isRetiredObject(tileset.id, kit.id);
    const bucket = retired ? retiredCandidates : active;
    for (const row of kit.rows) {
      for (const id of row.tiles) if (id >= 0) bucket.add(id);
      for (const id of row.upperTiles ?? []) if (id >= 0) bucket.add(id);
    }
  }
  const meta = tileset.tileMeta ?? [];
  const limit = Math.min(meta.length, tileset.count);
  for (let i = 0; i < limit; i += 1) {
    const m = meta[i];
    if (!m) continue;
    if (m.label === "빈 칸" || (m.tags ?? []).includes("retired")) retiredCandidates.add(i);
  }
  for (const id of active) retiredCandidates.delete(id);
  retiredTilesCache.set(tileset, { token, tiles: retiredCandidates });
  return retiredCandidates;
}

/** 낱장 타일을 용도별로 묶는다. 라벨이 없는 칸도 특수(또는 추정 용도)에 들어간다. */
export function paletteTilesByUse(tileset: TilesetDef): ReadonlyMap<PaletteUseGroupId, readonly number[]> {
  const token = `${catalogToken(tileset)}|${tileset.tileMeta?.length ?? 0}`;
  const cached = tileUseCache.get(tileset);
  if (cached && cached.token === token) return cached.groups;
  const hidden = retiredOnlyTiles(tileset);
  const buckets = new Map<PaletteUseGroupId, number[]>(PALETTE_USE_CHIPS.filter((chip) => chip.id !== "all").map((chip) => [chip.id as PaletteUseGroupId, []]));
  const meta = tileset.tileMeta;
  for (let index = 0; index < tileset.count; index += 1) {
    if (hidden.has(index)) continue;
    const item = meta?.[index];
    const use = classifyPaletteUse({
      name: item?.label,
      role: item?.role,
      tags: item?.tags,
      id: String(index),
    });
    buckets.get(use)?.push(index);
  }
  tileUseCache.set(tileset, { token, groups: buckets });
  return buckets;
}

export function tileShortLabel(tileset: TilesetDef, index: number): string {
  const label = tileset.tileMeta?.[index]?.label?.trim();
  if (label) return shortPaletteName(label);
  return `타일 ${index}`;
}

function buildBrushCards(tileset: TilesetDef): readonly BrushCard[] {
  const catalog = paletteCatalogFor(tileset);
  const forestId = pickForestKit(catalog.prefabs);
  const cards: BrushCard[] = [];
  for (const terrain of catalog.terrain) {
    cards.push(brushFromTerrain(terrain));
  }
  for (const prefab of catalog.prefabs) {
    cards.push(brushFromPrefab(prefab, prefab.id === forestId));
  }
  const labeled = uniqueBrushLabels(cards, forestId);
  labeled.sort((a, b) => brushRank(a, forestId) - brushRank(b, forestId) || a.title.localeCompare(b.title, "ko"));
  return labeled;
}

function brushFromTerrain(card: TerrainCard): BrushCard {
  const use = useFromTerrain(card);
  const short = shortPaletteName(card.name);
  const title = terrainBrushTitle(card.kind, use, short);
  return {
    id: card.id,
    title,
    subtitle: title === short ? paletteUseLabel(use) : short,
    badge: card.kind === "autotile" ? "auto" : null,
    use,
    kind: card.kind,
    paintTile: card.paintTile,
    terrain: card,
  };
}

function brushFromPrefab(card: PrefabCard, forest: boolean): BrushCard {
  const use = classifyPaletteUse({ name: card.name, id: card.id, role: card.role, tags: [...card.tags, ...card.themes] });
  const short = shortPaletteName(card.name);
  return {
    id: card.id,
    title: forest ? "숲 심기" : short,
    subtitle: forest ? "나무·덤불" : `${card.roleLabel} · ${card.width}×${card.height}`,
    badge: "stamp",
    use: forest ? "decor" : use,
    kind: "prefab",
    paintTile: card.paintTile,
    prefab: card,
  };
}

const BRUSH_LABEL_BY_ID: Readonly<Record<string, string>> = {
  "auto:beodeul_meadow_4x4": "풀밭 4×4",
  "group:beodeul:grass": "풀밭",
  "auto:beodeul_canal_lake_47": "강",
  "auto:beodeul_road_autotile": "포석길",
  "auto:beodeul_plaza_autotile": "광장",
  "auto:beodeul_water_clear_brook": "맑은 여울",
  "auto:beodeul_water_deep_sea": "깊은 바다",
  "auto:beodeul_water_jade_pond": "비취 연못",
  "auto:beodeul_water_marsh_bog": "늪지 물",
  "auto:beodeul_water_surf_foam": "해안 파도",
  "auto:beodeul_water_mountain_rapid": "계곡 급류",
  "auto:beodeul_water_hot_spring": "노천 온천",
  "auto:beodeul_water_starlight_mana": "별빛 샘물",
  "auto:beodeul_liquid_poison_mire": "독성 늪물",
  "auto:beodeul_liquid_molten_lava": "용암 불길",
  "auto:beodeul_lakeshore_grass": "호숫가 풀",
  "auto:beodeul_lakeshore_sand": "호숫가 모래",
  "auto:beodeul_grass_clover": "토끼풀밭",
  "auto:beodeul_grass_tall": "우거진 풀",
  "auto:beodeul_grass_moss": "이끼 풀밭",
  "auto:beodeul_grass_dry": "마른 풀밭",
  "auto:beodeul_grass_heath": "고원 들풀",
  "auto:beodeul_grass_blue_moonflower": "달맞이꽃밭",
  "auto:beodeul_grass_white_flower": "하얀 꽃밭",
  "auto:beodeul_ground_red_ochre": "적토 땅",
  "auto:beodeul_ground_wet_mud": "진흙 땅",
  "auto:beodeul_ground_beach_sand": "해변 모래",
  "auto:beodeul_ground_river_gravel": "자갈 돌밭",
  "auto:beodeul_ground_forest_humus": "낙엽 흙",
  "auto:beodeul_ground_limestone": "석회암 땅",
  "auto:beodeul_ground_elven_marble": "엘프 대리석",
  "auto:beodeul_ground_scorched_battle": "불탄 전장",
  "auto:beodeul_ground_northern_snow": "북부 눈밭",
  "auto:beodeul_ground_corrupt_miasma": "마족 독기땅",
  "auto:farmland": "마른 밭",
  "auto:farmland_watered": "물 대 밭",
  "auto:beodeul_farm_lane": "흙길",
  "auto:beodeul_yard_flag": "판석",
  "auto:beodeul_yard_cobble": "자갈",
  "auto:beodeul_yard_dirt": "다진 흙",
  "auto:beodeul_yard_flag_dirt": "흙 판석",
  "auto:beodeul_sand_autotile": "모래길",
  "auto:beodeul_ter_starlight_plaza": "별자리광장",
  "auto:beodeul_ter_archive_checker": "체커대리석",
  "auto:beodeul_ter_glowing_mycelium": "발광균사숲",
  "auto:beodeul_ter_labyrinth_moss_slab": "미궁이끼돌",
  "auto:beodeul_ter_carnivore_vine_turf": "식충덩굴밭",
  "auto:beodeul_ter_abyss_basalt_ledge": "대공동암반",
  "auto:beodeul_ter_abyss_flower_carpet": "심연꽃융단",
  "auto:beodeul_ter_trench_mud_track": "전장진흙길",
  "auto:beodeul_ter_citadel_ash_brick": "잿빛돌벽돌",
  "auto:beodeul_ter_misty_moor_heather": "보라억새밭",
  "auto:beodeul_ter_ancient_bronze_plate": "유적청동판",
  "auto:beodeul_ter_golden_cobble_road": "황금포석길",
  "auto:beodeul_ter_frost_tundra_scree": "빙하자갈밭",
  "auto:beodeul_ter_obsidian_altar_tile": "흑요석제단",
  "auto:beodeul_liquid_dungeon_canal": "미궁수로물",
  "auto:beodeul_liquid_acid_slime": "산성점액물",
  "auto:beodeul_liquid_moonlit_mirror": "달빛거울물",
  "auto:beodeul_liquid_crimson_eclipse": "붉은일식수",
};

const BRUSH_LABEL_MAX = 6;

function uniqueBrushLabels(cards: BrushCard[], forestId: string | null): BrushCard[] {
  const used = new Set<string>();
  const reserved = new Map<string, string>();
  const claim = (label: string): string => {
    const base = [...label].slice(0, BRUSH_LABEL_MAX).join("") || "타일";
    if (!used.has(base)) {
      used.add(base);
      return base;
    }
    for (let n = 2; n < cards.length + 2; n += 1) {
      const suffix = String(n);
      const stem = [...base].slice(0, Math.max(1, BRUSH_LABEL_MAX - suffix.length)).join("");
      const next = `${stem}${suffix}`;
      if (!used.has(next)) {
        used.add(next);
        return next;
      }
    }
    const fallback = `타일${used.size + 1}`;
    used.add(fallback);
    return fallback;
  };
  for (const card of cards) {
    const fixed = BRUSH_LABEL_BY_ID[card.id] ?? (card.id === forestId ? "숲" : "");
    if (fixed) reserved.set(card.id, claim(fixed));
  }
  return cards.map((card) => {
    const full = card.prefab?.name || card.terrain?.name || card.title;
    const label = reserved.get(card.id) ?? claim(compactBrushLabel(card.title));
    return { ...card, title: label, subtitle: full };
  });
}

function compactBrushLabel(raw: string): string {
  const words = raw
    .replace(/버들항/g, " ")
    .replace(/브러시|그리기|오토타일|심기/g, " ")
    .replace(/[()（）[\]「」]/g, " ")
    .replace(/[·—–:：/|,]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .split(" ")
    .filter((word) => word.length > 0 && !/^(마당|마을|던전|기물|실내|자연|야외|외곽)$/u.test(word));
  const picked = words.length <= 2 ? words : words.slice(-2);
  const label = picked.join(" ");
  if ([...label].length <= BRUSH_LABEL_MAX) return label || "타일";
  const last = picked[picked.length - 1] ?? label;
  return [...last].slice(0, BRUSH_LABEL_MAX).join("") || "타일";
}

function terrainBrushTitle(kind: TerrainCardKind, use: PaletteUseGroupId, short: string): string {
  if (short === "길 포석") return "포석 길";
  if (kind === "autotile" && use === "water" && /강|운하/.test(short)) return "강 그리기";
  if ((kind === "autotile" || kind === "group") && use === "earth" && short.length > 0 && short.length <= 8 && !/브러시|그리기/.test(short)) {
    return `${short} 브러시`;
  }
  return short;
}

function useFromTerrain(card: TerrainCard): PaletteUseGroupId {
  const fromName = classifyPaletteUse({ name: card.name, id: card.autotileGroupId ?? card.tileGroupId ?? card.id });
  if (fromName !== "special") return fromName;
  if (card.chip === "water") return "water";
  if (card.chip === "road") return "path";
  if (card.chip === "wall" || card.chip === "roof" || card.chip === "fence") return "structure";
  if (card.chip === "ground") return "earth";
  return "special";
}

function pickForestKit(cards: readonly PrefabCard[]): string | null {
  let best: { readonly id: string; readonly score: number } | null = null;
  for (const card of cards) {
    const tree = card.tags.includes("tree") || /나무|숲|수풀|덤불/.test(`${card.name} ${card.tags.join(" ")}`);
    if (!tree) continue;
    const area = Math.max(1, card.width) * Math.max(1, card.height);
    if (area < 4 || area > 30) continue;
    const score = Math.abs(area - 12);
    if (!best || score < best.score) best = { id: card.id, score };
  }
  return best?.id ?? null;
}

export type BrushPreview = {
  readonly columns: number;
  readonly tiles: readonly number[];
  /** 같은 칸의 윗그림. 없으면 -1. 풀 위의 꽃처럼 두 장을 겹친다. */
  readonly overlays: readonly number[];
  /** 같은 칸에 아래부터 얹는 그림. 숲은 수관이 여러 겹이다. */
  readonly stacks?: readonly (readonly number[])[];
};

const SCENE_W = 4;
const SCENE_H = 4;

const RIVER = [
  "........",
  "...WW...",
  "...WW...",
  ".WWWWWW.",
  ".WWWWWW.",
  "...WW...",
  "...WW...",
  "........",
];
const COBBLE = [".PP.", ".PP.", "PPPP", "...."];
const DIRT_LANE = ["....", "PPPP", "PPPP", "...."];
const SAND_PATH = ["P...", "PP..", ".PP.", "..PP"];
const SNOW_PATH = ["....", "....", "PPPP", "PPPP"];
const SHORE = ["WWWW", "WWWW", "WW..", "...."];
const YARD = ["PPPP", "PPPP", "PPPP", "PPPP"];
const FIELD = ["SSSS", "SSSS", "SSSS", "SSSS"];
const FIELD_WET = ["SSSS", "SSSS", "SSSS", "SSS."];
const TURF_PATCH = [".PPP", "PPPP", "PPP.", ".PP."];
const GROUND_PATCH = ["..PP", ".PPP", "PPPP", "PPP."];

/** 브러시 카드 윗면. 재료마다 다른 꼴이고, 숲은 수관이 칸을 채운다. */
export function brushPreviewMosaic(tileset: TilesetDef, card: BrushCard): BrushPreview {
  const ground = previewGroundTile(tileset, card.paintTile);
  if (card.title === "숲" && card.prefab) return forestScene(tileset, card.prefab.kit, ground);
  const terrain = card.terrain;
  if (terrain?.kind === "autotile" && terrain.autotileGroupId) {
    const group = tileset.autotileGroups?.find((item) => item.id === terrain.autotileGroupId);
    if (group) return autotileScene(tileset, card, group, ground);
  }
  if (card.prefab) return kitPortrait(card.prefab.kit, ground);
  if (card.use === "earth" || /풀밭|잔디/.test(card.title)) return grassScene(tileset, ground);
  return flatScene(card.paintTile);
}

function autotileScene(tileset: TilesetDef, card: BrushCard, group: AutotileGroup, ground: number): BrushPreview {
  const name = `${card.title} ${card.terrain?.name ?? ""} ${group.name} ${group.id}`;
  if (/경작|밭|farmland/i.test(name) && !/자갈|돌밭/i.test(name)) {
    return shapedAutotile(group, ground, /물\s*준|watered/i.test(name) ? FIELD_WET : FIELD);
  }
  if (group.id.startsWith("beodeul_grass_")) return shapedAutotile(group, ground, TURF_PATCH);
  if (group.id.startsWith("beodeul_ground_") || group.id.startsWith("beodeul_ter_")) return shapedAutotile(group, ground, GROUND_PATCH);
  if (/풀밭|잔디|grass/i.test(name) && !/호숫가|가장자리|물가/.test(name)) return grassScene(tileset, ground);
  if (/호숫가|물가|lakeshore|shore/i.test(name)) return shapedAutotile(group, ground, SHORE);
  if (card.use === "water" || /강|호수|운하|용암|늪|여울|바다|연못/.test(name)) return shapedAutotile(group, ground, RIVER);
  if (/모랫길|모래길|sand/i.test(name)) return shapedAutotile(group, ground, SAND_PATH);
  if (/흙길|lane/i.test(name)) return shapedAutotile(group, ground, DIRT_LANE);
  if (/눈길|snow/i.test(name)) return shapedAutotile(group, ground, SNOW_PATH);
  if (/마당|yard/i.test(name)) return shapedAutotile(group, ground, YARD);
  if (card.use === "path" || /길|포석|판석/.test(name)) return shapedAutotile(group, ground, COBBLE);
  return shapedAutotile(group, ground, FIELD);
}

function shapedAutotile(group: AutotileGroup, ground: number, rows: readonly string[]): BrushPreview {
  const columns = rows[0]?.length ?? SCENE_W;
  const on = rows.map((row) => [...row].map((ch) => ch !== "." && ch !== " "));
  const eight = group.variantMap["255"] !== undefined;
  const tiles: number[] = [];
  const overlays: number[] = [];
  for (let y = 0; y < on.length; y += 1) {
    for (let x = 0; x < columns; x += 1) {
      if (!on[y]?.[x]) tiles.push(ground);
      else {
        const mask = sceneMask(on, x, y, eight);
        const canonical = eight ? group.variantMap[String(canonicalAutotileMask8(mask))] : undefined;
        tiles.push(autotileVariantForMask(group, mask, x, y) ?? canonical ?? ground);
      }
      overlays.push(-1);
    }
  }
  return { columns, tiles, overlays };
}

function sceneMask(on: readonly (readonly boolean[])[], x: number, y: number, eight: boolean): number {
  const { N, E, S, W, NE, SE, SW, NW } = AUTOTILE_DIR;
  const hit = (dx: number, dy: number): boolean => Boolean(on[y + dy]?.[x + dx]);
  let mask = 0;
  if (hit(0, -1)) mask |= N;
  if (hit(1, 0)) mask |= E;
  if (hit(0, 1)) mask |= S;
  if (hit(-1, 0)) mask |= W;
  if (eight) {
    if (hit(1, -1)) mask |= NE;
    if (hit(1, 1)) mask |= SE;
    if (hit(-1, 1)) mask |= SW;
    if (hit(-1, -1)) mask |= NW;
  }
  return mask;
}

function grassScene(tileset: TilesetDef, ground: number): BrushPreview {
  const tiles = Array.from({ length: SCENE_W * SCENE_H }, () => ground);
  const overlays = Array.from({ length: tiles.length }, () => -1);
  const flowers = flowerDecals(tileset);
  const spots = [1, SCENE_W + 2, SCENE_W * 2 + 1];
  flowers.slice(0, spots.length).forEach((tile, index) => {
    const at = spots[index];
    if (at !== undefined && at < overlays.length) overlays[at] = tile;
  });
  return { columns: SCENE_W, tiles, overlays };
}

function forestScene(tileset: TilesetDef, kit: SectionStructureKitDef, ground: number): BrushPreview {
  const kits = forestTreeKits(tileset, kit);
  const columns = SCENE_W;
  const tiles = Array.from({ length: columns * SCENE_H }, () => ground);
  const overlays = Array.from({ length: tiles.length }, () => -1);
  const stacks = Array.from({ length: tiles.length }, () => [] as number[]);
  const spots: readonly (readonly [number, number])[] = [
    [0, -1], [2, -1],
    [-1, 0], [1, 0],
    [0, 1], [2, 1],
  ];
  spots.forEach(([x, y], index) => {
    stampStack(stacks, kits[index % kits.length] ?? kit, columns, x, y);
  });
  return { columns, tiles, overlays, stacks };
}

function stampStack(
  stacks: number[][],
  kit: SectionStructureKitDef,
  columns: number,
  originX: number,
  originY: number,
): void {
  const height = Math.max(1, kit.height || kit.rows.length);
  const width = Math.max(1, kit.width || kit.rows[0]?.tiles.length || 1);
  for (let y = 0; y < height; y += 1) {
    const row = kit.rows[y];
    for (let x = 0; x < width; x += 1) {
      const gx = originX + x;
      const gy = originY + y;
      if (gx < 0 || gy < 0 || gx >= columns) continue;
      const index = gy * columns + gx;
      const pile = stacks[index];
      if (!pile) continue;
      const upper = row?.upperTiles?.[x];
      const lower = row?.tiles[x];
      if (typeof lower === "number" && lower >= 0) pile.push(lower);
      if (typeof upper === "number" && upper >= 0) pile.push(upper);
    }
  }
}

function forestTreeKits(tileset: TilesetDef, primary: SectionStructureKitDef): readonly SectionStructureKitDef[] {
  const kits: SectionStructureKitDef[] = [];
  const seen = new Set<string>();
  const consider = (kit: SectionStructureKitDef): void => {
    if (seen.has(kit.id) || kits.length >= 4) return;
    if (kit.width < 2 || kit.width > 4 || kit.height < 3 || kit.height > 6) return;
    seen.add(kit.id);
    kits.push(kit);
  };
  consider(primary);
  for (const kit of tileset.structureKits ?? []) {
    if (kit.kind !== "section" || isRetiredObject(tileset.id, kit.id)) continue;
    if (!kit.id.startsWith("bd-tree-") && !kit.id.startsWith("wz-v2-nat-") && !kit.id.startsWith("wz-v4-nat-")) continue;
    consider(kit);
  }
  return kits.length > 0 ? kits : [primary];
}

function kitPortrait(kit: SectionStructureKitDef, ground: number): BrushPreview {
  const columns = SCENE_W;
  const tiles = Array.from({ length: columns * SCENE_H }, () => ground);
  const overlays = Array.from({ length: tiles.length }, () => -1);
  const width = Math.max(1, kit.width || kit.rows[0]?.tiles.length || 1);
  const height = Math.max(1, kit.height || kit.rows.length || 1);
  stampKit(tiles, overlays, kit, columns, Math.floor((columns - width) / 2), Math.max(0, Math.floor((SCENE_H - height) / 2)), ground);
  return { columns, tiles, overlays };
}

function stampKit(
  tiles: number[],
  overlays: number[],
  kit: PrefabCard["kit"],
  columns: number,
  originX: number,
  originY: number,
  ground: number,
): void {
  const height = Math.max(1, kit.height || kit.rows.length);
  const width = Math.max(1, kit.width || kit.rows[0]?.tiles.length || 1);
  for (let y = 0; y < height; y += 1) {
    const row = kit.rows[y];
    for (let x = 0; x < width; x += 1) {
      const gx = originX + x;
      const gy = originY + y;
      if (gx < 0 || gy < 0 || gx >= columns) continue;
      const index = gy * columns + gx;
      if (index >= tiles.length) continue;
      const upper = row?.upperTiles?.[x];
      const lower = row?.tiles[x];
      if (typeof upper === "number" && upper >= 0) {
        tiles[index] = typeof lower === "number" && lower >= 0 ? lower : ground;
        overlays[index] = upper;
      } else if (typeof lower === "number" && lower >= 0) {
        tiles[index] = lower;
      }
    }
  }
}

function flatScene(ground: number): BrushPreview {
  return {
    columns: SCENE_W,
    tiles: Array.from({ length: SCENE_W * SCENE_H }, () => ground),
    overlays: Array.from({ length: SCENE_W * SCENE_H }, () => -1),
  };
}

function previewGroundTile(tileset: TilesetDef, fallback: number): number {
  const id = grassIds(tileset)[0];
  return typeof id === "number" ? id : fallback;
}

const grassIdCache = new WeakMap<TilesetDef, readonly number[]>();

function grassIds(tileset: TilesetDef): readonly number[] {
  const cached = grassIdCache.get(tileset);
  if (cached) return cached;
  const grass = tileset.tileGroups?.find((group) => /풀밭|grass/i.test(`${group.name ?? ""} ${group.id}`));
  const ids = (grass?.tileIds ?? []).filter((tile) => tile >= 0).slice(0, 4);
  grassIdCache.set(tileset, ids);
  return ids;
}

const flowerCache = new WeakMap<TilesetDef, readonly number[]>();

function flowerDecals(tileset: TilesetDef): readonly number[] {
  const cached = flowerCache.get(tileset);
  if (cached) return cached;
  const decals: number[] = [];
  const meta = tileset.tileMeta ?? [];
  const limit = Math.min(meta.length, tileset.count);
  for (let index = 0; index < limit && decals.length < 3; index += 1) {
    const item = meta[index];
    if (!item || !(item.tags ?? []).includes("decal")) continue;
    const blob = `${item.label ?? ""} ${(item.tags ?? []).join(" ")}`;
    if (/던전|실내|기물|화단|창|수레|이랑/.test(blob)) continue;
    if (/들꽃|꽃 무더기|꽃무더기/.test(blob)) decals.push(index);
  }
  flowerCache.set(tileset, decals);
  return decals;
}

/** 낱장 탭에 기본으로 꺼내는 재료 수. 변형 칸은 접어 둔다. */
const MATERIAL_CAP: Readonly<Record<PaletteUseGroupId, number>> = {
  earth: 6,
  water: 3,
  path: 4,
  structure: 6,
  decor: 6,
  special: 4,
};

export type MaterialRep = {
  readonly index: number;
  readonly label: string;
  readonly variants: readonly number[];
};

const MATERIAL_NOISE = /던전|실내|천장|마계|용암|피라미드|해안|산속|심층|마법탑/;

/** 같은 재료의 변형을 하나로 묶고, 무리에서 대표 칸만 남긴다. */
export function representativeMaterials(tileset: TilesetDef, use: PaletteUseGroupId): readonly MaterialRep[] {
  const ids = paletteTilesByUse(tileset).get(use) ?? [];
  const groups = new Map<string, number[]>();
  for (const index of ids) {
    const label = tileShortLabel(tileset, index);
    if (label.startsWith("타일 ")) continue;
    const key = materialKey(label);
    if (!key || MATERIAL_NOISE.test(key) || MATERIAL_NOISE.test(label)) continue;
    const list = groups.get(key);
    if (list) list.push(index);
    else groups.set(key, [index]);
  }
  const ranked = [...groups.entries()].map(([key, variants]) => {
    const index = pickBaseTile(tileset, variants, key);
    return { key, index, variants, score: materialScore(key, use) };
  });
  ranked.sort((a, b) => b.score - a.score || a.key.localeCompare(b.key, "ko"));
  const cap = MATERIAL_CAP[use];
  const preferred = ranked.filter((item) => item.score >= 20);
  const extra = preferred.length >= cap ? [] : ranked.filter((item) => item.score < 20).slice(0, cap - preferred.length);
  const kept = [...preferred, ...extra].slice(0, cap);
  return kept.map((item) => ({
    index: item.index,
    label: item.key,
    variants: item.variants.filter((id) => id !== item.index).slice(0, 8),
  }));
}

function materialKey(label: string): string {
  const cleaned = label
    .replace(/[()（）]/g, " ")
    .replace(/가장자리|모서리|외곽|몸통|사방|그림자|이어짐|오토타일|테두리|속칸|조각|\d+\s*[x×]\s*\d+|\d+\s*,\s*\d+|결\s*\d+/gi, " ")
    .replace(/\s+/g, " ")
    .trim();
  return cleaned;
}

function pickBaseTile(tileset: TilesetDef, variants: readonly number[], key: string): number {
  let best = variants[0] ?? 0;
  let bestScore = -1;
  for (const index of variants) {
    const label = tileShortLabel(tileset, index);
    let score = label === key ? 50 : 0;
    score += Math.max(0, 24 - label.length);
    if (/몸통|속/.test(label)) score += 10;
    if (/가장자리|모서리|외곽/.test(label)) score -= 8;
    if (score > bestScore) {
      best = index;
      bestScore = score;
    }
  }
  return best;
}

function materialScore(key: string, use: PaletteUseGroupId): number {
  const core: Record<PaletteUseGroupId, RegExp> = {
    earth: /풀|흙|모래|절벽|잔디|마당/,
    water: /물|강|호수|운하|연못/,
    path: /포석|판석|자갈|광장|길|도로/,
    structure: /벽|지붕|벽돌|성벽|울타리|담/,
    decor: /나무|숲|꽃|덤불|벤치|등/,
    special: /./,
  };
  let score = 40 - Math.min(key.length, 24);
  if (MATERIAL_NOISE.test(key)) score -= 100;
  if (core[use].test(key)) score += 50;
  else score -= 40;
  if (use === "earth" && /풀밭/.test(key)) score += 24;
  if (use === "earth" && /모래길|다진|흙/.test(key)) score += 12;
  if (use === "water" && key === "물") score += 24;
  if (use === "water" && /강/.test(key)) score += 16;
  if (use === "path" && /포석|판석/.test(key)) score += 16;
  return score;
}

const V3_BRUSH_LEAD: Readonly<Record<string, number>> = {
  "auto:beodeul_water_clear_brook": 3.15,
  "auto:beodeul_water_deep_sea": 3.20,
  "auto:beodeul_water_jade_pond": 3.25,
  "auto:beodeul_water_marsh_bog": 3.30,
  "auto:beodeul_water_surf_foam": 3.35,
  "auto:beodeul_water_mountain_rapid": 3.40,
  "auto:beodeul_water_hot_spring": 3.45,
  "auto:beodeul_water_starlight_mana": 3.50,
  "auto:beodeul_liquid_poison_mire": 3.55,
  "auto:beodeul_liquid_molten_lava": 3.60,
  "auto:beodeul_grass_blue_moonflower": 4.05,
  "auto:beodeul_grass_white_flower": 4.10,
  "auto:beodeul_grass_clover": 4.15,
  "auto:beodeul_grass_tall": 4.20,
  "auto:beodeul_grass_moss": 4.25,
  "auto:beodeul_grass_dry": 4.30,
  "auto:beodeul_grass_heath": 4.35,
  "auto:beodeul_ground_elven_marble": 5.05,
  "auto:beodeul_ground_beach_sand": 5.10,
  "auto:beodeul_ground_red_ochre": 5.15,
  "auto:beodeul_ground_wet_mud": 5.20,
  "auto:beodeul_ground_scorched_battle": 5.25,
  "auto:beodeul_ground_river_gravel": 5.30,
  "auto:beodeul_ground_forest_humus": 5.35,
  "auto:beodeul_ground_limestone": 5.40,
  "auto:beodeul_ground_northern_snow": 5.45,
  "auto:beodeul_ground_corrupt_miasma": 5.50,
};

function brushRank(card: BrushCard, forestId: string | null): number {
  const dungeon = /던전|dungeon/.test(`${card.subtitle} ${card.id}`);
  const lead = card.id === "auto:beodeul_meadow_4x4" ? 0
    : card.id === "group:beodeul:grass" ? 0.5
    : card.id === "auto:beodeul_canal_lake_47" ? 1
    : card.id === "auto:beodeul_road_autotile" ? 2
    : card.id === "auto:beodeul_plaza_autotile" ? 2.5
    : card.id === forestId ? 3
    : V3_BRUSH_LEAD[card.id] !== undefined ? V3_BRUSH_LEAD[card.id]!
    : card.kind === "autotile" ? 10
    : card.kind === "group" ? 16
    : 24;
  return lead + (dungeon ? 40 : 0);
}

/**
 * 검색은 지형 카드 → 그 밖의 묶음 → 프리팹 → 낱칸 순이다.
 * 낱칸 색인은 첫 검색에서만 만들고, 라벨·태그가 있는 칸만 담는다.
 */
export function searchPaletteCatalog(tileset: TilesetDef, query: string): CatalogSearchResult {
  const tokens = query.trim().toLowerCase().split(/\s+/u).filter((token) => token.length > 0);
  const empty: CatalogSearchResult = {
    terrain: [], groups: [], prefabs: [], tiles: [],
    terrainTotal: 0, groupTotal: 0, prefabTotal: 0, tileTotal: 0,
  };
  if (tokens.length === 0) return empty;
  const catalog = paletteCatalogFor(tileset);
  const terrain = rank(catalog.terrain.map((card) => ({
    kind: "terrain" as const, card, score: scoreBlob(card.searchBlob, card.name, tokens),
  })));
  const groups = rank(catalog.otherGroups.map((card) => ({
    kind: "group" as const, card, score: scoreBlob(card.searchBlob, card.name, tokens),
  })));
  const prefabs = rank(catalog.prefabs.map((card) => ({
    kind: "prefab" as const, card, score: scoreBlob(card.searchBlob, card.name, tokens),
  })));
  const tiles = rank(tileSearchEntries(tileset).map((entry) => ({
    kind: "tile" as const, index: entry.index, label: entry.label, score: scoreBlob(entry.blob, entry.label, tokens),
  })));
  return {
    terrain: terrain.slice(0, SEARCH_CAP),
    groups: groups.slice(0, SEARCH_CAP),
    prefabs: prefabs.slice(0, SEARCH_CAP),
    tiles: tiles.slice(0, SEARCH_CAP),
    terrainTotal: terrain.length,
    groupTotal: groups.length,
    prefabTotal: prefabs.length,
    tileTotal: tiles.length,
  };
}

/** 프리팹 썸네일. 큰 킷은 가운데 쪽으로 최대 5×4칸만 뽑는다. 윗칸이 있으면 그 칸을 보여 준다. */
export function prefabThumbTiles(kit: SectionStructureKitDef, tileCount: number): { readonly columns: number; readonly tiles: readonly number[] } {
  const width = Math.max(1, kit.width || kit.rows[0]?.tiles.length || 1);
  const height = Math.max(1, kit.height || kit.rows.length || 1);
  const cols = Math.min(5, width);
  const rows = Math.min(4, height);
  const tiles: number[] = [];
  for (let row = 0; row < rows; row += 1) {
    const srcY = Math.min(height - 1, Math.floor(((row + 0.5) * height) / rows));
    const rowDef = kit.rows[srcY];
    for (let col = 0; col < cols; col += 1) {
      const srcX = Math.min(width - 1, Math.floor(((col + 0.5) * width) / cols));
      const upper = rowDef?.upperTiles?.[srcX];
      const lower = rowDef?.tiles[srcX];
      const picked = inRange(upper, tileCount) ? upper! : lower;
      tiles.push(inRange(picked, tileCount) ? picked! : -1);
    }
  }
  return { columns: cols, tiles };
}

function buildPaletteCatalog(tileset: TilesetDef): PaletteCatalog {
  const autotiles = autotileGroupsForTileset(tileset);
  const memberIds = new Set<number>();
  for (const group of autotiles) for (const id of group.memberTileIds) memberIds.add(id);
  const terrain: TerrainCard[] = [];
  const seenTiles = new Set<number>();
  for (const group of autotiles) {
    const paintTile = autotilePaintTile(group);
    if (!inRange(paintTile, tileset.count)) continue;
    const card = terrainCardFromAutotile(tileset, group, paintTile);
    terrain.push(card);
    seenTiles.add(paintTile);
  }
  const otherGroups: GroupSearchCard[] = [];
  for (const group of tileset.tileGroups ?? []) {
    const paintTile = firstInRange(group.tileIds, tileset.count);
    if (paintTile === undefined) continue;
    if (isTerrainLikeGroup(group)) {
      if (overlapsAutotile(group.tileIds, memberIds)) continue;
      terrain.push(terrainCardFromGroup(tileset, group, paintTile));
      seenTiles.add(paintTile);
      continue;
    }
    otherGroups.push({
      id: group.id,
      name: group.name?.trim() || group.id,
      paintTile,
      role: String(group.role),
      searchBlob: groupBlob(tileset, group, paintTile),
    });
  }
  const prefabs: PrefabCard[] = [];
  for (const kit of tileset.structureKits ?? []) {
    if (kit.kind !== "section" || isRetiredObject(tileset.id, kit.id)) continue;
    const paintTile = firstKitTile(kit, tileset.count);
    if (paintTile === undefined) continue;
    prefabs.push(prefabCard(kit, paintTile));
  }
  return { terrain, prefabs, otherGroups };
}

function terrainCardFromAutotile(tileset: TilesetDef, group: AutotileGroup, paintTile: number): TerrainCard {
  const name = group.name?.trim() || group.id;
  const chip = classifyTerrainChip(name, group.id, "", sampleTags(tileset, group.memberTileIds));
  return {
    id: `auto:${group.id}`,
    kind: "autotile",
    name,
    chip,
    paintTile,
    layer: autotileGroupLayer(group),
    memberCount: group.memberTileIds.length,
    autotileGroupId: group.id,
    searchBlob: `${name} ${group.id} ${chip} autotile 오토타일 ${sampleTags(tileset, group.memberTileIds).join(" ")}`.toLowerCase(),
  };
}

function terrainCardFromGroup(tileset: TilesetDef, group: TileGroupMetadata, paintTile: number): TerrainCard {
  const name = group.name?.trim() || group.id;
  const role = String(group.role);
  const chip = classifyTerrainChip(name, group.id, role, sampleTags(tileset, group.tileIds));
  return {
    id: `group:${group.id}`,
    kind: "group",
    name,
    chip,
    paintTile,
    layer: group.defaultLayer === "upper" ? "upper" : "lower",
    memberCount: group.tileIds.length,
    tileGroupId: group.id,
    searchBlob: groupBlob(tileset, group, paintTile),
  };
}

function prefabCard(kit: SectionStructureKitDef, paintTile: number): PrefabCard {
  const name = kit.name?.trim() || kit.ai?.description?.trim() || kit.id;
  const role = kit.ai?.role ? String(kit.ai.role) : "";
  const themes = kit.ai?.themes ?? [];
  const tags = kit.ai?.tags ?? [];
  return {
    id: kit.id,
    name,
    role,
    roleLabel: role ? (PREFAB_ROLE_LABELS[role] ?? role) : "프리팹",
    themes,
    tags,
    width: kit.width,
    height: kit.height,
    paintTile,
    kit,
    searchBlob: [name, kit.id, role, kit.ai?.description ?? "", kit.ai?.interiorRole ?? "", ...themes, ...tags].join(" ").toLowerCase(),
  };
}

function groupBlob(tileset: TilesetDef, group: TileGroupMetadata, paintTile: number): string {
  return [
    group.name, group.id, String(group.role), group.description, String(paintTile),
    ...sampleTags(tileset, group.tileIds),
  ].join(" ").toLowerCase();
}

const CHIP_RULES: readonly { readonly id: Exclude<TerrainChipId, "all">; readonly roles: readonly string[]; readonly pattern: RegExp }[] = [
  { id: "fence", roles: ["fence"], pattern: /fence|울타리|난간|울짱/i },
  { id: "roof", roles: ["roof"], pattern: /roof|기와|지붕/i },
  { id: "water", roles: ["water"], pattern: /water|river|lake|sea|canal|lava|pond|물|강|호수|바다|운하|연못|해자|용암/i },
  { id: "wall", roles: ["wall"], pattern: /wall|cliff|성벽|담장|돌담|벽|축대|절벽/i },
  { id: "road", roles: ["path"], pattern: /road|path|street|길|가로|골목|포석|판석/i },
  { id: "ground", roles: ["terrain", "ground"], pattern: /grass|ground|dirt|sand|snow|soil|floor|plaza|yard|terrain|땅|잔디|흙|모래|눈|마당|바닥|광장|밭|논/i },
];

export function classifyTerrainChip(name: string, id: string, role: string, tags: readonly string[]): Exclude<TerrainChipId, "all"> {
  const haystack = `${name} ${id} ${tags.join(" ")}`;
  for (const rule of CHIP_RULES) {
    if (rule.roles.includes(role) || rule.pattern.test(haystack)) return rule.id;
  }
  return "ground";
}

function isTerrainLikeGroup(group: TileGroupMetadata): boolean {
  if (TERRAIN_ROLES.has(String(group.role))) return true;
  const kind = group.patternGrammar?.kind;
  return kind === "autotile_3x3" || kind === "animated_terrain";
}

function overlapsAutotile(tileIds: readonly number[], members: ReadonlySet<number>): boolean {
  let seen = 0;
  let inside = 0;
  for (const id of tileIds) {
    if (id < 0) continue;
    seen += 1;
    if (members.has(id)) inside += 1;
  }
  return seen > 0 && inside * 2 >= seen;
}

function sampleTags(tileset: TilesetDef, tileIds: readonly number[]): string[] {
  const tags: string[] = [];
  for (const id of tileIds) {
    if (tags.length >= 8) break;
    const meta = tileset.tileMeta?.[id];
    if (!meta) continue;
    if (meta.role) tags.push(meta.role);
    for (const tag of meta.tags ?? []) {
      tags.push(tag);
      if (tags.length >= 8) break;
    }
  }
  return tags;
}

function firstKitTile(kit: SectionStructureKitDef, tileCount: number): number | undefined {
  for (const row of kit.rows) {
    for (const tile of row.upperTiles ?? []) if (inRange(tile, tileCount)) return tile;
    for (const tile of row.tiles) if (inRange(tile, tileCount)) return tile;
  }
  return undefined;
}

function firstInRange(tileIds: readonly number[], tileCount: number): number | undefined {
  for (const id of tileIds) if (inRange(id, tileCount)) return id;
  return undefined;
}

function inRange(tile: number | undefined, tileCount: number): tile is number {
  return typeof tile === "number" && tile >= 0 && tile < tileCount;
}

function fnvMix(hash: number, value: number): number {
  return Math.imul((hash ^ value) >>> 0, 0x01000193) >>> 0;
}

function fnvMixStr(hash: number, text: string | undefined): number {
  let h = fnvMix(hash, text ? text.length : 0);
  if (!text) return h;
  for (let i = 0; i < text.length; i += 1) {
    h = fnvMix(h, text.charCodeAt(i));
  }
  return h;
}

const storeOwnedCatalogTokens = new WeakMap<TilesetDef, string>();
const liveStoreCatalogTokenCache = new WeakMap<TilesetDef, { readonly lineage: number; readonly generation: number; readonly token: string }>();

function catalogToken(tileset: TilesetDef): string {
  // 불변/스토어 소유 타일셋은 제자리 수정 금지(projectClone 계약) — 27,648칸 FNV 해싱을 매 호출 반복하지 않는다.
  const immutable = isStoreOwnedEntry(tileset) || Object.isFrozen(tileset) || isFreshBundledTileset(tileset);
  if (immutable) {
    const cached = storeOwnedCatalogTokens.get(tileset);
    if (cached !== undefined) return cached;
  }
  const liveCurrent = store.getCurrent()?.tilesets?.[tileset.id] === tileset;
  const storeVer = liveCurrent ? store.getVersionToken() : null;
  if (storeVer) {
    const liveCached = liveStoreCatalogTokenCache.get(tileset);
    if (liveCached && liveCached.lineage === storeVer.lineage && liveCached.generation === storeVer.generation) {
      return liveCached.token;
    }
  }
  let sig = 0x811c9dc5;
  sig = fnvMixStr(sig, tileset.id);
  sig = fnvMix(sig, tileset.count);
  for (const ag of tileset.autotileGroups ?? []) {
    sig = fnvMixStr(sig, ag.id);
    sig = fnvMix(sig, ag.memberTileIds.length);
    for (const id of ag.memberTileIds) sig = fnvMix(sig, id + 2);
  }
  for (const tg of tileset.tileGroups ?? []) {
    sig = fnvMixStr(sig, tg.id);
    sig = fnvMix(sig, tg.tileIds.length);
    for (const id of tg.tileIds) sig = fnvMix(sig, id + 2);
  }
  for (const kit of tileset.structureKits ?? []) {
    sig = fnvMixStr(sig, kit.id);
    sig = fnvMixStr(sig, kit.kind);
    if (kit.kind === "section") {
      sig = fnvMix(sig, kit.rows.length);
      for (const row of kit.rows) {
        sig = fnvMix(sig, row.tiles.length);
        for (const id of row.tiles) sig = fnvMix(sig, id + 2);
        const upper = row.upperTiles ?? [];
        sig = fnvMix(sig, upper.length);
        for (const id of upper) sig = fnvMix(sig, id + 2);
      }
    }
  }
  const meta = tileset.tileMeta ?? [];
  const metaLen = Math.min(meta.length, tileset.count);
  sig = fnvMix(sig, meta.length);
  for (let i = 0; i < metaLen; i += 1) {
    const m = meta[i];
    if (!m) {
      sig = fnvMix(sig, 0);
      continue;
    }
    sig = fnvMixStr(sig, m.label);
    sig = fnvMixStr(sig, m.role);
    const tags = m.tags;
    sig = fnvMix(sig, tags ? tags.length : 0);
    if (tags) {
      for (const tag of tags) sig = fnvMixStr(sig, tag);
    }
  }
  const token = [
    tileset.count,
    tileset.autotileGroups?.length ?? 0,
    tileset.tileGroups?.length ?? 0,
    tileset.structureKits?.length ?? 0,
    meta.length,
    sig.toString(16),
  ].join("|");
  if (immutable) storeOwnedCatalogTokens.set(tileset, token);
  if (storeVer) liveStoreCatalogTokenCache.set(tileset, { lineage: storeVer.lineage, generation: storeVer.generation, token });
  return token;
}

function scoreBlob(blob: string, label: string, tokens: readonly string[]): number | null {
  const name = label.toLowerCase();
  let score = 0;
  for (const token of tokens) {
    if (!blob.includes(token) && !name.includes(token)) return null;
    if (name === token) score += 100;
    else if (name.startsWith(token)) score += 70;
    else if (name.includes(token)) score += 50;
    else score += 20;
  }
  return score;
}

function rank<T extends { readonly score: number | null }>(items: readonly T[]): (T & { readonly score: number })[] {
  return items.filter((item): item is T & { readonly score: number } => item.score !== null)
    .sort((a, b) => b.score - a.score);
}

function tileSearchEntries(tileset: TilesetDef): readonly TileSearchEntry[] {
  const token = catalogToken(tileset);
  const cached = tileIndexCache.get(tileset);
  if (cached && cached.token === token) return cached.entries;
  const hidden = retiredOnlyTiles(tileset);
  const entries: TileSearchEntry[] = [];
  const meta = tileset.tileMeta;
  if (Array.isArray(meta)) {
    const limit = Math.min(meta.length, tileset.count);
    for (let index = 0; index < limit; index += 1) {
      if (hidden.has(index)) continue;
      const item = meta[index];
      if (!item) continue;
      const label = item.label?.trim() ?? "";
      const tags = item.tags?.join(" ") ?? "";
      const role = item.role ?? "";
      if (!label && !tags && !role) continue;
      entries.push({
        index,
        label: label || `타일 ${index}`,
        blob: `${index} ${label} ${tags} ${role} ${item.description ?? ""}`.toLowerCase(),
      });
    }
  }
  tileIndexCache.set(tileset, { token, entries });
  return entries;
}
