// 장소 화풍·판은 모델이 고른 style·preset 으로만 고른다 — 이름·요청 낱말로 짐작하지 않는다(2026-11-30, 현석:
// «이제 llm 을 똑똑한 모델들만 쓰게 할거라서, 저런 정규식으로는 안 쓰는 게 … 차라리 llm 이 judge 하게»).
import { describe, expect, it } from "vitest";
import type { PlaceSpec } from "@/ai/v2/shared/types";
import { DEFAULT_PLACE_STYLE, PLACE_STYLE_IDS, placeStyleCard, placeStyleOf, presetOf, unknownPlaceStyle, unknownPreset } from "@/ai/v2/place/placeStyles";
import { builderFor } from "@/ai/v2/place/builders";
import { JOSEON_BUILDER, JOSEON_OUTDOOR_PRESETS, JOSEON_ROOM_PRESETS, joseonPlaceFor } from "@/ai/v2/place/builders/joseon";
import { joseonSeededVillageCanvas } from "@/ai/v2/place/builders/joseonSeededCanvas";
import { worldById, worldCard } from "@/ai/v2/place/world";
import { WIZARDING_BUILDER, WIZARDING_OUTDOOR_PRESETS, WIZARDING_ROOM_PRESETS } from "@/ai/v2/place/builders/wizarding";
import { MODERN_KR_BUILDER } from "@/ai/v2/place/builders/modernCity";
import { JP_CITY_BUILDER } from "@/ai/v2/place/builders/jpCity";
import { MONSTER_TOWN_BUILDER } from "@/ai/v2/place/builders/monsterTown";
import { PLACE_SPEC_SCHEMA } from "@/ai/v2/tools/placeSchema";

const spec = (s: Record<string, unknown>) => s as unknown as PlaceSpec;

describe("place style ids", () => {
  it("takes the style only from an exact id — unknown or missing falls back to fantasy", () => {
    expect(DEFAULT_PLACE_STYLE).toBe("fantasy");
    for (const id of PLACE_STYLE_IDS) expect(placeStyleOf({ style: id })).toBe(id);
    expect(placeStyleOf({ style: " Joseon " })).toBe("joseon");
    expect(placeStyleOf({})).toBe("fantasy");
    expect(placeStyleOf({ style: "조선 사극" })).toBe("fantasy");
    expect(placeStyleOf({ style: "hogwarts" })).toBe("fantasy");
    expect(placeStyleOf({ style: "world:wizarding:castle" })).toBeUndefined();
    expect(placeStyleOf({ style: "pool:foo" })).toBeUndefined();
    expect(unknownPlaceStyle({ style: "hogwarts" })).toBe("hogwarts");
    expect(unknownPlaceStyle({ style: "joseon" })).toBeUndefined();
    expect(unknownPlaceStyle({})).toBeUndefined();
    expect(unknownPlaceStyle({ style: "pool:foo" })).toBeUndefined();
  });

  it("takes a preset only from an exact id of that style's list", () => {
    expect(presetOf("Inn", JOSEON_ROOM_PRESETS)?.id).toBe("inn");
    expect(presetOf("주막", JOSEON_ROOM_PRESETS)).toBeUndefined();
    expect(unknownPreset("주막", JOSEON_ROOM_PRESETS)).toBe("주막");
    expect(unknownPreset("", JOSEON_ROOM_PRESETS)).toBeUndefined();
  });

  it("tells the model the ids in the schema and the card", () => {
    const props = (PLACE_SPEC_SCHEMA as { properties: Record<string, { description?: string }> }).properties;
    for (const id of PLACE_STYLE_IDS) expect(props.style!.description, id).toContain(id);
    expect(props.preset!.description).toMatch(/Never inferred from the name/);
    for (const id of PLACE_STYLE_IDS) expect(placeStyleCard(), id).toContain(id);
  });
});

describe("builder dispatch reads style, never the name", () => {
  const cases: [Record<string, unknown>, string | undefined][] = [
    [{ type: "interior", name: "한양 주막" }, undefined],
    [{ type: "interior", name: "한양 주막", style: "joseon" }, JOSEON_BUILDER.id],
    [{ type: "village", name: "호그스미드" }, undefined],
    [{ type: "village", name: "호그스미드", style: "wizarding" }, WIZARDING_BUILDER.id],
    // 자동 견본 복사 배제(2026-12-02): 테마 실내(type:"interior")도 interiorBuilder 로 보내 spec.layout 직접 설계를 요구한다.
    [{ type: "interior", name: "Great Hall", style: "wizarding" }, "interior"],
    [{ type: "street", name: "서울 골목" }, undefined],
    [{ type: "street", name: "서울 골목", style: "kr-modern" }, MODERN_KR_BUILDER.id],
    [{ type: "street", name: "Shibuya", style: "jp-modern" }, JP_CITY_BUILDER.id],
    [{ type: "village", name: "슬라임 마을" }, undefined],
    [{ type: "village", name: "슬라임 마을", style: "monster" }, MONSTER_TOWN_BUILDER.id],
  ];
  it.each(cases)("%o → %s", (s, id) => {
    const got = builderFor(spec(s))?.id;
    if (id) expect(got).toBe(id);
    // 화풍을 안 적으면 그 화풍 빌더가 받지 않는다(거리·집의 기본은 일본 도시 빌더 — 이름과 상관없다).
    else expect([JOSEON_BUILDER.id, WIZARDING_BUILDER.id, MODERN_KR_BUILDER.id, MONSTER_TOWN_BUILDER.id]).not.toContain(got);
  });
});

describe("joseon preset", () => {
  it("uses the chosen preset and a deterministic default without one", () => {
    expect(joseonPlaceFor(spec({ type: "interior", name: "아무 이름", style: "joseon", preset: "throne" })).id).toBe(JOSEON_ROOM_PRESETS.find((p) => p.id === "throne")!.place.id);
    // 이름이 «주막» 이어도 판이 없으면 민가(기본) — 이름은 읽지 않는다.
    expect(joseonPlaceFor(spec({ type: "interior", name: "주막", style: "joseon" })).id).toBe("joseon-in-house-15x15");
    expect(joseonPlaceFor(spec({ type: "cave", name: "x", style: "joseon" })).id).toBe("joseon-cave-48x48");
    expect(joseonPlaceFor(spec({ type: "village", name: "x", style: "joseon", preset: "gungnae" })).id).toBe(JOSEON_OUTDOOR_PRESETS.find((p) => p.id === "gungnae")!.place.id);
    const a = joseonPlaceFor(spec({ type: "village", name: "궁궐 앞", style: "joseon", hints: { requestKey: "k1" } })).id;
    expect(joseonPlaceFor(spec({ type: "village", name: "궁궐 앞", style: "joseon", hints: { requestKey: "k1" } })).id).toBe(a);
  });

  it("lists room and outdoor presets for wizarding", () => {
    expect(WIZARDING_ROOM_PRESETS.map((p) => p.id)).toContain("great-hall");
    expect(WIZARDING_OUTDOOR_PRESETS.map((p) => p.id)).toEqual(expect.arrayContaining(["courtyard", "hogsmeade", "quidditch"]));
  });

  it("marks joseon_baram as staticOutdoor and varies pool canvas archetypes by seed", () => {
    const joseon = worldById("joseon_baram")!;
    expect(joseon.staticOutdoor).toBe(true);
    expect(worldCard(joseon)).toContain("spec.villageCanvas");
    const archetypes = new Set([0, 1, 2, 3].map((seed) => joseonSeededVillageCanvas(seed).archetype));
    expect(archetypes.size).toBe(4);
  });
});
