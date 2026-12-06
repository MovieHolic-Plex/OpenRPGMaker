// 읽기·묻기 동사 — read_specs · room_parts · inspect · restore_event · ask_user · ask_helpers.
import type { PiToolShape } from "@/ai/piAgent/toolAdapter";
import { READABLE_SPEC_KINDS } from "../../prompt/placeSpecs";
import { HAND_INTERIOR_TILESET_ID } from "@/editor/handInterior/builder";
import { createBuildRun } from "../../shared/buildRun";
import { builderFor } from "../../place/builders";
import { summarizeChecks } from "../../judge/machineChecks";
import type { PlaceSpec } from "../../shared/types";
import { HELPER_LIMITS, runHelperJobs, type HelperJob } from "../../shared/helpers";
import { restoreEventFromBefore } from "../../story/restoreEvent";
import { roomParts, tableParts, SHAPE_EXAMPLES } from "../../place/roomParts";
import { effectiveSpec, interiorTilesetFor } from "../../place/interiorCatalog";
import { ROOM_IDEA_RULE, roomIdeasFor } from "../../place/roomIdeas";
import { summarizeMapEntrances } from "../../place/doorHouse";
import { isPassable } from "@/project/collision";
import type { GameMap, Project } from "@/project/types";
import { text, see, withImages } from "../support";
import type { VerbContext } from "../context";

/** 브라우저 환경에서 1x 맵 이미지 위에 5칸 좌표 눈금 · 통행불가 틴트 · 기존 출입구(E)/NPC(P) 박스 오버레이를 그린다(LLM이 메타 없는 대형 문·통로의 정확한 좌표·폭을 육안으로 읽을 수 있게). */
async function annotateInspectGrid(dataUrl: string, project: Project, map: GameMap): Promise<string> {
  if (typeof document === "undefined" || typeof Image === "undefined") return dataUrl;
  const img = await new Promise<HTMLImageElement | null>((resolve) => {
    const el = new Image();
    el.onload = () => resolve(el);
    el.onerror = () => resolve(null);
    el.src = dataUrl;
  });
  if (!img || !img.width || !img.height) return dataUrl;
  const tile = Math.max(8, Math.round(img.width / Math.max(1, map.width)));
  const scale = map.width * tile * 2 <= 1400 && map.height * tile * 2 <= 1400 ? 2 : 1;
  const cell = tile * scale;
  const margin = 18;
  const topPad = Math.max(0, img.height - map.height * tile) * scale;
  const canvas = document.createElement("canvas");
  canvas.width = margin + img.width * scale;
  canvas.height = margin + img.height * scale;
  const ctx = canvas.getContext("2d");
  if (!ctx) return dataUrl;
  ctx.fillStyle = "#16181f";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(img, margin, margin, img.width * scale, img.height * scale);

  // 통행 불가 칸 옅은 붉은 음영(문·벽·나무와 통행 바닥을 시각적으로 구분)
  ctx.fillStyle = "rgba(255, 45, 45, 0.18)";
  for (let y = 0; y < map.height; y++) {
    for (let x = 0; x < map.width; x++) {
      if (!isPassable(project, map, x, y)) {
        ctx.fillRect(margin + x * cell, margin + topPad + y * cell, cell, cell);
      }
    }
  }

  // 1칸 미세 눈금 + 5칸 주 눈금 + 좌표 숫자
  ctx.strokeStyle = "rgba(255, 255, 255, 0.12)";
  ctx.lineWidth = 1;
  for (let x = 0; x <= map.width; x++) {
    ctx.beginPath();
    ctx.moveTo(margin + x * cell + 0.5, margin + topPad);
    ctx.lineTo(margin + x * cell + 0.5, canvas.height);
    ctx.stroke();
  }
  for (let y = 0; y <= map.height; y++) {
    ctx.beginPath();
    ctx.moveTo(margin, margin + topPad + y * cell + 0.5);
    ctx.lineTo(canvas.width, margin + topPad + y * cell + 0.5);
    ctx.stroke();
  }
  ctx.strokeStyle = "rgba(255, 255, 255, 0.45)";
  ctx.fillStyle = "#e6ebf5";
  ctx.font = "bold 11px monospace";
  ctx.textBaseline = "top";
  for (let x = 0; x < map.width; x += 5) {
    ctx.beginPath();
    ctx.moveTo(margin + x * cell + 0.5, margin);
    ctx.lineTo(margin + x * cell + 0.5, canvas.height);
    ctx.stroke();
    ctx.fillText(String(x), margin + x * cell + 2, 3);
  }
  for (let y = 0; y < map.height; y += 5) {
    const py = margin + topPad + y * cell;
    ctx.beginPath();
    ctx.moveTo(margin, py + 0.5);
    ctx.lineTo(canvas.width, py + 0.5);
    ctx.stroke();
    ctx.fillText(String(y), 2, py + 2);
  }

  // 기존 이동 이벤트(파랑 E) · NPC(노랑 P) 표시
  for (const ev of map.events ?? []) {
    const isTr = JSON.stringify(ev.pages ?? ev.commands ?? []).includes('"kind":"transfer"');
    const px = margin + ev.x * cell, py = margin + topPad + ev.y * cell;
    ctx.strokeStyle = isTr ? "#3b82f6" : "#facc15";
    ctx.lineWidth = 2;
    ctx.strokeRect(px + 1, py + 1, cell - 2, cell - 2);
    ctx.fillStyle = isTr ? "#3b82f6" : "#facc15";
    ctx.fillRect(px, Math.max(margin, py - 12), 12, 12);
    ctx.fillStyle = "#0b0d12";
    ctx.font = "bold 10px monospace";
    ctx.fillText(isTr ? "E" : "P", px + 2, Math.max(margin, py - 11));
  }
  return canvas.toDataURL("image/png");
}

/** createV2Tools 에서 뗀 것 — readSpecs · refPictures · roomPartsVerb · inspect · restoreEvent · askUser · askHelpers. (readVerbs) */
export function readVerbs(c: VerbContext) {
  const { env, session, task, showSpecs, withSpecText } = c;
  const readSpecs: PiToolShape = {
    name: "read_specs", label: "장소 카드 읽기", concurrency: "shared",
    description: "Read specs that are not in your prompt. interior = inns, shops, studies, jails, houses inside (with the interior chipset catalog); village; dungeon (also caves); street (modern Japan/Korea streets and houses); people (NPCs); scene (two-choice dialogue scene: romance, confession); world_map (overworld concept). Read the kinds you will build, once, before the first build call of that kind.",
    parameters: { type: "object", properties: { names: { type: "array", items: { type: "string", enum: [...READABLE_SPEC_KINDS, "all"] } } }, required: ["names"], additionalProperties: false },
    async execute(_id, params) {
      const asked = ((params as { names?: unknown })?.names ?? []) as unknown[];
      const kinds = asked.includes("all") ? [...READABLE_SPEC_KINDS] : READABLE_SPEC_KINDS.filter((k) => asked.includes(k));
      if (!kinds.length) return text({ ok: false, summary: `Pass names from: ${READABLE_SPEC_KINDS.join(", ")} (or all).` });
      return withSpecText({ ok: true, summary: `Specs for ${kinds.join(", ")} follow — use them in your build calls.` }, showSpecs(kinds));
    },
  };
  // ───── room_parts: 방을 직접 설계하기 전에 보는 재료(기물 이름표 + 손 견본 배치 요약·그림). 읽기만 한다 ─────
  const refPictures = new Map<string, string>();
  const roomPartsVerb: PiToolShape = {
    name: "room_parts", label: "방 재료 보기", concurrency: "shared",
    description: "Call before designing a hand-pixel interior room yourself (make_place zones[].design). Returns the chipset part labels for that use (id, size, where it goes), floor/wall/rug ids, a summary of sample layouts for the same use, and reference rooms players liked (structure summaries + a 1x picture: several rooms, stairs, side rooms, one big landmark per room). Borrow structure, not the plan — a plan that matches a reference's room count, sizes and positions is sent back. Compose rooms, connections, groups and spots fresh for the request.",
    parameters: { type: "object", properties: { purpose: { type: "string", description: "room use — e.g. 서재 study, 마법사의 서재 wizard's study, 침실 bedroom" }, query: { type: "string", description: "(optional) more part words to look up" } }, required: ["purpose"] },
    async execute(_id, params) {
      const p = params as { purpose: string; query?: string };
      // 글은 가볍게(기본 slim): 기물 40줄·모양 예 하나 — 2026-10-30 서재 시험에서 결과 글 1.2~1.3만 자 뒤 flash 가 도구 호출을 글로 쓰거나 «I'm having a hard time»으로 멈췄다.
      // 더 필요한 기물은 query 로 다시 묻는다.
      const slim = (env.roomPartsText ?? "slim") === "slim";
      // 어느 표로 답하나는 한 규칙(interiorTilesetFor) — 목록 카드·find_pieces·칸 배치 빌더와 같다. v5 가 아닌 표(버들항 …)면 그 표의 낱말만 낸다.
      const table = interiorTilesetFor(env.ctx.project, env.ctx.currentMapId);
      const tableSpec = table && table.id !== HAND_INTERIOR_TILESET_ID ? effectiveSpec(table) : undefined;
      if (table && tableSpec) return text({ ok: true, ...tableParts(table, tableSpec, String(p.purpose ?? ""), p.query, slim ? 40 : 90) });
      const full = roomParts(env.ctx.project, String(p.purpose ?? ""), p.query, undefined, slim ? 40 : 90);
      if (!full) return text({ ok: false, summary: "손 도트 실내 칩셋이 이 프로젝트에 없다" });
      const plans = roomIdeasFor(`${p.purpose ?? ""} ${p.query ?? ""}`, 3, `${String(env.request.projectKey ?? "")}|${session.nonce}`).map((x) => ({ id: x.id, structure: x.idea }));
      const out = slim ? { ...full, references: full.references.slice(0, 2), referenceIds: full.referenceIds.slice(0, 2), shapeExamples: full.shapeExamples.slice(0, 1), more: "Only the 40 part lines that fit this use are shown — call again with words in query to look up more. One shape example as text; the other shapes are in the picture." } : full;
      const result = text({ ok: true, ...out, referenceRooms: plans, how: "One room: zones:[{kind, purpose, design:{shape, corner?, w, h, door, floor, wall, areas?:[{name, purpose, focal, visit}], groups:[{name, area?, at, pos?, rug?, items:[{id, dx?, dy?, count?}]}]}}]. Several rooms (what the reference rooms players liked do — see referenceRooms and the picture): one zone per room, each with id, x, y (rough top-left cell), design (w, h, groups), landmark (one part id from its groups that the room is built around — big multi-cell parts are welcome), optional stairs:\"up\"|\"down\" and role (main · side · corridor); plus connections:[{a, b, type:\"door\"|\"open\"}] and entrance (the southernmost room; the exit is in its south wall). One map can hold several rooms even when the request asks for one place. You choose how many rooms, their sizes, rough positions and connections; the function only snaps neighbours to a one-cell wall, carves the doors and checks reachability, and rejects impossible geometry with a fixed call. Groups are everything placed (the function adds nothing; it fixes only name matching, overlap, chair facing, the aisle in front of doors and reachability). Part coordinates: the floor's top-left is 0,0; hangings use y -2. Wall furniture and hangings stand under the north wall (also under a lowered north wall)." });
      // 그림: 구성 아이디어(사용자가 실내 기준으로 고른 assistant-rooms-2 방 — 동선·초점·묶음만 보고 베끼지 않는다) + 모양 예시(shapeExamples 를 지금 빌더로 지은 것).
      // 옛 사람 견본 그림(견본을 지어 찍은 것)은 더 보여 주지 않는다 — 2026-10-29 감사에서 모델이 그 서재를 그대로 옮겨 방탈출 방이 다 같아졌다.
      // 기본은 한 장으로 합쳐 싣는다(env.roomPartsPictures): 2026-10-30 서재 3d 에서 그림 8장·글 1.3만 자 결과 뒤 Gemini 계열이 짓지 못한 판이 늘었다(인계 handoff-study.md).
      const mode = env.roomPartsPictures ?? "one";
      const panels: { label: string; url: string }[] = [];
      if (mode !== "none" && env.readPublicAsset) for (const idea of roomIdeasFor(`${p.purpose ?? ""} ${p.query ?? ""}`, 3, `${String(env.request.projectKey ?? "")}|${session.nonce}`)) {
        const key = `idea:${idea.id}`;
        let url = refPictures.get(key);
        if (!url) { try { url = await env.readPublicAsset(idea.file); } catch { url = undefined; } if (url) refPictures.set(key, url); }
        if (url) panels.push({ label: `reference room ${idea.id}`, url });
      }
      if (mode !== "none" && env.render && out.tileset === HAND_INTERIOR_TILESET_ID) for (const ex of SHAPE_EXAMPLES) {
        const key = `shape:${ex.shape}`;
        let url = refPictures.get(key);
        if (!url) {
          const scratch = { project: env.ctx.project, currentMapId: env.ctx.currentMapId, assistantRun: true } as typeof env.ctx;
          const sp = { name: `모양 예시 ${ex.ko}`, type: "interior", hints: { newMap: true }, zones: ex.zones.map((z) => ({ ...z })) } as unknown as PlaceSpec;
          const built = builderFor(sp)?.build(createBuildRun(scratch), sp);
          const mapId = built?.ok ? built.mapIds[0] : undefined;
          const m = mapId ? scratch.project.maps[mapId] : undefined;
          if (m && mapId) {
            const keep = env.ctx.project;
            try { env.ctx.project = scratch.project; url = await env.render(mapId, 0, 0, m.width, m.height); } catch { url = undefined; } finally { env.ctx.project = keep; }
            if (url) refPictures.set(key, url);
          }
        }
        if (url) panels.push({ label: `shape ${ex.shape} example (built from shapeExamples)`, url });
      }
      const img = (url: string) => ({ type: "image" as const, mimeType: "image/png", data: url.slice(url.indexOf(",") + 1) });
      if (panels.length && mode === "each") for (const x of panels) { result.content.push({ type: "text", text: `${x.label} (1x):` }); result.content.push(img(x.url)); }
      else if (panels.length && mode === "one") {
        const sheet = env.combinePictures ? await env.combinePictures(panels.map((x) => x.url)).catch(() => undefined) : undefined;
        const first = sheet ?? panels[0]!.url;
        const shown = sheet ? panels : panels.slice(0, 1);
        result.content.push({ type: "text", text: `One picture (1x, ${shown.length} panels from the top left): ${shown.map((x, i) => `${i + 1}) ${x.label}`).join(" / ")}. ${ROOM_IDEA_RULE}` });
        result.content.push(img(first));
      }
      return result;
    },
  };
  const inspect: PiToolShape = {
    name: "inspect", label: "맵 보기", concurrency: "shared",
    description: "Look at one map's 1x picture, machine checks, exact building doors / room exits / edge roads / existing transfers, and event list (no critic). Use it to read real door/exit coordinates before create_transfer_pair or event edits.",
    parameters: { type: "object", properties: { mapId: { type: "string" } } },
    async execute(_id, params) {
      const mapId = (params as { mapId?: string }).mapId ?? env.ctx.currentMapId ?? env.ctx.project.startMapId;
      const map = env.ctx.project.maps[mapId];
      if (!map) return text({ ok: false, summary: `맵 ${mapId} 이 없다` });
      const rawSeen = await see(env, session, task, "content", [mapId], undefined, false);
      const seen = rawSeen.images.length > 0
        ? { ...rawSeen, images: [{ ...rawSeen.images[0]!, dataUrl: await annotateInspectGrid(rawSeen.images[0]!.dataUrl, env.ctx.project, map) }, ...rawSeen.images.slice(1)] }
        : rawSeen;
      const entrances = summarizeMapEntrances(env.ctx.project, map);
      const transferById = new Map((entrances.transfers ?? []).map((t) => [t.id, t]));
      const events = (map.events ?? []).slice(0, 30).map((e) => {
        const tr = transferById.get(e.id);
        const p0 = e.pages?.[0];
        const trig = String((p0?.trigger ?? e.trigger)?.kind ?? "action");
        const tag = tr ? ` [transfer→${tr.toMapName}(${tr.toMapId})@${tr.to[0]},${tr.to[1]}${tr.locked ? " locked" : ""}]`
          : p0?.graphic?.sprite || p0?.graphic?.appearanceId ? ` [${trig}]`
            : ` [${trig}]`;
        return `${e.id} ${e.name ?? ""}(${e.x},${e.y})${tag}`;
      });
      return withImages({ ok: true, map: { id: map.id, name: map.name, tileset: map.tilesetId, size: `${map.width}×${map.height}` }, record: session.placeOf(mapId)?.spec, entrances, machineChecks: summarizeChecks(seen.checks), events }, seen, 1);
    },
  };
  const restoreEvent: PiToolShape = {
    name: "restore_event", label: "이벤트 되살리기", concurrency: "exclusive",
    description: "Restore an event that existed before this request exactly as it was (pages, conditions, switches, art, original lines) — to undo a deletion or overwrite. Do not rewrite it from memory with upsert_event (names and conditions drift). eventId is an id or a name.",
    parameters: { type: "object", properties: { eventId: { type: "string" }, mapId: { type: "string" } }, required: ["eventId"] },
    async execute(_id, params) {
      const p = params as { eventId: string; mapId?: string };
      const result = restoreEventFromBefore(env.request.project, env.ctx.project, String(p.eventId ?? ""), p.mapId);
      if (result.ok) await env.checkpoint("restore_event");
      return text({ ...result, ...(result.ok ? { next: "get_event 로 읽어 확인하고, 보고에는 「요청 전 그대로 되살렸다」고 쓴다." } : {}) });
    },
  };
  const askUser: PiToolShape = {
    name: "ask_user", label: "사용자에게 묻기", concurrency: "shared",
    description: "Ask only when the request truly splits two or more ways and a wrong pick means rebuilding. After calling, do not build; end the turn with the question.",
    parameters: { type: "object", properties: { question: { type: "string" }, choices: { type: "array", items: { type: "string" } } }, required: ["question"] },
    async execute(_id, params) {
      const p = params as { question: string; choices?: string[] };
      // 아직 아무것도 안 바꿨으면 한 번은 되돌려 보낸다 — 「다리가 없어 어디에?」처럼 고칠 수 있는 빈칸은 가장 그럴듯하게 지어 보고하는 편이 낫다(2026-10-24 g2-toll).
      if (!session.askBounced && JSON.stringify(env.ctx.project.maps) === JSON.stringify(env.request.project.maps) && JSON.stringify(env.ctx.project.database) === JSON.stringify(env.request.project.database)) {
        session.askBounced = true;
        return text({ ok: false, summary: "아직 아무것도 짓지 않았다. 요청이 가리키는 자리·물건이 맵에 없으면 묻지 말고 가장 그럴듯한 자리에 만들어(덧그리기·make_place·add_people) 짓고, 보고에 「~가 없어 ~로 정했다」고 쓴다. 그래도 정말 두 갈래로 갈려 잘못 고르면 다시 지어야 하는 경우에만 다시 ask_user 를 부른다." });
      }
      session.questions.push(p.question);
      return text({ ok: true, summary: "질문을 기록했다. 지금 응답 끝에 이 질문(과 고를 거리)을 그대로 쓰고 턴을 끝낸다.", question: p.question, choices: p.choices ?? [] });
    },
  };
  // 잔일 일꾼 — 주 모델이 계획·검수하고, 틀이 정해진 글 일은 잔일 모델(assistantRoles.smol, 예: Flash)이 나눠 한다. 일꾼은 도구가 없다(읽기·쓰기 없음).
  const askHelpers: PiToolShape = {
    name: "ask_helpers", label: "잔일 맡기기", concurrency: "shared",
    description: `Hand short, fixed-format text jobs to a cheap worker model in bulk (${HELPER_LIMITS.parallel} at a time, at most ${HELPER_LIMITS.jobs}). E.g. draft lines for several NPCs, name candidates, item/skill descriptions, summaries of long scripts, polishing speech style. Workers cannot see the project — put the needed characters, scenes and speech style in context. With fields (+count) it checks and returns JSON with those keys. Results are drafts: check them and put them in yourself with write tools (add_people, add_event, upsert_* etc.). Do not hand off building or fixing maps and events, or anything that needs judgment.`,
    parameters: { type: "object", properties: { jobs: { type: "array", maxItems: HELPER_LIMITS.jobs, items: { type: "object", properties: {
      id: { type: "string", description: "name to tell results apart (e.g. npc_baker)" },
      task: { type: "string", description: "the job in one or two sentences" },
      context: { type: "string", description: "material the worker sees (character notes, scene, speech examples). It cannot see the project, so put everything needed here" },
      fields: { type: "array", items: { type: "string" }, description: "keys to receive as JSON (e.g. [\"speaker\",\"line\"])" },
      count: { type: "integer", description: "how many fields-shaped objects to receive (as an array)" },
    }, required: ["task"] } } }, required: ["jobs"] },
    async execute(_id, params, signal) {
      const jobs = ((params as { jobs?: HelperJob[] }).jobs ?? []).filter(Boolean);
      if (!jobs.length) return text({ ok: false, summary: "jobs 가 비었다" });
      const smol = env.request.assistantRoles?.smol;
      const usable = smol && smol !== "off" && env.roleChat && (smol.provider.startsWith("local-cli:") || env.keyedProviders?.has(smol.provider));
      const chat = usable ? (messages: readonly unknown[], s?: AbortSignal) => env.roleChat!(smol, messages, s) : env.sideChat;
      const model = usable ? `${smol.provider}/${smol.model}` : "주 모델(잔일 칸이 비었거나 그 계정 키가 없음)";
      env.emit({ type: "execution_status", name: "v2.helpers", ok: true, summary: `잔일 ${Math.min(jobs.length, HELPER_LIMITS.jobs)}개를 일꾼(${model})에게 맡기는 중` });
      const results = await runHelperJobs(jobs, chat, signal ?? env.signal);
      const failed = results.filter((r) => !r.ok).length;
      env.emit({ type: "execution_status", name: "v2.helpers", ok: failed === 0, summary: `잔일 ${results.length}개 끝(실패 ${failed}) · ${model}`, data: { model, jobs: results.map((r) => ({ id: r.id, ok: r.ok, ms: r.ms, ...(r.problem ? { problem: r.problem } : {}) })) } });
      return text({ ok: failed < results.length, summary: `잔일 ${results.length}개 중 ${results.length - failed}개 받음${jobs.length > HELPER_LIMITS.jobs ? ` (앞 ${HELPER_LIMITS.jobs}개만)` : ""}`, model, results, next: "초안이다 — 맞는지 보고 쓰기 도구로 직접 넣는다. 실패한 일은 고쳐 다시 맡기거나 직접 쓴다." });
    },
  };
  return { readSpecs, roomPartsVerb, inspect, restoreEvent, askUser, askHelpers };
}
