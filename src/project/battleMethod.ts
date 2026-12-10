/**
 * 전투 대개념 2축 정립 — 「교전 공간(무대 전환 vs 맵 현장)」 × 「세부 조작 방식(4종)」.
 * - 무대 전환 전투(stage): "side"(측면 파티) / "monster"(몬스터 대치) → 무대 배틀러 시트·전투 배경·창 스킨 사용
 * - 맵 현장 전투(field): "fieldCommand"(현장 커맨드) / "action"(실시간 액션) → 공용 4방향 필드 보행 칩셋·실제 맵 타일 사용
 */
import { resolveSkinId } from "@/battle/skins/registry";
import { normalizeActionCombatConfig } from "@/project/actionCombat";
import { applyFieldCommandPreset, normalizeFieldCommandConfig } from "@/project/fieldCommandCombat";
import type { GameDesignBrief } from "@/project/gameDesignBrief";
import type { Project } from "@/project/types";

export type BattleStageKind = "stage" | "field";
export type BattleMethod = "side" | "monster" | "fieldCommand" | "action";

export const BATTLE_STAGE_LABELS: Readonly<Record<BattleStageKind, string>> = {
  stage: "무대 전환 전투",
  field: "맵 현장 전투",
};

export const BATTLE_STAGE_METHODS: Readonly<Record<BattleStageKind, readonly BattleMethod[]>> = {
  stage: ["side", "monster"],
  field: ["fieldCommand", "action"],
};

export const BATTLE_METHOD_LABELS: Readonly<Record<BattleMethod, string>> = {
  side: "측면 파티",
  monster: "몬스터 대치",
  fieldCommand: "현장 커맨드",
  action: "실시간 액션",
};

/** 저장된 설정에서 주 전투 방식을 읽는다 — 맵 현장(현장 커맨드 · 실시간 액션) 우선, 그다음 몬스터 대치, 기본 측면 파티. */
export function battleMethodOf(project: Pick<Project, "system">): BattleMethod {
  if (project.system.fieldCommand?.enabled === true) return "fieldCommand";
  if (project.system.actionCombat?.enabled === true) return "action";
  return resolveSkinId(project.system.battleUiStyle) === "pokemon" ? "monster" : "side";
}

export function battleStageOf(project: Pick<Project, "system">): BattleStageKind {
  const method = battleMethodOf(project);
  return method === "fieldCommand" || method === "action" ? "field" : "stage";
}

/** 맵 위에서 곧바로 싸우며 4방향 필드 보행 칩셋을 주 전투 외형으로 쓰는가(현장 커맨드 · 실시간 액션 공통). */
export function isFieldBattleMode(project: Pick<Project, "system">): boolean {
  return battleStageOf(project) === "field";
}

export function isFieldCommandMode(project: Pick<Project, "system">): boolean {
  return battleMethodOf(project) === "fieldCommand";
}

export function isActionBattleMode(project: Pick<Project, "system">): boolean {
  return battleMethodOf(project) === "action";
}

/** 방식 하나로 화면·규칙·현장 스위치를 상호 배타적으로 맞춘다(기존 세부 수치는 보존한 채 enabled 만 전환). */
export function applyBattleMethod(draft: Pick<Project, "system">, method: BattleMethod): void {
  if (method === "fieldCommand") {
    delete draft.system.battleUiStyle;
    delete draft.system.battleModel;
    const prev = draft.system.fieldCommand;
    draft.system.fieldCommand = prev
      ? (normalizeFieldCommandConfig({ ...prev, enabled: true }) ?? applyFieldCommandPreset("tacticalMove"))
      : applyFieldCommandPreset("tacticalMove");
    if (draft.system.actionCombat?.enabled) {
      draft.system.actionCombat = { ...draft.system.actionCombat, enabled: false };
    }
    return;
  }

  if (method === "action") {
    delete draft.system.battleUiStyle;
    delete draft.system.battleModel;
    if (draft.system.fieldCommand?.enabled) {
      draft.system.fieldCommand = normalizeFieldCommandConfig({ ...draft.system.fieldCommand, enabled: false });
    }
    draft.system.actionCombat = normalizeActionCombatConfig({ ...(draft.system.actionCombat ?? {}), enabled: true }) ?? { enabled: true };
    return;
  }

  if (draft.system.fieldCommand?.enabled) {
    draft.system.fieldCommand = normalizeFieldCommandConfig({ ...draft.system.fieldCommand, enabled: false });
  }
  if (draft.system.actionCombat?.enabled) {
    draft.system.actionCombat = { ...draft.system.actionCombat, enabled: false };
  }
  if (method === "monster") {
    draft.system.battleUiStyle = "pokemon";
    draft.system.battleModel = "gen1";
  } else {
    delete draft.system.battleUiStyle;
    delete draft.system.battleModel;
  }
}

/** 새 게임 기획(컨셉 상세 · 빠른 인터뷰 · 5블레이드 조합)에서 현장 커맨드 전투를 선택했는지 판정한다. */
export function briefRequestsFieldCommand(brief: Pick<GameDesignBrief, "presetId" | "summary" | "answers" | "interview"> | undefined): boolean {
  if (!brief || brief.presetId !== "adventure-jrpg") return false;
  const hay = [
    brief.summary,
    brief.answers?.activity?.text,
    brief.interview?.concept,
    brief.interview?.notes,
  ].filter(Boolean).join(" ");
  return /현장\s*커맨드|심리스\s*(?:필드\s*|현장\s*)?전투|공간\s*합체기|필드\s*커맨드/.test(hay);
}

/** 새 게임 기획(컨셉 상세 · 빠른 인터뷰 · 5블레이드 조합)에서 실시간 2D 액션 전투를 선택했는지 판정한다. */
export function briefRequestsActionCombat(brief: Pick<GameDesignBrief, "presetId" | "summary" | "answers" | "interview"> | undefined): boolean {
  if (!brief || brief.presetId !== "adventure-jrpg") return false;
  const hay = [
    brief.summary,
    brief.answers?.activity?.text,
    brief.interview?.concept,
    brief.interview?.notes,
  ].filter(Boolean).join(" ");
  return /실시간\s*(?:2D\s*)?액션|스윙[·\s]*패링|직접\s*타격\s*액션/.test(hay);
}
