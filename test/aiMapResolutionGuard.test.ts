import { describe, expect, it } from "vitest";
import { freshBlankProject as createBlankProject } from "./support/blankProject";
import { preCheck } from "@/ai/v2/loop/argGuard";
import { getTool } from "@/editor/tools/toolRegistry";
import { lintScenePolish } from "@/project/lint/scenePolishLint";
import type { GameEvent } from "@/project/types";

describe("AI map resolution & zoom guard", () => {
  const mapPropsSchema = () => getTool("set_map_properties")!.parameters;
  const projectSettingsSchema = () => getTool("set_project_settings")!.parameters;

  it("renames set_map_properties cameraZoom typo to zoom and snaps fractional pixel-art zoom", () => {
    const project = createBlankProject();
    project.system.playResolution = { width: 480, height: 270 };
    const mapId = project.startMapId;

    const out = preCheck("set_map_properties", mapPropsSchema(), { mapId, cameraZoom: 1.5 }, project);
    expect(out.kind).toBe("ok");
    if (out.kind === "ok") {
      const args = out.args as Record<string, unknown>;
      expect(args.cameraZoom).toBeUndefined();
      expect(args.zoom).toBe(2);
      expect(out.notes.join(" ")).toContain("zoom");
      expect(out.notes.join(" ")).toContain("1.5 → 2");
    }
  });

  it("rejects excessive zoom that shrinks a low-res viewport below 12×8 tiles", () => {
    const wide = createBlankProject();
    wide.system.playResolution = { width: 480, height: 270 };
    const tooClose = preCheck("set_map_properties", mapPropsSchema(), { mapId: wide.startMapId, zoom: 3 }, wide);
    expect(tooClose.kind).toBe("reject");

    const okTwo = preCheck("set_map_properties", mapPropsSchema(), { mapId: wide.startMapId, zoom: 2 }, wide);
    expect(okTwo.kind).toBe("ok");

    const classic = createBlankProject();
    const classicTwo = preCheck("set_map_properties", mapPropsSchema(), { mapId: classic.startMapId, zoom: 2 }, classic);
    expect(classicTwo.kind).toBe("reject");
  });

  it("snaps fractional global cameraZoom on pixel screens and allows Emerald 480×320 @2x", () => {
    const wide = createBlankProject();
    wide.system.playResolution = { width: 480, height: 270 };
    const snapped = preCheck("set_project_settings", projectSettingsSchema(), { cameraZoom: 1.6 }, wide);
    expect(snapped.kind).toBe("ok");
    if (snapped.kind === "ok") {
      expect((snapped.args as Record<string, unknown>).cameraZoom).toBe(2);
    }

    const emerald = createBlankProject();
    const okEmerald = preCheck(
      "set_project_settings",
      projectSettingsSchema(),
      { playResolution: { width: 480, height: 320 }, cameraZoom: 2 },
      emerald,
    );
    expect(okEmerald.kind).toBe("ok");
  });

  it("rejects HD playResolution (>540p) without matching cameraZoom, and accepts paired HD zoom", () => {
    const project = createBlankProject();
    const unpaired = preCheck(
      "set_project_settings",
      projectSettingsSchema(),
      { playResolution: { width: 1280, height: 720 } },
      project,
    );
    expect(unpaired.kind).toBe("reject");

    const paired = preCheck(
      "set_project_settings",
      projectSettingsSchema(),
      { playResolution: { width: 1440, height: 1080 }, cameraZoom: 4.5 },
      project,
    );
    expect(paired.kind).toBe("ok");
    if (paired.kind === "ok") {
      expect((paired.args as Record<string, unknown>).cameraZoom).toBe(4.5);
    }
  });

  it("scene-map-smaller-than-screen lint points to set_map_properties zoom:2 instead of cameraZoom", () => {
    const project = createBlankProject();
    project.system.playResolution = { width: 480, height: 270 };
    const map = project.maps[project.startMapId]!;
    map.width = 10;
    map.height = 10;
    map.lowerTiles = Array.from({ length: 100 }, () => 1);
    map.upperTiles = Array.from({ length: 100 }, () => -1);
    map.events = [{ id: "ev_1", name: "NPC", x: 5, y: 5, pages: [{ id: "p1", name: "", conditions: [], trigger: { kind: "action" }, priority: "same", movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] } as unknown as GameEvent];

    const hit = lintScenePolish(project).find((issue) => issue.code === "scene-map-smaller-than-screen");
    expect(hit).toBeDefined();
    expect(hit!.message).toContain("zoom:2");
    expect(hit!.message).not.toContain("방 맵의 cameraZoom");

    project.system.playResolution = { width: 320, height: 240 };
    const classicHit = lintScenePolish(project).find((issue) => issue.code === "scene-map-smaller-than-screen");
    expect(classicHit).toBeDefined();
    expect(classicHit!.message).not.toContain("zoom:2");
  });

  it("handles review edge cases: 32px tile global limit, zoom=1.4 under global=2, and stored zoom on downsize", () => {
    const project32 = createBlankProject();
    project32.maps = {
      ...project32.maps,
      [project32.startMapId]: { ...project32.maps[project32.startMapId]!, tileSize: 32 },
    };
    const tooClose32 = preCheck(
      "set_project_settings",
      projectSettingsSchema(),
      { playResolution: { width: 480, height: 320 }, cameraZoom: 2 },
      project32,
    );
    expect(tooClose32.kind).toBe("reject");

    const global2 = createBlankProject();
    global2.system.playResolution = { width: 480, height: 270 };
    global2.system.cameraZoom = 2;
    const clearRisk = preCheck("set_map_properties", mapPropsSchema(), { mapId: global2.startMapId, zoom: 1.4 }, global2);
    expect(clearRisk.kind).toBe("reject");

    const hd = createBlankProject();
    hd.system.playResolution = { width: 1440, height: 1080 };
    hd.system.cameraZoom = 4.5;
    const downsizeWithoutZoom = preCheck(
      "set_project_settings",
      projectSettingsSchema(),
      { playResolution: { width: 480, height: 270 } },
      hd,
    );
    expect(downsizeWithoutZoom.kind).toBe("reject");
  });
});
