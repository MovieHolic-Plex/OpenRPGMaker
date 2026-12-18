import { describe, expect, it } from "vitest";
import { freshBlankProject as createBlankProject } from "./support/blankProject";
import { changedVisualMapIds, reviewVqaRound, vqaOverlapGrid, vqaShotPlan, type VqaShotPlanOptions } from "@/ai/v2/judge/vqa";
import { createV2Turn } from "@/ai/v2/turn/turn";
import type { PiAssistantV2Env } from "@/ai/v2/shared/env";
import type { Project } from "@/project/types";
import { composePiTask } from "@/ai/piAgent/executionRoute";
import { formatV2RegionNote } from "@/ai/intentDeclaration";
import { runTool } from "@/editor/tools";

function cloneProject(project: Project): Project {
  const { tilesets, assets, ...rest } = project;
  return { ...structuredClone(rest), tilesets, assets } as Project;
}

describe("v2 map screenshot VQA (mapsOnly · direct · fastRegion · declared wholeGame)", () => {
  it("changedVisualMapIds detects tile, new-map, and visual event edits while ignoring BGM and dialogue-only changes", () => {
    const base = createBlankProject();
    const mapId = base.startMapId;

    // 1) BGM-only change → no visual map change
    const bgmOnly = cloneProject(base);
    bgmOnly.maps[mapId]!.bgm = { mode: "custom", resourceId: "bgm_town" } as never;
    expect([...changedVisualMapIds(base, bgmOnly)]).toEqual([]);

    // 2) Tile change → visual map change detected
    const tileEdit = cloneProject(base);
    tileEdit.maps[mapId]!.lowerTiles[0] = (tileEdit.maps[mapId]!.lowerTiles[0] ?? 0) + 1;
    expect([...changedVisualMapIds(base, tileEdit)]).toEqual([mapId]);

    // 3) New map added → visual map change detected
    const newMap = cloneProject(base);
    newMap.maps["map_inn"] = { ...cloneProject(base).maps[mapId]!, id: "map_inn", name: "여관 1층" };
    expect([...changedVisualMapIds(base, newMap)]).toEqual(["map_inn"]);

    // 4) Dialogue-only change on existing event vs position change
    const withNpc = cloneProject(base);
    withNpc.maps[mapId]!.events = [{
      id: "ev_1",
      name: "마을 주민",
      x: 4,
      y: 5,
      trigger: "action",
      commands: [{ kind: "dialogue", speaker: "주민", text: "안녕" } as never],
      pages: [],
    }];
    const dialogueOnly = cloneProject(withNpc);
    dialogueOnly.maps[mapId]!.events[0]!.commands = [{ kind: "dialogue", speaker: "주민", text: "반가워" } as never];
    expect([...changedVisualMapIds(withNpc, dialogueOnly)]).toEqual([]);

    const movedNpc = cloneProject(withNpc);
    movedNpc.maps[mapId]!.events[0]!.x = 6;
    expect([...changedVisualMapIds(withNpc, movedNpc)]).toEqual([mapId]);

    // 5) Transparent event logic/condition page addition → no visual map change
    const withDoor = cloneProject(base);
    withDoor.maps[mapId]!.events = [{
      id: "ev_door",
      name: "잠긴 문",
      x: 5,
      y: 5,
      trigger: { kind: "action" },
      commands: [],
      pages: [{ id: "p0", conditions: [], graphic: { transparent: true }, trigger: { kind: "action" }, priority: "same", commands: [{ kind: "text", body: "잠겨 있다." }] } as never],
    }];
    const addedKeyPage = cloneProject(withDoor);
    addedKeyPage.maps[mapId]!.events[0]!.pages.push({
      id: "p1",
      conditions: [{ kind: "item", itemId: "item_old_key", present: true }],
      graphic: { transparent: true },
      trigger: { kind: "action" },
      priority: "same",
      commands: [{ kind: "text", body: "문이 열렸다." }],
    } as never);
    expect([...changedVisualMapIds(withDoor, addedKeyPage)]).toEqual([]);
  });

  it("vqaShotPlan(mapsOnly) shoots only changed maps plus a padded close-up when focusRegion is smaller than the map", () => {
    const p = createBlankProject();
    const startId = p.startMapId;
    p.maps[startId]!.width = 30;
    p.maps[startId]!.height = 24;
    p.maps["map_shop_int"] = { ...cloneProject(p).maps[startId]!, id: "map_shop_int", name: "상점 실내", width: 12, height: 10 };
    p.maps["map_untouched"] = { ...cloneProject(p).maps[startId]!, id: "map_untouched", name: "건드리지 않은 숲" };
    p.system.titleScreen = { backgroundResourceId: "title_bg_1" } as never;

    const plan = vqaShotPlan(p, new Set([startId, "map_shop_int"]), {
      scope: "mapsOnly",
      focusRegion: { mapId: startId, x: 10, y: 8, width: 6, height: 5 },
    });

    expect(plan.some((s) => s.kind === "title" || s.kind === "opening")).toBe(false);
    expect(plan.some((s) => s.ref === "map_untouched")).toBe(false);
    expect(plan[0]?.region).toEqual({ mapId: startId, x: 7, y: 5, w: 12, h: 11 });
    expect(plan[0]?.where).toContain("수정 영역 확대");
    expect(plan.filter((s) => !s.region).map((s) => s.ref)).toEqual([startId, "map_shop_int"]);
  });

  it("vqaOverlapGrid and vqaShotPlan(mapsOnly) keep small maps (<=26) single-shot and split large maps with 4-cell overlap", () => {
    expect(vqaOverlapGrid({ width: 24, height: 11 })).toEqual([]);
    expect(vqaOverlapGrid({ width: 26, height: 26 })).toEqual([]);
    expect(vqaOverlapGrid({ width: 52, height: 40 })).toHaveLength(4);
    expect(vqaOverlapGrid({ width: 72, height: 54 })).toHaveLength(9);

    const small = createBlankProject();
    small.maps[small.startMapId]!.width = 24;
    small.maps[small.startMapId]!.height = 11;
    expect(vqaShotPlan(small, new Set([small.startMapId]), { scope: "mapsOnly" })).toHaveLength(1);

    const medium = createBlankProject();
    medium.maps[medium.startMapId]!.width = 52;
    medium.maps[medium.startMapId]!.height = 40;
    const medPlan = vqaShotPlan(medium, new Set([medium.startMapId]), { scope: "mapsOnly" });
    expect(medPlan).toHaveLength(5);
    expect(medPlan[0]?.region).toBeUndefined();
    expect(medPlan.slice(1).every((s) => Boolean(s.region) && s.where.includes("4칸 오버랩"))).toBe(true);
  });

  it("build_hand_interior_room leaves beodeul_city south exit clear of box-like door mats and uses open brick passages instead of sideways front-doors", () => {
    const inspectInterior = (exitAt?: number) => {
      const p = cloneProject(createBlankProject());
      const ctx = { project: p };
      const r = runTool(ctx, "build_hand_interior_room", {
        mapId: p.startMapId,
        name: "여관 선술집",
        layout: { rooms: [{ kind: "tavern" }, { kind: "kitchen" }], ...(exitAt !== undefined ? { exitAt } : {}) },
      }) as { ok: boolean; data?: { mapId?: string; exits?: Array<{ x: number; y: number }> } };
      expect(r.ok).toBe(true);
      const map = ctx.project.maps[r.data?.mapId ?? p.startMapId]!;
      const ts = ctx.project.tilesets[map.tilesetId] as { tileMeta?: Array<{ label?: string }> };
      const mats: Array<{ x: number; y: number }> = [];
      const sideDoors: Array<{ x: number; y: number }> = [];
      for (let y = 0; y < map.height; y++) {
        for (let x = 0; x < map.width; x++) {
          const lo = map.lowerOverlayTiles?.[y * map.width + x] ?? -1;
          const up = map.upperTiles[y * map.width + x] ?? -1;
          if (lo >= 0 && /발깔개|매트/u.test(String(ts.tileMeta?.[lo]?.label ?? ""))) mats.push({ x, y });
          if (up >= 0 && /옆 칸막이의 트인 문목/u.test(String(ts.tileMeta?.[up]?.label ?? ""))) sideDoors.push({ x, y });
        }
      }
      return { exits: r.data?.exits ?? [], mats, sideDoors };
    };

    const def = inspectInterior();
    expect(def.exits).toHaveLength(1);
    expect(def.mats).toEqual([]);
    expect(def.sideDoors).toEqual([]);

    const shifted = inspectInterior(0.25);
    expect(shifted.exits).toHaveLength(1);
    expect(shifted.exits[0]!.x).not.toBe(def.exits[0]!.x);
    expect(shifted.mats).toEqual([]);
    expect(shifted.sideDoors).toEqual([]);
  });

  it("reviewVqaRound(mapsOnly) instructs the reviewer to inspect map screenshots without flagging missing title/opening", async () => {
    let sentPrompt = "";
    const round = await reviewVqaRound({
      task: "이 구역에 연못과 나무 다리를 놓아 줘",
      shots: [{ kind: "map", where: "맵 «시작 마을» (20×16칸)", ref: "map_start", image: "data:image/png;base64,AAAA" }],
      round: 1,
      previous: [],
      reviewer: "test-reviewer",
      scope: "mapsOnly",
      maxRounds: 2,
      chat: async (messages) => {
        sentPrompt = (messages[0] as { content: { text?: string }[] }).content[0]?.text ?? "";
        return JSON.stringify({ defects: [{ image: 1, where: "중앙 다리", what: "다리 끝이 물 위에 떠 있어 땅과 이어지지 않는다.", severity: "blocker" }] });
      },
    });

    expect(sentPrompt).toContain("Round 1 of 2");
    expect(sentPrompt).toContain("missing title screen, opening cutscene, endings");
    expect(round.defects).toHaveLength(1);
    expect(round.defects[0]?.severity).toBe("blocker");
    expect(round.defects[0]?.target).toEqual({ kind: "map", ref: "map_start" });
  });

  it("direct turn captures map screenshot for VQA, requests 1 repair on blocker, and re-photographs to verify the fix", async () => {
    const base = createBlankProject();
    const live = cloneProject(base);
    const mapId = live.startMapId;
    // Simulate a map edit before afterMain runs
    live.maps[mapId]!.lowerTiles[0] = (live.maps[mapId]!.lowerTiles[0] ?? 0) + 2;

    const capturedOpts: Array<VqaShotPlanOptions | undefined> = [];
    const events: Array<{ type?: string; name?: string; ok?: boolean; summary?: string }> = [];
    let reviewCall = 0;

    const request = {
      task: "시작 마을에 연못과 돌다리를 깔아 줘",
      provider: "local-cli:codex",
      model: "gpt-6.2-sol",
      mapIds: [mapId],
      project: base,
      currentMapId: mapId,
    } as never;

    const turn = createV2Turn(request, { onEvent: (e) => events.push(e as never) }, {
      captureVqaShots: async (_env, opts) => {
        capturedOpts.push(opts);
        return {
          shots: [{ kind: "map", where: `맵 «${live.maps[mapId]!.name}»`, ref: mapId, image: "data:image/png;base64,AAAA" }],
          failed: [],
        };
      },
    });

    const env = {
      ctx: { project: live, currentMapId: mapId, assistantRun: true },
      request,
      emit: (e: unknown) => events.push(e as never),
      record: () => {},
      checkpoint: async () => {},
      render: async () => "data:image/png;base64,AAAA",
      sideChat: async () => {
        reviewCall += 1;
        if (reviewCall === 1) {
          return JSON.stringify({
            defects: [{ image: 1, where: "연못 북쪽", what: "연못 가장자리 타일이 끊겨 있고 다리가 물 위에 떠 있다.", severity: "blocker" }],
          });
        }
        return JSON.stringify({ defects: [] });
      },
    } as unknown as PiAssistantV2Env;

    turn.hooks.tools(env);
    turn.onEvent({ type: "tool_end", name: "paint_tiles", ok: true } as never);
    // Round 1 afterMain: takes photo → VQA finds blocker → returns repair prompt
    const repairPrompt = await turn.hooks.afterMain!(env, 1);
    expect(typeof repairPrompt).toBe("string");
    expect(repairPrompt).toContain("Map visual QA round 1/3");
    expect(repairPrompt).toContain("연못 가장자리 타일이 끊겨");
    expect(capturedOpts).toHaveLength(1);
    expect(capturedOpts[0]?.scope).toBe("mapsOnly");
    expect(capturedOpts[0]?.changedMapIds?.has(mapId)).toBe(true);

    // Assistant applies visual fix on the map
    live.maps[mapId]!.lowerTiles[1] = (live.maps[mapId]!.lowerTiles[1] ?? 0) + 3;

    // Round 2 afterMain: re-photographs updated map → VQA passes clean → turn finishes
    const second = await turn.hooks.afterMain!(env, 2);
    expect(second).toBeUndefined();
    expect(capturedOpts).toHaveLength(2);
    expect(reviewCall).toBe(2);
    expect(events.some((e) => e.name === "v2.vqa" && e.ok === true)).toBe(true);
  });

  it("fastRegion turn photographs focusRegion + changed map for VQA and passes focusRegion to captureVqaShots", async () => {
    const base = createBlankProject();
    const live = cloneProject(base);
    const mapId = live.startMapId;
    const region = { mapId, x: 2, y: 3, width: 6, height: 5 };
    const task = composePiTask("여기 꽃밭과 벤치 깔아 줘", formatV2RegionNote({ mapId, region: { x: 2, y: 3, width: 6, height: 5 } }, "여기 꽃밭과 벤치 깔아 줘"));
    live.maps[mapId]!.lowerTiles[3] = (live.maps[mapId]!.lowerTiles[3] ?? 0) + 5;

    const capturedOpts: Array<VqaShotPlanOptions | undefined> = [];
    const request = {
      task,
      provider: "local-cli:codex",
      model: "gpt-6.2-sol",
      mapIds: [mapId],
      region,
      project: base,
      currentMapId: mapId,
    } as never;

    const turn = createV2Turn(request, {}, {
      captureVqaShots: async (_env, opts) => {
        capturedOpts.push(opts);
        return {
          shots: [{ kind: "map", where: "맵 수정 영역 확대", ref: mapId, image: "data:image/png;base64,AAAA" }],
          failed: [],
        };
      },
    });

    const env = {
      ctx: { project: live, currentMapId: mapId, assistantRun: true },
      request,
      emit: () => {},
      record: () => {},
      checkpoint: async () => {},
      render: async () => "data:image/png;base64,AAAA",
      sideChat: async () => JSON.stringify({ defects: [] }),
    } as unknown as PiAssistantV2Env;

    turn.hooks.tools(env);
    turn.onEvent({ type: "tool_end", name: "paint_tiles", ok: true } as never);
    const next = await turn.hooks.afterMain!(env, 1);
    expect(next).toBeUndefined();
    expect(capturedOpts).toHaveLength(1);
    expect(capturedOpts[0]?.scope).toBe("mapsOnly");
    expect(capturedOpts[0]?.focusRegion).toEqual(region);
  });

  it("skips screenshot VQA on direct turns that do not visually modify any map (e.g. DB/BGM edits)", async () => {
    const base = createBlankProject();
    const live = cloneProject(base);
    live.maps[live.startMapId]!.bgm = { mode: "custom", resourceId: "bgm_field" } as never;

    let captured = 0;
    const request = {
      task: "브금을 바꿔 줘",
      provider: "local-cli:codex",
      model: "gpt-6.2-sol",
      mapIds: [live.startMapId],
      project: base,
      currentMapId: live.startMapId,
    } as never;

    const turn = createV2Turn(request, {}, {
      captureVqaShots: async () => {
        captured += 1;
        return { shots: [], failed: [] };
      },
    });

    const env = {
      ctx: { project: live, currentMapId: live.startMapId, assistantRun: true },
      request,
      emit: () => {},
      record: () => {},
      checkpoint: async () => {},
      render: async () => "data:image/png;base64,AAAA",
      sideChat: async () => JSON.stringify({ defects: [] }),
    } as unknown as PiAssistantV2Env;

    turn.hooks.tools(env);
    turn.onEvent({ type: "tool_end", name: "paint_tiles", ok: true } as never);
    const next = await turn.hooks.afterMain!(env, 1);
    expect(next).toBeUndefined();
    expect(captured).toBe(0);
  });

  it("whole-game turn declared via declare_turn does not lock vqaDone to true at turn init", async () => {
    const base = createBlankProject();
    const live = cloneProject(base);
    const request = {
      task: "작은 판타지 RPG 게임 하나 만들어 줘",
      provider: "local-cli:codex",
      model: "gpt-6.2-sol",
      mapIds: [],
      project: base,
      currentMapId: base.startMapId,
    } as never;

    const flowEvents: Array<{ type?: string; name?: string; data?: { stage?: string; inputs?: Record<string, unknown> } }> = [];
    const turn = createV2Turn(request, { onEvent: (e) => flowEvents.push(e as never) }, {
      captureVqaShots: async () => ({
        shots: [{ kind: "map", where: "맵 «시작 마을»", ref: live.startMapId, image: "data:image/png;base64,AAAA" }],
        failed: [],
      }),
    });

    const initFlow = flowEvents.find((e) => e.name === "v2.flow.turn.init");
    expect(initFlow?.data?.inputs?.vqaEnabled).toBe(true);

    const env = {
      ctx: { project: live, currentMapId: live.startMapId, assistantRun: true },
      request,
      emit: (e: unknown) => flowEvents.push(e as never),
      record: () => {},
      checkpoint: async () => {},
      render: async () => "data:image/png;base64,AAAA",
      sideChat: async () => JSON.stringify({ defects: [] }),
    } as unknown as PiAssistantV2Env;

    const tools = turn.hooks.tools(env);
    const declare = tools.find((t) => t.name === "declare_turn")!;
    await declare.execute("d1", { scope: "wholeGame" });
    await turn.hooks.afterMain!(env, 1);
    const enterFlow = flowEvents.find((e) => e.name === "v2.flow.after_main.enter");
    expect(enterFlow?.data?.inputs?.vqaDone).toBe(false);
  });

  it("completely excludes interior auto-template copying in interiorBuilder and disables dress_room auto-stuffing", async () => {
    const { interiorBuilder } = await import("@/ai/v2/place/builders/interior");
    const { createBuildRun } = await import("@/ai/v2/shared/buildRun");
    const { createV2Tools } = await import("@/ai/v2/tools/verbs");
    const { V2Session } = await import("@/ai/v2/turn/session");
    const base = createBlankProject();
    const run = createBuildRun({ project: base, currentMapId: base.startMapId, assistantRun: true });
    const rejected = interiorBuilder.build(run, { type: "interior", name: "주점", zones: [{ kind: "tavern", purpose: "주점" }] } as never);
    expect(rejected.ok).toBe(false);
    expect(rejected.summary).toContain("automatic room-template copying is disabled");

    const env = {
      ctx: { project: base, currentMapId: base.startMapId, assistantRun: true },
      request: { task: "여관 실내를 만들어 줘", provider: "local-cli:codex", model: "gpt-6.2-sol", mapIds: [], project: base, currentMapId: base.startMapId } as never,
      emit: () => {},
      record: () => {},
      checkpoint: async () => {},
      sideChat: async () => "{}",
    } as unknown as PiAssistantV2Env;
    const tools = createV2Tools(env, new V2Session());
    const makePlace = tools.find((t) => t.name === "make_place")!;
    // Even after 4 consecutive attempts without spec.layout, make_place must NEVER fall back to auto-templates
    for (let i = 0; i < 4; i++) {
      const res = await makePlace.execute(`mp-${i}`, { spec: { type: "interior", name: "여관", zones: [{ kind: "tavern", purpose: "주점" }] } });
      const body = JSON.parse((res.content.find((c) => c.type === "text") as { text: string }).text) as { ok: boolean; summary: string };
      expect(body.ok).toBe(false);
      expect(body.summary).toContain("spec.layout");
    }
    const dress = tools.find((t) => t.name === "dress_room")!;
    const dressRes = await dress.execute("dr-1", { mapId: base.startMapId, at: { x: 3, y: 3 }, purpose: "주점" });
    const dressBody = JSON.parse((dressRes.content.find((c) => c.type === "text") as { text: string }).text) as { ok: boolean; summary: string };
    expect(dressBody.ok).toBe(false);
    expect(dressBody.summary).toContain("비활성화");
  });

  it("Phase 2: excludes canned puzzle/horror tools from v2 pool, routes themed interiors to direct layout, and skips fallback companions & romance canned copy", async () => {
    const { v2ToolPool } = await import("@/ai/v2/request/toolGroups");
    const { builderFor } = await import("@/ai/v2/place/builders");
    const { draftPeople } = await import("@/ai/v2/story/draftCast");
    const { applyRomanceDefaults } = await import("@/project/romancePreset");

    const pool = new Set(v2ToolPool());
    for (const banned of ["author_map_puzzle", "list_puzzle_presets", "make_gallery_room", "make_horror_loop"]) {
      expect(pool.has(banned), banned).toBe(false);
    }
    for (const style of ["wizarding", "steampunk", "cyberpunk", "kr-modern"] as const) {
      expect(builderFor({ type: "interior", name: "테스트 방", style } as never)?.id, style).toBe("interior");
    }
    for (const style of ["wizarding", "steampunk", "cyberpunk"] as const) {
      expect(builderFor({ type: "house", name: "테스트 집", style, preset: "workshop" } as never)?.id, `${style}:house`).toBe("interior");
    }
    const base = createBlankProject();
    const drafted = draftPeople(base, undefined);
    expect(drafted.companions).toEqual([]);

    const rom = createBlankProject();
    rom.database.actors[0]!.name = "주인공";
    applyRomanceDefaults(rom, { force: true, skipCannedCopy: true });
    expect(rom.database.actors[0]!.name).toBe("주인공");
    expect(rom.system.titleScreen?.logoSubtitle).toBeUndefined();
  });

  it("direct write turn that only calls declare_turn/load_tools gets kicked once and never falsely passes as clean if still no-op", async () => {
    const base = createBlankProject();
    const live = cloneProject(base);
    const mapId = live.startMapId;
    const events: Array<{ type?: string; name?: string; ok?: boolean; summary?: string; data?: Record<string, unknown> }> = [];
    let requiredToolCount = 0;

    const request = {
      task: "깊은 숲 길가에 성인 조난자 NPC 이벤트를 추가해 줘",
      provider: "local-cli:codex",
      model: "gpt-6.2-sol",
      mapIds: [mapId],
      project: base,
      currentMapId: mapId,
    } as never;

    const turn = createV2Turn(request, { onEvent: (e) => events.push(e as never) }, {
      captureVqaShots: async () => ({ shots: [], failed: [] }),
    });

    const env = {
      ctx: { project: live, currentMapId: mapId, assistantRun: true },
      request,
      emit: (e: unknown) => events.push(e as never),
      record: () => {},
      checkpoint: async () => {},
      requireToolNextTurn: () => { requiredToolCount += 1; },
      sideChat: async () => JSON.stringify({ defects: [] }),
    } as unknown as PiAssistantV2Env;

    turn.hooks.tools(env);
    // Simulate a turn where ONLY turn-setup meta tools (plus call_tool wrapper and a failed tool call) ran
    turn.onEvent({ type: "tool_end", name: "declare_turn", ok: true, summary: "declared" } as never);
    turn.onEvent({ type: "tool_end", name: "load_tools", ok: true, summary: "loaded" } as never);
    turn.onEvent({ type: "tool_start", id: "ct-1", name: "call_tool", args: { name: "declare_turn" } } as never);
    turn.onEvent({ type: "tool_end", id: "ct-1", name: "call_tool", ok: true, summary: "wrapped" } as never);
    turn.onEvent({ type: "tool_end", name: "add_people", ok: false, summary: "failed" } as never);

    // Round 1: must kick the model once instead of exiting cleanly
    const kickPrompt = await turn.hooks.afterMain!(env, 1);
    expect(typeof kickPrompt).toBe("string");
    expect(kickPrompt).toContain("No project tool ran");
    expect(requiredToolCount).toBe(1);
    expect(events.some((e) => e.name === "v2.no_tool" && e.ok === false)).toBe(true);

    // Round 2: if the model STILL refuses to call any substantive tool, exit honestly as incomplete (NOT direct_gate_clean_exit)
    const round2 = await turn.hooks.afterMain!(env, 2);
    expect(round2).toBeUndefined();
    expect(events.some((e) => e.name === "v2.flow.after_main.branch" && (e.data as { decision?: string } | undefined)?.decision === "direct_no_action_exit")).toBe(true);
    expect(events.some((e) => e.name === "v2.flow.after_main.branch" && (e.data as { decision?: string } | undefined)?.decision === "direct_gate_clean_exit")).toBe(false);

    turn.finishTurn({ type: "done", project: env.ctx.project, changedKeys: [], stats: { ms: 10, turns: 2, toolCalls: 4, toolErrors: 1 } } as never);
    const todoFinal = events.find((e) => e.name === "v2.todo.final");
    expect(todoFinal?.ok).toBe(false);
    expect((todoFinal?.data as { directNoAction?: boolean } | undefined)?.directNoAction).toBe(true);
    expect(todoFinal?.summary).toContain("실행된 도구·변경 없음");

    // Read-only inspect on a write request gets 1 non-forced confirmation kick, and exits cleanly if it still confirms no edit needed
    const inspectEvents: Array<{ type?: string; name?: string; ok?: boolean; data?: Record<string, unknown> }> = [];
    let inspectForced = 0;
    const inspectTurn = createV2Turn(request, { onEvent: (e) => inspectEvents.push(e as never) }, {
      captureVqaShots: async () => ({ shots: [], failed: [] }),
    });
    const inspectEnv = {
      ctx: { project: cloneProject(base), currentMapId: mapId, assistantRun: true },
      request,
      emit: (e: unknown) => inspectEvents.push(e as never),
      record: () => {},
      checkpoint: async () => {},
      requireToolNextTurn: () => { inspectForced += 1; },
      sideChat: async () => JSON.stringify({ defects: [] }),
    } as unknown as PiAssistantV2Env;
    inspectTurn.hooks.tools(inspectEnv);
    inspectTurn.onEvent({ type: "tool_end", name: "declare_turn", ok: true, summary: "declared" } as never);
    inspectTurn.onEvent({ type: "tool_end", name: "find_events", ok: true, summary: "found 1" } as never);
    const inspectKick = await inspectTurn.hooks.afterMain!(inspectEnv, 1);
    expect(typeof inspectKick).toBe("string");
    expect(inspectKick).toContain("No edit applied yet");
    expect(inspectForced).toBe(0);
    const inspectRound2 = await inspectTurn.hooks.afterMain!(inspectEnv, 2);
    expect(inspectRound2).toBeUndefined();
    expect(inspectEvents.some((e) => e.name === "v2.flow.after_main.branch" && (e.data as { decision?: string } | undefined)?.decision === "direct_gate_clean_exit")).toBe(true);
  });

  it("classifies VQA defects purely from structured fixable/category fields without regex false positives", async () => {
    const { parseVqaReply, vqaClassify } = await import("@/ai/v2/judge/vqa");
    const shots = [{ where: "맵 «2층 복도» (24×12칸)", kind: "map" as const, ref: "map_hall", image: "data:image/png;base64,AAAA" }];
    const parsed = parseVqaReply(JSON.stringify({
      defects: [
        {
          image: 1,
          where: "2층 복도 중앙 및 출입구 옆 여백",
          what: "소품이 맥락 없이 흩어져 통로 동선이 끊기고 공포 분위기와 긴장감을 해침",
          severity: "blocker",
          fixable: true,
          category: "layout",
        },
        {
          image: 1,
          where: "화면 상단",
          what: "에디터 렌더에 런타임 HUD가 없음",
          severity: "polish",
          fixable: false,
          category: "runtime-hud",
        },
      ],
    }), shots);
    expect(parsed.problem).toBeUndefined();
    expect(parsed.defects).toHaveLength(2);
    expect(vqaClassify(parsed.defects[0]!)).toMatchObject({ fixable: true, kind: "fixable" });
    expect(vqaClassify(parsed.defects[1]!)).toMatchObject({ fixable: false, kind: "runtime-hud" });
  });
});
