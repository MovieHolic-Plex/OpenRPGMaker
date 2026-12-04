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

  it("flags missing opening first once a project has authored content, and honors explicit disable or skip", () => {
    const project = createBlankProject("Frieren Fan Game");
    const firstMap = Object.values(project.maps)[0]!;
    firstMap.events.push({
      id: "ev_1",
      name: "NPC",
      x: 2,
      y: 2,
      pages: [{ conditions: [], trigger: "action", commands: [] }],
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

    // Explicitly disabling opening (enabled: false) counts as intentionally handled (done)
    project.system.opening = { enabled: false, skippable: true, scenes: [] };
    const disabledReport = evaluateProjectEssentials(project);
    expect(disabledReport.items.find((i) => i.id === "opening")?.status).toBe("done");
    expect(essentialsAlertScopeForProject(project)).toBeTruthy();
  });

  it("reaches 5/5 done when opening, title art, valid start, bgm, and ending are all authored", () => {
    const project = createBlankProject("Complete RPG");
    const firstMap = Object.values(project.maps)[0]!;
    firstMap.bgm = { resourceId: "cc0-bgm-town", volume: 0.8, pitch: 1 };
    firstMap.events.push({
      id: "ev_end",
      name: "Ending Trigger",
      x: 3,
      y: 3,
      pages: [
        {
          conditions: [],
          trigger: "action",
          commands: [{ kind: "ending", title: "Fin", message: "The End" }],
        },
      ],
    });
    project.system.opening = {
      enabled: true,
      skippable: true,
      scenes: [{ id: "s1", kind: "text", durationMs: 3000, title: "Prologue", narration: "Start" }],
    };
    project.system.titleScreen = {
      ...(project.system.titleScreen ?? {}),
      backgroundResourceId: "title_bg_1",
    };

    const report = evaluateProjectEssentials(project);
    expect(report.doneCount).toBe(5);
    expect(report.activeMissing).toHaveLength(0);
    expect(report.primaryAlert).toBeNull();
  });
});
