import { sharedPlacePreview } from "@/project/sharedContent";
import { regionMapPreview } from "./regionMapView";
import { regionReferenceImage } from "./regionReferenceView";
import { interiorObjectById, interiorObjectsForTheme } from "@/editor/interiorObjectCatalog";
import { cellsFromMapRect, assembledKitCells, renderTileCellsToCanvas, type KitRenderInput } from "@/editor/harnessSuggestion/kitRender";
import { tilesetAssetHash } from "@/editor/thumbCache/tilesetAssetHash";
import { peekThumb, thumbContentHash } from "@/editor/thumbCache";
import { INTERIOR_OBJECT_THUMB_BACKGROUND_TILE, interiorThemeCards } from "@/editor/panels/structureKitDbSources";
import { interiorObjectCanvas, interiorObjectRenderInput } from "@/editor/panels/structureKitInspector";
import type { SpatialGalleryCard } from "@/editor/panels/spatialCatalog";
import { tilesetImageUrl } from "@/editor/tilesetImage";
import { visibleAuthoringProject } from "@/editor/panels/spatialAuthoringAccess";
import { cardSubtitle } from "@/editor/panels/spatialFeedback";
import {
  catalogRegionDesign,
  catalogWorldDesign,
} from "@/editor/content/spatial/catalogSeed";
import { worldDefById } from "@/project/defaults/spatial/geographyCatalog";
import { renderPlaceCardThumb, savedPlacePreviewImage } from "@/editor/panels/spatialPlacePreview";
import { spaceCanvasLayout } from "@/editor/panels/spatialSpaceLayoutView";
import {
  geographyDraftTarget,
  geographyFromProject,
  type GeographyDesign,
} from "@/editor/panels/spatialGeographyDraft";
import { renderGeographyThumb } from "@/editor/panels/spatialGeographyRaster";
import { catalogListImage } from "@/editor/panels/catalogListImage";
import { sharedObjectDef } from "@/editor/tools/sharedDesignCatalog";
import { deferredSpatialCardThumb, type SpatialThumbCacheKey } from "@/editor/panels/spatialCardThumbs";
import { tilesetListThumb } from "@/editor/panels/tilesetListThumb";
import { designUsage, usageSummary } from "@/editor/panels/spatialUsage";
import { spatialId } from "@/project/spatial/domain";
import { resolveSpatialGraphic } from "@/project/spatial/assets";
import { BUILTIN_INTERIOR_ROOM_KINDS } from "@/project/defaults/interiorRoomKinds";
import type { InteriorRoomKindRecord, Project, SectionStructureKitDef, TilesetDef } from "@/project/types";
import type { SpaceDesign } from "@/project/spatial/types";
import { el } from "@/util/dom";

function tilesetOf(card: SpatialGalleryCard): TilesetDef | undefined {
  if (!card.tilesetId) return undefined;
  const tilesets = visibleAuthoringProject().tilesets;
  return Object.hasOwn(tilesets, card.tilesetId) ? tilesets[card.tilesetId] : undefined;
}

const OBJECT_THUMB_SCALE = 3;

function builtinObjectRecipe(tileset: TilesetDef, kitId: string): KitRenderInput | undefined {
  const probe = resolveSpatialGraphic(
    { tilesets: { [tileset.id]: { ...tileset, structureKits: undefined } } },
    { tilesetId: tileset.id, kitId },
  );
  if (probe?.source !== "builtin") return undefined;
  return interiorObjectRenderInput(tileset, probe.object, OBJECT_THUMB_SCALE);
}

function sectionKitRecipe(tileset: TilesetDef, kit: SectionStructureKitDef): KitRenderInput {
  return {
    tileset,
    widthTiles: Math.max(1, kit.width),
    heightTiles: Math.max(1, kit.height),
    cells: assembledKitCells(kit, kit.width),
    scale: OBJECT_THUMB_SCALE,
    backgroundTile: null,
    transparentBackground: true,
  };
}

/**
 * 오브젝트 카드 그림의 재료. 그리기(`renderObjectThumb`)와 캐시 키(`objectThumbCacheKey`)가 같은 재료를
 * 써야 키가 그림과 어긋나지 않는다. 공용 카탈로그 미리보기는 이미 그림 파일이다.
 */
function objectThumbRecipe(card: SpatialGalleryCard): { readonly preview: string } | KitRenderInput | undefined {
  if (card.sharedObjectId) {
    const preview = sharedObjectDef(card.sharedObjectId)?.preview;
    if (preview) return { preview };
  }
  const tileset = tilesetOf(card);
  const kitId = card.objectId ?? card.localId;
  if (tileset && kitId) {
    const resolved = resolveSpatialGraphic(visibleAuthoringProject(), { tilesetId: tileset.id, kitId });
    if (card.source === "default") {
      const builtin = builtinObjectRecipe(tileset, kitId);
      if (builtin) return builtin;
    } else if (resolved?.source === "authored" && resolved.kit.kind === "section") {
      return sectionKitRecipe(tileset, resolved.kit);
    } else if (resolved?.source === "builtin") {
      return interiorObjectRenderInput(tileset, resolved.object, OBJECT_THUMB_SCALE);
    }
    const kit = tileset.structureKits?.find((entry) => entry.id === kitId);
    if (kit?.kind === "section") return sectionKitRecipe(tileset, kit as SectionStructureKitDef);
  }
  const object = kitId ? interiorObjectById(kitId) : undefined;
  if (tileset && object && card.source === "default") return builtinObjectRecipe(tileset, object.id);
  return undefined;
}

function renderObjectThumb(card: SpatialGalleryCard): HTMLElement {
  const recipe = objectThumbRecipe(card);
  if (!recipe) return el("div", { class: "spatial-card-fallback" });
  if ("preview" in recipe) return pixelImage(catalogListImage(recipe.preview, "spatial-card-image"));
  // 같은 그림이 캐시에 있으면 캔버스를 만들지 않는다 — 카드를 고를 때마다 상세·작업대가 같은 그림을 다시 굽던 것.
  const key = objectThumbCacheKey(card);
  const cached = key ? peekThumb(key.key, key.size) : undefined;
  if (cached) {
    return pixelImage(el("img", { class: "spatial-card-image", attrs: { src: cached, alt: "", draggable: "false" }, dataset: { thumbSource: "memory" } }));
  }
  return renderTileCellsToCanvas(recipe);
}

function pixelImage(img: HTMLImageElement): HTMLImageElement {
  img.style.imageRendering = "pixelated";
  img.style.objectFit = "contain";
  return img;
}

/**
 * 오브젝트 카드의 thumbCache 키 — `obj:<타일셋 그림 해시>:<칸 배열 해시>`, size = 배율.
 * 그림 파일이 이미 있는 카드(공용 카탈로그 미리보기)와 그릴 재료가 없는 카드는 키가 없다.
 */
export function objectThumbCacheKey(card: SpatialGalleryCard): SpatialThumbCacheKey | undefined {
  if (card.kind !== "objects") return undefined;
  const recipe = objectThumbRecipe(card);
  if (!recipe || "preview" in recipe) return undefined;
  return objectRecipeCacheKey(recipe);
}

/** 재료의 thumbCache 키. 카드·조수 도구(show_spatial_design)가 같은 키를 써야 같은 그림을 두 번 굽지 않는다. */
export function objectRecipeCacheKey(recipe: KitRenderInput): SpatialThumbCacheKey {
  const cells = JSON.stringify([recipe.widthTiles, recipe.heightTiles, recipe.backgroundTile ?? null,
    recipe.transparentBackground ? 1 : 0,
    recipe.cells.map(cell => [cell.dx, cell.dy, cell.layer, cell.tile])]);
  return {
    key: `obj:${tilesetAssetHash(recipe.tileset)}:${thumbContentHash(cells)}`,
    size: recipe.scale ?? OBJECT_THUMB_SCALE,
  };
}

/** 타일셋 그림 하나(킷 또는 내장 실내 오브젝트)의 그리기 재료 — 공간 탭 카드와 같은 배율·받침. */
export function objectGraphicRecipe(project: Pick<Project, "tilesets">, tilesetId: string, kitId: string): KitRenderInput | undefined {
  const tileset = Object.hasOwn(project.tilesets, tilesetId) ? project.tilesets[tilesetId] : undefined;
  if (!tileset) return undefined;
  const resolved = resolveSpatialGraphic(project, { tilesetId, kitId });
  if (resolved?.source === "builtin") return interiorObjectRenderInput(tileset, resolved.object, OBJECT_THUMB_SCALE);
  if (resolved?.source === "authored" && resolved.kit.kind === "section") return sectionKitRecipe(tileset, resolved.kit as SectionStructureKitDef);
  return undefined;
}

/** 라이브러리·배치 공간은 실제 레이아웃을 굽는다 — 카드마다 다른 그림이 나와야 한다. */
function renderSpaceDesignThumb(space: SpaceDesign): HTMLElement {
  const project = visibleAuthoringProject();
  const tileset = project.tilesets[space.tilesetId];
  if (!tileset) return el("div", { class: "spatial-card-fallback" });
  try {
    const layout = spaceCanvasLayout(project, space);
    const { map } = layout;
    const scale = Math.min(2, 128 / Math.max(1, map.height * 16));
    return renderTileCellsToCanvas({
      tileset,
      widthTiles: map.width,
      heightTiles: map.height,
      cells: cellsFromMapRect(map, { x: 0, y: 0, width: map.width, height: map.height }),
      scale,
      backgroundTile: INTERIOR_OBJECT_THUMB_BACKGROUND_TILE,
    });
  } catch {
    return el("div", { class: "spatial-card-fallback" });
  }
}

/**
 * 기본 방 종류(침실·선술집…)는 설계 레코드가 없다 — 종류 문법으로 알아볼 수 있는
 * 조합 그림을 만든다: 마루 바탕 + 필수 역할 가구 스프라이트. 통로는 바닥 띠만 낸다.
 */
function renderRoomKindThumb(card: SpatialGalleryCard, kind: InteriorRoomKindRecord): HTMLElement {
  const tileset = tilesetOf(card);
  const wrap = el("div", { class: "spatial-card-room", dataset: { roomKind: kind.id } });
  if (!tileset) {
    wrap.append(el("span", { class: "spatial-card-room-label", text: kind.label }));
    return wrap;
  }
  const floorCells = kind.walkway
    ? Array.from({ length: 12 }, (_, i) => ({
      dx: i % 6, dy: 1 + Math.floor(i / 6), layer: "lower" as const,
      tile: INTERIOR_OBJECT_THUMB_BACKGROUND_TILE,
    }))
    : [];
  const floor = renderTileCellsToCanvas({
    tileset,
    widthTiles: 6,
    heightTiles: kind.walkway ? 3 : 4,
    cells: floorCells,
    scale: 2,
    backgroundTile: kind.walkway ? null : INTERIOR_OBJECT_THUMB_BACKGROUND_TILE,
  });
  floor.classList.add("spatial-card-room-floor");
  wrap.append(floor);
  const theme = interiorThemeCards(tileset, [kind])[0];
  const roleObjects = (theme?.roles ?? []).flatMap((role) => (role.object ? [role.object] : []));
  const pool = roleObjects.length > 0 ? roleObjects : interiorObjectsForTheme(kind.id).slice(0, 3);
  const sprites = el("div", {
    class: "spatial-card-room-sprites",
    children: pool.slice(0, 3).map((object) => interiorObjectCanvas(tileset, object, 1.5)),
  });
  wrap.append(sprites);
  return wrap;
}

/** 카드가 가리키는 방 종류 레코드 — 기본 7종 또는 타일셋 저작 호환 규칙. */
export function roomKindOf(card: SpatialGalleryCard): InteriorRoomKindRecord | undefined {
  if (card.source !== "default") return tilesetOf(card)?.interiorRoomKinds?.find((entry) => entry.id === card.localId);
  return BUILTIN_INTERIOR_ROOM_KINDS.find((entry) => entry.id === card.localId);
}

function renderSpaceThumb(card: SpatialGalleryCard): HTMLElement {
  const project = visibleAuthoringProject();
  const spaceId = card.canonicalSource?.kind === "space"
    ? card.canonicalSource.id
    : card.localId !== undefined && card.source !== "default" ? spatialId(card.localId) : undefined;
  const space = spaceId ? project.spatialAuthoring?.library.spaces[spaceId] : undefined;
  if (space) return renderSpaceDesignThumb(space);
  const kind = roomKindOf(card);
  if (kind) return renderRoomKindThumb(card, kind);
  return el("div", { class: "spatial-card-fallback" });
}


function geographyThumbDesign(card: SpatialGalleryCard): GeographyDesign | undefined {
  const kind = card.kind === "worlds" ? "world" : "region";
  const project = visibleAuthoringProject();
  const live = geographyFromProject(project, geographyDraftTarget(card, kind));
  if (live) return live;
  if (card.source !== "default" || !card.localId) {
    return undefined;
  }
  return kind === "region" ? catalogRegionDesign(card.localId) : catalogWorldDesign(card.localId);
}

/** Catalog worlds are 128×96 terrain compiles. The card only needs the region dots. */
function renderWorldCatalogThumb(card: SpatialGalleryCard): HTMLElement {
  const spec = card.localId ? worldDefById(card.localId) : undefined;
  const canvas = document.createElement("canvas");
  canvas.className = "spatial-card-image";
  canvas.width = 160;
  canvas.height = 96;
  const ctx = canvas.getContext("2d");
  if (!ctx || !spec) return canvas;
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = spec.floor === "snow" ? "#d7e6f2" : "#9cbe78";
  ctx.fillRect(0, 0, 160, 96);
  ctx.fillStyle = spec.floor === "snow" ? "#f4f7fb" : "#6ea35a";
  ctx.fillRect(8, 8, 144, 80);
  ctx.fillStyle = "#243044";
  for (const region of spec.regions) {
    ctx.fillRect(Math.round(region.x * 160 / 128) - 4, Math.round(region.y * 96 / 96) - 4, 8, 8);
  }
  return canvas;
}

function renderGeographyCardThumb(card: SpatialGalleryCard): HTMLElement {
  const design = geographyThumbDesign(card);
  if (!design) return el("div", { class: "spatial-card-fallback" });
  return renderGeographyThumb(visibleAuthoringProject(), design);
}

function renderMapThumb(card: SpatialGalleryCard): HTMLElement {
  const project = visibleAuthoringProject();
  const map = card.mapId && Object.hasOwn(project.maps, card.mapId) ? project.maps[card.mapId] : undefined;
  const tilesetId = map?.tilesetId ?? card.tilesetId;
  const tileset = tilesetId && Object.hasOwn(project.tilesets, tilesetId) ? project.tilesets[tilesetId] : undefined;
  if (!tileset) return el("div", { class: "spatial-card-fallback" });
  if (map) {
    // 배치 카드는 실제 맵 내용을 보여 준다 — 칩셋 통째 이미지는 모든 카드가 똑같아진다.
    const scale = Math.min(2, 160 / Math.max(1, map.width * 16), 128 / Math.max(1, map.height * 16));
    return renderTileCellsToCanvas({
      tileset,
      widthTiles: map.width,
      heightTiles: map.height,
      cells: cellsFromMapRect(map, { x: 0, y: 0, width: map.width, height: map.height }),
      scale: Math.max(scale, 0.25),
      backgroundTile: null,
    });
  }
  return el("img", {
    class: "spatial-card-image",
    attrs: { src: tilesetImageUrl(tileset), alt: "", draggable: "false" },
  });
}

/**
 * 목록 카드. 장소·지역·세계·타일은 미리 줄인 그림이나 시트 한 귀퉁이만 붙인다.
 * 맵 컴파일과 시트 전체는 상세를 열었을 때의 스테이지가 담당한다.
 */
export function renderSpatialListThumb(card: SpatialGalleryCard): HTMLElement {
  if (card.kind === "objects" || card.kind === "spaces") return renderSpatialCardThumb(card);
  if (card.regionReferenceId) return regionReferenceImage(card.regionReferenceId, true);
  // 연결된 맵이 있는 지역은 그 맵을 줄여 그린다. 시트 귀퉁이는 모든 카드가 같은 그림이 된다.
  if (card.regionMapId) return regionMapPreview(card.regionMapId, true);
  // 기본 세계는 지역 점 배치만 그린다(지형 컴파일 없음) — 세계마다 모양이 달라진다.
  if (card.kind === "worlds" && card.source === "default") return renderWorldCatalogThumb(card);
  if (card.reviewedPlaceId) return catalogListImage(sharedPlacePreview(card.reviewedPlaceId) ?? `/assets/reviewed-places/${card.reviewedPlaceId}.png`, "spatial-card-image");
  if (card.kind === "places" && card.localId) {
    const place = visibleAuthoringProject().spatialAuthoring?.library.places[card.localId];
    const saved = savedPlacePreviewImage(card.localId, Boolean(place && "composition" in place && place.composition));
    if (saved) return saved;
  }
  const tileset = tilesetOf(card);
  if (!tileset) return el("div", { class: "spatial-card-fallback" });
  const thumb = tilesetListThumb(tileset);
  thumb.classList.add("spatial-card-image");
  return thumb;
}

export function renderSpatialCardThumb(card: SpatialGalleryCard): HTMLElement {
  if (card.regionMapId) return regionMapPreview(card.regionMapId, true);
  if (card.regionReferenceId) return regionReferenceImage(card.regionReferenceId, true);
  // 지역·세계 참고 사례(완성 맵)는 장소 카드와 같은 실물 썸네일 경로를 쓴다.
  if (card.kind === "places" || card.regionReferenceId) return renderPlaceCardThumb(card);
  if (card.kind === "worlds" && card.source === "default") return renderWorldCatalogThumb(card);
  if (card.kind === "regions" || card.kind === "worlds") return renderGeographyCardThumb(card);
  if (card.mapId) return renderMapThumb(card);
  if (card.kind === "tiles") {
    const tileset = tilesetOf(card);
    if (!tileset) return el("div", { class: "spatial-card-fallback" });
    return el("img", {
      class: "spatial-card-image",
      attrs: { src: tilesetImageUrl(tileset), alt: "", draggable: "false" },
    });
  }
  if (card.kind === "objects") return renderObjectThumb(card);
  if (card.kind === "spaces") return renderSpaceThumb(card);
  const tileset = tilesetOf(card);
  if (!tileset) return el("div", { class: "spatial-card-fallback" });
  return el("img", {
    class: "spatial-card-image",
    attrs: { src: tilesetImageUrl(tileset), alt: "", draggable: "false" },
  });
}

export function renderSpatialGalleryCard(
  card: SpatialGalleryCard,
  selected: boolean,
  onSelect: (id: string) => void,
): HTMLElement {
  // 목록은 축소 그림만 굽는다. 맵 컴파일은 상세 스테이지로 미룬다.
  const thumb = deferredSpatialCardThumb(card, () => renderSpatialListThumb(card));
  const badges: HTMLElement[] = [];
  if (card.source === "default") badges.push(el("span", { class: "spatial-card-badge", text: "기본" }));
  if (card.source === "own" && !card.compatibility) badges.push(el("span", { class: "spatial-card-badge", text: "내 것" }));
  if (card.compatibility) badges.push(el("span", { class: "spatial-card-badge", text: "호환" }));
  if (card.mapUsage) badges.push(el("span", { class: "spatial-card-badge", text: "맵 사용" }));
  if (card.source === "placed" && !card.mapUsage) badges.push(el("span", { class: "spatial-card-badge", text: "배치" }));
  if (card.usage > 0) badges.push(el("span", { class: "spatial-card-badge is-count", text: String(card.usage) }));
  if (card.missingSource) {
    badges.push(el("span", {
      class: "spatial-card-badge is-missing",
      text: "원본 없음",
      dataset: { testid: "spatial-source-missing" },
    }));
  }
  const subtitle = cardSubtitle(card);
  // 설계 카드는 쓰임을 말한다 — 안 쓰이는 설계가 눈에 보여야 지우든 쓰든 결정이 된다.
  // canonical 설계만 센다: 기본 카탈로그 카드의 localId 는 라이브러리 설계 id 와
  // 거리낌없이 겹친다(둘 다 "inn"). 그대로 두면 기본 카드가 내 설계의 배치를 빌려 표시한다.
  const usage = card.canonicalSource ? designUsage(visibleAuthoringProject(), card.canonicalSource.id) : null;
  const usageLine = usage === null ? null : el("span", {
    class: `spatial-card-usage${usage.rows.length === 0 ? " is-idle" : ""}`,
    text: usageSummary(usage),
    dataset: { testid: `spatial-card-usage-${card.id}` },
  });
  return el("button", {
    class: `spatial-card${selected ? " is-selected" : ""}`,
    attrs: { type: "button", title: card.name },
    dataset: { testid: `spatial-card-${card.id}`, cardId: card.id, source: card.source },
    on: { click: () => onSelect(card.id) },
    children: [
      el("div", { class: "spatial-card-thumb", children: [thumb] }),
      el("div", { class: "spatial-card-caption", children: [
        el("span", { class: "spatial-card-name", text: card.name }),
        ...(subtitle ? [el("span", { class: "spatial-card-sub", text: subtitle })] : []),
        ...(usageLine ? [usageLine] : []),
        el("span", { class: "spatial-card-badges", children: badges }),
      ] }),
    ],
  });
}
