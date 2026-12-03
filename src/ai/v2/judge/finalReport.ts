// 제공자 일반 오류 문장을 최종 답으로 두지 않기(2026-10-28 mt3 flash escape·mt2 argon escape): 검토 뒤 마지막 모델 호출이
// «I seem to be encountering an error. Can I try something else for you?» / «Sorry, something went wrong» / «I'm having a hard time…» 를
// 돌려주고, 그 글이 사용자에게 보이는 최종 답이 됐다(바로 앞에는 정직한 «최종 보고(앞 보고를 고침)»가 있었다).
// → 이런 글은 보고가 아니다: 대화창으로 보내지 않고, 앞의 정직한 보고를 마지막 답으로 둔다. 앞 보고가 없으면 함수가 조립한 보고를 쓴다.
import type { Project } from "@/project/types";
import { walkBlueprint } from "../story/blueprint";
import type { TodoStore } from "../loop/todoStore";
import { checkLabel } from "../loop/todoStore";
import { artGapText } from "@/project/artGap";

const GENERIC_PREFIXES = [
  "sorry, something went wrong",
  "i'm sorry, something went wrong",
  "i seem to be encountering an error",
  "i seem to be having trouble",
  "i encountered an error",
  "something went wrong",
  "an unexpected error occurred",
  "an internal error occurred",
] as const;

/** 빈 답이거나 한글이 없는 짧은 영문 제공자 일반 오류 문장인가. */
export function isProviderErrorReply(text: string): boolean {
  const t = text.trim();
  if (!t) return true;
  if (/[가-힣]/u.test(t) || t.length > 300) return false;
  const lower = t.toLowerCase();
  return GENERIC_PREFIXES.some((p) => lower.startsWith(p));
}

/** 앞 보고가 없을 때 쓰는 결정적 보고 — 실제 프로젝트 상태만 적는다. */
export function assembledReport(project: Project, extra: readonly string[] = []): string {
  const maps = Object.values(project.maps);
  const bp = project.gameBlueprint;
  const lines = ["최종 보고(모델이 보고를 쓰지 못해 함수가 조립):",
    `- 맵 ${maps.length}개: ${maps.map((m) => `«${m.name ?? m.id}»${m.id === project.startMapId ? "(시작)" : ""}`).join(", ").slice(0, 300)}`];
  if (bp) {
    const blockers = walkBlueprint(project).blockers;
    lines.push(`- 청사진 「${bp.title ?? ""}」 ${bp.steps.length}단계 → 엔딩 「${bp.ending.name}」: ${blockers.length ? `아직 막힘 ${blockers.length}건 — ${blockers.map((b) => b.message).join(" / ").slice(0, 400)}` : "시작에서 엔딩까지 이어짐(기계 확인)"}`);
  }
  for (const e of extra) lines.push(`- ${e}`);
  return lines.join("\n");
}

// ── 할 일 고리의 최종 보고(2026-10-30 omo 고리) ──────────────────────────────────────────────
// 「완료」는 열린 항목 0 · 완료를 막는 막힘 0(TodoStore.holds) · 기계 확인이 달린 항목 전부 ✓ 일 때만.
// 자연어 동사 정규식으로 초안을 추측하지 않고 TodoStore 기계 검증 결과 표를 단일 정본으로 쓴다.

interface TodoReportInput {
  readonly store: TodoStore;
  readonly draft: string;
  readonly leftovers?: readonly string[];
  readonly missing?: readonly string[];
  readonly autoNotes?: readonly string[];
  readonly loopStop?: string;
  readonly vqa?: string;
  /** 화면 검수 장부 — 할 일 표에 없는 남은 결함(turn/vqaItems.ts vqaLedgerLines). 완료를 막지 않는다. */
  readonly vqaLedger?: readonly string[];
  /** 건네지 못한 화면 검수 막음(vqaUnofferedBlockers) — 항목은 아니지만 알려진 막음이라 완료를 막는다. */
  readonly vqaUnoffered?: readonly string[];
  /** 시작 저장본에 이미 있던 결함(관문이 짚었지만 이번 요청의 완료를 막지 않는다). */
  readonly preexisting?: readonly string[];
  /** 이번 요청이 자료집에서 바꾼 것(sideEffectChecks.databaseChangeReport) — 완료를 막지 않는다. */
  readonly dataChanges?: readonly string[];
}

/** 끝맺음 자동 짓기 글을 사람이 읽을 줄로 — 머리를 빼고 같은 줄은 한 번만. */
function autoLines(notes: readonly string[] | undefined): string[] {
  const seen = new Set<string>();
  const out: string[] = [];
  for (const note of notes ?? []) for (const raw of note.split("\n")) {
    const line = raw.replace(/^\s*-\s*/u, "").trim();
    if (!line || line.startsWith("[자동으로 지음]") || seen.has(line)) continue;
    seen.add(line); out.push(line);
  }
  return out;
}

const cell = (text: string) => text.replace(/\|/gu, "/").replace(/\n+/gu, " ").slice(0, 160);
const REVISED_PREFIX = "최종 보고(앞 보고를 고침):";

export function todoReport(input: TodoReportInput): { text: string; complete: boolean; receipts: string[] } {
  const { store, draft } = input;
  const rows: string[] = [];
  const receipts: string[] = [];
  let failing = 0, held = 0, soft = 0;
  for (const item of store.items) {
    const m = store.meta.get(item.id);
    const checked = item.check && item.check.kind !== "none";
    let mark: string, why: string;
    if (item.status === "completed") {
      if (checked && m?.lastCheck && !m.lastCheck.pass) { mark = "✗"; why = m.lastCheck.detail; failing += 1; }
      else { mark = "✓"; why = checked ? (m?.lastCheck?.detail ?? checkLabel(item.check)) : m?.closedBy === "auto" ? (m.lastCheck?.detail ?? "함수 검사에서 사라짐") : "조수 표시(기계 확인 없음)"; }
    } else if (item.status === "blocked") {
      why = item.blockedReason ?? "";
      if (store.holds(item)) { mark = "막힘"; held += 1; }
      else { mark = item.severity === "polish" ? "다듬기 남음" : "건네지 못함"; soft += 1; }
    }
    else if (item.status === "dropped") { mark = "뺌"; why = item.blockedReason ?? ""; }
    else { mark = "✗"; why = m?.lastCheck && !m.lastCheck.pass ? m.lastCheck.detail : m?.lastFail ?? "끝내지 않음"; failing += 1; }
    rows.push(`| ${item.id} ${cell(item.content)}${item.source === "model" ? "" : ` (${item.source === "gate" ? "함수 검사" : item.source === "critic" ? "비평" : "화면 검수"})`} | ${mark} | ${cell(why)} |`);
  }
  const c = store.counts();
  const unoffered = input.vqaUnoffered ?? [];
  const complete = store.items.length > 0 && c.open === 0 && held === 0 && failing === 0 && !(input.leftovers?.length) && unoffered.length === 0;
  const table = rows.length ? ["| 할 일 | 결과 | 근거(기계) |", "|---|---|---|", ...rows] : [];
  const tail = [
    ...(input.leftovers?.length ? ["남은 문제(함수 검사 기록 — 고치기 상한):", ...input.leftovers.map((l) => `- ${l.slice(0, 220)}`)] : []),
    ...(input.missing?.length ? [`그림·부품이 없어 못 한 것: ${input.missing.map(artGapText).join(" / ").slice(0, 400)}`] : []),
    ...(input.vqa ? [input.vqa] : []),
    ...(unoffered.length ? ["화면 검수 막음(다시 찍어 볼 판이 남지 않아 이번 턴에 건네지 못함 — 다음 턴에 할 일로 건넨다):", ...unoffered.map((l) => `- ${l.slice(0, 260)}`)] : []),
    ...(input.vqaLedger?.length ? ["화면 검수 장부(할 일로 올리지 않은 남은 결함 — 완료를 막지 않음):", ...input.vqaLedger.map((l) => `- ${l.slice(0, 260)}`)] : []),
    ...(input.preexisting?.length ? ["기존 결함(시작 저장본에 이미 있던 것·요청 밖 — 이번 요청의 완료를 막지 않음):", ...input.preexisting.map((l) => `- ${l.slice(0, 220)}`)] : []),
    ...(autoLines(input.autoNotes).length ? ["자동으로 지음(함수):", ...autoLines(input.autoNotes).map((n) => `- ${n.slice(0, 300)}`)] : []),
    ...(input.dataChanges?.length ? ["자료집에서 바뀐 것(요청 시작과 비교 — 완료를 막지 않음):", ...input.dataChanges.map((l) => `- ${l.slice(0, 400)}`)] : []),
  ];
  const trimmedDraft = draft.trim();
  const cleanDraft = trimmedDraft.startsWith(REVISED_PREFIX) ? trimmedDraft.slice(REVISED_PREFIX.length).trimStart() : trimmedDraft;
  if (complete) {
    return { complete, receipts, text: [trimmedDraft, "", `[할 일 ${c.done}/${c.total} ✓${soft ? ` · 다듬기 남음 ${soft}(완료를 막지 않음)` : ""} — 기계 확인]`, ...table, ...(tail.length ? ["", ...tail] : [])].join("\n") };
  }
  const head = `최종 보고(기계 확인 — 아직 완료 아님: 열림 ${c.open} · 막힘 ${held} · ✗ ${failing - c.open}${soft ? ` · 다듬기 남음 ${soft}` : ""}${unoffered.length ? ` · 건네지 못한 화면 검수 막음 ${unoffered.length}` : ""}${input.loopStop ? ` · 고리 멈춤: ${input.loopStop}` : ""}):`;
  return { complete, receipts, text: [head, ...table,
    ...(tail.length ? ["", ...tail] : []),
    ...(cleanDraft ? ["", "조수 보고(참고 — 위 표가 우선):", cleanDraft] : []),
  ].join("\n") };
}
