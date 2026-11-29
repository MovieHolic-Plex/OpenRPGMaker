import { describe, expect, it } from "vitest";
import {
  defaultDialogueExpressions,
  inferAppearanceArtStyle,
  projectUsesExpressionSets,
} from "@/editor/appearanceArtStyle";
import { assistantInventedPortraitError, APPEARANCE_IMAGE_ASSET_HINT } from "@/editor/assistantPortraitPolicy";
import { buildAppearanceImagePrompt } from "@/editor/characterAppearanceGeneration";
import { collectAppearanceReferences, type AppearanceReferenceReader } from "@/editor/characterAppearanceReferences";
import {
  prepareAppearanceGeneration,
  prepareOrCreateAppearanceGeneration,
  upsertCharacterAppearance,
} from "@/editor/tools/characterAppearanceTools";
import type { CharacterAppearanceRecord, Project } from "@/project/types";
import { createSharedTilesetBlankProject as createBlankProject } from "./support/sharedBlankProject";

function paintedProject(project: Project): Project {
  project.system = { ...project.system, genre: "story-cutscene" };
  return project;
}

describe("assistant appearance portrait path", () => {
  it("infers pixel versus painted style from the project", () => {
    const pixel = createBlankProject();
    pixel.system = { ...pixel.system, genre: "adventure-jrpg" };
    expect(inferAppearanceArtStyle(pixel)).toBe("pixel");
    expect(projectUsesExpressionSets(pixel)).toBe(false);

    const painted = paintedProject(createBlankProject());
    expect(inferAppearanceArtStyle(painted)).toBe("painted");
    expect(projectUsesExpressionSets(painted)).toBe(true);
    expect(defaultDialogueExpressions()).toEqual(["neutral", "happy", "sad", "angry", "surprised"]);
  });

  it("does not let a bundled EasyRPG actor roster outweigh a painted genre", () => {
    const project = paintedProject(createBlankProject());
    project.database.actors = Array.from({ length: 20 }, (_, index) => ({
      ...project.database.actors[0],
      id: `actor-${index}`,
      faceResourceId: `easyrpg-faceset-actor1-${String(index).padStart(2, "0")}`,
      characterResourceId: "easyrpg-charset-actor1",
    }));
    expect(inferAppearanceArtStyle(project)).toBe("painted");
    expect(projectUsesExpressionSets(project)).toBe(true);
  });

  it("lets the assistant create an appearance without a walk chip", () => {
    const project = createBlankProject();
    const actor = project.database.actors[0];
    actor.id = "actor-mira";
    actor.name = "Mira";
    actor.appearanceId = undefined;
    const { record, created } = upsertCharacterAppearance(project, {
      name: "Mira",
      description: "Green coat",
      actorIds: ["actor-mira"],
    });
    expect(created).toBe(true);
    expect(record.charset).toBeUndefined();
    expect(record.face).toBeUndefined();
    expect(record.bust).toBeUndefined();
    expect(project.database.characterAppearances?.some((entry) => entry.id === record.id)).toBe(true);
    expect(project.database.actors.find((actor) => actor.id === "actor-mira")?.appearanceId).toBe(record.id);
  });

  it("prepareOrCreate can invent a record; generate-only prepare does not", () => {
    const project = createBlankProject();
    expect(() => prepareAppearanceGeneration(project, { name: "Mira", slot: "bust" })).toThrow(/upsert_character_appearance|외형/);

    const prepared = prepareOrCreateAppearanceGeneration(project, { name: "Mira", description: "Green coat", slot: "bust" });
    expect(prepared.created).toBe(true);
    expect(prepared.slot).toBe("bust");
    expect(prepared.record.name).toBe("Mira");
    expect(project.database.characterAppearances?.some((entry) => entry.id === prepared.record.id)).toBe(true);
  });

  it("rejects invented SVG placeholders for faces and busts", () => {
    const svg = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg'></svg>";
    expect(assistantInventedPortraitError("faceset", svg)).toMatch(/generate_character_appearance/);
    expect(assistantInventedPortraitError("picture", "data:image/svg;base64,abc")).toMatch(/SVG/);
    expect(assistantInventedPortraitError("faceset", "data:image/png;base64,abc")).toBeUndefined();
    expect(assistantInventedPortraitError("charset", svg)).toBeUndefined();
    expect(APPEARANCE_IMAGE_ASSET_HINT).toMatch(/upsert_character_appearance/);
    expect(APPEARANCE_IMAGE_ASSET_HINT).toMatch(/generate_character_appearance/);
  });

  it("builds style-aware prompts instead of a fixed cel-anime gray fill", () => {
    const pixel = buildAppearanceImagePrompt("face", "Kael", "Gray tunic", {
      style: "pixel",
      hasIdentityReference: true,
      hasStyleReference: true,
    });
    expect(pixel.toLowerCase()).toMatch(/pixel/);
    expect(pixel).not.toMatch(/#D9D9D9/);
    expect(pixel.toLowerCase()).not.toMatch(/cel[- ]?anime/);

    const painted = buildAppearanceImagePrompt("bust", "Hana", "Night clerk", {
      style: "painted",
      emotion: "happy",
      hasStyleReference: true,
    });
    expect(painted).not.toMatch(/#D9D9D9/);
    expect(painted.toLowerCase()).not.toMatch(/cel[- ]?anime|opaque background/);
    expect(painted.toLowerCase()).toMatch(/happy|smile|smooth|painted|watercolor/);
    expect(painted.toLowerCase()).toMatch(/not a relabeled grid|separate single portrait/);
    expect(painted.toLowerCase()).not.toMatch(/output a (?:sprite\s*)?sheet|pack(?:ed)? as a 4\s*[x×]\s*4/);
  });

  it("collects identity refs first and optional style exemplars after", async () => {
    const project = createBlankProject();
    project.assets.uploaded["manual-charset"] = {
      id: "manual-charset", kind: "charset", name: "Sheet", dataUrl: "data:image/png;base64,c2hlZXQ=", meta: {},
    };
    project.assets.uploaded["manual-face"] = {
      id: "manual-face", kind: "faceset", name: "Face", dataUrl: "data:image/png;base64,ZmFjZQ==", meta: {},
    };
    const record: CharacterAppearanceRecord = {
      id: "appearance",
      name: "Mira",
      description: "Green coat",
      charset: { resourceId: "manual-charset", characterIndex: 0 },
      face: { resourceId: "manual-face" },
    };
    const reader: AppearanceReferenceReader = async (url) => url.startsWith("data:image/")
      ? url
      : `data:image/png;base64,${Buffer.from("other").toString("base64")}`;
    const identity = await collectAppearanceReferences(project, record, new AbortController().signal, reader);
    expect(identity.identityCount).toBe(2);
    expect(identity.styleCount).toBe(0);
    expect(identity.images.map((image) => image.data)).toEqual(["c2hlZXQ=", "ZmFjZQ=="]);
  });
});
