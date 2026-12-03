/**
 * 다국어 간판(Multilingual Signboard) 정본 해석기 및 1:1 픽셀아트 파시아 합성기.
 *
 * 설계 원칙 (`방식 1` — 픽토그램 기본 본체 + `parts.sign` 슬롯 + 플레이어 언어별 덧씌우기):
 * 1. 건물 기본 스프라이트는 언어 중립 픽토그램 엠블럼만 내장하고 `parts: [{ kind: "sign", dx, dy, w, h }]` 슬롯을 갖는다.
 * 2. 런타임(`PlayScene`)과 편집기(`EditScene`)는 플레이어·편집기 표시 언어(`ko`·`en`·`ja`·`zh`)에 맞춰:
 *    - 맵에 도장 찍힌 건물(`lowerTiles`/`upperTiles`)의 `parts.sign` 슬롯, 또는
 *    - 4층(`upperOverlayTiles`)에 이미 찍힌 `*-sign-*` 오버레이 타일을 자동 감지하고,
 *    - 해당 언어의 타일 오버레이 키트(`overlayKits[locale]`)가 있으면 그대로 쓰고,
 *    - 없거나 커스텀 상호명(`@sign:...`)이 지정된 경우 장르별 잠금 팔레트·이진 알파(`alpha ∈ {0, 255}`)·순흑 금지(`#000000` 0px)를
 *      지키는 1:1 도트 파시아 플레이트 캔버스를 합성해 덧씌운다.
 */
import rawCatalog from "@/assets/multilingualSignboards.json" with { type: "json" };
import { matchSupportedLocale, SUPPORTED_LOCALES, type SupportedLocale } from "@/i18n/locale";
import { layerTileAt } from "./mapLayers";
import type { GameEvent, GameMap, SectionStructureKitDef, TilesetDef } from "./types";

export type SignboardThemeStyle =
  | "farm_wood"
  | "hunter_steel"
  | "occult_grime"
  | "murim_lacquer"
  | "wasteland_rust"
  | "sky_aether"
  | "prehistoric_totem"
  | "nordic_timber"
  | "sengoku_noren"
  | "pirate_driftwood"
  | "cyberpunk_neon"
  | "steampunk_brass"
  | "wizarding_gilt"
  | "campus_modern"
  | "sf_holo"
  | "desert_sandstone"
  | "gothic_wrought";

export type SignboardEmblemKind =
  | "sword"
  | "shield"
  | "mug"
  | "herb"
  | "emerald_cross"
  | "book"
  | "gear"
  | "wheat"
  | "anchor"
  | "crystal"
  | "lantern"
  | "scroll"
  | "star"
  | "bell"
  | "anvil"
  | "coin"
  | "bowl"
  | "potion"
  | "ward"
  | "key";

export interface MultilingualSignboardEntry {
  readonly kitId: string;
  readonly tilesetId: string;
  readonly partId: string;
  readonly dx: number;
  readonly dy: number;
  readonly w: number;
  readonly h: number;
  readonly style: SignboardThemeStyle;
  readonly emblem: SignboardEmblemKind;
  readonly labels: Readonly<Record<SupportedLocale, string>>;
  readonly overlayKits?: Partial<Record<SupportedLocale, string>>;
}

export interface ResolvedSignboardPlacement {
  readonly kitId: string;
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly locale: SupportedLocale;
  readonly label: string;
  readonly style: SignboardThemeStyle;
  readonly emblem: SignboardEmblemKind;
  /** 타일 시트에 해당 언어용 `sign_overlay` 키트가 구워져 있고 커스텀 문구가 아닐 때 칸 행렬. */
  readonly overlayTileGrid?: readonly (readonly number[])[];
  /** 이미 4층(`upperOverlayTiles`)에 구형/타언어 간판 타일이 찍혀 있어 덮어써야 하는지 여부. */
  readonly coversExistingOverlay: boolean;
}

type Rgb = readonly [number, number, number];

interface SignboardStylePalette {
  readonly outline: Rgb;
  readonly frameLight: Rgb;
  readonly frameDark: Rgb;
  readonly boardTop: Rgb;
  readonly boardBottom: Rgb;
  readonly rivet: Rgb;
  readonly textMain: Rgb;
  readonly textShadow: Rgb;
  readonly emblemMain: Rgb;
  readonly emblemAccent: Rgb;
}

// 모든 색상은 장르 잠금 팔레트 안의 비순흑(`#000000` 제외) RGB 만 사용한다.
const STYLE_PALETTES: Readonly<Record<SignboardThemeStyle, SignboardStylePalette>> = {
  farm_wood: {
    outline: [29, 21, 30],
    frameLight: [181, 134, 92],
    frameDark: [108, 72, 52],
    boardTop: [55, 41, 51],
    boardBottom: [42, 30, 39],
    rivet: [232, 200, 144],
    textMain: [241, 243, 245],
    textShadow: [20, 18, 31],
    emblemMain: [160, 220, 160],
    emblemAccent: [239, 236, 200],
  },
  hunter_steel: {
    outline: [14, 20, 30],
    frameLight: [142, 158, 178],
    frameDark: [52, 64, 82],
    boardTop: [24, 34, 54],
    boardBottom: [16, 24, 40],
    rivet: [160, 192, 224],
    textMain: [234, 242, 251],
    textShadow: [14, 16, 48],
    emblemMain: [164, 220, 192],
    emblemAccent: [160, 192, 224],
  },
  occult_grime: {
    outline: [15, 23, 35],
    frameLight: [115, 108, 104],
    frameDark: [53, 41, 52],
    boardTop: [36, 43, 53],
    boardBottom: [25, 31, 41],
    rivet: [230, 207, 175],
    textMain: [238, 235, 212],
    textShadow: [14, 20, 30],
    emblemMain: [160, 220, 160],
    emblemAccent: [227, 155, 159],
  },
  murim_lacquer: {
    outline: [20, 18, 31],
    frameLight: [208, 120, 80],
    frameDark: [118, 36, 48],
    boardTop: [36, 20, 42],
    boardBottom: [24, 15, 30],
    rivet: [232, 200, 144],
    textMain: [240, 216, 152],
    textShadow: [19, 13, 19],
    emblemMain: [232, 200, 144],
    emblemAccent: [228, 155, 153],
  },
  wasteland_rust: {
    outline: [22, 20, 28],
    frameLight: [176, 112, 74],
    frameDark: [96, 56, 44],
    boardTop: [52, 46, 48],
    boardBottom: [38, 33, 36],
    rivet: [216, 188, 122],
    textMain: [239, 232, 194],
    textShadow: [20, 18, 26],
    emblemMain: [232, 186, 108],
    emblemAccent: [164, 220, 192],
  },
  sky_aether: {
    outline: [22, 32, 56],
    frameLight: [218, 226, 238],
    frameDark: [122, 142, 174],
    boardTop: [34, 54, 96],
    boardBottom: [24, 38, 72],
    rivet: [238, 214, 148],
    textMain: [247, 250, 255],
    textShadow: [16, 24, 48],
    emblemMain: [164, 224, 236],
    emblemAccent: [238, 214, 148],
  },
  prehistoric_totem: {
    outline: [24, 17, 22],
    frameLight: [168, 124, 88],
    frameDark: [92, 60, 44],
    boardTop: [58, 38, 34],
    boardBottom: [42, 27, 26],
    rivet: [226, 218, 196],
    textMain: [238, 232, 208],
    textShadow: [20, 14, 18],
    emblemMain: [232, 180, 112],
    emblemAccent: [168, 216, 152],
  },
  nordic_timber: {
    outline: [18, 22, 34],
    frameLight: [148, 162, 184],
    frameDark: [68, 54, 58],
    boardTop: [40, 32, 42],
    boardBottom: [28, 22, 32],
    rivet: [210, 224, 240],
    textMain: [236, 244, 252],
    textShadow: [16, 18, 28],
    emblemMain: [172, 216, 242],
    emblemAccent: [236, 204, 144],
  },
  sengoku_noren: {
    outline: [18, 20, 32],
    frameLight: [164, 132, 98],
    frameDark: [74, 54, 48],
    boardTop: [28, 38, 72],
    boardBottom: [20, 28, 54],
    rivet: [228, 208, 164],
    textMain: [244, 242, 234],
    textShadow: [15, 18, 30],
    emblemMain: [234, 198, 138],
    emblemAccent: [224, 142, 142],
  },
  pirate_driftwood: {
    outline: [22, 18, 28],
    frameLight: [162, 132, 98],
    frameDark: [84, 62, 50],
    boardTop: [46, 36, 42],
    boardBottom: [32, 25, 32],
    rivet: [232, 196, 124],
    textMain: [244, 236, 208],
    textShadow: [18, 14, 22],
    emblemMain: [236, 204, 128],
    emblemAccent: [142, 216, 208],
  },
  cyberpunk_neon: {
    outline: [14, 18, 34],
    frameLight: [92, 224, 236],
    frameDark: [188, 72, 164],
    boardTop: [20, 22, 46],
    boardBottom: [14, 16, 34],
    rivet: [244, 124, 208],
    textMain: [184, 248, 252],
    textShadow: [28, 16, 48],
    emblemMain: [248, 132, 212],
    emblemAccent: [108, 236, 244],
  },
  steampunk_brass: {
    outline: [22, 18, 28],
    frameLight: [216, 178, 108],
    frameDark: [118, 84, 52],
    boardTop: [54, 28, 38],
    boardBottom: [38, 20, 30],
    rivet: [240, 212, 144],
    textMain: [246, 234, 196],
    textShadow: [20, 14, 22],
    emblemMain: [138, 212, 192],
    emblemAccent: [240, 204, 128],
  },
  wizarding_gilt: {
    outline: [20, 16, 32],
    frameLight: [218, 184, 112],
    frameDark: [108, 78, 52],
    boardTop: [42, 30, 56],
    boardBottom: [28, 20, 40],
    rivet: [244, 218, 148],
    textMain: [248, 238, 204],
    textShadow: [18, 14, 28],
    emblemMain: [244, 214, 136],
    emblemAccent: [156, 224, 196],
  },
  campus_modern: {
    outline: [22, 28, 42],
    frameLight: [198, 208, 222],
    frameDark: [98, 112, 132],
    boardTop: [34, 52, 84],
    boardBottom: [24, 38, 64],
    rivet: [224, 232, 242],
    textMain: [246, 250, 255],
    textShadow: [16, 24, 42],
    emblemMain: [168, 220, 192],
    emblemAccent: [238, 216, 152],
  },
  sf_holo: {
    outline: [14, 22, 38],
    frameLight: [124, 218, 238],
    frameDark: [48, 96, 128],
    boardTop: [18, 36, 62],
    boardBottom: [14, 26, 46],
    rivet: [172, 240, 250],
    textMain: [228, 250, 255],
    textShadow: [12, 20, 38],
    emblemMain: [144, 236, 212],
    emblemAccent: [168, 224, 252],
  },
  desert_sandstone: {
    outline: [32, 22, 26],
    frameLight: [218, 186, 136],
    frameDark: [138, 102, 68],
    boardTop: [36, 64, 104],
    boardBottom: [26, 46, 78],
    rivet: [240, 208, 132],
    textMain: [248, 238, 206],
    textShadow: [22, 18, 30],
    emblemMain: [242, 204, 124],
    emblemAccent: [144, 218, 204],
  },
  gothic_wrought: {
    outline: [18, 16, 28],
    frameLight: [154, 152, 172],
    frameDark: [68, 64, 84],
    boardTop: [38, 26, 46],
    boardBottom: [26, 18, 34],
    rivet: [212, 208, 226],
    textMain: [238, 236, 246],
    textShadow: [16, 12, 24],
    emblemMain: [218, 148, 162],
    emblemAccent: [224, 220, 236],
  },
};

// 7x7 1:1 픽셀 엠블럼 도트 ('.' = 투명, '1' = 주색상, '2' = 보조 액센트)
const EMBLEM_7X7: Readonly<Record<SignboardEmblemKind, readonly string[]>> = {
  emerald_cross: [
    "..111..",
    "..121..",
    "1112111",
    "1222221",
    "1112111",
    "..121..",
    "..111..",
  ],
  sword: [
    ".....11",
    "....121",
    "...121.",
    ".1.11..",
    "..21...",
    ".12.1..",
    "1......",
  ],
  shield: [
    "1111111",
    "1221221",
    "1211121",
    "1221221",
    ".12221.",
    "..121..",
    "...1...",
  ],
  mug: [
    ".2222..",
    "11111..",
    "1222111",
    "12121.1",
    "1212111",
    "12221..",
    ".111...",
  ],
  herb: [
    "...1...",
    ".11111.",
    "1121211",
    ".11211.",
    "..121..",
    "...2...",
    "..222..",
  ],
  book: [
    "111.111",
    "1211121",
    "1221221",
    "1211121",
    "1221221",
    "1111111",
    "..111..",
  ],
  gear: [
    "..1.1..",
    ".11111.",
    "1122211",
    ".12.21.",
    "1122211",
    ".11111.",
    "..1.1..",
  ],
  wheat: [
    "...2...",
    ".2.1.2.",
    "..212..",
    ".2.1.2.",
    "..212..",
    "...1...",
    "...1...",
  ],
  anchor: [
    "..111..",
    "...1...",
    ".11111.",
    "...1...",
    "1..1..1",
    "1111111",
    "..111..",
  ],
  crystal: [
    "...1...",
    "..121..",
    ".12221.",
    "1221221",
    ".12221.",
    "..121..",
    "...1...",
  ],
  lantern: [
    "..222..",
    ".11111.",
    "1221221",
    "1222221",
    "1221221",
    ".11111.",
    "...2...",
  ],
  scroll: [
    "2111112",
    ".12221.",
    ".12121.",
    ".12221.",
    ".12121.",
    ".12221.",
    "2111112",
  ],
  star: [
    "...1...",
    "..121..",
    "1122211",
    ".12221.",
    ".12.21.",
    "11...11",
    ".......",
  ],
  bell: [
    "..222..",
    ".11111.",
    ".12221.",
    "1122211",
    "1111111",
    "...2...",
    ".......",
  ],
  anvil: [
    ".......",
    "111111.",
    ".122211",
    "..1111.",
    "..121..",
    ".11111.",
    "1111111",
  ],
  coin: [
    ".11111.",
    "1222221",
    "1211121",
    "1212121",
    "1211121",
    "1222221",
    ".11111.",
  ],
  bowl: [
    ".2...2.",
    "..2.2..",
    "1111111",
    "1222221",
    ".12221.",
    "..111..",
    ".11111.",
  ],
  potion: [
    "..222..",
    "...1...",
    "..111..",
    ".12221.",
    "1221221",
    "1222221",
    ".11111.",
  ],
  ward: [
    ".11111.",
    ".12121.",
    ".11211.",
    ".12121.",
    ".12221.",
    ".12121.",
    ".11111.",
  ],
  key: [
    ".111...",
    "12.21..",
    ".111...",
    "..1....",
    "..111..",
    "..1....",
    "..11...",
  ],
};

const ENTRIES = (rawCatalog as unknown as { readonly entries: readonly MultilingualSignboardEntry[] }).entries;

const ENTRY_BY_KIT_ID = new Map<string, MultilingualSignboardEntry>();
const ENTRY_BY_OVERLAY_KIT_ID = new Map<string, MultilingualSignboardEntry>();
for (const entry of ENTRIES) {
  ENTRY_BY_KIT_ID.set(entry.kitId, entry);
  for (const loc of SUPPORTED_LOCALES) {
    const ovId = entry.overlayKits?.[loc];
    if (ovId) ENTRY_BY_OVERLAY_KIT_ID.set(ovId, entry);
  }
}

export function multilingualSignboardForKit(kitId: string): MultilingualSignboardEntry | undefined {
  return ENTRY_BY_KIT_ID.get(kitId);
}

export function allMultilingualSignboardEntries(): readonly MultilingualSignboardEntry[] {
  return ENTRIES;
}

interface IndexedKitMatcher {
  readonly kit: SectionStructureKitDef;
  readonly entry: MultilingualSignboardEntry;
  readonly anchorDx: number;
  readonly anchorDy: number;
  readonly anchorTile: number;
  readonly anchorLayer: "lower" | "upper";
  readonly checkCells: readonly {
    readonly dx: number;
    readonly dy: number;
    readonly tile: number;
    readonly layer: "lower" | "upper";
  }[];
}

interface IndexedOverlayMatcher {
  readonly kit: SectionStructureKitDef;
  readonly entry: MultilingualSignboardEntry;
  readonly firstTile: number;
  readonly grid: readonly (readonly number[])[];
}

interface CachedTilesetSignIndex {
  readonly byLowerAnchor: ReadonlyMap<number, readonly IndexedKitMatcher[]>;
  readonly byUpperAnchor: ReadonlyMap<number, readonly IndexedKitMatcher[]>;
  readonly overlayByFirstTile: ReadonlyMap<number, readonly IndexedOverlayMatcher[]>;
  readonly kitGridById: ReadonlyMap<string, readonly (readonly number[])[]>;
}

const tilesetSignIndexCache = new WeakMap<object, CachedTilesetSignIndex>();

function extractKitTileGrid(kit: SectionStructureKitDef): readonly (readonly number[])[] {
  const rows: number[][] = [];
  for (let ry = 0; ry < kit.height; ry += 1) {
    const row = kit.rows[ry];
    const line: number[] = [];
    for (let rx = 0; rx < kit.width; rx += 1) {
      const up = row?.upperTiles?.[rx] ?? -1;
      const lo = row?.tiles?.[rx] ?? -1;
      line.push(up >= 0 ? up : lo);
    }
    rows.push(line);
  }
  return rows;
}

function getTilesetSignIndex(tileset: TilesetDef): CachedTilesetSignIndex {
  const cached = tilesetSignIndexCache.get(tileset);
  if (cached) return cached;

  const kits = tileset.structureKits ?? [];
  const tileFrequency = new Map<number, number>();
  const kitGridById = new Map<string, readonly (readonly number[])[]>();

  for (const kit of kits) {
    for (const row of kit.rows ?? []) {
      for (const arr of [row.tiles, row.upperTiles]) {
        for (const t of arr ?? []) {
          if (typeof t === "number" && t >= 0) {
            tileFrequency.set(t, (tileFrequency.get(t) ?? 0) + 1);
          }
        }
      }
    }
  }

  const byLowerAnchor = new Map<number, IndexedKitMatcher[]>();
  const byUpperAnchor = new Map<number, IndexedKitMatcher[]>();
  const overlayByFirstTile = new Map<number, IndexedOverlayMatcher[]>();

  for (const kit of kits) {
    if (kit.id.includes("-sign-") || ENTRY_BY_OVERLAY_KIT_ID.has(kit.id)) {
      const grid = extractKitTileGrid(kit);
      kitGridById.set(kit.id, grid);
      const entry = ENTRY_BY_OVERLAY_KIT_ID.get(kit.id);
      const firstTile = grid[0]?.[0] ?? -1;
      if (entry && firstTile >= 0) {
        const list = overlayByFirstTile.get(firstTile) ?? [];
        list.push({ kit, entry, firstTile, grid });
        overlayByFirstTile.set(firstTile, list);
      }
      continue;
    }

    const signPart = (kit.parts ?? []).find((p) => p.kind === "sign");
    const catalogEntry = ENTRY_BY_KIT_ID.get(kit.id);
    if (!signPart && !catalogEntry) continue;

    const entry: MultilingualSignboardEntry = catalogEntry ?? {
      kitId: kit.id,
      tilesetId: tileset.id,
      partId: signPart!.id,
      dx: signPart!.dx,
      dy: signPart!.dy,
      w: Math.max(1, signPart!.w || 1),
      h: Math.max(1, signPart!.h || 1),
      style: "farm_wood",
      emblem: "star",
      labels: {
        ko: (kit.name ?? kit.id).slice(0, 6),
        en: kit.id.replace(/^[a-z0-9]+-(?:f18-|w12-|v\d+-)?(?:bld-)?/iu, "").replace(/-/gu, " ").toUpperCase().slice(0, 12),
        ja: (kit.name ?? kit.id).slice(0, 6),
        zh: (kit.name ?? kit.id).slice(0, 6),
      },
    };

    const checkCells: { dx: number; dy: number; tile: number; layer: "lower" | "upper" }[] = [];
    for (let ry = 0; ry < kit.height; ry += 1) {
      const row = kit.rows[ry];
      for (let rx = 0; rx < kit.width; rx += 1) {
        const lo = row?.tiles?.[rx] ?? -1;
        const up = row?.upperTiles?.[rx] ?? -1;
        // 간판 칸 자체는 오버레이에 덮일 수 있으므로 본체 매칭에는 간판 밖의 칸을 우선한다.
        const inSign =
          rx >= entry.dx && rx < entry.dx + entry.w && ry >= entry.dy && ry < entry.dy + entry.h;
        if (lo >= 0 && !inSign) checkCells.push({ dx: rx, dy: ry, tile: lo, layer: "lower" });
        else if (up >= 0 && !inSign) checkCells.push({ dx: rx, dy: ry, tile: up, layer: "upper" });
      }
    }
    if (checkCells.length === 0) continue;

    // 가장 희귀한(유일한) 타일 ID를 앵커로 골라 오탐과 탐색 비용을 O(1)에 가깝게 줄인다.
    let best = checkCells[0]!;
    let bestFreq = tileFrequency.get(best.tile) ?? 999999;
    for (const c of checkCells) {
      const freq = tileFrequency.get(c.tile) ?? 999999;
      if (freq < bestFreq) {
        best = c;
        bestFreq = freq;
      }
    }

    // 검증 샘플(최대 8칸)로 빠른 매칭 수행
    const step = Math.max(1, Math.floor(checkCells.length / 8));
    const sampled = checkCells.filter((_, idx) => idx % step === 0).slice(0, 8);

    const matcher: IndexedKitMatcher = {
      kit,
      entry,
      anchorDx: best.dx,
      anchorDy: best.dy,
      anchorTile: best.tile,
      anchorLayer: best.layer,
      checkCells: sampled,
    };
    const targetMap = best.layer === "lower" ? byLowerAnchor : byUpperAnchor;
    const bucket = targetMap.get(best.tile) ?? [];
    bucket.push(matcher);
    targetMap.set(best.tile, bucket);
  }

  const built: CachedTilesetSignIndex = {
    byLowerAnchor,
    byUpperAnchor,
    overlayByFirstTile,
    kitGridById,
  };
  tilesetSignIndexCache.set(tileset, built);
  return built;
}

const CUSTOM_SIGN_RE = /@sign(?:\.([a-z]{2}))?\s*:\s*([^\n|]+?)(?=\s+@sign(?:\.[a-z]{2})?\s*:|[\n|]|$)/giu;

/**
 * 건물 문·간판 근처 이벤트 이름/노트에 `@sign:상호명` 또는 `@sign.en:SHOP NAME` 지시가 있으면 읽는다.
 */
function resolveCustomEventSignLabel(
  events: readonly GameEvent[] | undefined,
  bx: number,
  by: number,
  bw: number,
  bh: number,
  locale: SupportedLocale,
): string | null {
  if (!events || events.length === 0) return null;
  for (const ev of events) {
    if (ev.x < bx - 1 || ev.x > bx + bw || ev.y < by || ev.y > by + bh + 1) continue;
    const sources: string[] = [];
    if (typeof ev.name === "string" && ev.name.includes("@sign")) sources.push(ev.name);
    const note = (ev as { readonly note?: string }).note;
    if (typeof note === "string" && note.includes("@sign")) sources.push(note);
    if (sources.length === 0) continue;

    let fallbackAny: string | null = null;
    for (const src of sources) {
      CUSTOM_SIGN_RE.lastIndex = 0;
      let match: RegExpExecArray | null;
      while ((match = CUSTOM_SIGN_RE.exec(src)) !== null) {
        const tagLoc = match[1] ? matchSupportedLocale(match[1]) : null;
        const text = (match[2] ?? "").trim();
        if (!text) continue;
        if (tagLoc === locale) return text;
        if (!tagLoc && !fallbackAny) fallbackAny = text;
      }
    }
    if (fallbackAny) return fallbackAny;
  }
  return null;
}

/**
 * 맵에 찍힌 모든 다국어 간판 대상 위치를 검출한다.
 */
export function detectMapSignboardPlacements(
  map: Pick<GameMap, "width" | "height" | "lowerTiles" | "upperTiles" | "lowerOverlayTiles" | "upperOverlayTiles" | "events">,
  tileset: TilesetDef | undefined,
  locale: SupportedLocale,
): ResolvedSignboardPlacement[] {
  if (!tileset || map.width <= 0 || map.height <= 0) return [];
  const index = getTilesetSignIndex(tileset);
  if (
    index.byLowerAnchor.size === 0
    && index.byUpperAnchor.size === 0
    && index.overlayByFirstTile.size === 0
  ) {
    return [];
  }

  const W = map.width;
  const H = map.height;
  const placements: ResolvedSignboardPlacement[] = [];
  const occupiedSlots = new Set<string>();

  // 1. 4층(`upperOverlayTiles`) 또는 3층(`upperTiles`)에 명시적으로 찍힌 `*-sign-*` 오버레이 키트 먼저 탐지
  if (index.overlayByFirstTile.size > 0) {
    for (let y = 0; y < H; y += 1) {
      for (let x = 0; x < W; x += 1) {
        const cellIdx = y * W + x;
        const l4 = layerTileAt(map as GameMap, 4, cellIdx);
        const l3 = map.upperTiles[cellIdx] ?? -1;
        for (const candidateTile of [l4, l3]) {
          if (candidateTile < 0) continue;
          const matchers = index.overlayByFirstTile.get(candidateTile);
          if (!matchers) continue;
          for (const m of matchers) {
            if (x + m.kit.width > W || y + m.kit.height > H) continue;
            let matchesAll = true;
            for (let ry = 0; ry < m.kit.height && matchesAll; ry += 1) {
              for (let rx = 0; rx < m.kit.width; rx += 1) {
                const expected = m.grid[ry]?.[rx] ?? -1;
                if (expected < 0) continue;
                const cIdx = (y + ry) * W + (x + rx);
                const actual4 = layerTileAt(map as GameMap, 4, cIdx);
                const actual3 = map.upperTiles[cIdx] ?? -1;
                if (actual4 !== expected && actual3 !== expected) {
                  matchesAll = false;
                  break;
                }
              }
            }
            if (!matchesAll) continue;
            const slotKey = `${x},${y},${m.kit.width},${m.kit.height}`;
            if (occupiedSlots.has(slotKey)) continue;
            occupiedSlots.add(slotKey);

            const custom = resolveCustomEventSignLabel(map.events, x - m.entry.dx, y - m.entry.dy, m.kit.width + 2, m.kit.height + 3, locale);
            const label = custom ?? m.entry.labels[locale] ?? m.entry.labels.ko;
            const targetOvKitId = !custom ? m.entry.overlayKits?.[locale] : undefined;
            const overlayTileGrid = targetOvKitId ? index.kitGridById.get(targetOvKitId) : undefined;
            // 이미 찍힌 간판이 현재 언어의 타일 키트 그 자체이고 커스텀 문구도 아니면 덧그릴 필요 없음!
            if (targetOvKitId === m.kit.id && !custom) continue;

            placements.push({
              kitId: m.entry.kitId,
              x,
              y,
              w: m.kit.width,
              h: m.kit.height,
              locale,
              label,
              style: m.entry.style,
              emblem: m.entry.emblem,
              ...(overlayTileGrid ? { overlayTileGrid } : {}),
              coversExistingOverlay: true,
            });
          }
        }
      }
    }
  }

  // 2. 기본 건물(`parts.sign` 보유) 본체 매칭
  const matchedOrigins = new Set<string>();
  const tryMatchers = (matchers: readonly IndexedKitMatcher[] | undefined, ax: number, ay: number): void => {
    if (!matchers) return;
    for (const m of matchers) {
      const bx = ax - m.anchorDx;
      const by = ay - m.anchorDy;
      if (bx < 0 || by < 0 || bx + m.kit.width > W || by + m.kit.height > H) continue;
      const originKey = `${m.kit.id}@${bx},${by}`;
      if (matchedOrigins.has(originKey)) continue;

      let hits = 0;
      for (const c of m.checkCells) {
        const idx = (by + c.dy) * W + (bx + c.dx);
        const actual = c.layer === "lower" ? (map.lowerTiles[idx] ?? -1) : (map.upperTiles[idx] ?? -1);
        if (actual === c.tile) hits += 1;
      }
      if (hits < Math.ceil(m.checkCells.length * 0.75)) continue;
      matchedOrigins.add(originKey);

      const sx = bx + m.entry.dx;
      const sy = by + m.entry.dy;
      const sw = m.entry.w;
      const sh = m.entry.h;
      if (sx < 0 || sy < 0 || sx + sw > W || sy + sh > H) continue;
      const slotKey = `${sx},${sy},${sw},${sh}`;
      if (occupiedSlots.has(slotKey)) continue;

      // 사용자가 수동으로 4층에 다른 장식 타일을 칠해 둔 경우 존중해 건너뛴다.
      let hasManualLayer4 = false;
      for (let ry = 0; ry < sh && !hasManualLayer4; ry += 1) {
        for (let rx = 0; rx < sw; rx += 1) {
          if (layerTileAt(map as GameMap, 4, (sy + ry) * W + (sx + rx)) >= 0) {
            hasManualLayer4 = true;
            break;
          }
        }
      }
      if (hasManualLayer4) continue;
      occupiedSlots.add(slotKey);

      const custom = resolveCustomEventSignLabel(map.events, bx, by, m.kit.width, m.kit.height, locale);
      const label = custom ?? m.entry.labels[locale] ?? m.entry.labels.ko;
      const targetOvKitId = !custom ? m.entry.overlayKits?.[locale] : undefined;
      const overlayTileGrid = targetOvKitId ? index.kitGridById.get(targetOvKitId) : undefined;

      placements.push({
        kitId: m.entry.kitId,
        x: sx,
        y: sy,
        w: sw,
        h: sh,
        locale,
        label,
        style: m.entry.style,
        emblem: m.entry.emblem,
        ...(overlayTileGrid ? { overlayTileGrid } : {}),
        coversExistingOverlay: false,
      });
    }
  };

  for (let y = 0; y < H; y += 1) {
    const rowOff = y * W;
    for (let x = 0; x < W; x += 1) {
      const idx = rowOff + x;
      const lo = map.lowerTiles[idx] ?? -1;
      if (lo >= 0) tryMatchers(index.byLowerAnchor.get(lo), x, y);
      const up = map.upperTiles[idx] ?? -1;
      if (up >= 0) tryMatchers(index.byUpperAnchor.get(up), x, y);
    }
  }

  return placements;
}

function setPixel(
  data: Uint8ClampedArray,
  width: number,
  height: number,
  x: number,
  y: number,
  rgb: Rgb,
): void {
  if (x < 0 || y < 0 || x >= width || y >= height) return;
  const off = (y * width + x) * 4;
  // 순흑(#000000) 방지 안전장치
  const r = rgb[0] === 0 && rgb[1] === 0 && rgb[2] === 0 ? 14 : rgb[0];
  const g = rgb[0] === 0 && rgb[1] === 0 && rgb[2] === 0 ? 18 : rgb[1];
  const b = rgb[0] === 0 && rgb[1] === 0 && rgb[2] === 0 ? 28 : rgb[2];
  data[off] = r;
  data[off + 1] = g;
  data[off + 2] = b;
  data[off + 3] = 255;
}

/**
 * 오프스크린 HTMLCanvasElement 에 1:1 도트 간판 플레이트(이진 알파, 잠금 색상, 엠블럼 + 1px 그림자 픽셀 글리프)를 그린다.
 */
export function createSignboardPlateCanvas(
  spec: Pick<ResolvedSignboardPlacement, "w" | "h" | "label" | "style" | "emblem" | "locale">,
): HTMLCanvasElement | null {
  if (typeof document === "undefined") return null;
  const pw = Math.max(16, spec.w * 16);
  const ph = Math.max(16, spec.h * 16);
  const canvas = document.createElement("canvas");
  canvas.width = pw;
  canvas.height = ph;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  if (!ctx) return null;

  const pal = STYLE_PALETTES[spec.style] ?? STYLE_PALETTES.farm_wood;
  const outImg = ctx.createImageData(pw, ph);
  const buf = outImg.data;

  // 파시아 세로 여백: 1칸(16px) 높이면 y=2..13 (12px 높이 파시아, 위아래 2px 건물 벽면 노출)
  const padX = 1;
  const padY = ph <= 16 ? 2 : 2;
  const x0 = padX;
  const x1 = pw - 1 - padX;
  const y0 = padY;
  const y1 = ph - 1 - padY;

  // 1. 재질 고유색 외곽선(모서리 1px 챔퍼로 픽셀아트 조형감 부여) + 2단 베벨 프레임 + 내부 보드
  for (let y = y0; y <= y1; y += 1) {
    for (let x = x0; x <= x1; x += 1) {
      const isCorner = (x === x0 || x === x1) && (y === y0 || y === y1);
      if (isCorner) continue;
      const onOuter =
        x === x0 || x === x1 || y === y0 || y === y1
        || ((x === x0 + 1 || x === x1 - 1) && (y === y0 + 1 || y === y1 - 1));
      if (onOuter) {
        setPixel(buf, pw, ph, x, y, pal.outline);
      } else if (y === y0 + 1 || x === x0 + 1) {
        setPixel(buf, pw, ph, x, y, pal.frameLight);
      } else if (y === y1 - 1 || x === x1 - 1) {
        setPixel(buf, pw, ph, x, y, pal.frameDark);
      } else {
        const midY = (y0 + y1) >> 1;
        setPixel(buf, pw, ph, x, y, y <= midY ? pal.boardTop : pal.boardBottom);
      }
    }
  }

  // 모서리 리벳/장식 스터드 4점
  setPixel(buf, pw, ph, x0 + 2, y0 + 2, pal.rivet);
  setPixel(buf, pw, ph, x1 - 2, y0 + 2, pal.rivet);
  setPixel(buf, pw, ph, x0 + 2, y1 - 2, pal.rivet);
  setPixel(buf, pw, ph, x1 - 2, y1 - 2, pal.rivet);

  // 하단 1px 접지/처마 그림자 림
  if (y1 + 1 < ph) {
    for (let x = x0 + 1; x <= x1 - 1; x += 1) {
      setPixel(buf, pw, ph, x, y1 + 1, pal.outline);
    }
  }

  // 2. 좌측 7x7 픽셀아트 엠블럼 (폭 3칸 = 48px 이상일 때 배치)
  const showEmblem = pw >= 48;
  let textLeft = x0 + 3;
  const textRight = x1 - 3;
  if (showEmblem) {
    const grid = EMBLEM_7X7[spec.emblem] ?? EMBLEM_7X7.star;
    const ex0 = x0 + 4;
    const ey0 = Math.floor((y0 + y1 + 1 - 7) / 2);
    for (let ry = 0; ry < 7; ry += 1) {
      const line = grid[ry] ?? "";
      for (let rx = 0; rx < 7; rx += 1) {
        const ch = line[rx];
        if (ch === "1") {
          setPixel(buf, pw, ph, ex0 + rx + 1, ey0 + ry + 1, pal.textShadow);
          setPixel(buf, pw, ph, ex0 + rx, ey0 + ry, pal.emblemMain);
        } else if (ch === "2") {
          setPixel(buf, pw, ph, ex0 + rx + 1, ey0 + ry + 1, pal.textShadow);
          setPixel(buf, pw, ph, ex0 + rx, ey0 + ry, pal.emblemAccent);
        }
      }
    }
    // 엠블럼과 상호명 사이 1px 세로 구분점
    const sepX = ex0 + 8;
    for (let sy = y0 + 3; sy <= y1 - 3; sy += 2) {
      setPixel(buf, pw, ph, sepX, sy, pal.frameDark);
    }
    textLeft = sepX + 2;
  }

  // 3. 텍스트를 별도 스크래치 캔버스에 그린 뒤 알파 임계값(binary threshold)으로 100% 또렷한 도트 화소로 양자화!
  const availW = Math.max(8, textRight - textLeft + 1);
  const availH = Math.max(8, y1 - y0 - 3);
  const textCanvas = document.createElement("canvas");
  textCanvas.width = availW;
  textCanvas.height = availH;
  const tctx = textCanvas.getContext("2d", { willReadFrequently: true });
  if (tctx && spec.label.trim()) {
    const isAscii = /^[\x20-\x7E]+$/u.test(spec.label);
    const fontPx = availH >= 12 ? (isAscii ? 8 : 9) : (isAscii ? 7 : 8);
    const fontStack =
      spec.locale === "ja"
        ? `"DotGothic16", "MS Gothic", "Hiragino Kaku Gothic ProN", "Noto Sans CJK JP", monospace`
        : spec.locale === "zh"
          ? `"Zpix", "SimSun", "PingFang SC", "Noto Sans CJK SC", monospace`
          : `"Galmuri9", "DungGeunMo", "Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans CJK KR", monospace`;
    tctx.clearRect(0, 0, availW, availH);
    tctx.fillStyle = "#ffffff";
    tctx.textBaseline = "middle";
    tctx.textAlign = "center";
    tctx.font = `700 ${fontPx}px ${fontStack}`;
    tctx.fillText(spec.label.trim(), Math.floor(availW / 2), Math.ceil(availH / 2), availW - 1);

    const tData = tctx.getImageData(0, 0, availW, availH).data;
    const ty0 = Math.floor((y0 + y1 + 1 - availH) / 2);
    const threshold = isAscii ? 95 : 105;

    // 먼저 +1,+1 1px 도트 그림자 패스
    for (let ry = 0; ry < availH; ry += 1) {
      for (let rx = 0; rx < availW; rx += 1) {
        const a = tData[(ry * availW + rx) * 4 + 3] ?? 0;
        if (a >= threshold) {
          const dx = textLeft + rx + 1;
          const dy = ty0 + ry + 1;
          if (dx <= textRight && dy <= y1 - 2) {
            setPixel(buf, pw, ph, dx, dy, pal.textShadow);
          }
        }
      }
    }
    // 본문 도트 글리프 패스
    for (let ry = 0; ry < availH; ry += 1) {
      for (let rx = 0; rx < availW; rx += 1) {
        const a = tData[(ry * availW + rx) * 4 + 3] ?? 0;
        if (a >= threshold) {
          setPixel(buf, pw, ph, textLeft + rx, ty0 + ry, pal.textMain);
        }
      }
    }
  }

  ctx.putImageData(outImg, 0, 0);
  return canvas;
}

export function signboardTextureKey(
  tilesetId: string,
  placement: Pick<ResolvedSignboardPlacement, "kitId" | "w" | "h" | "locale" | "label" | "style" | "emblem">,
): string {
  let hash = 2166136261;
  const raw = `${placement.style}|${placement.emblem}|${placement.w}x${placement.h}|${placement.locale}|${placement.label}`;
  for (let i = 0; i < raw.length; i += 1) {
    hash ^= raw.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  return `__oprn_sign_v1:${tilesetId}:${placement.kitId}:${placement.locale}:${(hash >>> 0).toString(16)}`;
}
