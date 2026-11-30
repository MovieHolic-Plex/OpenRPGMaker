// 마을·던전 빌더는 장소 이름·구역 낱말을 읽지 않는다 — 테마는 spec.theme id, 특징은 spec.features id 로만 정한다(AUDIT §7 · §10-9).
import { describe, expect, it } from "vitest";
import type { PlaceSpec } from "@/ai/v2/shared/types";
import { dungeonArgs } from "@/ai/v2/place/builders/dungeon";
import { VILLAGE_CARD, VILLAGE_FEATURES, VILLAGE_THEMES, villageArgs, villageFeatures } from "@/ai/v2/place/builders/village";

const spec = (s: Record<string, unknown>) => ({ type: "village", name: "마을", ...s }) as unknown as PlaceSpec;

describe("village spec fields", () => {
  it("이름의 낱말로 테마·특징을 고르지 않는다", () => {
    const { args } = villageArgs(spec({ name: "눈 덮인 항구 성벽 어촌 광장 마을", zones: [{ kind: "사막 오아시스" }] }));
    expect(args.theme).toBeUndefined();
    expect(args.form).toBeUndefined();
    expect(args.walls).toBeUndefined();
    expect(args.fishing).toBeUndefined();
    expect(args.harbour).toBeUndefined();
  });

  it("spec.theme 은 id 그대로 — 모르는 값은 알린다", () => {
    for (const theme of VILLAGE_THEMES) expect(villageArgs(spec({ theme })).args.theme).toBe(theme);
    expect(villageArgs(spec({ theme: " Snow " })).args.theme).toBe("snow");
    expect(villageArgs(spec({ hints: { theme: "desert" } })).args.theme).toBe("desert");
    const odd = villageArgs(spec({ theme: "설원" }));
    expect(odd.args.theme).toBeUndefined();
    expect(odd.warnings.join(" ")).toMatch(/not a village theme/);
  });

  it("spec.features 의 id 가 빌더 인자가 된다", () => {
    const { args } = villageArgs(spec({ theme: "coast", features: ["plaza", "harbor", "dense", "conifer"] }));
    expect(args).toMatchObject({ theme: "coast", form: "plaza", harbour: true, woods: "dense", forestType: "conifer" });
    expect(villageArgs(spec({ features: ["walls", "fishing"] })).args).toMatchObject({ walls: true, fishing: true });
    expect(villageArgs(spec({ theme: "swamp", features: ["walls"] })).missing.join(" ")).toMatch(/성벽/);
    const unknown = villageArgs(spec({ features: ["우물", "plaza"] }));
    expect(unknown.args.form).toBe("plaza");
    expect(unknown.warnings.join(" ")).toMatch(/«우물» is not a village feature/);
    expect([...villageFeatures(spec({ features: ["Fields", "barn"] })).features]).toEqual(["fields", "barn"]);
  });

  it("모델이 적은 땅 모양 힌트를 이름 낱말이 없다고 버리지 않는다", () => {
    const { args, warnings } = villageArgs(spec({ hints: { landform: "terraces", tiers: 2 } }));
    expect(args).toMatchObject({ landform: "terraces", tiers: 2 });
    expect(warnings.join(" ")).not.toMatch(/땅 모양 낱말이 없어/);
  });

  it("카드가 테마·특징 id 를 알린다", () => {
    for (const id of VILLAGE_FEATURES) expect(VILLAGE_CARD, id).toContain(id);
    for (const id of VILLAGE_THEMES) expect(VILLAGE_CARD, id).toContain(id);
  });
});

describe("dungeon spec fields", () => {
  const d = (s: Record<string, unknown>) => dungeonArgs({ type: "dungeon", name: "던전", ...s } as unknown as PlaceSpec).args;
  it("층 방향은 이름이 아니라 종류와 hints.direction 으로", () => {
    expect(d({ name: "지하 묘지 꼭대기 탑", theme: "catacomb", floors: 3 }).direction).toBe("down");
    expect(d({ theme: "tower", floors: 3 }).direction).toBe("up");
    expect(d({ theme: "catacomb", floors: 3, hints: { direction: "up" } }).direction).toBe("up");
  });
  it("적 없는 던전은 features empty 로 — 이름의 «빈 던전» 은 읽지 않는다", () => {
    expect(d({ name: "빈 던전", theme: "cave" }).populate).toBe(true);
    expect(d({ theme: "cave", features: ["empty"] }).populate).toBe(false);
  });
});
