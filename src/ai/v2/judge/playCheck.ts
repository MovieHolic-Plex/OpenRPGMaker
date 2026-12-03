// 조수 v2 끝맺음 관문의 「끝까지 플레이되는가」 — 엔진 게임 검사(runGameCheck)의 자동 플레이 결과 중 엔딩에 못 가는 막힘(autoplay-failed)만 관문 문제로 올린다.
//
// 왜(2026-11-09 assistant-reward 기준선 16판): 몬스터 수집 두 판은 자동 플레이가 「걸어갈 길이 없다」로 엔딩에 못 닿았는데 «완료»로 끝났다.
// 끝맺음 관문(v2GateProblems)은 정적 출하 검사만 보고 자동 플레이를 부르지 않았다. 경고·판정 보류(autoplay-script-gated)는 막지 않는다 — 거짓 막힘으로 조수를 세우지 않는다.
// 자동 플레이 시간 상한 초과는 «게임이 막혔다»는 증거가 아니라 검사기 쪽 한계라 올리지 않는다(그래서 예산을 낮춰도 거짓 막힘은 없고 늦게 드러나는 막힘을 놓칠 뿐이다).
// 2026-11-12 r1w-fun: 자동 플레이가 계획표의 좌표로 그림 없는 «번호 쪽지» 를 찾아가 «엔딩 도달» 을 냈고, 눈가림 판정자는 2단계에서 막혔다.
// 그래서 이 관문의 자동 플레이는 정직한 플레이다(qa/gameCheck/honestPlay.ts — 보이는 것과 읽은 글만 쓴다). 멈춘 까닭이 갈래(variant)가 되어 모델이 받는 글이 갈린다.
// 비용: 기준선 16판에서 한 번 70~600ms(몬스터 캠페인 한 판 6초), 최악은 예산 한 번 + 회복 재실행.
import { runGameCheck } from "@/qa/gameCheck";
import { runSwitchPlay } from "@/qa/gameCheck/autoPlay";
import { allPages, visitPageCommands } from "@/qa/gameCheck/walk";
import { MVP_REACHED_SWITCH } from "@/project/gameBlueprint";
import { endsAtMvp } from "./blueprintScale";
import { honestCauseOf } from "@/qa/gameCheck/honestPlay";
import { whereText } from "@/qa/gameCheck/types";
import type { Project } from "@/project/types";
import type { Finding } from "./finding";

export const AUTOPLAY_GATE_PREFIX = "game:autoplay:";
const PLAY_CHECK_BUDGET_MS = 90_000;
const TIMED_OUT = "자동 플레이 시간 상한 초과";

function failedStepKey(message: string): string {
  if (message.startsWith("자동 플레이(")) {
    const marker = ")가 「";
    const start = message.indexOf(marker);
    if (start >= 0) {
      const from = start + marker.length;
      const end = message.indexOf("」에서 실패했습니다", from);
      if (end > from) return message.slice(from, end);
    }
  }
  return message.slice(0, 80);
}

/** 막힌 실행·단계마다 하나 — target.ref 가 그 단계다(관문 열쇠가 된다). */
export function playProblems(project: Project): readonly Finding[] {
  try {
    const report = runGameCheck(project, { autoPlayBudgetMs: PLAY_CHECK_BUDGET_MS, honestPlay: true });
    const seen = new Set<string>();
    const out: Finding[] = [];
    for (const finding of report.findings) {
      if (finding.code !== "autoplay-failed" || finding.message.includes(TIMED_OUT)) continue;
      const key = failedStepKey(finding.message);
      if (seen.has(key)) continue;
      seen.add(key);
      const where = whereText(finding.where);
      const cause = honestCauseOf(finding.message);
      out.push({
        judge: "play", id: "autoplay", ...(cause ? { variant: cause } : {}), target: { ref: key }, severity: "block", owner: "model",
        ko: `[끝까지 플레이 불가] ${finding.message}${where ? ` (${where})` : ""} — 플레이어가 엔딩까지 걸어서 갈 수 있어야 «완성»이다: 막힌 곳의 길(문·길 잇기·이동 칸)이나 그 단계의 스위치를 켜는 이벤트를 고친 뒤 다시 확인한다. 고치지 못하면 «완성»이라고 쓰지 말고 막힌 곳을 보고에 적는다.`,
      });
    }
    return [...out, ...mvpEndProblems(project)];
  } catch { return []; }
}

/**
 * 첫 판 MVP 는 엔딩이 없어 엔진 검사의 자동 플레이가 목표를 갖지 않는다 — 끝 지점 스위치(mvp_reached)를 켜는 이벤트까지 걸어서 가는지 따로 본다.
 * 왜(2026-11-23 mvp-first-start 후 측정 호러): 끝 지점을 켜는 미술관 정문까지 «걸어갈 길이 없다» 였는데 조수는 «MVP 까지 만들었다» 로 끝냈다.
 * 끝 지점 스위치가 아직 없으면(끝맺음이 마지막 단계에 붙이기 전) 막지 않는다. 시간 상한 초과는 위와 같이 올리지 않는다.
 */
function mvpEndProblems(project: Project): Finding[] {
  if (!endsAtMvp(project)) return [];
  let target: Parameters<typeof runSwitchPlay>[2] | undefined;
  for (const page of allPages(project)) {
    if (target || !page.map || !page.event) continue;
    visitPageCommands(page, (visit) => { if (!target && visit.command.kind === "setSwitch" && visit.command.switchId === MVP_REACHED_SWITCH && visit.command.value !== false) target = visit; });
  }
  if (!target) return [];
  const run = runSwitchPlay(project, "첫 판 끝 지점", target, MVP_REACHED_SWITCH, PLAY_CHECK_BUDGET_MS);
  const detail = run.failure ? `${run.failure.goal}: ${run.failure.detail}` : "";
  if (run.ok || detail.includes(TIMED_OUT)) return [];
  const where = whereText(target.where);
  return [{
    judge: "play", id: "autoplay", target: { ref: `mvp:${MVP_REACHED_SWITCH}` }, severity: "block", owner: "model",
    ko: `[첫 판 끝 지점까지 플레이 불가] ${detail}${where ? ` (끝 지점: ${where})` : ""} — 플레이어가 시작에서 끝 지점 이벤트까지 걸어서 갈 수 있어야 «MVP 까지 만들었다» 고 쓸 수 있다: 막힌 길(문·길 잇기·이벤트 자리)을 고친 뒤 다시 확인한다.`,
  }];
}
