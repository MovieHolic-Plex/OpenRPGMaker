// @vitest-environment happy-dom
import { existsSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { renderNpcGraphicPicker } from "@/editor/panels/eventEditor/npcGraphicPicker";
import { eventGraphicPreviewResource } from "@/editor/panels/eventEditor/eventGraphicPreviewResource";
import { derivedScaleForBody } from "@/editor/panels/eventEditor/pageFootprint";
import { editorEventMarkerTexture } from "@/editor/editSceneEventMarkers";
import { eventSpriteFrameForDirection, eventSpriteScale, resolveEventSpriteTexture } from "@/player/eventSpriteResources";
import { setNpcIdleFrame, setNpcWalkFrame } from "@/player/playSceneAutonomousSprites";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import {
  allTransitVehicleSprites,
  transitVehicleFootprint,
  transitVehicleFromSpriteId,
  transitVehiclePassRows,
  transitVehicleSpriteId,
} from "@/project/transitVehicleSprites";
import { transitVehicleImagePaths } from "@/project/webExportAssets";
import type { EventPage } from "@/project/types";

describe("Transit vehicle event graphics (tveh:<id>)", () => {
  let mapId: string;
  const page = (): EventPage => store.getCurrent().maps[mapId]!.events[0]!.pages![0]!;
  const get = (id: string) => document.querySelector<HTMLElement>(`[data-testid="${id}"]`)!;

  beforeEach(() => {
    const project = createBlankProject();
    mapId = project.startMapId;
    project.maps[mapId]!.events = [{
      id: "car_ev",
      x: 5,
      y: 5,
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

  it("exposes all bundled transit vehicles with existing PNG assets and resolves textures/frames per direction", () => {
    const vehicles = allTransitVehicleSprites();
    expect(vehicles.length).toBeGreaterThanOrEqual(29);
    for (const v of vehicles) {
      const publicPath = resolve("public", v.image.replace(/^\/+/u, ""));
      expect(existsSync(publicPath), v.image).toBe(true);
    }

    const spriteId = transitVehicleSpriteId("jp-car-white");
    expect(transitVehicleFromSpriteId(spriteId)?.name).toBe("흰 승용차");

    const texture = resolveEventSpriteTexture(store.getCurrent(), spriteId, undefined);
    expect(texture).toMatchObject({
      texture: spriteId,
      frame: "right",
      propTileScale: true,
      transitVehicle: true,
      origin: { x: 0.5, y: 1 },
    });
    expect(eventSpriteFrameForDirection(texture, "up")).toBe("up");
    expect(eventSpriteFrameForDirection(texture, "left")).toBe("left");
    expect(eventSpriteScale(texture, { width: 80, height: 48 }, 1, 16)).toBe(1);
    expect(eventSpriteScale(texture, { width: 80, height: 48 }, 1, 32)).toBe(2);

    const previewRight = eventGraphicPreviewResource(store.getCurrent(), {
      sprite: { type: "bundled", id: spriteId },
      direction: "right",
    });
    expect(previewRight?.kind).toBe("sprite");
    if (previewRight?.kind === "sprite") {
      expect(previewRight.frame).toEqual({ x: 0, y: 48, width: 80, height: 48 });
      expect(previewRight.propTileScale).toBe(true);
    }

    const previewDown = eventGraphicPreviewResource(store.getCurrent(), {
      sprite: { type: "bundled", id: spriteId },
      direction: "down",
    });
    expect(previewDown?.kind).toBe("sprite");
    if (previewDown?.kind === "sprite") {
      expect(previewDown.frame).toEqual({ x: 198, y: 0, width: 32, height: 96 });
    }

    expect(derivedScaleForBody({ width: 5, height: 2 }, { sprite: { type: "bundled", id: spriteId } })).toBe(1);
  });

  it("lets the user pick a vehicle and direction in npcGraphicPicker and updates footprint/passRows/export paths", () => {
    const close = vi.fn();
    document.body.replaceChildren(renderNpcGraphicPicker(mapId, "car_ev", page(), close));

    expect(get("event-graphic-vehicle-panel").hidden).toBe(true);
    get("event-graphic-tab-vehicle").click();
    expect(get("event-graphic-vehicle-panel").hidden).toBe(false);

    get("event-graphic-vehicle-jp-car-taxi").click();
    get("event-graphic-vehicle-dir-up").click();
    get("event-graphic-confirm").click();

    expect(close).toHaveBeenCalledOnce();
    const updated = page();
    expect(updated.graphic.sprite).toEqual({ type: "bundled", id: "tveh:jp-car-taxi" });
    expect(updated.graphic.direction).toBe("up");
    expect(updated.footprint).toEqual(transitVehicleFootprint(transitVehicleFromSpriteId("tveh:jp-car-taxi")!, "up"));
    expect(updated.footprint).toEqual({ width: 2, height: 5 });
    expect(updated.passRows).toBe(transitVehiclePassRows({ width: 2, height: 5 }));

    const marker = editorEventMarkerTexture(store.getCurrent(), updated.graphic);
    expect(marker?.frame).toBe("up");

    expect(transitVehicleImagePaths(store.getCurrent())).toContain("assets/jp-city/vehicles/jp-car-taxi.png");

    // Re-opening the picker starts directly on the vehicle tab with the saved vehicle selected.
    document.body.replaceChildren(renderNpcGraphicPicker(mapId, "car_ev", page(), vi.fn()));
    expect(get("event-graphic-vehicle-panel").hidden).toBe(false);
    expect(get("event-graphic-vehicle-title").textContent).toBe("택시");
  });

  it("switches directional frames when a vehicle event moves or stops", () => {
    const frames: Array<string | number> = [];
    const fakeSprite = {
      texture: { key: "tveh:jp-truck-box" },
      setFrame(frame: string | number) { frames.push(frame); },
      setPosition() {},
      setAlpha() {},
      setDepth() {},
      x: 0,
      y: 0,
    };
    setNpcWalkFrame(fakeSprite, 0, "left", 50, "walk", true);
    setNpcIdleFrame(fakeSprite, 0, "down", "walk", true);
    expect(frames).toEqual(["left", "down"]);
  });
});
