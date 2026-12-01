import { isRetiredInteriorTileset, retiredInteriorMessage } from "@/project/retiredInteriorTilesets";
import { publicSpatialValue, publicSpatialKind, storageSpatialSource, storageSpatialDesign } from "./spatialPlaceContract";
import { REGION_REFERENCES, PLACE_REFERENCES } from "@/project/regionReferences";
import { preloadRegionReference, readRegionReference } from "@/project/regionReferenceSnapshots";
import { sharedRegionReferences } from '@/project/sharedSpatialReferences';
import { importReferenceScene, preloadRegionReferenceScene, preloadReviewedPlaceScenes, regionReferenceScene, reviewedPlaceScenes } from "@/project/regionReferenceImport";
import { isSharedDesignId, matchesQuery, sharedObjects, sharedPlaces } from "./sharedDesignCatalog";
import { reviewedPlaceIndex } from "@/project/defaults/spatial/reviewedPlaceIndex";
import { prepareSharedObject, sharedDesignDetail } from "./sharedObjectTools";
import { previewSpatialAuthoring } from "@/editor/spatial/preview";
import type { SpatialAuthoringRequest } from "@/editor/spatial/authoringTypes";
import { SpatialCompileError, type SpatialStampTarget } from "@/editor/spatial/compilerTypes";
import { COMBINED_TOWN_TILESET_ID } from "@/project/defaults/constants";
import { isWorldTileset } from "@/project/defaults/worldCoastMapping";
import { WORLD_TERRAIN_BLOCKS } from "@/project/defaults/worldTerrainAutotiles";
import { checkedDocument, designNode, designSlots, own, SpatialOperationError } from "@/project/spatial/domain";
import { boolean, choice, coordinate, id, integer, point, record, rect } from "@/project/spatial/guardValues";
import { resolveSpatialDesign } from "@/project/spatial/resolve";
import type { Project } from "@/project/types";
import type { SpatialAuthoringDocument, SpatialConnection, SpatialId, SpatialOccurrence } from "@/project/spatial/types";
import { authorizeSpatialToolChange, consumeSpatialToolPreview, issueSpatialToolPreview } from "./spatialToolState";
import { collapseVariants, formatCounts, describeObjectFilter, matchesObjectFilter, matchesPlace, objectQueryRank, parseObjectFilter, topCounts, variantFoldCatalog } from "./objectSearch";
import { buildSceneKit, findObjectScene } from "./objectScenes";
import { eraAffinityRank, tilesetEraGroup } from "@/project/mapSettingIntent";
import { isUntouchedMap } from "@/project/projectBlankness";
import { tilesetFamily } from "@/project/tilesetFamily";
import { SPATIAL_APPLY_SCHEMA, SPATIAL_BUILD_SCHEMA, SPATIAL_GET_SCHEMA, SPATIAL_LIST_SCHEMA, SPATIAL_OCCURRENCE_SCHEMA, SPATIAL_UPSERT_SCHEMA } from "./spatialToolSchemas";
import { ToolError, type ToolDefinition } from "./types";
import { referenceManifest, referenceOwnerManifest } from '@/project/tilesetReferences';
import { readSpatialReferenceTool } from './spatialReferenceTools';
import { storeAutoSearchActive } from "@/assetStore/storeAccess";

function foldCatalogFor(project: Project, entry: { id: string; tilesetId?: string | null }): string | undefined {
  if (!entry.id.startsWith("kit:")) return undefined;
  const slash = entry.id.indexOf("/");
  if (slash < 0) return undefined;
  const tilesetId = entry.tilesetId ?? entry.id.slice(4, slash);
  const kit = project.tilesets[tilesetId]?.structureKits?.find((item) => item.id === entry.id.slice(slash + 1));
  return kit ? variantFoldCatalog(kit.ai?.description, kit.ai?.tags) : undefined;
}


const kinds = ["object", "space", "place", "region", "world"] as const;
const collections = { object: "objects", space: "spaces", place: "places", region: "regions", world: "worlds" } as const;
const parseKind = choice(kinds);
const SPATIAL_INACTIVE_MESSAGE = "이 프로젝트에는 장소 저작 문서(spatialAuthoring)가 없다 — 레거시 프로젝트다. "
  + "활성화는 데이터베이스 장소의 「장소 설계 활성화」로만 할 수 있으며 AI 도구로는 못 한다. 비활성 상태에서는 레거시 도구(place_concept 등)를 쓴다.";
function requireSpatialDocument(project: Project) {
  if (project.spatialAuthoring === undefined) throw new ToolError(SPATIAL_INACTIVE_MESSAGE, { code: "spatial-inactive" });
  return checkedDocument(project.spatialAuthoring, project);
}
export function spatialToolDesigns(project: Project) {
  if (project.spatialAuthoring === undefined) return [];
  const document = checkedDocument(project.spatialAuthoring, project);
  return kinds.flatMap(kind => Object.keys(document.library[collections[kind]]).map(key => {
    const node = designNode(document.library, { kind, id: id(key, "designId") });
    const { referenceDocuments, ...design } = node.design;
    return { ...design, ...(referenceDocuments ? { referenceDocuments: referenceDocuments.map(referenceManifest) } : {}), ...(node.kind === "place" ? { placeKind: node.design.kind } : {}),
      kind, children: designSlots(node).map(slot => ({ id: slot.id, source: slot.source, quantity: slot.quantity })) };
  }));
}
function target(value: unknown): SpatialStampTarget | undefined {
  if (value === undefined) return undefined;
  const input = record(value, "target", "mapId rect entry");
  return { mapId: id(input.mapId, "target.mapId"), rect: rect(input.rect, "target.rect"), entry: point(input.entry, "target.entry") };
}
function lookupOccurrence(document: SpatialAuthoringDocument, occurrenceId: SpatialId): SpatialOccurrence {
  const found = document.occurrences[occurrenceId];
  if (!found) throw new ToolError(`Missing occurrence ${occurrenceId}`, { code: "invalid-args" });
  return found;
}
function ancestorChain(document: SpatialAuthoringDocument, occurrenceId: SpatialId): readonly SpatialOccurrence[] {
  const chain: SpatialOccurrence[] = [];
  for (let cursor: SpatialOccurrence | undefined = lookupOccurrence(document, occurrenceId); cursor !== undefined;
    cursor = cursor.parentId === null ? undefined : lookupOccurrence(document, cursor.parentId)) chain.push(cursor);
  return chain;
}
/** The containing root owns the write set: overview entries into a child live on their geography owner's binding. */
function connectionCompileRoot(document: SpatialAuthoringDocument, link: Pick<SpatialConnection, "from" | "to">): SpatialId {
  const fromRoot = ancestorChain(document, link.from.occurrenceId).at(-1);
  const toRoot = ancestorChain(document, link.to.occurrenceId).at(-1);
  if (!fromRoot || !toRoot || fromRoot.id !== toRoot.id) {
    throw new ToolError("link/unlink endpoints must share one occurrence tree — cross-tree connections have no compile scope", { code: "unsupported" });
  }
  return fromRoot.id;
}
/** import_region_reference for reviewed:<id> places (the editor 장소 tab): every map of the place becomes a new map. */
function importReviewedPlace(project: Project, args: Record<string, unknown>) {
  const placeId = String(args.id).slice("reviewed:".length);
  // 폐기된 실내(조수 목록에서 숨긴 검토 장소)는 원본을 불러오기 전에 거부한다 — 원본이 아직 안 왔을 때
  // 「잠시 뒤 다시」 대신 폐기 사유를 돌려주어야 모델이 다시 시도하지 않는다.
  const indexed = reviewedPlaceIndex().find(place => `reviewed:${place.id}` === String(args.id));
  if (indexed && !sharedPlaces().some(entry => entry.id === String(args.id))) {
    throw new ToolError(retiredInteriorMessage(indexed.tilesetId ?? "tibo_interior_expanded"), { code: "retired-interior-tileset" });
  }
  let scenes;
  try { scenes = reviewedPlaceScenes(placeId); }
  catch (error) { throw new ToolError(error instanceof Error ? error.message : String(error), { code: "invalid-args" }); }
  if (scenes.length === 0) throw new ToolError(`${placeId}: 이 장소에는 맵 원본이 없습니다`, { code: "invalid-args" });
  const retired = scenes.find(scene => isRetiredInteriorTileset(scene.tileset.id, scene.tileset));
  if (retired) throw new ToolError(retiredInteriorMessage(retired.tileset.id), { code: "retired-interior-tileset" });
  if (args.mapId !== undefined && scenes.length > 1) {
    throw new ToolError(`${placeId} 는 맵 ${scenes.length}장(층·방)으로 된 장소라 한 맵에 붙일 수 없다 — mapId 를 빼고 새 맵으로 가져오세요`, { code: "invalid-args" });
  }
  const results = scenes.map((scene, index) => {
    try {
      return importReferenceScene(project, scene, args.mapId !== undefined
        ? { mapId: String(args.mapId), x: Number(args.x ?? 0), y: Number(args.y ?? 0) }
        : { ...(args.newMapId !== undefined ? { newMapId: scenes.length === 1 ? String(args.newMapId) : `${String(args.newMapId)}_${index + 1}` } : {}),
            name: scenes.length === 1 ? String(args.name ?? scene.name) : `${String(args.name ?? scenes[0]!.name)} · ${scene.name}` });
    } catch (error) {
      throw new ToolError(error instanceof Error ? error.message : String(error), { code: "invalid-args" });
    }
  });
  return { summary: `검토 장소 ${placeId} → 맵 ${results.map(result => result.mapId).join(", ")}`,
    data: { referenceId: `reviewed:${placeId}`, source: "reviewed", maps: results } };
}
/** 한국어 물건 낱말 → 공용 키트에서 찾을 영어 이름·대신 쓸 물건(list_spatial_designs 가 0건일 때만). */
const OBJECT_QUERY_ALIASES: ReadonlyArray<readonly [RegExp, readonly string[]]> = [
  [/초가집|초가|짚집/u, ["초가", "thatch", "hut", "minka", "cottage", "오두막", "농가"]],
  [/기와집|한옥/u, ["기와", "한옥", "hanok", "giwa", "house"]],
  [/오두막|통나무집|산장/u, ["오두막", "hut", "cabin", "cottage", "shack", "lodge"]],
  [/꽃밭|화단|정원/u, ["꽃", "화단", "flower", "flowerbed", "garden", "planter"]],
  [/울타리|담장|펜스/u, ["울타리", "담장", "fence", "hedge", "wall"]],
  [/가로등|등불|랜턴/u, ["가로등", "등불", "lamp", "lantern", "light"]],
  [/벤치|긴의자|의자/u, ["벤치", "의자", "bench", "chair", "seat"]],
  [/분수대|분수/u, ["분수", "fountain", "well"]],
  [/연못|웅덩이/u, ["연못", "pond", "water", "fountain"]],
  [/나무|수목/u, ["나무", "tree", "pine", "oak", "bush"]],
  [/시체|시신|주검|송장/u, ["coffin", "grave"]],
  [/무덤|묘지|비석/u, ["grave", "tomb"]],
  [/게시판|알림판|공고/u, ["notice board", "board", "sign"]],
  [/표지판|팻말/u, ["sign"]],
  [/나룻배|조각배|^배$/u, ["boat", "ship"]],
  [/횃불|화톳불/u, ["torch", "brazier"]],
  [/^관$|관짝/u, ["coffin"]],
  [/우물/u, ["well"]],
  [/제단/u, ["altar"]],
];

export const SPATIAL_TOOLS: readonly ToolDefinition[] = [
  readSpatialReferenceTool,
  { name: "read_region_reference", mode: "read", domains: ["world", "map", "database"],
    description: "Read a completed region example: frozen tile rows, tile passage/priority, image and authoring lessons. Omit id to list examples. Works without spatial activation. Rows are zero-based; tile arrays are row-major and -1 means empty. Follow nextRow to recover the whole map; this is a reference, not a procedural design or build command. To put the place itself into the project (new map or pasted into a map), call import_region_reference instead of repainting these rows.",
    parameters: { type: "object", properties: { id: { type: "string" }, row: { type: "integer", minimum: 0 }, rows: { type: "integer", minimum: 1, maximum: 16 } }, additionalProperties: false },
    prepare: args => typeof args.id === "string" ? preloadRegionReference(args.id) : Promise.resolve(),
    run(_project, args) {
      if (args.id === undefined) return { summary: "완성 지역 사례", data: { references: structuredClone([...REGION_REFERENCES, ...PLACE_REFERENCES, ...sharedRegionReferences()].map(referenceOwnerManifest)) } };
      try { return { summary: "완성 지역 사례 원본", data: readRegionReference(String(args.id), args.row === undefined ? 0 : Number(args.row), args.rows === undefined ? 8 : Number(args.rows)) }; }
      catch (error) { throw new ToolError(error instanceof Error ? error.message : String(error), { code: "invalid-args" }); }
    },
  },
  { name: "import_region_reference", mode: "write", domains: ["map", "world"],
    description: "Import a registered place (read_region_reference ids, or a list_spatial_designs kind:place row — reviewed:<id> places bring every floor/room map as new maps; ids: forest/concept/climate villages, fields and outdoor places, fantasy places, interiors, dungeons, ships) into the project in one call — its tiles, all layers, and the tileset it needs (tile grafts, per-tile rules, groups and reference documents come along; a missing tileset such as oprn_dungeon_* is installed, a bundled one like forest_harmony only grows its missing tail slots 2550~). Omit mapId to create a new map (default; optional newMapId/name, includeEvents copies events whose transfers stay inside known maps). A place with several floors on one tileset (e.g. jp-city-house-interior-21x15, 1F+2F) brings every floor as its own new map (data.floorMapIds) with the stair transfers between floors rewired. Give mapId (+x,y top-left, default 0,0) to paste into an existing map on the same tileset; overflow is clipped. Use this instead of re-painting read_region_reference rows. If the project's tileset already shows other pictures in those slots, a separate copy tileset is installed and data.tileset.mode is 'copied'.",
    parameters: { type: "object", properties: {
      id: { type: "string", description: "등록 장소 id (read_region_reference 를 id 없이 불러 목록)" },
      mapId: { type: "string", description: "붙일 기존 맵. 생략하면 새 맵" },
      x: { type: "integer", minimum: 0 }, y: { type: "integer", minimum: 0 },
      newMapId: { type: "string" }, name: { type: "string" },
      includeEvents: { type: "boolean", description: "새 맵에 장소의 이벤트도 복사(없는 맵으로 가는 이동 이벤트는 뺀다). 기본 false" },
    }, required: ["id"], additionalProperties: false },
    prepare: args => typeof args.id !== "string" ? Promise.resolve()
      : args.id.startsWith("reviewed:") ? preloadReviewedPlaceScenes(args.id.slice("reviewed:".length)).then(() => undefined)
      : preloadRegionReferenceScene(args.id).then(() => undefined),
    preservesAuthoredRaster: true,
    run(project, args) {
      args = { ...args };
      for (const key of ["mapId", "newMapId", "name"]) {
        if (typeof args[key] === "string" && !(args[key] as string).trim()) delete args[key];
      }
      if (String(args.id).startsWith("reviewed:")) return importReviewedPlace(project, args);
      let scene;
      try { scene = regionReferenceScene(String(args.id)); }
      catch (error) { throw new ToolError(error instanceof Error ? error.message : String(error), { code: "invalid-args" }); }
      if (isRetiredInteriorTileset(scene.tileset.id, scene.tileset)) throw new ToolError(retiredInteriorMessage(scene.tileset.id), { code: "retired-interior-tileset" });
      if (args.mapId !== undefined && (args.newMapId !== undefined || args.name !== undefined || args.includeEvents === true)) {
        throw new ToolError("newMapId·name·includeEvents 는 새 맵으로 가져올 때만 쓴다 — mapId 와 함께 줄 수 없다", { code: "invalid-args" });
      }
      let result;
      try {
        result = importReferenceScene(project, scene, {
          ...(args.mapId !== undefined ? { mapId: String(args.mapId), x: Number(args.x ?? 0), y: Number(args.y ?? 0) } : {}),
          ...(args.newMapId !== undefined ? { newMapId: String(args.newMapId) } : {}),
          ...(args.name !== undefined ? { name: String(args.name) } : {}),
          ...(args.includeEvents === true ? { includeEvents: true } : {}),
        });
      } catch (error) {
        throw new ToolError(error instanceof Error ? error.message : String(error), { code: "invalid-args", ...(args.mapId !== undefined ? { mapId: String(args.mapId) } : {}) });
      }
      const ts = result.tileset;
      const tilesetNote = ts.mode === "same" ? `타일셋 ${ts.tilesetId} 그대로` : ts.mode === "extended" ? `타일셋 ${ts.tilesetId} 에 칸 ${ts.tilesAdded}·이식 ${ts.graftsAdded} 추가`
        : ts.mode === "installed" ? `타일셋 ${ts.tilesetId} 설치` : `타일셋 사본 ${ts.tilesetId} 설치(${ts.conflict})`;
      const warnings = [
        ...(result.clipped ? [`맵 밖으로 나간 부분은 잘랐다 — 붙인 범위 ${JSON.stringify(result.rect)}`] : []),
        ...(result.eventsSkipped > 0 ? [`장소 이벤트 ${result.eventsSkipped}개는 가져오지 않았다${args.includeEvents === true ? "(없는 맵으로 이동)" : " — includeEvents:true 로 새 맵에 복사"}`] : []),
        ...(ts.mode === "copied" ? [`프로젝트의 ${scene.tileset.id} 는 같은 칸에 다른 그림이 있어(${ts.conflict}) 사본 ${ts.tilesetId} 를 만들었다 — 이 맵은 사본 타일셋을 쓴다`] : []),
      ];
      const floorNote = result.floorMapIds.length ? ` · 다른 층 ${result.floorMapIds.join(", ")}(층 사이 이동 연결)` : "";
      return { summary: `「${scene.name}」 ${result.created ? "새 맵" : "붙이기"} ${result.mapId} ${result.rect.width}×${result.rect.height}${floorNote} · ${tilesetNote}`,
        data: { ...result, referenceId: scene.referenceId, source: scene.source }, ...(warnings.length ? { warnings } : {}) };
    },
  },
  { name: "list_spatial_designs", mode: "read", domains: ["world", "map", "database"],
    description: "Discover saved canonical designs across all project tilesets; query matches id, name or tags. object = reusable appearance/prop, including building exteriors; place = room, floor, yard, complete facility or settlement. Use environment:interior/outdoor for a direct place and placeKind:facility/settlement/natural for a grouped place. For a complete house search kind:place; query with the name exactly as the user said it; only for an unnamed building exterior use kind:object with the exterior tag 건물 외형. Context designs are only samples: search this full library before declaring an asset missing. List rows use kind:place plus placeKind:facility|settlement|natural; get_spatial_design returns the original upsert body. Read-only; never activates or seeds an empty library. When data.active is false the project has no spatialAuthoring document and canonical design/build tools reject with spatial-inactive; read_region_reference remains available — activation is a user-side editor action, not a tool. data.shared always lists the shared library every project sees (the editor 장소/오브젝트 tabs): kind:place rows are registered and reviewed places (use import_region_reference with the row id), kind:object rows are the shared object catalog (obj:… — leafless trees per climate, volcano peaks, climate terrain pieces such as lava pools, fumaroles, basalt, mesas and dunes, harbor boats/mooring posts/cargo, the gatehouse, generated buildings and house exteriors, village props like wells, lanterns, notice boards) plus this project's other kits (kit:/group:). Each row has owner (where it belongs — next to what), passage, tilesetId and preview; place it with stamp_object using the row id and follow owner. Put rows tagged with place (place/use word) first, narrow with surface (floor|water|wall), maxWidth/maxHeight and family (art family; pass mapId to rank the current map's family first) — rows whose name or own tag equals the query come first; variants of one object (the same name, or name A/B/C, 1/2) fold into one row with variantIds; stamping that row id without a specific variant id lets the tool pick among them from the project seed and placement; each row carries family and the summary counts rows per family. When query or place names a place (편의점 앞, 수산시장, 조선 장터, 교실…), data.shared.sceneKit lists role slots (건물·큰 구조, 바닥 소품, 생활 소품, 조명·간판, 자연) with everyday object words and matching rows: furnish the scene by picking from every slot (one building, then props per slot) instead of several variants of the building. Page with limit/offset (default 40, data.shared.nextOffset).",
    parameters: SPATIAL_LIST_SCHEMA,
    run(project, args) {
      const kind = args.kind === undefined ? undefined : parseKind(args.kind, "kind");
      const query = typeof args.query === "string" ? args.query : "";
      const limit = args.limit === undefined ? 40 : Math.max(1, Math.min(200, Number(args.limit)));
      const offset = args.offset === undefined ? 0 : Math.max(0, Number(args.offset));
      // Shared places/objects are read-only rows every project sees, with or without spatialAuthoring.
      const activeTilesetIds = Object.values(project.maps).map(m => m?.tilesetId).filter((id): id is string => Boolean(id));
      const candidates = [...(!kind || kind === "place" ? sharedPlaces() : []), ...(!kind || kind === "object" ? sharedObjects(project) : [])];
      const queryWords = query.toLocaleLowerCase().split(/\s+/u).filter(Boolean);
      const filter = parseObjectFilter(args);
      const explicitMap = typeof args.mapId === "string" ? project.maps[args.mapId] : undefined;
      // mapId 를 생략한 호출도 저작된 맵들의 시대가 하나로 일치하면 그 시대를 기본 정렬 맥락으로 삼는다
      // (빈 기본 시작 맵 하나만 있는 createBlankProject 상태는 중립으로 둔다).
      const inferredMap = explicitMap ?? (() => {
        const authored = Object.values(project.maps).filter((m) => Boolean(m) && (!isUntouchedMap(m) || Boolean(m.note) || m.tilesetId !== "beodeul_city"));
        if (!authored.length) return undefined;
        const eraOf = (m: (typeof authored)[number]) => tilesetEraGroup(project.tilesets[m.tilesetId] ?? m.tilesetId);
        const recognized = authored.filter((m) => eraOf(m) !== undefined);
        const eras = new Set(recognized.map(eraOf));
        if (eras.size !== 1) return undefined;
        return recognized.find((m) => m.id === project.startMapId) ?? recognized[0];
      })();
      const mapFamily = inferredMap ? tilesetFamily(project, inferredMap.tilesetId) : undefined;
      const mapEra = inferredMap ? tilesetEraGroup(project.tilesets[inferredMap.tilesetId] ?? inferredMap.tilesetId, mapFamily) : undefined;
      const familyArg = typeof args.family === "string" && args.family.trim() ? args.family.trim() : undefined;
      const wantFamily = familyArg === undefined ? undefined : project.tilesets[familyArg] ? tilesetFamily(project, familyArg) : familyArg;
      const familyOf = new Map<string, string>();
      const entryFamily = (entry: { tilesetId: string | null }) => {
        if (!entry.tilesetId) return undefined;
        let family = familyOf.get(entry.tilesetId);
        if (family === undefined) { family = tilesetFamily(project, entry.tilesetId); familyOf.set(entry.tilesetId, family); }
        return family;
      };
      const isProjectCustomObject = (entry: { tilesetId: string | null }): boolean => {
        if (!entry.tilesetId || entry.tilesetId.startsWith("world_structures_")) return false;
        return entry.tilesetId.startsWith("store_") || project.tilesets[entry.tilesetId]?.image.type === "uploaded";
      };
      const affinityOf = (entry: { tilesetId: string | null }): number => {
        const base = wantFamily !== undefined || !inferredMap
          ? 0
          : eraAffinityRank({
            mapTilesetId: inferredMap.tilesetId,
            mapFamily,
            mapEra,
            mapNote: inferredMap.note,
            entryTilesetId: entry.tilesetId,
            entryFamily: entryFamily(entry),
            query,
          });
        // 사용자가 object-gen-v2 · 스토어 · 업로드로 프로젝트에 직접 넣은 커스텀 오브젝트 킷은
        // 현재 맵 번들(3)보다 앞에 두어 번들 수천 건 아래에 묻히지 않게 한다.
        return isProjectCustomObject(entry) ? Math.max(base, 4) : base;
      };
      const filtered = candidates.filter(entry => (wantFamily === undefined || entryFamily(entry) === wantFamily)
        && matchesObjectFilter({ ...entry, width: entry.width ?? 0, height: entry.height ?? 0, surface: entry.kind === "object" ? entry.surface : undefined }, filter));
      const strict = filtered.filter(entry => matchesQuery(entry, query));
      const shared = (strict.length > 0 || queryWords.length <= 1 ? strict : filtered.filter(entry => queryWords.some(word => matchesQuery(entry, word))))
        // 순위(objectSearch.objectQueryRank): 이름·자기 태그가 질의와 같음 → 이름에 낱말 → 자기 태그에 낱말 → 칩셋 이름 태그로만 맞음.
        // 대상 맵(inferredMap)이 있으면 일반 명사(의자·벤치·가로등·나무) 검색 시 현재 맵의 시대·기획 메모(note)에 맞는 오브젝트를 다른 시대보다 앞에 둔다.
        .map((entry, index) => {
          const sheetName = entry.tilesetId ? project.tilesets[entry.tilesetId]?.name : undefined;
          const sheetTags = new Set([...(sheetName ? [sheetName] : []), "타일셋 킷"]);
          return {
            entry,
            index,
            placed: matchesPlace(entry, filter.place),
            projectCustom: isProjectCustomObject(entry),
            rank: objectQueryRank({ ...entry, width: entry.width ?? 0, height: entry.height ?? 0 }, query, sheetTags),
            affinity: affinityOf(entry),
          };
        })
        .sort((a, b) => Number(b.placed) - Number(a.placed)
          || ((a.rank <= 2) === (b.rank <= 2) ? (b.affinity - a.affinity) : 0)
          || a.rank - b.rank
          || Number(b.projectCustom) - Number(a.projectCustom)
          || b.affinity - a.affinity
          || (mapFamily === undefined ? 0 : Number(entryFamily(b.entry) === mapFamily) - Number(entryFamily(a.entry) === mapFamily))
          || Number(b.entry.tags.includes("사용자 선택")) - Number(a.entry.tags.includes("사용자 선택"))
          || Number(activeTilesetIds.includes(b.entry.tilesetId ?? "")) - Number(activeTilesetIds.includes(a.entry.tilesetId ?? ""))
          || a.index - b.index).map(({ entry }) => entry);
      // 한국어 낱말이 0건이면 가까운 영어 이름·대신 쓸 물건으로 한 번 더 찾는다 — 공용 키트 이름은 대개 영어다.
      // 2026-10-31 asst-parity 사냥꾼 계약 terra: 「시체」 0건 → 공방 그리기 카드만 올리고 막힘. Opus 는 「관」으로 coffin open 을 찾아 그 안에 시체를 두었다.
      let aliasNote = "";
      if (!shared.length && query) {
        const words = OBJECT_QUERY_ALIASES.filter(([re]) => re.test(query)).flatMap(([, alts]) => alts);
        const alt = words.length ? filtered.filter(entry => words.some(word => matchesQuery(entry, word))) : [];
        if (alt.length) { shared.push(...alt); aliasNote = ` — 「${query}」 0건이라 ${words.join("·")} 로 찾음(search used ${words.join(", ")} for "${query}")`; }
        else aliasNote = ` — no match for "${query}". Kit names are mostly English: try English words or a nearby object that stands in for it (corpse → coffin, notice → board/sign)${storeAutoSearchActive() ? `, or search the asset store with store_search{query, kind:"tileset"}` : ""}`;
      }
      const sceneFound = kind === "place" ? undefined : findObjectScene(query, filter.place);
      const sceneKit = sceneFound && buildSceneKit(sceneFound,
        collapseVariants(filtered.filter(entry => entry.kind === "object").map(entry => ({ ...entry, foldCatalog: foldCatalogFor(project, entry) })))
          .map((entry, index) => ({ entry, index, affinity: affinityOf(entry), same: mapFamily !== undefined && entryFamily(entry) === mapFamily }))
          .sort((a, b) => b.affinity - a.affinity || Number(b.same) - Number(a.same) || a.index - b.index).map(({ entry }) => entry),
        [...queryWords, ...(filter.place ? filter.place.split(/\s+/u) : [])]);
      const sceneKitData = sceneKit && sceneKit.slots.length ? { place: sceneKit.place, trigger: sceneKit.trigger,
        suggested: sceneKit.suggested.map(row => ({ id: row.id, name: row.name })),
        slots: sceneKit.slots.map(slot => ({ role: slot.role, label: slot.label, pick: slot.pick,
          items: slot.items.map(item => ({ word: item.word, rows: item.rows.map(row => { const family = entryFamily(row);
            return { id: row.id, name: row.name, tilesetId: row.tilesetId, width: row.width, height: row.height, ...(family ? { family } : {}) }; }) })) })) } : undefined;
      const byFamily = topCounts(shared.flatMap(entry => entryFamily(entry) ?? []), 6);
      const collapsed = collapseVariants(shared.map(entry => ({ ...entry, foldCatalog: foldCatalogFor(project, entry) })));
      const folded = shared.length - collapsed.length;
      const sharedPage = { total: collapsed.length, offset,
        rows: collapsed.slice(offset, offset + limit).map(entry => { const family = entryFamily(entry); return family ? { ...entry, family } : entry; }),
        ...(offset + limit < collapsed.length ? { nextOffset: offset + limit } : {}), ...(byFamily.length > 1 ? { byFamily } : {}),
        ...(sceneKitData ? { sceneKit: sceneKitData } : {}) };
      const filterNote = [describeObjectFilter(filter), wantFamily && `계열 ${wantFamily}`].filter(Boolean).join(" · ");
      const sharedNote = `공용 ${collapsed.length}건${folded ? `(변형 ${folded}개는 variantIds 로 접음)` : ""}${filterNote ? `(${filterNote})` : ""}${byFamily.length > 1 ? ` · 계열별 ${formatCounts(byFamily)}` : ""}${aliasNote}${sceneKitData
        ? ` · 장면 키트 「${sceneKitData.place}」 ${sceneKitData.slots.map(slot => `${slot.label} ${slot.pick}`).join(" · ")} — 칸마다 골라 장면을 채운다. 같은 낱말에서 둘을 고르기보다 다른 낱말로 넓힌다. suggested 는 칸을 돌며 하나씩 고른 기본 한 벌(data.shared.sceneKit; prefer one row per word, start from suggested)` : ""}`;
      if (project.spatialAuthoring === undefined) {
        return { summary: `장소 저작 비활성(프로젝트 설계 0) · ${sharedNote}`, data: { active: false, designs: [], shared: sharedPage } };
      }
      const designs = spatialToolDesigns(project).filter(design => (!kind || design.kind === kind || (kind === "place" && design.kind === "space"))
        && [design.id, design.name, ...design.tags].some(value => value.toLocaleLowerCase().includes(query.toLocaleLowerCase())));
      return { summary: `${designs.length} spatial designs · ${sharedNote}`, data: { active: true, designs: publicSpatialValue(designs), shared: sharedPage } };
    },
  },
  { name: "get_geography_vocabulary", mode: "read", domains: ["world", "map"],
    description: "Allowed values for authoring region/world designs with upsert_spatial_design: accepted terrain tilesetIds, material names for terrain.floor/areas, mountain:<surface> structure materials, settlement presets for region.settlement, and route/connection rules. Read this BEFORE writing a region or world design — wrong tilesetId or material names are rejected by the compiler.",
    parameters: { type: "object", properties: {}, additionalProperties: false },
    run(project) {
      // 월드 생성 프로필은 2026-10-07 에 지워졌다 — 프로필로 거르면 늘 0종이었다. 지형 컴파일러와 같은 판정을 쓴다.
      const worldTilesetIds = Object.values(project.tilesets)
        .filter(tileset => isWorldTileset(tileset) && !tileset.id.startsWith("world_structures_")).map(tileset => tileset.id);
      return { summary: `지형 어휘: 월드 칩셋 ${worldTilesetIds.length}종 · 재료 ${WORLD_TERRAIN_BLOCKS.length + 5}종`, data: {
        active: project.spatialAuthoring !== undefined,
        terrain: {
          worldTilesetIds,
          settlementTilesetId: COMBINED_TOWN_TILESET_ID,
          materials: ["ground", "water", ...WORLD_TERRAIN_BLOCKS.map(block => block.key)],
          structures: {
            "mountain:grass|dirt|snow": "rect 영역 하나가 계단 포함 한 단 산 — polygon 거부",
            bridge: "물 위를 지나는 직선 route 가 자동으로 석교를 시공한다",
          },
          rules: [
            "region.routes: 직교 polyline(points≥2), 끝점은 배치된 자식 좌표와 일치",
            "world.connections: points 없음 — 가로→세로 횡단은 컴파일러가 그린다",
            "world.entryPort 필수 — 세계 진입 선택자",
            "settlement 지역은 routes 거부 — 마을 도로는 생성된다",
            "settlement 지역 terrain.tilesetId 는 settlementTilesetId 여야 한다",
          ],
        },
        settlementPresets: (project.villagePresets ?? []).map(preset => ({ id: preset.id, name: preset.name })),
      } };
    },
  },
  { name: "get_spatial_design", mode: "read", domains: ["world", "map", "database"],
    description: "Read a canonical design and its resolved transitive source revisions (or a data.shared row from list_spatial_designs — works without spatial activation and returns the row, its size and cells when they are already loaded), object selections and frozen kit cells. Use data.design as the starting point for upsert_spatial_design. Reuse an exterior object in an outdoor yard place's objectSlots to supply ground and an approach. Alternatively copy design.graphic {tilesetId,kitId} into place.exterior when the graphic supports painted passable port cells; this copy is not an objectDesignId link and does not inherit object anchors/chips or future object changes. A complete house is a place with authored rooms, ports and connections; facade height/labels do not establish usable floor count. Large designs can exceed the tool payload limit — when truncated re-read with resolved:false; the design body alone is enough for a revision round-trip.",
    parameters: SPATIAL_GET_SCHEMA,
    prepare: args => prepareSharedObject(args.id),
    run(project, args) {
      if (typeof args.id === "string" && isSharedDesignId(args.id)) return sharedDesignDetail(project, args.id);
      const ref = storageSpatialSource(project, args);
      const document = requireSpatialDocument(project);
      return { summary: `Spatial ${publicSpatialKind(ref.kind)}: ${ref.id}`, data: publicSpatialValue({
        ...designNode(document.library, ref),
        ...(args.resolved === false ? {} : { resolved: resolveSpatialDesign(document, project, ref) }),
      }) };
    },
  },
  { name: "upsert_spatial_design", mode: "write", domains: ["world", "map", "database"],
    description: "Author one canonical design in the detached AI proposal. Supply exactly the body named by kind (object/place/region/world). Place bodies with environment:interior/outdoor describe a room/floor/yard; place bodies with kind:facility/settlement/natural describe a group of child places. expectedRevision=0 creates a new id; updates require the current revision and design.revision=current+1. References must already exist — author bottom-up: objects before child places, child places before enclosing places, places before regions, regions before worlds. A complete house uses place.kind:facility with explicit interior/outdoor place children. Put a saved exterior object into an outdoor yard place's objectSlots for ground/approach; direct place.exterior copies object.graphic only when painted passable port cells are available. Define usable floors from the requested plan, never infer them from facade height or names. For ordinary open-plan homes use interior zones and objectSlots[].zoneId to divide activities without partitions. For rooms sharing one interior map, author place.interiorLayout with floor-local rooms and doorways; the wall generator joins partitions to the outer shell. Interior children are separate maps even at the same level: author ports and connections for room doors, stairs and exterior entry/return. Enclosing place ports require painted passable outdoor surface. For region/world terrain read get_geography_vocabulary first. Never refreshes frozen occurrences or overwrites maps. Uses normal proposal acceptance.",
    parameters: SPATIAL_UPSERT_SCHEMA,
    run(project, args) {
      const requestedKind = parseKind(args.kind, "kind");
      for (const other of kinds) if (other !== requestedKind && args[other] !== undefined) throw new ToolError(`Unexpected ${other} body for ${requestedKind}`, { code: "invalid-args" });
      const { kind, design: raw } = storageSpatialDesign(project, requestedKind, args[requestedKind]);
      const designId = id(raw.id, `${kind}.id`);
      const document = requireSpatialDocument(project);
      const collection = collections[kind];
      const previous = Object.hasOwn(document.library[collection], designId) ? designNode(document.library, { kind, id: designId }).design : undefined;
      const expected = integer([0, Number.MAX_SAFE_INTEGER])(args.expectedRevision, "expectedRevision");
      if (expected !== (previous?.revision ?? 0) || raw.revision !== expected + 1) throw new ToolError("Source revision conflict", { code: "spatial-stale-source" });
      const proposed = { ...project, spatialAuthoring: checkedDocument({ ...document, library: { ...document.library,
        [collection]: { ...document.library[collection], [designId]: raw },
      } }, project) };
      const preview = previewSpatialAuthoring(proposed, { operation: { kind: "edit" } }, { original: project, checkpoint: project });
      const before = { ...project };
      project.spatialAuthoring = preview.project.spatialAuthoring;
      authorizeSpatialToolChange(project, before);
      return { summary: `Spatial ${publicSpatialKind(kind)} ${designId} revision ${expected + 1}`, data: publicSpatialValue(designNode(checkedDocument(project.spatialAuthoring, project).library, { kind, id: designId })) };
    },
  },
  { name: "preview_spatial_build", mode: "read", domains: ["world", "map"],
    description: "Preview a fresh frozen occurrence through the shared validated compiler without changing project data. Object requires an explicit compatible target map rectangle and entry; other kinds generate maps. Returns a draft-owned previewId for apply_spatial_build — exactly one preview is retained per draft and any other write tool call invalidates it, so preview right before applying. Existing occurrences are never implicitly refreshed.",
    parameters: SPATIAL_BUILD_SCHEMA,
    run(project, args) {
      requireSpatialDocument(project);
      const ref = storageSpatialSource(project, args);
      const occurrenceId = id(args.occurrenceId, "occurrenceId");
      const stamp = target(args.target);
      const preview = previewSpatialAuthoring(project, {
        operation: { kind: "instantiate", request: { source: ref, rootId: occurrenceId, x: 0, y: 0, level: 0,
          seed: integer([-Number.MAX_SAFE_INTEGER, Number.MAX_SAFE_INTEGER])(args.seed, "seed"), generatorVersion: "spatial-ai-v1", origin: "ai" } },
        compile: { occurrenceId, ...(stamp ? { target: stamp } : {}) },
      }, { original: project, checkpoint: project });
      return { summary: `Preview ${publicSpatialKind(ref.kind)} ${ref.id}: ${preview.impact.mapIds.length} maps`, data: {
        previewId: issueSpatialToolPreview(project, preview), impact: preview.impact,
        source: publicSpatialValue(own(checkedDocument(preview.project.spatialAuthoring, preview.project).occurrences, occurrenceId).source),
      } };
    },
  },
  { name: "apply_spatial_build", mode: "write", domains: ["map", "world"],
    description: "Accept an exact preview_spatial_build result into the detached AI proposal. Requires the issued previewId and unchanged draft. This does not publish the live store; the normal AI proposal acceptance path owns publication and undo.",
    parameters: SPATIAL_APPLY_SCHEMA,
    run(project, args) {
      const preview = consumeSpatialToolPreview(project, id(args.previewId, "previewId"));
      const before = { ...project };
      const accepted = structuredClone(preview.project);
      Object.assign(project, accepted);
      authorizeSpatialToolChange(project, before);
      return { summary: `Spatial build: ${preview.impact.mapIds.length} maps`, data: { impact: preview.impact } };
    },
  },
  { name: "edit_spatial_occurrence", mode: "write", domains: ["world", "map"],
    description: "Modify an already-built frozen occurrence in the detached AI proposal — source designs are never touched and occurrences never refresh silently. Operations: move (reposition a child inside its region/world parent; needs occurrenceId+x/y, optional level — the containing map recompiles), refresh (rebuild the subtree from the CURRENT source revision — the only way an upserted source edit reaches a built map; object occurrences stamp via preview_spatial_build+apply_spatial_build instead), delete (remove the subtree — externalConnections reject|remove, default reject fails safely while incoming links exist), detach (release compiled ownership, keep content), clone (standalone copy — needs newOccurrenceId; externalConnections omit|copy, default omit), link/unlink (create/remove a navigation connection — link needs connection {id,from:{occurrenceId,portId},to:{occurrenceId,portId},bidirectional}; unlink needs connectionId; the containing root occurrence recompiles). Returns actual impact; uses normal proposal acceptance.",
    parameters: SPATIAL_OCCURRENCE_SCHEMA,
    run(project, args) {
      const document = requireSpatialDocument(project);
      const operation = choice(["move", "delete", "refresh", "detach", "clone", "link", "unlink"] as const)(args.operation, "operation");
      const occurrenceId = args.occurrenceId === undefined ? undefined : id(args.occurrenceId, "occurrenceId");
      const occurrence = () => {
        if (occurrenceId === undefined) throw new ToolError(`${operation} requires occurrenceId`, { code: "invalid-args" });
        return lookupOccurrence(document, occurrenceId);
      };
      const policy = <T extends string>(allowed: readonly T[], fallback: T): T => args.externalConnections === undefined ? fallback
        : choice(allowed)(args.externalConnections, "externalConnections");
      let request: SpatialAuthoringRequest;
      let proposed = project;
      switch (operation) {
        case "move": {
          const child = occurrence();
          if (child.parentId === null) throw new ToolError("move repositions a child inside its region/world parent — root occurrences have no containing map", { code: "invalid-args" });
          const parent = own(document.occurrences, child.parentId);
          if (parent.kind !== "region" && parent.kind !== "world") throw new ToolError(`move only relocates geography children — ${child.id} sits inside ${parent.kind} ${parent.id}`, { code: "invalid-args" });
          proposed = { ...project, spatialAuthoring: checkedDocument({ ...document, occurrences: { ...document.occurrences,
            [child.id]: { ...child, x: coordinate(args.x, "x"), y: coordinate(args.y, "y"),
              level: args.level === undefined ? child.level : coordinate(args.level, "level") } } }, project) };
          request = { operation: { kind: "edit" }, compile: { occurrenceId: parent.id } };
          break;
        }
        case "delete":
          request = { operation: { kind: "delete-occurrence", request: { occurrenceId: occurrence().id,
            externalConnections: policy(["reject", "remove"] as const, "reject") } } };
          break;
        case "refresh": {
          const selected = occurrence();
          if (selected.kind === "object") throw new ToolError("object occurrences are stamped content — rebuild through preview_spatial_build + apply_spatial_build", { code: "unsupported" });
          request = { operation: { kind: "refresh", request: { occurrenceId: selected.id, externalConnections: policy(["reject", "remove"] as const, "reject") } },
            compile: { occurrenceId: selected.id } };
          break;
        }
        case "detach":
          request = { operation: { kind: "detach", occurrenceId: occurrence().id } };
          break;
        case "clone": {
          const selected = occurrence();
          if (args.newOccurrenceId === undefined) throw new ToolError("clone requires newOccurrenceId for the copy's root", { code: "invalid-args" });
          const rootId = id(args.newOccurrenceId, "newOccurrenceId");
          request = { operation: { kind: "clone-occurrence", request: { occurrenceId: selected.id, rootId,
              externalConnections: policy(["omit", "copy"] as const, "omit") } },
            ...(selected.kind === "object" ? {} : { compile: { occurrenceId: rootId } }) };
          break;
        }
        case "link": {
          const input = record(args.connection, "connection", "id from to bidirectional");
          const endpoint = (value: unknown, path: string) => { const entry = record(value, path, "occurrenceId portId");
            return { occurrenceId: id(entry.occurrenceId, `${path}.occurrenceId`), portId: id(entry.portId, `${path}.portId`) }; };
          const link = { id: id(input.id, "connection.id"), from: endpoint(input.from, "connection.from"),
            to: endpoint(input.to, "connection.to"), bidirectional: boolean(input.bidirectional, "connection.bidirectional") };
          request = { operation: { kind: "edit-connection", request: { kind: "create", connection: link } },
            compile: { occurrenceId: connectionCompileRoot(document, link) } };
          break;
        }
        case "unlink": {
          if (args.connectionId === undefined) throw new ToolError("unlink requires connectionId", { code: "invalid-args" });
          const connectionId = id(args.connectionId, "connectionId");
          const link = document.connections.find(entry => entry.id === connectionId);
          if (!link) throw new ToolError(`Missing connection ${connectionId}`, { code: "invalid-args" });
          if (link.overviewRoute !== undefined) throw new ToolError(`${connectionId} is a compiled geography route — remove it by editing the source design route or moving a child instead`, { code: "unsupported" });
          request = { operation: { kind: "edit-connection", request: { kind: "remove", connectionId } },
            compile: { occurrenceId: connectionCompileRoot(document, link) } };
          break;
        }
        default: throw new ToolError(`Unsupported operation ${String(operation)}`, { code: "invalid-args" });
      }
      const before = { ...project };
      let preview;
      try {
        preview = previewSpatialAuthoring(proposed, request, { original: project, checkpoint: project });
      } catch (error) {
        // Preserve the typed domain code so the model can self-correct (e.g. external-connection → "remove").
        if (error instanceof SpatialOperationError || error instanceof SpatialCompileError) {
          throw new ToolError(error.message, { code: error.code });
        }
        throw error;
      }
      Object.assign(project, structuredClone(preview.project));
      authorizeSpatialToolChange(project, before);
      return { summary: `Spatial ${operation}: ${preview.impact.occurrenceIds.length} occurrences · ${preview.impact.mapIds.length} maps`, data: { impact: preview.impact } };
    },
  },
];
