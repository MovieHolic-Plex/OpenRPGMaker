import { isMapDestruction } from "@/ai/approvalPolicy";
import type { PiApplyMode } from "@/ai/piAgent/applyMode";
import type { MapRunLockRegion } from "@/ai/piAgent/mapRunLocks.mjs";
import type { PiProjectCheckpoint } from "@/ai/piAgent/protocol";
import { changedProjectKeys, PI_MAP_LOSS_DECLINED_PREFIX, restoreCheckpointProject } from "@/ai/piAgent/protocol";
import { findRegionWriteViolation } from "@/ai/piAgent/regionWriteGuard";
import { mapLossConfirmRequest } from "@/ai/mapDestructionConfirm";
import { applyProposedProject, captureApplyAuthority } from "@/editor/tools/applyChangesetToStore";
import { describeMergeConflicts } from "@/project/projectMerge";
import { adoptSpatialToolProof } from "@/editor/tools/spatialToolState";
import { waitForMapGestureIdle } from "@/editor/mapGestureState";
import { isUntouchedMap } from "@/project/projectBlankness";
import type { Project } from "@/project/types";
import { registerAssistantDecision, requestAssistantDecisionDetailed } from "./aiDecisionPrompt";
import { createPendingReviewPrompt } from "./aiPendingReview";
import { openWideChangeViewer } from "./aiChangePreview";
import type { PiCommandSurface } from "./aiPiAgentCommand";

/**
 * A single serialized authoring lineage. Never recapture authority from unrelated live edits.
 * 단, 같은 프로젝트 안에서 사람이나 다른 맵의 실행이 그 사이 고친 것은 거절하지 않고 3-way 병합으로 살린다
 * (`rebase` — 겹친 자리는 스토어 값을 남기고 작업 과정에 적는다). 다음 체크포인트의 계보는 병합 결과다.
 */
export function createPiPublication(base: Project, mode: PiApplyMode, surface: PiCommandSurface, presentation?: {
  humanEdits?: import("@/editor/assistantHumanEdits").AssistantHumanEdits;
  lockRegion?: MapRunLockRegion | null;
  turnStartMapIds?: ReadonlySet<string>;
  initialAuthority?: ReturnType<typeof captureApplyAuthority>;
  lazyAuthority?: boolean;
  beforeApply(before: Project, next: Project): Promise<void>;
  afterApply(project: Project): void;
}) {
  let project = base;
  let captured = presentation?.initialAuthority ?? (presentation?.lazyAuthority ? null : captureApplyAuthority(base));
  const ensureAuthority = () => (captured ??= captureApplyAuthority(project));
  let count = 0;
  let queue: Promise<unknown> = Promise.resolve();
  // 사용자가 한 번 거절한 맵 소실 — 모델이 같은 맵을 또 지우려 하면 다시 묻지 않고 거절한다.
  const declinedLoss = new Set<string>();
  const approveStage = (next: Project, title: string): Promise<void> => new Promise((resolve, reject) => {
    surface.signal?.throwIfAborted();
    let unregister = () => {};
    let settled = false;
    const finish = (accepted: boolean, newMessage = false) => {
      if (settled) return;
      settled = true;
      unregister();
      surface.signal?.removeEventListener("abort", abort);
      prompt.root.remove();
      if (accepted) resolve();
      else reject(new Error(newMessage
        ? "새 메시지가 와서 단계 적용 확인을 그만두기로 닫았습니다. 이전에 적용한 단계는 유지됩니다."
        : "단계 적용을 중단했습니다. 이전에 적용한 단계는 유지됩니다."));
    };
    const abort = () => finish(false);
    const prompt = createPendingReviewPrompt({
      apply: () => finish(true), discard: () => finish(false),
      report: () => openWideChangeViewer({ before: project, after: next, mapId: surface.getCurrentMapId() ?? Object.keys(next.maps)[0] ?? "", title, state: "proposed" }),
    });
    prompt.root.querySelector("p")!.textContent = `답변 필요 · ${title} — 확인하고 적용하면 다음 단계로 진행합니다.`;
    (surface.appendReviewPrompt ?? surface.appendCard)(prompt.root);
    surface.setStatus("답변 필요");
    surface.signal?.addEventListener("abort", abort, { once: true });
    // 단계 확인도 사람 답을 기다리는 자리다 — 열린 카드 대장에 올려 새 메시지가 붙잡히지 않게 한다(aiDecisionPrompt).
    unregister = registerAssistantDecision({
      title, ...(surface.runKey !== undefined ? { runKey: surface.runKey } : {}),
      ...(surface.region !== undefined ? { region: surface.region } : {}),
      ...(surface.threadId !== undefined ? { threadId: surface.threadId } : {}), openedAt: Date.now(),
      answer: (accepted, via) => finish(accepted, via === "new-message"),
    });
  });
  const publish = async (checkpoint: PiProjectCheckpoint): Promise<Project> => {
    surface.signal?.throwIfAborted();
    if (mode === "review") throw new Error("검토 후 적용 모드는 실행 중 변경을 반영하지 않습니다.");
    const next = restoreCheckpointProject(project, checkpoint.project, checkpoint.unchangedKeys, checkpoint.unchangedTilesetIds);
    if (!changedProjectKeys(project, next).length) return project;
    if (presentation?.lockRegion) {
      const violation = findRegionWriteViolation(project, next, presentation.lockRegion, checkpoint.toolName, presentation.turnStartMapIds);
      if (violation) throw new Error(violation.summary);
    }
    if (mode === "step") await approveStage(next, checkpoint.label);
    const rawLoss = mapLossConfirmRequest(project, next);
    const linkedMapIds = new Set<string>();
    for (const m of Object.values(project.maps)) {
      const json = JSON.stringify(m.events ?? []);
      for (const id of Object.keys(project.maps)) {
        if (id !== m.id && json.includes(`"${id}"`)) linkedMapIds.add(id);
      }
    }
    const turnProtectedBefore: Project = {
      ...project,
      maps: Object.fromEntries(
        Object.entries(project.maps).filter(([id]) => {
          const initial = base.maps[id];
          if (initial === undefined || isUntouchedMap(initial)) return false;
          // 시작 맵도 아니고 이벤트도 없고 다른 맵 포털과도 연결되지 않은 고아 빈 껍데기 맵은 정리 삭제 시 모달로 30분 멈추지 않게 한다.
          if (id !== project.startMapId && (initial.events?.length ?? 0) === 0 && !linkedMapIds.has(id)) return false;
          return true;
        }),
      ),
    };
    const loss = mapLossConfirmRequest(turnProtectedBefore, next)
      ?? (isMapDestruction(checkpoint.toolName) ? { title: "맵 전체 청소 확인", message: "맵의 타일을 전부 비웁니다. 계속할까요?", confirmLabel: "전체 청소", cancelNotice: "맵 청소를 취소했습니다." } : null);
    if (loss && mode !== "yolo" && mode !== "auto") {
      const lostIds = "removedMapIds" in loss ? [...loss.removedMapIds, ...loss.emptiedMapIds] : [];
      const repeat = lostIds.length > 0 && lostIds.every(id => declinedLoss.has(id));
      const decision = repeat ? { accepted: false, via: "button" as const } : surface.decide
        ? { accepted: await surface.decide({ title: loss.title, message: loss.message, lostMapIds: lostIds }), via: "button" as const }
        : await requestAssistantDecisionDetailed(surface, { title: loss.title, message: loss.message, confirmLabel: loss.confirmLabel, cancelLabel: "그만두기", danger: true });
      if (!decision.accepted) {
        lostIds.forEach(id => declinedLoss.add(id));
        const byNewMessage = decision.via === "new-message";
        if (!repeat) surface.appendProcess?.(byNewMessage
          ? `새 메시지가 와서 「${loss.title}」 카드를 그만두기로 닫았어요 — 그 변경만 빼고 나머지 작업은 계속합니다.`
          : `${loss.cancelNotice} 나머지 작업은 계속합니다.`);
        // 머리가 붙은 거절은 워커가 그 변경만 되돌리고 실행을 잇는다 — 작업 전체를 멈추는 건 중단 버튼이다.
        // 새 메시지로 닫힌 거절은 조수가 그 사실을 다음 차례에 읽는다(워커가 이 문장을 도구 실패로 돌려준다).
        throw new Error(`${PI_MAP_LOSS_DECLINED_PREFIX} ${byNewMessage
          ? `사용자가 확인 카드에 답하지 않고 새 메시지를 보내 카드가 「그만두기」로 닫혔습니다(${loss.cancelNotice}). 새 메시지는 이 실행이 끝난 뒤 처리됩니다.`
          : loss.cancelNotice}`);
      }
    }
    surface.signal?.throwIfAborted();
    await presentation?.beforeApply(project, next);
    surface.signal?.throwIfAborted();
    // 사용자가 지금 맵을 칠하거나 드래그·팬하는 중이면 제스처가 끝날 때까지 체크포인트 반영을 양보한다.
    await waitForMapGestureIdle(surface.signal);
    surface.signal?.throwIfAborted();
    adoptSpatialToolProof(next, checkpoint.spatialProof, project);
    const result = await applyProposedProject(next, {
      humanEdits: presentation?.humanEdits,
      base: ensureAuthority().base, baseline: ensureAuthority().baseline, source: "agent-milestone",
      summary: checkpoint.label, toolNames: [checkpoint.toolName],
      mapDestructionApproved: !!rawLoss || !!loss || mode === "yolo" || mode === "auto",
      skipSnapshot: mode !== "step" && count > 0,
      snapshotLabel: `AI ${checkpoint.label}`, snapshotMapId: surface.getCurrentMapId(),
      rebase: { lineage: project },
      ownedProposal: true,
      ...(surface.focus ? { focus: surface.focus } : {}),
      ...(presentation?.lockRegion ? { lockRegion: presentation.lockRegion } : {}),
      onApplied: applied => {
        project = applied.commitProject ?? applied.applied;
        // Invoked at the actual mutation boundary, before subscribers can edit the store.
        captured = captureApplyAuthority(project);
        count++;
      },
    });
    if (!result.ok) throw new Error(`적용 실패(${result.reason}): ${result.issue ?? "무결성 오류"}`);
    if (result.merge?.conflicts.length) surface.appendProcess?.(`다른 편집과 같은 자리를 바꿔 이미 반영된 쪽을 남겼어요: ${describeMergeConflicts(result.merge)}`);
    if (result.preservedCells) surface.appendProcess?.(`직접 편집한 ${result.preservedCells}칸을 보존했어요.`);
    presentation?.afterApply(project);
    surface.setStatus("실제 맵에 반영하며 작업 중…");
    return project;
  };
  return {
    get project() { return project; },
    get count() { return count; },
    get authority() { return ensureAuthority().base; },
    get baseline() { return ensureAuthority().baseline; },
    publish(checkpoint: PiProjectCheckpoint): Promise<Project> {
      const next = queue.then(() => publish(checkpoint));
      // 거부된 발행 하나가 줄을 막지 않게 한다. `queue = next` 였을 때는 한 번 거부되면 뒤의 모든 발행이
      // 같은 거부로 끝났다(2026-09-24 갤러리 호러 r4: set_life_flower 의 적용 검증 거부 뒤 set_title_screen·
      // set_opening·rename_switch… 전부가 그 도구의 「commonEvents[0]… color」 오류로 거부됐다 — 런타임은 되돌렸는데도).
      queue = next.catch(() => undefined);
      return next;
    },
  };
}
