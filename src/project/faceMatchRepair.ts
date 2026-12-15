import { decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { reconcileFaceWithCharset } from "@/assets/reviewedCharsetFaces";
import { nestedCommandLists } from "@/project/authoredCommandIndex";
import { resolveEventAppearanceGraphic } from "@/project/characterAppearances";
import type { Command, EventPage, Project } from "@/project/types";

export interface FaceMatchRepairResult {
  /** 고친 배우 얼굴 수. */
  readonly actors: number;
  /** 고친(바꾸거나 뺀) NPC 대화 얼굴 수. */
  readonly eventFaces: number;
}

/**
 * 저장본의 얼굴을 걷기 그림의 **검토된 짝**(공용 대응표)에 맞춘다. 로드 때 돈다(store·헤드리스 정규화).
 *
 * 배경(2026-09-28 전수 조사, 프로젝트 337곳): 배우 얼굴 3,085건 중 2,602건, NPC 대화 얼굴 1,520건 중 442건이
 * 걷기 그림과 다른 인물이었다. 옛 기본값("이름이 같은 시트가 짝")과 옛 도구 추정("어느 시트든 People1 같은 번호")이
 * 만든 것이다. 사용자 결정: 불러올 때 짝과 다르면 전부 자동 교정.
 *
 * 규칙은 reconcileFaceWithCharset 하나다 — 짝이 있으면 짝으로, 대응표가 "얼굴 없음" 이면 얼굴을 뺀다.
 * 대응표가 모르는 그림(업로드 차셋)이나 번들이 아닌 얼굴(업로드·생성 초상·표정 세트)은 건드리지 않는다.
 *
 * NPC 는 **페이지의 첫 얼굴만** 본다. 그 얼굴이 이 NPC 자신의 얼굴이다. 뒤따르는 얼굴은 컷신이 다른 화자로
 * 바꾼 것일 수 있어 걷기 그림과 비교할 근거가 없다.
 */
export function repairFaceMatches(project: Project): FaceMatchRepairResult {
  let actors = 0;
  for (const actor of project.database.actors) {
    if (!actor.faceResourceId || !actor.characterResourceId || actor.appearanceId) continue;
    const reconciled = reconcileFaceWithCharset(actor.faceResourceId, actor.characterResourceId, actor.characterIndex ?? 0);
    if (reconciled.faceResourceId === actor.faceResourceId) continue;
    if (reconciled.faceResourceId === null) delete actor.faceResourceId;
    else actor.faceResourceId = reconciled.faceResourceId;
    actors += 1;
  }
  let eventFaces = 0;
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      for (const page of event.pages ?? []) {
        if (repairPageFace(project, event.name, page)) eventFaces += 1;
      }
    }
  }
  return { actors, eventFaces };
}

function replaceAllMatchingFacesOnPage(
  commands: Command[],
  oldResourceId: string,
  newResourceId: string | null,
): void {
  for (let i = 0; i < commands.length; i += 1) {
    const cmd = commands[i]!;
    if (cmd.kind === "changeFace" && !cmd.appearanceId && cmd.resourceId === oldResourceId) {
      if (newResourceId === null) {
        commands.splice(i, 1);
        i -= 1;
        continue;
      }
      commands[i] = { ...cmd, resourceId: newResourceId };
      continue;
    }
    for (const branch of nestedCommandLists(cmd)) {
      replaceAllMatchingFacesOnPage(branch as Command[], oldResourceId, newResourceId);
    }
  }
}

function repairPageFace(project: Project, eventName: string | undefined, page: EventPage): boolean {
  const graphic = page.graphic ? resolveEventAppearanceGraphic(project, page.graphic) : undefined;
  const sprite = graphic && !graphic.transparent ? graphic.sprite : undefined;
  if (!sprite || sprite.type !== "bundled" || !sprite.id) return false;
  const found = firstFace(page.commands, eventName?.trim() || "");
  if (!found || !found.command.resourceId || found.command.appearanceId) return false;
  const oldResourceId = found.command.resourceId;
  const characterIndex = decodeCharsetFrameIndex(graphic!.pattern ?? 0).characterIndex;
  const reconciled = reconcileFaceWithCharset(oldResourceId, sprite.id, characterIndex);
  if (reconciled.faceResourceId === oldResourceId) return false;
  replaceAllMatchingFacesOnPage(page.commands, oldResourceId, reconciled.faceResourceId);
  return true;
}

type FaceCommand = Extract<Command, { kind: "changeFace" }>;

function collectFollowingSpeakers(
  commands: readonly Command[],
  startIndex: number,
  out: { speakers: Set<string>; hasUnnamed: boolean; crossedBranch: boolean },
): void {
  for (let i = startIndex; i < commands.length; i += 1) {
    const command = commands[i]!;
    if (command.kind === "changeFace") return;
    if (command.kind === "text") {
      const speaker = command.speaker?.trim();
      if (speaker) out.speakers.add(speaker);
      else out.hasUnnamed = true;
      return;
    }
    const branches = nestedCommandLists(command);
    if (branches.length > 0) {
      out.crossedBranch = true;
      for (const branch of branches) collectFollowingSpeakers(branch, 0, out);
      return;
    }
  }
}

function portraitBelongsToEventAfterReset(commands: readonly Command[], index: number, eventName: string): boolean {
  const seen = { speakers: new Set<string>(), hasUnnamed: false, crossedBranch: false };
  collectFollowingSpeakers(commands, index + 1, seen);
  for (const speaker of seen.speakers) {
    if (speaker !== eventName) return false;
  }
  if (seen.speakers.has(eventName)) return true;
  // 분기 너머로 화자가 확정되지 않았으면 다른 화자 초상일 수 있으므로 보존한다.
  if (seen.crossedBranch) return false;
  return seen.hasUnnamed;
}

/** 실행 순서상 첫 비어 있지 않은 changeFace. 앞쪽 내레이션 초기화(resourceId "") 뒤에는 이 이벤트 화자의 대사 얼굴만 고친다. */
function firstFace(
  commands: Command[],
  eventName: string,
  state: { seenReset: boolean } = { seenReset: false },
): { readonly list: Command[]; readonly index: number; readonly command: FaceCommand } | undefined {
  for (let index = 0; index < commands.length; index += 1) {
    const command = commands[index]!;
    if (command.kind === "changeFace") {
      if (!command.resourceId && !command.appearanceId) {
        state.seenReset = true;
        continue;
      }
      if (state.seenReset && eventName && !portraitBelongsToEventAfterReset(commands, index, eventName)) {
        continue;
      }
      return { list: commands, index, command };
    }
    for (const branch of nestedCommandLists(command)) {
      const nested = firstFace(branch as Command[], eventName, state);
      if (nested) return nested;
    }
  }
  return undefined;
}

