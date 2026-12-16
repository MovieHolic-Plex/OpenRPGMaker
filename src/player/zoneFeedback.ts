import type { M2UiCommandState, ObjectiveTargetRef } from "@/project/sessionRuntimeTypes"
import type { Command, EventPage, GameEvent } from "@/project/types";
import { nestedCommandLists } from "@/project/authoredCommandIndex";

const BANNER_DURATION_MS = 1500;
const NO_ZONE_EFFECTS: readonly ZoneFeedbackEffect[] = [];

type TimedMessage = {
  readonly message: string;
  readonly expiresAtMs: number;
};

export type ZoneFeedbackEffect = { readonly kind: "checkpointChime" };

export type ZoneFeedbackView = {
  readonly banner: string | null;
  readonly toast: string | null;
  readonly objective: string | null;
  readonly prompt: string | null;
  readonly suppressed: boolean;
};

export type ZoneFeedbackModel = {
  readonly source: readonly M2UiCommandState[];
  readonly cursor: number;
  readonly seen: ReadonlySet<string>;
  readonly seenCount: number;
  readonly banner: TimedMessage | null;
  readonly toast: TimedMessage | null;
  readonly objective: string | null;
};

export type ZoneFeedbackInput = {
  readonly entries: readonly M2UiCommandState[];
  readonly nowMs: number;
  readonly prompt: string | null;
  readonly suppressed: boolean;
  /**
   * 씬 로컬 임시 토스트. m2Runtime.ui 를 거치지 않는 반복 가능한 안내(농사 실패 사유 등)가
   * 여기로 들어온다. entries 기반 토스트가 살아 있으면 그 뒤로 밀린다 — 농사 안내는 A 를 다시
   * 눌러 언제든 되살릴 수 있지만 체크포인트 안내는 한 번뿐이라 가려지면 영구히 사라진다.
   */
  readonly transientToast?: string | null;
};

export type ZoneFeedbackUpdate = {
  readonly model: ZoneFeedbackModel;
  readonly view: ZoneFeedbackView;
  readonly effects: readonly ZoneFeedbackEffect[];
};

export function createZoneFeedbackModel(
  entries: readonly M2UiCommandState[],
  mode: "skipExisting" | "consumeExisting" = "skipExisting",
): ZoneFeedbackModel {
  return {
    source: entries,
    cursor: mode === "consumeExisting" ? 0 : entries.length,
    seen: new Set<string>(),
    seenCount: 0,
    banner: null,
    toast: null,
    // 목표 줄은 사건이 아니라 상태다 — 지난 안내(배너·토스트)는 건너뛰어도 마지막 목표는 불러오기·장면 재생성 뒤에도 남긴다(J90).
    objective: mode === "consumeExisting" ? null : lastObjective(entries),
  };
}

export function updateZoneFeedback(model: ZoneFeedbackModel, input: ZoneFeedbackInput): ZoneFeedbackUpdate {
  if (model.source !== input.entries || input.entries.length < model.cursor) {
    const mode = model.source.length === 0 && model.cursor === 0 && input.entries.length > 0
      ? "consumeExisting"
      : "skipExisting";
    return updateZoneFeedback(createZoneFeedbackModel(input.entries, mode), input);
  }

  // 새 항목이 없는 프레임(거의 전부)에서는 누적 Set 을 복사하지 않는다.
  // 새 항목이 있어도 이미 본 글이면 Set 을 복사하지 않는다 — 커서는 아래 모델에서만 전진한다.
  let seen = model.seen as Set<string>;
  let effects: ZoneFeedbackEffect[] | undefined;
  let banner = activeMessage(model.banner, input.nowMs);
  let toast = activeMessage(model.toast, input.nowMs);
  let objective = model.objective;

  for (let index = model.cursor; index < input.entries.length; index += 1) {
    const entry = input.entries[index];
    if (!entry) continue;
    const message = entry.message.trim();
    if (!message) continue;
    const surface = entry.surface.trim();
    // 목표는 사건이 아니라 상태다 — 이미 한 번 뜬 글이 다시 걸려도 그 글이 지금 목표다(메뉴 첫 화면 · 저장 · 장면을 다시 만든 뒤와 같은 «마지막 objectiveChip»).
    // 전에는 본 글을 건너뛰어, 같은 때 필드 줄과 메뉴의 「현재 목표」가 다른 글을 보였다(2026-11-15 확인 빌드 r5).
    if (surface === "objectiveChip") { objective = completedObjective(message) ? null : message; continue; }
    const key = `${surface}\u0000${message}`;
    if (seen.has(key)) continue;
    if (seen === model.seen) seen = new Set(model.seen);
    seen.add(key);

    switch (surface) {
      case "banner":
        banner = { message, expiresAtMs: input.nowMs + BANNER_DURATION_MS };
        break;
      case "checkpoint":
        toast = timedToast(message, entry.durationMs, input.nowMs);
        (effects ??= []).push({ kind: "checkpointChime" });
        break;
      case "toast":
        toast = timedToast(message, entry.durationMs, input.nowMs);
        if (isCheckpointMessage(message)) (effects ??= []).push({ kind: "checkpointChime" });
        break;
      default:
        break;
    }
  }

  // 새 글도 만료도 없으면 모델 객체를 그대로 쓴다. 안내 문구·가림만 바뀐 프레임은 뷰만 만든다.
  if (
    !effects
    && input.entries.length === model.cursor
    && banner === model.banner
    && toast === model.toast
    && objective === model.objective
  ) {
    return resultFrom(model, input, NO_ZONE_EFFECTS);
  }

  const next: ZoneFeedbackModel = {
    source: input.entries,
    cursor: input.entries.length,
    seen,
    seenCount: seen.size,
    banner,
    toast,
    objective,
  };
  return resultFrom(next, input, effects ?? NO_ZONE_EFFECTS);
}

/** 이름 붙은 대사가 있는가 — 갈래(조건·선택지) 안까지 본다: 의뢰 페이지는 조건 갈래로 시작해 맨 위에는 대사가 없다. */
function speaks(commands: readonly Command[]): boolean {
  return commands.some((command) => (command.kind === "text" && typeof command.speaker === "string" && command.speaker.trim() !== "") || nestedCommandLists(command).some(speaks));
}

/** 오브젝트·상자·문·스위치·기물 그래픽은 대사 speaker 가 있어도 «사람과의 대화»가 아니라 «조사/이동» 대상이다. */
function isInanimateObjectPage(page: EventPage, event?: GameEvent): boolean {
  const sprite = page.graphic?.sprite;
  if (sprite?.type === "bundled" || sprite?.type === "uploaded") {
    const id = sprite.id.toLowerCase();
    if (id.includes("object") || id.startsWith("fx:prop") || id.includes("chest") || id.includes("door")) return true;
  }
  const evName = (event?.name ?? "").trim();
  if (/^(?:보급\s*상자|보물\s*상자|비밀\s*기록함|잠긴\s*문|최종\s*암호\s*장치|첫\s*번째\s*단서|두\s*번째\s*단서)$/u.test(evName)) {
    return true;
  }
  return false;
}

/**
 * 조사 키 안내의 낱말. `event` 를 주면 그 이벤트의 다른 페이지도 본다 — 어느 페이지에서든 이름 붙은 대사로 말하는 보이는 인물은 사람이라,
 * 서술 한 줄만 남은 페이지(«(…와는 이미 이야기를 마쳤다.)»)에서도 «Z 대화» 다(같은 사람 앞의 안내가 «대화» 였다가 «조사» 로 바뀌지 않는다).
 */
export function interactionPromptLabel(page: EventPage | undefined, event?: GameEvent): string | null {
  if (!page || page.trigger.kind !== "action") return null;
  // 명령이 하나도 없는 페이지는 눌러도 아무 일이 없다 — 「Z 조사」로 부르지 않는다(2026-10-29 vm2 terra jrpg: 시작 칸의 시작 목표
  // 이벤트 「끝」 페이지가 「Z 조사 · 시작 목표」 안내를 띄워 판정자가 시작 자리를 조사 대상으로 읽었다).
  if (page.commands.length === 0) return null;
  if (page.commands.some((command) => command.kind === "checkpointSave")) return "Z 휴식";
  if (page.commands.some((command) => command.kind === "battleProcessing")) return "Z 전투";
  // 보이는 인물이 이름 붙은 대사로 말하면 사람이다 — 「조사」가 아니라 「대화」(첫사랑 VQA 1차: 사람 앞에 「Z 조사」).
  // 단, 상자·문·기물 오브젝트는 대사 창에 이름표가 붙더라도 «Z 대화»가 아닌 «Z 이동/Z 조사»로 안내한다.
  const visible = page.graphic && !page.graphic.transparent && page.graphic.sprite;
  const inanimate = isInanimateObjectPage(page, event);
  if (visible && !inanimate && speaks(page.commands)) return "Z 대화";
  // 문·계단·엘리베이터 — 모두 「오르기」가 아니다. 어디로 가는지 모르니 중립 낱말.
  if (page.commands.some((command) => command.kind === "transfer")) return "Z 이동";
  if (visible && !inanimate && event?.pages?.some((other) => speaks(other.commands))) return "Z 대화";
  return "Z 조사";
}

function timedToast(message: string, durationMs: number, nowMs: number): TimedMessage {
  return { message, expiresAtMs: nowMs + Math.max(0, durationMs) };
}

function activeMessage(message: TimedMessage | null, nowMs: number): TimedMessage | null {
  return message && message.expiresAtMs > nowMs ? message : null;
}

/** 지금 「현재 목표」 글(목표 줄과 같은 규칙: 마지막 objectiveChip, 다 채운 n/n 은 없음). 메뉴 첫 화면도 쓴다. */
export function currentObjectiveText(entries: readonly M2UiCommandState[] | undefined): string | null {
  return currentObjective(entries)?.text ?? null;
}

/** 지금 「현재 목표」 — 글과, 목표를 건 쪽이 적어 둔 대상 이벤트(있으면). 표시(빛무리·화살표)와 저장이 쓴다. */
export function currentObjective(entries: readonly M2UiCommandState[] | undefined): { readonly text: string; readonly target?: ObjectiveTargetRef } | null {
  for (let index = (entries?.length ?? 0) - 1; index >= 0; index -= 1) {
    const entry = entries![index];
    if (entry?.surface.trim() !== "objectiveChip") continue;
    const message = entry.message.trim();
    if (!message) continue;
    if (completedObjective(message)) return null;
    return entry.target ? { text: message, target: entry.target } : { text: message };
  }
  return null;
}

function lastObjective(entries: readonly M2UiCommandState[]): string | null {
  return currentObjective(entries)?.text ?? null;
}

function completedObjective(message: string): boolean {
  const match = message.match(/(\d+)\s*\/\s*(\d+)/u);
  if (!match) return false;
  const current = Number(match[1]);
  const total = Number(match[2]);
  return total > 0 && current >= total;
}

function isCheckpointMessage(message: string): boolean {
  return /checkpoint|체크포인트|휴식 지점/iu.test(message);
}

function resultFrom(
  model: ZoneFeedbackModel,
  input: Pick<ZoneFeedbackInput, "prompt" | "suppressed" | "transientToast">,
  effects: readonly ZoneFeedbackEffect[],
): ZoneFeedbackUpdate {
  return {
    model,
    effects,
    view: {
      banner: model.banner?.message ?? null,
      // 살아 있는 entries 토스트(체크포인트 등)가 임시 토스트보다 우선한다.
      toast: model.toast?.message ?? input.transientToast ?? null,
      objective: model.objective,
      prompt: input.prompt,
      suppressed: input.suppressed,
    },
  };
}
