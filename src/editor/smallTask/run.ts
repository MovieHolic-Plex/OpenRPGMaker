import { ASSISTANT_CHATGPT_MODEL, resolveChatGptRunEffort } from "@/ai/chatgptDefault";
import { loadAiConfig } from "@/ai/llmClient";
import { modelForRole } from "@/ai/modelRoles";
import { runPiAgentViaCompanion } from "@/ai/piAgent/client";
import { editorState } from "@/editor/editorState";
import { commitChangeset } from "@/editor/tools/changeset";
import type { Project } from "@/project/types";
import {
  SAVE_QUEST_EVENT_FIRST, SELECT_EVENT_PAGE, STALE_COMMAND_LIST,
} from "./primitives/errors";
import { smallTaskHost } from "./primitives";
import { SMALL_TASK_SCOPE_REFUSAL } from "./tools";
import { SmallTaskError, type SmallTaskTarget } from "./target";

// The Pi worker edits a private copy. The capsule owns publication and undo.
export async function runSmallTask(before: Project, target: SmallTaskTarget, request: string, signal: AbortSignal, live?: Project): Promise<Project> {
  const config = loadAiConfig();
  const role = modelForRole(config, "deep");
  const thinkingLevel = role.model === ASSISTANT_CHATGPT_MODEL
    ? resolveChatGptRunEffort(role.thinkingLevel, {
      fastRegion: true,
      pinnedByUser: Boolean(config.modelSelectionOverrides?.deep),
    })
    : role.thinkingLevel;
  const selection = editorState.get().selection;
  const rect = target.kind !== "dbEntry" && selection?.mapId === target.mapId
    ? { x: selection.x, y: selection.y, w: selection.width, h: selection.height }
    : undefined;
  const draftMaps = Object.fromEntries(Object.entries(live?.maps ?? {}).flatMap(([mapId, map]) => {
    const events = map.events.filter(event => event.draft);
    return events.length ? [[mapId, { events }] as const] : [];
  }));
  const result = await runPiAgentViaCompanion({
    mode: "single", provider: role.provider, model: role.model, thinkingLevel,
    task: request, project: before, mapIds: target.kind === "dbEntry" ? [] : [target.mapId],
    ...(target.kind === "dbEntry" ? {} : { currentMapId: target.mapId }),
    smallTask: {
      target, maxToolCalls: config.maxToolCalls, ...(rect ? { selection: { rect } } : {}),
      ...(Object.keys(draftMaps).length ? { draftSource: { maps: draftMaps } } : {}),
    },
  }, { signal });
  signal.throwIfAborted();
  if (!result.smallTask) throw new Error("Pi worker did not acknowledge the small-task scope");
  signal.throwIfAborted();
  // The worker appends a location id after its explanation. Units rebuild the visible message from the local draft.
  const explained = result.stoppedEarly
    ? smallTaskHost.explainRefusal({ stoppedEarly: result.stoppedEarly, before, target, live })
    : undefined;
  if (explained) throw new SmallTaskError(explained);
  if (result.stoppedEarly?.split("\n", 1)[0] === SAVE_QUEST_EVENT_FIRST) throw new SmallTaskError(SAVE_QUEST_EVENT_FIRST);
  if (result.stoppedEarly && (result.smallTaskPrimitiveRefused || result.stoppedEarly === SMALL_TASK_SCOPE_REFUSAL
    || result.stoppedEarly === STALE_COMMAND_LIST || result.stoppedEarly === SELECT_EVENT_PAGE)) {
    throw new SmallTaskError(result.stoppedEarly);
  }
  if (result.stoppedEarly) throw new Error(result.stoppedEarly);
  if ((result.changedKeys?.length ?? 0) === 0) return before;
  if (!commitChangeset(result.project, before).ok) throw new SmallTaskError("선택한 대상에 요청한 변경을 적용할 수 없어요.");
  return result.project;
}
