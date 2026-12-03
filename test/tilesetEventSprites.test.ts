// @vitest-environment happy-dom
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { resolveRegionEventSprites } from "@/ai/toolImageEventSprites";
import { renderNpcGraphicPicker } from "@/editor/panels/eventEditor/npcGraphicPicker";
import { eventGraphicPreviewResource } from "@/editor/panels/eventEditor/eventGraphicPreviewResource";
import { renderEventGraphicPreview } from "@/editor/panels/eventEditor/eventGraphicPreview";
import { derivedScaleForBody } from "@/editor/panels/eventEditor/pageFootprint";
import { eventSpriteScale, resolveEventSpriteTexture } from "@/player/eventSpriteResources";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import {
  resolveTilesetKitSprite,
  resolveTilesetTileSprite,
  tilesetKitSpriteId,
  tilesetTileSpriteId,
} from "@/project/tilesetEventSprites";
import {
  BEODEUL_PLACEABLE_OBJECTS,
  beodeulObjectTextureKey,
  resolveBeodeulObjectUrl,
} from "@/assets/beodeulPlaceableObjects";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import type { EventPage, SectionStructureKitDef } from "@/project/types";

describe("Event graphics for interactive props (iprop:) and tileset objects (tile:/kit:)", () => {
  let mapId: string;
  let tilesetId: string;
  const page = (): EventPage => store.getCurrent().maps[mapId]!.events[0]!.pages![0]!;
  const get = (id: string) => document.querySelector<HTMLElement>(`[data-testid="${id}"]`)!;

  beforeEach(() => {
    const project = createBlankProject();
    mapId = project.startMapId;
    tilesetId = project.maps[mapId]!.tilesetId;
    const boulderKit: SectionStructureKitDef = {
      id: "stone-boulder-2x2",
      kind: "section",
      name: "큰 바위",
      width: 2,
      height: 2,
      tileSize: 16,
      rows: [
        { tiles: [1, 2], upperTiles: [-1, -1] },
        { tiles: [3, 4], upperTiles: [-1, -1] },
      ],
      learnedFrom: { kind: "manual" },
    };
    project.tilesets[tilesetId] = {
      ...project.tilesets[tilesetId]!,
      structureKits: [...(project.tilesets[tilesetId]!.structureKits ?? []), boulderKit],
    };
    project.maps[mapId]!.events = [{
      id: "obj_ev",
      x: 4,
      y: 4,
      trigger: { kind: "action" },
      commands: [],
      pages: [{
        id: "p1",
        name: "페이지 1",
        graphic: { sprite: { type: "bundled", id: "tex_easyrpg_charset_people1" }, direction: "down" },
        conditions: [],
        trigger: { kind: "action" },
        priority: "same",
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: [],
      }],
    }];
    store.replace(project);
  });

  afterEach(() => {
    vi.restoreAllMocks();
    document.body.replaceChildren();
  });

  it("lets the user pick an interactive prop (door/chest/rock) with initial frame from the Objects tab", () => {
    const close = vi.fn();
    document.body.replaceChildren(renderNpcGraphicPicker(mapId, "obj_ev", page(), close));

    expect(get("event-graphic-prop-hub").hidden).toBe(true);
    get("event-graphic-tab-prop").click();
    expect(get("event-graphic-prop-hub").hidden).toBe(false);
    expect(get("event-graphic-prop-panel").hidden).toBe(false);

    get("event-graphic-prop-cat-door-pass").click();
    const firstDoorRow = document.querySelector<HTMLButtonElement>('[data-testid^="event-graphic-prop-"].event-graphic-resource-row');
    expect(firstDoorRow).not.toBeNull();
    const pickedPropId = firstDoorRow!.dataset.propId!;
    firstDoorRow!.click();

    const frame1 = get("event-graphic-prop-frame-1");
    if (frame1) frame1.click();
    get("event-graphic-confirm").click();

    expect(close).toHaveBeenCalledOnce();
    expect(page().graphic.sprite).toEqual({ type: "bundled", id: `iprop:${pickedPropId}` });
    if (frame1) expect(page().graphic.pattern).toBe(1);

    // Re-opening starts on the Objects tab directly.
    document.body.replaceChildren(renderNpcGraphicPicker(mapId, "obj_ev", page(), vi.fn()));
    expect(get("event-graphic-prop-hub").hidden).toBe(false);
    expect(get("event-graphic-prop-panel").hidden).toBe(false);
  });

  it("supports Beodeul placeable objects (1,797), CC0 icons (1,057), farming crops, and excludes in-battle monsters", () => {
    // 1) Beodeul placeable object via 기물·오브젝트 → 버들항 기물 sub-tab
    const sampleBd = BEODEUL_PLACEABLE_OBJECTS[0]!;
    const expectedBdKey = beodeulObjectTextureKey(sampleBd.id);
    const closeBd = vi.fn();
    document.body.replaceChildren(renderNpcGraphicPicker(mapId, "obj_ev", page(), closeBd));
    get("event-graphic-tab-prop").click();
    get("event-graphic-prop-sub-beodeul").click();
    expect(get("event-graphic-beodeul-panel").hidden).toBe(false);
    get(`event-graphic-beodeul-${sampleBd.id}`).click();
    get("event-graphic-confirm").click();

    expect(closeBd).toHaveBeenCalledOnce();
    expect(page().graphic.sprite).toEqual({ type: "bundled", id: expectedBdKey });
    expect(resolveBeodeulObjectUrl(expectedBdKey)).toBe(`/assets/beodeul-objects/${sampleBd.id}.png`);
    expect(resolveAssetResourceUrl(expectedBdKey)).toContain(`/assets/beodeul-objects/${sampleBd.id}.png`);
    expect(resolveEventSpriteTexture(store.getCurrent(), expectedBdKey, undefined)).toMatchObject({
      texture: expectedBdKey,
      frame: "__BASE",
      propTileScale: true,
    });
    expect(eventGraphicPreviewResource(store.getCurrent(), page().graphic)?.kind).toBe("sprite");

    // 2) CC0 item icon + farming crop via 아이템·작물 tab
    const closeIcon = vi.fn();
    document.body.replaceChildren(renderNpcGraphicPicker(mapId, "obj_ev", page(), closeIcon));
    get("event-graphic-tab-item").click();
    get("event-graphic-icon-cc0-jetrel-crystal").click();
    get("event-graphic-confirm").click();
    expect(closeIcon).toHaveBeenCalledOnce();
    expect(page().graphic.sprite).toEqual({ type: "bundled", id: "cc0-jetrel-crystal" });

    const closeCrop = vi.fn();
    document.body.replaceChildren(renderNpcGraphicPicker(mapId, "obj_ev", page(), closeCrop));
    expect(get("event-graphic-item-panel").hidden).toBe(false);
    get("event-graphic-item-sub-crop").click();
    get("event-graphic-crop-farming-crop-corn").click();
    get("event-graphic-crop-frame-2").click();
    get("event-graphic-confirm").click();
    expect(closeCrop).toHaveBeenCalledOnce();
    expect(page().graphic.sprite).toEqual({ type: "bundled", id: "farming-crop-corn" });
    expect(page().graphic.pattern).toBe(2);
    expect(resolveEventSpriteTexture(store.getCurrent(), "farming-crop-corn", 2)).toMatchObject({
      texture: "farming-crop-corn",
      frame: 2,
      propTileScale: true,
    });
    expect(eventGraphicPreviewResource(store.getCurrent(), page().graphic)?.kind).toBe("sprite");

    // In-battle monster sprites are excluded from the field event graphic picker.
    expect(document.querySelector('[data-testid="event-graphic-tab-monster"]')).toBeNull();
  });

  it("supports tileset prefab objects (kit:) and single 1x1 tiles (tile:) end-to-end", () => {
    const close = vi.fn();
    document.body.replaceChildren(renderNpcGraphicPicker(mapId, "obj_ev", page(), close));

    get("event-graphic-tab-tileset").click();
    expect(get("event-graphic-tileset-panel").hidden).toBe(false);

    get("event-graphic-tileset-mode-prefab").click();
    get("event-graphic-kit-stone-boulder-2x2").click();
    get("event-graphic-confirm").click();

    expect(close).toHaveBeenCalledOnce();
    const expectedKitId = tilesetKitSpriteId(tilesetId, "stone-boulder-2x2");
    expect(page().graphic.sprite).toEqual({ type: "bundled", id: expectedKitId });
    expect(page().footprint).toEqual({ width: 2, height: 2 });
    expect(page().passRows).toBe(2);

    const project = store.getCurrent();
    expect(resolveTilesetKitSprite(project, expectedKitId)?.width).toBe(2);
    const kitTex = resolveEventSpriteTexture(project, expectedKitId, undefined);
    expect(kitTex).toMatchObject({ texture: expectedKitId, frame: "__BASE", propTileScale: true, tileUnitPx: 16 });
    expect(eventSpriteScale(kitTex, { width: 32, height: 32 }, 1, 16)).toBe(1);
    expect(derivedScaleForBody({ width: 2, height: 2 }, page().graphic)).toBe(1);

    const kitPreview = eventGraphicPreviewResource(project, page().graphic);
    expect(kitPreview?.kind).toBe("tileKit");
    const previewEl = renderEventGraphicPreview(page().graphic);
    expect(previewEl.dataset.graphicKind).toBe("tileKit");

    const regionRes = resolveRegionEventSprites(project, project.maps[mapId]!, { x: 0, y: 0, w: 10, h: 10 }, 16);
    expect(regionRes.ok).toBe(true);
    if (regionRes.ok) {
      expect(regionRes.sprites[0]?.kitCells?.length).toBe(4);
    }

    // Now pick a single 1x1 tile from the Tileset tab.
    const closeTile = vi.fn();
    document.body.replaceChildren(renderNpcGraphicPicker(mapId, "obj_ev", page(), closeTile));
    expect(get("event-graphic-tileset-panel").hidden).toBe(false);
    get("event-graphic-tileset-mode-tile").click();
    get("event-graphic-tile-7").click();
    get("event-graphic-confirm").click();

    expect(closeTile).toHaveBeenCalledOnce();
    const expectedTileId = tilesetTileSpriteId(tilesetId, 7);
    expect(page().graphic.sprite).toEqual({ type: "bundled", id: expectedTileId });
    expect(page().footprint).toEqual({ width: 1, height: 1 });
    expect(resolveTilesetTileSprite(store.getCurrent(), expectedTileId)?.frameName).toBe("tile_7");
    const tileTex = resolveEventSpriteTexture(store.getCurrent(), expectedTileId, undefined);
    expect(tileTex?.frame).toBe("tile_7");
    expect(tileTex?.propTileScale).toBe(true);
  });
});
