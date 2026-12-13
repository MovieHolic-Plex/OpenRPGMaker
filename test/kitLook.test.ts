// 게임마다 한 가지 모습(project/kitLook.ts): 같은 종류의 다른 그림(킷 ai.variantOf)을 게임 열쇠로 고른다.
// 고르는 자리는 킷 id 를 푸는 놓기 도구 둘(stamp_object · stamp_tileset_object) — 조수 실행(ctx.lookKey)만, 사람 편집은 고른 킷 그대로.
// 원본·변형 모두 이 시험이 만든 킷이다(번들에 구운 변형이 몇 장이든 이 시험은 같다): 벤치 2×1 사본이 원본, 꽃상자·꽃밭 2×1 의 칸이 변형.
import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { runTool } from "@/editor/tools";
import { isPassable } from "@/project/collision";
import { activeKitLook, kitVariants, lookKit, withKitLook } from "@/project/kitLook";
import type { Project, StructureKitDef } from "@/project/types";

const BASE = "test-bench", VARIANT = "test-bench-variant", VARIANT2 = "test-bench-variant-2", LONE = "test-lone";
const PAIR_A = "test-pair-a", PAIR_B = "test-pair-b";
const SAME = "test-same-a", SAME_B = "test-same-b", SAME_C = "test-same-c", SAME_NAME = "같은 이름 기물";
const GAMES = Array.from({ length: 40 }, (_, n) => JSON.stringify(["project", `game-${n}`]));

// 빈 프로젝트를 한 번만 만들고 시험마다 사본을 쓴다(55개 번들 타일셋·96k 칸 배열을 시험용 800칸·15킷으로 줄여 CI 시간 한도를 지킨다)
const FAST_TOOL_OPTS = { advisory: false, commitLint: false } as const;
let template: { project: Project; mapId: string; tilesetId: string } | undefined;
function projectWithVariants(): { project: Project; mapId: string; tilesetId: string } {
  template ??= buildProjectWithVariants();
  return { ...template, project: structuredClone(template.project) };
}
function buildProjectWithVariants(): { project: Project; mapId: string; tilesetId: string } {
  const project = createBlankProject() as Project;
  const mapId = project.startMapId;
  const tilesetId = project.maps[mapId]!.tilesetId;
  const ts = project.tilesets[tilesetId]!;
  project.tilesets = { [tilesetId]: ts };
  const origKits = ts.structureKits!;
  const kit = (id: string) => origKits.find((k) => k.id === id)!;
  const remapped = new Map<number, number>();
  let nextSlot = 100;
  const remapKit = (src: StructureKitDef): StructureKitDef => {
    const copy = structuredClone(src);
    const mapTile = (t: number): number => {
      if (t < 0) return t;
      let dst = remapped.get(t);
      if (dst === undefined) {
        dst = nextSlot++;
        remapped.set(t, dst);
        ts.passability[dst] = structuredClone(ts.passability[t]!);
        ts.priority[dst] = ts.priority[t]!;
        if (ts.terrainTag) ts.terrainTag[dst] = ts.terrainTag[t] ?? 0;
        if (ts.tileMeta) ts.tileMeta[dst] = structuredClone(ts.tileMeta[t]);
      }
      return dst;
    };
    copy.rows = copy.rows.map((r) => ({
      ...r,
      tiles: r.tiles.map(mapTile),
      ...(r.upperTiles ? { upperTiles: r.upperTiles.map(mapTile) } : {}),
    }));
    return copy;
  };
  const bench = remapKit(kit("bd-prop-bench_wood"));
  const flowerbox = remapKit(kit("bd-prop-flowerbox_long"));
  const flowerbed = remapKit(kit("bd-prop-flowerbed"));
  const well = remapKit(kit("bd-prop-well_roofed"));
  const aiOf = (donor: StructureKitDef, of?: string): NonNullable<StructureKitDef["ai"]> => {
    const ai = structuredClone(donor.ai ?? { description: "", placementRules: "" });
    if (of) ai.variantOf = of; else delete ai.variantOf;
    return ai;
  };
  const plain = (id: string, donor: StructureKitDef): StructureKitDef => ({ ...structuredClone(donor), id, name: `시험 ${id}`, ai: aiOf(donor) });
  const variant = (id: string, donor: StructureKitDef, of: string): StructureKitDef => ({ ...plain(id, donor), ai: aiOf(bench, of) });
  ts.structureKits = [
    structuredClone(kit("bd-house-h101_0")),
    structuredClone(kit("bd-house-h102_0")),
    plain(BASE, bench), variant(VARIANT, flowerbox, BASE), variant(VARIANT2, flowerbed, BASE),
    // 칸 크기가 다른 킷은 변형으로 치지 않는다(갈아 끼우면 발밑이 달라진다)
    variant("test-wrong-size", well, BASE),
    plain(LONE, well),
    // 변형이 한 장씩인 종류 둘 — 서로 따로 갈려야 한다
    plain(PAIR_A, bench), variant(`${PAIR_A}-v`, flowerbox, PAIR_A),
    plain(PAIR_B, bench), variant(`${PAIR_B}-v`, flowerbed, PAIR_B),
    // 표시 이름·설명·태그가 같고 variantOf 가 없는 세 장 — 원본 id 로 찍으면 자리마다 갈린다
    { ...plain(SAME, bench), name: SAME_NAME, ai: { ...aiOf(bench), description: "같은 이름 기물 시험 그림", tags: ["same-name"] } },
    { ...plain(SAME_B, flowerbox), name: SAME_NAME, ai: { ...aiOf(flowerbox), description: "같은 이름 기물 시험 그림", tags: ["same-name"] } },
    { ...plain(SAME_C, flowerbed), name: SAME_NAME, ai: { ...aiOf(flowerbed), description: "같은 이름 기물 시험 그림", tags: ["same-name"] } },
    // 이름은 같고 설명이 다르면(같은 칸 크기) 가족이 아니다
    { ...plain("test-same-other", bench), name: SAME_NAME, ai: { ...aiOf(bench), description: "다른 설명의 같은 이름", tags: ["same-name"] } }];
  let maxMapTile = 799;
  for (const m of Object.values(project.maps)) {
    for (const t of m.lowerTiles) if (t > maxMapTile) maxMapTile = t;
    for (const t of m.upperTiles) if (t > maxMapTile) maxMapTile = t;
  }
  const cap = Math.max(maxMapTile + 1, nextSlot + 16);
  ts.passability = ts.passability.slice(0, cap);
  ts.priority = ts.priority.slice(0, cap);
  if (ts.terrainTag) ts.terrainTag = ts.terrainTag.slice(0, cap);
  if (ts.tileMeta) ts.tileMeta = ts.tileMeta.slice(0, cap);
  ts.autotileGroups = [];
  ts.referenceDocuments = [];
  return { project, mapId, tilesetId };
}
const upperAt = (project: Project, mapId: string, x: number, y: number) => project.maps[mapId]!.upperTiles[y * project.maps[mapId]!.width + x];

describe("킷 변형 고르기", () => {
  it("열쇠가 없으면 그대로, 있으면 같은 게임은 늘 같은 그림 · 게임이 다르면 갈린다", () => {
    const { project, tilesetId } = projectWithVariants();
    const ts = project.tilesets[tilesetId]!;
    const base = ts.structureKits!.find((k) => k.id === BASE)!;
    expect(kitVariants(ts, BASE).map((k) => k.id)).toEqual([VARIANT, VARIANT2]);
    expect(lookKit(ts, base, undefined)).toBe(base);
    expect(lookKit(ts, base)).toBe(base); // 실행 구간 밖
    const picks = GAMES.map((key) => lookKit(ts, base, key).id);
    expect(GAMES.map((key) => lookKit(ts, base, key).id)).toEqual(picks);
    expect(new Set(picks)).toEqual(new Set([BASE, VARIANT, VARIANT2]));
    // 변형 id 를 직접 댄 요청은 바꾸지 않는다
    const explicit = ts.structureKits!.find((k) => k.id === VARIANT)!;
    for (const key of GAMES) expect(lookKit(ts, explicit, key)).toBe(explicit);
    // 변형이 없는 킷은 그대로
    const lone = ts.structureKits!.find((k) => k.id === LONE)!;
    for (const key of GAMES) expect(lookKit(ts, lone, key)).toBe(lone);
  });

  it("종류마다 따로 갈린다 — 변형 수가 같은 두 종류가 게임마다 같은 짝으로 묶이지 않는다", () => {
    const { project, tilesetId } = projectWithVariants();
    const ts = project.tilesets[tilesetId]!;
    const a = ts.structureKits!.find((k) => k.id === PAIR_A)!, b = ts.structureKits!.find((k) => k.id === PAIR_B)!;
    // 둘 다 2장 가운데 하나: 따로 갈리면 짝이 넷 다 나온다(해시의 낮은 비트만 쓰면 둘뿐이다)
    const pairs = new Set(GAMES.map((key) => `${lookKit(ts, a, key).id}+${lookKit(ts, b, key).id}`));
    expect(pairs.size).toBe(4);
  });

  it("함께 바뀌는 가족(ai.lookWith): 변형이 으뜸 원본을 가리키면 두 종류가 모든 게임에서 같은 순번으로 갈린다", () => {
    const { project, tilesetId } = projectWithVariants();
    const ts = project.tilesets[tilesetId]!;
    // PAIR_B 의 변형이 «PAIR_A 와 함께» 라고 밝힌다(이어 붙는 벽면 ↔ 창 난 벽면)
    ts.structureKits!.find((k) => k.id === `${PAIR_B}-v`)!.ai!.lookWith = PAIR_A;
    const a = ts.structureKits!.find((k) => k.id === PAIR_A)!, b = ts.structureKits!.find((k) => k.id === PAIR_B)!;
    const pairs = new Set(GAMES.map((key) => `${lookKit(ts, a, key).id === PAIR_A}+${lookKit(ts, b, key).id === PAIR_B}`));
    expect([...pairs].sort()).toEqual(["false+false", "true+true"]);
  });

  it("실행 구간이 끝나면 열쇠가 꺼진다(중첩 포함)", () => {
    expect(activeKitLook()).toBeUndefined();
    withKitLook("a", () => {
      expect(activeKitLook()).toBe("a");
      withKitLook(undefined, () => expect(activeKitLook()).toBeUndefined());
      expect(activeKitLook()).toBe("a");
    });
    expect(() => withKitLook("b", () => { throw new Error("x"); })).toThrow();
    expect(activeKitLook()).toBeUndefined();
  });

  it("stamp_object: 조수 실행은 그 게임의 변형을 찍고, 통행은 원본과 같다 — 사람 편집·열쇠 없는 실행은 원본", () => {
    const seen = new Set<number>();
    let passable: string | undefined;
    for (const key of GAMES.slice(0, 10)) {
      const { project, mapId, tilesetId } = projectWithVariants();
      const ctx = { project, currentMapId: mapId, assistantRun: true, lookKey: key };
      const expected = lookKit(project.tilesets[tilesetId], project.tilesets[tilesetId]!.structureKits!.find((k) => k.id === BASE)!, key);
      expect(runTool(ctx, "stamp_object", { objectId: `kit:${tilesetId}/${BASE}`, mapId, x: 4, y: 4 }, FAST_TOOL_OPTS).ok).toBe(true);
      expect(upperAt(ctx.project, mapId, 4, 4)).toBe(expected.rows[0]!.upperTiles![0]);
      seen.add(upperAt(ctx.project, mapId, 4, 4)!);
      const map = ctx.project.maps[mapId]!;
      const grid = [3, 4, 5, 6].map((x) => (isPassable(ctx.project, map, x, 4) ? "." : "X")).join("");
      passable ??= grid;
      expect(grid).toBe(passable);
      // 같은 게임이 또 찍으면 같은 그림
      expect(runTool(ctx, "stamp_object", { objectId: `kit:${tilesetId}/${BASE}`, mapId, x: 8, y: 8 }, FAST_TOOL_OPTS).ok).toBe(true);
      expect(upperAt(ctx.project, mapId, 8, 8)).toBe(upperAt(ctx.project, mapId, 4, 4));
      // 실행이 끝나면 열쇠가 남지 않는다
      expect(activeKitLook()).toBeUndefined();
    }
    expect(seen.size).toBeGreaterThan(1);
    for (const ctxExtra of [{ assistantRun: true }, { assistantRun: false, lookKey: GAMES[1]! }, { lookKey: GAMES[2]! }]) {
      const { project, mapId, tilesetId } = projectWithVariants();
      const ctx = { project, currentMapId: mapId, ...ctxExtra };
      const base = project.tilesets[tilesetId]!.structureKits!.find((k) => k.id === BASE)!;
      expect(runTool(ctx, "stamp_object", { objectId: `kit:${tilesetId}/${BASE}`, mapId, x: 4, y: 4 }, FAST_TOOL_OPTS).ok).toBe(true);
      expect(upperAt(ctx.project, mapId, 4, 4)).toBe(base.rows[0]!.upperTiles![0]);
    }
  }, 120_000);

  it("stamp_tileset_object(이름으로 찾은 기물의 놓기 길)도 같은 변형을 찍는다", () => {
    for (const key of GAMES.slice(0, 8)) {
      const { project, mapId, tilesetId } = projectWithVariants();
      const ctx = { project, currentMapId: mapId, assistantRun: true, lookKey: key };
      const expected = lookKit(project.tilesets[tilesetId], project.tilesets[tilesetId]!.structureKits!.find((k) => k.id === BASE)!, key);
      const res = runTool(ctx, "stamp_tileset_object", { mapId, objectId: BASE, base: { x: 5, y: 6 } }, FAST_TOOL_OPTS);
      expect(res.ok).toBe(true);
      expect(upperAt(ctx.project, mapId, 5, 6)).toBe(expected.rows[0]!.upperTiles![0]);
      expect((res.data as { objectId?: string }).objectId).toBe(expected.id);
    }
  }, 120_000);

  it("같은 이름 가족: 원본 id 만 자리마다 갈리고, 같은 열쇠·같은 자리는 같은 그림 · 변형 id 는 그대로", () => {
    const { project, tilesetId } = projectWithVariants();
    const ts = project.tilesets[tilesetId]!;
    const a = ts.structureKits!.find((k) => k.id === SAME)!;
    const b = ts.structureKits!.find((k) => k.id === SAME_B)!;
    const c = ts.structureKits!.find((k) => k.id === SAME_C)!;
    expect(kitVariants(ts, SAME).map((k) => k.id)).toEqual([SAME_B, SAME_C]);
    expect(kitVariants(ts, SAME_B)).toEqual([]);
    expect(kitVariants(ts, SAME_C)).toEqual([]);
    expect(kitVariants(ts, "test-same-other")).toEqual([]);
    const key = GAMES[3]!;
    expect(lookKit(ts, ts.structureKits!.find((k) => k.id === "test-same-other")!, key, "map|4|4").id).toBe("test-same-other");
    expect(lookKit(ts, a, key, "map|4|4").id).toBe(lookKit(ts, a, key, "map|4|4").id);
    expect(lookKit(ts, a, key)).toBe(lookKit(ts, a, key)); // 자리 없으면 킷마다 한 장
    expect(lookKit(ts, a)).toBe(a);
    for (const k of GAMES) {
      expect(lookKit(ts, b, k, "map|4|4")).toBe(b);
      expect(lookKit(ts, c, k, "map|8|8")).toBe(c);
    }
    const sites = Array.from({ length: 24 }, (_, n) => `map|${n * 3}|${n}`);
    const picks = sites.map((site) => lookKit(ts, a, key, site).id);
    expect(sites.map((site) => lookKit(ts, a, key, site).id)).toEqual(picks);
    expect(new Set(picks)).toEqual(new Set([SAME, SAME_B, SAME_C]));
    // 열쇠가 바뀌어도 같은 자리의 결과는 결정적이다
    const other = GAMES[8]!;
    expect(lookKit(ts, a, other, "map|4|4").id).toBe(lookKit(ts, a, other, "map|4|4").id);
  });

  it("stamp_object·stamp_tileset_object: 같은 이름 가족은 한 요청의 자리마다 갈리고, 같은 자리는 반복해도 같다", () => {
    const { project, mapId, tilesetId } = projectWithVariants();
    const ctx = { project, currentMapId: mapId, assistantRun: true, lookKey: GAMES[5]! };
    const ts = project.tilesets[tilesetId]!;
    const base = ts.structureKits!.find((k) => k.id === SAME)!;
    const spots = [{ x: 4, y: 4 }, { x: 8, y: 4 }, { x: 12, y: 4 }, { x: 4, y: 8 }, { x: 8, y: 8 }, { x: 12, y: 8 }];
    const seen = new Set<string>();
    for (const spot of spots) {
      const expected = lookKit(ts, base, ctx.lookKey, `${mapId}|${spot.x}|${spot.y}`);
      expect(runTool(ctx, "stamp_object", { objectId: `kit:${tilesetId}/${SAME}`, mapId, x: spot.x, y: spot.y }, FAST_TOOL_OPTS).ok).toBe(true);
      expect(upperAt(ctx.project, mapId, spot.x, spot.y)).toBe(expected.rows[0]!.upperTiles![0]);
      seen.add(expected.id);
    }
    expect(seen.size).toBeGreaterThan(1);
    // 같은 자리에 다시 찍으면(덮어쓰기) 같은 그림
    const first = lookKit(ts, base, ctx.lookKey, `${mapId}|4|4`);
    expect(runTool(ctx, "stamp_object", { objectId: `kit:${tilesetId}/${SAME}`, mapId, x: 4, y: 4, onOverlap: "replace" }, FAST_TOOL_OPTS).ok).toBe(true);
    expect(upperAt(ctx.project, mapId, 4, 4)).toBe(first.rows[0]!.upperTiles![0]);
    // 변형 id 를 직접 대면 갈아 끼우지 않는다
    expect(runTool(ctx, "stamp_object", { objectId: `kit:${tilesetId}/${SAME_B}`, mapId, x: 16, y: 4 }, FAST_TOOL_OPTS).ok).toBe(true);
    expect(upperAt(ctx.project, mapId, 16, 4)).toBe(ts.structureKits!.find((k) => k.id === SAME_B)!.rows[0]!.upperTiles![0]);
    // stamp_tileset_object 의 site 는 at ?? base 좌표(맨 아래 줄). 높이 1이면 at 과 base 가 같다.
    const named = runTool(ctx, "stamp_tileset_object", { mapId, objectId: SAME, base: { x: 16, y: 10 } }, FAST_TOOL_OPTS);
    expect(named.ok, named.summary).toBe(true);
    const expectedNamed = lookKit(ts, base, ctx.lookKey, `${mapId}|16|10`);
    expect((named.data as { objectId?: string }).objectId).toBe(expectedNamed.id);
    expect(upperAt(ctx.project, mapId, 16, 10)).toBe(expectedNamed.rows[0]!.upperTiles![0]);
  }, 120_000);

  it("집 벌이 덮는 킷은 이름·설명·태그를 맞춰도 같은 이름 가족이 아니다", () => {
    const { project, tilesetId } = projectWithVariants();
    expect(tilesetId).toBe("beodeul_city");
    const ts = project.tilesets[tilesetId]!;
    const a = ts.structureKits!.find((k) => k.id === "bd-house-h101_0")!;
    const b = ts.structureKits!.find((k) => k.id === "bd-house-h102_0")!;
    expect(a).toBeDefined();
    expect(b).toBeDefined();
    // 설명·태그를 같게 맞춰도 집 벌 표가 이미 그림을 맡고 있으면 킷 id 는 그대로다
    b.ai = { ...b.ai!, description: a.ai?.description ?? "", tags: [...(a.ai?.tags ?? [])] };
    expect(a.name).toBe(b.name);
    expect(kitVariants(ts, a.id)).toEqual([]);
    const key = GAMES[3]!;
    expect(lookKit(ts, a, key, "map|4|26")).toBe(a);
    expect(lookKit(ts, b, key, "map|4|26")).toBe(b);
  });

  it("variantScope === 'site' 인 ai.variantOf 산재 소품은 한 맵 안에서도 찍는 좌표(x,y)마다 갈린다", () => {
    const { project, mapId, tilesetId } = projectWithVariants();
    const ts = project.tilesets[tilesetId]!;
    const base = ts.structureKits!.find((k) => k.id === BASE)!;
    base.ai = { ...base.ai!, variantScope: "site" };
    const ctx = { project, currentMapId: mapId, assistantRun: true, lookKey: GAMES[2]! };
    const spots = [{ x: 2, y: 2 }, { x: 6, y: 2 }, { x: 10, y: 2 }, { x: 2, y: 6 }, { x: 6, y: 6 }, { x: 10, y: 6 }, { x: 14, y: 6 }, { x: 14, y: 2 }];
    const picked = new Set<string>();
    for (const spot of spots) {
      const site = `${mapId}|${spot.x}|${spot.y}`;
      const expected = lookKit(ts, base, ctx.lookKey, site);
      expect(runTool(ctx, "stamp_object", { objectId: `kit:${tilesetId}/${BASE}`, mapId, x: spot.x, y: spot.y }, FAST_TOOL_OPTS).ok).toBe(true);
      expect(upperAt(ctx.project, mapId, spot.x, spot.y)).toBe(expected.rows[0]!.upperTiles![0]);
      picked.add(expected.id);
    }
    expect(picked.size).toBeGreaterThan(1);
  }, 120_000);
});
