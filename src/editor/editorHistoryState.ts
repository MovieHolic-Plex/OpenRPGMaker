// 편집기 히스토리 표식.
//
// 시작 화면(start-screen.html)과 편집기(index.html)는 다른 문서다. 프로젝트가 열린 뒤
// 브라우저 뒤로가기가 그 문서 경계까지 내려가면 시작 화면으로 나가 작업 위치가 사라진다.
// 편집기 안에서 만든 기록에는 oprnEditor 를 붙이고, 가장 오래된 편집기 기록은 바닥으로
// 표시한다. 바닥보다 더 뒤는 다른 문서이므로, 바닥에 닿으면 같은 URL 로 센티넬을 다시 넣어
// 한 칸짜리 뒤로가기가 문서를 떠나지 못하게 한다. 맵 사이 기록(oprnEditor, 바닥 아님)은
// 그대로 둔다.

export const EDITOR_HISTORY_KEY = "oprnEditor";
export const EDITOR_HISTORY_FLOOR_KEY = "oprnEditorFloor";

export type EditorHistoryState = {
  readonly oprnEditor: true;
  readonly oprnEditorFloor?: boolean;
  readonly mapId?: string;
};

function isRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object";
}

export function isEditorHistoryState(state: unknown): state is EditorHistoryState {
  return isRecord(state) && state[EDITOR_HISTORY_KEY] === true;
}

export function isEditorHistoryFloor(state: unknown): boolean {
  return isEditorHistoryState(state) && state[EDITOR_HISTORY_FLOOR_KEY] === true;
}

/** 맵 URL 기록. 바닥 표식은 복사하지 않는다 — 맵 전환이 전부 바닥이 되면 뒤로가기가 막힌다. */
export function editorMapHistoryState(mapId: string): EditorHistoryState {
  return { oprnEditor: true, mapId };
}

function copyState(previous: unknown): Record<string, unknown> {
  return isRecord(previous) ? { ...previous } : {};
}

/** 지금 칸을 편집기 바닥으로 바꾼다. 이 칸의 한 칸 뒤는 다른 문서다. */
export function editorFloorState(previous: unknown): EditorHistoryState {
  return { ...copyState(previous), oprnEditor: true, oprnEditorFloor: true } as EditorHistoryState;
}

/** 바닥 위에 얹는 같은 문서 칸. 다음 뒤로가기는 여기로 오고, 문서로 나가지 않는다. */
export function editorSentinelState(previous: unknown): EditorHistoryState {
  const next = copyState(previous);
  delete next[EDITOR_HISTORY_FLOOR_KEY];
  return { ...next, oprnEditor: true } as EditorHistoryState;
}

/**
 * popstate 로 도착한 칸이 편집기 안(바닥이 아닌 기록)이면 null.
 * 바닥이거나 표식 없는 칸이면, 그 위에 다시 넣을 센티넬을 돌려준다.
 */
export function editorHistoryStayState(landed: unknown): EditorHistoryState | null {
  if (isEditorHistoryState(landed) && !isEditorHistoryFloor(landed)) return null;
  return editorSentinelState(isEditorHistoryState(landed) ? landed : { oprnEditor: true, oprnEditorFloor: true });
}
