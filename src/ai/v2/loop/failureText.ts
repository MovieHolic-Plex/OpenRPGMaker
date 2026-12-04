// v2 조수 전용 — 편집기 도구 거절 글을 간결하게 정리한다(할 일 고리 감싸개가 부른다).
// 현대 LLM은 한국어 도구 거절을 직접 이해하므로 레거시 한국어→영어 번역표(EN_RULES/COMMAND_SHAPE_HINT/NEXT_EN)와
// 던전 자동 설계 합성은 제거하고, 구조화된 이슈·보낸 값·결정적 고침만 깔끔하게 전달한다.
import { LAYOUT_REJECTION_MAX } from "../place/unknownWords";
import type { Project } from "@/project/types";
import { preCheck, retryCandidates } from "./argGuard";
import { nextAfterFailure } from "./nextCall";

type Obj = Record<string, unknown>;
const isObj = (v: unknown): v is Obj => !!v && typeof v === "object" && !Array.isArray(v);

interface FailureIssue { readonly severity?: string; readonly code?: string; readonly message: string; readonly mapId?: string; readonly x?: number; readonly y?: number }
interface ParsedFailure { readonly summary: string; readonly issues: readonly FailureIssue[]; readonly extra: readonly string[] }

/** 거절 본문(JSON 한 줄 + 덧붙인 줄들, 또는 글) → 요약·이유·덧붙인 줄. 요약 안에 JSON 이 또 들어 있으면(감싸개가 감싼 거절) 풀어 쓴다. */
export function parseFailure(text: string): ParsedFailure {
  const lines = text.split("\n");
  const first = lines[0]?.trim() ?? "";
  if (first.startsWith("{")) {
    try {
      const body = JSON.parse(first) as { summary?: unknown; issues?: unknown };
      const summary = String(body.summary ?? "");
      const issues = (Array.isArray(body.issues) ? body.issues : []).filter(isObj).map((i) => ({
        ...(typeof i.severity === "string" ? { severity: i.severity } : {}),
        ...(typeof i.code === "string" ? { code: i.code } : {}),
        message: String(i.message ?? ""),
        ...(typeof i.mapId === "string" ? { mapId: i.mapId } : {}),
        ...(typeof i.x === "number" ? { x: i.x } : {}),
        ...(typeof i.y === "number" ? { y: i.y } : {}),
      }));
      const inner = summary.trim().startsWith("{") ? parseFailure(summary.trim()) : undefined;
      if (inner && !issues.length) return { summary: inner.summary, issues: inner.issues, extra: [...inner.extra, ...lines.slice(1)] };
      return { summary, issues, extra: lines.slice(1) };
    } catch { /* 글 */ }
  }
  return { summary: first, issues: [], extra: lines.slice(1) };
}

const clip = (s: string, n: number) => (s.length > n ? `${s.slice(0, n - 1)}…` : s);
const oneLine = (s: string) => s.replace(/\s+/gu, " ").trim();

/** «'도구' 실행 실패: …»·«'도구' 커밋 거부(무결성 오류) — …» 머리를 걷은 본문. */
function stripHead(s: string): string {
  const t = s.trim();
  if (!t.startsWith("'")) return t;
  const close = t.indexOf("'", 1);
  if (close < 0) return t;
  const rest = t.slice(close + 1).trimStart();
  for (const prefix of ["실행 실패:", "후처리 실패:"]) {
    if (rest.startsWith(prefix)) return rest.slice(prefix.length).trimStart();
  }
  if (rest.startsWith("커밋 거부(무결성 오류)")) {
    const after = rest.slice("커밋 거부(무결성 오류)".length).trimStart();
    return after.startsWith("—") ? after.slice(1).trimStart() : after;
  }
  return t;
}

const isCommitRejection = (s: string) => s.includes("커밋 거부(무결성 오류)");

/** 도구가 붙인 예시 꼬리·repair JSON — 인자 이름 찾기에서는 뺀다. */
function withoutExample(s: string): string {
  let cut = s.length;
  for (const marker of ["— 다시 보낼 형식 예시:", "— 호출 예시:", "\nrepair:"]) {
    const idx = s.indexOf(marker);
    if (idx >= 0 && idx < cut) cut = idx;
  }
  return s.slice(0, cut).trimEnd();
}

/** 도구 오류 한 줄을 그대로 정리해 돌려준다(레거시 한→영 번역표 제거). */
export function englishToolMessage(message: string, _code?: string): string {
  return message.trim();
}

// ───────────── 보낸 값·고친 곳 ─────────────

/** 인자 안의 칸 경로(깊이 3까지)와 값. */
function argPaths(value: unknown, prefix = "", depth = 0, out: { path: string; leaf: string; value: unknown }[] = []): typeof out {
  if (!isObj(value)) return out;
  for (const [k, v] of Object.entries(value)) {
    const path = prefix ? `${prefix}.${k}` : k;
    out.push({ path, leaf: k, value: v });
    if (depth < 2 && isObj(v)) argPaths(v, path, depth + 1, out);
  }
  return out;
}

const isWordChar = (ch: string | undefined): boolean => {
  if (!ch) return false;
  const c = ch.charCodeAt(0);
  return (c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || c === 95;
};

function wordAt(text: string, word: string): number {
  if (!word) return -1;
  let from = 0;
  while (from <= text.length - word.length) {
    const idx = text.indexOf(word, from);
    if (idx < 0) return -1;
    if (!isWordChar(text[idx - 1]) && !isWordChar(text[idx + word.length])) return idx;
    from = idx + 1;
  }
  return -1;
}

const show = (v: unknown) => clip(JSON.stringify(v) ?? String(v), 140);

/**
 * 거절 글이 이름을 댄 인자와 실제로 보낸 값(글에 나온 차례). 깊은 경로(patrol.directions)가 글에 그대로 나오면 그것만, 아니면 부모만.
 * 칸 좌표로만 말하는 거절(«(0, 22)»)은 보낸 x,y 를 같이 보인다.
 */
function offendingArgs(sent: unknown, texts: readonly string[]): { path: string; value: unknown }[] {
  const all = texts.map(withoutExample).join("\n");
  const paths = argPaths(sent).filter((p) => p.leaf !== "todoId");
  const pos = (p: { path: string; leaf: string }) => { const a = wordAt(all, p.path); return a >= 0 ? a : p.leaf.length >= 3 ? wordAt(all, p.leaf) : -1; };
  const hit = paths.map((p) => ({ ...p, at: pos(p) })).filter((p) => p.at >= 0);
  const exact = (p: { path: string }) => wordAt(all, p.path) >= 0;
  const picked = hit
    .filter((p) => !hit.some((q) => q !== p && p.path.startsWith(`${q.path}.`) && !exact(p)))
    .filter((p) => !hit.some((q) => q !== p && q.path.startsWith(`${p.path}.`) && exact(q)))
    .sort((a, b) => a.at - b.at);
  const out = picked.map((p) => ({ path: p.path, value: p.value }));
  if (isObj(sent) && /\(\s*-?\d+\s*,\s*-?\d+\s*\)/u.test(all) && sent.x !== undefined && sent.y !== undefined && !out.some((o) => o.path === "x" || o.path === "y")) {
    out.push({ path: "x,y", value: `(${String(sent.x)},${String(sent.y)})` });
  }
  return out.slice(0, 5);
}

/** 보낸 인자 → 고친 인자의 차이: 바뀐 값·넣은 칸, 그리고 뺀 칸. */
function argDiff(sent: unknown, fixed: unknown, prefix = ""): { changed: string[]; removed: string[] } {
  const changed: string[] = [], removed: string[] = [];
  if (!isObj(sent) || !isObj(fixed)) {
    if (JSON.stringify(sent) !== JSON.stringify(fixed)) changed.push(`${prefix || "args"} ${show(sent)}→${show(fixed)}`);
    return { changed, removed };
  }
  for (const k of new Set([...Object.keys(sent), ...Object.keys(fixed)])) {
    if (k === "todoId") continue;
    const path = prefix ? `${prefix}.${k}` : k;
    if (!(k in fixed)) { removed.push(path); continue; }
    if (!(k in sent)) { changed.push(`${path}=${show(fixed[k])} added`); continue; }
    if (JSON.stringify(sent[k]) === JSON.stringify(fixed[k])) continue;
    if (isObj(sent[k]) && isObj(fixed[k]) && prefix.split(".").length < 3) {
      const inner = argDiff(sent[k], fixed[k], path);
      changed.push(...inner.changed); removed.push(...inner.removed);
    } else changed.push(`${path} ${show(sent[k])}→${show(fixed[k])}`);
  }
  return { changed, removed };
}

interface FailureCorrection {
  /** 고친 인자(자리표시 <…> 가 남을 수 있다). reject 만 있으면 없다. */
  readonly args?: Obj;
  readonly why: string;
}

/**
 * 거절된 호출의 고친 호출 — argGuard(실행 전 규칙·거절 뒤 다시 부르기)와 nextCall 에서 결정적으로 고른다.
 * skip: 이미 해 본(그래도 거절된) 인자의 JSON — 같은 것을 고친 호출로 내밀지 않는다.
 */
export function correctionFor(tool: string, schema: unknown, sent: unknown, failText: string, project: Project, skip: ReadonlySet<string> = new Set()): FailureCorrection | undefined {
  if (!isObj(sent)) return undefined;
  const plain = (() => { const { todoId: _t, ...rest } = sent; return rest; })();
  const tried = (a: Obj) => skip.has(JSON.stringify(a)) || JSON.stringify(a) === JSON.stringify(plain);
  let base: Obj = plain;
  let preWhy = "";
  try {
    const pre = preCheck(tool, schema, plain, project);
    if (pre.kind === "reject") return { why: pre.message };
    if (pre.notes.length && isObj(pre.args)) {
      base = pre.args; preWhy = pre.notes.join(" · ");
      if (argDiff(plain, base).changed.length && !tried(base)) return { args: base, why: preWhy };
    }
  } catch { /* 규칙 오류는 고침 없음 */ }
  try {
    const parsed = parseFailure(failText);
    const bodies = [failText, stripHead(parsed.summary), ...parsed.issues.map((i) => i.message)].filter(Boolean);
    for (const text of bodies) {
      const cand = retryCandidates(tool, schema, base, text, project).find((c) => !tried(c.args));
      if (cand) return { args: cand.args, why: [preWhy, cand.note.replaceAll("called again", "call again").replaceAll("stamped again", "stamp again")].filter(Boolean).join(" · ") };
    }
  } catch { /* 없음 */ }
  if (preWhy && !tried(base)) return { args: base, why: preWhy };
  try {
    const nc = nextAfterFailure(tool, base, failText, project, new Set([tool]));
    if (nc && nc.verb === tool && !tried(nc.args)) return { args: nc.args, why: nc.why };
  } catch { /* 없음 */ }
  return undefined;
}

interface V2FailureInput {
  readonly tool: string;
  /** 실제로 실행한 인자(실행 전 고침 뒤). */
  readonly sent: unknown;
  /** 도구가 돌려준 거절 본문 그대로(JSON 한 줄 + 덧붙인 줄, 또는 글). */
  readonly failText: string;
  readonly correction?: FailureCorrection;
  /** 이미 해 본 고침과 그 거절(같은 호출 id 로 다시 불렀는데 또 거절). */
  readonly tried?: readonly { readonly note: string; readonly failure: string }[];
  /** 글 상한(대략). */
  readonly budget?: number;
}

const FULL_CALL_MAX = 420;

/** v2 모델이 받는 거절 글. 덧붙인 줄(고침·다음 호출·막힘)은 호출자가 뒤에 잇는다. */
export function formatV2Failure(input: V2FailureInput): string {
  const budget = input.budget ?? 1200;
  const parsed = parseFailure(input.failText);
  const errors = parsed.issues.filter((i) => i.severity === undefined || i.severity === "error");
  const grouped: { issue: FailureIssue; n: number }[] = [];
  for (const i of (errors.length ? errors : parsed.issues).filter((x) => x.message.trim())) {
    const same = grouped.find((g) => g.issue.message === i.message && g.issue.code === i.code && g.issue.mapId === i.mapId && g.issue.x === i.x && g.issue.y === i.y);
    if (same) same.n += 1; else grouped.push({ issue: i, n: 1 });
  }
  const commit = isCommitRejection(parsed.summary);
  const head = stripHead(parsed.summary);
  const lines: string[] = [];
  const single = grouped.length === 1 && grouped[0]!.n === 1 && !commit;
  const headline = commit ? "commit refused (integrity error)"
    : single ? oneLine(grouped[0]!.issue.message)
    : head.includes("인자 검증 실패") ? "argument validation failed"
    : head ? oneLine(head) : "failed";
  lines.push(`Rejected: ${input.tool} — ${clip(headline, single || !grouped.length ? 520 : 320)}`);
  if (grouped.length && !single) {
    const shown = grouped.slice(0, 8);
    const total = grouped.reduce((n, g) => n + g.n, 0);
    lines.push(`Blocking issues (${total})${grouped.length > shown.length ? `, first ${shown.length} kinds` : ""}:`);
    const per = Math.max(90, Math.floor((budget * 0.5) / shown.length));
    shown.forEach(({ issue: i, n }, k) => {
      const where = [i.mapId, i.x !== undefined && i.y !== undefined ? `(${i.x},${i.y})` : ""].filter(Boolean).join(" ");
      lines.push(`${k + 1}. ${i.code ? `[${i.code}] ` : ""}${where ? `${where}: ` : ""}${clip(oneLine(i.message), per)}${n > 1 ? ` (x${n})` : ""}`);
    });
  }
  const texts = [parsed.summary, ...grouped.map((g) => g.issue.message)];
  const off = offendingArgs(input.sent, texts);
  if (off.length) lines.push(`You sent: ${off.map((o) => `${o.path}=${o.path === "x,y" ? String(o.value) : show(o.value)}`).join(" · ")}`);
  for (const t of (input.tried ?? []).slice(0, 2)) lines.push(`Already tried: ${clip(oneLine(t.note), 140)} → still rejected: ${clip(oneLine(stripHead(parseFailure(t.failure).summary)), 160)}`);
  const c = input.correction;
  if (c?.args) {
    const sentPlain = isObj(input.sent) ? (({ todoId: _t, ...r }) => r)(input.sent) : input.sent;
    const diff = argDiff(sentPlain, c.args);
    const all = texts.map(withoutExample).join("\n");
    const named = diff.removed.filter((p) => wordAt(all, p) >= 0 || wordAt(all, p.split(".").pop()!) >= 0);
    const quiet = diff.removed.length - named.length;
    const parts = [...named.map((p) => `remove ${p}`), ...diff.changed, ...(quiet > 0 ? [`drop ${quiet} empty/default optional field${quiet > 1 ? "s" : ""}`] : [])];
    const body = JSON.stringify(c.args).replace(/"(<[^"<>]*>)"/gu, "$1");
    if (body.length <= FULL_CALL_MAX) lines.push(`Fixed call: ${input.tool}(${body})`);
    else lines.push(`Fixed call: ${input.tool}(…same arguments you sent, with the changes below…)`);
    const why = c.why.split(" · ").filter((w) => !w.startsWith("NOT APPLIED — empty/zero/false optional fields") && !w.startsWith("applied as sent — these empty")).join(" · ");
    lines.push(`Changes: ${clip(parts.join(" · ") || "none", 260)}${why ? ` — ${clip(oneLine(why), 220)}` : ""}`);
  } else if (c) {
    lines.push(`How to fix: ${clip(oneLine(c.why), 360)}`);
  }
  return lines.join("\n");
}

/** v2 동사의 거절 머리 번역 제거 — 원문을 그대로 넘긴다. */
export function englishVerbFailureHead(_tool: string, _failText: string): string | undefined {
  return undefined;
}

/** 거절 본문(JSON·글)의 첫 이유를 한 줄로 — 할 일 막힘 글에 쓴다. */
export function englishFailureLine(text: string, max = 200): string {
  const p = parseFailure(text);
  const first = p.issues[0];
  const raw = first?.message ?? stripHead(p.summary);
  return clip(oneLine(raw), max);
}

// ───────────── v2 동사 거절 ─────────────

export function formatV2VerbFailure(tool: string, sent: unknown, failText: string, budget = 1400): string {
  const lines0 = failText.split("\n");
  let body: Obj = {};
  try { const p = JSON.parse(lines0[0]!.trim()); if (isObj(p)) body = p; } catch { body = { summary: lines0[0] ?? "" }; }
  const parsed = parseFailure(failText);
  const core = oneLine(withoutExample(stripHead(String(body.summary ?? parsed.summary))));
  const issues = parsed.issues.filter((i) => i.message.trim());
  const headMax = core.startsWith("Rejected: the interior layout for ") || core.startsWith("Rejected: the layout patch for ") ? LAYOUT_REJECTION_MAX : Math.max(560, budget - 500);
  const out: string[] = [`Rejected: ${tool} — ${clip(core, headMax)}`];
  if (issues.length > 1 || (issues.length === 1 && oneLine(issues[0]!.message) !== core)) {
    out.push(`Blocking issues (${issues.length}):`);
    issues.slice(0, 6).forEach((i, k) => out.push(`${k + 1}. ${i.code ? `[${i.code}] ` : ""}${clip(oneLine(i.message), 200)}`));
  }
  const off = offendingArgs(sent, [core, ...issues.map((i) => i.message)]);
  if (off.length) out.push(`You sent: ${off.map((o) => `${o.path}=${o.path === "x,y" ? String(o.value) : show(o.value)}`).join(" · ")}`);
  const warnings = (Array.isArray(body.warnings) ? body.warnings : []).map((w) => oneLine(String(w))).filter((w) => w && oneLine(withoutExample(w)) !== core);
  const ignored: string[] = [];
  const otherWarnings: string[] = [];
  for (const w of warnings) {
    if (w.startsWith("알 수 없는 hints.") && w.endsWith(" 는 무시했다")) {
      ignored.push(w.slice("알 수 없는 ".length, -" 는 무시했다".length));
    } else {
      otherWarnings.push(w);
    }
  }
  const notes = [...(ignored.length ? [`ignored unknown ${ignored.join(", ")}`] : []), ...otherWarnings];
  const left = Math.max(200, budget - out.join("\n").length);
  if (notes.length) out.push(`Tool notes: ${clip(notes.join(" · "), Math.floor(left * 0.7))}`);
  if (typeof body.next === "string" && body.next.trim()) {
    out.push(`Next: ${clip(oneLine(body.next), Math.floor(left * 0.3))}`);
  }
  const known = new Set(["ok", "summary", "warnings", "missingArt", "next", "machineChecks", "issues", "notFailure"]);
  const others = Object.fromEntries(Object.entries(body).filter(([k, v]) => !known.has(k) && v !== undefined && !(Array.isArray(v) && !v.length)));
  if (Object.keys(others).length) out.push(`Other result fields: ${clip(JSON.stringify(others), 500)}`);
  const extra = lines0.slice(1).filter((l) => l.trim());
  if (extra.length) out.push(...extra);
  return out.join("\n");
}
