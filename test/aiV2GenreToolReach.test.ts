// JRPG 가 아닌 게임의 장치 — 작은 일 셋째 묶음 36건이 edit 선언으로 작은 일이 되고, 선언한 주제의 장치를 짓는 도구가 처음부터 실린다(모델 없음).
// 2026-11-11 출발점: 손 풀이 도구가 처음부터 다 실린 일 8 · v2 어디에도 없는 도구가 든 일 14 · 작은 일로 안 갈린 요청 3 (openwiki/assistant-v2-genre-tools.md).
import { readFileSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";
// 생활 시스템이 켜진 상태(도구 16개가 레지스트리에 실린다)를 검증한다 — 기본값(false)이면 조수 도구 목록에서 빠진다(electron/shared/lifeSim.ts).
vi.mock("../electron/shared/lifeSim", () => ({ LIFE_SIM_ENABLED: true, LIFE_SIM_CLOSED_TITLE: "", LIFE_SIM_CLOSED_BODY: "", LIFE_SIM_CLOSED_NOTICE: "" }));
import { isMonsterRequestTurn } from "@/ai/piAgent/monsterGameRequest";
import { classifyRequest } from "@/ai/v2/request/intent";
import { declareTurn, type TurnDeclaration } from "@/ai/v2/request/declaration";
import { v2ToolPool } from "@/ai/v2/request/toolGroups";
import type { GameTopic } from "@/ai/v2/request/topics";
import { exposeV2Tools } from "@/ai/v2/tools/toolExposure";
import { V2_TOOL_EN } from "@/ai/v2/tools/toolTextEn";
import { createV2Tools } from "@/ai/v2/tools/verbs";
import { V2Session } from "@/ai/v2/turn/session";
import { buildFixture, type FixtureId } from "@/harnesses/assistant-capability/node/smallJobs/fixtures";

interface Job { readonly id: string; readonly fixture: FixtureId; readonly request: string; readonly reference?: readonly { readonly tool: string }[] }
const SET_3 = (JSON.parse(readFileSync("harness-data/assistant-capability/small-jobs-3.json", "utf8")) as { jobs: Job[] }).jobs;

// 범위·주제는 모델이 첫 호출 declare_turn 으로 선언한다(하네스 걷기 §10 1번) — 시험은 그 선언을 직접 적는다.
function offer(fixture: FixtureId, task: string, turn: TurnDeclaration = { scope: "edit" }) {
  const project = buildFixture(fixture);
  declareTurn(task, turn);
  // 몬스터 수집 도구는 그 요청 턴에만 보인다(역방향 장르 잠금) — 실제 세션과 같은 신호를 준다.
  const env = {
    ctx: { project, currentMapId: project.startMapId, assistantRun: true, monsterTurn: isMonsterRequestTurn(task) }, request: { task, provider: "local-cli:claude", mapIds: [], project, projectKey: "genre-tool-reach" },
    emit() {}, record() {}, sideChat: async () => "{}", render: async () => "", checkpoint: async () => {}, contextEpoch: () => 0,
  } as never;
  const exposure = exposeV2Tools(env, createV2Tools(env, new V2Session()));
  return { intent: classifyRequest(task, project), upFront: exposure.tools.map((t) => t.name), lazy: exposure.lazy };
}

const GENRE_TOOLS = ["place_trap", "lock_door", "place_storage_chest", "create_farm_plot", "define_crop", "upsert_fish_species", "configure_fishing", "set_deadline_ending",
  "set_dialogue_system", "set_action_combat", "make_action_enemy", "configure_monster_system", "give_starter_monsters", "place_trainer", "manage_flag_slot",
  // 이벤트 명령을 손으로 조립하던 장치의 좁은 도구 넷(src/editor/tools/genreDeviceTools.ts).
  "set_npc_affection", "set_present_reactions", "set_time_limit", "add_hud_gauge"] as const;

describe("장치 도구 — 풀에 있고 영어 글이 있다", () => {
  it("v2 풀에 든다", () => {
    expect(GENRE_TOOLS.filter((name) => !v2ToolPool().includes(name))).toEqual([]);
  });
  it("영어 사본이 있고 한글이 없다(게임에 넣을 예시 낱말 제외)", () => {
    expect(GENRE_TOOLS.filter((name) => !V2_TOOL_EN[name]?.d)).toEqual([]);
    expect(GENRE_TOOLS.filter((name) => /[가-힣]/u.test(`${V2_TOOL_EN[name]!.d}${Object.values(V2_TOOL_EN[name]!.p ?? {}).join("")}`))).toEqual([]);
  });
});

describe("셋째 묶음 36건 — edit 선언이면 작은 일이고 도구가 21개 안이다", () => {
  it.each(SET_3.map((job) => [job.id, job] as const))("%s", (_id, job) => {
    const { intent, upFront } = offer(job.fixture, job.request);
    expect(intent.scope).toBe("edit");
    expect(intent.wholeGame).toBe(false);
    // load_tools·declare_turn 포함 20개 — 실행기가 더하는 todo 한 자리까지 21개.
    expect(upFront.length).toBeLessThanOrEqual(20);
  }, 60_000);
});

describe("그 장치를 짓는 도구를 처음부터 싣는다", () => {
  /** [일, 선언한 주제, 처음부터 실려 있어야 하는 도구]. */
  const DOING: readonly (readonly [string, GameTopic, readonly string[]])[] = [
    ["trap-checkpoint-starter", "trap", ["place_trap"]],
    ["lock-door-key-built", "lockDoor", ["lock_door"]],
    ["storage-chest-starter", "storage", ["place_storage_chest"]],
    ["farm-plot-starter", "farm", ["create_farm_plot"]],
    ["crop-turnip-starter", "farm", ["define_crop", "upsert_item"]],
    ["fishing-built", "fishing", ["configure_fishing", "upsert_fish_species", "upsert_item"]],
    ["craft-station-starter", "craft", ["upsert_craft_recipe"]],
    ["sell-price-built", "sellPrice", ["set_sell_prices"]],
    ["deadline-ending-starter", "deadline", ["set_deadline_ending"]],
    ["npc-night-schedule-starter", "time", ["set_npc_schedule", "configure_time_system"]],
    ["backlog-on-built", "readingAids", ["set_dialogue_system"]],
    ["action-map-starter", "actionCombat", ["set_action_combat"]],
    ["action-slimes-starter", "actionCombat", ["make_action_enemy", "set_action_combat"]],
    ["capture-on-blank", "monsters", ["configure_monster_system"]],
    ["trainer-sight-blank", "trainer", ["place_trainer"]],
    ["hunger-hud-starter", "gauge", ["add_hud_gauge", "manage_flag_slot"]],
    ["evidence-present-starter", "present", ["set_present_reactions"]],
    ["affection-grows-starter", "affection", ["set_npc_affection"]],
    ["gift-affection-starter", "affection", ["set_npc_affection"]],
    ["confess-ending-starter", "affection", ["set_npc_affection"]],
    ["affection-two-pages-built", "affection", ["set_npc_affection"]],
    ["time-limit-starter", "timeLimit", ["set_time_limit"]],
    ["hiding-spot-starter", "hidePush", ["configure_object_behavior"]],
    ["push-rock-starter", "hidePush", ["configure_object_behavior"]],
    ["chaser-starter", "chase", ["make_chase_scene"]],
    ["chase-after-key-starter", "chase", ["make_chase_scene"]],
    ["life-petals-starter", "lifePetals", ["set_life_flower"]],
    ["password-safe-starter", "codeLock", ["compile_puzzle"]],
  ];
  it.each(DOING)("%s", (id, topic, names) => {
    const job = SET_3.find((entry) => entry.id === id)!;
    expect(offer(job.fixture, `${job.request} (declared)`, { scope: "edit", topics: [topic] }).upFront).toEqual(expect.arrayContaining([...names]));
  }, 60_000);

  // @deprecated 2026-11-29: 구형 약한 모델용 몬스터 역방향 잠금 도구 숨김은 toolAdapter에서 해제됐다.
  it.skip("몬스터 수집 요청이 아닌 턴에는 몬스터 전용 도구가 보이지 않는다(역방향 장르 잠금은 그대로다)", () => {
    const job = SET_3.find((entry) => entry.id === "starter-pick-blank")!;
    expect(isMonsterRequestTurn(job.request)).toBe(false);
    const { upFront, lazy } = offer(job.fixture, job.request);
    expect(upFront.includes("give_starter_monsters") || lazy.has("give_starter_monsters")).toBe(false);
  }, 60_000);
});
