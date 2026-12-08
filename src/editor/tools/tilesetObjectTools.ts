// 팩 프리셋 물체(구조물 킷, learnedFrom "pack-preset")와 공방에서 그려 칩셋에 구운 물체(learnedFrom "workshop",
// id workshop:…, project/workshopTiles.ts)를 조수가 이름으로 찍는 도구.
//
// 사람 팔레트 킷(list_structure_kits)은 「사람 스탬프 전용」이라 조수가 쓰지 않는다. 팩 프리셋 물체는
// 사용자가 팩을 올릴 때 프리셋이 심은 것이고, 그 타일셋에서 여러 칸 물체를 놓는 유일한 길이다
// (가로등·자판기처럼 칸이 여러 개면 번호를 하나씩 칠하다 어긋난다). 배경: openwiki/teaching-assistant-tilesets.md

import type { GameMap, Project, SectionStructureKitDef, TilesetDef } from "@/project/types";
import { isPassable } from "@/project/collision";
import { preloadBundledJson } from "@/project/defaults/bundledJson";
import { bundledTilesetById, preloadBundledTilesetDefinitions } from "@/project/defaults/defaultAssets";
import { readTileset } from "@/project/lazyTilesetRead";
import { formatNonEntrancePartsNote, resolveKitParts } from "@/project/kitSemantics";
import { lookKit } from "@/project/kitLook";
import { footprintFromUpper, footprintRefusal } from "@/project/objectFootprint";
import { checkKitPlacement } from "@/project/kitPlacementRules";
import { appendStructurePlacement, captureStructureTiles, structureRectFitsMap } from "@/project/structurePlacements";
import {
  findSharedPrefabSourceTilesetIds,
  installSharedPrefabOnTileset,
  querySharedPrefabsForTileset,
  sharedPrefabCatalogReady,
  type SharedPrefabEntry,
} from "@/project/sharedPrefabCatalog";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";
import { requireMap } from "./mapHelpers";
import { familyObjectBundlesFor } from "@/project/familyObjectBundles";
import { eraAffinityRank, tilesetEraGroup } from "@/project/mapSettingIntent";
import { BEODEUL_OBJECT_PACK_TAG } from "@/assets/beodeulPlaceableObjects";
import { OBJECT_FILTER_PROPERTIES, collapseVariants, describeObjectFilter, matchesPlace, formatCounts, kitSurface, matchesObjectFilter, objectQueryRank, parseObjectFilter, topCounts, variantFoldCatalog } from "./objectSearch";

const KIND_TAGS = new Set(["decal", "prop", "tall", "wallmount", "door", "overhead"]);

function packObjects(tileset: TilesetDef | undefined): SectionStructureKitDef[] {
  const isBeodeul = tileset?.id === "beodeul_city" || tileset?.family === "oprn-atlas";
  return (tileset?.structureKits ?? []).filter(
    (kit) =>
      kit.learnedFrom === "pack-preset"
      || kit.learnedFrom === "workshop"
      || (!isBeodeul && (kit.learnedFrom === "db-authored" || String(kit.learnedFrom) === "ogv2-carbon-medium")),
  );
}

/** 이 맵에서 찍을 수 있는 물체: 타일셋 자기 것 + 같은 계열 기물 묶음 중 아직 없는 것(찍을 때 이식). */
function listableObjects(project: Project, map: GameMap): { kit: SectionStructureKitDef; source: "tileset" | "family" }[] {
  const tileset = readTileset(project.tilesets, map.tilesetId);
  const own = packObjects(tileset).map(kit => ({ kit, source: "tileset" as const }));
  const ids = new Set((tileset?.structureKits ?? []).map(kit => kit.id));
  const family = familyObjectBundlesFor(project, map.tilesetId)
    .flatMap(bundle => bundle.kits().filter(kit => !ids.has(kit.id)).map(kit => ({ kit, source: "family" as const })));
  return [...own, ...family];
}

/** 계열 묶음에서 id·정확한 이름으로 고른 킷을 이 맵 타일셋에 이식해 단다. */
function installFamilyObject(project: Project, map: GameMap, query: string): SectionStructureKitDef | undefined {
  const readonlyTileset = readTileset(project.tilesets, map.tilesetId);
  if (!readonlyTileset || readonlyTileset.structureKits?.some(kit => kit.id === query)) return undefined;
  for (const bundle of familyObjectBundlesFor(project, map.tilesetId)) {
    const kits = bundle.kits();
    const kit = kits.find(entry => entry.id === query) ?? kits.find(entry => entry.name === query);
    if (kit) {
      const tileset = project.tilesets[map.tilesetId];
      return tileset ? bundle.install(tileset, kit.id) : undefined;
    }
  }
  return undefined;
}

function findSharedStylePrefab(tileset: TilesetDef | undefined, rawQuery: string): SharedPrefabEntry | undefined {
  if (!tileset || !rawQuery || !sharedPrefabCatalogReady()) return undefined;
  const q = rawQuery.trim();
  const entries = querySharedPrefabsForTileset(tileset, { theme: "all" }).entries;
  return entries.find((entry) =>
    entry.installedKitId === q
    || entry.kitId === q
    || `kit:${entry.sourceTilesetId}/${entry.kitId}` === q
    || entry.title === q,
  );
}

/** 같은 화풍(버들류·몬스터 수집류)의 다른 시트 프리팹·건물도 id 나 정확한 이름으로 찾아 온디맨드 이식한다. */
function installSameStylePrefab(project: Project, map: GameMap, query: string): SectionStructureKitDef | undefined {
  const readonlyTileset = readTileset(project.tilesets, map.tilesetId);
  const entry = findSharedStylePrefab(readonlyTileset, query);
  if (!entry) return undefined;
  const target = project.tilesets[map.tilesetId];
  if (!target) return undefined;
  return installSharedPrefabOnTileset(target, entry, (id) => readTileset(project.tilesets, id) ?? bundledTilesetById(id));
}

function objectKind(kit: SectionStructureKitDef): string {
  return kit.ai?.tags?.find((tag) => KIND_TAGS.has(tag)) ?? "prop";
}

function growth(kit: SectionStructureKitDef): { x: boolean; y: boolean } {
  const axis = kit.ai?.growthAxis;
  return { x: axis === "horizontal" || axis === "both", y: axis === "vertical" || axis === "both" };
}

/** 바로 깔기(`place_object`)·이식 프리팹이 id 로 짚는 구조 킷 — id 정확 일치면 크기 제한 없이 찍는다. */
function objectKitById(tileset: TilesetDef | undefined, id: string): SectionStructureKitDef | undefined {
  const kit = (tileset?.structureKits ?? []).find((candidate) => candidate.id === id);
  if (!kit || kit.kind !== "section" || !kit.rows?.length) return undefined;
  return kit;
}

function resolveVehicleDirectionQuery(query: string, dir?: unknown): string {
  const q = query.trim();
  if (!q.startsWith("mc-veh-") || typeof dir !== "string") return q;
  const d = dir.trim().toLowerCase();
  const base = q.replace(/-l$/u, "");
  if (d === "left" || d === "west" || d === "w") return `${base}-l`;
  if (d === "right" || d === "east" || d === "e") return base;
  if (d === "down" || d === "south" || d === "s" || d === "up" || d === "north" || d === "n") {
    const face = d === "down" || d === "south" || d === "s" ? "front" : "back";
    const colorMatch = base.match(/-(black|navy|red|white|beige|green)$/u);
    if (colorMatch) return `mc-veh-car-${face}-a-${colorMatch[1]}`;
    if (base.includes("taxi") || base.includes("police")) return `mc-veh-car-${face}-a-black`;
    return `mc-veh-car-${face}-a`;
  }
  return q;
}

function findObject(tileset: TilesetDef | undefined, query: string, direction?: unknown): SectionStructureKitDef {
  const effectiveQuery = resolveVehicleDirectionQuery(query, direction);
  const objects = packObjects(tileset);
  const byKitId = objects.length === 0 || !objects.some((kit) => kit.id === effectiveQuery) ? objectKitById(tileset, effectiveQuery) : undefined;
  if (byKitId) return byKitId;
  if (objects.length === 0) {
    throw new ToolError("이 맵의 타일셋에는 팩 물체가 없습니다 — 팩 프리셋으로 만든 타일셋, 또는 공방에서 그려 넣은 기물(workshop:…)이 있는 손 도트 실내 칩셋에서만 쓴다.", { code: "no-pack-objects" });
  }
  const needle = effectiveQuery;
  const exact = objects.find((kit) => kit.id === needle) ?? objects.find((kit) => kit.name === needle);
  if (exact) return exact;
  const lowered = needle.toLowerCase();
  const partial = objects.filter((kit) => kit.id.toLowerCase().includes(lowered) || (kit.name ?? "").includes(needle));
  if (partial.length === 1) return partial[0]!;
  const hint = (partial.length > 1 ? partial : objects).slice(0, 8).map((kit) => `${kit.id}(${kit.name})`).join(", ");
  throw new ToolError(
    `물체를 찾지 못했습니다: "${query}"${partial.length > 1 ? " — 여러 개가 맞습니다" : ""}. 후보: ${hint}. list_tileset_objects 로 id 를 확인하세요.`,
    { code: "object-not-found" },
  );
}

function positiveInt(value: unknown, name: string, fallback: number): number {
  if (value === undefined) return fallback;
  if (!Number.isInteger(value) || (value as number) < 1 || (value as number) > 64) {
    throw new ToolError(`${name} 는 1~64 정수여야 합니다: ${String(value)}`, { code: "invalid-args" });
  }
  return value as number;
}

function roadUnder(project: Project, map: GameMap, x: number, y: number): boolean {
  const tileset = readTileset(project.tilesets, map.tilesetId);
  const tile = map.lowerTiles[y * map.width + x] ?? -1;
  const meta = tile >= 0 ? tileset?.tileMeta?.[tile] : undefined;
  if (!meta || (/보도|인도|광장/u.test(meta.label ?? "") && !/횡단보도/u.test(meta.label ?? ""))) return false;
  return meta.tags?.includes("road") === true;
}

function wallUnder(project: Project, map: GameMap, x: number, y: number, allowIndoorWall = false): boolean {
  const tileset = readTileset(project.tilesets, map.tilesetId);
  const idx = y * map.width + x;
  const candidates = [
    map.lowerTiles[idx] ?? -1,
    map.lowerOverlayTiles?.[idx] ?? -1,
    map.upperTiles[idx] ?? -1,
  ];
  for (const tile of candidates) {
    if (tile < 0) continue;
    const meta = tileset?.tileMeta?.[tile];
    if (meta?.role === "wall" || meta?.role === "roof") return true;
    if (allowIndoorWall && meta) {
      const label = `${meta.label ?? ""} ${(meta.tags ?? []).join(" ")}`;
      if (/(?:벽|wall|천장|ceiling|기둥|pillar|창|window)/iu.test(label)) return true;
    }
  }
  if (allowIndoorWall && y <= 4 && !isPassable(project, map, x, y)) return true;
  return false;
}

/**
 * 차선 화살표가 중앙선의 어느 쪽에 있는지 본다(우측통행). 2026-09-25 헤드리스 실측: 가로 차도 → 를 중앙선 위(북쪽) 차로에
 * 찍어 역주행 화살표가 됐다. 중앙선을 못 찾으면 말하지 않는다.
 */
function arrowLaneWarning(tileset: TilesetDef | undefined, map: GameMap, objectId: string, x: number, y: number): string | null {
  const laneTile = (id: string): number | undefined => packObjects(tileset).find((kit) => kit.id === id)?.rows[0]?.upperTiles?.[0];
  const horizontal = objectId === "arrow_right" || objectId === "arrow_left";
  const vertical = objectId === "arrow_up" || objectId === "arrow_down";
  if (!horizontal && !vertical) return null;
  const line = laneTile(horizontal ? "lane_line_horizontal" : "lane_line_vertical");
  if (line === undefined) return null;
  const span = horizontal ? map.height : map.width;
  const at = (i: number): number => horizontal ? map.upperTiles[i * map.width + x]! : map.upperTiles[y * map.width + i]!;
  let nearest: number | null = null;
  for (let i = 0; i < span; i += 1) {
    if (at(i) === line && (nearest === null || Math.abs(i - (horizontal ? y : x)) < Math.abs(nearest - (horizontal ? y : x)))) nearest = i;
  }
  if (nearest === null) return null;
  const pos = horizontal ? y : x;
  const wrong = objectId === "arrow_right" ? pos < nearest
    : objectId === "arrow_left" ? pos > nearest
    : objectId === "arrow_up" ? pos < nearest
    : pos > nearest;
  if (!wrong) return null;
  const rule = horizontal
    ? `가로 차도는 → 가 중앙선(${nearest}행) 아래 차로, ← 가 위 차로`
    : `세로 차도는 ↑ 가 중앙선(${nearest}열) 오른쪽 차로, ↓ 가 왼쪽 차로`;
  return `차선 화살표가 반대 차로에 있습니다(우측통행: ${rule}). 역주행 표시가 되니 다른 차로로 옮기세요.`;
}

/**
 * 중앙선은 칸 한가운데에 선이 그려진 1칸 물체다 — 차도 폭이 짝수면 어느 줄에 찍어도 반 칸 치우친다
 * (2026-09-25 헤드리스 실측: 6칸 차도에서 차로가 3.5칸·2.5칸). 홀수 폭 차도의 가운데 줄을 알려 준다.
 */
function centerLineWarning(project: Project, map: GameMap, objectId: string, x: number, y: number): string | null {
  const horizontal = objectId === "lane_line_horizontal";
  if (!horizontal && objectId !== "lane_line_vertical") return null;
  const road = (i: number): boolean => horizontal ? roadUnder(project, map, x, i) : roadUnder(project, map, i, y);
  const pos = horizontal ? y : x;
  if (!road(pos)) return null;
  let start = pos;
  let end = pos;
  while (start > 0 && road(start - 1)) start -= 1;
  while (end < (horizontal ? map.height : map.width) - 1 && road(end + 1)) end += 1;
  const width = end - start + 1;
  const axis = horizontal ? "행" : "열";
  if (width % 2 === 0) {
    return `차도 폭이 ${width}칸(짝수)이라 중앙선이 반 칸 치우칩니다 — 중앙선은 칸 한가운데에 그려진다. 차도를 홀수 폭(5·7칸)으로 다시 깔고 가운데 ${axis}에 찍으세요.`;
  }
  const middle = start + (width - 1) / 2;
  return pos === middle ? null : `중앙선이 차도 가운데(${middle}${axis})가 아닙니다 — ${start}~${end}${axis} 차도의 가운데 ${axis}은 ${middle}.`;
}

const listTilesetObjects: ToolDefinition = {
  name: "list_tileset_objects",
  description:
    "현재 타일셋과 같은 화풍(버들류 16px 3/4 · 몬스터 수집류 GBA풍)의 여러 칸 물체·건물 프리팹 목록 — 버들항 기본 기물, 팩 프리셋의 가로등·신호등·자판기·벤치·창문·문·차선·횡단보도, 공방 기물(workshop:…), 같은 화풍의 다른 시트 건물·소품까지 이름으로 찾는다. "
    + "scope:'style' 을 주거나 현재 시트에 맞는 낱말이 0건이면 같은 화풍의 전체 시트 프리팹(source:'style', sourceTilesetId)까지 함께 보여 주며, 찍을 때 그 칸만 현재 맵 타일셋에 자동 이식된다. "
    + "id·이름·크기·태그·놓는 면·종류(decal 바닥 표시/prop 막힘/tall 밑줄만 막힘/wallmount 벽·옥상 부착/door 문/overhead 머리 위)·이어 찍기 축. "
    + "place(장소·용도)·surface(floor/water/wall)·maxWidth·maxHeight 로 거르고, 이름·태그가 질의와 정확히 같은 물체부터 보여 준다. "
    + "같은 이름(또는 이름 A·B·C) 변형은 한 행으로 접고 variantIds 에 남긴다. 행 id 를 지정 없이 찍으면 도구가 프로젝트 열쇠와 자리로 변형을 고른다. "
    + "응답 = 요약(총 수·많은 태그) + 앞 limit 개(기본 40) + nextOffset. 놓을 때는 stamp_tileset_object.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      query: { type: "string", description: "선택. 이름·id·설명·태그에 든 낱말로 거른다. 사용자가 말한 물건·건물 이름을 그대로 넣는다." },
      scope: { type: "string", enum: ["map", "style"], description: "선택. map(기본: 현재 맵 시트 + 계열 기본 기물, 0건이면 자동으로 같은 화풍 전체 검색) · style(같은 화풍의 다른 모든 시트 건물·프리팹까지 통합 검색)" },
      ...OBJECT_FILTER_PROPERTIES,
      limit: { type: "integer", minimum: 1, maximum: 200, description: "선택. 한 번에 보일 개수(기본 40)" },
      offset: { type: "integer", minimum: 0, description: "선택. 건너뛸 개수(data.nextOffset)" },
    },
    required: ["mapId"],
  },
  prepare(args) {
    const wantsStyle = args.scope === "style" || (typeof args.query === "string" && args.query.trim().length > 0);
    return wantsStyle ? preloadBundledJson(["sharedPrefabCatalog"]) : Promise.resolve();
  },
  run(project, args): ToolExecResult {
    const map = requireMap(project, args.mapId as string);
    const tileset = readTileset(project.tilesets, map.tilesetId);
    const query = typeof args.query === "string" ? args.query.trim() : "";
    const scope = args.scope === "style" ? "style" : "map";
    const filter = parseObjectFilter(args);
    const limit = args.limit === undefined ? 40 : Math.max(1, Math.min(200, Number(args.limit)));
    const offset = args.offset === undefined ? 0 : Math.max(0, Number(args.offset));
    const words = query.toLocaleLowerCase().split(/\s+/u).filter(Boolean);
    const ranked = listableObjects(project, map)
      .map(({ kit, source }, index) => {
        const searchable = { id: kit.id, name: kit.name ?? kit.id, tags: kit.ai?.tags ?? [], width: kit.width, height: kit.height,
          surface: kitSurface(kit), ...(kit.ai?.description ? { description: kit.ai.description } : {}) };
        return { kit, source, searchable, index, rank: objectQueryRank(searchable, query), placed: matchesPlace(searchable, filter.place) };
      })
      .filter(({ kit, searchable }) => {
        if (query.normalize("NFKC").toLocaleLowerCase().trim() === BEODEUL_OBJECT_PACK_TAG.normalize("NFKC").toLocaleLowerCase()) {
          return (kit.ai?.tags ?? []).includes(BEODEUL_OBJECT_PACK_TAG) && matchesObjectFilter(searchable, filter);
        }
        const fields = [kit.id, kit.name ?? "", kit.ai?.description ?? "", ...(kit.ai?.tags ?? [])].map(value => value.toLocaleLowerCase());
        return words.every(word => fields.some(field => field.includes(word))) && matchesObjectFilter(searchable, filter);
      })
      .sort((a, b) => Number(b.placed) - Number(a.placed) || a.rank - b.rank || a.index - b.index);
    const collapsed = collapseVariants(ranked.map(entry => ({ ...entry, id: entry.kit.id, name: entry.kit.name ?? entry.kit.id, tilesetId: map.tilesetId, foldCatalog: variantFoldCatalog(entry.kit.ai?.description, entry.kit.ai?.tags) })));
    const ownIds = new Set(collapsed.map((row) => row.id));
    const includeStyle = (scope === "style" || (collapsed.length === 0 && query.length > 0)) && sharedPrefabCatalogReady() && Boolean(tileset);
    const mapEra = tileset ? tilesetEraGroup(tileset) : undefined;
    const styleEntries = includeStyle && tileset
      ? querySharedPrefabsForTileset(tileset, { theme: "all", ...(query ? { query } : {}) }).entries
        .filter((entry) => {
          if (ownIds.has(entry.installedKitId) || ownIds.has(entry.kitId)) return false;
          const searchable = {
            id: entry.installedKitId,
            name: entry.title,
            tags: [entry.sourceTilesetName, entry.theme],
            width: entry.width,
            height: entry.height,
            surface: "floor" as const,
          };
          return matchesObjectFilter(searchable, filter);
        })
        .map((entry, idx) => ({
          entry,
          idx,
          affinity: eraAffinityRank({
            mapTilesetId: tileset.id,
            mapFamily: tileset.family,
            mapEra,
            mapNote: map.note,
            entryTilesetId: entry.sourceTilesetId,
            query,
          }),
        }))
        .sort((a, b) => b.affinity - a.affinity || a.idx - b.idx)
        .map(({ entry }) => entry)
      : [];
    const ownRows = collapsed.map(({ kit, source, searchable, variantIds }) => {
      const axes = growth(kit);
      return {
        id: kit.id,
        name: kit.name ?? kit.id,
        width: kit.width,
        height: kit.height,
        kind: objectKind(kit),
        surface: searchable.surface,
        ...(source === "family" ? { source } : {}),
        ...(variantIds ? { variantIds } : {}),
        ...(kit.ai?.tags?.length ? { tags: kit.ai.tags } : {}),
        ...(axes.x || axes.y ? { repeat: axes.x && axes.y ? "x,y" : axes.x ? "x" : "y" } : {}),
        ...(kit.ai?.description ? { description: kit.ai.description } : {}),
      };
    });
    const styleRows = styleEntries.map((entry) => ({
      id: entry.installedKitId,
      name: `${entry.title} [${entry.sourceTilesetName}]`,
      width: entry.width,
      height: entry.height,
      kind: entry.use === "structure" ? "tall" : "prop",
      surface: "floor" as const,
      source: "style" as const,
      sourceTilesetId: entry.sourceTilesetId,
      tags: [entry.sourceTilesetName, entry.theme],
    }));
    const allRows = [...ownRows, ...styleRows];
    const objects = allRows.slice(offset, offset + limit);
    const total = allRows.length;
    const folded = ranked.length - collapsed.length;
    const placedCount = filter.place === undefined ? 0 : ranked.filter(entry => entry.placed).length;
    const label = [query && `"${query}"`, describeObjectFilter(filter)].filter(Boolean).join(" · ");
    // 거의 모든 행에 붙은 태그(묶음 이름·「현대 도시」)는 요약에서 뺀다 — 장소·용도 태그가 보여야 다음 질의를 좁힌다.
    const commonTags = new Set(total > 4 ? topCounts(ranked.flatMap(({ kit }) => kit.ai?.tags ?? []), 50)
      .filter(({ count }) => count >= total * 0.8).map(({ value }) => value) : []);
    const tagCounts = topCounts(ranked.flatMap(({ kit }) => (kit.ai?.tags ?? []).filter(tag => !commonTags.has(tag) && !KIND_TAGS.has(tag))));
    const familyCount = ranked.filter(({ source }) => source === "family").length;
    return {
      summary: total === 0
        ? `${map.name} 타일셋(${map.tilesetId})과 같은 화풍에 ${label ? `${label} 에 맞는 ` : ""}물체가 없습니다. 다른 칩셋 소품 킷은 list_spatial_designs({kind:"object", query}) 로 찾고 stamp_object 로 놓는다 — 거기에도 없으면 store_search 나 ask_missing_tiles 로 스토어에서 찾는다.`
        : `${map.name} 타일셋의 물체 ${total}개${label ? `(${label})` : ""}${familyCount ? ` — 계열 묶음 ${familyCount}개 포함` : ""}${styleRows.length ? ` · 같은 화풍 타 시트 ${styleRows.length}개 포함` : ""}${folded ? ` · 변형 ${folded}개는 variantIds 로 접음` : ""}${filter.place !== undefined ? ` · 장소 맞음 ${placedCount}개가 앞` : ""}`
          + `${total > objects.length ? ` · ${offset + 1}~${offset + objects.length}번째` : ""}${tagCounts.length ? ` · 많은 태그: ${formatCounts(tagCounts)}` : ""}`,
      data: { tilesetId: map.tilesetId, total, objects, ...(offset + limit < total ? { nextOffset: offset + limit } : {}),
        ...(tagCounts.length ? { topTags: tagCounts } : {}) },
    };
  },
};

const stampTilesetObject: ToolDefinition = {
  name: "stamp_tileset_object",
  description:
    "버들항 기본 기물·팩 프리셋 물체·같은 화풍(버들류/몬스터 수집류)의 다른 시트 건물·프리팹 하나를 at(왼쪽 위 칸) 또는 base(땅에 닿는 맨 아래 줄 왼쪽 칸)에 원형 그대로 찍는다(위층). objectId = list_tileset_objects 의 id(예: 'shared:beodeul_city:bd-house-cafe', 'bd-object:…') 또는 정확한 이름. "
    + "막힌 밑칸(발)이 옥상·외벽·벽·천장·허공·물 위거나 그림이 다른 물체와 겹치면 거부하고 가장 가까운 빈 바닥 자리(at·base)를 알려 준다 — 그 자리로 다시 부른다. 한 줄 높이 소품은 탁자·카운터·상자 같은 다른 물체 위에 올릴 수 있다(자동으로 4층). "
    + "repeat {x,y} 는 이어 찍을 수 있는 물체(차선·횡단보도·벤치·울타리)만 — 그 축으로 물체 크기만큼 붙여 반복한다. "
    + "이미 위층 타일이 있는 칸은 overwrite:true 가 없으면 거부한다. 문(door)은 외벽 맨 아래 줄에, 창·간판(wallmount)은 외벽·옥상 안에만(밖에 걸치면 거부) 찍는다. "
    + "횡단보도는 차도 칸에만, 차선 화살표는 우측통행 차로에만(반대 차로면 거부). "
    + "결과에 막힌 칸(blockedCells)과 문 칸(doorCells, 이동 이벤트 자리)을 돌려준다.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      objectId: { type: "string", description: "물체 id(예: \"street_lamp_left\", \"mc-veh-police-a\", \"shared:beodeul_city:bd-house-cafe\") 또는 정확한 이름" },
      direction: { type: "string", enum: ["right", "left", "down", "up"], description: "선택. 차량(mc-veh-*) 방향: right(오른쪽 →), left(왼쪽 ←, -l 키트), down(남향 ↓), up(북향 ↑)" },
      at: { type: "object", properties: { x: { type: "integer" }, y: { type: "integer" } }, required: ["x", "y"], description: "물체 왼쪽 위 칸. at 대신 base 를 줘도 된다" },
      base: {
        type: "object", properties: { x: { type: "integer" }, y: { type: "integer" } }, required: ["x", "y"],
        description: "물체가 땅에 닿는 맨 아래 줄의 왼쪽 칸. 키 큰 물체(가로등 1×3 등)는 이쪽이 쉽다 — at = (base.x, base.y - 높이 + 1)",
      },
      repeat: {
        type: "object",
        properties: { x: { type: "integer", minimum: 1 }, y: { type: "integer", minimum: 1 } },
        description: "선택. 이어 찍기 횟수(기본 1). 예: 횡단보도 5칸 세로 = {y:5}",
      },
      overwrite: { type: "boolean", description: "이미 위층 타일이 있는 칸을 덮어쓸지(기본 false)" },
      leftHandTraffic: { type: "boolean", description: "차선 화살표를 왼쪽 통행으로 그릴 때만 true(기본 우측통행 검사)" },
    },
    required: ["mapId", "objectId"],
  },
  invalidArgsExample: { mapId: "city", objectId: "street_lamp_left", base: { x: 4, y: 11 } },
  async prepare(args) {
    const raw = String(args.objectId ?? "").trim();
    if (!raw) return;
    await preloadBundledJson(["sharedPrefabCatalog"]);
    const sharedMatch = /^shared:([^:]+):/u.exec(raw) ?? /^kit:([^/]+)\//u.exec(raw);
    const sourceIds = sharedMatch?.[1] ? [sharedMatch[1]] : findSharedPrefabSourceTilesetIds(raw);
    if (sourceIds.length > 0) {
      await preloadBundledTilesetDefinitions(sourceIds);
    }
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const rawObjectId = String(args.objectId ?? "").trim();
    const localTileset = readTileset(draft.tilesets, map.tilesetId);
    const localQuery = resolveVehicleDirectionQuery(rawObjectId, args.direction);
    const localExact = objectKitById(localTileset, localQuery) !== undefined
      || packObjects(localTileset).some((kit) => kit.id === localQuery || kit.name === localQuery);
    const familyInstalled = localExact
      ? undefined
      : (installFamilyObject(draft, map, rawObjectId) ?? installSameStylePrefab(draft, map, rawObjectId));
    const effectiveObjectId = familyInstalled?.id ?? rawObjectId;
    const tileset = readTileset(draft.tilesets, map.tilesetId);
    // 조수 실행이면 이 게임의 변형 그림으로(같은 칸 크기·같은 막힌 칸) — 이름으로 찾은 «우물» 도 그 게임의 우물이 된다. 사람 편집은 고른 킷 그대로.
    const flatAt = args.at === undefined && args.base === undefined && Number.isInteger(args.x) && Number.isInteger(args.y)
      ? { x: args.x as number, y: args.y as number }
      : undefined;
    const spot = (args.at ?? args.base ?? flatAt) as { x?: unknown; y?: unknown } | undefined;   // 집 벌의 집마다 변형을 고르는 씨(자리)
    const kit = lookKit(tileset, findObject(tileset, effectiveObjectId, args.direction), undefined, `${map.id}|${String(spot?.x)}|${String(spot?.y)}`) as SectionStructureKitDef;
    const base = args.base as { x?: unknown; y?: unknown } | undefined;
    const at = base !== undefined && args.at === undefined
      ? { x: base.x, y: Number.isInteger(base.y) ? (base.y as number) - kit.height + 1 : base.y }
      : (args.at ?? flatAt) as { x?: unknown; y?: unknown } | undefined;
    if (!at || !Number.isInteger(at.x) || !Number.isInteger(at.y)) {
      throw new ToolError("at(왼쪽 위 칸) 또는 base(맨 아래 줄 왼쪽 칸) 중 하나를 {x, y} 정수 좌표로 주세요.", { code: "invalid-args", mapId: map.id });
    }
    const repeat = (args.repeat ?? {}) as { x?: unknown; y?: unknown };
    const repeatX = positiveInt(repeat.x, "repeat.x", 1);
    const repeatY = positiveInt(repeat.y, "repeat.y", 1);
    const axes = growth(kit);
    if ((repeatX > 1 && !axes.x) || (repeatY > 1 && !axes.y)) {
      throw new ToolError(`${kit.id}(${kit.name}) 은 ${repeatX > 1 && !axes.x ? "가로" : "세로"}로 이어 찍는 물체가 아닙니다 — 여러 개가 필요하면 좌표를 바꿔 따로 찍으세요.`, { code: "not-repeatable", mapId: map.id });
    }
    const ox = at.x as number;
    const oy = at.y as number;
    const width = kit.width * repeatX;
    const height = kit.height * repeatY;
    if (ox < 0 || oy < 0 || ox + width > map.width || oy + height > map.height) {
      throw new ToolError(
        `${kit.id} ${width}×${height} 이 맵(${map.width}×${map.height})을 벗어납니다 — at (${ox},${oy}).`,
        { code: "out-of-bounds", mapId: map.id, x: ox, y: oy },
      );
    }
    const writes: { index: number; x: number; y: number; layer: "lowerTiles" | "upperTiles" | "upperOverlayTiles"; tile: number }[] = [];
    for (let ry = 0; ry < repeatY; ry += 1) for (let rx = 0; rx < repeatX; rx += 1) {
      kit.rows.forEach((row, dy) => {
        for (let dx = 0; dx < kit.width; dx += 1) {
          const x = ox + rx * kit.width + dx;
          const y = oy + ry * kit.height + dy;
          const index = y * map.width + x;
          const upper = row.upperTiles?.[dx] ?? -1;
          const lower = row.tiles[dx] ?? -1;
          if (upper >= 0) writes.push({ index, x, y, layer: "upperTiles", tile: upper });
          if (lower >= 0) writes.push({ index, x, y, layer: "lowerTiles", tile: lower });
        }
      });
    }
    // 가게 입구: 차양 윗줄(줄무늬)이 문 윗칸을 덮고, 문 아랫칸은 차양 그늘 줄 위에 그린다(작가 모텔·유리 상가).
    // 한 칸에 위층 타일은 하나라, 찍는 순서와 상관없이 이 규칙으로 겹침을 푼다.
    const kind = objectKind(kit);
    const overheadKits = packObjects(tileset).filter((other) => objectKind(other) === "overhead");
    const overheadTop = new Set(overheadKits.flatMap((other) => other.rows.slice(0, -1).flatMap((row) => row.upperTiles ?? [])));
    const overheadShade = new Set(overheadKits.flatMap((other) => other.rows.at(-1)?.upperTiles ?? []));
    const doorTiles = new Set(packObjects(tileset).filter((other) => objectKind(other) === "door").flatMap((other) => other.rows.flatMap((row) => row.upperTiles ?? [])));
    const keepExisting = (w: (typeof writes)[number]): boolean => {
      if (w.layer !== "upperTiles") return false;
      const here = map.upperTiles[w.index]!;
      return (kind === "door" && overheadTop.has(here)) || (kind === "overhead" && doorTiles.has(here) && overheadShade.has(w.tile));
    };
    const replacesExisting = (w: (typeof writes)[number]): boolean => {
      const here = map.upperTiles[w.index]!;
      return (kind === "door" && overheadShade.has(here)) || (kind === "overhead" && doorTiles.has(here) && overheadTop.has(w.tile));
    };
    const kept = writes.filter(keepExisting);
    if (kept.length > 0) writes.splice(0, writes.length, ...writes.filter((w) => !keepExisting(w)));
    // 탁자·조리대·상자 위 소품(한 줄 높이): 3층이 이미 찼으면 4층에 올린다 — 탁자 위 찻잔, 상자 위 등잔, 조리대 위 냄비.
    // 예전에는 「위층에 이미 타일」로 거부해 조수가 소품을 맨바닥에 흩었다(2026-09-28 REFMAP 헤드리스 시험).
    let stacked = 0;
    if (args.overwrite !== true && kit.height === 1) {
      for (const w of writes) {
        if (w.layer !== "upperTiles") continue;
        const here = map.upperTiles[w.index]!;
        if (here >= 0 && here !== w.tile && (map.upperOverlayTiles?.[w.index] ?? -1) < 0 && !replacesExisting(w)) { w.layer = "upperOverlayTiles"; stacked += 1; }
      }
    }
    if (args.overwrite !== true) {
      const clash = writes.find((w) => w.layer === "upperTiles" && map.upperTiles[w.index]! >= 0 && map.upperTiles[w.index] !== w.tile
        && !replacesExisting(w));
      if (clash) {
        throw new ToolError(
          `(${clash.x},${clash.y}) 위층에 이미 타일 ${map.upperTiles[clash.index]} 이 있습니다 — 다른 자리를 고르거나 overwrite:true.`,
          { code: "occupied-cell", mapId: map.id, x: clash.x, y: clash.y },
        );
      }
    }
    // 발자국 검사(project/objectFootprint.ts, 2026-10-21): 서는 물건·바닥 무늬의 발이 허공·벽·천장·물·구조물 위거나
    // 그림이 다른 물체와 겹치면 거부하고, 가장 가까운 빈 바닥 자리를 알려 준다. 탁자 위 한 줄 소품(4층 올림)·다리·벽 걸이는 아래 옛 규칙이 본다.
    const footLabel = `${kit.id} ${kit.name ?? ""}`;
    // 물 위에 놓는 기물(킷 태그 «물 위» — 뗏목·부표·수련·징검돌): 발이 물 위여야 한다. 뭍의 발자국 검사 대신 놓기 규칙(kitPlacementRules — 모든 칸이 물)이 본다.
    const onWaterKit = kit.ai?.tags?.includes("물 위") === true;
    if (onWaterKit && tileset) {
      for (let ry = 0; ry < repeatY; ry += 1) for (let rx = 0; rx < repeatX; rx += 1) {
        const broken = checkKitPlacement(map, tileset, kit.id, kit, ox + rx * kit.width, oy + ry * kit.height);
        if (broken) throw new ToolError(broken, { code: "kit-placement-rule", mapId: map.id, x: ox, y: oy });
      }
    }
    const footExempt = /\bbridge\b|footbridge|다리|널다리|돌다리|torch-wall|벽 횃불|횃불|arch-|벽 아치|stairs-up-face|banner|현수막|niche|벽감|chains|사슬|vines|담쟁이/iu.test(footLabel)
      || kit.ai?.tags?.includes("on-road") === true || /^mc-veh-|^jp-prop-(?:car|ad-truck|ricksha|train)|crosswalk|횡단보도|^lane_|^arrow_/iu.test(footLabel);
    if ((kind === "prop" || kind === "tall" || kind === "decal") && args.overwrite !== true && stacked === 0 && !footExempt && !onWaterKit) {
      const upperPattern = new Array<number>(width * height).fill(-1);
      for (const w of writes) if (w.layer === "upperTiles") upperPattern[(w.y - oy) * width + (w.x - ox)] = w.tile;
      const cells = footprintFromUpper(width, height, upperPattern, tileset).map((cell) => (kind === "decal" ? { ...cell, foot: true } : cell));
      const refusal = footprintRefusal(draft, map, cells, ox, oy, `${kit.id}(${kit.name ?? kit.id}) ${width}×${height}`);
      if (refusal) throw new ToolError(refusal.message, { code: refusal.code, mapId: map.id, ...(refusal.suggestion ? refusal.suggestion.at : { x: ox, y: oy }) });
    }
    // 땅에 서는 물체의 막힌 칸이 옥상·외벽·물 위면 거부한다 — 좌표를 「서 있는 칸」으로 착각한 흔한 실수다
    // (2026-09-24 헤드리스 실측: 보도 가로등 at 을 밑칸으로 줘서 건물 옥상 위에 세웠다).
    if ((kind === "prop" || kind === "tall") && !onWaterKit) {
      const tileset = readTileset(draft.tilesets, map.tilesetId);
      const kitLabel = `${kit.id} ${kit.name ?? ""}`;
      const isBridge = /\bbridge\b|footbridge|다리|널다리|돌다리/iu.test(kitLabel) && !/말뚝|기둥|post|pier-hut/iu.test(kitLabel);
      const isWallMount = /torch-wall|벽 횃불|횃불|arch-bars|arch-dark|arch-open|arch-water|벽 아치|철창 아치|stairs-up-face|올라가는 계단|banner|현수막|niche|벽감|chains|사슬|vines|담쟁이/iu.test(kitLabel);
      const isRoadAllowed = kit.ai?.tags?.includes("on-road") === true || /^mc-veh-|^jp-prop-(?:car|ad-truck|ricksha|train)|^mc-crosswalk-|crosswalk|횡단보도/iu.test(kitLabel);
      // 탁자·카운터(겹침 재료 fence) 위나 다른 물체 위에 올리는 한 줄 소품은 받는다 — 벽·지붕·물 위만 거부.
      const onFurniture = (w: (typeof writes)[number]) => kit.height === 1 && !wallUnder(draft, map, w.x, w.y)
        && (w.layer === "upperOverlayTiles" || [map.lowerTiles[w.index] ?? -1, map.lowerOverlayTiles?.[w.index] ?? -1]
          .some((t) => t >= 0 && tileset?.tileMeta?.[t]?.tags?.includes("fence") === true));
      const bad = !isBridge && !isWallMount && writes.find((w) => (w.layer === "upperTiles" || w.layer === "upperOverlayTiles") && tileset?.passability[w.tile] && !Object.values(tileset.passability[w.tile]!).some(Boolean)
        && !onFurniture(w) && (wallUnder(draft, map, w.x, w.y) || !isPassable(draft, map, w.x, w.y)));
      if (bad) {
        throw new ToolError(
          `${kit.id} 의 밑칸 (${bad.x},${bad.y}) 이 옥상·외벽·물·다른 물체 위입니다 — 보도·잔디 같은 걷는 바닥에 밑이 오게 하세요. `
          + `at 은 물체의 왼쪽 위 칸이다(높이 ${kit.height}). 밑칸 기준으로 주려면 base:{x,y}.`,
          { code: "object-on-blocked", mapId: map.id, x: bad.x, y: bad.y },
        );
      }
      // 차도 한가운데 표지판·가로등은 길을 막는다(2026-09-24 헤드리스 실측). 차량·횡단보도·교통 콘만 차도에 선다.
      const onRoad = !isRoadAllowed && writes.find((w) => w.layer === "upperTiles"
        && tileset?.passability[w.tile] && !Object.values(tileset.passability[w.tile]!).some(Boolean) && roadUnder(draft, map, w.x, w.y));
      if (onRoad) {
        throw new ToolError(
          `${kit.id} 의 밑칸 (${onRoad.x},${onRoad.y}) 이 차도 위입니다 — 가로등·표지판·신호등은 차도 옆 보도에 세운다(교통 콘만 차도 위).`,
          { code: "object-on-road", mapId: map.id, x: onRoad.x, y: onRoad.y },
        );
      }
    }
    // 경고로는 모델이 고치지 않았다(2026-09-25 재시험: 화살표 역주행·보도 위 횡단보도·외벽 밖 창을 경고만 받고 그대로 뒀다) — 거부한다.
    if (kit.id.startsWith("crosswalk_")) {
      const off = writes.find((w) => w.layer === "upperTiles" && !roadUnder(draft, map, w.x, w.y));
      if (off) {
        throw new ToolError(
          `횡단보도 칸 (${off.x},${off.y}) 이 차도 밖입니다 — 횡단보도는 차도 폭 전체에만 찍는다(보도·광장 위에 걸치지 않게). 차도 줄을 확인하고 repeat 를 차도 폭에 맞추세요.`,
          { code: "crosswalk-off-road", mapId: map.id, x: off.x, y: off.y },
        );
      }
    }
    if (kit.id.startsWith("crosswalk_")) {
      // 교차로에 「횡단보도 테두리 차도」 재료를 깔면 둘레에 줄이 이미 그려진다 — 물체를 붙여 찍으면 두 겹 줄무늬가 된다(2026-09-25 재시험).
      const painted = (x: number, y: number): boolean => {
        if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
        const tile = map.lowerTiles[y * map.width + x] ?? -1;
        return tile >= 0 && (tileset?.tileMeta?.[tile]?.label ?? "").includes("횡단보도");
      };
      const near = writes.find((w) => w.layer === "upperTiles"
        && [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => painted(w.x + dx!, w.y + dy!)));
      if (near) {
        throw new ToolError(
          `(${near.x},${near.y}) 옆이 이미 횡단보도가 그려진 차도 재료입니다 — 교차로 「횡단보도 테두리 차도」 둘레에는 횡단보도 물체를 더 찍지 않는다(줄무늬가 두 겹이 된다).`,
          { code: "crosswalk-doubled", mapId: map.id, x: near.x, y: near.y },
        );
      }
    }
    if (kind === "wallmount") {
      const allowIndoorWall = kit.learnedFrom === "workshop" || map.climate?.mode === "indoor";
      const off = writes.find((w) => w.layer === "upperTiles" && !wallUnder(draft, map, w.x, w.y, allowIndoorWall));
      if (off) {
        throw new ToolError(
          `${kit.id} 의 (${off.x},${off.y}) 칸이 외벽·옥상 밖입니다 — 창·간판·옥상 물체는 외벽·옥상 사각형 안에 다 들어가게 찍는다(${kit.width}×${kit.height}).`,
          { code: "wallmount-off-wall", mapId: map.id, x: off.x, y: off.y },
        );
      }
    }
    const wrongLane = args.leftHandTraffic === true ? null : arrowLaneWarning(tileset, map, kit.id, ox, oy);
    if (wrongLane) throw new ToolError(`${wrongLane} (왼쪽 통행 도시로 일부러 그리는 거면 leftHandTraffic:true)`, { code: "arrow-wrong-lane", mapId: map.id, x: ox, y: oy });
    // 문·창·간판·차양은 그림에 투명한 틈이 있다 — 창 난 벽돌 벽 위에 찍으면 밑 창이 비쳐 두 겹으로 보인다
    // (2026-09-25 헤드리스 실측: 문 위로 창 윗단, 차양 그늘 속 창). 찍는 칸의 벽을 창 없는 짝으로 바꾼다.
    const plainWalls = tileset?.mvPack?.plainWalls;
    let plainSwapped = 0;
    if (plainWalls && (kind === "door" || kind === "wallmount" || kind === "overhead")) {
      for (const w of writes) {
        if (w.layer !== "upperTiles") continue;
        const plain = plainWalls[String(map.lowerTiles[w.index])];
        if (plain !== undefined) { map.lowerTiles[w.index] = plain; plainSwapped += 1; }
      }
    }
    const placementUnits: { rect: { x: number; y: number; w: number; h: number }; before: ReturnType<typeof captureStructureTiles> }[] = [];
    if (kit.kind === "section") {
      for (let ry = 0; ry < repeatY; ry += 1) for (let rx = 0; rx < repeatX; rx += 1) {
        const rect = { x: ox + rx * kit.width, y: oy + ry * kit.height, w: kit.width, h: kit.height };
        if (structureRectFitsMap(rect, map)) placementUnits.push({ rect, before: captureStructureTiles(map, rect) });
      }
    }
    if (writes.some((w) => w.layer === "upperOverlayTiles") && !map.upperOverlayTiles) map.upperOverlayTiles = new Array(map.width * map.height).fill(-1);
    for (const w of writes) map[w.layer]![w.index] = w.tile;
    for (const unit of placementUnits) {
      appendStructurePlacement(map, { kitId: kit.id, rect: unit.rect, before: unit.before, source: "ai" });
    }
    const cells = [...new Map(writes.map((w) => [w.index, w])).values()];
    const blockedCells = cells.filter((c) => !isPassable(draft, map, c.x, c.y)).map((c) => ({ x: c.x, y: c.y }));
    const resolvedParts = resolveKitParts(kit, { x: ox, y: oy }, repeatX, repeatY);
    const entrances = resolvedParts
      .filter((p) => p.kind === "entrance")
      .map((p) => ({ x: p.x, y: p.y, width: p.width, front: p.front ?? { x: p.x, y: p.y + 1 }, note: p.note }));
    const doorCells = kind === "door"
      ? cells.filter((c) => c.y === oy + height - 1).map((c) => ({ x: c.x, y: c.y }))
      : entrances.flatMap((e) => Array.from({ length: e.width }, (_, dx) => ({ x: e.x + dx, y: e.y })));
    const warnings: string[] = [];
    if (kind === "door" && doorCells.some((c) => !wallUnder(draft, map, c.x, c.y))) {
      warnings.push("문 아래층이 외벽이 아닙니다 — 문은 외벽 맨 아래 줄에 찍는다.");
    }
    if (kind === "decal" && cells.some((c) => wallUnder(draft, map, c.x, c.y))) {
      warnings.push("바닥 표시가 외벽·옥상 위에 찍혔습니다.");
    }
    const laneWarning = centerLineWarning(draft, map, kit.id, ox, oy);
    if (laneWarning) warnings.push(laneWarning);
    const entranceText = entrances.length
      ? ` · 입구 문 ${entrances.map((e) => `(${e.x},${e.y})${e.width > 1 ? ` 폭${e.width}` : ""} [문앞 (${e.front.x},${e.front.y})]`).join(" ")} — 들어가게 하려면 실내 맵을 만들고 create_transfer_pair 로 이 문 칸에 잇는다`
      : "";
    const partsText = formatNonEntrancePartsNote(resolvedParts);
    return {
      summary: `${map.name}에 ${kit.name}(${kit.id}) ${repeatX * repeatY > 1 ? `${repeatX}×${repeatY}번 ` : ""}찍음${familyInstalled ? " (계열 묶음에서 이 타일셋으로 이식)" : ""} — (${ox},${oy}) ${width}×${height}${stacked ? ` (아래 물체 위 4층에 올림)` : ""}${blockedCells.length ? `, 막힌 칸 ${blockedCells.length}` : ""}${plainSwapped ? `, 밑 벽 ${plainSwapped}칸을 창 없는 벽으로` : ""}${entranceText}${partsText}`,
      ...(warnings.length ? { warnings } : {}),
      data: { objectId: kit.id, footprint: { x: ox, y: oy, w: width, h: height }, blockedCells, ...(doorCells.length ? { doorCells } : {}), ...(entrances.length ? { entrances } : {}), ...(resolvedParts.length ? { parts: resolvedParts } : {}) },
    };
  },
};

export const TILESET_OBJECT_TOOLS: readonly ToolDefinition[] = [listTilesetObjects, stampTilesetObject];
