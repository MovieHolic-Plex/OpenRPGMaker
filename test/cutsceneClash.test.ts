import { describe, expect, it } from "vitest";
import { nextSpriteLook, normalizeSpriteLook, SPRITE_POSES } from "@/project/eventCommands/cinematicStaging";
import { compileCutscene, validateCutscene } from "@/editor/cutscene";
import { createBlankProject } from "@/project/defaults";
import { runTool } from "@/editor/tools/toolRunner";
import { createBuildRun } from "@/ai/v2/shared/buildRun";
import { buildEvent } from "@/ai/v2/story/events";
import { findNpcByName } from "@/ai/v2/story/eventCast";
import type { Command } from "@/project/types";

function m2Of(commands: readonly Command[], commandId: string) {
  return commands.filter(
    (c): c is Extract<Command, { kind: "m2Command" }> => c.kind === "m2Command" && c.commandId === commandId,
  );
}

function totalWaitMs(commands: readonly Command[]): number {
  return commands.reduce((sum, c) => sum + (c.kind === "wait" ? c.ms : 0), 0);
}

describe("NPC 근접 다툼·결투 연출 (clash + SpriteLook 확장)", () => {
  it("SpriteLook 이 액션 포즈와 서브타일 변위·떨림·스쿼시를 정규화한다", () => {
    expect(SPRITE_POSES).toContain("slash");
    expect(SPRITE_POSES).toContain("guard");
    expect(SPRITE_POSES).toContain("hurt");
    expect(SPRITE_POSES).toContain("push");

    const normalized = normalizeSpriteLook({
      pose: "slash",
      offsetX: 99,
      offsetY: -50,
      shiver: true,
      squash: 0.3,
    });
    expect(normalized).toEqual({
      pose: "slash",
      offsetX: 24,
      offsetY: -24,
      shiver: true,
      squash: 0.5,
    });

    const next = nextSpriteLook(undefined, {
      pose: "hurt",
      offsetX: "12",
      offsetY: "-4",
      shiver: "on",
      squash: "0.8",
    });
    expect(next).toEqual({
      pose: "hurt",
      offsetX: 12,
      offsetY: -4,
      shiver: true,
      squash: 0.8,
    });
  });

  it("clash 비트가 pace(slow/normal/fast)에 따라 템포를 조절한다", () => {
    const slow = compileCutscene([{ kind: "clash", a: "ev_a", b: "ev_b", rounds: 2, pace: "slow" }]);
    const normal = compileCutscene([{ kind: "clash", a: "ev_a", b: "ev_b", rounds: 2, pace: "normal" }]);
    const fast = compileCutscene([{ kind: "clash", a: "ev_a", b: "ev_b", rounds: 2, pace: "fast" }]);
    expect(totalWaitMs(slow)).toBeGreaterThan(totalWaitMs(normal));
    expect(totalWaitMs(normal)).toBeGreaterThan(totalWaitMs(fast));
  });

  it("serious + cross + kneelB 는 말풍선 없이 잔상 일섬과 무릎 꿇기로 컴파일한다", () => {
    const cmds = compileCutscene([
      { kind: "clash", a: "ev_a", b: "ev_b", style: "cross", mood: "serious", pace: "slow", finisher: "kneelB" },
    ]);
    const emotes = cmds.filter((c) => c.kind === "showEmote");
    expect(emotes).toHaveLength(0);
    const looks = m2Of(cmds, "m2-225-sprite-look");
    expect(looks.some((c) => c.fields.afterimage === "on" && c.fields.pose === "slash")).toBe(true);
    expect(looks.some((c) => c.fields.eventId === "ev_b" && c.fields.pose === "crouch")).toBe(true);
  });

  it("comic + brawl + fallB 는 말풍선·진동·쓰러짐을 포함한다", () => {
    const cmds = compileCutscene([
      { kind: "clash", a: "ev_a", b: "ev_b", style: "brawl", mood: "comic", rounds: 2, finisher: "fallB" },
    ]);
    const emotes = cmds.filter((c) => c.kind === "showEmote");
    expect(emotes.length).toBeGreaterThanOrEqual(2);
    const looks = m2Of(cmds, "m2-225-sprite-look");
    expect(looks.some((c) => c.fields.shiver === "on")).toBe(true);
    expect(looks.some((c) => c.fields.eventId === "ev_b" && c.fields.pose === "fallen")).toBe(true);
  });

  it("script_cutscene 이 인간 NPC 간 다툼을 오탐 차단하지 않고, 몬스터 차셋 공격만 차단한다", () => {
    const project = createBlankProject();
    const mapId = project.startMapId;
    const map = project.maps[mapId]!;
    map.events.push(
      { id: "ev_guard_a", name: "경비 A", x: 5, y: 5, trigger: { kind: "action" }, commands: [], pages: [{ id: "p1", name: "1", conditions: [], trigger: { kind: "action" }, priority: "sameAsPlayer", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] },
      { id: "ev_guard_b", name: "경비 B", x: 7, y: 5, trigger: { kind: "action" }, commands: [], pages: [{ id: "p1", name: "1", conditions: [], trigger: { kind: "action" }, priority: "sameAsPlayer", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] },
      { id: "ev_torch_bearer", name: "횃불지기", x: 6, y: 6, trigger: { kind: "action" }, commands: [], pages: [{ id: "p1", name: "1", conditions: [], trigger: { kind: "action" }, priority: "sameAsPlayer", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] },
      { id: "ev_orc_1", name: "오크", x: 8, y: 5, trigger: { kind: "action" }, commands: [], pages: [{ id: "p1", name: "1", conditions: [], trigger: { kind: "action" }, priority: "sameAsPlayer", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] },
      { id: "ev_dragon_boss", name: "드래곤", x: 9, y: 5, trigger: { kind: "action" }, commands: [], pages: [{ id: "p1", name: "1", conditions: [], trigger: { kind: "action" }, priority: "sameAsPlayer", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] },
    );

    const humanClash = runTool({ project }, "script_cutscene", {
      mapId,
      trigger: "auto",
      once: true,
      beats: [
        { kind: "clash", a: "ev_guard_a", b: "ev_guard_b", style: "duel", mood: "serious", pace: "slow", finisher: "kneelB" },
      ],
    }, { dryRun: false });
    expect(humanClash.ok).toBe(true);

    // 영어 부분문자열('orc' in 'torch') 오탐 회귀 확인
    const torchBearer = runTool({ project }, "script_cutscene", {
      mapId,
      trigger: "auto",
      once: true,
      beats: [
        { kind: "moveActor", target: "ev_torch_bearer", moves: [{ kind: "move", dir: "left" }] },
        { kind: "animation", target: "player", animationId: "anim_scarloxy_fire" },
      ],
    }, { dryRun: true });
    expect(torchBearer.ok).toBe(true);

    for (const monsterId of ["ev_orc_1", "ev_dragon_boss"]) {
      const monsterFake = runTool({ project }, "script_cutscene", {
        mapId,
        trigger: "auto",
        once: true,
        beats: [
          { kind: "moveActor", target: monsterId, moves: [{ kind: "move", dir: "left" }] },
          { kind: "animation", target: "player", animationId: "anim_scarloxy_fire" },
        ],
      }, { dryRun: true });
      expect(monsterFake.ok, monsterId).toBe(false);
    }
  });

  it("parallel 안에 clash 비트를 넣으면 검증이 명시적으로 거부한다", () => {
    const check = validateCutscene([
      {
        kind: "parallel",
        beats: [
          { kind: "clash", a: "ev_a", b: "ev_b" },
          { kind: "camera", mode: "fixed", x: 5, y: 5, durationMs: 400 },
        ],
      },
    ]);
    expect(check.ok).toBe(false);
    expect(check.errors.some((e) => e.includes("clash") && e.includes("parallel"))).toBe(true);
  });

  it("buildEvent 의 particles 비트가 기존 맵 NPC 를 중복 생성하지 않고 재사용한다", () => {
    const project = createBlankProject();
    const mapId = project.startMapId;
    const map = project.maps[mapId]!;
    map.events.push({
      id: "ev_existing_smith",
      name: "대장장이",
      x: 6,
      y: 6,
      trigger: { kind: "action" },
      commands: [],
      pages: [{ id: "p1", name: "1", conditions: [], trigger: { kind: "action" }, priority: "sameAsPlayer", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }],
    });
    const run = createBuildRun({ project, currentMapId: mapId, assistantRun: true } as never);
    const res = buildEvent(run, {
      kind: "cutscene",
      mapId,
      beats: [{ do: "particles", who: "대장장이", preset: "sparkle", ms: 600 }],
    });
    expect(res.ok).toBe(true);
    const smiths = project.maps[mapId]!.events.filter((e) => e.name === "대장장이");
    expect(smiths).toHaveLength(1);
    expect(smiths[0]!.id).toBe("ev_existing_smith");
  });

  it("findNpcByName 이 event.name 이 비어 있고 page.name 에만 이름이 있는 기존 NPC 를 재사용한다", () => {
    const project = createBlankProject();
    const mapId = project.startMapId;
    const map = project.maps[mapId]!;
    map.events.push({
      id: "ev_unnamed_guide",
      name: "",
      x: 5,
      y: 5,
      trigger: { kind: "action" },
      commands: [],
      pages: [{ id: "p1", name: "금발 소년", conditions: [], trigger: { kind: "action" }, priority: "sameAsPlayer", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }],
    });
    expect(findNpcByName(map, "금발 소년")?.id).toBe("ev_unnamed_guide");
  });

  it("extraPairs 다인 동시 난투는 한 틱(첫 wait 전)에 4명 모두의 Sprite Look 을 동시에 발행하고 끝에서 원복한다", () => {
    const cmds = compileCutscene([
      {
        kind: "clash",
        a: "ev_a",
        b: "ev_b",
        extraPairs: [{ a: "ev_c", b: "ev_d", dir: "left" }],
        style: "brawl",
        mood: "comic",
        rounds: 2,
        finisher: "fallB",
      },
    ]);
    const firstWaitIdx = cmds.findIndex((c) => c.kind === "wait");
    expect(firstWaitIdx).toBeGreaterThan(0);
    const firstTickTargets = new Set(
      m2Of(cmds.slice(0, firstWaitIdx), "m2-225-sprite-look").map((c) => String(c.fields.eventId)),
    );
    expect(firstTickTargets).toEqual(new Set(["ev_a", "ev_b", "ev_c", "ev_d"]));

    // 존재하지 않는 extraPairs 이벤트 id 는 검증에서 거부
    const invalid = validateCutscene(
      [{ kind: "clash", a: "ev_a", b: "ev_b", extraPairs: [{ a: "ev_c", b: "ev_missing" }] }],
      { eventIds: new Set(["ev_a", "ev_b", "ev_c"]) },
    );
    expect(invalid.ok).toBe(false);
    expect(invalid.errors.some((e) => e.includes("ev_missing"))).toBe(true);
  });

  it("buildEvent 의 clash 가 멀리 떨어진 NPC 를 자동으로 접근시키고 fighters 4명을 동시 난투로 컴파일한다", () => {
    const project = createBlankProject();
    const mapId = project.startMapId;
    const map = project.maps[mapId]!;
    const mkNpc = (id: string, pageName: string, x: number, y: number) => ({
      id,
      name: "",
      x,
      y,
      trigger: { kind: "action" as const },
      commands: [],
      pages: [{ id: `${id}_p0`, name: pageName, conditions: [], trigger: { kind: "action" as const }, priority: "sameAsPlayer" as const, graphic: {}, movement: { type: "fixed" as const, speed: 3, frequency: 3 }, commands: [] }],
    });
    map.events.push(
      mkNpc("ev_f1", "철수", 4, 5),
      mkNpc("ev_f2", "영희", 9, 5),
      mkNpc("ev_f3", "민수", 4, 9),
      mkNpc("ev_f4", "지영", 9, 9),
    );
    const run = createBuildRun({ project, currentMapId: mapId, assistantRun: true } as never);
    const res = buildEvent(run, {
      kind: "cutscene",
      mapId,
      beats: [{ do: "clash", fighters: ["철수", "영희", "민수", "지영"], style: "brawl", pace: "fast", mood: "comic", finisher: "fallB" }],
    });
    expect(res.ok, res.summary).toBe(true);
    const updatedMap = run.ctx.project.maps[mapId]!;
    // page.name 매칭으로 기존 4명을 그대로 재사용 — 분신 NPC 0개 생성
    expect(updatedMap.events.filter((e) => e.id.startsWith("ev_v2cut_a_"))).toHaveLength(0);
    const host = updatedMap.events.find((e) => e.id === "ev_v2cut_start")!;
    const cmds = host.pages[0]!.commands;
    // 멀리 떨어져 있었으므로 첫 clash Sprite Look 이전에 실제 approach 이동이 자동 삽입되어야 함
    const firstLookIdx = cmds.findIndex((c) => c.kind === "m2Command" && c.commandId === "m2-225-sprite-look");
    expect(firstLookIdx).toBeGreaterThan(0);
    const approachActors = cmds
      .slice(0, firstLookIdx)
      .filter((c): c is Extract<Command, { kind: "moveEvent" }> => c.kind === "moveEvent" && c.route.moves.some((m) => m.kind === "approach"))
      .map((c) => c.eventId);
    expect(approachActors).toEqual(expect.arrayContaining(["ev_f1", "ev_f3"]));
    const lookedIds = new Set(m2Of(cmds, "m2-225-sprite-look").map((c) => String(c.fields.eventId)));
    expect(lookedIds).toEqual(new Set(["ev_f1", "ev_f2", "ev_f3", "ev_f4"]));
  });

  it("extraPairs 비배열·상한(3쌍) 초과를 검증에서 거부하고, 3인 겹침 난투의 push/hurt 역할을 정렬한다", () => {
    const nonArray = validateCutscene(
      [{ kind: "clash", a: "ev_a", b: "ev_b", extraPairs: {} as unknown as [] }],
      { eventIds: new Set(["ev_a", "ev_b"]) },
    );
    expect(nonArray.ok).toBe(false);

    const overLimit = validateCutscene(
      [{
        kind: "clash",
        a: "ev_a",
        b: "ev_b",
        extraPairs: [
          { a: "ev_c", b: "ev_d" },
          { a: "ev_e", b: "ev_f" },
          { a: "ev_g", b: "ev_h" },
          { a: "ev_i", b: "ev_j" },
        ],
      }],
    );
    expect(overLimit.ok).toBe(false);

    // 3인 난투 (ev_a, ev_b) + (ev_c, ev_b): 1라운드에 ev_a·ev_c 둘 다 push, ev_b 만 hurt(충돌 역할 없음)
    const cmds = compileCutscene([
      { kind: "clash", a: "ev_a", b: "ev_b", extraPairs: [{ a: "ev_c", b: "ev_b" }], style: "brawl", rounds: 1 },
    ]);
    const firstWait = cmds.findIndex((c) => c.kind === "wait");
    const round0Looks = m2Of(cmds.slice(0, firstWait), "m2-225-sprite-look");
    const poseById = Object.fromEntries(round0Looks.map((c) => [String(c.fields.eventId), String(c.fields.pose)]));
    expect(poseById).toEqual({ ev_a: "push", ev_b: "hurt", ev_c: "push" });
  });

  it("buildEvent clash 가 대소문자만 다른 중복 이름(Mira/mira)을 중복 생성하지 않는다", () => {
    const project = createBlankProject();
    const mapId = project.startMapId;
    const map = project.maps[mapId]!;
    map.events.push(
      { id: "ev_mira", name: "Mira", x: 5, y: 5, trigger: { kind: "action" }, commands: [], pages: [{ id: "p1", name: "1", conditions: [], trigger: { kind: "action" }, priority: "sameAsPlayer", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] },
      { id: "ev_kai", name: "Kai", x: 6, y: 5, trigger: { kind: "action" }, commands: [], pages: [{ id: "p1", name: "1", conditions: [], trigger: { kind: "action" }, priority: "sameAsPlayer", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] },
    );
    const run = createBuildRun({ project, currentMapId: mapId, assistantRun: true } as never);
    const res = buildEvent(run, {
      kind: "cutscene",
      mapId,
      beats: [{ do: "clash", fighters: ["Mira", "mira", "Kai"], style: "brawl" }],
    });
    expect(res.ok, res.summary).toBe(true);
    const updatedMap = run.ctx.project.maps[mapId]!;
    expect(updatedMap.events.filter((e) => e.id.startsWith("ev_v2cut_a_"))).toHaveLength(0);
    const host = updatedMap.events.find((e) => e.id === "ev_v2cut_start")!;
    const lookedIds = new Set(m2Of(host.pages[0]!.commands, "m2-225-sprite-look").map((c) => String(c.fields.eventId)));
    expect(lookedIds).toEqual(new Set(["ev_mira", "ev_kai"]));
  });
});
