// 청사진 경로(+ 회복 길) 자동 짓기(session.buildPath, 한 실행에 한 번).
import type { FinishStage } from "../types";
import { BLUEPRINT_PATH_IDS, eventGives } from "../../story/blueprint";
import { battleSites, healingSources } from "../../judge/combatChecks";
import { worldOf } from "../../place/world";
import type { Project } from "@/project/types";

/** 모델이 이미 비-스캐폴딩(non-ev_chain_*) 이벤트나 공통 이벤트로 엔딩 호출(triggerEnding)을 직접 저작했는지 확인한다. */
function hasAuthoredEndingFlow(project: Project): boolean {
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events ?? []) {
      if (ev.id.startsWith("ev_chain_")) continue;
      if (eventGives(project, ev).ends) return true;
    }
  }
  return false;
}

/** 이미 모델이 직접 엔딩 흐름을 완성한 경우, 과거 스캐폴딩이 남긴 고아 ev_chain_* 스텁만 걷어낸다. */
function pruneObsoleteChainStubs(project: Project): number {
  let pruned = 0;
  for (const map of Object.values(project.maps)) {
    const before = (map.events ?? []).length;
    map.events = (map.events ?? []).filter((ev) => !ev.id.startsWith("ev_chain_"));
    pruned += before - map.events.length;
  }
  return pruned;
}

export const stage: FinishStage = {
  id: "auto-path", phase: "blueprint", order: 40,
  async run(ctx) {
    const { env, session, done } = ctx;
    // 전투가 있는데 회복할 길이 0(출하 검사 combat-no-healing)도 경로 짓기가 고친다(build_blueprint_path 끝의 ensureHealingAccess) — 경로 막힘이 없어도 부른다.
    const noHealing = battleSites(env.ctx.project).length > 0 && healingSources(env.ctx.project).length === 0;
    const walked = ctx.walked;
    // 모델이 이미 자체 이벤트로 엔딩 호출(triggerEnding)을 저작한 경우(다중 엔딩·호감도 루프·직접 배치 NPC 등),
    // 자동 build_blueprint_path 로 기존 NPC·이벤트를 덮어쓰거나 삭제하지 않는다(2026-12-07 연애 R1 rom1-09·rom1-11).
    if (!noHealing && hasAuthoredEndingFlow(env.ctx.project)) {
      const pruned = pruneObsoleteChainStubs(env.ctx.project);
      if (pruned > 0) done.push(`직접 저작된 엔딩 흐름 보존 — 오래된 스캐폴딩 ev_chain_* ${pruned}개 정리`);
      return;
    }
    if (session.buildPath && !session.autoPathDone && (noHealing || walked.some((b) => BLUEPRINT_PATH_IDS.has(b.id)))) {
      if (worldOf(env.ctx.project)?.staticOutdoor && walked.some((b) => b.id === "blueprint-place-missing")) {
        done.push("정적 야외 맵(staticOutdoor)이 아직 없어 청사진 경로 자동 짓기를 보류했다 — 빠진 야외 맵을 spec.villageCanvas 로 먼저 지은 뒤 다시 진행한다.");
        return;
      }
      session.autoPathDone = true;
      const built = await session.buildPath([...walked.map((b) => b.id), ...(noHealing ? ["combat-no-healing"] : [])].join(","));
      if (!built.ok && worldOf(env.ctx.project)?.staticOutdoor && walked.some((b) => b.id === "blueprint-place-missing")) {
        session.autoPathDone = false;
      }
      env.emit({ type: "execution_status", name: "v2.blueprint.auto_path", ok: built.ok, summary: `청사진 경로 자동 짓기 — ${built.summary.slice(0, 300)}` });
      done.push(built.ok ? `경로: ${built.summary.slice(0, 600)}` : `경로 짓기 실패: ${built.summary.slice(0, 400)} — 이 이유를 고친 뒤 build_blueprint_path 를 부른다.`);
    }
  },
};
