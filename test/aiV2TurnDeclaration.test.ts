// 이 턴의 선언(declare_turn) — 요청 의도는 선언과 프로젝트 상태만 읽는다. 낱말로 가르는 길은 없다(하네스 걷기 §10 1번, openwiki/assistant-v2.md 「요청 의도」).
import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import type { Project } from "@/project/types";
import { classifyRequest, readRequest } from "@/ai/v2/request/intent";
import { DEFAULT_TURN, TURN_WORLDS, clearTurnDeclaration, declareTurn, declaredTurn, parseTurnDeclaration } from "@/ai/v2/request/declaration";
import { WORLDS } from "@/ai/v2/place/world";
import { gameVariation, worldForRequest } from "@/ai/v2/request/world";
import { audioOnly, buildsWholeGame, isWriteRequest, leanPromptFor } from "@/ai/v2/request/readers";
import { MUSIC_TIER } from "@/ai/v2/request/toolGroups";
import { turnDeclareTool } from "@/ai/v2/turn/declare";
import { TodoStore } from "@/ai/v2/loop/todoStore";
import type { PiAssistantV2Env } from "@/ai/v2/shared/env";

const blank = (): Project => createBlankProject() as Project;
const built = (): Project => {
  const p = blank();
  p.maps[p.startMapId]!.events = [{ id: "ev_1", name: "촌장", x: 3, y: 3, pages: [] } as never];
  return p;
};
let n = 0;
const ask = (text: string): string => `${text} #${(n += 1)}`;
const textOf = (r: { content: readonly { type: string; text?: string }[] }): string => r.content.map((c) => c.text ?? "").join("\n");

describe("aiV2TurnDeclaration", () => {
  it("undeclared is the fixed edit default — the words are not read", () => {
    for (const words of ["게임 하나 만들어 줘", "배경 음악만 바꿔 줘", "계속", "마을을 하나 지어 줘"]) {
      const task = ask(words);
      const text = readRequest(task);
      expect(text).toMatchObject({ scope: "edit", declared: false, write: true, continuation: false, placeBuild: false, makeGame: false });
      expect(text.audio.only).toBe(false);
      expect(text.why).toMatch(/not declared/u);
      expect(classifyRequest(task, built())).toMatchObject({ scope: "edit", wholeGame: false, editOnly: true });
    }
    expect(DEFAULT_TURN).toEqual({ scope: "edit" });
  });

  it("a declaration decides scope, whole game, audio and tools", () => {
    const game = ask("anything");
    declareTurn(game, { scope: "wholeGame" });
    expect(classifyRequest(game, built())).toMatchObject({ scope: "wholeGame", wholeGame: true, editOnly: false, declared: true });
    expect(buildsWholeGame(built(), game)).toBe(true);

    const music = ask("anything");
    declareTurn(music, { scope: "audio", audio: "music" });
    expect(audioOnly(music)).toBe(true);
    expect(readRequest(music).audio).toMatchObject({ music: true, sound: false, musicOnly: true, only: true });
    expect(readRequest(music).tools.extra).toEqual(expect.arrayContaining([...MUSIC_TIER.tools]));

    const question = ask("anything");
    declareTurn(question, { scope: "question" });
    expect(isWriteRequest({ task: question })).toBe(false);

    const boss = ask("anything");
    declareTurn(boss, { scope: "edit", boss: true, topics: ["ending"], kits: ["horror"] });
    expect(readRequest(boss)).toMatchObject({ ending: true, horror: true });
    expect(readRequest(boss).combat).toMatchObject({ boss: true, mentioned: true });
    expect(readRequest(boss).topics).toEqual(expect.arrayContaining(["ending", "battle", "boss"]));
  });

  it("a fresh project builds a first place by state, not by words (§11)", () => {
    const task = ask("장난감 가게");
    expect(classifyRequest(task, blank())).toMatchObject({ scope: "edit", fresh: true, editOnly: false });
    expect(leanPromptFor(blank(), task)).toBe(false);
    // 선언하면 선언을 따른다 — 빈 시작 맵에 세이브 포인트 하나는 고치기다.
    const save = ask("anything");
    declareTurn(save, { scope: "edit", topics: ["save"] });
    expect(classifyRequest(save, blank()).editOnly).toBe(true);
    declareTurn(save, { scope: "place" });
    expect(classifyRequest(save, blank()).editOnly).toBe(false);
  });

  it("continue inherits a whole game only from a blueprint (data)", () => {
    const task = ask("anything");
    declareTurn(task, { scope: "continue" });
    expect(classifyRequest(task, built()).wholeGame).toBe(false);
    const withPlan = { ...built(), gameBlueprint: { request: "", steps: [] } } as unknown as Project;
    expect(classifyRequest(task, withPlan).wholeGame).toBe(true);
  });

  it("parses only known fields; a bad scope falls to the default with a warning", () => {
    expect(parseTurnDeclaration({ scope: "nope" }).turn).toBeUndefined();
    expect(parseTurnDeclaration({ scope: "nope" }).warning).toMatch(/scope/u);
    expect(parseTurnDeclaration({ scope: "place", oneRoom: true, topics: ["ending", "bogus"], kits: ["horror", "x"], audio: "loud" }).turn)
      .toEqual({ scope: "place", oneRoom: true, topics: ["ending"], kits: ["horror"] });
    const task = ask("anything");
    declareTurn(task, { scope: "place" });
    expect(declaredTurn(task)).toEqual({ scope: "place" });
    clearTurnDeclaration(task);
    expect(declaredTurn(task)).toBeUndefined();
  });

  it("declare_turn records the declaration, returns the new cards and restores the prior list on continue", async () => {
    const task = ask("anything");
    const project = blank();
    const events: { name: string }[] = [];
    const env = { request: { task, project }, ctx: { project, currentMapId: project.startMapId }, emit: (e: { name: string }) => events.push(e) } as unknown as PiAssistantV2Env;
    const store = new TodoStore();
    let restored = 0;
    const tool = turnDeclareTool({ store, state: { declared: false, allTools: undefined, exposure: undefined } as never, restorePrior: () => { restored += 1; return false; } }, env, () => undefined);
    const bad = textOf(await tool.execute("c0", { scope: "huh" } as never));
    expect(bad).toMatch(/scope must be one of/u);
    expect(declaredTurn(task)).toBeUndefined();
    const out = textOf(await tool.execute("c1", { scope: "wholeGame" } as never));
    expect(declaredTurn(task)).toEqual({ scope: "wholeGame" });
    expect(out).toMatch(/\[Turn declared\] scope wholeGame/u);
    expect(out).toMatch(/todo loop/u);
    expect(out).toMatch(/\[Knowledge cards for this declaration\]/u);
    expect(events.some((e) => e.name === "v2.request.declared")).toBe(true);
    await tool.execute("c2", { scope: "continue" } as never);
    expect(restored).toBe(1);
  });

  it("declare_turn.world lets the LLM choose the world chipset or opt out with none (no hash override)", () => {
    for (const w of WORLDS) expect((TURN_WORLDS as readonly string[]).includes(w.id)).toBe(true);
    expect(parseTurnDeclaration({ scope: "wholeGame", world: "steampunk_city" }).turn).toEqual({ scope: "wholeGame", world: "steampunk_city" });
    expect(parseTurnDeclaration({ scope: "wholeGame", world: "none" }).turn).toEqual({ scope: "wholeGame", world: "none" });
    expect(parseTurnDeclaration({ scope: "wholeGame", world: "bogus" }).turn).toEqual({ scope: "wholeGame" });

    const project = blank();
    const tSteampunk = ask("멈춰 버린 시계탑의 하루\n모험 JRPG");
    declareTurn(tSteampunk, { scope: "wholeGame", genre: "adventure", world: "steampunk_city" });
    expect(worldForRequest(project, '["project","p1"]', tSteampunk)?.id).toBe("steampunk_city");

    const tNone = ask("멈춰 버린 시계탑의 하루\n모험 JRPG");
    declareTurn(tNone, { scope: "wholeGame", genre: "adventure", world: "none" });
    expect(worldForRequest(project, '["project","p1"]', tNone)).toBeUndefined();
    expect(gameVariation(project, '["project","p1"]', tNone).world).toBeUndefined();
    clearTurnDeclaration(tSteampunk);
    clearTurnDeclaration(tNone);
  });
});
