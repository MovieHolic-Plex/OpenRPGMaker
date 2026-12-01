import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { PNG } from "pngjs";
import { describe, expect, it } from "vitest";
import { projectCharsetAssets } from "@/assets/charsetCatalog";
import { pickNpcGraphic, queryNpcGraphics } from "@/assets/charsetQuery";
import { charsetFrameIndex, decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import {
  GIANT_AIRSHIP_CHARSET_ASSETS,
  GIANT_AIRSHIP_CHARSET_RESOURCE_ID,
  GIANT_AIRSHIP_CHARSET_SEMANTICS,
  GIANT_AIRSHIP_CHARSET_TEXTURE_KEY,
  giantAirshipFrameSource,
  isGiantAirshipCharsetTextureKey,
} from "@/assets/giantAirshipCharsets";
import { resolveRegionEventSprites } from "@/ai/toolImageEventSprites";
import {
  eventGraphicEditableScale,
  eventGraphicRenderScale,
} from "@/editor/panels/eventEditor/eventGraphicPreview";
import { derivedScaleForBody } from "@/editor/panels/eventEditor/pageFootprint";
import { charsetGraphic } from "@/editor/tools/eventCompile";
import { VEHICLE_TOOLS } from "@/editor/tools/vehicleTools";
import { charsetWalkFrameIndex, isCharsetLikeTextureKey } from "@/player/charsetMotion";
import { eventSpriteScale, isCharsetSpriteTexture, resolveEventSpriteTexture } from "@/player/eventSpriteResources";
import { playerCharacterScale } from "@/player/playerCharacterScale";
import { resolvePlayerSpriteResource } from "@/player/playerSpriteResources";
import { charsetFamilyOf } from "@/project/charsetFamily";
import { createBlankProject } from "@/project/defaults";
import { collectResourceIds } from "@/project/io/resourceReferenceValidation";
import { startSession } from "@/project/session";
import { store } from "@/project/store";
import {
  isGiantAirshipConfig,
  normalizeVehicleConfigs,
  vehicleCharacterIndex,
  vehicleSheet,
  vehicleSheetForProject,
} from "@/project/vehicles";
import { collectWebExportAssets } from "@/project/webExportAssets";

describe("3x3 Giant Airship Charset & Vehicle System (GiantAirships1, 48x48 native 1:1)", () => {
  it("ships a 576x384 RGBA sheet with 4 occupied 48x48 giant airship slots, binary alpha, and no pure black", () => {
    expect(GIANT_AIRSHIP_CHARSET_ASSETS).toHaveLength(1);
    const sheet = GIANT_AIRSHIP_CHARSET_ASSETS[0]!;
    const file = [resolve(sheet.path), resolve("public", sheet.path)].find(existsSync);
    expect(file).toBeDefined();
    const png = PNG.sync.read(readFileSync(file!));
    expect(png.width).toBe(576);
    expect(png.height).toBe(384);
    expect(sheet.cellWidth).toBe(48);
    expect(sheet.cellHeight).toBe(48);
    expect(sheet.footprint).toEqual({ width: 3, height: 3 });
    expect(sheet.passRows).toBe(2);
    expect(sheet.occupiedSlots).toEqual([0, 1, 2, 3]);
    expect(GIANT_AIRSHIP_CHARSET_SEMANTICS).toHaveLength(4);

    const paletteFile = resolve("harness/object-gen-v2/palettes/fable-city.json");
    const allowedHex = new Set<string>();
    if (existsSync(paletteFile)) {
      const palette = JSON.parse(readFileSync(paletteFile, "utf8")) as { ramps: Record<string, string[]> };
      for (const ramp of Object.values(palette.ramps)) {
        for (const hex of ramp) allowedHex.add(hex.toLowerCase());
      }
    }

    let partialAlpha = 0;
    let pureBlack = 0;
    let paletteViolations = 0;
    for (let i = 0; i < png.data.length; i += 4) {
      const a = png.data[i + 3]!;
      if (a > 0 && a < 255) partialAlpha += 1;
      if (a === 255) {
        const r = png.data[i]!;
        const g = png.data[i + 1]!;
        const b = png.data[i + 2]!;
        if (r === 0 && g === 0 && b === 0) pureBlack += 1;
        if (allowedHex.size > 0) {
          const hex = `#${r.toString(16).padStart(2, "0")}${g.toString(16).padStart(2, "0")}${b.toString(16).padStart(2, "0")}`;
          if (!allowedHex.has(hex)) paletteViolations += 1;
        }
      }
    }
    expect(partialAlpha).toBe(0);
    expect(pureBlack).toBe(0);
    expect(paletteViolations).toBe(0);
  });

  it("resolves all 4 giant airships by Korean & English semantic queries and classifies under object family", () => {
    expect(pickNpcGraphic("그랜드 비공정")?.characterIndex).toBe(0);
    expect(pickNpcGraphic("빅토리아 증기 비행선")?.characterIndex).toBe(1);
    expect(pickNpcGraphic("황실 전함 비공정")?.characterIndex).toBe(2);
    expect(pickNpcGraphic("성간 스타크루저")?.characterIndex).toBe(3);
    expect(queryNpcGraphics("대형 비행선", 10).length).toBeGreaterThanOrEqual(4);
    expect(
      queryNpcGraphics("vehicle", 20).filter((m) => m.entry.textureKey === GIANT_AIRSHIP_CHARSET_TEXTURE_KEY),
    ).toHaveLength(4);
    expect(charsetFamilyOf(undefined, GIANT_AIRSHIP_CHARSET_RESOURCE_ID)).toBe("object");
    expect(charsetFamilyOf(undefined, GIANT_AIRSHIP_CHARSET_TEXTURE_KEY)).toBe("object");
    const clampedGraphic = charsetGraphic(GIANT_AIRSHIP_CHARSET_TEXTURE_KEY, 7);
    expect(decodeCharsetFrameIndex(clampedGraphic.pattern as number).characterIndex).toBe(3);
  });

  it("wires size:'giant' through place_vehicle, normalizeVehicleConfigs, player sprite resolution, native 1:1 scaling, and web export", () => {
    const project = createBlankProject();
    const mapId = Object.keys(project.maps)[0]!;
    const map = project.maps[mapId]!;
    const placeVehicle = VEHICLE_TOOLS.find((t) => t.name === "place_vehicle")!;

    // Place a 3x3 giant airship (slot #2 Imperial Dreadnought) with Mode 7 enabled
    const res = placeVehicle.run(project, {
      vehicle: "airship",
      mapId,
      x: 4,
      y: 5,
      size: "giant",
      characterIndex: 2,
      flightView: "mode7",
    });
    expect(res.data).toMatchObject({
      id: "airship",
      size: "giant",
      characterIndex: 2,
      flightView: "mode7",
      mapId,
      x: 4,
      y: 5,
    });
    expect(isGiantAirshipConfig(project, "airship")).toBe(true);
    expect(vehicleSheet("airship", { size: "giant" })).toEqual({
      resourceId: GIANT_AIRSHIP_CHARSET_RESOURCE_ID,
      textureKey: GIANT_AIRSHIP_CHARSET_TEXTURE_KEY,
    });
    expect(vehicleSheetForProject(project, "airship").textureKey).toBe(GIANT_AIRSHIP_CHARSET_TEXTURE_KEY);
    expect(vehicleCharacterIndex(project, "airship")).toBe(2);

    // Moving the airship without specifying size keeps size:"giant" and characterIndex:2
    const moved = placeVehicle.run(project, { vehicle: "airship", mapId, x: 6, y: 6 });
    expect(moved.data).toMatchObject({ size: "giant", characterIndex: 2, flightView: "mode7" });

    // Normalization preserves size:"giant", clamps index to 0..3, and strips size from non-airship vehicles
    const normalized = normalizeVehicleConfigs([
      { id: "airship", size: "giant", characterIndex: 7, mapId, x: 4, y: 5 },
      { id: "boat", size: "giant", characterIndex: 0, mapId, x: 1, y: 1 },
    ]);
    expect(normalized?.[0]).toMatchObject({ id: "airship", size: "giant", characterIndex: 3 });
    expect(normalized?.[1]?.size).toBeUndefined();

    // Boarded player sprite uses GiantAirships1 and scales natively at tileSize/16 (1 on 16px, 3 on 48px)
    const session = startSession(project);
    session.vehicle = { boardedId: "airship" };
    const playerRes = resolvePlayerSpriteResource(project, session);
    expect(playerRes.resourceId).toBe(GIANT_AIRSHIP_CHARSET_RESOURCE_ID);
    expect(playerRes.texture).toBe(GIANT_AIRSHIP_CHARSET_TEXTURE_KEY);
    expect(playerRes.characterIndex).toBe(2);

    store.replace(project);
    const map16 = { ...map, tileSize: 16 };
    const map48 = { ...map, tileSize: 48 };
    const giantPlayer = { width: 48, texture: { key: GIANT_AIRSHIP_CHARSET_TEXTURE_KEY } };
    expect(playerCharacterScale({ map: map16, player: giantPlayer })).toBe(1);
    expect(playerCharacterScale({ map: map48, player: giantPlayer })).toBe(3);

    // Bundled asset & web export include GiantAirships1.png automatically when configured as a vehicle
    expect(collectResourceIds(project).has(GIANT_AIRSHIP_CHARSET_TEXTURE_KEY)).toBe(true);
    expect(collectWebExportAssets(project).some((a) => a.sourcePath === "assets/generated/vehicles/GiantAirships1.png")).toBe(true);

    // Switching back to size:"standard" removes size field cleanly
    const reverted = placeVehicle.run(project, { vehicle: "airship", mapId, x: 4, y: 5, size: "standard" });
    expect((reverted.data as { size?: string }).size).toBeUndefined();
    expect(vehicleSheetForProject(project, "airship").textureKey).toBe("tex_easyrpg_charset_vehicles");
  });

  it("also works as a placeable 3x3 map event with 1:1 scaling and show_map_region rendering", () => {
    const project = createBlankProject();
    const mapId = Object.keys(project.maps)[0]!;
    const map = project.maps[mapId]!;
    store.replace(project);

    expect(projectCharsetAssets(project).some((a) => a.textureKey === GIANT_AIRSHIP_CHARSET_TEXTURE_KEY)).toBe(true);
    expect(isCharsetLikeTextureKey(GIANT_AIRSHIP_CHARSET_TEXTURE_KEY)).toBe(true);
    expect(isGiantAirshipCharsetTextureKey(GIANT_AIRSHIP_CHARSET_TEXTURE_KEY)).toBe(true);

    const baseFrame = charsetFrameIndex({ characterIndex: 1, direction: "right", pattern: 1 });
    const tex = resolveEventSpriteTexture(project, GIANT_AIRSHIP_CHARSET_TEXTURE_KEY, baseFrame);
    expect(tex).not.toBeNull();
    expect(isCharsetSpriteTexture(tex)).toBe(true);
    expect(eventSpriteScale(tex, { width: 48, height: 48 }, 1, 16, "auto", 16)).toBe(1);
    expect(eventSpriteScale(tex, { width: 48, height: 48 }, 1, 48, "auto", 48)).toBe(3);
    expect(charsetWalkFrameIndex(baseFrame, "up", 2)).toBe(
      charsetFrameIndex({ characterIndex: 1, direction: "up", pattern: 2 }),
    );

    const graphic = {
      sprite: { type: "bundled" as const, id: GIANT_AIRSHIP_CHARSET_TEXTURE_KEY },
      direction: "right" as const,
      pattern: baseFrame,
      scale: 1,
      scaleMode: "auto" as const,
    };
    expect(derivedScaleForBody({ width: 3, height: 3 }, graphic)).toBe(1);
    expect(eventGraphicEditableScale(graphic, 48)).toBe(1);
    expect(eventGraphicRenderScale(graphic, 48)).toBe(3);

    map.events.push({
      id: "ev_docked_airship",
      name: "Docked Dirigible",
      x: 5,
      y: 6,
      trigger: "action",
      commands: [],
      pages: [{
        id: "page_1",
        name: "Default",
        conditions: [],
        graphic,
        footprint: { width: 3, height: 3 },
        passRows: 2,
        trigger: "action",
        priority: "same",
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: [],
      }],
    });
    const region = resolveRegionEventSprites(project, map, { x: 0, y: 0, w: 12, h: 12 }, 16);
    expect(region.ok).toBe(true);
    if (region.ok) {
      const sprite = region.sprites.find((s) => s.eventId === "ev_docked_airship");
      expect(sprite?.destW).toBe(48);
      expect(sprite?.destH).toBe(48);
      expect(sprite?.frame).toEqual(giantAirshipFrameSource({ characterIndex: 1, direction: "right", pattern: 1 }));
    }
  });
});
