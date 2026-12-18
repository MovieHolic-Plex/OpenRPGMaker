// 조수 v2 «게임 요소» — 퀘스트·아이템·상점·전투·파티·스위치처럼 맵이 아닌 요청.
//
// 왜(2026-10-23 게임 요소 비교 40): v2 동사(make_place·add_people·add_event·add_scene)는 장소·사람·연출만 다뤄서
// 「심부름 퀘스트」「새 무기를 상점에서」「보스 전투 뒤 감사」를 옮길 길이 없었다. 이 층은 이미 검증된 v1 결정론 도구를
// 그대로 내놓는다(스키마·검증·저장 계약이 v1 과 같다). 요청에 게임 낱말이 있을 때만 싣는다 — 맵 요청의 첫 턴을 무겁게 하지 않는다.
import { createPiToolset, type PiToolShape } from "@/ai/piAgent/toolAdapter";
import { getTool } from "@/editor/tools/toolRegistry";
import type { PiAssistantV2Env } from "./shared/env";
import { englishFailureLine } from "./loop/failureText";
import { withForestRouteBrief } from "./prompt/forestBrief";
import { v2ToolPool } from "./request/toolGroups";
import { classifyRequest } from "./request/intent";
import { gameVariation } from "./request/world";

/** 게임 도구 묶음 — 실행 기록은 v1 경로와 같은 onCall(env.record)로 남는다. */
/** pool:true 면 이 요청의 도구에 v2ToolPool 전부를 더한다(필요할 때 싣는 도구도 같은 감싸개를 지나게). */
export function createGameTools(env: PiAssistantV2Env, task = "", options: { readonly pool?: boolean; readonly onlyNames?: readonly string[] } = {}): PiToolShape[] {
  // 도구 묶음은 요청 글과 프로젝트를 같이 본 기록에서 읽는다(게임 하나를 잇는 «계속» 은 글에 게임 낱말이 없어도 게임 도구를 받는다).
  // 변주 카드 구조 축이 이름 댄 도구(decks.ts AxisOption.tools)도 묶음에 넣는다 — toolExposure 가 처음부터 싣게 고정해도 묶음에 없으면 세션에 없다
  // (2026-11-26 variant-remeasure after5 r1: «정체를 알아 갈수록 장소의 뜻이 바뀐다» 카드인데 stage_map_reveal 이 v2 풀 밖이라 «이 세션에 없음» 으로 막혔다).
  const structure = gameVariation(env.ctx.project, env.request.projectKey ? String(env.request.projectKey) : undefined, task).variation?.structure?.tools ?? [];
  const names = options.onlyNames
    ? [...new Set(options.onlyNames)].filter((name) => getTool(name))
    : [...new Set([...classifyRequest(task, env.ctx.project).tools.extra, ...structure, ...(options.pool ? v2ToolPool() : [])])].filter((name) => getTool(name));
  return withSpatialDesignMapDefault(withActorLookRetry(withItemUtilityCleanup(withTransferRelocation(withForestRouteBrief(withEncounterRateRequired(withPictureSearchBudget(createPiToolset(env.ctx, { ...(env.toolsetOptions ?? {}), toolNames: names, onCall: env.record }))), () => env.ctx.project, env.record)))), () => env.ctx.currentMapId ?? env.ctx.project.startMapId);
}

/** list_spatial_designs / list_tileset_objects 에 mapId 를 안 줬을 때 현재 보는 맵 id 를 채워 반복 누락 오류를 막는다. */
function withSpatialDesignMapDefault(tools: PiToolShape[], getMapId: () => string | undefined): PiToolShape[] {
  return tools.map((tool) => tool.name !== "list_spatial_designs" && tool.name !== "list_tileset_objects" ? tool : {
    ...tool,
    async execute(id, params, signal) {
      const args = (params && typeof params === "object" && !Array.isArray(params) ? params : {}) as Record<string, unknown>;
      const fallbackMapId = args.mapId === undefined ? getMapId() : undefined;
      return tool.execute(id, (fallbackMapId ? { ...args, mapId: fallbackMapId } : params) as typeof params, signal);
    },
  });
}

/** 빈 문자열 escapeTo 또는 1 미만 repelSteps 만 제거한다(이름/설명 키워드 추측 휴리스틱 제거). */
function withItemUtilityCleanup(tools: PiToolShape[]): PiToolShape[] {
  return tools.map((tool) => tool.name !== "upsert_item" ? tool : { ...tool, async execute(id, params, signal) {
    if (!params || typeof params !== "object") return tool.execute(id, params, signal);
    const args = structuredClone(params) as Record<string, unknown>;
    if (args.item && typeof args.item === "object") {
      const it = args.item as Record<string, unknown>;
      if (it.escapeTo === "") delete it.escapeTo;
      if (it.repelSteps !== undefined && !(Number(it.repelSteps) >= 1)) { delete it.repelSteps; delete it.repelBelowLead; }
    }
    return tool.execute(id, args as typeof params, signal);
  } });
}

/** upsert_actor 가 캐릭터 칩 관문에 걸리면 칩 칸만 빼고 한 번 더 불러 나머지 필드를 저장한다. */
const LOOK_GATE_TEXT = "캐릭터 그림 선택을 되돌렸습니다";
function extractCharsetId(text: string): string | undefined {
  const start = text.indexOf("(charset:");
  if (start < 0) return undefined;
  const end = text.indexOf(")", start + 1);
  return end > start + 1 ? text.slice(start + 1, end) : undefined;
}
function withActorLookRetry(tools: PiToolShape[]): PiToolShape[] {
  return tools.map((tool) => tool.name !== "upsert_actor" ? tool : { ...tool, async execute(id, params, signal) {
    const args = (params && typeof params === "object" ? params : {}) as Record<string, unknown>;
    let why: string | undefined;
    try {
      const result = await tool.execute(id, params, signal);
      const body = (result.content.find((c) => c.type === "text") as { text?: string } | undefined)?.text ?? "";
      if (!body.includes(LOOK_GATE_TEXT)) return result;
      why = body;
    } catch (error) {
      why = error instanceof Error ? error.message : String(error);
      if (!why.includes(LOOK_GATE_TEXT)) throw error;
    }
    const nested = args.actor && typeof args.actor === "object" && !Array.isArray(args.actor);
    const actor = (nested ? args.actor : args) as Record<string, unknown>;
    if (signal?.aborted || (actor.characterResourceId === undefined && actor.characterIndex === undefined)) throw new Error(why);
    const { characterResourceId: sheet, characterIndex: slot, ...rest } = actor;
    const chip = extractCharsetId(why) ?? `${String(sheet ?? "")}:${String(slot ?? 0)}`;
    const retryArgs = nested ? { ...args, actor: rest } : rest;
    const second = await tool.execute(id, retryArgs as typeof params, signal);
    const note = `[Look not changed] The walking chip ${chip} was not picked from a list_npc_graphics result you have seen, so it was left out; everything else in this call was saved. `
      + `To change the look: list_npc_graphics{query:'<look>'} → upsert_actor{id:'${String(actor.id ?? "<id>")}', characterResourceId:'<sheet>', characterIndex:<slot>} using a selectionId charset:<sheet>:<slot> from that result. Do not resend the same chip.`;
    return { ...second, content: [...second.content, { type: "text", text: note }] };
  } });
}

/**
 * 문 칸(doorAt)을 단 create_transfer_pair 가 문앞 막힘·어긋남으로 거절되면 doorAt 을 빼고 한 번 더 부른다.
 */
export function withTransferRelocation(tools: PiToolShape[]): PiToolShape[] {
  type End = { mapId?: string; x?: number; y?: number; doorAt?: { x: number; y: number } };
  const failed = (result: Awaited<ReturnType<PiToolShape["execute"]>>): string | undefined => {
    const first = result.content.find((c) => c.type === "text") as { text?: string } | undefined;
    const body = first?.text ?? "";
    let ok = true;
    try { ok = (JSON.parse(body) as { ok?: unknown }).ok !== false; } catch { ok = !body.includes("실행 실패"); }
    return ok ? undefined : body;
  };
  return tools.map((tool) => tool.name !== "create_transfer_pair" ? tool : {
    ...tool,
    async execute(id, params, signal) {
      const args = (params && typeof params === "object" ? params : {}) as { a?: End; b?: End } & Record<string, unknown>;
      let result: Awaited<ReturnType<PiToolShape["execute"]>>;
      let why: string | undefined;
      try { result = await tool.execute(id, params, signal); why = failed(result); }
      catch (error) { why = error instanceof Error ? error.message : String(error); result = { content: [{ type: "text", text: JSON.stringify({ ok: false, summary: why }) }] } as Awaited<ReturnType<PiToolShape["execute"]>>; }
      const withDoor = (["a", "b"] as const).filter((k) => args[k]?.doorAt);
      if (!why || signal?.aborted || !withDoor.length) return result;
      const isDoorFailure = why.includes("doorAt") || why.includes("안전한 출입구를 만들 수 없습니다") || why.includes("봉쇄") || why.includes("겹칩니다");
      if (!isDoorFailure) return result;
      const onlyA = why.includes("A:") && !why.includes("B:");
      const onlyB = why.includes("B:") && !why.includes("A:");
      const sides = onlyA ? (["a"] as const) : onlyB ? (["b"] as const) : withDoor;
      const tries = [sides.filter((k) => args[k]?.doorAt), withDoor].filter((t, i, all) => t.length && (i === 0 || t.join() !== all[0]!.join()));
      let second: Awaited<ReturnType<PiToolShape["execute"]>> | undefined;
      let drop: string[] = [];
      for (const t of tries) {
        const retry: Record<string, unknown> = { ...args };
        for (const k of t) { const { doorAt: _d, ...rest } = args[k as "a" | "b"]!; retry[k] = rest; }
        try { const r = await tool.execute(id, retry, signal); if (!failed(r)) { second = r; drop = t; break; } } catch { /* 다음 시도 */ }
      }
      if (!second) return result;
      const note = `[Relocated and linked] The first request was refused (${englishFailureLine(why, 220)}) — called again without doorAt (the door cell) on end ${drop.map((k) => k.toUpperCase()).join("+")}, and linked at the nearest walkable cell (the new cell is in the result above). If you need a door picture, stamp it there with stamp_object.`;
      return { ...second, content: [...second.content, { type: "text", text: note }] } as Awaited<ReturnType<PiToolShape["execute"]>>;
    },
  });
}

/**
 * 무작위 조우 발생률은 모델이 정한다(2026-11-30 하네스 걷기 — 요청 낱말로 0 을 덮어쓰던 withEncountersOnlyWhenAsked 를 지웠다).
 * 편집기 도구는 encounterRate 를 빼면 기본 발생률로 올린다 — 조수에게는 이 칸을 필수로 내놓아 «켤지·얼마나» 를 호출마다 적게 한다.
 * (2026-10-25 판정 J55: 시키지 않은 조우표가 기본 발생률로 켜져 회복 수단 없는 파티가 길에서 전멸했다 — 그래서 빈칸 기본값에 기대지 않는다.)
 */
const ENCOUNTER_RATE_TOOLS: ReadonlySet<string> = new Set(["set_encounter_table", "make_hunting_ground"]);
export function withEncounterRateRequired(tools: PiToolShape[]): PiToolShape[] {
  return tools.map((tool) => {
    if (!ENCOUNTER_RATE_TOOLS.has(tool.name)) return tool;
    const params = (tool.parameters ?? {}) as { properties?: Record<string, Record<string, unknown>>; required?: string[] };
    if (!params.properties?.encounterRate) return tool;
    return {
      ...tool,
      parameters: {
        ...params,
        properties: { ...params.properties, encounterRate: { ...params.properties.encounterRate, description: "Random walk encounters, % per step: 0 = off (fights only from visible enemies or events); 6-10 is typical when the game wants random encounters." } },
        required: [...new Set([...(params.required ?? []), "encounterRate"])],
      },
    };
  });
}

/**
 * 그림 찾기 상한(G44, 2026-10-25 장난감 가게): 묶음에 장난감 가게 그림이 없는데 list_resources 를 14번 돌렸다.
 * 그림·배경(picture·backdrop·faceset) 검색이 0개로 끝난 것이 3번이면 더 찾지 않고 «없다»를 분명히 돌려준다 —
 * 사용자에게 그리기/일반 그림 중 고르게 하거나, 가장 가까운 일반 그림을 쓰고 보고에 적으라고 한다.
 */
const PICTURE_SEARCH_MISSES = 3;
function withPictureSearchBudget(tools: PiToolShape[]): PiToolShape[] {
  let misses = 0;
  const tried: string[] = [];
  return tools.map((tool) => tool.name !== "list_resources" ? tool : {
    ...tool,
    async execute(id, params, signal) {
      const args = (params ?? {}) as { kind?: string; query?: string };
      const pictureLike = ["picture", "backdrop", "faceset"].includes(String(args.kind));
      if (pictureLike && misses >= PICTURE_SEARCH_MISSES) {
        const summary = `[Picture search stopped] The picture bundle has no matching picture (already ${misses} searches with 0 results: ${tried.join(", ")}). Not searching again — ` +
          "either (1) ask the user with ask_user, in Korean: «꼭 맞는 그림이 없어요. 새로 그릴까요, 비슷한 일반 그림을 쓸까요?», " +
          "or (2) use the closest general picture you already found (night sky, field, interior…) and write in the report «맞는 그림이 없어 일반 그림을 썼다».";
        return { content: [{ type: "text", text: JSON.stringify({ ok: false, summary }) }] } as Awaited<ReturnType<PiToolShape["execute"]>>;
      }
      const result = await tool.execute(id, params, signal);
      if (pictureLike) {
        const first = result.content.find((c) => c.type === "text") as { text: string } | undefined;
        let count = -1;
        try {
          const parsed = JSON.parse(first?.text ?? "{}") as { data?: { total?: unknown; matches?: unknown[] } };
          if (typeof parsed.data?.total === "number") count = parsed.data.total;
          else if (Array.isArray(parsed.data?.matches)) count = parsed.data.matches.length;
        } catch { /* 글 */ }
        if (count === 0) { misses += 1; tried.push(`${args.kind}:${String(args.query ?? "").slice(0, 30)}`); }
      }
      return result;
    },
  });
}
