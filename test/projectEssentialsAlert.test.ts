import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import {
  evaluateProjectEssentials,
  essentialsAlertScopeForProject,
} from "@/editor/projectEssentialsAlert";

describe("Project Essentials Alert", () => {
  it("stays quiet on a completely blank single-map project with zero events", () => {
    const project = createBlankProject("Fresh Blank");
    for (const m of Object.values(project.maps)) m.events = [];
    const report = evaluateProjectEssentials(project);
    expect(report.meaningful).toBe(false);
  });

  it("flags missing opening first once a project has authored content, and honors per-item skip", () => {
    const project = createBlankProject("Frieren Fan Game");
    delete project.system.titleResourceId;
    if (project.system.titleScreen) {
      delete project.system.titleScreen.backgroundResourceId;
      delete project.system.titleScreen.titleGraphic;
      delete project.system.titleScreen.musicResourceId;
    }
    const firstMap = Object.values(project.maps)[0]!;
    delete firstMap.bgm;
    firstMap.events.push({
      id: "ev_1",
      name: "NPC",
      x: 2,
      y: 2,
      pages: [{
        id: "p0",
        name: "main",
        conditions: [],
        trigger: { kind: "action" },
        priority: "same",
        graphic: { transparent: true },
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: [],
      }],
    });

    const missingReport = evaluateProjectEssentials(project);
    expect(missingReport.meaningful).toBe(true);
    expect(missingReport.primaryAlert?.id).toBe("opening");
    expect(missingReport.activeMissing.some((i) => i.id === "opening")).toBe(true);
    expect(missingReport.activeMissing.some((i) => i.id === "title")).toBe(true);
    expect(missingReport.activeMissing.some((i) => i.id === "bgm")).toBe(true);
    expect(missingReport.activeMissing.some((i) => i.id === "ending")).toBe(true);
    expect(missingReport.items.find((i) => i.id === "start")?.status).toBe("done");

    // Skipping opening advances primaryAlert to the next missing essential (title)
    const skippedReport = evaluateProjectEssentials(project, ["opening"]);
    expect(skippedReport.items.find((i) => i.id === "opening")?.status).toBe("skipped");
    expect(skippedReport.primaryAlert?.id).toBe("title");
    expect(essentialsAlertScopeForProject(project)).toBeTruthy();
  });

  it("reaches 5/5 done when opening, title art, valid start, bgm, and ending are all authored", () => {
    const project = createBlankProject("Complete RPG");
    const firstMap = Object.values(project.maps)[0]!;
    firstMap.bgm = { mode: "custom", resourceId: "cc0-bgm-town", volume: 80 };
    firstMap.events.push({
      id: "ev_end",
      name: "Ending Trigger",
      x: 3,
      y: 3,
      pages: [
        {
          id: "p0",
          name: "end",
          conditions: [],
          trigger: { kind: "action" },
          priority: "same",
          graphic: { transparent: true },
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [{ kind: "ending", title: "Fin", subtitle: "The End" }],
        },
      ],
    });
    project.system.opening = {
      enabled: true,
      skippable: true,
      scenes: [{ id: "s1", kind: "text", durationMs: 3000, title: "Prologue", narration: "Start" }],
    };
    project.system.titleScreen = {
      ...project.system.titleScreen!,
      backgroundResourceId: "title_bg_1",
    };

    const report = evaluateProjectEssentials(project);
    expect(report.doneCount).toBe(5);
    expect(report.activeMissing).toHaveLength(0);
    expect(report.primaryAlert).toBeNull();
  });
});
