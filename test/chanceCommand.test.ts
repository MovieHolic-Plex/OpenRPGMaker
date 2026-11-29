import { describe, expect, it } from "vitest";
import { createInterpreter } from "@/player/interpreter";
import {
  chanceFromWeightedBranchFields,
  chancePercents,
  chanceResultValue,
  formatChanceSummary,
  pickChanceIndex,
} from "@/project/eventCommands/chanceCommand";
import { rewriteLegacyAdvancedDialogueInProject } from "@/project/io/rewriteLegacyDialogue";
import type { Command, Project } from "@/project/types";
import type { PlaySessionLike } from "@/project/sessionRuntimeTypes";
import { cloneRngState, createRngState, mulberry32, normalizeRngState, nextRngFloat } from "@/util/rng";

function slimSession(seed: number): PlaySessionLike {
  return {
    switches: {},
    variables: {},
    selfSwitches: {},
    rng: createRngState(seed),
    currentMapId: "map1",
  } as PlaySessionLike;
}

describe("chance command helpers", () => {
  it("picks only positive-weight rows and matches the weighted-branch cursor algorithm", () => {
    const branches = [{ weight: 1 }, { weight: 0 }, { weight: 3 }];
    expect(pickChanceIndex(branches, 0)).toBe(0);
    expect(pickChanceIndex(branches, 0.24)).toBe(0);
    // selectWeightedIndex uses cursor <= 0, so the 1/4 boundary (random * 4 === 1) stays on the first row.
    expect(pickChanceIndex(branches, 0.25)).toBe(0);
    expect(pickChanceIndex(branches, 0.2500001)).toBe(2);
    expect(pickChanceIndex(branches, 0.999)).toBe(2);
    expect(pickChanceIndex([{ weight: 0 }, { weight: 0 }], 0.5)).toBeUndefined();
    expect(pickChanceIndex([], 0.5)).toBeUndefined();
    expect(chanceResultValue(branches, 0)).toBe(1);
    expect(chanceResultValue(branches, 2)).toBe(2);
    expect(chanceResultValue(branches, 0, 0)).toBe(0);
    expect(chanceResultValue(branches, 2, 0)).toBe(1);
  });

  it("keeps a stable distribution under a deterministic stream", () => {
    const branches = [{ weight: 1 }, { weight: 3 }, { weight: 0 }];
    const rng = mulberry32(20261130);
    const counts = [0, 0, 0];
    const n = 20_000;
    for (let i = 0; i < n; i += 1) {
      const picked = pickChanceIndex(branches, rng());
      if (picked !== undefined) counts[picked] += 1;
    }
    expect(counts[2]).toBe(0);
    expect(counts[0] / n).toBeCloseTo(0.25, 2);
    expect(counts[1] / n).toBeCloseTo(0.75, 2);
  });

  it("is deterministic for the same seed and chance stream", () => {
    const branches = [{ weight: 2 }, { weight: 5 }, { weight: 3 }];
    const pickWith = (seed: number): number[] => {
      const state = createRngState(seed);
      return Array.from({ length: 8 }, () => pickChanceIndex(branches, nextRngFloat(state, "chance")) ?? -1);
    };
    expect(pickWith(77)).toEqual(pickWith(77));
    expect(pickWith(77)).not.toEqual(pickWith(78));
  });

  it("normalizes save payloads: missing chance stream is filled, present stream is kept", () => {
    const original = createRngState(11);
    nextRngFloat(original, "chance");
    nextRngFloat(original, "misc");
    const restored = normalizeRngState(cloneRngState(original));
    expect(restored.streams.chance).toEqual(original.streams.chance);
    expect(restored.streams.misc).toEqual(original.streams.misc);

    const legacy = cloneRngState(original) as unknown as { seed: number; streams: Record<string, unknown> };
    delete legacy.streams.chance;
    const upgraded = normalizeRngState(legacy);
    expect(upgraded.streams.misc).toEqual(original.streams.misc);
    expect(upgraded.streams.chance.seed).toEqual(expect.any(Number));
    expect(upgraded.streams.chance.state).toEqual(upgraded.streams.chance.seed);

    const a = cloneRngState(original);
    const b = normalizeRngState(legacy);
    const first = nextRngFloat(a, "chance");
    const second = nextRngFloat(a, "chance");
    expect(nextRngFloat(b, "chance")).not.toBe(first);
    expect(nextRngFloat(cloneRngState(original), "chance")).toBe(first);
    expect(second).not.toBe(first);
  });

  it("migrates a saved Weighted Branch row to chance, including nested walk", () => {
    const migrated = chanceFromWeightedBranchFields({
      table: "성공=70\n실패=30",
      resultVariableId: "var_roll",
    }, 0);
    expect(migrated).toEqual({
      kind: "chance",
      resultVariableId: "var_roll",
      resultIndexBase: 0,
      branches: [
        { label: "성공", weight: 70, then: [] },
        { label: "실패", weight: 30, then: [] },
      ],
    });

    const project = {
      maps: {
        map1: {
          id: "map1",
          name: "m",
          width: 1,
          height: 1,
          events: [{
            id: "e1",
            x: 0,
            y: 0,
            trigger: { kind: "action" },
            commands: [{
              kind: "fork",
              condition: { kind: "switch", switchId: "sw1", value: true },
              then: [{ kind: "m2Command", commandId: "m2-211-weighted-branch", fields: { table: "A=1\nB=1" } }],
              else: [],
            }],
          }],
        },
      },
      commonEvents: [],
      database: { troops: [] },
    } as unknown as Project;
    expect(rewriteLegacyAdvancedDialogueInProject(project)).toBe(true);
    const inner = (project.maps.map1!.events[0]!.commands[0] as Extract<Command, { kind: "fork" }>).then[0];
    expect(inner).toMatchObject({ kind: "chance", branches: [{ label: "A", weight: 1, then: [] }, { label: "B", weight: 1, then: [] }] });
  });

  it("runs only the picked nested body and stores the positive-row index", () => {
    const session = slimSession(3);
    const commands: Command[] = [{
      kind: "chance",
      resultVariableId: "var_pick",
      branches: [
        { label: "닫힘", weight: 0, then: [{ kind: "setSwitch", switchId: "sw_zero", value: true }] },
        { label: "당첨", weight: 1, then: [{ kind: "setSwitch", switchId: "sw_win", value: true }, { kind: "setVariable", variableId: "var_nested", op: "=", value: 9 }] },
        { label: "꽝", weight: 0, then: [{ kind: "setSwitch", switchId: "sw_lose", value: true }] },
      ],
    }, { kind: "setSwitch", switchId: "sw_after", value: true }];
    const result = createInterpreter(commands, session).start();
    expect(result.kind).toBe("done");
    expect(session.switches.sw_win).toBe(true);
    expect(session.switches.sw_after).toBe(true);
    expect(session.switches.sw_zero).toBeUndefined();
    expect(session.switches.sw_lose).toBeUndefined();
    expect(session.variables.var_pick).toBe(1);
    expect(session.variables.var_nested).toBe(9);
  });

  it("keeps 0-based result numbers for migrated Weighted Branch commands", () => {
    const session = slimSession(3);
    const result = createInterpreter([{
      kind: "chance",
      resultVariableId: "var_pick",
      resultIndexBase: 0,
      branches: [
        { label: "당첨", weight: 1, then: [] },
        { label: "닫힘", weight: 0, then: [] },
      ],
    }], session).start();
    expect(result.kind).toBe("done");
    expect(session.variables.var_pick).toBe(0);
  });

  it("does not change the result variable when every weight is zero", () => {
    const session = slimSession(4);
    session.variables.var_pick = 5;
    const result = createInterpreter([{
      kind: "chance",
      resultVariableId: "var_pick",
      branches: [{ label: "없음", weight: 0, then: [{ kind: "setSwitch", switchId: "sw_no", value: true }] }],
    }], session).start();
    expect(result.kind).toBe("done");
    expect(session.variables.var_pick).toBe(5);
    expect(session.switches.sw_no).toBeUndefined();
  });

  it("summarizes branches with percents", () => {
    expect(chancePercents([{ weight: 1 }, { weight: 1 }])).toEqual([50, 50]);
    expect(formatChanceSummary([
      { label: "물약", weight: 70, then: [] },
      { label: "없음", weight: 30, then: [] },
    ])).toBe("물약 70% · 없음 30%");
  });
});
