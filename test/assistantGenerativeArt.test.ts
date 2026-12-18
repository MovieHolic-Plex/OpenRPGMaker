import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import type { Project } from "@/project/types";
import { clearTurnDeclaration, declareTurn } from "@/ai/v2/request/declaration";
import { buildV2SystemPrompt } from "@/ai/v2/prompt/systemPrompt";
import { exposeV2Tools } from "@/ai/v2/tools/toolExposure";
import { createV2Tools } from "@/ai/v2/tools/verbs";
import { V2Session } from "@/ai/v2/turn/session";
import { bespokeArtProblems, gateProblems } from "@/ai/v2/judge/finishGate";
import { FINDING_EN_RULES, findingEn } from "@/ai/v2/judge/findingEn";

const TINY_PNG_DATA_URL =
  "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=";

function makeEnv(project: Project, task: string, options: { canGenerateImages?: boolean; capturePrompt?: (p: string, refs?: number) => void } = {}) {
  const canGenerateImages = options.canGenerateImages ?? true;
  return {
    ctx: { project, currentMapId: project.startMapId, assistantRun: true },
    request: { task, provider: "openai-codex", model: "gpt-6.2-sol", mapIds: [], project, projectKey: "gen-art-test" },
    canGenerateImages,
    ...(canGenerateImages
      ? {
          generateImage: async (req: { prompt: string; referenceImages?: readonly unknown[] }) => {
            options.capturePrompt?.(req.prompt, req.referenceImages?.length ?? 0);
            return { dataUrl: TINY_PNG_DATA_URL, mimeType: "image/png", model: "mock-img", provider: "openai-codex" };
          },
        }
      : {}),
    emit() {},
    record() {},
    sideChat: async () => "{}",
    render: async () => TINY_PNG_DATA_URL,
    checkpoint: async () => {},
    contextEpoch: () => 0,
  } as never;
}

describe("assistant generative art expansion (generate_art + art_gen kit + prompt)", () => {
  it("exposes art_gen kit tools and generate_art in edit scope when image generation is available", () => {
    const p = createBlankProject() as Project;
    const task = "보스전 배경이랑 회상 CG 그려줘";
    clearTurnDeclaration(task);
    declareTurn(task, { scope: "edit", kits: ["art_gen"] });
    const env = makeEnv(p, task, { canGenerateImages: true });
    const exposed = exposeV2Tools(env, createV2Tools(env, new V2Session()));
    clearTurnDeclaration(task);

    const up = exposed.tools.map((t) => t.name);
    expect(up.length).toBeLessThanOrEqual(20);
    for (const tool of ["generate_art", "generate_battle_backdrop", "generate_character_appearance", "generate_cutscene_art", "generate_game_over_image", "generate_image_asset"]) {
      expect(up, `art_gen kit must expose ${tool}`).toContain(tool);
    }
  });

  it("injects proactive generative art guidance only when canGenerateImages is true and scope is writable", () => {
    const p = createBlankProject() as Project;
    declareTurn("whole-art-prompt", { scope: "wholeGame" });
    const withImg = buildV2SystemPrompt(p, p.startMapId, "whole-art-prompt", undefined, "k", { canGenerateImages: true }).join("\n");
    const noImg = buildV2SystemPrompt(p, p.startMapId, "whole-art-prompt", undefined, "k", { canGenerateImages: false }).join("\n");
    clearTurnDeclaration("whole-art-prompt");

    expect(withImg).toContain("[Bespoke generative art: AVAILABLE]");
    expect(withImg).toContain("generate_art{target:'title'");
    expect(noImg).not.toContain("[Bespoke generative art: AVAILABLE]");

    declareTurn("question-only", { scope: "question" });
    const questionPrompt = buildV2SystemPrompt(p, p.startMapId, "question-only", undefined, "k", { canGenerateImages: true }).join("\n");
    clearTurnDeclaration("question-only");
    expect(questionPrompt).not.toContain("[Bespoke generative art: AVAILABLE]");
  });

  it("wires generate_art targets: title, cg (with reference), gameOver, and battleBackdrop", async () => {
    const p = createBlankProject() as Project;
    const troopId = "troop_boss_test";
    p.database.troops.push({
      id: troopId,
      name: "시계탑 수호자",
      members: [{ enemyId: p.database.enemies[0]?.id ?? "enemy_1", x: 120, y: 120 }],
      battleEventPages: [],
    } as never);

    const seen: Array<{ prompt: string; refs: number }> = [];
    const env = makeEnv(p, "아트 생성 테스트", {
      canGenerateImages: true,
      capturePrompt: (prompt, refs = 0) => seen.push({ prompt, refs }),
    });
    const session = new V2Session();
    const generateArt = createV2Tools(env, session).find((t) => t.name === "generate_art")!;
    const run = async (args: Record<string, unknown>) => {
      const res = await generateArt.execute("t", args);
      return JSON.parse((res.content[0] as { text: string }).text) as { ok: boolean; data?: { resourceId?: string }; summary?: string };
    };

    const title = await run({ target: "title", name: "타이틀 원화", prompt: "A gothic clocktower in rain at dusk." });
    expect(title.ok).toBe(true);
    const titleId = title.data!.resourceId!;
    expect((env as { ctx: { project: Project } }).ctx.project.system.titleScreen?.backgroundResourceId).toBe(titleId);

    const cg = await run({ target: "cg", name: "옥상 대면 CG", referenceResourceId: titleId, prompt: "Heroine facing the guardian beside glowing clock gears." });
    expect(cg.ok).toBe(true);
    const cgId = cg.data!.resourceId!;
    expect((env as { ctx: { project: Project } }).ctx.project.assets.uploaded[cgId]?.kind).toBe("picture");
    expect(seen[1]?.refs).toBe(1);

    const gameOver = await run({ target: "gameOver", prompt: "A shattered brass pocket watch on wet stones." });
    expect(gameOver.ok).toBe(true);
    expect((env as { ctx: { project: Project } }).ctx.project.system.gameOver?.backgroundResourceId).toBe(gameOver.data!.resourceId);

    const battleBg = await run({ target: "battleBackdrop", mapId: p.startMapId, troopId, prompt: "Side-view rainy plaza with warm streetlamps." });
    expect(battleBg.ok).toBe(true);
    const liveTroop = (env as { ctx: { project: Project } }).ctx.project.database.troops.find((t) => t.id === troopId);
    expect(liveTroop?.previewBackgroundResourceId).toBe(battleBg.data!.resourceId);
    expect(seen[3]?.refs).toBe(1);
  });

  it("enforces bespoke art in finishGate on whole-game runs and clears each check once generated or twice failed", () => {
    const task = "종탑 미스터리 RPG 한 편 만들어 줘";
    clearTurnDeclaration(task);
    declareTurn(task, { scope: "wholeGame" });

    const p = createBlankProject() as Project;
    p.meta.title = "빗소리 종탑";
    p.system.titleScreen = { ...p.system.titleScreen!, title: "빗소리 종탑", backgroundResourceId: "oprn-title-field" };
    p.system.opening = { enabled: true, skippable: true, scenes: [] } as never;
    p.gameBlueprint = {
      request: task,
      title: "빗소리 종탑",
      genre: "JRPG",
      playerGoal: "종탑 수호자를 물리친다",
      battles: true,
      cast: { hero: { name: "세린" }, boss: { name: "시계탑 수호자" } },
      steps: [{ id: "s1", kind: "battle", place: "광장", event: "수호자", action: "전투", gives: "승리", feeling: "긴장" }],
      ending: { name: "새벽", how: "클리어", feeling: "여운" },
    } as never;
    const troopId = "troop_guardian";
    p.database.troops.push({
      id: troopId,
      name: "시계탑 수호자",
      members: [{ enemyId: p.database.enemies[0]?.id ?? "enemy_1", x: 120, y: 120 }],
      battleEventPages: [],
    } as never);

    // 1) canGenerate=false -> no blockers
    expect(bespokeArtProblems(p, new V2Session(), false, task)).toEqual([]);

    // 2) canGenerate=true -> all 5 bespoke art gates fire with pure ASCII findingEn
    const findings = bespokeArtProblems(p, new V2Session(), true, task);
    const variants = findings.map((f) => f.variant);
    expect(variants).toEqual(["title", "hero-portrait", "battle-backdrop", "gameover", "event-cg"]);

    const gated = gateProblems(findings);
    for (const g of gated) {
      expect(g.en, g.key).toBeTruthy();
      expect(/[^\x20-\x7e]/u.test(g.en!), g.en).toBe(false);
      expect(g.en!.startsWith("[ship art-generation]"), g.en).toBe(true);
      expect(g.en!.length).toBeLessThanOrEqual(480);
    }

    // 3) Satisfy all 5 via uploaded resources -> 0 findings
    const upload = (id: string, kind: "title" | "backdrop" | "picture") => {
      p.assets.uploaded[id] = { id, kind, name: id, mimeType: "image/png", dataUrl: TINY_PNG_DATA_URL };
    };
    upload("gen-title-1", "title");
    p.system.titleScreen.backgroundResourceId = "gen-title-1";
    upload("appearance-bust-1", "picture");
    p.database.characterAppearances = [{ id: "app_hero", name: "세린", description: "시계공", bust: { resourceId: "appearance-bust-1" } }];
    p.database.actors[0]!.appearanceId = "app_hero";
    upload("battle_backdrop_1", "backdrop");
    p.database.troops.find((t) => t.id === troopId)!.previewBackgroundResourceId = "battle_backdrop_1";
    upload("gen-gameover-1", "backdrop");
    p.system.gameOver = { ...(p.system.gameOver ?? {}), backgroundResourceId: "gen-gameover-1" } as never;
    upload("gen-cg-1", "picture");

    expect(bespokeArtProblems(p, new V2Session(), true, task)).toEqual([]);

    // 4) Recorded failures (2x) or unavailable also open the gates cleanly
    const bare = createBlankProject() as Project;
    bare.gameBlueprint = p.gameBlueprint;
    bare.system.opening = p.system.opening;
    bare.database.troops = [{ id: troopId, name: "시계탑 수호자", members: [{ enemyId: "e1", x: 0, y: 0 }], battleEventPages: [] } as never];
    const failedSession = new V2Session();
    failedSession.artAttempts.set("title", { status: "failed", failures: 2 });
    failedSession.artAttempts.set("portrait", { status: "failed", failures: 2 });
    failedSession.artAttempts.set("battleBackdrop", { status: "failed", failures: 2 });
    failedSession.artAttempts.set("gameOver", { status: "unavailable" });
    failedSession.artAttempts.set("cg", { status: "failed", failures: 2 });
    expect(bespokeArtProblems(bare, failedSession, true, task)).toEqual([]);

    // Verify new findingEn rules are registered
    for (const r of ["ship:art-generation/hero-portrait", "ship:art-generation/battle-backdrop", "ship:art-generation/gameover", "ship:art-generation/event-cg"]) {
      expect(FINDING_EN_RULES).toContain(r);
      expect(findingEn({ judge: "ship", id: "art-generation", variant: r.split("/")[1], severity: "block", owner: "model", ko: "" })).toBeTruthy();
    }

    clearTurnDeclaration(task);
  });
});
