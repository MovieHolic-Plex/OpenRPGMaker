// 장르 기본값은 선언만 읽는다 — 요청 글의 「연애」「전투」「용사」 낱말을 읽지 않는다(하네스 걷기 §10 6번, AUDIT 4.6).
import { describe, expect, it } from "vitest";
import { applyModernSetupDefaults, applyStorySetupDefaults, heroQuery } from "@/ai/v2/genreDefaults";
import { parseTurnDeclaration } from "@/ai/v2/request/declaration";
import { createBlankProject } from "@/project/defaults/blankProject";
import type { Project } from "@/project/types";
import { declared, wholeGame } from "./support/declare";

describe("genre defaults read the declaration", () => {
  it("parses genre from the turn field (unknown values are dropped)", () => {
    expect(parseTurnDeclaration({ scope: "wholeGame", genre: "romance" }).turn?.genre).toBe("romance");
    expect(parseTurnDeclaration({ scope: "wholeGame", genre: "space opera" }).turn?.genre).toBeUndefined();
  });
  it("words alone do nothing — no declaration, no fresh start", () => {
    const p = createBlankProject() as Project;
    expect(applyStorySetupDefaults(p, "연애 게임 만들어 줘 — 전투 없이")).toEqual([]);
    expect(p.system.fieldHud).toBeUndefined();
  });
  it("a declared whole game without combat gets the story HUD; declared foes keep the default", () => {
    const story = createBlankProject() as Project;
    expect(applyStorySetupDefaults(story, wholeGame("g1 이야기"))).toContain("체력 HUD 끔");
    const fight = createBlankProject() as Project;
    expect(applyStorySetupDefaults(fight, wholeGame("g2 이야기", { foes: true }))).toEqual([]);
    const topic = createBlankProject() as Project;
    expect(applyStorySetupDefaults(topic, declared("g3 이야기", { scope: "wholeGame", topics: ["battle"] }))).toEqual([]);
  });
  it("romance defaults come from genre romance, not the word", () => {
    const said = createBlankProject() as Project;
    expect(applyModernSetupDefaults(said, wholeGame("연애 게임 g4")).some((l) => l.startsWith("연애 기본값"))).toBe(false);
    const declaredRomance = createBlankProject() as Project;
    expect(applyModernSetupDefaults(declaredRomance, wholeGame("g5", { genre: "romance" })).some((l) => l.startsWith("연애 기본값"))).toBe(true);
  });
  it("parses hero look (unknown values dropped)", () => {
    expect(parseTurnDeclaration({ scope: "wholeGame", hero: { gender: "female", age: "child" } }).turn?.hero).toEqual({ gender: "female", age: "child" });
    expect(parseTurnDeclaration({ scope: "wholeGame", hero: { gender: "robot" } }).turn?.hero).toBeUndefined();
  });
  it("a declared heroine gets a female hero; an undeclared one stays the young man (words are not read)", () => {
    const heroine = createBlankProject() as Project;
    expect(applyStorySetupDefaults(heroine, wholeGame("g8", { hero: { gender: "female" } })).some((l) => l.includes("「젊은 여성」"))).toBe(true);
    const girl = createBlankProject() as Project;
    expect(applyStorySetupDefaults(girl, wholeGame("g9", { hero: { gender: "female", age: "child" } })).some((l) => l.includes("소녀"))).toBe(true);
    const said = createBlankProject() as Project;
    expect(applyStorySetupDefaults(said, wholeGame("소녀가 주인공인 이야기 g10")).some((l) => l.includes("「청년 남성」"))).toBe(true);
    expect(heroQuery({ gender: "male", age: "old" })).toBe("할아버지");
  });
  it("a modern game with a declared heroine gets her instead of the modern default chip", () => {
    const p = createBlankProject() as Project;
    const applied = applyModernSetupDefaults(p, wholeGame("g12", { hero: { gender: "female" } }));
    expect(applied.some((l) => l.includes("「젊은 여성」"))).toBe(true);
    expect(applied).not.toContain("주인공 현대 칩");
  });
  it("a declared hero look wins over genre adventure", () => {
    const p = createBlankProject() as Project;
    expect(applyStorySetupDefaults(p, wholeGame("g11", { genre: "adventure", hero: { gender: "female" } })).some((l) => l.includes("「젊은 여성」"))).toBe(true);
  });
  it("genre adventure keeps the sword hero", () => {
    const p = createBlankProject() as Project;
    expect(applyStorySetupDefaults(p, wholeGame("g6", { genre: "adventure" })).some((l) => l.includes("주인공 차림"))).toBe(false);
  });
});
