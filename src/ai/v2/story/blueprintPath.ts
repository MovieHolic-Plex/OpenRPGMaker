// 조수 v2 청사진 경로 짓기(build_blueprint_path) — 청사진의 단계(place·event·needs·gives)와 엔딩에서
// 맵 이벤트·조건·스위치·아이템·엔딩 호출을 결정적으로 짓는다. 모델은 대사·이름만 (원하면) 채운다.
//
// 왜(2026-10-28 mt2 방탈출, ~/z-project/assistant-whole-game/suite/runs/mt2-1028): Flash·Argon 은 define_ending 까지 하고
// 엔딩을 부르는 이벤트를 하나도 두지 못했다. Flash 는 upsert_event 에 RPG Maker MV 모양(code 101/401·trigger 0)을 보내
// 여섯 번 다 인자 검증에서 막혔고, 그 사이 write_blueprint 만 열 번 가까이 다시 불렀다. terra 만 author_puzzle_chain 한 번으로
// 고리를 만들어 자동 플레이가 엔딩까지 갔다. 그래서 고리는 청사진에서 함수가 만든다:
//  - 단계마다 그 맵의 이벤트(이름이 같으면 그 이벤트를 고쳐 쓰고, 없으면 그 낱말 이름표 물건 앞 빈 칸에 새로 둔다),
//  - 앞 단계의 gives 가 다음 단계의 조건(열쇠·쪽지 같은 물건이면 아이템, 아니면 스위치),
//  - 마지막 단계는 조건이 차면 엔딩을 부른다(엔딩이 없으면 청사진 ending 으로 정의한다).
// 짓는 것은 puzzle.ts 의 buildPuzzleChain(검증된 사슬 빌더) — 이 파일은 청사진 → 사슬 인자 번역과 자리 고르기만 한다.
// 지은 뒤 청사진의 place·event 를 실제 맵·이벤트 이름에 맞춰 둔다(출하 검사 walkBlueprint 가 같은 이름으로 걷는다).
import { alignCodeClues, digitWord } from "./codeClues";
import { isPassable } from "@/project/collision";
import { codeReadable } from "@/project/codeReading";
import type { GameEvent, GameMap } from "@/project/types";
import { blueprintEndingId, endingClosing, normalizeGameBlueprint, type GameBlueprint } from "@/project/gameBlueprint";
import { buildPuzzleChain, type ChainLink } from "./puzzle";
import { choiceAtThing, samePersonStep } from "./samePerson";
import { bigFigureCell, bigFigureCells } from "./bigFigure";
import { programAnchor } from "../place/program";
import { incomingLandings, resolveWhere } from "../place/where";
import { applyThemeBackdrop, themeBossTroop } from "../place/placeTheme";
import { walkStart } from "../place/cells";
import type { BuildRun, ContentBuildResult } from "../shared/types";
import { BLUEPRINT_PATH_IDS, codeStepBypass, escapeLeaks, eventGives, isCodeStep, victoryGatedSwitches, walk, walkBlueprint } from "./blueprint";
import { chainFightStepsIn, endAfterFinalFightIn } from "./fightStepChain";
import { pickSpot } from "@/editor/tools/jrpgVolumeTools";
import { trivialCode } from "./puzzle";
import { repairEventReach } from "../place/reachRepairs";
import { dressInteriorExits } from "../place/exitDress";
import { settleExamineSpots } from "./examineSpot";
import { ensureHealingAccess, ensureSupplyShop } from "./healingAccess";
import { stageMysteryCase } from "./mysteryCase";
import { PathStepText, norm, sameName, mapFor, josa, lookLine } from "./blueprintPathNames";
import { gateKeyedEntrances, gateEntrySteps } from "./blueprintPathGates";
import { gateBattleSteps, orderStepBattles, fitUnwinnableStepBattles } from "./blueprintPathBattles";
import { storedStepText, modelCode, fixLookLines, tellCode, stepObjectives } from "./blueprintPathText";
import { hostStepThing } from "./stepThings";
import { wayOutSpot } from "./stepWayOut";

import { shownLines, stepHandover } from "./stepHandover";
import { behindBuildingStrip } from "../place/entrances";
import { foeGraphic, settleStepFoesIn, themeBattleBackdropsIn } from "./stepFoes";
import { remapGives, settleCarriedSteps } from "./blueprintCarry";
import { foeTroop, roadFoeSpecies } from "./stepFoeTroop";
import { namesNextStep, nextStepLine, stepGoalAt, wordlessLine } from "./playerLines";

type Obj = Record<string, unknown>;

/**
 * 이미 지은 청사진 단계 이벤트·퍼즐 고리 이벤트를 걸어 가 조사할 수 있는 자리로 옮긴다(내용은 그대로). 옮긴 것 목록.
 * 모델이 지은 고리(숫자 자물쇠 등)를 다시 짓지 않고 자리만 고칠 때 — 끝맺음 단계와 build_blueprint_path 가 먼저 부른다.
 */
function repairBlueprintReach(run: BuildRun): { moved: string[]; stuck: string[] } {
  const project = run.ctx.project;
  const bp = project.gameBlueprint;
  const byMap = new Map<string, string[]>();
  const push = (mapId: string, id: string) => { const list = byMap.get(mapId) ?? []; if (!list.includes(id)) list.push(id); byMap.set(mapId, list); };
  for (const step of bp?.steps ?? []) {
    const map = mapFor(project, step.place);
    const ev = map?.events.find((e) => e.id === step.event || norm(String((e as { name?: string }).name ?? "")) === norm(step.event)) ?? map?.events.find((e) => sameName(String((e as { name?: string }).name ?? ""), step.event));
    if (map && ev) push(map.id, ev.id);
  }
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) if (ev.id.startsWith("ev_chain_") && !ev.id.startsWith("ev_chain_seal_")) push(map.id, ev.id);
  const moved: string[] = [], stuck: string[] = [];
  for (const [mapId, ids] of byMap) { const r = repairEventReach(run, mapId, ids); moved.push(...r.moved, ...settleExamineSpots(run, mapId, ids)); stuck.push(...r.stuck); }
  return { moved, stuck };
}

/**
 * 갇힌 방 게임(isEscapeBlueprint)에서 청사진 장소 밖으로 조건 없이 나가는 이동 이벤트를 지운다 — 탈출은 엔딩(잠긴 문)으로만.
 * 시작 맵이 장소 밖이면 시작을 청사진 첫 장소로 옮긴다(그 맵의 들어오던 착지 칸). 남는 막다른 틈은 exitDress 가 벽·문 그림으로 마감한다.
 */
export function sealEscapeExits(run: BuildRun): string[] {
  const notes: string[] = [];
  const leaks = escapeLeaks(run.ctx.project);
  if (!leaks.length) return notes;
  const project = run.ctx.project;
  const bp = project.gameBlueprint!;
  const first = bp.steps.map((s) => mapFor(project, s.place)).find((m): m is GameMap => Boolean(m));
  const places = new Set(bp.steps.flatMap((s) => { const m = mapFor(project, s.place); return m ? [m.id] : []; }));
  if (first && !places.has(project.startMapId)) {
    // 장소 밖 시작 맵에서 첫 장소로 들어오던 착지 칸 — 없으면 시작을 옮기지 않는다(시작 맵에서 걸어 들어오는 게임은 그대로).
    const landing = (project.maps[project.startMapId]?.events ?? []).flatMap((e) => JSON.stringify(e.pages ?? []).match(/\{[^{}]*"kind":"transfer"[^{}]*\}/gu) ?? [])
      .map((t) => JSON.parse(t) as { mapId?: string; x?: number; y?: number }).find((t) => t.mapId === first.id && typeof t.x === "number" && typeof t.y === "number");
    if (landing) {
      const moved = run.call("set_start_position", { mapId: first.id, x: landing.x, y: landing.y });
      if (moved.ok) notes.push(`방탈출 시작을 「${first.name ?? first.id}」(${landing.x},${landing.y})로 옮김(장소 밖 시작 맵에서 들어오던 자리)`);
    }
  }
  for (const leak of leaks) {
    const r = run.call("remove_event", { mapId: leak.mapId, eventId: leak.eventId });
    if (r.ok) notes.push(`방탈출 「${project.maps[leak.mapId]?.name ?? leak.mapId}」의 바깥 이동 (${leak.x},${leak.y}) → 「${project.maps[leak.toMapId]?.name ?? leak.toMapId}」 지움(탈출은 잠긴 문으로만)`);
  }
  // 시작이 장소 안이면 장소 밖 맵은 이제 아무도 못 가는 맵이다 — 그 맵에서 방으로 들어오던 이동도 지운다. 남겨 두면 그 착지 칸 때문에
  // exitDress 가 남쪽 틈을 «쓰는 입구»로 보고 메우지 않아, 어둠으로 뻗은 빈 통로가 남았다.
  if (places.has(run.ctx.project.startMapId)) {
    for (const m of Object.values(run.ctx.project.maps)) {
      if (places.has(m.id)) continue;
      for (const ev of m.events ?? []) {
        if (!/"kind":"transfer"/u.test(JSON.stringify(ev.pages ?? [])) || ![...places].some((id) => JSON.stringify(ev.pages ?? []).includes(`"mapId":"${id}"`))) continue;
        const r = run.call("remove_event", { mapId: m.id, eventId: ev.id });
        if (r.ok) notes.push(`못 가는 바깥 맵 「${m.name ?? m.id}」에서 방으로 들어오던 이동 (${ev.x},${ev.y}) 지움`);
      }
    }
  }
  return notes;
}

export const BUILD_BLUEPRINT_PATH_SCHEMA = {
  type: "object",
  properties: {
    steps: { type: "array", description: "(optional) per-step dialogue. Empty = the function fills it from the blueprint text.", items: { type: "object", properties: {
      id: { type: "string", description: "blueprint step id (s1…)" },
      lines: { type: "array", items: { type: "string" }, description: "what is said or shown when the condition is met — for a talk/choice/battle step the person's own words (a line starting with «(» is narration). A talk step's last line says who or where next, and why" },
      lockedLines: { type: "array", items: { type: "string" }, description: "when the condition is not met yet — a hint naming this step's own needs (never another step)" },
      doneLines: { type: "array", items: { type: "string" }, description: "when examined again after it is done" },
      code: { type: "string", description: "puzzle step: its lock's answer (3+ digits). Other steps: the number that person or thing tells — said in their lines" },
      options: { type: "array", items: { type: "string" }, description: "make code a choice instead (include the right answer)" },
      wrongLines: { type: "array", items: { type: "string" } },
      on: { type: "string", description: "find/puzzle step: the drawn thing of that place the player uses — a name from build_places «things». The event sits on that piece, so write the lines about it" },
      winLines: { type: "array", items: { type: "string" }, description: "puzzle step: 1–2 lines shown when the code is right. battle step: 1–2 lines after the player wins — narration («The beast backs into the reeds.»); the foe's own last words go in double quotes. A foe drawn as a monster leaves the map after the win, so its doneLines are not shown" },
      goal: { type: "string", description: "objective line the player reads while this step is next, said to the player, within 36 chars — who, where (name the place if it is another map), why: «Ask Captain Varga at the dock for a way across»" },
      item: { type: "string", description: "an object these lines hand over or let the player pick up — it enters the inventory. Not news or an opened way" },
      choices: { type: "array", description: "choice step: the 2–3 options the player picks from", items: { type: "object", properties: {
        text: { type: "string", description: "the option as the player reads it" },
        lines: { type: "array", items: { type: "string" }, description: "what the person answers when this is picked («(» starts narration)" },
        later: { type: "string", description: "one line shown at the ending: what this choice led to" },
      }, required: ["text"] } },
    }, required: ["id"] } },
  },
} as const;

/** 번호를 맞혔을 때의 기본 한 줄 — 모델이 winLines 를 안 줬을 때. */
const SOLVED_LINE = "철컥, 잠금이 풀렸다.";

/** 번호 단계의 정답 — 같은 청사진이면 늘 같은 네 자리(앞자리 0 없음, 흔한 번호 아님). */
function stepCode(seed: string): string {
  let h = 7;
  for (const c of seed) h = (h * 31 + c.charCodeAt(0)) | 0;
  for (let n = 0; ; n += 1) {
    const v = Math.abs((h + n * 7919) | 0);
    const code = String(1000 + (v % 9000));
    if (!trivialCode(code)) return code;
  }
}

const RICH_KIND = /battle|shop|monster|trainer|recruit|encounter|party|gym|league|starter|capture/iu;

interface BlueprintPathResult extends ContentBuildResult {
  /** 실제 이름에 맞춘 청사진(지은 경우). */
  readonly blueprint?: GameBlueprint;
}

/**
 * 청사진 → 사슬 인자 → 짓기. 맵이 하나도 없으면(장소를 아직 안 지었으면) 거절한다.
 * 청사진의 장소가 없는 단계는 앞 단계 장소(없으면 시작 맵)에 둔다 — 청사진 place 는 그 맵 이름으로 맞춘다.
 */
/**
 * 청사진 경로를 짓고, 그 뒤 두 가지를 결정적으로 맞춘다(2026-10-29 vm1 flash jrpg 판정):
 *  - 청사진 단계가 「<장소> 열쇠」 같은 열쇠를 needs 로 적었고 그 단계가 앞 단계와 다른 맵이면, 앞 맵에서 그 맵으로 가는 문을 열쇠로 잠근다
 *    (열쇠가 엔딩 이벤트에만 걸려 동굴엔 그냥 들어가졌다 — 「열쇠가 어디에도 쓰이지 않았다」). 청사진에 needs 가 없으면 잠그지 않는다.
 *  - 싸워 이기는 단계(「마왕과의 결전」)가 이기지 않아도 넘어가면 그 맵 보스 전투의 승리 스위치를 조건으로 건다(보스가 없으면 그 이벤트 안에서 싸우고 승리 갈래에서만 넘어간다).
 *  - 전투가 있는데 회복할 길이 없으면 시작 맵에 회복의 샘과 시작 회복약(healingAccess.ts).
 *  - 추리 청사진이면 용의자 셋·증거 제시·범인 고르기(mysteryCase.ts).
 * 둘 다 이미 지은 경로를 그대로 두는 경우(다시 짓지 않음)에도 한다.
 */
export function buildBlueprintPath(run: BuildRun, text: readonly PathStepText[] = []): BlueprintPathResult {
  const result = buildBlueprintPathCore(run, text);
  const extra: string[] = [];
  try { extra.push(...gateKeyedEntrances(run)); } catch { /* 잠금 실패는 경로를 깨지 않는다 */ }
  try { extra.push(...gateEntrySteps(run)); } catch { /* 들어가기 단계 잠금 실패는 경로를 깨지 않는다 */ }
  const gaps: string[] = [];
  try { extra.push(...gateBattleSteps(run, gaps)); } catch { /* 전투 잠금 실패는 경로를 깨지 않는다 */ }
  try { extra.push(...orderStepBattles(run)); } catch { /* 순서 보호 실패는 경로를 깨지 않는다 */ }
  if (result.ok) try { extra.push(...chainFightStepsIn(run.ctx.project), ...endAfterFinalFightIn(run.ctx.project)); } catch { /* 싸움 단계 잇기 실패는 경로를 깨지 않는다 */ }
  try { extra.push(...fitUnwinnableStepBattles(run)); } catch { /* 맞추기 실패는 경로를 깨지 않는다 */ }
  try { extra.push(...settleStepFoesIn(run.ctx.project)); const bg = themeBattleBackdropsIn(run.ctx.project); extra.push(...bg.notes); gaps.push(...bg.gaps); } catch { /* 상대 그림·배경 맞추기 실패는 경로를 깨지 않는다 */ }
  try { const heal = ensureHealingAccess(run); if (heal.length) extra.push(`회복 길을 넣었다: ${heal.join(", ")}`); } catch { /* 회복 넣기 실패는 경로를 깨지 않는다 */ }
  try { const shop = ensureSupplyShop(run); if (shop.length) extra.push(`상점을 넣었다: ${shop.join(", ")}`); } catch { /* 상점 넣기 실패는 경로를 깨지 않는다 */ }
  try { extra.push(...stageMysteryCase(run)); } catch { /* 추리 사건 세우기 실패는 경로를 깨지 않는다 */ }
  const missingArt = [...new Set([...result.missingArt, ...gaps])];
  return extra.length ? { ...result, missingArt, summary: `${result.summary} ${extra.join(". ")}.` } : { ...result, missingArt };
}

function buildBlueprintPathCore(run: BuildRun, text: readonly PathStepText[] = []): BlueprintPathResult {
  const project0 = run.ctx.project;
  const bp = project0.gameBlueprint;
  const fail = (summary: string): BlueprintPathResult => ({ ok: false, mapIds: [], summary, warnings: [], missingArt: [], calls: [] });
  if (!bp) return fail("청사진이 없다 — write_blueprint 로 먼저 쓴다.");
  // 엔딩에서 플레이어가 읽는 글은 ending.closing 뿐이다 — ending.how 는 설계 메모(«…하면 진실 엔딩»)라 화면에 내지 않는다.
  const closing = endingClosing(bp);
  // 이번에 받은 글이 먼저, 없으면 청사진에 남긴 그 단계의 글(GameBlueprintStep.text) — 한 단계만 고쳐 불러도 나머지 단계의 글이 남는다.
  const given = new Map(text.map((t) => [t.id, t]));
  const byId = { get: (id: string): PathStepText | undefined => given.get(id) ?? storedStepText(bp, id) };
  const warnings: string[] = [];
  // 갇힌 방에서 걸어 나가는 이동부터 치운다(경로 막힘 blueprint-escape-leak) — 그 뒤 사슬·출구 마감이 틈을 메운다.
  const sealed = sealEscapeExits(run);
  // 이미 지은 경로가 자리만 틀렸으면(닿지 않음·길목 막음) 옮기기만 한다 — 모델이 지은 숫자 자물쇠를 줍기로 덮어쓰지 않는다.
  // 아직 짓지 않은 장소(blueprint-place-missing)가 있으면 walkBlueprint 가 그 단계의 이벤트 누락을 생략하므로 «이미 이어져 있다» 로 건너뛰지 않는다.
  if (!text.length) {
    const fixed = repairBlueprintReach(run);
    if (!walkBlueprint(run.ctx.project).blockers.some((b) => b.id === "blueprint-place-missing" || BLUEPRINT_PATH_IDS.has(b.id))) {
      if (sealed.length) for (const mapId of Object.keys(run.ctx.project.maps)) for (const n of dressInteriorExits(run, mapId).notes) sealed.push(n);
      return { ok: true, mapIds: [], summary: (sealed.length ? `${sealed.join(" / ")}. ` : "") + (fixed.moved.length ? `청사진 경로는 이미 엔딩까지 이어져 있어 다시 짓지 않고 자리만 고쳤다 — 걸어 가서 조사할 수 있게 옮김: ${fixed.moved.join(", ")}` : "청사진 경로가 이미 엔딩까지 이어져 있다 — 다시 짓지 않았다(대사를 바꾸려면 steps[{id,lines}] 를 준다)."), warnings: fixed.stuck.map((s) => `조사할 자리를 못 찾았다: ${s}`), missingArt: [], calls: [] };
    }
  }

  // 모델이 지은 전투·상점·몬스터 같은 복잡한 단계 이벤트는 줍기 고리로 덮어쓰지 않는다(2026-10-28: 몬스터 리그 챔피언 이벤트) — 그 단계는 그대로 두고
  // 나머지 단계를 짓는다. 호출을 통째로 거절하던 자리다(2026-11-16 r6a: 싸움 단계 둘 때문에 대화·고르기 단계 넷이 지어지지 않아 사슬이 끊겼다).
  // 그대로 둔 싸움 단계는 fightStepChain 이 앞뒤 단계와 잇는다.
  // 상점만 든 단계 이벤트 → 그 상점 명령들(단계를 지은 뒤 새 페이지에 다시 단다).
  // 왜(2026-11-16 r7 R3 · R2): 청사진 s2(어물전 주인의 고르기 · 번호 대사)가 상점 때문에 «그대로 둔 단계» 가 되어 지어지지 않았고,
  // 사슬이 s1 → 단서로 건너뛰어 강지기의 «어물전에 가 보게» 와 목표 줄 «번호 쪽지를 살펴보자» 가 다른 곳을 가리켰다.
  const shopOnly = new Map<string, Obj[]>();
  const rich = new Set(bp.steps.flatMap((step) => {
    const map = mapFor(project0, step.place);
    const ev = map?.events.find((e) => e.id === step.event || norm(String((e as { name?: string }).name ?? "")) === norm(step.event));
    const kinds = JSON.stringify(ev?.pages ?? []).match(/"kind":"([A-Za-z_]+)"/gu) ?? [];
    // 이 함수가 지은 싸우는 단계(kind battle 의 사슬 고리)는 다시 짓는다 — 대사만 바꿔 다시 부를 수 있게.
    if (step.kind === "battle" && ev?.id.startsWith("ev_chain_")) return [];
    const rich = kinds.filter((k) => RICH_KIND.test(k));
    // 상점만 든 사람(어물전 주인)은 그 단계의 대사·고르기를 짓고 상점은 새 페이지에 옮겨 단다(아래 shopKept) — 상점 때문에 단계를 통째로 건너뛰지 않는다.
    // 경로가 이미 이 이벤트에 지은 단계(step.built)는 다시 짓지 않는다 — 대사를 바꾸려면 lines 를 보낸다.
    if (rich.length && rich.every((k) => k === '"kind":"shop"') && step.kind !== "battle" && step.built?.eventId !== ev!.id) { shopOnly.set(step.id, shopCommandsOf(ev!)); return []; }
    return rich.length ? [step.id] : [];
  }));
  // 1) 엔딩 — 청사진 ending 이름과 같은 엔딩이 있으면 그것, 없으면 하나뿐인 엔딩, 그래도 없으면 새로 정의한다.
  const endings = (project0.endings ?? []) as { id: string; name?: string }[];
  let ending = endings.find((e) => sameName(e.name ?? "", bp.ending.name)) ?? (endings.length === 1 ? endings[0] : undefined);
  if (!ending) {
    const id = blueprintEndingId(bp.ending.name);
    const res = run.call("define_ending", { id, name: bp.ending.name, conditions: [], epilogue: closing.map((line) => ({ kind: "say", text: line })), presentation: { finalTitle: bp.ending.name, credits: bp.title } });
    if (!res.ok) return fail(`엔딩 「${bp.ending.name}」을 정의하지 못했다: ${String(res.summary).slice(0, 200)}`);
    ending = { id, name: bp.ending.name };
  }

  // 다시 쓴 청사진이면 앞 경로가 지어 둔 것부터 새 단계에 맞춘다(이름 바꾸기 · 옮긴/빠진 단계의 이벤트 걷기) — blueprintCarry.ts.
  const carried = settleCarriedSteps(run.ctx.project);
  for (const note of carried.notes) warnings.push(note);
  // 2) 단계 → 사슬 고리. 자리: 이름이 같은 이벤트가 있으면 그것, 없으면 그 낱말 물건 앞 빈 칸.
  const fallbackMap = project0.maps[project0.startMapId] ?? Object.values(project0.maps)[0];
  if (!fallbackMap) return fail("맵이 하나도 없다 — make_place 로 장소를 먼저 짓는다.");
  const taken = new Map<string, { x: number; y: number }[]>();
  const links: ChainLink[] = [];
  const steps = bp.steps.map((s) => ({ ...s }));
  let prevMap: GameMap = fallbackMap;
  let prevGives: string | undefined;
  // 앞 단계가 모델이 지은 이벤트 그대로면 그 이벤트가 켜는 스위치·주는 아이템이 다음 조건이다.
  let prevCondition: Record<string, unknown>[] | undefined;
  const ids: string[] = [];
  /** 고르기 단계가 남긴 «그 선택의 결과» 줄 — 마지막(엔딩) 고리가 읽는다. */
  const variants: { needs: string; lines: string[] }[] = [];
  const linkStep: number[] = [];
  /** 단계 → 그 단계의 고리 번호(links 안) — 같은 사람의 뒤 단계가 그 고리의 이벤트에 잇는다. */
  const stepLink = new Map<number, number>();
  /**
   * 고리 하나가 설 칸. 낱말(«책상 앞»)이 그 맵의 물건을 가리키면 그 앞. 종류를 적은 청사진에서 낱말이 없거나(사람) 못 찾았으면
   * 들어온 칸에서 rank(0 가까움 ~ 1 가장 먼 곳)쯤의 길을 막지 않는 칸 — 못 찾은 낱말의 기본 자리는 맵 가장자리 구석이었다.
   */
  const spotFor = (map: GameMap, word: string | undefined, kinded: boolean, rank: number, who?: string): { x: number; y: number } => {
    const project = run.ctx.project;
    const avoid = [...(taken.get(map.id) ?? [])];
    // 사람은 제 역할 건물(목적표의 집·얼굴 건물) 문 옆에 선다 — 없으면 아래 예전 자리 고르기.
    const home = programAnchor(project, map, who, avoid);
    let where = home ? resolveWhere(project, map, undefined, { avoid, role: "event", at: home, roadOk: true }) : word ? resolveWhere(project, map, word, { avoid, role: "event" }) : undefined;
    if (kinded && (!where || where.note)) {
      const landing = incomingLandings(project, map.id).find((c) => isPassable(project, map, c.x, c.y));
      const strip = behindBuildingStrip(project, map);
      const hint = pickSpot(project, map, landing ?? walkStart(project, map), new Set(avoid.map((c) => `${c.x},${c.y}`)), rank, 3, (c) => !!strip[c.y * map.width + c.x]);
      if (hint) where = resolveWhere(project, map, undefined, { avoid, role: "event", at: hint });
    }
    where ??= resolveWhere(project, map, word, { avoid, role: "event" });
    taken.set(map.id, [...avoid, where.cell]);
    return where.cell;
  };
  /** 이 단계가 전에 지어 둔 스위치·물건 — 다시 지어도 같은 것을 쓴다(그것으로 잠가 둔 문·길이 그대로 열린다). */
  const keptGives = (step: { built?: { switchId?: string; itemId?: string } }): { switchId?: string; itemId?: string } => ({ ...(step.built?.switchId ? { switchId: step.built.switchId } : {}), ...(step.built?.itemId ? { itemId: step.built.itemId } : {}) });
  const lastBattle = steps.reduce((hit, st, i) => (st.kind === "battle" ? i : hit), -1);
  /** 테마에 맞는 그림이 없어 대역을 쓴 것(place/placeTheme 의 없는 그림 줄) — 결과의 missingArt 에 싣는다. */
  const artGaps: string[] = [];
  /** 다음 갈 곳을 잇는 서술 한 줄을 덧붙인 단계(id) — 결과 글에서 알린다. */
  const bridged: string[] = [];
  const kept: string[] = [];
  /** 그대로 둔 싸움·상점 단계 가운데 모델이 이번에 글을 보낸 것 — 그 글은 쓰이지 않았다고 알린다. */
  const ownText: string[] = [];
  // 바로 앞 단계가 모델(또는 앞선 빌드)이 지은 이벤트 그대로면 — 번호 단계의 답을 그 이벤트 대사에 적는다(따로 쪽지를 세우지 않는다).
  let prevKept: { mapId: string; eventId: string; gives: string; event: string } | undefined;
  // 그대로 둔 단계 이벤트를 gives 로 — 번호 단계 needs 가 단서 여럿(「일기장 단서, 그림 뒤 단서」)이면 번호를 나눠 적는다.
  const keptByGives = new Map<string, { mapId: string; eventId: string; gives: string; event: string }>();
  /** 앞 단계의 사람·물건이 알려 준 번호(자물쇠 단계가 code 를 안 줬으면 가장 최근 것이 정답). */
  const heard: string[] = [];
  /** 단계마다 — 자물쇠 단계가 받은 정답(없으면 undefined). 앞 단계의 글이 이 번호를 담으면 그 단계가 번호를 알려 주는 단계다. */
  /** 싸우는 단계들이 세운 종 — 보스 둘이 같은 전투 그림으로 서지 않게(story/stepFoeTroop). */
  const foesUsed = new Set<string>(roadFoeSpecies(run.ctx.project));
  // 마지막 싸움의 상대가 제 종을 먼저 갖는다 — 앞 싸움이 그 종을 가져가 마지막 보스가 대역의 대역으로 서지 않게.
  const finalMap = lastBattle >= 0 && steps.some((st, i) => st.kind === "battle" && i < lastBattle) ? mapFor(run.ctx.project, steps[lastBattle]!.place) : undefined;
  const finalFoe = finalMap ? themeBossTroop(run.ctx.project, finalMap.id, steps[lastBattle]!.who?.trim() || undefined, true, lastBattle, foesUsed).enemyId : undefined;
  if (finalFoe) foesUsed.add(finalFoe);
  const lockCodes = steps.map((st) => (st.kind === "puzzle" || (!st.kind && isCodeStep(st)) ? byId.get(st.id)?.code?.trim() || undefined : undefined));
  steps.forEach((step, k) => {
    const keptBefore = prevKept;
    prevKept = undefined;
    const last = k === steps.length - 1;
    let map = mapFor(run.ctx.project, step.place);
    if (!map) { map = prevMap; warnings.push(`${step.id} 장소 「${step.place}」 맵이 없어 「${map.name}」에 두었다`); step.place = map.name || map.id; }
    prevMap = map;
    let existing = (map.events ?? []).find((e) => e.id === step.event || norm(String((e as { name?: string }).name ?? "")) === norm(step.event))
      ?? (map.events ?? []).find((e) => !e.id.startsWith("ev_objective") && sameName(String((e as { name?: string }).name ?? ""), step.event));
    // 사람 단계(종류를 적은 청사진만): talk·choice 는 맵 가운데쯤, battle 은 들어온 곳에서 가장 먼 안쪽에 선다 — 이름으로 물건을 찾는 조사 자리와 다르다.
    const who = step.who?.trim() || undefined;
    const t = byId.get(step.id);
    // 고르기 단계의 who 가 물건이면(제어대·제단) 사람이 아니다 — 사람 칩을 세우지 않고, 글은 말하는 사람 없는 서술이다(samePerson.ts choiceAtThing).
    const atThing = step.kind === "choice" && choiceAtThing(step, t);
    const personal = !!who && (step.kind === "talk" || (step.kind === "choice" && !atThing) || step.kind === "battle");
    // 같은 사람이 같은 장소에서 다시 나오는 단계는 앞 단계의 그 사람이다 — 몸을 하나 더 세우지 않고 그 이벤트의 페이지로 잇는다(puzzle.ts sameAs).
    const twin = personal && step.kind !== "battle" ? samePersonStep(steps, k, (i) => stepLink.has(i) && mapFor(run.ctx.project, steps[i]!.place)?.id === map!.id) : -1;
    const joins = twin >= 0 && (!existing || existing.id === ids[twin] || existing.id.startsWith("ev_chain_")) ? stepLink.get(twin) : undefined;
    if (joins !== undefined && existing) {
      // 앞선 빌드가 따로 세운 둘째 몸은 걷는다(함수가 지은 것만).
      if (existing.id !== ids[twin]) { const gone = existing.id; run.call("remove_event", { mapId: map.id, eventId: gone }); warnings.push(`${step.id}: 「${who}」 는 앞 단계의 그 사람이다 — 따로 서 있던 둘째 이벤트(${gone})를 걷고 한 이벤트로 이었다`); }
      existing = undefined;
    }
    // 자물쇠(puzzle)의 다음 단계가 다른 장소면 그 자물쇠는 그리로 가는 입구에 달린다(story/stepWayOut) — 걸음 수로 고른 자리가 아니다.
    const nextMap = step.kind === "puzzle" && !existing && steps[k + 1] ? mapFor(run.ctx.project, steps[k + 1]!.place) : undefined;
    const thingStep = step.kind === "find" || step.kind === "puzzle" || atThing;
    const way = nextMap && nextMap.id !== map.id ? wayOutSpot(run.ctx.project, map, nextMap.id, taken.get(map.id) ?? []) : undefined;
    if (way) taken.set(map.id, [...(taken.get(map.id) ?? []), way.near]);
    const paced = existing || joins !== undefined ? undefined : way?.near ?? spotFor(map, personal ? undefined : `${step.event} 앞`, !!step.kind, step.kind === "battle" ? 0.92 : personal ? 0.45 : 0.3 + 0.13 * (k % 5), personal && step.kind !== "battle" ? who : undefined);
    // 뒤 자물쇠의 번호를 알려 주는 단계인가 — 이 단계의 화면 글이 그 번호를 담는다(또는 code 칸에 적었다).
    const toldCode = (step.kind && step.kind !== "puzzle" ? t?.code?.trim() : undefined) || lockCodes.slice(k + 1).find((c) => !!c && shownLines(t).some((line) => line.includes(c)));
    // 조사·퍼즐 단계의 물건은 그 장소에 그려진 물건에 앉는다(story/stepThings). 길을 여는 자물쇠는 제 입구의 문 칸이 먼저다(모델이 on 으로 그림을 고르지 않았으면) — 맞는 그림도 문 칸도 없을 때만 고른 빈 칸.
    // 번호가 적힌 것을 조사하는 단계는 적힌 글이다 — 그 이름의 그림이 없으면 칩셋의 쪽지 그림을 그 자리에 놓는다(없는 그림 줄은 마무리가 적는다).
    const ownDoor = way?.door && !t?.on?.trim() ? { cell: way.door } : undefined;
    const host = !paced || !thingStep ? undefined
      : ownDoor ?? hostStepThing(run, map.id, step.event, paced, t?.on, taken.get(map.id)) ?? (way?.door ? { cell: way.door } : step.kind === "find" && toldCode ? hostStepThing(run, map.id, "쪽지", paced, undefined, taken.get(map.id)) : undefined);
    if (host) taken.set(map.id, [...(taken.get(map.id) ?? []), host.cell]);
    const at = host?.cell ?? paced;
    // 대사를 주지 않았으면 모델이 지은 단계 이벤트(명령이 있고, 마지막이면 엔딩을 부르는 것)는 그대로 둔다 — 빠진 단계만 짓는다
    // (standin magic: 마지막 장소 하나가 없을 뿐인데 교장·사서 대화까지 줍기로 덮을 뻔했다).
    // 번호·암호 단계인데 입력 없이 넘어가는 이벤트는 그대로 두지 않는다(mt3 flash: 「비밀번호 입력」이 조사만으로 엔딩).
    const bypass = existing && isCodeStep(step) ? codeStepBypass(run.ctx.project, existing) : undefined;
    const own = !!existing && rich.has(step.id);
    if (existing && !shopOnly.has(step.id) && (own || (!text.length && !bypass && !carried.renamed.has(existing.id) && (existing.pages ?? []).some((p) => (p.commands ?? []).length) && (!last || eventGives(run.ctx.project, existing).ends)))) {
      const g = eventGives(run.ctx.project, existing);
      // 싸움이면 이겨야 켜지는 스위치가 이 단계의 결과다(말만 걸어도 켜지는 스위치가 아니라).
      const won = own ? victoryGatedSwitches(run.ctx.project) : undefined;
      const sw = g.switches.find((id) => won?.has(id)) ?? g.switches[0];
      const gave = sw ? [{ kind: "switch", switchId: sw, value: true }] : g.items[0] ? [{ kind: "item", itemId: g.items[0], present: true }] : undefined;
      // 아무것도 넘기지 않는 그대로 둔 단계(상점)는 앞 단계의 결과를 다음 단계로 그대로 넘긴다 — 사슬이 거기서 끊기지 않게.
      if (gave || !own) { prevCondition = gave; prevGives = undefined; }
      if (own && t) ownText.push(step.id);
      kept.push(`${step.id} ${step.event}`);
      ids.push(existing.id);
      prevKept = { mapId: map.id, eventId: existing.id, gives: step.gives, event: step.event };
      keptByGives.set(norm(step.gives), prevKept);
      fixLookLines(run, map.id, existing.id, step.event);
      return;
    }
    const needs = k > 0 ? prevGives : undefined;
    const needText = step.needs && !/^(시작|없음|none|start)$/iu.test(step.needs.trim()) ? step.needs : needs;
    // 잠긴 글은 «왜 아직인가» 만 말한다 — 앞 단계의 사람·물건을 가리키지 않는다(어디로 갈지는 「현재 목표」 줄의 일이다. needs·gives 는 깃발 이름이라 화면에 내지 않는다).
    // 사람 앞의 글은 서술 한 줄이다(괄호 없는 줄은 그 사람의 말이 된다). 물건·자물쇠는 사슬 빌더의 기본 글(puzzle.ts «지금은 손댈 수 없다» 등).
    const lockedPerson = personal && k > 0 ? [`(${who}${josa(who!, "은", "는")} ${step.kind === "battle" ? "아직 움직이지 않는다" : "아직 할 말이 없는 듯하다"}.)`] : undefined;
    const seat = existing ? { eventId: existing.id } : joins !== undefined ? { sameAs: joins } : { name: step.event, at: at! };
    let base: Omit<ChainLink, "role"> = { mapId: map.id, ...seat, ...(needs ? { needs } : {}), ...(!needs && prevCondition ? { needsCondition: prevCondition } : {}), ...(personal ? { person: who, speaker: who, ...(step.looks ? { looks: step.looks } : {}) } : {}), ...(step.kind === "find" ? { thing: "find" as const } : step.kind === "puzzle" || atThing ? { thing: true } : {}), ...(host ? { onArt: true } : {}), ...(way ? { opens: nextMap!.id } : {}), ...(existing && carried.renamed.has(existing.id) ? { relook: true } : {}) };
    prevCondition = undefined;
    // 번호·암호 단계(「비밀번호 입력」「숫자 자물쇠」): 모델이 code 를 안 줬어도 함수가 정답을 정하고, 앞 단계 대사에 답이 없으면
    // 그 답을 적은 단서 고리를 바로 앞에 둔다(앞 단계 결과로 열린다) — 이 단계는 그 단서를 읽어야 열리고 번호를 맞혀야 넘어간다.
    let clueLearn: string | undefined;
    // 모델이 code 를 안 줬어도 앞 단계·이 단계 대사(또는 그대로 둔 앞 이벤트 대사)에 번호를 적었으면 그 번호가 정답이다 — 함수가 새 번호를 정하면
    // 단서 번호가 둘이 된다(2026-10-29 vm3 flash escape: 책상 「비밀번호는 4862다」 + 함수 쪽지 「5858」).
    // 번호를 넣는 곳은 자물쇠 단계(kind:"puzzle")뿐이다. 종류를 적은 다른 단계(talk·find·choice·battle)가 code 를 주면 그 사람·물건이 번호를 «알려 주는» 단계다 —
    // 그 사람에게 자물쇠를 달지 않고, 그 대사에 번호가 들어 있게 하고, 뒤의 자물쇠 단계가 그 번호로 열린다
    // (2026-11-12 r1w-fun: 「주술사에게 숫자를 전해 듣는다」 talk 단계에 code 가 있다고 주술사가 번호 자물쇠가 됐고, 번호는 그림 없는 «번호 쪽지» 에 적혔다).
    const tells = step.kind && step.kind !== "puzzle" ? t?.code?.trim() || undefined : undefined;
    const told0 = !tells && isCodeStep(step) && !t?.code ? modelCode(run, [...steps.slice(0, k).flatMap((st) => byId.get(st.id)?.lines ?? []), ...(t?.lines ?? [])], keptBefore) : undefined;
    const code = !tells && (isCodeStep(step) || t?.code) ? (t?.code ?? heard.at(-1) ?? told0 ?? stepCode(`${bp.title}|${step.id}|${step.event}`)) : undefined;
    if (tells) heard.push(tells);
    if (code) {
      // 앞선 고리 어느 것이든 그 대사에 번호가 있으면 이미 알려 준 것이다 — 사슬은 순서대로만 열리므로 이 단계에 닿은 플레이어는 그 대사를 지났다.
      // 바로 앞 단계만 보면 두세 단계 앞의 기록이 알려 준 번호를 같은 방의 «번호 쪽지»로 한 번 더 읽어야 자물쇠가 열렸다.
      // 플레이어가 그 고리에서 읽는 글 전부 — 이긴 뒤 글(상대가 떨어뜨린 쪽지)에 적힌 번호도 이미 알려 준 것이다(같은 번호의 쪽지를 한 번 더 세우지 않는다).
      // 번호 글자가 그대로 있어야만 하는 것이 아니다 — 조각을 잇거나 노래의 수 낱말을 차례로 읽어 그 번호가 나오면 모델의 단서가 이미 답을 정한 것이다(project/codeReading). 그때 답을 적은 쪽지를 덧붙이면 수수께끼가 빈 껍데기가 된다.
      let told = codeReadable(code, links.map((l) => [...(l.lines ?? []), ...(l.choice?.options ?? []).flatMap((o) => o.lines ?? []), ...(l.battle?.winLines ?? []), ...(l.reward?.lines ?? [])]));
      // 앞 단계가 그대로 둔 단서 이벤트(「비밀번호 단서」를 주는 책상)면 그 대사에 번호를 적는다 — 2026-10-29 vm2 flash: 「『비밀번호 단서』를
      // 알아냈다」 뿐이라 판정자가 단서 내용을 읽을 수 없었다.
      // needs 가 단서 여럿이고 모두 그대로 둔 앞 단계면 번호를 그 순서로 나눠 적는다(2026-10-29 vm4 argon 방탈출: 「첫 번째 숫자 단서」 책상 +
      // 「두 번째 숫자 단서」 그림 → 금고). 하나만 적으면 다른 단서는 «알아냈다»뿐인 빈 단서가 된다.
      const parts = (step.needs ?? "").split(/\s*(?:[,，、·+]|\s와\s|\s과\s|\sand\s)\s*/u).map((x) => x.trim()).filter(Boolean);
      const holders = parts.map((x) => keptByGives.get(norm(x)));
      if (!told && parts.length >= 2 && parts.length <= code.length && holders.every((h) => !!h && /단서|번호|암호|쪽지|힌트|메모|숫자|clue|hint|note|code/iu.test(h.gives))) {
        const size = Math.ceil(code.length / parts.length);
        const ord = ["첫", "두", "세", "네", "다섯", "여섯"];
        told = holders.every((h, i) => {
          const piece = code.slice(i * size, (i + 1) * size);
          if (!piece) return true;
          return tellCode(run, h!, code, `${h!.gives}: 번호의 ${ord[i] ?? String(i + 1)} 번째 조각 「${piece}」가 적혀 있다.${i === parts.length - 1 || (i + 1) * size >= code.length ? ` 조각을 차례로 이으면 ${digitWord(code.length)} 번호다.` : ""}`);
        });
      }
      if (!told && keptBefore && /단서|번호|암호|쪽지|힌트|메모|clue|hint|note|code/iu.test(keptBefore.gives)) told = tellCode(run, keptBefore, code);
      if (!told) {
        const gated = Boolean(base.needs || base.needsCondition?.length);
        const keyed = gated && needText ? /^(.+?)\s*열쇠$/u.exec(needText.trim()) : null;
        const clueName = keyed ? `잠긴 ${keyed[1]}` : "번호 쪽지";
        const near = spotFor(map, `${keyed ? keyed[1] : "쪽지"} 앞`, !!step.kind, 0.55);
        const noteHost = hostStepThing(run, map.id, clueName, near, undefined, taken.get(map.id));
        if (noteHost) taken.set(map.id, [...(taken.get(map.id) ?? []), noteHost.cell]);
        const where = { cell: noteHost?.cell ?? near };
        const learn = `${step.event} 번호`;
        const note = `쪽지에는 ${digitWord(code.length)} 숫자 「${code}」. 어딘가의 번호인 것 같다.`;
        links.push({ ...base, eventId: undefined, person: undefined, speaker: undefined, thing: true, ...(noteHost ? { onArt: true } : {}), name: clueName, at: where.cell, role: "clue", learn,
          lines: keyed && needText ? [`${needText}${josa(needText, "으로", "로")} 열자 안에 쪽지가 있다.`, note] : [`${clueName}${josa(clueName, "을", "를")} 살펴보았다.`, note],
        });
        linkStep.push(-1);
        base = { mapId: map.id, ...seat, needs: learn, ...(base.thing ? { thing: base.thing } : {}), ...(base.onArt ? { onArt: true } : {}), ...(base.person ? { person: base.person, speaker: base.speaker } : {}) };
        clueLearn = learn;
      }
    }
    linkStep.push(k);
    stepLink.set(k, links.length);
    // 사람 단계에 대사를 안 줬으면 «살펴보았다» 대신 그 단계의 할 일을 서술 한 줄로.
    const said = t?.lines?.length ? t.lines : personal ? [wordlessLine(step)] : [lookLine(step.event)];
    // 번호를 알려 주는 단계인데 대사에 그 번호가 없으면 한 줄 덧붙인다 — 플레이어가 읽은 글에 번호가 있어야 뒤의 자물쇠를 연다.
    const toldLines = tells && !said.some((line) => line.includes(tells)) ? [...said, personal ? `(${who}${josa(who!, "이", "가")} 알려 준 번호는 「${tells}」.)` : `적힌 번호는 「${tells}」.`] : said;
    // 사람과 말하는 단계의 글이 다음 갈 곳(다음 단계의 사람·장소)을 말하지 않으면 서술 한 줄로 잇는다 — 목표 줄만 바뀌고 대사는 뚝 끊기는 길이 되지 않게.
    // 왜(2026-11-16 확인 빌드 r6 P3): 강지기는 어물전 이야기를 하지 않고 어물전 주인은 신부 이야기를 하지 않았다 — 왜 거기로 가는지 화면에 없었다.
    // 다음 사람을 대사에 적은 게임(«서점 할아버지한테 가 보세요»)은 그대로 둔다. 싸움·고르기·자물쇠 단계와 같은 사람이 이어 맡는 단계에는 붙이지 않는다.
    const nextStep = steps[k + 1];
    const bridgeMap = nextStep ? mapFor(run.ctx.project, nextStep.place) : undefined;
    const needsBridge = !!nextStep && step.kind === "talk" && personal && !code && !(nextStep.who?.trim() && nextStep.who.trim() === who && bridgeMap?.id === map.id) && !namesNextStep(toldLines, nextStep, step);
    if (needsBridge) bridged.push(step.id);
    // 자물쇠의 번호가 든 goal 은 잇는 줄에 쓰지 않는다(이름으로 지은 줄이 선다).
    const nextGoal = nextStep ? byId.get(nextStep.id)?.goal : undefined;
    const lines = needsBridge ? [...toldLines, nextStepLine({ ...nextStep!, text: { goal: nextGoal && !/\d{3,}/u.test(nextGoal) ? nextGoal : undefined } }, bridgeMap && bridgeMap.id !== map.id ? String(bridgeMap.name ?? "").trim() : undefined)] : toldLines;
    // 고르기(choice): 고른 것마다 깃발 — 엔딩 직전에 그 선택의 결과 한 줄(later)이 달라진다.
    const options = step.kind === "choice" ? (t?.choices ?? []).filter((o) => o?.text?.trim()).slice(0, 4) : [];
    const choice = options.length >= 2 ? { options: options.map((o, i) => ({ text: o.text.trim(), ...(o.lines?.length ? { lines: o.lines } : {}), flag: `${step.id} 선택 ${i + 1}` })) } : undefined;
    if (choice) for (const [i, o] of options.entries()) if (o.later?.trim()) variants.push({ needs: `${step.id} 선택 ${i + 1}`, lines: [o.later.trim()] });
    // 싸우기(battle): 대사 뒤 그 상대와 싸워 이겨야 보상·엔딩이 이어진다 — 마지막 싸움은 보스, 앞 싸움은 중간 보스 세기.
    if (k === lastBattle && finalFoe) foesUsed.delete(finalFoe);
    const troopId = step.kind === "battle" && !code ? foeTroop(run.ctx.project, step.id, who, k === lastBattle, map.id, k, artGaps, foesUsed) : undefined;
    if (troopId) { const bg = applyThemeBackdrop(run.ctx.project, map.id); if (bg.gap) artGaps.push(bg.gap); }
    // 이긴 뒤의 말은 모델이 쓴 것만 — 전투 화면이 승리를 이미 알렸다.
    const battle = troopId ? { troopId, ...(t?.winLines?.length ? { winLines: t.winLines } : {}) } : undefined;
    const foeLook = troopId ? foeGraphic(run.ctx.project, troopId) : undefined;
    // 몬스터 그림으로 선 상대는 이기면 맵에서 사라진다 — 사람 칩으로 선 상대(그림을 못 찾은 사람)는 남아 뒷말을 한다.
    if (battle) base = { ...base, battle: { ...battle, ...(foeLook ? { leaves: true } : {}) }, ...(foeLook ? { graphic: foeLook } : {}) };
    // 두 배로 서는 상대는 그림이 덮는 칸이 모두 트인 자리에 선다(bigFigure.ts) — 벽·가구에 걸쳐 서지 않게. 새로 세우는 자리만 옮긴다.
    if (base.at && Number((foeLook as { scale?: number } | undefined)?.scale ?? 1) >= 2) {
      const stand = bigFigureCell(run.ctx.project, map, base.at, taken.get(map.id) ?? []);
      taken.set(map.id, [...(taken.get(map.id) ?? []), ...bigFigureCells(map, stand)]);
      if (stand.x !== base.at.x || stand.y !== base.at.y) base = { ...base, at: stand };
    }
    // 이 단계에서 소지품에 들어오는 것 — 단계의 종류와 화면 글이 정한다(story/stepHandover). 뒤 자물쇠의 번호를 알려 주는 단계는 번호가 남는 쪽으로.
    const hand = stepHandover(step, t, { last, told: toldCode, leaves: !!foeLook });
    const handed = hand.item;
    const handReward = handed ? { item: handed, ...(hand.note ? { note: hand.note } : {}), ...keptGives(step) } : undefined;
    const codeLocked = clueLearn ? ["번호 자물쇠가 걸려 있다. 번호를 알아야 열 수 있을 것 같다."] : undefined;
    // 모델의 잠김 글은 청사진의 needs 를 보고 쓴 글이다 — 함수가 단서 고리를 끼워 이 단계의 조건을 그 단서로 바꿨으면 쓰지 않는다(조건에서 지은 글만).
    const modelLocked = clueLearn ? undefined : t?.lockedLines?.length ? t.lockedLines : undefined;
    const solvedLines = code && t?.winLines?.some((l) => l.trim()) ? t.winLines.filter((l) => l.trim()) : undefined;
    if (last) {
      // 사람이 마지막 단계면: 대사가 없을 때 «살펴보았다»·엔딩 글을 그 사람 입으로 말하게 하지 않는다 — 할 일 한 줄 서술로 열고, 엔딩 글은 (싸움이 있으면 이긴 뒤) 서술로 붙인다.
      const endLines = t?.lines?.length ? t.lines : code ? ["번호 자물쇠다. 알아낸 번호를 맞춰 보자."] : personal ? lines : [lookLine(step.event), ...closing.slice(0, 1)];
      const closingNarration = personal && !t?.lines?.length && !code && closing.length ? { closeLines: [`(${closing[0]!})`] } : {};
      const locked = modelLocked ?? codeLocked ?? lockedPerson;
      links.push({ ...base, role: "ending", endingId: ending!.id, lines: endLines, ...closingNarration, ...(choice ? { choice } : {}), ...(variants.length ? { variants } : {}), ...(code ? { code, reward: { lines: solvedLines ?? (closing.length ? [closing[0]!] : [SOLVED_LINE]) }, ...(t?.options?.length ? { options: t.options } : {}), ...(t?.wrongLines?.length ? { wrongLines: t.wrongLines } : {}) } : {}), ...(locked ? { lockedLines: locked } : {}) });
    } else if (code) {
      const locked = modelLocked ?? codeLocked;
      // 맞힌 뒤의 글(winLines)은 맞힌 자리에서 나온다 — 물건을 주지 않는 자물쇠가 말없이 풀리지 않게 기본 한 줄.
      const reward = handReward ? { ...handReward, ...(solvedLines ? { lines: [...solvedLines, `『${handed}』${josa(handed!, "을", "를")} 얻었다.`] } : {}) } : { flag: step.gives, ...keptGives(step), lines: solvedLines ?? [SOLVED_LINE] };
      links.push({ ...base, role: "code", code, ...(t?.options?.length ? { options: t.options } : {}), lines: t?.lines ?? ["번호 자물쇠다. 알아낸 번호를 맞춰 보자."], ...(locked ? { lockedLines: locked } : {}), ...(t?.wrongLines?.length ? { wrongLines: t.wrongLines } : {}), ...(t?.doneLines?.length ? { doneLines: t.doneLines } : {}), reward });
    } else {
      // 깃발(알게 된 것·열린 길)은 켜기만 한다 — 깃발 이름으로 «『…』을 알아냈다» 를 말하지 않는다(무엇을 알았는지는 대사가, 다음 할 일은 목표 줄이 알린다).
      const reward = handReward ? { ...handReward, ...(hand.line ? { lines: [hand.line] } : {}) } : { flag: step.gives, ...keptGives(step) };
      links.push({ ...base, role: "pickup", lines, reward, ...(choice ? { choice } : {}), ...(t?.lockedLines?.length ? { lockedLines: t.lockedLines } : lockedPerson ? { lockedLines: lockedPerson } : {}), ...(personal ? (t?.doneLines?.length ? { doneLines: t.doneLines } : battle ? { doneLines: [`(${who}${josa(who!, "은", "는")} 더는 덤비지 않는다.)`] } : choice ? { doneLines: [`(${who}${josa(who!, "과", "와")}는 이미 이야기를 마쳤다.)`] } : {}) : { doneLines: t?.doneLines?.length ? t.doneLines : ["더는 볼 것이 없다."] }) });
    }
    prevGives = handed ?? step.gives;
    ids.push(existing?.id ?? "");
  });

  if (!links.length && sealed.length) for (const mapId of Object.keys(run.ctx.project.maps)) for (const n of dressInteriorExits(run, mapId).notes) sealed.push(n);
  const ownNote = ownText.length ? ` Kept as built (their own fight or shop): ${ownText.join(", ")} — the lines sent for them were not applied; change those with the verb that made them.` : "";
  if (!links.length) return { ok: true, mapIds: [], summary: `${sealed.length ? `${sealed.join(" / ")}. ` : ""}청사진 단계 이벤트가 모두 이미 있다(${kept.join(", ")}) — 다시 짓지 않았다.${ownNote}`, warnings, missingArt: [], calls: [] };
  const built = buildPuzzleChain(run, { mapId: fallbackMap.id, name: bp.title, links });
  if (!built.ok) return { ...built, warnings: [...warnings, ...built.warnings] };

  // 3) 청사진 이름을 실제로 지은 맵·이벤트에 맞춘다(출하 검사가 같은 이름으로 걷는다).
  const eventIds = built.eventIds ?? [];
  // 상점만 들었던 단계 이벤트: 사슬이 다시 쓴 페이지마다 그 상점을 끝에 다시 단다(앞 단계 전의 «아직» 페이지도 — 가게는 처음부터 연다).
  const shopKept: string[] = [];
  links.forEach((_, li) => {
    const k = linkStep[li]!;
    const shop = k >= 0 ? shopOnly.get(steps[k]!.id) : undefined;
    const made = eventIds[li];
    if (!shop?.length || !made) return;
    const ev = run.ctx.project.maps[made.mapId]?.events.find((e) => e.id === made.eventId);
    if (!ev || JSON.stringify(ev.pages ?? []).includes('"kind":"shop"')) return;
    // 단계를 넘기는 페이지(그 단계의 결과를 켜는 페이지)에는 달지 않는다 — 단계 대사 · 고르기 중에 가게 창이 열려 이야기가 멈추지 않게. 그 앞(«아직»)과 뒤(마친 뒤) 페이지에서 판다.
    const gave = built.gives?.[li];
    const advances = (pg: { commands?: unknown[] }) => { const j = JSON.stringify(pg.commands ?? []); return (!!gave?.switchId && j.includes(`"switchId":"${gave.switchId}"`)) || (!!gave?.itemId && j.includes(`"itemId":"${gave.itemId}"`)); };
    const pages = (ev.pages ?? []).map((pg) => (advances(pg) ? pg : { ...pg, commands: [...(pg.commands ?? []), ...(structuredClone(shop) as unknown as NonNullable<typeof pg.commands>)] }));
    if (run.call("upsert_event", { mapId: made.mapId, replacePages: true, event: { id: ev.id, pages } }).ok) shopKept.push(`${steps[k]!.id} ${steps[k]!.event}`);
  });
  if (shopKept.length) warnings.push(`Built the step and kept the shop on it: ${shopKept.join(", ")} — the person sells before and after the step's own talk (not during it).`);
  links.forEach((_, li) => {
    const k = linkStep[li]!;
    if (k < 0) return; // 함수가 덧붙인 단서 고리 — 청사진 단계가 아니다.
    const step = steps[k]!;
    const made = eventIds[li];
    if (!made) return;
    const map = run.ctx.project.maps[made.mapId];
    const ev = map?.events.find((e) => e.id === made.eventId);
    if (map && !mapFor(run.ctx.project, step.place)) step.place = map.name || map.id;
    if (ev && !sameName(String((ev as { name?: string }).name ?? ""), step.event) && ev.id !== step.event) step.event = ev.id;
    // 이 단계가 지어 둔 것을 적는다 — 청사진을 다시 써도 같은 단계가 같은 이벤트·스위치를 물려받는다(blueprintCarry.ts).
    const gave = built.gives?.[li];
    // 넘기는 것이 바뀐 단계(물건 → 깃발 등): 옛 것을 기다리던 문·길의 조건을 새 것으로 옮긴다.
    const moved = step.built ? remapGives(run.ctx.project, step.built, gave) : 0;
    if (moved) warnings.push(`${step.id}: 넘기는 것이 바뀌어 그것을 기다리던 조건 ${moved}개를 새 것으로 옮겼다`);
    step.built = { mapId: made.mapId, eventId: made.eventId, ...(gave?.switchId ? { switchId: gave.switchId } : {}), ...(gave?.itemId ? { itemId: gave.itemId } : {}) };
  });
  let blueprint: GameBlueprint | undefined;
  try { blueprint = normalizeGameBlueprint({ ...bp, steps, retired: undefined }); } catch { blueprint = undefined; }
  if (blueprint) run.ctx.project = { ...run.ctx.project, gameBlueprint: blueprint };
  // 자물쇠 대사가 입력 전에 결과(«입력하자 열렸다»)를 말하면 정답 뒤로 옮기고, 단서 번호와 정답을 맞춘다(codeClues.ts).
  const aligned = alignCodeClues(run.ctx.project);
  run.ctx.project = aligned.project;
  // 자물쇠의 답이 든 goal 은 목표 줄로 쓰지 않는다 — 이름으로 지은 중립 줄이 선다(끝맺음 code-clues 의 codeLeaks 가 남은 것을 마저 고친다).
  const lockCodeList = links.flatMap((l) => (l.code ? [l.code] : []));
  const leaked = steps.filter((st) => { const goal = byId.get(st.id)?.goal; return !!goal && lockCodeList.some((c) => goal.includes(c)); }).map((st) => st.id);
  // 목표 줄은 «누구를 · 어디서» 를 말한다 — 앞 단계와 다른 맵에 있는 단계는 그 맵 이름을 문장에 싣는다(필드 안내를 끈 게임은 「어디」 꼬리가 보이지 않는다).
  const placeOf = (i: number): string | undefined => {
    const here = mapFor(run.ctx.project, steps[i]!.place);
    const from = i > 0 ? mapFor(run.ctx.project, steps[i - 1]!.place) : run.ctx.project.maps[run.ctx.project.startMapId];
    return here && here.id !== from?.id ? String(here.name ?? "").trim() || undefined : undefined;
  };
  const objectiveNotes = stepObjectives(run, steps.map((st, i) => stepGoalAt({ ...st, text: { goal: leaked.includes(st.id) ? undefined : byId.get(st.id)?.goal } }, placeOf(i))), links.map((l, li) => ({ step: linkStep[li]!, name: l.name ?? "", made: eventIds[li] })));
  const roles = links.map((l, i) => `${linkStep[i]! < 0 ? `(단서) ${l.name}` : `${steps[linkStep[i]!]!.id} ${steps[linkStep[i]!]!.event}`}(${l.role}${l.code ? ` 번호 ${l.code}` : ""}${l.needs ? ` ← ${l.needs}` : l.needsCondition ? " ← 앞 단계 이벤트가 켜는 것" : ""})`).join(" → ");
  return { ...built, ...(blueprint ? { blueprint } : {}), warnings: [...warnings, ...built.warnings], missingArt: [...new Set([...built.missingArt, ...artGaps])], summary: `${sealed.length ? `${sealed.join(" / ")}. ` : ""}청사진 경로를 지었다: ${kept.length ? `(그대로 둔 단계: ${kept.join(", ")}) ` : ""}${roles} → 엔딩 「${ending!.name ?? ending!.id}」(${ending!.id}). ${built.summary}${objectiveNotes.length ? ` 목표 줄: ${objectiveNotes.join(" / ")}` : ""}${bridged.length ? ` The lines of ${bridged.join(", ")} did not say who or where next, so one narration line was added after them («(이제 …)» — the next step's objective). To replace it, send that step's lines again with a last line in the person's own voice that names the next person or place.` : ""}${leaked.length ? ` The goal of ${leaked.join(", ")} gave away a lock's code — the objective line was written without it (the player reads the code from the clue). Keep codes out of goal and lockedLines.` : ""}${ownNote}` };
}

/** 이벤트 페이지들에 든 상점 명령(같은 것은 한 번). */
function shopCommandsOf(ev: GameEvent): Obj[] {
  const out: Obj[] = [];
  for (const page of ev.pages ?? []) walk(page.commands, (c) => { if (c.kind === "shop" && !out.some((o) => JSON.stringify(o) === JSON.stringify(c))) out.push(structuredClone(c)); });
  return out.slice(0, 1);
}
