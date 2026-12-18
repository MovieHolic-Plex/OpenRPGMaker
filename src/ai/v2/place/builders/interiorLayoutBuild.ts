// 칸 배치(spec.layout)로 손 도트 실내를 짓는다 — 검증(interiorLayout.checkLayout) → build_hand_interior_room(plan·zones·objects·lines·daises·start)
// → 맵 위치 기록(방마다 hand-layout-room·model-designed, 방 그래프 선언·랜드마크, 칸 배치 선언). 함수는 칸·가구·방 수를 고르지 않는다.
// 고치기 횟수(hints.layoutRepairsLeft)를 다 쓰면 여전히 걸리는 기물만 빼고 나머지를 깐다(무엇을 뺐는지 알린다).
import { exteriorWall, type ExteriorLook } from "./interiorExterior";
import type { HandInteriorSpec } from "@/editor/handInterior/builder";
import { measureInteriorBareFloor } from "@/editor/handInterior/bareFloor";
import { ROOM_GRAPH_TAG } from "@/editor/handInterior/designAreaRecord";
import type { BuildRun, PlaceBuildResult, PlaceSpec } from "../../shared/types";
import { REVIEWS_TAG } from "../layoutReview";
import { checkLayout, layoutDecl, layoutGiven, rejectionText, LAYOUT_TAG, type InteriorLayout, type LayoutCheck } from "../interiorLayout";
import { swapLine, swapUnknownWords } from "../unknownWords";
import { interiorCeiling } from "../interiorPalette";

const HAND_LAYOUT_ROOM_TAG = "hand-layout-room";
/** 칸 배치 선언에 적는 이 방의 천장(짓기가 고른 것) — 다시 깔 때 같은 천장을 쓴다. */
const CEILING_TAG = "ceiling:";

/**
 * 칸 배치 선언을 맵 위치 메모로 — 늘 온전한 JSON. 전에는 8,000자에서 잘라(2026-11-17 r9t: 크기 단으로 키운 대성당 방 12 · 기물 170 이 넘었다)
 * 선언이 깨져 딸린 맵 계단 · 할 일 검사(«칸 배치 선언이 없다») · 빈 바닥 판정이 모두 선언을 못 읽었다. 넘으면 덜 쓰이는 것부터 덜어 낸다.
 */
export function layoutDeclNote(decl: Record<string, unknown>, max = 24_000): string {
  let d: Record<string, unknown> = decl, text = JSON.stringify(d);
  const steps: ((x: Record<string, unknown>) => Record<string, unknown>)[] = [
    (x) => { const { reviewNotes: _r, ...rest } = x; return rest; },
    (x) => { const sp = x.space as Record<string, unknown> | undefined; if (!sp) return x; const { rooms: _r, ...rest } = sp; return { ...x, space: rest }; },
    (x) => ({ ...x, regions: ((x.regions ?? []) as Record<string, unknown>[]).map(({ purpose: _p, ...r }) => r) }),
  ];
  for (const step of steps) { if (text.length <= max) break; d = step(d); text = JSON.stringify(d); }
  return text;
}

/** 칸 배치가 실제로 왔나 — 엄격 스키마로 빈 껍데기({regions:[]})를 채워 보내는 모델이 있다. */
export function hasLayout(spec: PlaceSpec): boolean {
  return layoutGiven(spec.layout);
}

/** 두 방 사각형 사이를 문 틈이 잇는가(틈 칸이 두 방 모두와 맞닿거나 겹친다). */
function joins(o: { x: number; y: number; w?: number; h?: number }, a: { x: number; y: number; w: number; h: number }, b: { x: number; y: number; w: number; h: number }): boolean {
  const ow = o.w ?? 1, oh = o.h ?? 1;
  const near = (r: typeof a) => o.x <= r.x + r.w && r.x <= o.x + ow && o.y <= r.y + r.h && r.y <= o.y + oh;
  return near(a) && near(b);
}

export function buildFromLayout(run: BuildRun, spec: PlaceSpec, S: HandInteriorSpec, tilesetId: string, mapId: string | undefined, outside?: ExteriorLook, others: readonly HandInteriorSpec[] = []): PlaceBuildResult {
  const tileset = run.ctx.project.tilesets[tilesetId];
  if (!tileset) return { ok: false, mapIds: [], summary: `spec.layout needs a chipset with a room table; ${tilesetId} is missing. Drop layout and use zones.`, warnings: [], missingArt: [], calls: run.calls };
  // 표에 없는 낱말은 가장 가까운 표의 id 로 바꿔 깔고 알린다(가까운 것이 없을 때만 거절한다) — unknownWords.ts swapUnknownWords.
  // others = 다른 표(지시문 카드의 v5 등) — 그 표의 id 로 쓴 조각은 그 조각의 갈래·자리·크기로 이 표의 가장 가까운 것을 고른다(칩셋을 바꾸지 않는다).
  const { layout: L, swaps } = swapUnknownWords(spec.layout as InteriorLayout, S, others);
  const left = Number(spec.hints?.layoutRepairsLeft ?? 2);
  let check: LayoutCheck = checkLayout(L, S, tileset);
  const dropped: string[] = [], droppedWhy: string[] = [];
  let sentPieces = 0;
  // 거절은 게임이 깨질 때만(2026-11-16 오너 방향): 기물 하나의 문제(겹침 · 바닥 아닌 칸 · 벽 기물을 바닥에 · 표에 없고 가까운 것도 없는 낱말)는 그 기물만 빼고 깔고
  // 무엇을 왜 뺐는지 알린다(2026-11-17 r8: «table:fish+fishr» 하나로 고침 전체가 거절됐다). 빼도 남는 문제(닫히지 않은 벽 · 닿지 않는 방 · 입구 없음 · 맵 밖)만 거절한다.
  if (check.errors.length && check.badObjects.size) {
    const first = check.errors;
    const drop = new Set<number>(check.badObjects);
    let trial = check;
    for (let pass = 0; pass < 3 && (pass === 0 || trial.errors.length); pass++) {
      trial = checkLayout(L, S, tileset, { dropObjects: drop });
      for (const i of trial.badObjects) drop.add(i);
    }
    if (left <= 0 || !trial.errors.length) {
      const all = trial.sources ?? check.sources ?? [];
      check = trial;
      for (const i of drop) { const o = all[i]; if (o) dropped.push(`"${o.id}"@(${o.x},${o.y})`); }
      sentPieces = all.length;
      droppedWhy.push(...first.filter((e) => !trial.errors.includes(e)));
    }
  }
  if (check.errors.length || !check.input) return { ok: false, mapIds: [], summary: rejectionText(spec.name, check, L, left), warnings: swaps.map(swapLine), missingArt: [], calls: run.calls };
  // 공간 문제(빈 바닥 · 깔개 상한 …)는 게임을 깨지 않는다 — 깔고, 자기 비평(review_layout)의 열린 일로 알린다.
  const soft = check.soft ?? [];

  // 짓기는 모델이 적은 id 를 그대로 깐다 — 게임마다의 천 색은 목록 카드가 모델에게 건넨다(interiorCatalog.ts «이 게임의 평면»).
  // 모델이 쓰지 않는 칸인 천장만 게임마다 고른다(interiorPalette.ts interiorCeiling, 씨앗 = 게임 열쇠 + 장소 이름). 고른 천장은 칸 배치 선언에 적고(ceiling:<id>),
  // 다시 까는 맵(review_layout · edit_place · 같은 이름 다시 짓기)은 그것을 그대로 쓴다. 적힌 것이 없는 옛 방은 기본 천장 그대로다. 열쇠 없는 실행도 기본 천장.
  const laidBefore = mapId ? (run.ctx.project.maps[mapId]?.locations ?? []).find((l) => (l.tags ?? []).includes(LAYOUT_TAG)) : undefined;
  const ceiling = laidBefore ? laidBefore.tags?.find((t) => t.startsWith(CEILING_TAG))?.slice(CEILING_TAG.length) || undefined
    : run.ctx.assistantRun ? interiorCeiling(S, run.ctx.lookKey?.trim() ? `${run.ctx.lookKey}|${spec.name}` : undefined) : undefined;
  const input = check.input;
  const args: Record<string, unknown> = { tileset: tilesetId, mapId, name: spec.name, replace: mapId ? true : undefined,
    plan: input.plan, floor: input.floor, wall: exteriorWall(S, outside, input.wall), zones: outside ? input.zones?.map((z) => (z.wall ? { ...z, wall: exteriorWall(S, outside, z.wall) } : z)) : input.zones, objects: input.objects, lines: input.lines, daises: input.daises, start: input.start, passages: input.passages,
    ...(input.exitWidth !== undefined ? { exitWidth: input.exitWidth } : {}),
    noAutoDoormat: true,
    ...(ceiling ? { ceiling } : {}) };
  const clean = (a: Record<string, unknown>) => Object.fromEntries(Object.entries(a).filter(([, v]) => v !== undefined));
  let r = run.call("build_hand_interior_room", clean(args));
  if (!r.ok && mapId) r = run.call("build_hand_interior_room", clean({ ...args, mapId: undefined, replace: undefined }));
  if (!r.ok) return { ok: false, mapIds: [], summary: `Rejected: the layout passed the checks but the room tool refused it: ${String(r.summary ?? "").slice(0, 400)}. Fixed call: make_place with the layout changed where that message points.`, warnings: [], missingArt: [], calls: run.calls };
  const data = (r.data ?? {}) as Record<string, unknown>;
  const builtId = String(data.mapId ?? mapId);
  const map = run.ctx.project.maps[builtId];
  if (!map) return { ok: false, mapIds: [], summary: "the room tool reported success but the map is missing", warnings: [], missingArt: [], calls: run.calls };
  // 지은 맵의 기록을 칸 배치로 다시 쓴다(옛 방 기록·방 그래프·칸 배치 선언은 지운다). 도구가 평면 가장자리를 잘랐으면 그만큼 옮긴다.
  // build_hand_interior_room 은 바깥 막힌 줄을 한 칸만 남기고 잘라 낸다(trimPlanMargin) — 기록 좌표도 그만큼 옮긴다.
  let minX = Infinity, minY = Infinity;
  input.plan.forEach((row, y) => { for (let x = 0; x < row.length; x++) if (row[x] !== "#") { minX = Math.min(minX, x); minY = Math.min(minY, y); } });
  const dx = map.width === L.map.w ? 0 : Math.max(0, minX - 1), dy = map.height === L.map.h ? 0 : Math.max(0, minY - 1);
  const sh = <T extends { x: number; y: number }>(o: T): T => ({ ...o, x: o.x - dx, y: o.y - dy });
  for (const l of [...(map.locations ?? [])]) {
    const t = l.tags ?? [];
    if (t.includes(HAND_LAYOUT_ROOM_TAG) || t.includes(ROOM_GRAPH_TAG) || t.includes(LAYOUT_TAG) || t.includes("design-area")) run.call("delete_map_location", { mapId: builtId, locationId: l.id });
  }
  const decl0 = layoutDecl(L, check, S);
  const reviews = Number(spec.hints?.layoutReviews ?? 0) || 0;
  const reviewNotes = String(spec.hints?.layoutReviewNotes ?? "").split(" || ").filter(Boolean).slice(-6);
  const decl = { ...decl0, regions: decl0.regions.map(sh), objects: decl0.objects.map(sh), ...(decl0.landmark ? { landmark: sh(decl0.landmark) } : {}), entrance: sh(decl0.entrance), reviews, ...(check.required?.length ? { required: check.required } : {}), ...(check.space ? { space: { emptyPct: check.space.emptyPct, roomCV: check.space.roomCV, open: soft.length, ...(check.space.islands !== undefined ? { islands: check.space.islands, tatamiMats: check.space.tatamiMats, distinctPerRoom: check.space.distinctPerRoom, repetition: check.space.repetition, cellFronts: check.space.cellFronts, daises: check.space.daises } : {}), rooms: Object.fromEntries(Object.entries(check.space.rooms).map(([k, v]) => [k, { floor: v.floor, emptyPct: v.emptyPct, rugs: v.rugs, pieces: v.pieces }])) } } : {}), ...(reviewNotes.length ? { reviewNotes } : {}) };
  const walled = !!check.rooms;
  type Reg = { id: string; x: number; y: number; w: number; h: number; purpose?: string; role?: string; landmark?: string; stairs?: string };
  const regions: Reg[] = walled ? check.rooms!.map(sh) : (L.regions ?? []).map(sh);
  const openings = (L.openings ?? []).map(sh);
  const entranceAt = sh(L.entrance);
  // 기물이 선 방 — 벽 우선 형식은 검사가 방 칸으로 정했다(L 자 방의 상자는 다른 방과 겹칠 수 있다), 사각형 형식은 상자 안.
  const objRegion = new Map<string, string | undefined>(check.objects.map((o) => [`${o.id}@${o.x - dx},${o.y - dy}`, o.region]));
  const inReg = (o: { id: string; x: number; y: number }, reg: Reg) => walled ? objRegion.get(`${o.id}@${o.x},${o.y}`) === reg.id : o.x >= reg.x && o.x < reg.x + reg.w && o.y >= reg.y && o.y < reg.y + reg.h;
  // 방 그래프 선언(room_graph 검사가 읽는다): 방 = 영역(벽 우선이면 벽으로 닫힌 방), 연결 = 문(벽 우선) · 맞닿음/문 틈(사각형), 랜드마크 = 방마다 이름 붙인 것 + 전체 랜드마크.
  const connections: { a: string; b: string; type: string }[] = walled ? [...new Map((check.connections ?? []).map((c) => [[c.a, c.b].sort().join("|"), c])).values()] : [];
  if (!walled) for (let i = 0; i < regions.length; i++) for (let j = i + 1; j < regions.length; j++) {
    const a = regions[i]!, b = regions[j]!;
    const touching = a.x <= b.x + b.w && b.x <= a.x + a.w && a.y <= b.y + b.h && b.y <= a.y + a.h;
    if (touching) connections.push({ a: a.id, b: b.id, type: "open" });
    else if (openings.some((o) => joins(o, a, b))) connections.push({ a: a.id, b: b.id, type: "door" });
  }
  const lmOf = (id: string) => {
    const reg = regions.find((q) => q.id === id)!;
    const name = reg.landmark ?? (decl.landmark && inReg(decl.landmark, reg) ? decl.landmark.id : undefined);
    if (!name) return undefined;
    const hit = decl.objects.find((o) => o.id === name && inReg(o, reg));
    return { name, hit };
  };
  const stairsOf = (id: string) => {
    const reg = regions.find((q) => q.id === id)!;
    const want = reg.stairs === "up" || reg.stairs === "down" ? reg.stairs : undefined;
    const hit = decl.objects.find((o) => !!S.objects[o.id]?.stairs && inReg(o, reg));
    return want ? { want, hit } : undefined;
  };
  const entranceRegion = (walled ? check.entranceRoom : regions.find((q) => entranceAt.x >= q.x && entranceAt.x < q.x + q.w && entranceAt.y - 1 < q.y + q.h && entranceAt.y - 1 >= q.y)?.id) ?? regions[0]!.id;
  const graphDecl = {
    source: "layout",
    rooms: regions.map((q) => { const lm = lmOf(q.id); const st = stairsOf(q.id); return { id: q.id, name: String(q.purpose ?? q.id).slice(0, 40), ...(q.role ? { role: String(q.role) } : {}), ...(lm ? { landmark: lm.name } : {}), ...(st ? { stairs: st.want } : {}) }; }),
    connections, entrance: entranceRegion,
  };
  run.call("create_map_location", { mapId: builtId, name: "room graph", x: 0, y: 0, w: map.width, h: map.height, note: JSON.stringify(graphDecl).slice(0, 4000), tags: [ROOM_GRAPH_TAG, "decl"] });
  run.call("create_map_location", { mapId: builtId, name: "interior layout", x: 0, y: 0, w: map.width, h: map.height, note: layoutDeclNote(decl), tags: [LAYOUT_TAG, "decl", `${REVIEWS_TAG}${reviews}`, ...(ceiling ? [`${CEILING_TAG}${ceiling}`] : [])] });
  for (const q of regions) {
    const lm = lmOf(q.id), st = stairsOf(q.id);
    const box = (o: { x: number; y: number; w: number; h: number }) => `${o.x},${o.y},${o.w},${o.h}`;
    const objs = decl.objects.filter((o) => inReg(o, q)).map((o) => o.id);
    const count = new Map<string, number>(); for (const id of objs) count.set(id, (count.get(id) ?? 0) + 1);
    const tags = [HAND_LAYOUT_ROOM_TAG, "model-designed", LAYOUT_TAG, ROOM_GRAPH_TAG, `room:${q.id}`, ...(q.role ? [`role:${q.role}`] : []),
      ...(lm ? [`landmark:${lm.name}`, lm.hit ? `landmark-at:${box(lm.hit)}` : "landmark-missing"] : []),
      ...(st ? [`stairs:${st.want}`, st.hit ? `stairs-at:${box(st.hit)}` : "stairs-missing"] : []),
      `objs:${[...count].map(([k, v]) => `${k}*${v}`).join(";").slice(0, 300)}`];
    run.call("create_map_location", { mapId: builtId, name: String(q.purpose ?? q.id).slice(0, 40), x: q.x, y: q.y, w: q.w, h: q.h, note: `layout region ${q.id}`, tags });
  }
  const entrance = Array.isArray(data.entrance) ? (data.entrance as { x: number; y: number }[])[0] : undefined;
  // 뺀 기물은 요약 머리에 적는다 — 무엇이 빠졌고 바닥이 얼마나 비었는지(«19개 중 3개만 깔림, 빈 바닥 61%»)를 모델과 보고가 같이 읽는다.
  // 검사가 고쳐 깐 것(목록을 잘못 고른 기물 · 벽면에 안 닿은 벽 기물 · 문 · 깔개 · 단 · 이름표 …) — 요약에 «그대로» 라고 쓰지 않는다.
  const fixes = check.warnings.filter((w) => w.startsWith("fixed — ") || w.startsWith("left out — ")).length;
  const leftOutCount = new Map<string, number>();
  for (const d of dropped) { const id = /^"([^"]*)"/u.exec(d)?.[1] ?? d; leftOutCount.set(id, (leftOutCount.get(id) ?? 0) + 1); }
  const leftOut = [...leftOutCount].map(([id, n]) => `"${id}"${n > 1 ? ` ×${n}` : ""}`).join(", ");
  const barePct = check.space?.emptyPct ?? measureInteriorBareFloor(run.ctx.project, map)?.pct;
  const sparseNote = typeof barePct === "number" && barePct >= 30
    ? ` Bare floor is ${barePct}% — consider review_layout or edit_place({patch:{mapId:"${builtId}", layoutPatch:{add_objects/add_wall_items}}}) to fill bare zones with props from find_pieces.`
    : "";
  const hasHangul = (s: string) => { for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); if (c >= 0xac00 && c <= 0xd7a3) return true; } return false; };
  const warnings = [...swaps.map(swapLine), ...droppedWhy.map((e) => `left out — ${e}`), ...soft.map((w) => `open — fix it in review_layout: ${w}`), ...check.warnings, ...(dropped.length ? [`left out (laid without them): ${dropped.join(", ")} — add them back with edit_place patch.layoutPatch.add_objects on free floor cells`] : []), ...((data.warnings as string[] | undefined) ?? []).filter((w) => !hasHangul(w)).slice(0, 4)];
  const entranceNote = entrance ? ` Entrance exit: (${entrance.x},${entrance.y}) — link create_transfer_pair here.` : "";
  return {
    ok: true, mapIds: [builtId], ...(entrance ? { entrance: { mapId: builtId, ...entrance } } : {}),
    summary: `${spec.name}: ${leftOut ? `laid ${sentPieces - dropped.length} of your ${sentPieces} pieces — left out (each with its reason in warnings): ${leftOut}; bare floor ${barePct ?? "?"}%. The rest is laid as written — ` : swaps.length ? `laid your layout with ${swaps.length} id${swaps.length === 1 ? "" : "s"} swapped for this chipset's nearest (listed in warnings) — ` : fixes ? `laid your layout with ${fixes} fix${fixes === 1 ? "" : "es"} (each «fixed —» / «left out —» line in warnings) — ` : "laid your layout exactly — "}${regions.length} region${regions.length === 1 ? "" : "s"} (${regions.map((q) => q.id).join(", ")}), ${decl.objects.length} pieces, landmark ${decl.landmark?.id ?? "none"}, map ${map.width}×${map.height} (${builtId}), bare floor ${barePct ?? "?"}%. Reachable floor ${String(data.reachable ?? "?")} cells.${entranceNote}${sparseNote}`,
    warnings, missingArt: [], calls: run.calls,
    state: { tilesetId, mapId: builtId, args: clean({ ...args, mapId: builtId, replace: true }), placed: [] },
  };
}
