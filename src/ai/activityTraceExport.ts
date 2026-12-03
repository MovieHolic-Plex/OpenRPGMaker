import { activityPayload, activityText, type ActivityEntry, type ActivityTrace } from "./activityTrace";
import { isFlowStatusName } from "./v2/turn/flowLog";

/** Project receipts individually: sanitizing a whole trace would truncate its entries array. */
export function projectActivityTrace(trace: ActivityTrace, actor?: string): ActivityTrace {
  const entries = trace.entries.filter(entry => !actor || entry.actor === actor).map(entry => ({
    ...entry, summary: activityText(entry.summary),
    ...(entry.input === undefined ? {} : { input: activityPayload(entry.input) }),
    ...(entry.output === undefined ? {} : { output: activityPayload(entry.output) }),
  }));
  const actors = Object.fromEntries(Object.entries(trace.actors).filter(([id]) => !actor || id === actor)
    .map(([id, label]) => [id, activityText(label)]));
  return { ...trace, title: activityText(trace.title), actors, entries, bytes: JSON.stringify(entries).length };
}

interface FlowPayloadShape {
  readonly stage?: string;
  readonly where?: string;
  readonly decision?: string;
  readonly why?: string;
  readonly prompt?: string;
}

function asFlowPayload(entry: ActivityEntry): FlowPayloadShape | null {
  if (entry.kind !== "flow" && !isFlowStatusName(entry.name)) return null;
  if (!entry.output || typeof entry.output !== "object") return null;
  return entry.output as FlowPayloadShape;
}

function offsetText(startedAt: number, at: number): string {
  const deltaMs = Math.max(0, at - startedAt);
  return `+${(deltaMs / 1000).toFixed(2)}s`;
}

/**
 * 개발 에이전트에게 그대로 붙여넣기(Ctrl+V)해 디버깅하기 좋은 자가완결(Self-contained) 실행 흐름 로그.
 * - 상단 메타(원문 프롬프트, 실행 통계, 오류/도구/흐름 건수)
 * - 흐름 결정 인덱스(Flow Path Summary): 시간순 분기·파일 좌표·사유를 한눈에 훑는 목차
 * - 상세 이벤트 타임라인: 중복을 감수하고 모든 흐름·도구·상태·응답·오류 페이로드를 시간순 전문 출력
 */
export function formatActivityTraceText(trace: ActivityTrace, actor?: string): string {
  const record = projectActivityTrace(trace, actor);
  const label = (id: string) => record.actors[id] ?? (id === "system" ? "실행" : id);
  const flowEntries = record.entries.filter(entry => entry.kind === "flow" || isFlowStatusName(entry.name));
  const toolEntries = record.entries.filter(entry => entry.kind === "tool");
  const errorEntries = record.entries.filter(entry => entry.status === "error");
  const totalSec = ((Math.max(record.updatedAt, record.startedAt) - record.startedAt) / 1000).toFixed(2);

  const lines: string[] = [
    "=== OPRN Studio · AI Event Flow Trace ===",
    `프롬프트: ${record.title}`,
    `실행 ID: ${record.id}`,
    `프로젝트: ${record.projectId}`,
    `상태: ${record.phase} · 소요: ${totalSec}s`,
    `범위: ${actor ? label(actor) : "전체 실행"}`,
    `시작: ${new Date(record.startedAt).toISOString()} · 갱신: ${new Date(record.updatedAt).toISOString()}`,
    `집계: 전체 ${record.entries.length}건 (흐름 ${flowEntries.length} · 도구 ${toolEntries.length} · 오류 ${errorEntries.length} · 상한 생략 ${record.dropped}건)`,
    "그림은 참조만 포함합니다.",
    "",
  ];

  if (flowEntries.length > 0) {
    lines.push("--- [1] Flow Decision Path (프롬프트 → 분기 흐름 요약) ---");
    for (const entry of flowEntries) {
      const flow = asFlowPayload(entry);
      const where = flow?.where ? ` @ ${flow.where}` : "";
      const why = flow?.why ? ` | why: ${flow.why}` : "";
      const tag = entry.status === "error" ? " [ERR]" : "";
      lines.push(`${offsetText(record.startedAt, entry.at)} ${entry.name}${tag} :: ${entry.summary}${where}${why}`);
    }
    lines.push("");
  }

  lines.push("--- [2] Full Event Timeline (상세 이벤트 전문) ---");
  for (let i = 0; i < record.entries.length; i += 1) {
    const entry = record.entries[i]!;
    const flow = asFlowPayload(entry);
    const dur = entry.durationMs === undefined ? "" : ` · ${entry.durationMs}ms`;
    lines.push(
      `#${i + 1} ${offsetText(record.startedAt, entry.at)} (${new Date(entry.at).toISOString()}) · ${label(entry.actor)} · [${entry.kind}] ${entry.name} · ${entry.status}${dur}`,
      `요약: ${entry.summary}`,
    );
    if (flow?.where || flow?.decision || flow?.why) {
      const metaParts = [
        flow.where ? `where=${flow.where}` : "",
        flow.decision ? `decision=${flow.decision}` : "",
        flow.why ? `why=${flow.why}` : "",
      ].filter(Boolean);
      lines.push(`흐름: ${metaParts.join(" | ")}`);
    }
    if (entry.input !== undefined) lines.push("입력:", JSON.stringify(entry.input, null, 2));
    if (entry.output !== undefined) lines.push("결과:", JSON.stringify(entry.output, null, 2));
    lines.push("");
  }
  return lines.join("\n");
}
