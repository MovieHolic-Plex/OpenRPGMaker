// player/keyBindings.ts
// 런타임 키 계약의 단일 정본(single source of truth).
//
// 적대적 리뷰(2026-08-03)에서 필드/대사/선택지/커서메뉴/상태메뉴/전투가 각각
// 다른 확인·취소 키 집합을 들고 있는 게 드러났다(7개 서피스 = 7개 계약).
// 여기서 시맨틱 레이어를 한 벌로 정의하고, 모든 서피스가 이 모듈만 import 한다.
// 새 키를 추가하려면 이 파일만 고친다 — 서피스 로컬 재구현 금지.
//
// 계약(RM2003 관례):
//   결정(confirm) : Z · Enter · Space  (+ 레거시 E)
//   취소(cancel)  : X · Esc
//   메뉴(menu)    : X · Esc  — 필드에서 메뉴 열기/닫기는 취소와 같은 키다
//   이동          : 방향키 · WASD
//   대시(dash)    : Shift
//   공격/스킬     : Space(액션 전투 한정) · Q
//   스킬 슬롯 순환: R  (액션 전투 한정)
//   가드(홀드)    : C  (액션 전투 한정)
//
// 예외로 두는 서피스: 이름 입력(nameEntry)은 문자 타이핑 화면이라 z/x 가 글자다.
// 여기의 confirm/cancel 계약을 적용하지 않는다.

export type Dir = "down" | "left" | "right" | "up";

export const REMAPPABLE_ACTIONS = [
  "confirm",
  "cancel",
  "up",
  "down",
  "left",
  "right",
  "dash",
  "skill",
  "skillCycle",
  "guard",
  "autoBattle",
] as const;

export type RemappableAction = (typeof REMAPPABLE_ACTIONS)[number];
export type CustomKeyBindings = Partial<Record<RemappableAction, readonly string[]>>;

// event.key 정규화. 브라우저/OS 편차(대소문자, "Spacebar", "Esc")를 한 곳에서 흡수한다.
// 대문자 Z 만 안 먹던 결함(상태 메뉴 CapsLock 먹통)의 단일 수정 지점.
export function normalizeKey(key: string): string {
  const lower = key.toLowerCase();
  if (lower === "spacebar" || lower === "space") return " ";
  if (lower === "esc") return "escape";
  return lower;
}

// 정규화된 키 기준 집합. 외부에서 비교할 때는 반드시 predicate 를 쓴다.
export const CONFIRM_KEYS: ReadonlySet<string> = new Set(["z", "enter", " ", "e"]);
export const CANCEL_KEYS: ReadonlySet<string> = new Set(["x", "escape"]);

export const DEFAULT_KEY_BINDINGS: Readonly<Record<RemappableAction, readonly string[]>> = Object.freeze({
  confirm: Object.freeze(["z", "enter", " ", "e"]),
  cancel: Object.freeze(["x", "escape"]),
  up: Object.freeze(["arrowup", "w"]),
  down: Object.freeze(["arrowdown", "s"]),
  left: Object.freeze(["arrowleft", "a"]),
  right: Object.freeze(["arrowright", "d"]),
  dash: Object.freeze(["shift"]),
  skill: Object.freeze(["q"]),
  skillCycle: Object.freeze(["r"]),
  guard: Object.freeze(["c"]),
  autoBattle: Object.freeze(["f"]),
});

const UNREMAPPABLE_KEYS: ReadonlySet<string> = new Set([
  "",
  "process",
  "unidentified",
  "dead",
  "control",
  "alt",
  "altgraph",
  "meta",
  "capslock",
  "numlock",
  "scrolllock",
  "f11",
  "f12",
]);

let customKeyBindings: Partial<Record<RemappableAction, readonly string[]>> = {};

export function isRemappableKey(key: string): boolean {
  if (typeof key !== "string" || key.length === 0) return false;
  return !UNREMAPPABLE_KEYS.has(normalizeKey(key));
}

export function normalizeKeyBindingList(keys: unknown): string[] | undefined {
  if (!Array.isArray(keys)) return undefined;
  const out: string[] = [];
  const seen = new Set<string>();
  for (const raw of keys) {
    if (typeof raw !== "string" || raw.length === 0) continue;
    const normalized = normalizeKey(raw);
    if (UNREMAPPABLE_KEYS.has(normalized) || seen.has(normalized)) continue;
    seen.add(normalized);
    out.push(normalized);
  }
  return out.length > 0 ? out : undefined;
}

export function normalizeCustomKeyBindings(value: unknown): Partial<Record<RemappableAction, string[]>> | undefined {
  if (!value || typeof value !== "object" || Array.isArray(value)) return undefined;
  const record = value as Record<string, unknown>;
  const result: Partial<Record<RemappableAction, string[]>> = {};
  let hasAny = false;
  for (const action of REMAPPABLE_ACTIONS) {
    const normalized = normalizeKeyBindingList(record[action]);
    if (!normalized) continue;
    result[action] = normalized;
    hasAny = true;
  }
  return hasAny ? result : undefined;
}

export function setCustomKeyBindings(bindings: CustomKeyBindings | undefined | null): void {
  const normalized = normalizeCustomKeyBindings(bindings);
  if (!normalized) {
    customKeyBindings = {};
    return;
  }
  const next: Partial<Record<RemappableAction, readonly string[]>> = {};
  for (const action of REMAPPABLE_ACTIONS) {
    if (normalized[action]) next[action] = Object.freeze([...normalized[action]!]);
  }
  customKeyBindings = next;
}

export function getCustomKeyBindings(): Partial<Record<RemappableAction, readonly string[]>> {
  const copy: Partial<Record<RemappableAction, readonly string[]>> = {};
  for (const action of REMAPPABLE_ACTIONS) {
    const keys = customKeyBindings[action];
    if (keys) copy[action] = [...keys];
  }
  return copy;
}

export function hasCustomKeyBindings(): boolean {
  return Object.keys(customKeyBindings).length > 0;
}

export function getKeysForAction(action: RemappableAction): readonly string[] {
  return customKeyBindings[action] ?? DEFAULT_KEY_BINDINGS[action];
}

export function getActiveKeyBindings(): Record<RemappableAction, readonly string[]> {
  return {
    confirm: getKeysForAction("confirm"),
    cancel: getKeysForAction("cancel"),
    up: getKeysForAction("up"),
    down: getKeysForAction("down"),
    left: getKeysForAction("left"),
    right: getKeysForAction("right"),
    dash: getKeysForAction("dash"),
    skill: getKeysForAction("skill"),
    skillCycle: getKeysForAction("skillCycle"),
    guard: getKeysForAction("guard"),
    autoBattle: getKeysForAction("autoBattle"),
  };
}

export type KeyBindingConflict = {
  readonly key: string;
  readonly actions: readonly RemappableAction[];
};

export function findKeyBindingConflicts(bindings?: CustomKeyBindings): KeyBindingConflict[] {
  const active: Record<RemappableAction, readonly string[]> = bindings
    ? (() => {
        const normalized = normalizeCustomKeyBindings(bindings) ?? {};
        return {
          confirm: normalized.confirm ?? DEFAULT_KEY_BINDINGS.confirm,
          cancel: normalized.cancel ?? DEFAULT_KEY_BINDINGS.cancel,
          up: normalized.up ?? DEFAULT_KEY_BINDINGS.up,
          down: normalized.down ?? DEFAULT_KEY_BINDINGS.down,
          left: normalized.left ?? DEFAULT_KEY_BINDINGS.left,
          right: normalized.right ?? DEFAULT_KEY_BINDINGS.right,
          dash: normalized.dash ?? DEFAULT_KEY_BINDINGS.dash,
          skill: normalized.skill ?? DEFAULT_KEY_BINDINGS.skill,
          skillCycle: normalized.skillCycle ?? DEFAULT_KEY_BINDINGS.skillCycle,
          guard: normalized.guard ?? DEFAULT_KEY_BINDINGS.guard,
          autoBattle: normalized.autoBattle ?? DEFAULT_KEY_BINDINGS.autoBattle,
        };
      })()
    : getActiveKeyBindings();
  const owners = new Map<string, RemappableAction[]>();
  for (const action of REMAPPABLE_ACTIONS) {
    for (const key of active[action]) {
      const list = owners.get(key);
      if (list) list.push(action);
      else owners.set(key, [action]);
    }
  }
  const conflicts: KeyBindingConflict[] = [];
  for (const [key, actions] of owners.entries()) {
    if (actions.length > 1) conflicts.push({ key, actions });
  }
  return conflicts;
}

function isKeyClaimedByOtherAction(normalizedKey: string, exclude: RemappableAction): boolean {
  for (const action of REMAPPABLE_ACTIONS) {
    if (action === exclude) continue;
    if (getKeysForAction(action).includes(normalizedKey)) return true;
  }
  return false;
}

export function isConfirmKey(key: string): boolean {
  const normalized = normalizeKey(key);
  const custom = customKeyBindings.confirm;
  if (!custom) return CONFIRM_KEYS.has(normalized);
  if (custom.includes(normalized)) return true;
  // 안전장치: Enter 가 다른 액션에 명시 할당되지 않았으면 메뉴 탐색 최소 폴백으로 유지한다.
  return normalized === "enter" && !isKeyClaimedByOtherAction("enter", "confirm");
}

/** Cinematic advance deliberately excludes the legacy field-interaction E alias unless customized. */
export function isCinematicAdvanceKey(key: string): boolean {
  if (customKeyBindings.confirm) return isConfirmKey(key);
  return ["z", "enter", " "].includes(normalizeKey(key));
}

export function isCancelKey(key: string): boolean {
  const normalized = normalizeKey(key);
  const custom = customKeyBindings.cancel;
  if (!custom) return CANCEL_KEYS.has(normalized);
  if (custom.includes(normalized)) return true;
  // 안전장치: Escape 가 다른 액션에 명시 할당되지 않았으면 메뉴 탈출 최소 폴백으로 유지한다.
  return normalized === "escape" && !isKeyClaimedByOtherAction("escape", "cancel");
}

// 필드에서 메뉴를 여는 키. 취소와 동일하다(플레이어가 배우는 규칙을 하나로).
export function isMenuKey(key: string): boolean {
  return isCancelKey(key);
}

export function isDashKey(key: string): boolean {
  return getKeysForAction("dash").includes(normalizeKey(key));
}

export function isSkillKey(key: string): boolean {
  return getKeysForAction("skill").includes(normalizeKey(key));
}

// 액션 스킬 슬롯 순환. Q(캐스트) 옆이면서 이동(WASD)·확인(Z/Enter/Space/E)·취소(X/Esc)
// ·대시(Shift)·자동전투(F) 어디와도 겹치지 않는 키를 고른다.
export function isSkillCycleKey(key: string): boolean {
  return getKeysForAction("skillCycle").includes(normalizeKey(key));
}

// 액션 전투 선두 교대(동료 켜진 맵). 이동·확인·취소·대시·스킬(Q/R)·가드(C)·자동(F)와 겹치지 않는다.
export function isLeaderSwitchKey(key: string): boolean {
  return normalizeKey(key) === "v";
}

// 홀드 가드(방어). 누르고 있는 동안 피해가 줄고 스태미나가 탄다.
export function isGuardKey(key: string): boolean {
  return getKeysForAction("guard").includes(normalizeKey(key));
}

// 전용 순간 회피(액션 전투 한정). Shift 홀드는 순수 질주에 배정하고, 회피는 가드(C)·교대(V) 옆의 B 또는 Ctrl 로 분리한다.
export function isDodgeKey(key: string): boolean {
  const normalized = normalizeKey(key);
  return normalized === "b" || normalized === "control";
}

// 소울라이크 실시간 에스트 플라스크 음용 키(액션 전투 한정). 이동(WASD)·확인(Z/Space/E)·가드(C)·회피(B)·교대(V)·스킬(Q/R)과 겹치지 않는다.
export function isEstusFlaskKey(key: string): boolean {
  return normalizeKey(key) === "h";
}

// 액션 전투에서 스윙으로 라우팅되는 키. 확인 키 전체를 공격으로 받는다 —
// Space 만 공격이고 Z 는 조사로 남던 반쪽 라우팅이 결함이었다.
export function isAttackKey(key: string): boolean {
  return isConfirmKey(key);
}

// 전투 자동/배속 토글. 이동 키(WASD)와 겹치지 않는 키만 쓴다.
// 과거엔 A 였는데 WASD 로 걷던 플레이어가 전투에서 좌측 이동을 누르면
// 자동전투가 켜지는 충돌이 있었다(적대 리뷰 11).
export function isAutoBattleKey(key: string): boolean {
  return getKeysForAction("autoBattle").includes(normalizeKey(key));
}

export function isSpeedKey(key: string): boolean {
  return isDashKey(key);
}

// ── 손 슬롯(hand slot) ──
// 숫자키 1-9 = 직접 선택, 0 = 빈 손. `[`/`]` = 이전/다음 순환.
// 숫자키는 다른 서피스가 쓰지 않으므로 isRuntimeMenuKey 에 넣지 않는다 —
// 넣으면 필드 밖(대사·모달)에서까지 전역 가로채기 대상이 된다.
export function handSlotDigit(key: string): number | undefined {
  const normalized = normalizeKey(key);
  if (normalized.length !== 1) return undefined;
  const code = normalized.charCodeAt(0);
  if (code < 48 || code > 57) return undefined;
  return code - 48;
}

export function handSlotCycleDelta(key: string): number | undefined {
  const normalized = normalizeKey(key);
  if (normalized === "[") return -1;
  if (normalized === "]") return 1;
  return undefined;
}

export function directionForKey(key: string): Dir | null {
  const normalized = normalizeKey(key);
  if (!customKeyBindings.up && !customKeyBindings.down && !customKeyBindings.left && !customKeyBindings.right) {
    switch (normalized) {
      case "arrowdown":
      case "s":
        return "down";
      case "arrowleft":
      case "a":
        return "left";
      case "arrowright":
      case "d":
        return "right";
      case "arrowup":
      case "w":
        return "up";
      default:
        return null;
    }
  }
  if (getKeysForAction("up").includes(normalized)) return "up";
  if (getKeysForAction("down").includes(normalized)) return "down";
  if (getKeysForAction("left").includes(normalized)) return "left";
  if (getKeysForAction("right").includes(normalized)) return "right";
  return null;
}

/** Shop-only group traversal; do not capture Tab in unrelated runtime menus. */
export function isShopFocusGroupKey(key: string): boolean {
  return normalizeKey(key) === "tab";
}

export function isShopDetailScrollKey(key: string): boolean {
  return isNavKey(key) || ["pageup", "pagedown", "home", "end"].includes(normalizeKey(key));
}

export const SHOP_FOCUS_GROUP_KEY_LABEL = "Tab/Shift+Tab";
export const SHOP_CONFIRM_KEY_LABEL = "E/Z/Enter/Space";
export const SHOP_DETAIL_SCROLL_KEY_LABEL = "방향키/PageUp/PageDown/Home/End";

export function isNavKey(key: string): boolean {
  return directionForKey(key) !== null;
}

// 런타임이 전역에서 가로채는 키(방향 + 확인 + 취소).
export function isRuntimeMenuKey(key: string): boolean {
  return isNavKey(key) || isConfirmKey(key) || isCancelKey(key);
}

// 키 입력을 자기가 다 먹는 플레이 스테이지 내부 서피스. 전역 핸들러는 이게 떠 있으면 물러난다.
// runtime-name-entry 가 반드시 들어있어야 한다: 이름 입력은 숨긴 input 으로 숫자를 받으면서
// preventDefault 를 하지 않으므로, 가드가 없으면 이름에 숫자를 치는 순간 손 슬롯까지 같이 바뀜다.
const INPUT_CAPTURING_TEST_IDS = [
  "dialogue-box",
  "runtime-choices",
  "runtime-input-number",
  "runtime-name-entry",
  "tactics-battle",
] as const;

export const INPUT_CAPTURING_SELECTOR = INPUT_CAPTURING_TEST_IDS.map((id) => `[data-testid='${id}']`).join(", ");

export function isInputCapturingSurfaceActive(root: { querySelector(selector: string): unknown } | null | undefined): boolean {
  return Boolean(root?.querySelector(INPUT_CAPTURING_SELECTOR));
}

// ── 텍스트 입력 컨트롤 ──
// 글자를 받는 컨트롤(텍스트형 input·textarea·select·contentEditable)이 키 이벤트의 대상이면 그 키는
// 게임 입력이 아니다. 편집기 테스트 플레이 창의 런타임 디버그 패널에서 실측(2026-09-03): 숫자 입력창에
// 57 을 치면 손 슬롯 핸들러가 preventDefault 로 삼켜 값이 비었고, 방향키·w 는 캐릭터를 움직였고,
// Escape 는 게임 메뉴를 열었다. 체크박스·라디오·버튼은 글자를 받지 않으므로 게임 키로 둔다 — 여기까지
// 막으면 「타이틀 건너뛰기」 체크박스를 누른 뒤 Space/Enter 가 조용히 씹히는 새 함정이 생긴다.
// 편집기 쪽 같은 규칙: src/editor/hotkeys.ts §isTextEditingElement (출하 번들이 편집기 코드를 끌어오지
// 않도록 여기 따로 둔다).
const NON_TEXT_INPUT_TYPES: ReadonlySet<string> = new Set([
  "button",
  "checkbox",
  "color",
  "file",
  "hidden",
  "image",
  "radio",
  "range",
  "reset",
  "submit",
]);

export function isTextEntryTarget(target: unknown): boolean {
  if (!target || typeof target !== "object") return false;
  const element = target as { tagName?: unknown; isContentEditable?: unknown; getAttribute?: unknown; type?: unknown };
  if (typeof element.tagName !== "string") return false;
  const tag = element.tagName.toUpperCase();
  if (tag === "INPUT") {
    const attrType = typeof element.getAttribute === "function" ? (element.getAttribute as (name: string) => string | null)("type") : null;
    const rawType = attrType ?? (typeof element.type === "string" ? element.type : "");
    return !NON_TEXT_INPUT_TYPES.has(String(rawType).toLowerCase());
  }
  if (tag === "TEXTAREA" || tag === "SELECT") return true;
  if (element.isContentEditable === true) return true;
  const editable = typeof element.getAttribute === "function" ? (element.getAttribute as (name: string) => string | null)("contenteditable") : null;
  return editable !== null && editable !== "false";
}

/** 지금 포커스가 텍스트 입력 컨트롤에 있는가 — DOM 이 없는 환경(node 테스트)에서는 false. */
export function isTextEntryFocused(): boolean {
  if (typeof document === "undefined") return false;
  return isTextEntryTarget(document.activeElement);
}

/**
 * 한글·일본어 IME 가 조합 중인 keydown. `isComposing` 이 꺼진 첫 이벤트도 keyCode 229 / "Process" 다.
 * 이름 입력처럼 글자를 받는 화면은 이 이벤트를 단축키로 쓰지 않는다.
 */
export function isImeCompositionEvent(event: { readonly isComposing?: boolean; readonly key?: string; readonly keyCode?: number }): boolean {
  return event.isComposing === true || event.key === "Process" || event.key === "Unidentified" || event.keyCode === 229;
}

/**
 * IME 가 `event.key` 를 "Process" 로 바꿔도 `event.code` 에는 물리 키가 남는다.
 * 조합이 아닌 키는 그대로 돌려준다. 복원 못 하면 "Process" 가 그대로라 호출부가 버린다.
 */
export function keyboardEventKey(event: { readonly key: string; readonly code?: string; readonly keyCode?: number }): string {
  if (!isImeCompositionEvent(event)) return event.key;
  return keyFromPhysicalCode(event.code ?? "") ?? event.key;
}

/** 텍스트 칸·복원 못 한 IME 조합은 게임 키가 아니다. 칸 밖에서는 물리 키로 걷고 확인한다. */
export function runtimeKeyFromEvent(event: {
  readonly key: string;
  readonly code?: string;
  readonly keyCode?: number;
  readonly isComposing?: boolean;
  readonly target?: unknown;
}): string | null {
  if (isTextEntryTarget(event.target)) return null;
  const key = keyboardEventKey(event);
  if (key === "Process" || key === "Unidentified") return null;
  // 브라우저가 글자 자체를 보낸 조합(복원된 물리 키가 아님)은 게임 입력으로 쓰지 않는다.
  if (event.isComposing && key === event.key) return null;
  return key;
}

function keyFromPhysicalCode(code: string): string | null {
  const letter = /^Key([A-Z])$/.exec(code);
  if (letter) return letter[1]!.toLowerCase();
  const digit = /^Digit([0-9])$/.exec(code);
  if (digit) return digit[1]!;
  const numpad = /^Numpad([0-9])$/.exec(code);
  if (numpad) return numpad[1]!;
  switch (code) {
    case "Space": return " ";
    case "Enter":
    case "NumpadEnter": return "Enter";
    case "Escape": return "Escape";
    case "ShiftLeft":
    case "ShiftRight": return "Shift";
    case "Tab": return "Tab";
    case "Backspace": return "Backspace";
    case "Delete": return "Delete";
    case "Minus":
    case "NumpadSubtract": return "-";
    case "Equal": return "=";
    case "NumpadAdd": return "+";
    case "BracketLeft": return "[";
    case "BracketRight": return "]";
    case "PageUp": return "PageUp";
    case "PageDown": return "PageDown";
    case "Home": return "Home";
    case "End": return "End";
    case "ArrowUp":
    case "ArrowDown":
    case "ArrowLeft":
    case "ArrowRight":
      return code;
    default:
      return null;
  }
}
  

// ── 화면 안내 문구 ──
// 타이틀·전투 커맨드·전투 디렉터가 각자 다른 문자열을 띄우던 걸 여기로 모은다.
export const CONFIRM_KEY_LABEL = "Z/Enter/Space";
export const CANCEL_KEY_LABEL = "X/Esc";
export const NAV_KEY_LABEL = "방향키";
export const AUTO_BATTLE_KEY_LABEL = "F";
export const SPEED_KEY_LABEL = "Shift";

export const TITLE_KEY_PROMPT = "방향키로 고르고 Enter로 시작";
export const BATTLE_KEY_PROMPT = `Z\u00a0확인 · X\u00a0취소`;
export const CONTINUE_KEY_PROMPT = `${CONFIRM_KEY_LABEL}로 계속`;

// Authoring and the HUD share this binding-derived copy; it is not NPC dialogue.
const ACTION_GUIDE_KEYS = [
  "arrowup", "arrowdown", "arrowleft", "arrowright", "w", "a", "s", "d",
  "z", "enter", " ", "e", "shift", "c", "q", "r", "x", "escape",
] as const;

export const ACTION_CONTROL_BINDINGS = [
  { id: "move", keys: ACTION_GUIDE_KEYS.filter(isNavKey), label: "이동" },
  { id: "attack", keys: ACTION_GUIDE_KEYS.filter(isAttackKey), label: "대화·조사 / 공격" },
  { id: "dodge", keys: ACTION_GUIDE_KEYS.filter(isDashKey), label: "이동 중 회피" },
  { id: "guard", keys: ACTION_GUIDE_KEYS.filter(isGuardKey), label: "누르고 가드" },
  { id: "skill", keys: ACTION_GUIDE_KEYS.filter(isSkillKey), label: "스킬 사용" },
  { id: "cycle", keys: ACTION_GUIDE_KEYS.filter(isSkillCycleKey), label: "스킬 선택" },
  { id: "menu", keys: ACTION_GUIDE_KEYS.filter(isMenuKey), label: "메뉴·취소" },
] as const;

export function formatKeyLabel(key: string): string {
  switch (normalizeKey(key)) {
    case "arrowup": return "↑";
    case "arrowdown": return "↓";
    case "arrowleft": return "←";
    case "arrowright": return "→";
    case " ": return "Space";
    case "enter": return "Enter";
    case "escape": return "Esc";
    case "shift": return "Shift";
    case "tab": return "Tab";
    case "backspace": return "Backspace";
    case "delete": return "Del";
    case "pageup": return "PgUp";
    case "pagedown": return "PgDn";
    default: {
      const normalized = normalizeKey(key);
      return normalized.length === 1 ? normalized.toUpperCase() : normalized;
    }
  }
}

export function formatActionKeys(action: RemappableAction, separator = "/"): string {
  return getKeysForAction(action).map(formatKeyLabel).join(separator);
}

export const ACTION_CONTROLS_GUIDE = ACTION_CONTROL_BINDINGS.map(
  (binding) => `${binding.keys.map(formatKeyLabel).join("/")} ${binding.label}`,
).join("\n");
