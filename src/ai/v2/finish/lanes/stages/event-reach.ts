// 걸어 닿지 못하는 진행 이벤트(전투·스위치·아이템·엔딩 — 출하 검사 critical-unreachable)는 닿는 빈 바닥으로(repairEventReach).
// 경로를 다시 짓지 않는 판(전투가 든 단계라 build_blueprint_path 가 건너뜀)에도 돈다 — 2026-10-29 vm4 argon jrpg: 동굴 잡몹 (6,9)가 바위 속에 갇혔다.
import type { FinishStage } from "../../types";
import { unreachableEvents } from "../../../judge/eventReach";
import { repairEventReach } from "../../../place/reachRepairs";
import { recordArtGaps } from "@/project/artGap";

const PROGRESS_KINDS = new Set(["battleProcessing", "setSwitch", "changeItem", "triggerEnding"]);
const TRANSFER_KINDS = new Set(["transfer"]);

function hasCommandKind(node: unknown, kinds: ReadonlySet<string>): boolean {
  if (Array.isArray(node)) return node.some((x) => hasCommandKind(x, kinds));
  if (!node || typeof node !== "object") return false;
  const r = node as Record<string, unknown>;
  if (typeof r.kind === "string" && kinds.has(r.kind)) return true;
  return Object.values(r).some((v) => v && typeof v === "object" && hasCommandKind(v, kinds));
}

export const stage: FinishStage = {
  id: "event-reach", phase: "lane-map", order: 150,
  run(ctx, mapId) {
    const { env, notes, run } = ctx;
    const live = env.ctx.project.maps[mapId];
    const progress = (ev: NonNullable<typeof live>["events"][number]) => {
      const pages = ev.pages ?? [];
      const acts = pages.some((p) => { const t = p.trigger as unknown; const k = typeof t === "string" ? t : (t as { kind?: string } | undefined)?.kind; return k !== "auto" && k !== "autorun" && k !== "parallel"; });
      return acts && hasCommandKind(pages, PROGRESS_KINDS) && !hasCommandKind(pages, TRANSFER_KINDS);
    };
    const lost = live ? unreachableEvents(env.ctx.project, mapId).filter((id) => { const ev = live.events.find((e) => e.id === id); return !!ev && progress(ev); }) : [];
    if (lost.length) {
      const fixed = repairEventReach(run, mapId, lost);
      for (const m of fixed.moved) notes.push(`${ctx.map.name}: 닿지 못하던 ${m}`);
      recordArtGaps(ctx.session, fixed.noArt);
    }
  },
};
