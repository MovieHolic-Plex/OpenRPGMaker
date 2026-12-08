// databaseListVirtualizer.ts
// 레코드 리스트용 간단한 windowing(가상 스크롤) 유틸.
// 외부 라이브러리 없이 고정 행 높이 기준으로 화면에 보이는 슬라이스만 렌더한다.
// - 레코드 수가 THRESHOLD 이하이거나 뷰포트 높이를 측정할 수 없으면 전부 렌더(비활성).
// - 그 이상이면 스크롤 위치에 따라 [start, end) 구간만 렌더하고 위/아래는 스페이서로 높이를 채운다.

import { el } from "@/util/dom";

export const DEFAULT_ROW_HEIGHT = 24;
export const VIRTUALIZATION_THRESHOLD = 80;
export const DEFAULT_OVERSCAN = 8;

export type RowWindow = { readonly start: number; readonly end: number };

export type RowWindowParams = {
  readonly total: number;
  readonly scrollTop: number;
  readonly viewportHeight: number;
  readonly rowHeight?: number;
  readonly overscan?: number;
  readonly threshold?: number;
  // 그리드(갤러리) 모드의 열 수. 기본 1 = 기존 행 단위 윈도잉과 동일.
  readonly columns?: number;
};

// 순수 함수: 현재 스크롤/뷰포트 기준으로 렌더할 항목 구간을 계산한다.
// columns>1 이면 항목을 열 수만큼 묶어 '행' 단위로 윈도우를 잡고, 항목 인덱스로 환산해
// 반환한다(시작/끝이 항상 온전한 행 경계 = start 는 columns 의 배수).
export function computeRowWindow(params: RowWindowParams): RowWindow {
  const total = Math.max(0, Math.floor(params.total));
  if (total === 0) return { start: 0, end: 0 };
  const columns = normalizeColumns(params.columns);
  const rows = Math.ceil(total / columns);
  const rowHeight = params.rowHeight && params.rowHeight > 0 ? params.rowHeight : DEFAULT_ROW_HEIGHT;
  const overscan = Math.max(0, params.overscan ?? DEFAULT_OVERSCAN);
  const threshold = params.threshold ?? VIRTUALIZATION_THRESHOLD;
  // 임계값 이하이거나 높이를 알 수 없으면 가상화하지 않고 전부 렌더한다.
  // (columns>1 이어도 판정 기준은 항목 수 자체다 — 행 수가 아니다. 그래야 갤러리에서도
  // 80개 초과 픽스처가 실제로 윈도잉된다.)
  if (total <= threshold || params.viewportHeight <= 0) return { start: 0, end: total };
  const scrollTop = Math.max(0, params.scrollTop);
  const firstVisibleRow = Math.floor(scrollTop / rowHeight);
  const endRow = Math.min(rows, Math.ceil((scrollTop + params.viewportHeight) / rowHeight) + overscan);
  // 스크롤이 콘텐츠를 넘어서더라도 start 가 end 를 초과하지 않도록 클램프한다.
  const startRow = Math.min(Math.max(0, firstVisibleRow - overscan), endRow);
  return { start: startRow * columns, end: Math.min(total, endRow * columns) };
}

function normalizeColumns(columns: number | undefined): number {
  const value = Math.floor(columns ?? 1);
  // 0/음수/NaN 등 손상된 값은 1(단일 열)로 안전 폴백한다 — columns>total 도 rows=1 로 처리돼
  // 0 나눗셈 없이 전체가 렌더된다.
  return Number.isFinite(value) && value > 0 ? value : 1;
}

export type VirtualList<T = unknown> = {
  readonly element: HTMLElement;
  // 현재 스크롤/높이를 다시 측정해 필요한 경우 보이는 슬라이스를 재렌더한다.
  render(): void;
  // Reveal uses the same measured pitch and bounds as windowing/spacers.
  scrollToIndex(index: number): void;
  // Reveal and focus a row without moving focus back to a removed window.
  focusRow(index: number): boolean;
  // 같은 스크롤 컨테이너를 유지한 채 항목을 바꾼다(검색·선택 갱신). 스크롤 위치는 보존한다.
  setItems(items: readonly T[]): void;
  dispose(): void;
};

export type VirtualListOptions<T> = {
  readonly items: readonly T[];
  readonly renderRow: (item: T, index: number) => HTMLElement;
  readonly rowHeight?: number;
  readonly overscan?: number;
  readonly threshold?: number;
  // 그리드 열 수. 숫자(고정) 또는 컨테이너를 받아 렌더 폭에 따라 열 수를 정하는 함수
  // (브라우저에서 ResizeObserver 가 크기 변화를 render() 로 연결한다). 기본 1.
  readonly columns?: number | ((container: HTMLElement) => number);
  readonly className?: string;
  // 이미 문서에 붙은 스크롤러를 재사용한다. 주면 className 은 무시하고 자식만 갈아 끼운다.
  readonly container?: HTMLElement;
  // Opt-in CSS contract: block scroller, grid rowsHost, uniform border-box
  // row heights, gaps only inside rowsHost (not between the spacers).
  readonly measureRows?: boolean;
  readonly onScroll?: (scrollTop: number) => void;
  // Opt in to retaining overlapping DOM rows and recovering their focus.
  // Keys must be unique. setItems still rebuilds rows so their content stays fresh.
  readonly getRowKey?: (item: T, index: number) => string;
  /**
   * clientHeight 가 0일 때 쓸 뷰포트. 붙기 전·레이아웃 전에도 긴 아이콘 격자를 전부 만들지 않는다.
   * 생략하면 예전과 같이 높이를 모를 때 전체를 그린다(테스트 DOM).
   */
  readonly fallbackViewportHeight?: number;
};

// 스크롤 컨테이너 + 상/하단 스페이서 + 보이는 행 호스트를 구성한다.
// fake DOM(테스트)에서는 clientHeight/scrollTop 이 없으므로 항상 전부 렌더된다.
export function createVirtualList<T>(options: VirtualListOptions<T>): VirtualList<T> {
  const rowHeight = options.rowHeight && options.rowHeight > 0 ? options.rowHeight : DEFAULT_ROW_HEIGHT;
  const container = options.container ?? el("div", { class: options.className ?? "db-list" });
  const topSpacer = el("div", { class: "db-virtual-spacer db-virtual-spacer-top", attrs: { "aria-hidden": "true" } });
  const rowsHost = el("div", { class: "db-virtual-rows" });
  const bottomSpacer = el("div", { class: "db-virtual-spacer db-virtual-spacer-bottom", attrs: { "aria-hidden": "true" } });
  if (options.container) container.replaceChildren(topSpacer, rowsHost, bottomSpacer);
  else container.append(topSpacer, rowsHost, bottomSpacer);
  let items = options.items;

  // options.columns 는 프로퍼티 접근이라 클로저 안에서 타입 내로잉이 유지되지 않으므로
  // const 로 먼저 고정한다 (숫자 고정값 또는 폭 기반 함수).
  const columnsOption = options.columns;
  const resolveColumns: (container: HTMLElement) => number =
    typeof columnsOption === "function" ? columnsOption : () => columnsOption ?? 1;

  let current: RowWindow = { start: -1, end: -1 };
  let currentColumns = -1;
  let pitch = rowHeight;
  let gap = 0;
  let insetTop = 0;
  let insetBottom = 0;
  let maxScrollTop = 0;
  let disposed = false;
  let refreshRows = false;
  let retainedRows = new Map<string, { element: HTMLElement; index: number }>();

  const render = (): void => {
    if (disposed) return;
    const columns = normalizeColumns(resolveColumns(container));
    // Apply responsive columns BEFORE measuring: card height can depend on width.
    container.style.setProperty("--db-gallery-columns", String(columns));
    const sample = rowsHost.firstElementChild;
    if (options.measureRows && sample && typeof getComputedStyle === "function") {
      const height = sample.getBoundingClientRect().height;
      if (height > 0) {
        const hostStyle = getComputedStyle(rowsHost);
        const containerStyle = getComputedStyle(container);
        gap = Number.parseFloat(hostStyle.rowGap) || 0;
        pitch = height + gap;
        insetTop = (Number.parseFloat(hostStyle.paddingTop) || 0) + (Number.parseFloat(containerStyle.paddingTop) || 0);
        insetBottom = (Number.parseFloat(hostStyle.paddingBottom) || 0) + (Number.parseFloat(containerStyle.paddingBottom) || 0);
      }
    }
    const total = items.length;
    const rows = Math.ceil(total / columns);
    const measuredHeight = readNumber(container, "clientHeight");
    const viewportHeight = measuredHeight > 0 ? measuredHeight : (options.fallbackViewportHeight ?? 0);
    maxScrollTop = Math.max(0, insetTop + rows * pitch - (rows > 0 ? gap : 0) + insetBottom - viewportHeight);
    let scrollTop = readNumber(container, "scrollTop");
    // A wider gallery has fewer rows. Clamp against its NEW extent before
    // computing a slice, rather than producing an empty host at the old offset.
    if (options.measureRows && viewportHeight > 0 && scrollTop > maxScrollTop) {
      scrollTop = maxScrollTop;
      container.scrollTop = scrollTop;
    }
    const next = computeRowWindow({
      total,
      scrollTop: Math.max(0, scrollTop - insetTop),
      viewportHeight,
      rowHeight: pitch,
      columns,
      overscan: options.overscan,
      threshold: options.threshold,
    });
    // Each omitted row owns one pitch, including its boundary gap. The host
    // supplies the remaining rows' internal gaps and its padding exactly once.
    const startRow = Math.floor(next.start / columns);
    const endRow = Math.ceil(next.end / columns);
    topSpacer.style.height = `${startRow * pitch}px`;
    bottomSpacer.style.height = `${Math.max(0, rows - endRow) * pitch}px`;
    if (next.start === current.start && next.end === current.end && columns === currentColumns) return;
    current = next;
    currentColumns = columns;
    const active = container.ownerDocument.activeElement;
    const focused = options.getRowKey
      ? [...retainedRows].find(([, row]) => row.element.contains(active)) : undefined;
    const rendered: HTMLElement[] = [];
    const nextRows = new Map<string, { element: HTMLElement; index: number }>();
    for (let index = next.start; index < next.end; index += 1) {
      const key = options.getRowKey?.(items[index], index);
      const retained = key === undefined || refreshRows ? undefined : retainedRows.get(key);
      const element = retained?.element ?? options.renderRow(items[index], index);
      rendered.push(element);
      if (key !== undefined) nextRows.set(key, { element, index });
    }
    if (options.getRowKey) {
      // Do not detach overlapping rows: native focus survives ordinary scrolling.
      const keep = new Set(rendered);
      for (const child of Array.from(rowsHost.children)) if (!keep.has(child as HTMLElement)) child.remove();
      let cursor: Element | null = rowsHost.firstElementChild ?? null;
      for (const row of rendered) {
        if (row === cursor) cursor = cursor.nextElementSibling ?? null;
        else rowsHost.insertBefore(row, cursor);
      }
      if (focused) {
        const retained = nextRows.get(focused[0]);
        // Rebuilds/reordering can detach the focused node. If it left the window,
        // continue from the nearest mounted row without undoing the user's scroll.
        const target = retained?.element
          ?? rendered[Math.max(0, Math.min(rendered.length - 1, focused[1].index - next.start))];
        if (target && !target.contains(container.ownerDocument.activeElement)) {
          if (target === focused[1].element && active instanceof HTMLElement) active.focus({ preventScroll: true });
          else target.focus({ preventScroll: true });
        }
      }
    } else rowsHost.replaceChildren(...rendered);
    retainedRows = nextRows;
    refreshRows = false;
  };

  const onScroll = (): void => {
    if (disposed) return;
    options.onScroll?.(readNumber(container, "scrollTop"));
    render();
  };
  container.addEventListener("scroll", onScroll);
  // 행을 누르는 순간 브라우저가 포커스 스크롤로 scrollTop 을 끌어올린다. 누르기 직전 자리를 붙잡아 둔다.
  keepScrollOnPress(container);
  // 렌더 폭 변화(모달 리사이즈 등)에 따라 열 수를 다시 계산한다. 브라우저 전용 —
  // fake DOM(테스트)에는 ResizeObserver 가 없어 무시되고, 테스트는 clientWidth 를
  // 주입한 뒤 scroll 이벤트로 render() 를 트리거해 결정적으로 검증한다.
  const observer = typeof ResizeObserver === "function" ? new ResizeObserver(() => render()) : undefined;
  observer?.observe(container);
  render();
  return {
    element: container,
    render,
    scrollToIndex(index) {
      if (disposed) return;
      render();
      container.scrollTop = Math.min(maxScrollTop, Math.max(0, insetTop + Math.floor(index / currentColumns) * pitch));
      render();
    },
    focusRow(index) {
      if (disposed || !Number.isInteger(index) || index < 0 || index >= items.length) return false;
      render();
      const top = insetTop + Math.floor(index / currentColumns) * pitch;
      const bottom = top + pitch - gap;
      const viewport = readNumber(container, "clientHeight");
      const scroll = readNumber(container, "scrollTop");
      if (viewport > 0) {
        const offset = top < scroll ? top : bottom > scroll + viewport ? bottom - viewport : scroll;
        container.scrollTop = Math.min(maxScrollTop, Math.max(0, offset));
        render();
      }
      const row = rowsHost.children[index - current.start] as HTMLElement | undefined;
      if (!row) return false;
      row.focus({ preventScroll: true });
      return true;
    },
    setItems(next) {
      if (disposed) return;
      items = next;
      refreshRows = true;
      current = { start: -1, end: -1 };
      render();
    },
    dispose() {
      if (disposed) return;
      disposed = true;
      observer?.disconnect();
      container.removeEventListener("scroll", onScroll);
      items = [];
      retainedRows.clear();
      rowsHost.replaceChildren();
    },
  };
}

/**
 * 스크롤 상자 안의 항목을 누르면(포커스 기본 동작) 상자가 맨 위로 튀지 않게 한다.
 * 스크롤바를 잡는 누르기는 상자 자신이 대상이라 그대로 둔다.
 * 목록을 통째로 다시 만드는 경로는 이 함수가 아니라, 만들기 전에 읽어 둔 scrollTop 을 새 상자에 넣어야 한다.
 */
export function keepScrollOnPress(scroller: HTMLElement): void {
  scroller.addEventListener("pointerdown", (event) => {
    if (event.target === scroller) return;
    const top = scroller.scrollTop;
    const left = scroller.scrollLeft;
    const pressed = event.target instanceof Node ? event.target : null;
    const doc = scroller.ownerDocument;
    // 누르기 직전에 포커스를 가진 요소. 브라우저가 기본 포커스를 옮기기 전에 microtask 가 먼저 돌 수 있어,
    // 그대로 남아 있는 이 요소를 «포커스가 떠났다»로 읽으면 누른 컨트롤로 가는 포커스 스크롤을 되돌리지 못한다.
    const initialActive = doc.activeElement;
    let cancelled = false;
    // 누른 컨트롤로 가는 포커스는 이 누르기의 스크롤이라 되돌린다.
    // 그 뒤 방향키로 다른 행에 포커스가 가면, 아직 남은 프레임이 그 스크롤을 덮으면 안 된다.
    const focusLeftThePress = (): boolean => {
      const active = doc.activeElement;
      if (!(active instanceof Node) || !pressed || active === doc.body || active === initialActive) return false;
      if (active === pressed || pressed.contains(active)) return false;
      return !(active instanceof Element && active.contains(pressed));
    };
    const onFocus = (focusEvent: Event): void => {
      const next = focusEvent.target;
      if (!(next instanceof Node) || !pressed) return;
      if (next === pressed || pressed.contains(next) || (next instanceof Element && next.contains(pressed))) return;
      cancelled = true;
    };
    doc.addEventListener("focusin", onFocus, true);
    let remaining = typeof requestAnimationFrame === "function" ? 2 : 1;
    const restore = (): void => {
      if (focusLeftThePress()) cancelled = true;
      if (!cancelled && scroller.isConnected) {
        if (scroller.scrollTop !== top) scroller.scrollTop = top;
        if (scroller.scrollLeft !== left) scroller.scrollLeft = left;
      }
      remaining -= 1;
      if (remaining <= 0) doc.removeEventListener("focusin", onFocus, true);
    };
    queueMicrotask(restore);
    if (typeof requestAnimationFrame === "function") requestAnimationFrame(restore);
  }, true);
}

function readNumber(node: HTMLElement, key: "scrollTop" | "clientHeight"): number {
  const value = (node as unknown as Record<string, unknown>)[key];
  return typeof value === "number" && Number.isFinite(value) ? value : 0;
}
