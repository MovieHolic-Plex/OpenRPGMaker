// editor/selectionChipHint.ts
// 선택 도구(V)를 처음 켠 순간의 발견 힌트 1회.
// 영역을 드래그로 잡은 뒤에는 입력창이 바로 뜨므로 별도의 안내 토스트를 띄우지 않는다.
import { editorState } from "@/editor/editorState";
import { toast } from "@/util/toast";

export const SELECTION_CHIP_HINT_KEY = "oprn:hint-selection-chips-v1";
export const SELECTION_CHIP_HINT_TEXT = "영역을 드래그해 잡으면 아래 지시 바에 AI 지시 줄과 복사·붙여넣기·지우기가 나타나요.";

let installed = false;
let lastTool: string | null = null;

function resolveStorage(storage?: Storage | null): Storage | null {
  if (storage !== undefined) return storage;
  try {
    return typeof localStorage === "undefined" ? null : localStorage;
  } catch {
    return null;
  }
}

function alreadySeen(storage: Storage | null, key: string = SELECTION_CHIP_HINT_KEY): boolean {
  try {
    return storage?.getItem(key) === "1";
  } catch {
    return true; // 저장 불가 환경에서는 반복 노출보다 침묵을 택한다.
  }
}

function markSeen(storage: Storage | null, key: string = SELECTION_CHIP_HINT_KEY): void {
  try {
    storage?.setItem(key, "1");
  } catch {
    /* private mode / quota */
  }
}

/** 에디터 부팅 시 1회 설치. 도구가 select로 "바뀌는" 순간에만 반응한다. */
export function installSelectionChipHint(storage?: Storage | null): void {
  if (installed) return;
  installed = true;
  lastTool = editorState.get().tool;
  editorState.subscribe(() => {
    const tool = editorState.get().tool;
    const changed = tool !== lastTool;
    lastTool = tool;
    if (!changed || tool !== "select") return;
    const store = resolveStorage(storage);
    if (alreadySeen(store)) return;
    markSeen(store);
    toast(SELECTION_CHIP_HINT_TEXT, "info");
  });
}

/** 테스트 헬퍼: 모듈 상태 초기화. */
export function resetSelectionChipHintForTests(): void {
  installed = false;
  lastTool = null;
}
