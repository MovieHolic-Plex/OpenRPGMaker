import { describe, expect, it } from "vitest";
import { nextSpriteLook, normalizeSpriteLook, SPRITE_POSES } from "@/project/eventCommands/cinematicStaging";
import { compileCutscene, validateCutscene } from "@/editor/cutscene";
import { createBlankProject } from "@/project/defaults";
import { runTool } from "@/editor/tools/toolRunner";
import { createBuildRun } from "@/ai/v2/shared/buildRun";
import { buildEvent } from "@/ai/v2/story/events";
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
});
