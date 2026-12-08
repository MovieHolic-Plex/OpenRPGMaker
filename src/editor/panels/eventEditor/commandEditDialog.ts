import { newCommand } from "@/editor/eventActions";
import { m2CommandById } from "@/project/eventCommands/m2Catalog";
import { isContainerInsideCommand, moveCommandBetweenLists, resolveRootCommandBranchList } from "@/editor/eventCommandPaths";
import type { Command, Condition, GameEvent, MapId } from "@/project/types";
import { battleTroopError } from "@/project/battleAdmission";
import { validateEventDraftBody } from "@/editor/eventDraftValidator";
import { textBodyOf } from "@/project/io/rewriteLegacyDialogue";
import { store } from "@/project/store";
import { clearChildren, el } from "@/util/dom";
import { renderCommandBody } from "./commandBody";
import { SCRIPT_UNWRAP_EVENT } from "./commandBodyScript";
import { validateWeightedBranchForm } from "./commandBodyWeightedBranch";
import { validateChanceForm } from "./commandBodyChance";
import { validateBattleProcessingForm } from "./commandBodyDatabase";
import { renderCommandPreview } from "./commandPreview";
import { createPreviewSimState, type ActiveFace, type PreviewSimState } from "./previewSimulation";
import { commandLabel } from "./commandPicker";
import { timerConditionSignature } from "./timerConditionText";
import { openEventSubdialog } from "./subdialog";
import type { CommandListActions } from "./types";

type EventCommandEditDialogRequest = {
  readonly title?: string;
  readonly initial: Command;
  readonly onApply: (command: Command) => void;
  // 명령 추가/편집 모두 종류 select 를 잠근다(분기 유실·내부 kind 노출 방지).
  readonly lockKind?: boolean;
  // [중간-3] 이 명령 시점의 활성 얼굴(직전 changeFace). 문장 표시 프리뷰에 반영.
  readonly previewFace?: ActiveFace;
  /** 「명령으로 풀기」: replace the edited command with these commands (script → event commands). */
  readonly onExpand?: (commands: readonly Command[]) => void;
};

/** 상점은 진열·재고·옵션이 한 화면에 다 들어야 하는 특수 케이스 — 전체화면으로 연다. */
export function commandDialogWidth(command: Command): "narrow" | "wide" | "full" {
  return command.kind === "shop" ? "full" : "wide";
}

export function openEventCommandEditDialog(request: EventCommandEditDialogRequest): void {
  let stagedCommand = structuredClone(request.initial);
  openEventSubdialog({
    title: request.title ?? commandEditTitle(stagedCommand),
    testId: "event-command-edit-dialog",
    width: commandDialogWidth(stagedCommand),
    render: (body, close) => {
      const editor = el("div", {
        class: "event-command-edit-dialog",
        dataset: { testid: "event-command-edit-form" },
      });
      const formHost = el("div", { class: "event-command-edit-body" });
      const previewHost = el("div", {
        class: "event-command-preview-panel",
        dataset: { testid: "event-command-preview" },
      });
      const previewSimState: PreviewSimState = createPreviewSimState();
      const renderPreview = () => {
        const project = store.getCurrent();
        const current = stagedCommand;
        const forkMissing = current.kind === "fork" && hasUnselectedSwitch(current.condition);
        const battleMissing = current.kind === "battleProcessing"
          && (current.troopSource === "variable"
            ? !project.variables.some((variable) => variable.id === current.troopVariableId)
            : Boolean(battleTroopError(project, current.troopId)));
        const requiredMissing = forkMissing || battleMissing || commandRequiredProblems(current).length > 0;
        ok.disabled = forkMissing;
        ok.setAttribute("aria-disabled", String(requiredMissing));
        if (requiredShown) syncRequired();
        clearChildren(previewHost);
        // 새 애니메이션 표시면은 편집 본문이 재생기를 직접 갖는다. 여기서 한 번 더 그리면
        // 같은 연출이 한 모달에 둘 생긴다 — 표시면은 하나만 둔다.
        // 스크립트 카드는 요약·흐름·예시를 스스로 그린다 — 일반 미리보기 칸은 중복이다.
        const ownsPreview = stagedCommand.kind === "showAnimation" || stagedCommand.kind === "script";
        if (stagedCommand.kind === "shop") {
          const slot = formHost.querySelector<HTMLElement>('[data-testid="shop-preview-slot"]');
          const toggle = editor.querySelector<HTMLElement>('[data-testid="shop-preview-toggle"]');
          if (toggle) toggle.hidden = !slot;
          if (slot) slot.append(previewHost);
          else previewHost.remove();
        }
        previewHost.hidden = ownsPreview;
        if (ownsPreview) return;
        previewHost.append(renderCommandPreview(stagedCommand, { face: request.previewFace, simState: previewSimState }));
      };
      const renderEditor = () => {
        clearChildren(formHost);
        formHost.append(renderCommandBody({
          path: [],
          actions,
          lockKind: request.lockKind ?? true,
          previewFace: request.previewFace,
          getCurrentCommand: () => stagedCommand,
        }, stagedCommand));
        renderPreview();
      };
      const actions: CommandListActions = {
        addCommand: (containerPath, command) => {
          const list = commandContainer(stagedCommand, containerPath);
          if (!list) return;
          list.push(structuredClone(command));
          renderEditor();
        },
        insertCommand: (path, command) => {
          const containerPath = path.slice(0, -1);
          const insertIndex = path[path.length - 1] ?? 0;
          const list = commandContainer(stagedCommand, containerPath);
          if (!list) return;
          list.splice(insertIndex, 0, structuredClone(command));
          renderEditor();
        },
        replaceCommand: (path, command) => {
          if (path.length === 0) {
            // 같은 종류의 단순 필드 편집이면 폼을 재빌드하지 않고 프리뷰만 갱신(입력 포커스 보존).
            // 상점 아이템 목록/분기 토글처럼 폼 DOM 구조가 바뀌는 경우는 재빌드한다.
            const prev = stagedCommand;
            stagedCommand = structuredClone(command);
            if (shouldRerenderCommandForm(prev, stagedCommand)) renderEditor();
            else renderPreview();
            return;
          }
          const containerPath = path.slice(0, -1);
          const replaceIndex = path[path.length - 1];
          if (replaceIndex === undefined) return;
          const list = commandContainer(stagedCommand, containerPath);
          if (!list) return;
          const prev = list[replaceIndex];
          list[replaceIndex] = structuredClone(command);
          if (!prev || shouldRerenderCommandForm(prev, list[replaceIndex]!)) renderEditor();
          else renderPreview();
        },
        deleteCommand: (path) => {
          const containerPath = path.slice(0, -1);
          const deleteIndex = path[path.length - 1];
          if (deleteIndex === undefined) return;
          const list = commandContainer(stagedCommand, containerPath);
          if (!list) return;
          list.splice(deleteIndex, 1);
          renderEditor();
        },
        moveCommand: (path, dir) => {
          const containerPath = path.slice(0, -1);
          const fromIndex = path[path.length - 1];
          if (fromIndex === undefined) return;
          const list = commandContainer(stagedCommand, containerPath);
          if (!list) return;
          const toIndex = fromIndex + dir;
          if (toIndex < 0 || toIndex >= list.length) return;
          const moving = list[fromIndex];
          if (!moving) return;
          list.splice(fromIndex, 1);
          list.splice(toIndex, 0, moving);
          renderEditor();
        },
        moveCommandTo: (sourcePath, toIndex) => {
          const containerPath = sourcePath.slice(0, -1);
          const fromIndex = sourcePath[sourcePath.length - 1];
          if (fromIndex === undefined) return;
          const list = commandContainer(stagedCommand, containerPath);
          const moving = list?.[fromIndex];
          if (!list || !moving || toIndex < 0 || toIndex >= list.length) return;
          list.splice(fromIndex, 1);
          list.splice(toIndex, 0, moving);
          renderEditor();
        },
        // [P2] 스테이징된 루트 명령 안에서의 크로스 컨테이너 이동(선택지 가지 간 등).
        moveCommandAcross: (sourcePath, targetContainerPath, toIndex) => {
          if (isContainerInsideCommand(sourcePath, targetContainerPath)) return;
          const targetList = commandContainer(stagedCommand, targetContainerPath);
          const sourceList = commandContainer(stagedCommand, sourcePath.slice(0, -1));
          const fromIndex = sourcePath[sourcePath.length - 1];
          if (!targetList || !sourceList || fromIndex === undefined) return;
          if (moveCommandBetweenLists(sourceList, fromIndex, targetList, toIndex)) renderEditor();
        },
      };
      // 필수값 줄: 처음 열 때는 숨기고, 빈 값으로 확인을 누른 뒤부터 보이며 고치면 사라진다.
      const required = el("div", {
        class: "battle-processing-warning event-command-edit-required",
        attrs: { role: "alert" },
        dataset: { testid: "event-command-edit-required" },
      });
      required.hidden = true;
      let requiredShown = false;
      const syncRequired = (): readonly string[] => {
        const problems = commandRequiredProblems(stagedCommand);
        required.textContent = problems.join(" ");
        required.hidden = !requiredShown || problems.length === 0;
        return problems;
      };
      const ok = el("button", {
        class: "event-command-edit-action primary",
        text: stagedCommand.kind === "shop" ? "상점 설정 적용" : "확인",
        attrs: { type: "button" },
        dataset: { testid: "event-command-edit-ok" },
        on: {
          click: () => {
            if (ok.disabled || !validateWeightedBranchForm(formHost) || !validateChanceForm(formHost) || !validateBattleProcessingForm(formHost, stagedCommand)) return;
            requiredShown = true;
            if (syncRequired().length > 0) return;
            request.onApply(structuredClone(stagedCommand));
            close();
          },
        },
      });
      const cancel = el("button", {
        class: "event-command-edit-action",
        text: "취소",
        attrs: { type: "button" },
        dataset: { testid: "event-command-edit-cancel" },
        on: { click: close },
      });

      const footer: HTMLElement[] = [];
      if (stagedCommand.kind === "shop") {
        footer.push(createShopPreviewFooterToggle(editor));
      }
      // 필수값 줄은 확인 단추 옆에 둔다 — 본문 아래에 두면 긴 설정 창에서 화면 밖이라 못 본다.
      footer.push(required, ok, cancel);

      const columns = el("div", {
        class: "event-command-edit-columns",
        children: [formHost, previewHost],
      });
      // The script card is its own preview (summary · flow · examples): one full-width column.
      if (stagedCommand.kind === "script") columns.style.gridTemplateColumns = "minmax(0, 1fr)";
      editor.append(
        columns,
        el("div", {
          class: "event-command-edit-actions",
          children: footer,
        }),
      );
      body.append(editor);
      editor.addEventListener("shop-tab-change", renderPreview);
      editor.addEventListener(SCRIPT_UNWRAP_EVENT, (event) => {
        const commands = (event as CustomEvent<{ commands?: readonly Command[] }>).detail?.commands;
        if (!request.onExpand || !commands?.length) return;
        request.onExpand(structuredClone(commands) as Command[]);
        close();
      });
      renderEditor();
      if (stagedCommand.kind === "shop") {
        queueMicrotask(() => setShopPreviewCollapsed(editor, true));
      }
    },
  });
}

/**
 * 확인을 막는 빈 필수값. 이벤트 저장을 막는 검사기 오류(선택 안 한 맵·변수·스위치·주인공 등)를
 * 이 명령 하나에만 돌려 설정 창에서 먼저 막는다 — 확인은 통과하고 저장에서야 막히던 길을 없언다.
 * 실행 지원 분류(runtime.*) 는 사용자가 고칠 값이 아니라 빼고, 빈 대사는 검사기가 조용하므로 여기서 더한다.
 */
export function commandRequiredProblems(command: Command): readonly string[] {
  if (command.kind === "text" && !textBodyOf(command as unknown as { kind: string } & Record<string, unknown>).trim()) {
    return ["대사를 한 줄 이상 적으세요."];
  }
  const blank = silentBlankProblem(command);
  if (blank) return [blank];
  const project = store.getCurrent();
  const modal = typeof document === "undefined" || typeof document.querySelector !== "function"
    ? null
    : document.querySelector<HTMLElement>('[data-testid="event-editor-modal"]');
  const mapId = (modal?.dataset.mapId ?? project.startMapId) as MapId;
  const map = project.maps[mapId];
  if (!map) return [];
  const host = map.events.find((event) => event.id === modal?.dataset.eventId);
  const probe: GameEvent = {
    ...(host ? structuredClone(host) : { id: "__command-required-probe", x: 0, y: 0, trigger: { kind: "action" }, commands: [] }),
    pages: [{
      id: "__probe-page", name: "", conditions: [], graphic: {}, trigger: { kind: "action" }, priority: "same",
      movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [command],
    }],
  } as GameEvent;
  delete (probe as { draft?: unknown }).draft;
  const messages = validateEventDraftBody(project, mapId, probe).issues
    .filter((issue) => issue.severity === "error" && issue.commandPath?.length === 1 && !issue.code.startsWith("runtime."))
    .map((issue) => issue.message);
  return [...new Set(messages)];
}

/** 검사기가 조용한 빈 필수값(명령 검토 b PR2): 「(주인공 선택) · (값 없음)」· 소리 없는 재생이 그대로 들어갔다. */
const M2_ACTOR_TARGET_REQUIRED = new Set([
  "m2-022-change-actor-name",
  "m2-023-change-actor-nickname",
  "m2-024-change-actor-graphic",
  "m2-025-change-actor-faceset",
  "m2-091-change-actor-class",
]);
const M2_SOUND_REQUIRED = new Set(["m2-061-play-bgm", "m2-065-play-se"]);

function silentBlankProblem(command: Command): string | null {
  if (command.kind === "showPicture" && !String(command.resourceId ?? "").trim()) return "표시할 그림을 고르세요.";
  if ((command.kind === "changeActorHp" || command.kind === "changeActorMp") && !String(command.actorId ?? "").trim()) return "주인공이 아직 선택되지 않았어요.";
  if (command.kind === "playAudio" && !String(command.resourceId ?? "").trim()) return "재생할 소리를 고르세요.";
  if (command.kind === "floatingText" && !String(command.text ?? "").trim()) return "표시할 문구를 적으세요.";
  if (command.kind === "setStringVariable" && !String(command.stringVariableId ?? "").trim()) return "문자열 변수 ID를 적으세요.";
  if (command.kind === "inputText" && !String(command.stringVariableId ?? "").trim()) return "저장할 문자열 변수 ID를 적으세요.";
  if (command.kind === "readDocument" && !String(command.title ?? "").trim()) return "문서 제목을 적으세요.";
  if (command.kind === "actionGauge" && !String(command.label ?? "").trim()) return "표시 문구를 적으세요.";
  if (command.kind === "locationBanner" && !String(command.title ?? "").trim()) return "장소·챕터 제목을 적으세요.";
  if (command.kind === "speechBubble" && !String(command.text ?? "").trim()) return "말풍선 대사를 적으세요.";
  if (command.kind === "inspectHotspot" && !String(command.title ?? "").trim()) return "조사 화면 제목을 적으세요.";
  if (command.kind === "toastNotification" && !String(command.title ?? "").trim()) return "알림 문구를 적으세요.";
  if (command.kind === "bossIntroCard" && !String(command.title ?? "").trim()) return "보스·강적 본명을 적으세요.";
  if (command.kind === "scrollingText" && !String(command.body ?? "").trim()) return "스크롤 본문을 적으세요.";
  if (command.kind !== "m2Command") return null;
  const field = (key: string): string => String(command.fields[key] ?? "").trim();
  if (command.commandId === "m2-019-change-state") {
    if (!field("value")) return "상태가 아직 선택되지 않았어요.";
    const targetRaw = command.fields.target;
    if (targetRaw !== undefined && String(targetRaw).trim() !== "party" && !String(targetRaw).trim()) {
      return "주인공이 아직 선택되지 않았어요.";
    }
  }
  if (M2_ACTOR_TARGET_REQUIRED.has(command.commandId) && !field("target")) return "바꿀 주인공을 고르세요.";
  if (command.commandId === "m2-091-change-actor-class" && !field("value")) return "바꿀 직업을 고르세요.";
  if (M2_SOUND_REQUIRED.has(command.commandId) && !field("resourceId")) return "재생할 소리를 고르세요.";
  return null;
}

function hasUnselectedSwitch(condition: Condition): boolean {
  switch (condition.kind) {
    case "switch": return !condition.switchId.trim();
    case "all":
    case "any": return condition.conditions.some(hasUnselectedSwitch);
    case "not": return hasUnselectedSwitch(condition.condition);
    default: return false;
  }
}

function createShopPreviewFooterToggle(editor: HTMLElement): HTMLElement {
  const button = el("button", {
    class: "event-command-edit-action shop-preview-toggle",
    text: "미리보기",
    attrs: { type: "button", "aria-pressed": "false", title: "상점 미리보기 열기/닫기" },
    dataset: { testid: "shop-preview-toggle" },
  }) as HTMLButtonElement;
  button.addEventListener("click", () => {
    const columns = editor.querySelector(".event-command-edit-columns");
    const open = !(columns?.classList.contains("is-shop-preview-open") ?? false);
    setShopPreviewCollapsed(editor, !open);
    button.setAttribute("aria-pressed", open ? "true" : "false");
    button.textContent = open ? "미리보기 닫기" : "미리보기";
  });
  return button;
}

function setShopPreviewCollapsed(from: HTMLElement, collapsed: boolean): void {
  const columns = from.querySelector(".event-command-edit-columns");
  if (!(columns instanceof HTMLElement) || typeof columns.classList?.toggle !== "function") return;
  columns.classList.toggle("is-shop-preview-open", !collapsed);
  columns.classList.toggle("shop-preview-collapsed", collapsed);
}

function commandContainer(rootCommand: Command, containerPath: readonly number[]): Command[] | null {
  return resolveRootCommandBranchList(rootCommand, containerPath, { missingBranches: "create" });
}

export function openNewEventCommandDialog(command: Command, onApply: (command: Command) => void): void {
  openEventCommandEditDialog({
    initial: command,
    title: commandEditTitle(command),
    lockKind: true,
    onApply,
  });
}

export function openNewEventCommandKindDialog(kind: Command["kind"], onApply: (command: Command) => void): void {
  openNewEventCommandDialog(newCommand(kind), onApply);
}

function commandEditTitle(command: Command): string {
  if (command.kind === "m2Command") return m2CommandById(command.commandId)?.label ?? command.commandId;
  return commandLabel(command.kind);
}

/** 종류 변경 또는 폼 DOM 구조가 바뀌는 필드 변경이면 true — 프리뷰-only 갱신으로는 부족. */
export function shouldRerenderCommandForm(prev: Command, next: Command): boolean {
  if (prev.kind !== next.kind) return true;
  if (prev.kind === "m2Command" && next.kind === "m2Command" && prev.commandId === "m2-027-change-system-bgm") {
    return (prev.fields.cue === undefined) !== (next.fields.cue === undefined);
  }
  // The shop and inn forms manage their own mounted controls and live preview without rebuilding
  // the form on checkbox/mode toggles, preserving input focus and IME composition.
  if (prev.kind === "shop" && next.kind === "shop") return false;
  if (prev.kind === "inn" && next.kind === "inn") return false;
  if (prev.kind === "battleProcessing" && next.kind === "battleProcessing") {
    return (
      Boolean(prev.branchOnResult) !== Boolean(next.branchOnResult)
      || (prev.troopSource ?? "fixed") !== (next.troopSource ?? "fixed")
    );
  }
  if (prev.kind === "choices" && next.kind === "choices") {
    // 줄 조건을 켜고 끄거나 조건 종류를 바꾸면 그 줄의 조건 폼 모양이 바뀐다(fork 와 같은 규칙).
    const conditionShape = (command: typeof prev): string => command.options
      .map((option) => `${option.showWhen?.kind ?? "-"}/${option.enableWhen?.kind ?? "-"}`).join("|");
    return (
      (prev.cancelBehavior ?? "choice2") !== (next.cancelBehavior ?? "choice2") ||
      prev.options.length !== next.options.length ||
      conditionShape(prev) !== conditionShape(next)
    );
  }
  if (prev.kind === "wait" && next.kind === "wait") {
    return Boolean(prev.variableId?.trim()) !== Boolean(next.variableId?.trim());
  }
  if (prev.kind === "inputNumber" && next.kind === "inputNumber") {
    // 자릿수 칩 active / 키패드 토글 등 폼 구조 동기화.
    return prev.digits !== next.digits || Boolean(prev.showPad) !== Boolean(next.showPad);
  }
  if (prev.kind === "runControl" && next.kind === "runControl") {
    return prev.action !== next.action;
  }
  if (prev.kind === "pluginCommand" && next.kind === "pluginCommand") {
    return prev.pluginId !== next.pluginId || prev.command !== next.command;
  }
  if (prev.kind === "fork" && next.kind === "fork") {
    return (
      prev.condition.kind !== next.condition.kind ||
      timerConditionSignature(prev.condition) !== timerConditionSignature(next.condition) ||
      (prev.condition.kind === "run" && next.condition.kind === "run" && prev.condition.query !== next.condition.query) ||
      Boolean(prev.else) !== Boolean(next.else) ||
      prev.then.length !== next.then.length ||
      (prev.else?.length ?? 0) !== (next.else?.length ?? 0)
    );
  }
  if (prev.kind === "loop" && next.kind === "loop") {
    return prev.body.length !== next.body.length;
  }
  if (prev.kind === "setSwitch" && next.kind === "setSwitch") {
    // 값 종류(상수/전환/변수)가 바뀌면 변수 피커 노출이 달라지므로 폼을 다시 그린다.
    const prevKind = typeof prev.value === "object" && prev.value !== null
      ? "variable"
      : prev.value === "toggle"
        ? "toggle"
        : "literal";
    const nextKind = typeof next.value === "object" && next.value !== null
      ? "variable"
      : next.value === "toggle"
        ? "toggle"
        : "literal";
    return prevKind !== nextKind;
  }
  if (prev.kind === "setVariable" && next.kind === "setVariable") {
    // 값 소스(숫자/변수) 또는 연산이 바뀌면 폼/미리보기 구조를 다시 맞춘다.
    const prevSource = typeof prev.value === "number" ? "number" : "variable";
    const nextSource = typeof next.value === "number" ? "number" : "variable";
    return prevSource !== nextSource || prev.op !== next.op;
  }
  if (prev.kind === "changeGold" && next.kind === "changeGold") {
    const prevSource = typeof prev.amount === "number" ? "number" : "variable";
    const nextSource = typeof next.amount === "number" ? "number" : "variable";
    return prevSource !== nextSource || prev.op !== next.op;
  }
  if (prev.kind === "changeExp" && next.kind === "changeExp") {
    const prevSource = typeof prev.amount === "number" ? "number" : "variable";
    const nextSource = typeof next.amount === "number" ? "number" : "variable";
    const prevTarget = !prev.actorId || prev.actorId === "party" || prev.actorId === "all" ? "party" : "actor";
    const nextTarget = !next.actorId || next.actorId === "party" || next.actorId === "all" ? "party" : "actor";
    return prevSource !== nextSource || prev.op !== next.op || prevTarget !== nextTarget;
  }
  if (prev.kind === "learnSkill" && next.kind === "learnSkill") {
    const prevAction = prev.action === "forget" ? "forget" : "learn";
    const nextAction = next.action === "forget" ? "forget" : "learn";
    const prevTarget = !prev.actorId || prev.actorId === "party" || prev.actorId === "all" ? "party" : "actor";
    const nextTarget = !next.actorId || next.actorId === "party" || next.actorId === "all" ? "party" : "actor";
    return prevAction !== nextAction || prevTarget !== nextTarget || prev.skillId !== next.skillId;
  }
  if (prev.kind === "changeItem" && next.kind === "changeItem") {
    const prevSource = typeof prev.amount === "number" ? "number" : "variable";
    const nextSource = typeof next.amount === "number" ? "number" : "variable";
    return prevSource !== nextSource || prev.op !== next.op || prev.itemId !== next.itemId;
  }
  return false;
}
