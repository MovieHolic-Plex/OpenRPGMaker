// 장소를 어느 맵에 어떤 크기로 짓나 — 빌더 공통 한 규칙(AUDIT §11, place/placeTarget.ts). 낱말이 아니라 명세 칸(target·mapSize)과 프로젝트 상태로 정한다.
// 빈 프로젝트는 작은 자리표시 맵(20×15)으로 열린다: 첫 장소는 그 맵을 키워 짓거나(current), 새 맵에 짓고 빈 시작 맵을 치운다(new).
import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import type { PlaceSpec } from "@/ai/v2/shared/types";
import { askedMapSize, askedPlaceTarget, defaultPlaceTarget, withPlaceTarget } from "@/ai/v2/place/placeTarget";
import { PLACE_SPEC_SCHEMA } from "@/ai/v2/tools/placeSchema";
import { createV2Tools } from "@/ai/v2/tools/verbs";
import { V2Session } from "@/ai/v2/turn/session";

const spec = (s: Record<string, unknown>) => s as unknown as PlaceSpec;

describe("target · mapSize 칸", () => {
  it("안 적은 target 은 상태 규칙 — 지금 맵이 빈 맵이면 current, 아니면 new", () => {
    const p = createBlankProject();
    expect(defaultPlaceTarget(p, p.startMapId)).toBe("current");
    const start = p.maps[p.startMapId]!;
    const built = { ...p, maps: { ...p.maps, [start.id]: { ...start, events: [{ id: "e1", x: 1, y: 1, name: "npc", pages: [] } as never] } } };
    expect(defaultPlaceTarget(built, start.id)).toBe("new");
  });

  it("모델이 적은 값만 읽는다 — 모르는 target 은 버리고, hints.newMap 은 new 다", () => {
    expect(askedPlaceTarget(spec({ target: "new" }))).toBe("new");
    expect(askedPlaceTarget(spec({ target: "current" }))).toBe("current");
    expect(askedPlaceTarget(spec({ target: "here" }))).toBeUndefined();
    expect(askedPlaceTarget(spec({ hints: { newMap: true } }))).toBe("new");
    expect(askedMapSize(spec({ mapSize: { w: 60.4, h: 500 } }))).toEqual({ w: 60, h: 200 });
    expect(askedMapSize(spec({ mapSize: { w: 60 } }))).toBeUndefined();
  });

  it("mapSize 는 크기를 정하는 빌더에 hints.width·height 로 가고, 모델이 hints 에 적은 크기가 먼저다", () => {
    expect(withPlaceTarget(spec({ type: "village", name: "a", mapSize: { w: 60, h: 46 } }), "village").spec.hints).toEqual({ width: 60, height: 46 });
    expect(withPlaceTarget(spec({ type: "village", name: "a", mapSize: { w: 60, h: 46 }, hints: { width: 44 } }), "village").spec.hints).toEqual({ width: 44, height: 46 });
    const inside = withPlaceTarget(spec({ type: "interior", name: "a", mapSize: { w: 30, h: 30 } }), "interior");
    expect(inside.spec.hints).toBeUndefined();
    expect(inside.note).toMatch(/not used by the interior builder/);
    expect(withPlaceTarget(spec({ type: "village", name: "a", mapSize: { w: 30 } }), "village").note).toMatch(/needs both w and h/);
  });

  it("스키마가 두 칸을 알린다", () => {
    const props = (PLACE_SPEC_SCHEMA as { properties: Record<string, { enum?: string[]; description?: string }> }).properties;
    expect(props.target!.enum).toEqual(["current", "new"]);
    expect(props.mapSize!.description).toMatch(/map size in cells/);
  });
});

describe("빈 프로젝트의 첫 장소(make_place 실측)", () => {
  const run = async (s: Record<string, unknown>) => {
    const p = createBlankProject();
    const ctx = { project: p, currentMapId: p.startMapId, assistantRun: true };
    const env = { ctx, request: { task: "첫 장소", provider: "local-cli:claude", mapIds: [], project: p, projectKey: "k1" }, emit() {}, record() {}, sideChat: async () => "{}", render: async () => "", checkpoint: async () => {} };
    const tools = createV2Tools(env as never, new V2Session());
    const make = tools.find((t) => t.name === "make_place")!;
    const res = await make.execute("c1", { spec: s }) as { content: { type: string; text?: string }[] };
    return { project: env.ctx.project, out: JSON.parse(res.content[0]!.text!) as { ok: boolean; mapIds?: string[] } };
  };

  it("target 을 안 적으면 빈 시작 맵을 그 자리에서 mapSize 로 키워 짓는다", async () => {
    const { project, out } = await run({ type: "street", name: "거리", style: "kr-modern", mapSize: { w: 50, h: 36 } });
    expect(out.ok).toBe(true);
    const maps = Object.values(project.maps);
    expect(maps).toHaveLength(1);
    expect(maps[0]!.id).toBe(project.startMapId);
    expect([maps[0]!.width, maps[0]!.height]).toEqual([50, 36]);
  }, 120_000);

  it("target new 면 새 맵에 짓고 빈 시작 맵은 남기지 않는다", async () => {
    const { project, out } = await run({ type: "street", name: "거리", style: "kr-modern", target: "new", mapSize: { w: 48, h: 34 } });
    expect(out.ok).toBe(true);
    const maps = Object.values(project.maps);
    expect(maps).toHaveLength(1);
    expect(maps[0]!.id).not.toBe("map_blank_start");
    expect(project.startMapId).toBe(maps[0]!.id);
    expect([maps[0]!.width, maps[0]!.height]).toEqual([48, 34]);
  }, 120_000);
});
