// 공용 오브젝트 찍기(stamp_object)와 공용 목록 한 줄 읽기(get_spatial_design 의 공용 id 분기).
// 목록은 sharedDesignCatalog.ts(공용 오브젝트 카탈로그 + 프로젝트 킷). 장소 안 킷은 그 장소 원본을 prepare 에서 불러 온다.
import { canMove, isPassable } from "@/project/collision";
import { eventRequiresPassableTile } from "@/project/eventPlacementRecovery";
import { checkKitPlacement, checkReliefPlacement } from "@/project/kitPlacementRules";
import { footprintFromUpper, footprintRefusal, overlappedObjects } from "@/project/objectFootprint";
import { offPurposeProps } from "@/ai/v2/place/roomPurpose";
import { isRetiredInteriorTileset, retiredInteriorMessage } from "@/project/retiredInteriorTilesets";
import { regionReferenceScene, preloadRegionReferenceScene, type RegionReferenceScene } from "@/project/regionReferenceImport";
import { installStampAssets, stampPattern, translateTiles, type StampPattern } from "@/project/objectStamp";
import { readTileset } from "@/project/lazyTilesetRead";
import { formatNonEntrancePartsNote, resolveKitParts } from "@/project/kitSemantics";
import { appendStructurePlacement, captureStructureTiles, structureRectFitsMap } from "@/project/structurePlacements";
import type { GameMap, Project, StructureKitDef, TilesetDef } from "@/project/types";
import { BEODEUL_NATURE, createBeodeulNatureTileset } from "@/project/defaults/beodeulNature";
import beodeulTreeShadowsCatalog from "@/assets/beodeulTreeShadows.json" with { type: "json" };
import { standGrainTile } from "@/assets/tilesetStands";
import { catalogEntry, resolveObjectAlias, sharedObjectDef, sharedObjects, sharedPlaces } from "./sharedDesignCatalog";
import { rejectSettlementPropOnRoute } from "./routePropPolicy";
import { roadCutAt } from "./roadCutGuard";
import { squareSpot } from "./beodeulSquareGuard";
import { isRoadCell } from "@/ai/v2/place/surface";
import { demolishHousesInRegion, protectedHouseCells, type PreservedDoorTransfer } from "./houseProtection";
import { chooseBuildingSite, clearBuildingSite, isBuildingKit, paveBuildingWays, type BuildingSite } from "./buildingSite";
import { activeKitLook, lookKit, withKitSite } from "@/project/kitLook";
import { withTilesetLookView } from "@/project/tilesetLook";
import { rejectOnSceneStage } from "./sceneStageGuard";
import { activeToolLockRegion, ToolError, type ToolDefinition, type ToolLockRegion } from "./types";
import { roomSpecOf, type HandInteriorSpec } from "@/editor/handInterior/builder";
import { layerTileAt, setLayerTileAt, setShadowAt } from "@/project/mapLayers";
import { TILE } from "@/project/defaults/constants";
import { describeObjectEraDriftWarning } from "@/project/mapSettingIntent";
import { flatHillStats } from "@/editor/flatGridTerrain";

/** 손 도트 실내 깔개·카펫 그림 칸(flat 물건 + flat 줄). */
const flatTileCache = new WeakMap<HandInteriorSpec, Set<number>>();
function flatTiles(spec: HandInteriorSpec): Set<number> {
  const hit = flatTileCache.get(spec);
  if (hit) return hit;
  const out = new Set<number>();
  for (const o of Object.values(spec.objects)) if (o.kind === "flat") for (const c of o.cells) out.add(c[2]);
  for (const l of Object.values(spec.lines ?? {})) if (l.kind === "flat") for (const cells of Object.values(l.pieces)) for (const c of cells) out.add(c[2]);
  flatTileCache.set(spec, out);
  return out;
}

/**
 * 손 도트 실내의 깔개(flat 물건)를 이미 깔린 깔개·카펫 줄 위에 겹쳐 찍으면 거부한다.
 * 왜(2026-10-28 interior 장부 67~79): 할머니 집 거실 초록 카펫 줄 위에 빨간 깔개를 찍어 양탄자가 두 겹으로 보였다 — 발자국 검사는 3·4층 물체만 본다.
 */
function flatOverFlat(project: Project, map: GameMap, kit: StructureKitDef | undefined, pattern: StampPattern, ox: number, oy: number): string | null {
  const name = /hand-interior:(.+)$/u.exec(kit?.id ?? "")?.[1];
  const spec = roomSpecOf(readTileset(project.tilesets, map.tilesetId));
  if (!name || !spec || spec.objects[name]?.kind !== "flat") return null;
  const flats = flatTiles(spec);
  for (let dy = 0; dy < pattern.height; dy++) for (let dx = 0; dx < pattern.width; dx++) {
    const k = dy * pattern.width + dx;
    if ((pattern.upper[k] ?? -1) < 0 && (pattern.lower[k] ?? -1) < 0) continue;
    const x = ox + dx, y = oy + dy;
    if (x < 0 || y < 0 || x >= map.width || y >= map.height) continue;
    const i = y * map.width + x;
    if ([map.lowerOverlayTiles?.[i], map.upperTiles[i], map.upperOverlayTiles?.[i]].some((t) => t !== undefined && t >= 0 && flats.has(t)))
      return `「${spec.objects[name]!.ko}」(${kit!.id}) 을(를) (${ox},${oy}) 에 깔면 (${x},${y}) 칸이 이미 깔린 깔개·카펫과 겹친다 — 깔개는 겹쳐 깔지 않는다. 깔개가 없는 맨바닥을 고르거나, 그 방은 이미 깔개가 있으니 다른 가구를 놓는다.`;
  }
  return null;
}

type Layers = "both" | "lower" | "upper";
export type Resolved = { name: string; source: TilesetDef; pattern: StampPattern; assets: Project["assets"]["uploaded"]; defaultLayers: Layers; entrances?: StructureKitDef["parts"]; kit?: StructureKitDef };

/** 서는 소품 킷인가 — 발자국 검사 대상. 건물(입구)·지형·다리·벽 걸이·물 위 부품은 제외(그들은 놓기 규칙·받침 규칙이 본다). */
function isStandingPropKit(kit: StructureKitDef, pattern: StampPattern): boolean {
  if (kit.width > 8 || kit.height > 8) return false;
  if ((kit.parts ?? []).some((part) => part.kind === "entrance")) return false;
  if (pattern.lower.some((tile) => tile >= 0)) return false; // 제 바닥을 가져오는 킷(지형 조각·건물)은 아니다
  if (!pattern.upper.some((tile) => tile >= 0)) return false;
  const role = (kit.ai as { role?: string } | undefined)?.role;
  if (role && role !== "prop") return false;
  const label = `${kit.id} ${kit.name ?? ""} ${(kit.ai?.tags ?? []).join(" ")}`;
  return !/\bbridge\b|다리|wall|벽 걸이|벽걸이|벽면|torch|횃불|banner|현수막|sign-wall|창문|window|door|문짝|boat|나룻배|돛단배|어선|pier|부두|water|물 위|shadow|그림자|decal|wallmount|overhead/iu.test(label);
}

let cachedBeodeulTreeShadowTs: TilesetDef | undefined;
let cachedBeodeulNatureTs: TilesetDef | undefined;

type BeodeulTreeShadowPresetId = keyof typeof beodeulTreeShadowsCatalog.presets;

/** 버들항 나무·덤불 2톤 솔리드 그림자 원본 타일셋(이식 전용 템플릿). */
export function beodeulTreeShadowSource(): TilesetDef {
  if (cachedBeodeulTreeShadowTs) return cachedBeodeulTreeShadowTs;
  const n = beodeulTreeShadowsCatalog.count;
  cachedBeodeulTreeShadowTs = {
    id: "beodeul_tree_shadows",
    name: "버들항 · 나무·덤불 2톤 솔리드 그림자",
    image: { type: "bundled", id: beodeulTreeShadowsCatalog.texture },
    kind: "custom",
    family: "oprn-atlas",
    tileSize: beodeulTreeShadowsCatalog.tileSize,
    tilesPerRow: beodeulTreeShadowsCatalog.tilesPerRow,
    count: n,
    passability: Array.from({ length: n }, () => ({ up: true, down: true, left: true, right: true })),
    priority: Array(n).fill("upper"),
    terrain: Array(n).fill(0),
    tileMeta: Array.from({ length: n }, () => ({ label: "버들항 나무 그림자", role: "prop", tags: ["shadow"] })),
  } as unknown as TilesetDef;
  return cachedBeodeulTreeShadowTs;
}

/** 버들항 나무·덤불 킷이면 크기에 맞는 솔리드 2톤 그림자 프리셋과 오프셋을 돌려준다. */
export function resolveBeodeulTreeShadow(
  kitDef: Pick<StructureKitDef, "id" | "name" | "ai"> | undefined,
  width: number,
  height: number,
): { readonly rows: readonly (readonly number[])[]; readonly dx: number; readonly dy: number } | undefined {
  if (!kitDef) return undefined;
  const idAndTags = `${kitDef.id} ${kitDef.name ?? ""} ${(kitDef.ai?.tags ?? []).join(" ")}`;
  if (/바닥 소품|decal|flat|carpet|rug/iu.test(idAndTags)) return undefined;
  const isTree =
    (/(?:^|[-_])(?:tree|fir|pine|oak|birch|willow|cypress|cedar|maple)(?:[-_]|$)/iu.test(kitDef.id)
      || (kitDef.ai?.tags ?? []).some((t) => t === "tree" || t === "나무"))
    && !/(?:fence|bridge|roof|wall|house|cabin|door|sign|bench|crate|vine|stump|log|planter)/iu.test(idAndTags);
  const isBush = !isTree && /(?:^|[-_])(?:bush|shrub|hedge|bramble)(?:[-_]|$)|덤불|관목/iu.test(idAndTags)
    && !/(?:fence|bridge|roof|wall|house|cabin|door|sign|bench|crate|tub|planter)/iu.test(idAndTags);
  if (!isTree && !isBush) return undefined;
  let presetId: BeodeulTreeShadowPresetId;
  if (isBush) {
    presetId = width <= 1 ? "bush_xs" : "tree_small";
  } else if (width >= 4) {
    presetId = "tree_giant";
  } else if (width === 3) {
    presetId = "tree_large";
  } else if (width === 2) {
    presetId = "tree_small";
  } else {
    presetId = "tree_narrow";
  }
  const preset = beodeulTreeShadowsCatalog.presets[presetId];
  const dx = width >= 3 ? Math.floor((width - (preset.width - 1)) / 2) : 0;
  const dy = height + preset.dyOffset;
  return { rows: preset.rows, dx, dy };
}

let suppressAutoShadowDepth = 0;

/** 마을 시공기처럼 그림자·지형 단을 마지막에 일괄 배치하는 호출부에서 stamp_object 의 개별 자동 그림자를 잠시 끈다. */
export function withoutAutoShadow<T>(fn: () => T): T {
  suppressAutoShadowDepth += 1;
  try { return fn(); } finally { suppressAutoShadowDepth -= 1; }
}

function fallbackShadowRowsForBox(
  width: number,
  height: number,
  kind: "tree" | "bush" | "house" | "prop",
): { readonly rows: readonly (readonly number[])[]; readonly dx: number; readonly dy: number } {
  const presets = beodeulTreeShadowsCatalog.presets;
  if (kind === "house" && width >= 5) {
    // 넓은 건물(만약 BEODEUL_NATURE.shadows 정본이 없는 manor/cathedral/테마 건물)은 발밑 전체 너비에 2톤 접지 그림자를 이어 붙인다.
    const base = presets.tree_giant;
    const span = width + 1;
    const r0: number[] = [];
    const r1: number[] = [];
    for (let i = 0; i < span; i += 1) {
      const col = i === 0 ? 0 : i === span - 1 ? base.width - 1 : 1 + ((i - 1) % Math.max(1, base.width - 2));
      r0.push(base.rows[0]?.[col] ?? -1);
      r1.push(base.rows[1]?.[col] ?? -1);
    }
    return { rows: [r0, r1], dx: 0, dy: height - 1 };
  }
  let presetId: BeodeulTreeShadowPresetId;
  if (kind === "bush" || (kind === "prop" && width <= 1 && height <= 1)) {
    presetId = width <= 1 ? "bush_xs" : "tree_small";
  } else if (width >= 4) {
    presetId = "tree_giant";
  } else if (width === 3) {
    presetId = "tree_large";
  } else if (width === 2) {
    presetId = "tree_small";
  } else {
    presetId = "tree_narrow";
  }
  const preset = presets[presetId];
  const dx = width >= 3 ? Math.floor((width - (preset.width - 1)) / 2) : 0;
  const dy = height + preset.dyOffset;
  return { rows: preset.rows, dx, dy };
}

function isFlatNoShadowKit(kitDef: Pick<StructureKitDef, "id" | "name" | "ai">): boolean {
  const text = `${kitDef.id} ${kitDef.name ?? ""} ${(kitDef.ai?.tags ?? []).join(" ")}`;
  return /바닥 소품|decal|flat|carpet|rug|floor|road|path|water|pond|puddle|bridge|ground-cliff|ground-snow|ground-plat|ground-road|flowerbed|꽃밭|archgate|archway|아치|성문|mound|drift|눈더미|눈 둔덕/iu.test(text);
}

/**
 * 버들항(beodeul_city) 16px 맵에 나무·덤불·건물·기물의 2층 저작 그림자를 찍는다(WFC·숲·야외 꾸미기·언덕 집 공용).
 */
export function stampBeodeulGenericShadow(
  project: Project,
  map: GameMap,
  ox: number,
  oy: number,
  width: number,
  height: number,
  kind: "tree" | "bush" | "house" | "prop",
  lock?: ToolLockRegion,
): number {
  const rawTs = project.tilesets[map.tilesetId];
  if (!rawTs || rawTs.image.type !== "bundled" || rawTs.image.id !== "tex_beodeul_city" || rawTs.tileSize !== 16) return 0;
  if (width <= 0 || height <= 0) return 0;
  const box = fallbackShadowRowsForBox(width, height, kind);
  return applyBeodeulShadowGrid(project, map, rawTs, beodeulTreeShadowSource(), box.rows, ox, oy, width, height, box.dx, box.dy, lock);
}

function applyBeodeulShadowGrid(
  project: Project,
  map: GameMap,
  rawTs: TilesetDef,
  sourceTs: TilesetDef,
  rows: readonly (readonly number[])[],
  ox: number,
  oy: number,
  width: number,
  height: number,
  shDx: number,
  shDy: number,
  lock: ToolLockRegion | undefined,
): number {
  let targetTs = rawTs;
  const waterTiles = new Set<number>();
  for (const g of targetTs.tileGroups ?? []) if (g.role === "water") for (const t of g.tileIds) waterTiles.add(t);
  for (const g of targetTs.autotileGroups ?? []) if (/^beodeul_(?:water|canal|lakeshore)_/u.test(g.id)) for (const t of g.memberTileIds) waterTiles.add(t);
  for (const g of targetTs.tileGrafts ?? []) if (g.sourceChipset === "tex_beodeul_water_palettes") waterTiles.add(g.targetTile);
  const meta = (targetTs.tileMeta ?? []) as unknown as ({ tags?: string[] } | undefined)[];
  const isWaterTile = (tile: number): boolean => tile >= 0 && (waterTiles.has(tile) || (meta[tile]?.tags ?? []).includes("water"));
  const isGrain = standGrainTile(targetTs);

  const flatLevels = !map.relief?.levels ? flatHillStats(map, targetTs)?.levels : undefined;
  const levels = map.relief?.levels ?? flatLevels;
  const ramps = map.relief?.ramps;
  const footX = Math.max(0, Math.min(map.width - 1, ox + Math.floor(width / 2)));
  const footY = Math.max(0, Math.min(map.height - 1, oy + height - 1));
  const footLv = levels ? (levels[footY * map.width + footX] ?? 0) : 0;

  const want = new Map<number, number>();
  rows.forEach((row, j) => row.forEach((t, i) => {
    if (t < 0) return;
    const sx = ox + shDx + i;
    const sy = oy + shDy + j;
    if (sx < 0 || sy < 0 || sx >= map.width || sy >= map.height) return;
    if (lock && lock.mapId === map.id && (sx < lock.x || sy < lock.y || sx >= lock.x + lock.width || sy >= lock.y + lock.height)) return;
    const c = sy * map.width + sx;
    if (ramps?.[c] || (levels && (levels[c] ?? 0) !== footLv)) return;
    if (isWaterTile(layerTileAt(map, 1, c))) return;
    const cur2 = layerTileAt(map, 2, c);
    if (cur2 >= 0 && !isGrain(cur2)) return;
    want.set(c, t);
  }));
  if (!want.size) return 0;

  if (Object.isFrozen(targetTs) || Object.isFrozen(targetTs.passability)) {
    const copy = structuredClone(targetTs);
    if (Object.isFrozen(project.tilesets)) project.tilesets = { ...project.tilesets, [map.tilesetId]: copy };
    else project.tilesets[map.tilesetId] = copy;
    targetTs = copy;
  }

  const tr = translateTiles(sourceTs, targetTs, new Set(want.values()));
  for (const [, to] of tr.map) {
    targetTs.priority[to] = "upper";
    targetTs.passability[to] = { up: true, down: true, left: true, right: true };
  }
  let written = 0;
  for (const [c, srcTile] of want) {
    const to = tr.map.get(srcTile);
    if (to !== undefined && to >= 0) {
      setLayerTileAt(map, 2, c, to);
      written += 1;
    }
  }
  return written;
}

/**
 * 버들항(beodeul_city) 16px 맵에 나무·덤불·소품·건물 킷을 찍을 때 2층 저작 그림자를 자동으로 얹는다.
 * - 나무·덤불: BEODEUL_NATURE.shadows 는 원본 1종 실루엣을 오려낸 빈 껍질이라 겉모습(stand)이 수종을 바꾸면
 *   줄기 밑이 비고 옆에 초승달 조각이 붕 뜬다. 대신 집·모닥불과 동일한 슬레이트-네이비 톤(RGB 22,26,38 · 알파 142/74)으로
 *   구운 속이 꽉 찬 2톤 투영 그림자(tex_beodeul_tree_shadows)를 발밑에 정렬해 모든 수종에 또렷하고 자연스럽게 붙인다.
 * - 집·표지판·고정 기물: BEODEUL_NATURE.shadows[kitId] 정본을 우선 쓰고, 누락된 킷(manor·cathedral·테마 킷 등)은
 *   발밑 폭에 맞춘 솔리드 2톤 접지 그림자로 채운다(바닥 데칼·꽃밭·도로 킷 제외).
 * - 2층 그림자 칸은 priority:"upper" + 전방향 통행 true 로 이식해 1층 통행·물가 판정을 깨지 않는다.
 */
export function stampBeodeulObjectShadow(
  project: Project,
  map: GameMap,
  kitDef: StructureKitDef | undefined,
  ox: number,
  oy: number,
  pattern: Pick<StampPattern, "width" | "height">,
  lock: ToolLockRegion | undefined,
): number {
  if (!kitDef) return 0;
  const rawTs = project.tilesets[map.tilesetId];
  if (!rawTs || rawTs.image.type !== "bundled" || rawTs.image.id !== "tex_beodeul_city" || rawTs.tileSize !== 16) return 0;

  const treeShadow = resolveBeodeulTreeShadow(kitDef, pattern.width, pattern.height);
  if (treeShadow) {
    return applyBeodeulShadowGrid(project, map, rawTs, beodeulTreeShadowSource(), treeShadow.rows, ox, oy, pattern.width, pattern.height, treeShadow.dx, treeShadow.dy, lock);
  }
  const sh = BEODEUL_NATURE.shadows[kitDef.id] ?? (kitDef.ai?.variantOf ? BEODEUL_NATURE.shadows[kitDef.ai.variantOf] : undefined);
  if (sh && sh.rows.length) {
    const sourceTs = (cachedBeodeulNatureTs ??= createBeodeulNatureTileset());
    return applyBeodeulShadowGrid(project, map, rawTs, sourceTs, sh.rows, ox, oy, pattern.width, pattern.height, sh.dx, sh.dy, lock);
  }
  if (isFlatNoShadowKit(kitDef)) return 0;
  const kind: "house" | "prop" = /(?:^|[-_])(?:house|cabin|inn|manor|cathedral|smithy|barracks|cafe|mill|ware|lodge|stable|church|tower|shrine|hall|shop|tent)(?:[-_]|$)/iu.test(kitDef.id) || (pattern.width >= 4 && pattern.height >= 4)
    ? "house"
    : "prop";
  const fallback = fallbackShadowRowsForBox(pattern.width, pattern.height, kind);
  return applyBeodeulShadowGrid(project, map, rawTs, beodeulTreeShadowSource(), fallback.rows, ox, oy, pattern.width, pattern.height, fallback.dx, fallback.dy, lock);
}

const fail = (message: string): never => { throw new ToolError(message, { code: "invalid-args" }); };

function kitPattern(kit: StructureKitDef): StampPattern {
  return { width: kit.width, height: kit.height,
    lower: kit.rows.flatMap(row => [...row.tiles]),
    upper: kit.rows.flatMap(row => [...(row.upperTiles ?? new Array(kit.width).fill(-1))]) };
}

function sceneOf(referenceId: string): RegionReferenceScene {
  try { return regionReferenceScene(referenceId); }
  catch (error) { return fail(error instanceof Error ? error.message : String(error)); }
}

/** get_spatial_design / stamp_object prepare: load the place a shared object is cut from. */
export function prepareSharedObject(objectId: unknown): Promise<void> {
  const def = typeof objectId === "string" ? sharedObjectDef(objectId) : undefined;
  return def?.source.kind === "place-kit" ? preloadRegionReferenceScene(def.source.referenceId).then(() => undefined) : Promise.resolve();
}

export function resolveObject(project: Project, requestedId: string, targetMap?: Pick<GameMap, "tilesetId" | "tilesetLook">): Resolved {
  const objectId = resolveObjectAlias(requestedId);
  const def = sharedObjectDef(objectId);
  if (def) {
    if (def.source.kind === "place-kit") {
      const { referenceId, kitId } = def.source;
      const scene = sceneOf(referenceId);
      const kit = scene.tileset.structureKits?.find(candidate => candidate.id === kitId) ?? fail(`${referenceId} 원본에 킷 ${kitId} 가 없습니다`);
      return { name: def.name, source: scene.tileset, pattern: kitPattern(kit), assets: scene.assets, defaultLayers: def.defaultLayers,
        entrances: kit.parts?.filter(part => part.kind === "entrance"), kit };
    }
    const source = readTileset(project.tilesets, def.source.tilesetId) ?? fail(`타일셋 ${def.source.tilesetId} 이 프로젝트에 없습니다`);
    return { name: def.name, source, assets: {}, defaultLayers: def.defaultLayers,
      pattern: { width: def.width, height: def.height, lower: def.lower ?? [], upper: def.upper ?? [] } };
  }
  const normalizedId = !objectId.includes(":") && objectId.startsWith("mc-") ? `kit:modern_city/${objectId}` : objectId;
  const prefix = normalizedId.slice(0, normalizedId.indexOf(":")), rest = normalizedId.slice(normalizedId.indexOf(":") + 1);
  if (prefix === "kit" || prefix === "group") {
    const slash = rest.indexOf("/");
    const tilesetId = rest.slice(0, slash), innerId = rest.slice(slash + 1);
    const readonlySource = readTileset(project.tilesets, tilesetId) ?? fail(`타일셋 ${tilesetId} 이 프로젝트에 없습니다`);
    if (prefix === "kit") {
      const asked = readonlySource.structureKits?.find(entry => entry.id === innerId) ?? fail(`${tilesetId} 에 킷 ${innerId} 가 없습니다`);
      // 조수 실행이면 이 게임의 변형 그림으로(같은 칸 크기·같은 막힌 칸이라 배치·통행은 그대로) — 사람 편집은 고른 킷 그대로.
      // houseSetKit/standVariantKit 이 타일셋에 graft 를 추가할 수 있으므로 activeKitLook 이 켜진 경우에만 초안 사본을 꺼내고,
      // 대상 맵에 개별 tilesetLook 오버라이드가 있으면 라이브 Proxy 뷰를 씌워 맵별 stand/houses 를 반영한다.
      const mapOverride = targetMap?.tilesetId === tilesetId ? targetMap.tilesetLook : undefined;
      const baseSource = activeKitLook() && !asked.ai?.variantOf
        ? (project.tilesets[tilesetId] ?? readonlySource)
        : readonlySource;
      const source = activeKitLook() && mapOverride ? withTilesetLookView(baseSource, mapOverride) : baseSource;
      const kit = lookKit(source, asked);
      return { name: kit.name ?? kit.id, source: baseSource, pattern: kitPattern(kit), assets: {}, defaultLayers: "both",
        entrances: kit.parts?.filter(part => part.kind === "entrance"), kit };
    }
    const group = readonlySource.tileGroups?.find(entry => entry.id === innerId) ?? fail(`${tilesetId} 에 타일 그룹 ${innerId} 이 없습니다`);
    const preview = group.previewMap ?? fail(`타일 그룹 ${innerId} 에는 도안(previewMap)이 없습니다`);
    return { name: group.name, source: readonlySource, pattern: { width: preview.width, height: preview.height, lower: preview.lowerTiles, upper: preview.upperTiles }, assets: {}, defaultLayers: "both" };
  }
  return fail(`공용 오브젝트 id 가 아닙니다: ${requestedId} — list_spatial_designs({kind:'object'}) 의 data.shared.rows[].id 를 쓰세요`);
}

const rowsOf = (pattern: StampPattern, layer: readonly number[]) =>
  Array.from({ length: pattern.height }, (_, y) => layer.slice(y * pattern.width, (y + 1) * pattern.width));

/** get_spatial_design for a shared row: the row, plus cells when the source is loaded (or bundled). */
export function sharedDesignDetail(project: Project, id: string) {
  const place = sharedPlaces().find(entry => entry.id === id);
  if (place) return { summary: `공용 장소 ${place.name}`, data: { shared: true, design: place,
    next: `import_region_reference({id:'${id}'}) 로 새 맵에 넣는다${place.source === "registered" ? " · 칸 배열은 read_region_reference" : ""}` } };
  const def = sharedObjectDef(id);
  const object = def ? catalogEntry(def) : sharedObjects(project).find(entry => entry.id === id);
  if (!object) throw new ToolError(`공용 목록에 없는 id: ${id}`, { code: "invalid-args" });
  let cells: Record<string, unknown> | { pending: string } | undefined;
  try {
    const resolved = resolveObject(project, id);
    cells = { sourceTilesetId: resolved.source.id, width: resolved.pattern.width, height: resolved.pattern.height,
      lowerRows: rowsOf(resolved.pattern, resolved.pattern.lower), upperRows: rowsOf(resolved.pattern, resolved.pattern.upper), defaultLayers: resolved.defaultLayers };
  } catch (error) {
    cells = { pending: error instanceof Error ? error.message : String(error) };
  }
  return { summary: `공용 오브젝트 ${object.name} ${object.width}×${object.height}`, data: { shared: true, design: object, cells,
    next: object.use } };
}

export const SHARED_OBJECT_TOOLS: readonly ToolDefinition[] = [
  { name: "stamp_object", mode: "write", domains: ["map"],
    description: "Stamp one shared object (list_spatial_designs kind:object → data.shared.rows[].id: obj:… from the shared object catalog — leafless trees, volcano peaks, climate terrain pieces, harbor parts, gatehouse, house exteriors, village props — or kit:/group: for this project's other kits) onto a map with its top-left at (x, y). Works without spatial activation. The object keeps its authored cells; when the map's tileset shows other pictures at those numbers the pictures are grafted onto the map's tileset (same tile size only) and renumbered, so place kits such as generated building exteriors, the gatehouse or harbor boats can go onto a forest village map. -1 cells leave the map as it is. layers: both (default for kits/houses), upper (default for harbor parts and volcano peaks — keeps the water/ground below) or lower. obj:house/<form> rows stamp only the exterior; use author_house for doors and interiors. Overflow past the map edge is clipped and reported. Each row carries owner (where it belongs — next to what) and passage; follow owner. On maps with height steps (relief) the drawn cells must sit on one level, off ramp/stair cells, and not right north of higher ground (it hides the bottom row); a rejection names the levels and a nearby top-left on each level. Ground paint, shadows and bridges are exempt. A standing prop kit (kit:…, no ground cells) is refused when its feet (blocking cells, or its bottom row) land on a wall, ceiling, roof, void, water or a blocked structure, or when any drawn cell overlaps another object; the refusal names the nearest free floor top-left — retry there, or pass onOverlap:'nearest' (stamp at that free spot) / onOverlap:'replace' (clear the overlapped furniture first). Furniture that does not fit the room's purpose (a sofa or fridge in a classroom, an armchair in a chapel) is cleared automatically.",
    parameters: { type: "object", properties: {
      objectId: { type: "string", description: "list_spatial_designs(kind:'object') 의 data.shared.rows[].id" },
      mapId: { type: "string" },
      x: { type: "integer", description: "왼쪽 위 칸 x" }, y: { type: "integer", description: "왼쪽 위 칸 y" },
      layers: { type: "string", enum: ["both", "lower", "upper"], description: "찍을 층. 생략하면 오브젝트 기본값" },
      site: { type: "string", enum: ["fix", "exact"], description: "Buildings (kits with an entrance) only. fix: if (x,y) does not hold the building (covers a house, straddles a cliff, door front unreachable) it is stamped on the nearest spot that does, trees/props under it and across its door way are cleared, and the result says what changed. exact (default): keep (x,y) or refuse" },
      onOverlap: { type: "string", enum: ["refuse", "nearest", "replace"], description: "서는 소품이 다른 가구와 겹칠 때: refuse(기본 — 가까운 빈 자리를 알려 준다) · nearest(그 가까운 빈 자리에 바로 찍는다 — 사람이 선 칸도 비켜 찍는다) · replace(겹친 가구를 걷어 내고 그 자리에 찍는다). 방 쓰임에 안 맞는 가구(교실의 소파·냉장고, 예배당의 안락의자)와 겹치면 기본값에서도 걷어 낸다" },
    }, required: ["objectId", "mapId", "x", "y"], additionalProperties: false },
    prepare: args => prepareSharedObject(args.objectId),
    preservesAuthoredRaster: true,
    run(project, args) {
      const objectId = String(args.objectId);
      const map = project.maps[String(args.mapId)] ?? fail(`맵을 찾을 수 없습니다: ${String(args.mapId)}`);
      rejectSettlementPropOnRoute(map, objectId);
      // 찍는 자리를 알려 준다 — 집 벌은 같은 벌 안에서도 집마다(자리마다) 다른 변형 그림을 고른다(project/kitLook.ts withKitSite).
      const resolved = withKitSite(`${map.id}|${String(args.x)}|${String(args.y)}`, () => resolveObject(project, objectId, map));
      rejectOnSceneStage(map, { x: Number(args.x), y: Number(args.y), w: resolved.pattern.width, h: resolved.pattern.height }, "stamp_object");
      if (isRetiredInteriorTileset(resolved.source.id, resolved.source)) throw new ToolError(retiredInteriorMessage(resolved.source.id), { code: "retired-interior-tileset" });
      const layers = (args.layers as Layers | undefined) ?? resolved.defaultLayers;
      const blank = new Array(resolved.pattern.width * resolved.pattern.height).fill(-1);
      const pattern: StampPattern = { ...resolved.pattern,
        lower: layers === "upper" ? blank : resolved.pattern.lower, upper: layers === "lower" ? blank : resolved.pattern.upper };
      // 놓기 규칙(물레방아는 물가에 걸쳐, 배는 물 위에, 건물은 뭍에 …) — 어기면 찍지 않는다(project/kitPlacementRules.ts).
      const kitDef = "kit" in resolved ? resolved.kit : undefined;
      const mapTileset = readTileset(project.tilesets, map.tilesetId);
      // 드래그 선택 영역(lockRegion)에서 onOverlap:'replace' 로 새 건물·오브젝트를 찍으면 겹치는 기존 집을 먼저 바닥으로 정리하고 교체한다.
      const lock = activeToolLockRegion(project);
      let demolishedDoorTransfers: readonly PreservedDoorTransfer[] = [];
      const replaceHouseNotes: string[] = [];
      if (args.onOverlap === "replace" && lock && lock.mapId === map.id) {
        const demolished = demolishHousesInRegion(
          project,
          map,
          { x: Number(args.x), y: Number(args.y), w: pattern.width, h: pattern.height },
          lock,
        );
        if (demolished.demolished.length > 0) {
          const groundTile = inferReplacementGroundTile(map, mapTileset, demolished.cells);
          for (const cell of demolished.cells) {
            const idx = cell.y * map.width + cell.x;
            if (groundTile >= 0) map.lowerTiles[idx] = groundTile;
            setLayerTileAt(map, 2, idx, TILE.EMPTY);
            setLayerTileAt(map, 3, idx, TILE.EMPTY);
            setLayerTileAt(map, 4, idx, TILE.EMPTY);
            setShadowAt(map, idx, 0);
            if (map.lowerTileStacks) delete map.lowerTileStacks[idx];
            if (map.upperTileStacks) delete map.upperTileStacks[idx];
          }
          replaceHouseNotes.push(`기존 집 ${demolished.demolished.length}채(${demolished.demolished.map((h) => h.label).join(", ")})를 철거하고 교체했다`);
          if (demolished.preservedDoorTransfers.length > 0) {
            demolishedDoorTransfers = demolished.preservedDoorTransfers;
            replaceHouseNotes.push(
              `기존 실내 연결 보존됨: ${demolished.preservedDoorTransfers.map((d) => `${d.eventName}[${d.eventId}]@(${d.x},${d.y})→${d.targetMapId}`).join(", ")} — 새 실내를 만들지 말고 새 입구 문에 재연결하세요`,
            );
          }
        }
      }
      // 건물 터 고치기(buildingSite.ts, 2026-11-16 r6): site:'fix' 면 어긋난 자리를 거절하지 않고 가장 가까운 맞는 자리로 옮기고, 발자국 아래와 문 앞 길을 치운다.
      const building = args.site === "fix" && isBuildingKit(kitDef) && layers !== "lower"
        ? { name: resolved.name, objectId, source: resolved.source, pattern, kit: kitDef } : undefined;
      let site: BuildingSite | undefined;
      const siteNotes: string[] = [];
      if (building) {
        const askedAt = { x: Number(args.x), y: Number(args.y) };
        site = chooseBuildingSite(project, map, building, askedAt.x, askedAt.y);
        if (site.movedWhy) {
          siteNotes.push(`Building moved: 「${resolved.name}」 was asked at (${askedAt.x},${askedAt.y}) but there ${site.movedWhy}. It stands at (${site.x},${site.y}) instead — the nearest spot on one height level whose door front can be walked to. Use the entrance cells of this result; do not stamp it again.`);
          args = { ...args, x: site.x, y: site.y };
        }
      }
      if (kitDef && mapTileset) {
        const broken = checkKitPlacement(map, mapTileset, kitDef.id, kitDef, Number(args.x), Number(args.y));
        if (broken) throw new ToolError(broken, { code: "kit-placement-rule", mapId: map.id });
      }
      const doubled = flatOverFlat(project, map, kitDef, pattern, Number(args.x), Number(args.y));
      if (doubled) throw new ToolError(doubled, { code: "object-overlaps-object", mapId: map.id });
      // 발자국(project/objectFootprint.ts, 2026-10-21): 소품 킷(kit: 서는 물건, 8×8 이하, 아래층 그림 없음)의 발이 벽·천장·허공·물 위거나
      // 다른 물체와 겹치면 거부하고 가까운 빈 바닥을 알려 준다. 실측: 2×4 혼천의를 서재 두 방 사이 벽·천장 위에 찍었다(objectgen VQA FAIL).
      const footprintChecked = !!kitDef && isStandingPropKit(kitDef, pattern) && layers !== "lower";
      // 겹침 처리(2026-10-25 J64): 학교 교실에 남은 소파·냉장고 위에 책상을 찍다 11번 거부됐다 — 쓰임에 안 맞는 가구는 걷어 내고,
      // nearest/replace 를 주면 그 자리로 옮기거나 겹친 가구를 걷는다.
      const overlapNotes: string[] = [];
      // 읍 광장(beodeulSquareGuard): 가운데 기물은 하나, 소품은 가장자리 줄에, 기물끼리 겹치지 않게 — nearest 는 규칙을 지키는 가까운 자리로, 아니면 거부한다.
      // 발자국 검사 밖에서 본다: 우물·수조(꼬리표 water)는 발자국 검사 대상이 아니어서 광장의 다른 기물 위에 그대로 찍혔다(2026-11-15 r5 «갈매기 포구»).
      const lockActive = Boolean(lock && lock.mapId === map.id);
      const cellInLock = (cx: number, cy: number): boolean =>
        !lockActive || (cx >= lock!.x && cy >= lock!.y && cx < lock!.x + lock!.width && cy < lock!.y + lock!.height);
      const patternFitsInLock = (ox: number, oy: number): boolean => {
        if (!lockActive) return true;
        for (let dy = 0; dy < pattern.height; dy += 1) {
          for (let dx = 0; dx < pattern.width; dx += 1) {
            const idx = dy * pattern.width + dx;
            const hasTile = (pattern.lower[idx] ?? -1) >= 0 || (pattern.upper[idx] ?? -1) >= 0;
            if (hasTile && !cellInLock(ox + dx, oy + dy)) return false;
          }
        }
        return true;
      };
      const squarePiece = !!kitDef && layers !== "lower" && kitDef.width <= 8 && kitDef.height <= 8 && !pattern.lower.some((t) => t >= 0) && pattern.upper.some((t) => t >= 0);
      const squareGate = (): void => {
        if (!squarePiece || !kitDef) return;
        const cells = footprintFromUpper(pattern.width, pattern.height, pattern.upper, resolved.source);
        const label = `「${resolved.name}」(${objectId})`, mode = String(args.onOverlap ?? "refuse");
        const feetAt = (ox: number, oy: number) => cells.filter((c) => c.foot).map((c) => ({ x: ox + c.dx, y: oy + c.dy }));
        // 옮길 자리: 발자국 통과 · 발이 길 칸(거리·광장 테) 위가 아님(돌 수조가 거리 턱에 반쯤 걸쳐 섰다) · 보호 칸 밖 · 선택 잠금 영역 안
        let ownedCells: Set<number> | undefined; // 완성된 집·시공기 기물의 보호 칸 — 그 위로 옮기면 뒤에서 거절된다
        const owned = () => ownedCells ??= new Set(protectedHouseCells(map).map((c) => c.y * map.width + c.x));
        const hit = squareSpot(map, mapTileset, kitDef, { x: Number(args.x), y: Number(args.y) }, cells, label,
          { replace: mode === "replace", free: (ox, oy) => patternFitsInLock(ox, oy) && !footprintRefusal(project, map, cells, ox, oy, label) && !feetAt(ox, oy).some((c) => isRoadCell(project, map, c.x, c.y)) && !cells.some((c) => owned().has((oy + c.dy) * map.width + ox + c.dx)) });
        if (!hit) return;
        if (mode === "nearest" && hit.free && patternFitsInLock(hit.free.x, hit.free.y)) {
          overlapNotes.push(`${hit.message} — stamped on the nearest allowed spot (${hit.free.x},${hit.free.y}) instead`);
          args = { ...args, x: hit.free.x, y: hit.free.y };
        } else throw new ToolError(`${hit.message}.${hit.free && patternFitsInLock(hit.free.x, hit.free.y) ? ` Nearest allowed spot: top-left (${hit.free.x},${hit.free.y}) — onOverlap:'nearest' stamps there.` : ""}`, { code: hit.code, mapId: map.id, ...(hit.free && patternFitsInLock(hit.free.x, hit.free.y) ? hit.free : {}) });
      };
      squareGate();
      if (footprintChecked) {
        const cells = footprintFromUpper(pattern.width, pattern.height, pattern.upper, resolved.source);
        const label = `「${resolved.name}」(${objectId}) ${pattern.width}×${pattern.height}`;
        let refusal = footprintRefusal(project, map, cells, Number(args.x), Number(args.y), label);
        const mode = String(args.onOverlap ?? "refuse");
        if (refusal?.code === "object-overlaps-object") {
          const hit = overlappedObjects(project, map, cells, Number(args.x), Number(args.y));
          const offHere = offPurposeLabels(project, map);
          const offOnly = hit.length > 0 && hit.every((h) => offHere.has(h.label));
          if (mode === "replace" || offOnly) {
            for (const h of hit) for (const i of h.cells) { map.upperTiles[i] = -1; if (map.upperOverlayTiles) map.upperOverlayTiles[i] = -1; }
            overlapNotes.push(`겹친 가구 ${hit.map((h) => `「${h.label}」`).join("·")} 을(를) 걷어 내고 찍었다${offOnly && mode !== "replace" ? " — 이 방 쓰임에 안 맞는 가구였다" : ""}`);
            refusal = footprintRefusal(project, map, cells, Number(args.x), Number(args.y), label);
          } else if (mode === "nearest") {
            let at = refusal.suggestion?.at && patternFitsInLock(refusal.suggestion.at.x, refusal.suggestion.at.y) ? refusal.suggestion.at : undefined;
            if (!at && lockActive) {
              for (let r = 1; r <= 6 && !at; r++) for (let dy = -r; dy <= r && !at; dy++) for (let dx = -r; dx <= r && !at; dx++) {
                if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
                const ox = Number(args.x) + dx, oy = Number(args.y) + dy;
                if (patternFitsInLock(ox, oy) && !footprintRefusal(project, map, cells, ox, oy, label)) at = { x: ox, y: oy };
              }
            }
            if (at) {
              overlapNotes.push(`(${String(args.x)},${String(args.y)}) 가 「${hit.map((h) => h.label).join("·")}」와 겹쳐 가장 가까운 빈 자리 (${at.x},${at.y}) 에 찍었다`);
              args = { ...args, x: at.x, y: at.y };
              refusal = footprintRefusal(project, map, cells, at.x, at.y, label);
            }
          } else {
            refusal = { ...refusal, message: `${refusal.message} 그 자리에 꼭 놓아야 하면 onOverlap:'replace'(겹친 ${hit.map((h) => `「${h.label}」`).join("·") || "가구"}를 걷어 낸다), 가까운 빈 자리면 onOverlap:'nearest' 로 다시 부른다.` };
          }
        }
        if (refusal) throw new ToolError(refusal.message, { code: refusal.code, mapId: map.id, ...(refusal.suggestion ? refusal.suggestion.at : {}) });
        // 길 끊기(roadCutGuard): 발이 길을 두 동강 내면 nearest 는 길을 안 끊는 가까운 빈 자리로, 아니면 거부한다.
        const feetAt = (ox: number, oy: number) => cells.filter((c) => c.foot).map((c) => ({ x: ox + c.dx, y: oy + c.dy }));
        const cut = roadCutAt(project, map, feetAt(Number(args.x), Number(args.y)));
        if (cut) {
          let free: { x: number; y: number } | undefined;
          for (let r = 1; r <= 6 && !free; r++) for (let dy = -r; dy <= r && !free; dy++) for (let dx = -r; dx <= r && !free; dx++) {
            if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
            const ox = Number(args.x) + dx, oy = Number(args.y) + dy;
            if (patternFitsInLock(ox, oy) && !footprintRefusal(project, map, cells, ox, oy, label) && !roadCutAt(project, map, feetAt(ox, oy))) free = { x: ox, y: oy };
          }
          if (mode === "nearest" && free) {
            overlapNotes.push(`(${String(args.x)},${String(args.y)}) 에 서면 (${cut.x},${cut.y}) 에서 길이 끊겨 길을 안 막는 가까운 자리 (${free.x},${free.y}) 에 찍었다`);
            args = { ...args, x: free.x, y: free.y };
          } else {
            throw new ToolError(`${label} at (${String(args.x)},${String(args.y)}) would stand on the road at (${cut.x},${cut.y}) and cut it in two — players walking the road could not get past. Put it beside the road${free ? `: top-left (${free.x},${free.y}) is free and keeps the road open (or pass onOverlap:'nearest')` : " (grass next to the road)"}.`, { code: "object-cuts-road", mapId: map.id, ...(free ?? {}) });
          }
        }
        // 사람이 선 칸: nearest 는 그것도 겹침으로 친다 — 찍고 나서 경고만 하면 모델이 그 사람을 옮긴다(시키지 않은 수정).
        // 실측(2026-11-12 셋째 묶음 Terra `hiding-spot-starter`): 나무통을 아이가 선 칸 위에 찍고 아이를 옮겨 판정이 떨어졌다. refuse(기본)·replace 는 그대로다.
        // 발만이 아니라 그림 칸 전부를 본다 — 위층 그림은 그 칸의 사람을 막거나(발) 덮는다(윗줄).
        const personUnder = (ox: number, oy: number) => map.events.find((e) => eventRequiresPassableTile(e) && cells.some((c) => ox + c.dx === e.x && oy + c.dy === e.y));
        const under = mode === "nearest" ? personUnder(Number(args.x), Number(args.y)) : undefined;
        if (under) {
          let free: { x: number; y: number } | undefined;
          for (let r = 1; r <= 6 && !free; r++) for (let dy = -r; dy <= r && !free; dy++) for (let dx = -r; dx <= r && !free; dx++) {
            if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
            const ox = Number(args.x) + dx, oy = Number(args.y) + dy;
            if (patternFitsInLock(ox, oy) && !footprintRefusal(project, map, cells, ox, oy, label) && !roadCutAt(project, map, feetAt(ox, oy)) && !personUnder(ox, oy)) free = { x: ox, y: oy };
          }
          if (free) {
            overlapNotes.push(`(${String(args.x)},${String(args.y)}) has «${under.name ?? under.id}» standing on it, so the object was stamped on the nearest free spot (${free.x},${free.y}) instead — that person was not moved; leave them where they are.`);
            args = { ...args, x: free.x, y: free.y };
          }
        }
      }
      squareGate(); // 겹침·길·사람을 비켜 옮긴 자리가 광장 가운데로 들어갔으면 다시 본다
      if (lockActive && lock && !patternFitsInLock(Number(args.x), Number(args.y))) {
        throw new ToolError(`「${resolved.name}」(${objectId}) ${pattern.width}×${pattern.height} at (${String(args.x)},${String(args.y)}) extends outside the selected lock region (${lock.x},${lock.y}) ${lock.width}×${lock.height} — pick a top-left inside [${lock.x}..${lock.x + lock.width - pattern.width}, ${lock.y}..${lock.y + lock.height - pattern.height}].`, { code: "out-of-lock-region", mapId: map.id });
      }
      // 높이 단(map.relief): 그림은 한 단 위에만, 경사로 칸 금지, 남쪽 높은 칸이 아랫줄을 덮지 않게. relief 없는 맵은 그대로.
      const reliefBroken = checkReliefPlacement(map, resolved.source, objectId, resolved.name, pattern, Number(args.x), Number(args.y));
      if (reliefBroken) throw new ToolError(reliefBroken, { code: "relief-placement-rule", mapId: map.id });
      installStampAssets(project, resolved.assets);
      const siteCleared = building && site ? clearBuildingSite(project, map, building, site) : undefined;
      if (siteCleared) siteNotes.push(...siteCleared.notes);
      const stampBounds = { x: Number(args.x), y: Number(args.y), w: pattern.width, h: pattern.height };
      const pocketBefore = pattern.upper.some((t) => t >= 0) ? nearbyApproaches(project, map, stampBounds) : undefined;
      const placementBefore = kitDef && kitDef.kind === "section" && structureRectFitsMap(stampBounds, map)
        ? captureStructureTiles(map, stampBounds)
        : undefined;
      let result;
      try { result = stampPattern(project, map, resolved.source, pattern, Number(args.x), Number(args.y)); }
      catch (error) { return fail(error instanceof Error ? error.message : String(error)); }
      let recordedKitId: string | undefined = kitDef && resolved.source.id === map.tilesetId ? kitDef.id : undefined;
      if (layers !== "lower" && suppressAutoShadowDepth === 0 && pattern.upper.some((t) => t >= 0)) {
        stampBeodeulObjectShadow(project, map, kitDef, Number(args.x), Number(args.y), pattern, lock);
      }
      // 타 타일셋의 건물 킷(입구 부위 있음)을 찍었으면 이식된 타일 번호로 대상 타일셋 structureKits 에도 등록한다 —
      // 그래야 buildingEntrances · isEntranceArt · create_transfer_pair 가 이식된 집의 문을 진짜 문으로 알아보고 부딪힘 트리거를 단다.
      // 부분 레이어("lower")로 먼저 찍고 나중에 "upper"/"both"로 다시 찍어도 기존 미매핑(-1) 칸이 최신 이식 타일로 보강되도록 병합한다.
      if (kitDef && resolved.entrances?.length && resolved.source.id !== map.tilesetId && result.tileMap) {
        const targetTs = project.tilesets[map.tilesetId];
        if (targetTs) {
          const graftedId = `grafted:${resolved.source.id}:${kitDef.id}`;
          recordedKitId = graftedId;
          const tileMap = result.tileMap;
          const remap = (t: number) => (t < 0 ? -1 : (tileMap.get(t) ?? -1));
          const existingIdx = (targetTs.structureKits ?? []).findIndex((k) => k.id === graftedId);
          if (existingIdx < 0) {
            const cloned: StructureKitDef = {
              ...structuredClone(kitDef),
              id: graftedId,
              rows: kitDef.rows.map((row) => ({
                tiles: row.tiles.map(remap),
                ...(row.upperTiles ? { upperTiles: row.upperTiles.map(remap) } : {}),
              })),
            };
            targetTs.structureKits = [...(targetTs.structureKits ?? []), cloned];
          } else {
            const prev = targetTs.structureKits![existingIdx]!;
            if (prev.kind === "section") {
              const merged: StructureKitDef = {
                ...prev,
                rows: kitDef.rows.map((row, ry) => {
                  const prevRow = prev.rows[ry];
                  return {
                    tiles: row.tiles.map((t, rx) => {
                      const mapped = remap(t);
                      return mapped >= 0 ? mapped : (prevRow?.tiles?.[rx] ?? -1);
                    }),
                    ...(row.upperTiles
                      ? {
                        upperTiles: row.upperTiles.map((t, rx) => {
                          const mapped = remap(t);
                          return mapped >= 0 ? mapped : (prevRow?.upperTiles?.[rx] ?? -1);
                        }),
                      }
                      : {}),
                  };
                }),
              };
              const nextKits = [...(targetTs.structureKits ?? [])];
              nextKits[existingIdx] = merged;
              targetTs.structureKits = nextKits;
            }
          }
        }
      }
      const sitePaved = site && siteCleared ? paveBuildingWays(project, map, site, siteCleared.opened) : undefined;
      if (sitePaved?.note) siteNotes.push(sitePaved.note);
      if (placementBefore && recordedKitId) {
        const targetTs = readTileset(project.tilesets, map.tilesetId);
        if (targetTs?.structureKits?.some((k) => k.id === recordedKitId && k.kind === "section")) {
          appendStructurePlacement(map, { kitId: recordedKitId, rect: stampBounds, before: placementBefore, source: "ai" });
        }
      }
      let startNote: string | null = null;
      if (project.startMapId === map.id && project.startPos && !isPassable(project, map, project.startPos.x, project.startPos.y)) {
        const s = project.startPos;
        outer: for (let r = 1; r < Math.max(map.width, map.height); r++) {
          for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
            if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
            const nx = s.x + dx, ny = s.y + dy;
            if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height || !isPassable(project, map, nx, ny)) continue;
            project.startPos = { ...s, x: nx, y: ny };
            startNote = `시작 위치 (${s.x},${s.y}) 가 기물에 덮여 가장 가까운 통행 칸 (${nx},${ny}) 로 옮겼다`;
            break outer;
          }
        }
      }
      const objEraNote = describeObjectEraDriftWarning(project, map.tilesetId, resolved.source.id, resolved.name);
      const warnings = [
        ...replaceHouseNotes,
        ...siteNotes,
        ...overlapNotes,
        ...(objEraNote ? [objEraNote] : []),
        ...(startNote ? [startNote] : []),
        ...(result.clipped ? [`맵 밖으로 나간 칸은 뺐다 — 찍힌 범위 ${JSON.stringify(result.rect)}`] : []),
        // 2026-10-07 적대적 검토: 모델이 꽃 상자를 가로수 수관 위에 찍어 소품이 나무 잎에 얹혀 보였다. 덮인 칸을 되돌려 알린다.
        // 발자국 검사를 통과한 소품이 덮은 위층 칸은 바닥 덧그림(접지 그림자·노면 표시)뿐이다 — 물체 겹침이 아니다.
        ...(result.coveredUpper.length && footprintChecked ? [`바닥 덧그림(그림자·노면 표시) ${result.coveredUpper.length}칸 위에 세웠다 — 그 칸의 덧그림은 소품 그림으로 바뀌었다`] : []),
        ...(result.coveredUpper.length && !footprintChecked && !site ? [`이미 다른 위층 그림(나무 수관·지붕 등)이 있던 ${result.coveredUpper.length}칸을 덮었다 — ${result.coveredUpper.slice(0, 6).map(c => `(${c.x},${c.y})`).join(" ")}. 소품이 그 위에 얹혀 보이면 빈 풀밭·바닥 칸으로 옮겨 다시 찍는다`] : []),
        ...(result.slotsAdded > 0 ? [`${map.tilesetId} 에 그림 ${result.slotsAdded}칸을 이식해 붙였다(${resolved.source.id} 그림)`] : []),
        ...boxedInNote(project, map, stampBounds, pocketBefore),
      ];
      // 입구·상호작용·점원 등 부위가 있는 킷은 맵 절대 좌표로 해석해 돌려준다.
      const resolvedParts = kitDef ? resolveKitParts(kitDef, { x: Number(args.x), y: Number(args.y) }) : [];
      const entranceDetails = resolvedParts.length
        ? resolvedParts
          .filter((p) => p.kind === "entrance")
          .map((p) => ({ x: p.x, y: p.y, width: p.width, front: p.front ?? { x: p.x, y: p.y + 1 }, note: p.note }))
        : (resolved.entrances ?? []).map(part => {
          const ex = Number(args.x) + part.dx;
          const ey = Number(args.y) + part.dy + (part.h ?? 1) - 1;
          const front = part.approach ? { x: Number(args.x) + part.approach.dx, y: Number(args.y) + part.approach.dy } : { x: ex, y: ey + 1 };
          return { x: ex, y: ey, width: part.w ?? 1, front, note: part.note ?? "" };
        });
      // 기존 data.entrances 계약({x,y,note})을 유지하면서, 폭·접근 칸(width/front)은 data.parts 와 summary 로 함께 전달한다.
      const entrances = entranceDetails.map(({ x, y, note }) => ({ x, y, note }));
      const entranceText = entranceDetails.length
        ? ` · 입구 ${entranceDetails.map(e => `(${e.x},${e.y})${e.width > 1 ? ` 폭${e.width}` : ""} [문앞 (${e.front.x},${e.front.y})]`).join(" ")} — 들어가게 하려면 실내 맵을 만들고 create_transfer_pair 로 이 문 칸에 잇는다`
        : "";
      const partsText = formatNonEntrancePartsNote(resolvedParts);
      const { tileMap: _tileMap, ...publicResult } = result;
      return { summary: `「${resolved.name}」 → ${map.id} (${result.rect.x},${result.rect.y}) ${result.rect.width}×${result.rect.height} · ${result.cells}칸${entranceText}${partsText}`,
        data: { objectId, mapId: map.id, layers, ...publicResult, ...(entrances.length ? { entrances } : {}), ...(resolvedParts.length ? { parts: resolvedParts } : {}),
          ...(demolishedDoorTransfers.length ? { preservedDoorTransfers: demolishedDoorTransfers } : {}),
          ...(site ? { site: { x: site.x, y: site.y, moved: !!site.movedWhy, cleared: siteCleared?.cleared ?? 0, opened: siteCleared?.opened.length ?? 0, paved: sitePaved?.paved ?? 0 } } : {}) }, ...(warnings.length ? { warnings } : {}) };
    },
  },
];

const POCKET_CAP = 40;
const NEIGHBORS = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;
type StampBounds = { x: number; y: number; w: number; h: number };

/** The nearby floor from which a player can enter each cell, capped to keep stamps local. */
function nearbyApproaches(project: Project, map: GameMap, r: StampBounds): Map<number, Set<number>> {
  const { width, height } = map;
  const approaches = new Map<number, Set<number>>();
  for (let y = Math.max(0, r.y - 1); y <= Math.min(height - 1, r.y + r.h); y++) {
    for (let x = Math.max(0, r.x - 1); x <= Math.min(width - 1, r.x + r.w); x++) {
      if (!isPassable(project, map, x, y)) continue;
      const start = y * width + x;
      const seen = new Set([start]);
      for (const cell of seen) {
        if (seen.size >= POCKET_CAP) break;
        const cx = cell % width, cy = Math.floor(cell / width);
        for (const [dx, dy] of NEIGHBORS) {
          const nx = cx + dx, ny = cy + dy, next = ny * width + nx;
          if (nx < 0 || ny < 0 || nx >= width || ny >= height || seen.has(next)) continue;
          if (canMove(project, map, nx, ny, cx, cy)) seen.add(next);
        }
      }
      approaches.set(start, seen);
    }
  }
  return approaches;
}

/** r8 D8: stamped luggage and coffins closed off pieces of floor in the inn and crypt. */
function boxedInNote(project: Project, map: GameMap, r: StampBounds, before: Map<number, Set<number>> | undefined): string[] {
  if (!before) return [];
  const after = nearbyApproaches(project, map, r);
  const at = (i: number) => ({ x: i % map.width, y: Math.floor(i / map.width) });
  const boxed: { x: number; y: number }[] = [];
  for (const [i, reachable] of after) {
    const earlier = before.get(i);
    if (!earlier || reachable.size >= POCKET_CAP) continue;
    let cutOff = 0;
    for (const cell of earlier) {
      if (reachable.has(cell)) continue;
      const { x, y } = at(cell);
      if (isPassable(project, map, x, y)) cutOff++;
    }
    // The smaller side is the pocket. Floor covered by the stamp is not counted as another side.
    if (cutOff > reachable.size) boxed.push(at(i));
  }
  if (!boxed.length) return [];
  return [`Boxed in: floor next to this piece at ${boxed.slice(0, 4).map(({ x, y }) => `(${x},${y})`).join(" ")} lost its walking approach after the stamp. Move or remove the piece if players should be able to walk there.`];
}

/** 이 맵의 방에서 쓰임에 안 맞는 가구 이름(위층) — 방 기록(hand-layout-room)의 쓰임과 가구 이름표로(src/ai/v2/place/roomPurpose.ts). */
function offPurposeLabels(project: Project, map: GameMap): Set<string> {
  return new Set(offPurposeProps(project, map).flatMap((room) => room.props.map((prop) => prop.label)));
}

/** 철거한 집 자리의 하층 바닥으로 복원할 통행 가능 지면 타일을 주변 우선으로 추론한다. */
function inferReplacementGroundTile(map: GameMap, tileset: TilesetDef | undefined, clearedCells: readonly { x: number; y: number }[]): number {
  const clearedSet = new Set(clearedCells.map((c) => c.y * map.width + c.x));
  const counts = new Map<number, number>();
  const isWalkableGround = (tileId: number): boolean => {
    if (tileId < 0 || tileId === TILE.EMPTY) return false;
    const pf = tileset?.passability?.[tileId];
    if (pf && !pf.up && !pf.down && !pf.left && !pf.right) return false;
    const role = tileset?.tileMeta?.[tileId]?.role;
    if (role === "wall" || role === "roof" || role === "prop" || role === "water") return false;
    return true;
  };
  let minX = map.width, minY = map.height, maxX = -1, maxY = -1;
  for (const c of clearedCells) {
    if (c.x < minX) minX = c.x;
    if (c.y < minY) minY = c.y;
    if (c.x > maxX) maxX = c.x;
    if (c.y > maxY) maxY = c.y;
  }
  for (let y = Math.max(0, minY - 2); y <= Math.min(map.height - 1, maxY + 2); y += 1) {
    for (let x = Math.max(0, minX - 2); x <= Math.min(map.width - 1, maxX + 2); x += 1) {
      const idx = y * map.width + x;
      if (clearedSet.has(idx) || (map.upperTiles[idx] ?? -1) >= 0) continue;
      const t = map.lowerTiles[idx] ?? -1;
      if (isWalkableGround(t)) counts.set(t, (counts.get(t) ?? 0) + 1);
    }
  }
  if (counts.size === 0) {
    for (let i = 0; i < map.lowerTiles.length; i += 1) {
      if (clearedSet.has(i) || (map.upperTiles[i] ?? -1) >= 0) continue;
      const t = map.lowerTiles[i] ?? -1;
      if (isWalkableGround(t)) counts.set(t, (counts.get(t) ?? 0) + 1);
    }
  }
  let best = -1, bestCount = 0;
  for (const [tileId, count] of counts) {
    if (count > bestCount) { best = tileId; bestCount = count; }
  }
  return best;
}
