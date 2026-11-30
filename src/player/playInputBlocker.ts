import { isTextEntryTarget } from "@/player/keyBindings";

const BLOCKED_POINTER_EVENTS = [
  "auxclick",
  "contextmenu",
  "dblclick",
  "dragstart",
  "mousedown",
  "mouseenter",
  "mousemove",
  "mouseover",
  "mouseup",
  "pointercancel",
  "pointerdown",
  "pointerenter",
  "pointermove",
  "pointerover",
  "pointerup",
  "selectstart",
  "touchcancel",
  "touchend",
  "touchmove",
  "touchstart",
  "wheel",
] as const;

type PlayPointerEvent = Pick<Event, "type" | "target"> & {
  readonly detail?: number;
};

/** 누름으로 취급하는 이벤트. 이동·호버는 포커스를 건드리지 않는다. */
const PRESS_EVENTS = new Set<string>(["mousedown", "pointerdown", "touchstart"]);

/** 휠로 읽는 목록. 누르기·호버는 그대로 막고, 스크롤만 브라우저에 맡긴다. */
const WHEEL_SCROLL_SELECTOR = [
  ".status-menu-detail-list",
  ".oprn-load-slots",
  ".dialogue-backlog-list",
  ".dialogue-log-list",
  ".runtime-shop-item-list",
  "[data-testid='shop-detail-scroll']",
  ".runtime-gift-list",
  ".runtime-schedule-list",
].join(", ");

export function installPlayPointerBlocker(root: HTMLElement): () => void {
  const controller = new AbortController();
  const options = { capture: true, passive: false, signal: controller.signal };
  const block = (event: Event): void => {
    if (!shouldBlockPlayPointerEvent(event)) return;
    if (PRESS_EVENTS.has(event.type)) releaseStrandedTextEntryFocus(event.target);
    event.preventDefault();
    event.stopPropagation();
    event.stopImmediatePropagation();
  };
  for (const type of BLOCKED_POINTER_EVENTS) root.addEventListener(type, block, options);
  root.addEventListener("click", block, options);
  return () => controller.abort();
}

/**
 * 마우스 입력을 연 게임(pointerInput)의 오른쪽 클릭 = 취소(Esc). 브라우저 문맥 메뉴는 띄우지 않는다.
 * 키보드와 같은 경로를 쓰도록 document 에 합성 keydown/keyup 을 보낸다(touchPad.ts 와 같은 방식).
 */
export function installRightClickCancel(root: HTMLElement): () => void {
  const controller = new AbortController();
  root.addEventListener("contextmenu", (event) => {
    event.preventDefault();
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    document.dispatchEvent(new KeyboardEvent("keyup", { key: "Escape", bubbles: true }));
  }, { signal: controller.signal });
  return () => controller.abort();
}

/**
 * 플레이 화면을 누르면 텍스트 필드에 갇힌 키보드 소유권을 되돌린다.
 *
 * 왜 여기인가(실측 2026-09-17): 편집기 타일 검색창에 포커스가 한 번 들어가면 테스트
 * 플레이에서 방향키가 죽는다 — input.ts 의 이동 두 경로가 isTextEntryFocused() 로
 * 스스로를 끄기 때문이다. 이 차단기가 mousedown 을 preventDefault 하므로 브라우저의
 * 기본 포커스 이전까지 취소되어, 플레이 화면을 눌러도 영영 복구되지 않았다
 * (편집기 캔버스는 mapSurfaceFocus.ts 로 이미 해결돼 있었고 플레이 쪽만 비어 있었다).
 * 누름을 가로채 기본 동작을 없애는 쪽이 포커스 이전까지 책임진다.
 */
function releaseStrandedTextEntryFocus(pressed: EventTarget | null): void {
  if (typeof document === "undefined") return;
  const active = document.activeElement;
  // 누른 대상이 그 텍스트 필드 자신이면 사용자가 방금 고른 포커스다. 빼앗지 않는다.
  if (!isTextEntryTarget(active) || active === pressed) return;
  (active as HTMLElement).blur?.();
}

/**
 * 마우스로 고를 수 있는 게임 UI. 누름·클릭만 통과시킨다(호버·끌기·휠은 여전히 막는다).
 *
 * 전투 커맨드·대상은 사장 1.37 VQA D1(2026-11-05)로 추가했다 — 데스크톱 1440 에서 여섯 버튼이
 * 모두 눌리지 않았다(같은 버튼 Enter 는 대상 선택을 열었다). 여기서는 click·pointerdown 계열만
 * 통과시키므로 전투 패널에 호버·끌기·휠이 새로 열리지 않는다. 커맨드 단추는 안쪽 <strong> 이
 * 실제 target 이므로 closest 로 조상까지 본다.
 */
const POINTER_MENU_ITEM_SELECTOR = [
  ".oprn-status-menu .status-menu-command",
  ".battle-scene button.battle-command",
  ".battle-scene [data-battle-targetable='true']",
  ".runtime-shop-overlay button",
  ".runtime-shop-overlay input",
  ".runtime-shop-overlay .runtime-shop-party-card",
  ".runtime-commerce-overlay button",
  ".runtime-gift-overlay button",
  ".runtime-chest-overlay button",
  ".runtime-schedule-overlay button",
  ".game-over-panel .game-over-choice",
  ".number-input-box button",
  ".dialogue-log-close",
  ".dialogue-backlog-close",
].join(", ");
const POINTER_MENU_EVENTS = new Set<string>(["click", "mousedown", "mouseup", "pointerdown", "pointerup"]);

export function shouldBlockPlayPointerEvent(event: PlayPointerEvent): boolean {
  if (isExplicitPointerOwner(event.target)) return false;
  // 게임 메뉴 명령은 마우스 클릭으로도 고른다 — 눈에 보이는 단추를 눌러도 아무 일이 없었다(HIG C-91).
  // 단추의 click 처리기는 키보드 합성 click 과 같은 runCommand 다. 맵 이동 같은 다른 누름은 그대로 막는다.
  if (POINTER_MENU_EVENTS.has(event.type) && hasClosestTarget(event.target, POINTER_MENU_ITEM_SELECTOR)) return false;
  // 휠은 칸을 고르거나 누르지 않는다. 넘치는 읽기 목록 위에서만 통과시킨다.
  // ESC 메뉴 상세(2026-10-17 리뷰 B2: 휠이 막혀 scrollTop 이 0)와 대화 기록·백로그.
  // 백로그 안내는 「휠·↑↓ 넘겨 보기」인데, 키보드 전용 플레이에서 휠이 여기서 막혀 목록이 안 움직였다.
  if (event.type === "wheel" && hasClosestTarget(event.target, WHEEL_SCROLL_SELECTOR)) return false;
  if (event.type !== "click") return true;
  // 키보드 커서 메뉴는 기존 버튼 핸들러를 재사용하기 위해 HTMLElement.click()을 합성한다.
  // 실제 마우스 click은 detail >= 1 이므로 막고, 키보드/테스트용 합성 click(detail 0/없음)은 통과시킨다.
  return typeof event.detail === "number" && event.detail > 0;
}

export function isExplicitPointerOwner(target: EventTarget | null | undefined): boolean {
  return hasClosestTarget(
    target,
    "[data-play-input-owner='touch-controls'], [data-play-input-owner='host-fullscreen'], [data-play-input-owner='license-notice'], [data-play-input-owner='play-ui']",
  );
}

function hasClosestTarget(target: EventTarget | null | undefined, selector: string): boolean {
  // Node 단위 테스트 환경에는 Element 글로벌이 없을 수 있어 duck-type 한다.
  if (!target || typeof target !== "object") return false;
  const node = target as { closest?: (selector: string) => unknown };
  if (typeof node.closest !== "function") return false;
  return Boolean(node.closest(selector));
}
