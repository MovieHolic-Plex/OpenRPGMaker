// editor/editRenderGate.ts
// 편집기 Phaser 게임의 유휴 렌더 생략.
//
// 편집기 게임은 fps 제한 없이 RAF 마다 step 을 돌고, 매 step 이 맵 타일 수천 개를 다시 그린다.
// 사용자가 아무것도 하지 않는 동안에도 GPU·메인 스레드를 계속 쓴다. 여기서는 **루프는 그대로 두고
// 렌더 단계만** 건너뛴다 — scene.update·트윈·타이머·애니메이션 시계·입력 폴링(PRE_RENDER)은
// 매 프레임 돈다. 그래서 무엇이 바뀌었는지 놓쳐도 로직은 멈추지 않고, 화면만 최대
// EDIT_RENDER_IDLE_HEARTBEAT_MS 늦는다.
//
// loop.sleep()/wake() 를 쓰지 않는 이유: 잠들면 트윈·공유 물 애니메이션·키보드 큐가 같이 멈춰
// 깨울 지점을 전부 열거해야 하고, 테스트 플레이 창의 잠재우기(editorGameSuspension)와 같은
// 스위치를 두고 다툰다. 렌더만 건너뛰면 둘은 서로를 모른다.
//
// 렌더를 건너뛴 프레임은 GL/2D 컨텍스트를 전혀 건드리지 않으므로 캔버스는 마지막으로 그린
// 그림을 그대로 보여 준다(preserveDrawingBuffer 와 무관 — 그리지 않은 프레임은 합성할 새 버퍼가 없다).
//
// 단 하나의 예외가 캔버스 버퍼 크기 변경이다. `canvas.width/height` 를 바꾸는 순간 버퍼는 비워지고
// (불투명 컨텍스트라 검정), 다음 렌더 전에 페인트가 오면 맵 칸 전체가 검게 한 번 깜빡인다. 조수 패널을
// 열거나 지시를 보내 레이아웃이 바뀌면 `fitCanvas` 가 Phaser 루프 **밖**(rAF·ResizeObserver)에서
// `scale.resize` 를 부르므로 이 창이 실제로 열렸다(2026-11-30 실측, 조수 패널 열기마다 검은 프레임 2~4장).
// 그래서 스케일 RESIZE 를 보면: 루프 밖이면 같은 태스크의 마이크로태스크에서 즉시 한 번 그리고,
// 루프 안이면 이번 step 의 렌더를 스로틀 없이 보장한다 — 비워진 버퍼가 합성될 틈이 없다.

export const EDIT_RENDER_IDLE_MS = 500;
export const EDIT_RENDER_IDLE_HEARTBEAT_MS = 1000;
const PENDING_MOVE_FRAMES = 2;
// 렌더가 프레임을 이 값보다 오래 붙잡는 환경(소프트웨어 GL·저사양)에서는 렌더 사이 최소 간격을 둔다.
// 보류된 렌더는 플래그·창이 남아 있어 반드시 나중에 그려진다 — 늦을 뿐 건너뛰지 않는다.
export const EDIT_RENDER_SLOW_FRAME_MS = 30;
export const EDIT_RENDER_SLOW_MIN_INTERVAL_MS = 100;
// 느린 GL 에서는 루프를 rAF 대신 setTimeout 으로 돌린다. 실측(소프트웨어 GL, 마우스 이동 40회): rAF 콜백이
// 하나라도 상시 돌면 Chromium 이 마우스 이동 디스패치를 프레임에 맞춰 늦춰 이동당 중앙값이 ~22ms 로 붙는다
// (Phaser 루프를 재우면 ~11ms, 빈 rAF 루프만 돌려도 ~21ms, setTimeout 루프는 ~10ms). 게이트가 렌더를 스로틀하므로
// 프레임 맞춤은 이미 의미가 없다. 프레임 간격이 이 값 밑으로 돌아오면(빠른 GPU) rAF 로 되돌린다.
export const EDIT_RENDER_TIMER_RESUME_FRAME_MS = 20;

export type EditRenderGateEvents = {
  readonly PRE_STEP: string;
  readonly STEP: string;
  readonly POST_STEP: string;
  readonly PRE_RENDER: string;
  readonly POST_RENDER: string;
  readonly DESTROY: string;
  readonly VISIBLE: string;
  readonly RESUME: string;
  /** `Phaser.Scale.Events.RESIZE` — 캔버스 버퍼가 비워지는 순간. 없으면 크기 변경 보정을 걸지 않는다. */
  readonly SCALE_RESIZE?: string;
};

type GateEmitter = {
  emit(event: string, ...args: unknown[]): unknown;
  on(event: string, fn: (...args: unknown[]) => void): unknown;
  once(event: string, fn: (...args: unknown[]) => void): unknown;
};

export type EditRenderGateGame = {
  step(time: number, delta: number): void;
  pendingDestroy: boolean;
  isPaused: boolean;
  runDestroy(): void;
  readonly events: GateEmitter;
  readonly scene: { update(time: number, delta: number): void; render(renderer: unknown): void };
  readonly renderer: { preRender(): void; postRender(): void } | null;
  readonly loop: {
    readonly started: boolean;
    callback: (time: number, delta: number) => void;
    readonly raf?: {
      readonly isRunning: boolean;
      readonly isSetTimeOut: boolean;
      readonly callback: (time: number) => void;
      readonly delay: number;
      start(callback: (time: number) => void, forceSetTimeOut: boolean, delay: number): void;
      stop(): void;
    } | null;
  };
  readonly canvas?: HTMLCanvasElement | null;
  /** Phaser ScaleManager. RESIZE 를 구독해 비워진 버퍼를 페인트 전에 다시 채운다. */
  readonly scale?: {
    on(event: string, fn: (...args: unknown[]) => void): unknown;
    off(event: string, fn: (...args: unknown[]) => void): unknown;
  } | null;
};

type GateState = {
  lastActiveAt: number;
  lastRenderAt: number;
  frameRequested: boolean;
  /** 평범한 pointermove 가 예약한 남은 렌더 횟수. 500ms 창 대신 몇 프레임만 그린다. */
  pendingFrames: number;
  /** 직전 step 이 렌더했는가 — 다음 step 과의 간격이 렌더(플러시) 비용을 담는다. */
  prevStepRendered: boolean;
  lastStepAt: number;
  /** 렌더 직후 프레임 간격의 이동평균(ms). 느린 GL 에서만 커진다. */
  slowFrameEma: number;
  /** 누르기·떼기 직후 첫 렌더는 스로틀을 건너뛴다 — 마지막 칸이 100ms 늦게 보이면 안 된다. */
  flushNext: boolean;
  /** 루프 밖에서 버퍼가 비워져 마이크로태스크 렌더가 예약돼 있다. */
  resizedOutsideStep: boolean;
  renderedFrames: number;
  skippedFrames: number;
};

const gates = new WeakMap<object, GateState>();

const POINTER_EVENTS = ["pointerdown", "pointermove", "pointerup", "pointercancel", "wheel"] as const;
const KEY_EVENTS = ["keydown", "keyup"] as const;

/** 다음 EDIT_RENDER_IDLE_MS 동안 매 프레임 렌더한다. 게이트가 없는 게임(플레이·테스트 mock)에는 no-op. */
export function markEditRenderActive(game: object | null | undefined): void {
  if (!game) return;
  const gate = gates.get(game);
  if (gate) gate.lastActiveAt = performance.now();
}

/**
 * 다음 step 한 번만 렌더한다. 주기적으로 한 칸씩 바뀌는 것(3fps 물 애니메이션)이 markEditRenderActive 를
 * 부르면 유휴 창이 영영 닫히지 않아 물이 보이는 동안 60fps 로 다시 그리게 된다.
 */
export function requestEditRenderFrame(game: object | null | undefined): void {
  if (!game) return;
  const gate = gates.get(game);
  if (gate) gate.frameRequested = true;
}

/** e2e·진단용 관측점. 게이트가 없으면 null. */
export function editRenderGateStats(game: object | null | undefined): { readonly renderedFrames: number; readonly skippedFrames: number } | null {
  const gate = game ? gates.get(game) : undefined;
  return gate ? { renderedFrames: gate.renderedFrames, skippedFrames: gate.skippedFrames } : null;
}

export function installEditRenderGate(game: EditRenderGateGame, events: EditRenderGateEvents): void {
  if (gates.has(game) || typeof game.step !== "function" || !game.loop) return;
  const now = performance.now();
  const gate: GateState = { lastActiveAt: now, lastRenderAt: -Infinity, frameRequested: false, pendingFrames: 0, prevStepRendered: false, lastStepAt: now, slowFrameEma: 0, flushNext: false, resizedOutsideStep: false, renderedFrames: 0, skippedFrames: 0 };
  gates.set(game, gate);

  // true: setTimeout 로 전환, false: rAF 로 복귀, null: 유지(히스테리시스). 루프가 자고 있거나 raf 가 없으면 무시.
  // 전환은 마이크로태스크로 미룬다 — 루프 콜백 안에서 stop/start 하면 콜백이 끝난 뒤 옛 step 이 다음 rAF 를 또 걸어 루프가 둘이 된다.
  let pacingSwitchQueued = false;
  const setTimerPacing = (timer: boolean | null): void => {
    const raf = game.loop.raf;
    if (timer === null || pacingSwitchQueued || !raf || !raf.isRunning || raf.isSetTimeOut === timer) return;
    pacingSwitchQueued = true;
    queueMicrotask(() => {
      pacingSwitchQueued = false;
      const current = game.loop.raf;
      if (!current || !current.isRunning || current.isSetTimeOut === timer) return;
      const callback = current.callback;
      current.stop();
      current.start(callback, timer, current.delay);
    });
  };

  const gatedStep = (time: number, delta: number): void => {
    inStep = true;
    try {
      runStep(time, delta);
    } finally {
      inStep = false;
    }
  };

  const runStep = (time: number, delta: number): void => {
    if (game.pendingDestroy) {
      game.runDestroy();
      return;
    }
    if (game.isPaused) return;
    const emitter = game.events;
    emitter.emit(events.PRE_STEP, time, delta);
    emitter.emit(events.STEP, time, delta);
    game.scene.update(time, delta);
    emitter.emit(events.POST_STEP, time, delta);
    const renderer = game.renderer;
    const at = performance.now();
    if (gate.prevStepRendered) gate.slowFrameEma = gate.slowFrameEma * 0.7 + (at - gate.lastStepAt) * 0.3;
    gate.lastStepAt = at;
    setTimerPacing(gate.slowFrameEma > EDIT_RENDER_SLOW_FRAME_MS ? true : gate.slowFrameEma < EDIT_RENDER_TIMER_RESUME_FRAME_MS ? false : null);
    const throttled = !gate.flushNext && gate.slowFrameEma > EDIT_RENDER_SLOW_FRAME_MS && at - gate.lastRenderAt < EDIT_RENDER_SLOW_MIN_INTERVAL_MS;
    const render = renderer !== null && !throttled && (
      gate.frameRequested
      || gate.pendingFrames > 0
      || at - gate.lastActiveAt < EDIT_RENDER_IDLE_MS
      || at - gate.lastRenderAt >= EDIT_RENDER_IDLE_HEARTBEAT_MS
    );
    gate.prevStepRendered = render;
    if (!render) {
      // InputManager 의 포인터 over/out 폴링이 PRE_RENDER 에 걸려 있다 — 그리지 않아도 보낸다.
      emitter.emit(events.PRE_RENDER, renderer, time, delta);
      gate.skippedFrames += 1;
      return;
    }
    if (gate.pendingFrames > 0) gate.pendingFrames -= 1;
    renderFrame(renderer, time, delta, at);
  };

  const renderFrame = (renderer: NonNullable<EditRenderGateGame["renderer"]>, time: number, delta: number, at: number): void => {
    gate.lastRenderAt = at;
    gate.flushNext = false;
    gate.frameRequested = false;
    gate.resizedOutsideStep = false;
    gate.renderedFrames += 1;
    const emitter = game.events;
    renderer.preRender();
    emitter.emit(events.PRE_RENDER, renderer, time, delta);
    game.scene.render(renderer);
    renderer.postRender();
    emitter.emit(events.POST_RENDER, renderer, time, delta);
  };

  // 캔버스 버퍼 크기가 바뀌었다 = 버퍼가 비워졌다. 다음 페인트 전에 반드시 다시 그린다.
  let inStep = false;
  const onScaleResize = (): void => {
    gate.frameRequested = true;
    gate.flushNext = true;
    if (inStep || gate.resizedOutsideStep) return;
    gate.resizedOutsideStep = true;
    // 마이크로태스크: 리사이즈를 부른 코드(맞춤·CSS 크기 동기화)가 끝난 뒤, 이 태스크의 페인트 전에 돈다.
    // 같은 태스크에서 크기가 여러 번 바뀌어도 한 번만 그린다.
    queueMicrotask(() => {
      if (!gate.resizedOutsideStep) return; // 그 사이 step 이 이미 그렸다.
      gate.resizedOutsideStep = false;
      const renderer = game.renderer;
      // 루프가 시작되기 전(부팅 중 첫 맞춤)에는 렌더러가 아직 준비되지 않았다 — step 이 첫 프레임을 그린다.
      if (!renderer || !game.loop.started || game.pendingDestroy || game.isPaused || !gates.has(game)) return;
      const at = performance.now();
      renderFrame(renderer, at, 0, at);
    });
  };
  // Game.start 가 `this.step.bind(this)` 를 루프에 넘기므로, 시작 전이면 자기 속성으로 덮는 것으로 충분하다.
  game.step = gatedStep;
  if (game.loop.started) game.loop.callback = gatedStep;

  const wake = (): void => markEditRenderActive(game);
  // 눌린 채 움직이는 포인터는 캠버스에서 시작한 드래그일 때만 깨운다 — 칠하다 캠버스 밖으로 나가도
  // 계속 그리지만, 사이드바 클릭·스크롤바 드래그마다 맵 전체를 500ms 동안 매 프레임 다시 그리지는 않는다
  // (2026-09-26 실측). 상태를 바꾸는 클릭은 EditScene 의 store/editorState 구독이 따로 깨운다.
  let strokeFromCanvas = false;
  const onPointer = (event: Event): void => {
    const canvas = game.canvas;
    const host = canvas?.parentElement ?? canvas;
    const target = event.target instanceof Node ? event.target : null;
    const inside = Boolean(host && target && host.contains(target));
    if (event.type === "pointerdown") strokeFromCanvas = inside;
    const pressed = "buttons" in event && typeof event.buttons === "number" && event.buttons !== 0;
    if (inside || (pressed && strokeFromCanvas) || (strokeFromCanvas && (event.type === "pointerup" || event.type === "pointercancel"))) {
      // 움직임만으로는 짧은 프레임 예산만 예약한다(입력 반영 1프레임 + 여유 1프레임). 칠하기가 바꾼 타일은
      // store 구독이 requestEditRenderFrame 으로 따로 그린다. 500ms 매 프레임 창은 누르기·떼기·휠에만 연다.
      if (event.type === "pointermove") gate.pendingFrames = PENDING_MOVE_FRAMES;
      else {
        wake();
        if (event.type !== "wheel") gate.flushNext = true;
      }
    }
    if (event.type === "pointerup" || event.type === "pointercancel") strokeFromCanvas = false;
  };
  // 글자 입력칸(타일 검색·조수 입력창)의 타이핑은 캠버스를 깨우지 않는다. 단축키는 본문이 받고,
  // 그 결과의 상태 변화·카메라 이동은 EditScene 이 스스로 깨운다.
  const onKey = (event: Event): void => {
    const target = event.target;
    if (target instanceof HTMLElement && (target.isContentEditable || target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.tagName === "SELECT")) return;
    wake();
  };
  if (typeof window !== "undefined") {
    for (const type of POINTER_EVENTS) window.addEventListener(type, onPointer, { capture: true, passive: true });
    for (const type of KEY_EVENTS) window.addEventListener(type, onKey, { capture: true, passive: true });
    window.addEventListener("resize", wake, { passive: true });
  }
  const canvasListeners = (canvas: HTMLCanvasElement | null | undefined, add: boolean): void => {
    if (!canvas) return;
    if (add) canvas.addEventListener("webglcontextrestored", wake);
    else canvas.removeEventListener("webglcontextrestored", wake);
  };
  const boundCanvas = game.canvas ?? null;
  canvasListeners(boundCanvas, true);
  const scale = events.SCALE_RESIZE ? game.scale ?? null : null;
  if (scale && events.SCALE_RESIZE) scale.on(events.SCALE_RESIZE, onScaleResize);
  game.events.on(events.VISIBLE, wake);
  game.events.on(events.RESUME, wake);
  game.events.once(events.DESTROY, () => {
    if (typeof window !== "undefined") {
      for (const type of POINTER_EVENTS) window.removeEventListener(type, onPointer, { capture: true });
      for (const type of KEY_EVENTS) window.removeEventListener(type, onKey, { capture: true });
      window.removeEventListener("resize", wake);
    }
    canvasListeners(boundCanvas, false);
    if (scale && events.SCALE_RESIZE) scale.off(events.SCALE_RESIZE, onScaleResize);
    gates.delete(game);
  });
}
