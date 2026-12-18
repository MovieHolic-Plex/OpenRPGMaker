// 연출 선언 레이어 — 「배우 + 관계 + 타이밍」을 script_cutscene beat 로 컴파일한다(순수 함수).
// 조수는 픽셀 좌표를 계산하지 않는다. «트럭 앞면이 인물 몸통에 35% 파고든다», «화면 오른쪽 밖에서 들어온다» 처럼
// 다른 배우·화면 기준의 관계를 쓰면, 그림 크기를 아는 이 컴파일러가 좌표를 정한다.
// 좌표 규약: 배우의 위치는 «발 밑 가운데»(x = 가로 중심, y = 바닥) 픽셀. 모든 그림은 100% 배율(도트 크기를 섞지 않는다).
// 같은 때에 겹쳐 도는 일(withPrevious)은 시각 표를 합쳐 wait 로 이어 붙인다 — parallel beat 와 달리 걷기 프레임 교체·이징도 동시에 돈다.

import { SPRITE_POSES, type SpritePose } from "../../project/eventCommands/cinematicStaging";

export type Side = "left" | "right" | "top" | "bottom";
export type Facing = "left" | "right";

export interface PlaceSpec {
  readonly x?: number; readonly y?: number;
  /** 화면 비율(0~1) 위치 — 발 밑 가운데 기준. */
  readonly fx?: number; readonly fy?: number;
  /** 현재 위치에서의 변위(px). */
  readonly dx?: number; readonly dy?: number;
  /** 다른 배우 옆. side 는 그 배우의 어느 쪽인가("front" 는 그 배우가 바라보는 쪽). */
  readonly at?: string; readonly side?: Side | "front" | "back"; readonly gap?: number;
  /** 맵 칸 위치(맵 위 배우 전용: ghost 주인공·NPC 이벤트). at 과 함께 쓰면 gap 은 «칸» 단위. */
  readonly tile?: { readonly x: number; readonly y: number };
  /** 다른 배우와 몸이 겹치게(0~1: 상대 몸 폭 중 파고드는 비율). 움직이는 배우의 앞면이 상대 안으로 들어간다. */
  readonly touch?: string; readonly overlap?: number;
  /** 화면 밖 — 그 방향 화면 가장자리 바깥(그림이 완전히 가려지는 곳). 나머지 축은 현재 위치. */
  readonly offscreen?: Side;
}

export type StageStep =
  | { readonly do: "show"; readonly actor: string; readonly to?: PlaceSpec; readonly pose?: string }
  | { readonly do: "hide"; readonly actor: string }
  | { readonly do: "move"; readonly actor: string; readonly to: PlaceSpec; readonly ms?: number; readonly ease?: "linear" | "in" | "out" | "inout"; readonly anim?: "walk" | "bob" | "none" }
  | { readonly do: "enter"; readonly actor: string; readonly from: Side; readonly to: PlaceSpec; readonly ms?: number; readonly ease?: "linear" | "in" | "out" | "inout"; readonly anim?: "walk" | "bob" | "none" }
  | { readonly do: "exit"; readonly actor: string; readonly to: Side; readonly ms?: number; readonly ease?: "linear" | "in" | "out" | "inout"; readonly anim?: "walk" | "bob" | "none" }
  | { readonly do: "pose"; readonly actor: string; readonly pose: string }
  | { readonly do: "fling"; readonly actor: string; readonly dir?: Side; readonly ms?: number; readonly spin?: number }
  | { readonly do: "say"; readonly speaker?: string; readonly text: string; readonly context?: string; readonly autoAdvance?: boolean; readonly position?: "auto" | "top" | "center" | "bottom" }
  | { readonly do: "wait"; readonly ms: number }
  | { readonly do: "flash"; readonly ms?: number; readonly color?: "white" | "red" | "green" | "blue" | "yellow" | "purple" | "black" }
  | { readonly do: "shake"; readonly ms?: number; readonly intensity?: number; readonly axis?: "both" | "horizontal" | "vertical" }
  /** 대형 유닛이 맵의 것을 부순다 — 화면 흔들림+먼지/폭발+효과음+그 칸의 장식 제거(또는 타일 교체). 맵 칸 좌표(show_map_region 의 칸). */
  | { readonly do: "smash"; readonly tile: { readonly x: number; readonly y: number }; readonly w?: number; readonly h?: number; readonly layer?: "lower" | "upper"; readonly tileId?: number; readonly effect?: "dust" | "explosion" | "smoke" | "fire"; readonly intensity?: number; readonly ms?: number; readonly resourceId?: string }
  | { readonly do: "se" | "bgm"; readonly resourceId: string }
  | { readonly do: "whiteout"; readonly ms?: number }
  /** whiteout 로 덮은 흰 화면을 걷어 낸다(새 장소에서 «눈을 뜨는» 연출). */
  | { readonly do: "dewhite"; readonly ms?: number }
  /** ghost 배우(맵 위 실제 인물)가 그쪽을 바라본다. */
  | { readonly do: "turn"; readonly actor: string; readonly dir: "up" | "down" | "left" | "right"; readonly wait?: boolean }
  /** 게임의 전투 애니메이션(화염·폭발…)을 ghost 배우 위에서 재생한다. ms 는 재생을 기다리는 시간. */
  | { readonly do: "animate"; readonly actor: string; readonly animationId: string; readonly ms?: number }
  /** 화면의 모든 그림(배경·배우·흰 막)을 지운다 — 장소를 옮기기 전에. */
  | { readonly do: "clear" }
  | { readonly do: "transfer"; readonly mapId: string; readonly x: number; readonly y: number; readonly facing?: "up" | "down" | "left" | "right"; readonly fade?: "black" | "white" | "none" }
  | { readonly do: "fade"; readonly direction: "in" | "out"; readonly ms?: number }
  /** 분위기 — 화면 색조(밤·노을·피)·날씨·영화식 띠·카메라. 배우와 상관없이 그 시각에 걸린다. */
  | { readonly do: "tint"; readonly tintColor: string; readonly ms?: number }
  | { readonly do: "weather"; readonly weather: "none" | "rain" | "storm" | "snow" | "fog" | "meteor" | "petals"; readonly intensity?: number; readonly ms?: number }
  | { readonly do: "letterbox"; readonly show: boolean; readonly ms?: number }
  | { readonly do: "camera"; readonly mode: "pan" | "follow" | "fixed" | "return"; readonly x?: number; readonly y?: number; readonly zoom?: number; readonly ms?: number }
  | { readonly do: "expect"; readonly touching: readonly [string, string]; readonly min?: number };

export type TimedStep = StageStep & { readonly withPrevious?: boolean };

export interface StageActor {
  readonly name: string;
  readonly width: number;
  readonly height: number;
  readonly facing: Facing;
  /** 포즈 이름 → picture 리소스 id. "default" 가 시작 그림. */
  readonly poses: Readonly<Record<string, string>>;
  /** 방향별 걷기 프레임 [0,1,2] picture id(캐릭터셋 배우만). */
  readonly walk?: Readonly<Partial<Record<Side | "down" | "up", readonly [string, string, string]>>>;
  readonly at?: PlaceSpec;
  readonly z?: number;
  /** 그림 크기 배율(%). 큰 그림을 화면에 맞게 줄일 때. width·height 는 이미 이 배율이 곱해진 값이다. */
  readonly scale?: number;
  /** 맵 위의 실제 인물(주인공·NPC)이 서 있는 화면 자리를 표시만 한다 — 그림은 그리지 않고, touch·at·expect 의 기준으로만 쓴다. at 필수. */
  readonly ghost?: boolean;
  /** 맵 위 실제 배우를 조종하는 대상: "player" 또는 이벤트 id. 있으면 그림이 아니라 맵 명령(moveActor·animation)으로 움직인다. */
  readonly mapTarget?: string;
  /** 맵 위 배우의 현재 칸. */
  readonly tile?: { readonly x: number; readonly y: number };
}

export interface StageInput {
  readonly viewport: { readonly width: number; readonly height: number };
  readonly backdrop?: { readonly id: string; readonly width: number; readonly height: number };
  readonly actors: readonly StageActor[];
  readonly steps: readonly TimedStep[];
  readonly whiteResourceId: string;
  /** 컷신이 도는 맵 — smash 가 칸을 바꿀 맵. */
  readonly mapId?: string;
}

export interface StageResult {
  readonly beats: Record<string, unknown>[];
  /** 접촉·기대 검사 결과(겹침 비율). */
  readonly contacts: readonly { readonly step: number; readonly pair: string; readonly overlap: number }[];
  readonly durationMs: number;
  readonly layout: Readonly<Record<string, { readonly x: number; readonly y: number; readonly width: number; readonly height: number }>>;
}

export class StageError extends Error {
  constructor(message: string, readonly stepIndex?: number) {
    super(stepIndex === undefined ? message : `steps[${stepIndex}]: ${message}`);
    this.name = "StageError";
  }
}

interface ActorState {
  readonly spec: StageActor;
  readonly pictureId: string;
  x: number; y: number;
  tile?: { x: number; y: number };
  shown: boolean;
  pose: string;
  walkPhase: number;
}

interface TimedEvent { readonly t: number; readonly order: number; readonly beat: Record<string, unknown> }

const WALK_STEP_MS = 230;
const WALK_CYCLE = [1, 0, 1, 2] as const;
const IMPACT_HITSTOP_MS = 60;
const FLING_ARC_SEGMENTS = 5;
const VEHICLE_ACTOR_NAME = /트럭|자동차|승용차|버스|택시|열차|기차|전차|오토바이|자전거|마차|수레|차량|구급차|소방차|경찰차|\b(truck|car|bus|van|taxi|train|tram|vehicle|bike|moto|cart|carriage|ambulance|firetruck|police)\b/iu;
const NATIVE_EASING: Record<NonNullable<Extract<StageStep, { do: "move" }>["ease"]>, "easeIn" | "easeOut" | "easeInOut" | undefined> = {
  linear: undefined,
  in: "easeIn",
  out: "easeOut",
  inout: "easeInOut",
};
const EASE: Record<NonNullable<Extract<StageStep, { do: "move" }>["ease"]>, (t: number) => number> = {
  linear: (t) => t,
  in: (t) => t * t,
  out: (t) => 1 - (1 - t) * (1 - t),
  inout: (t) => (t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t)),
};
const round = (n: number): number => Math.round(n);

function shouldAutoBob(a: ActorState, travel: number, ms: number, anim: "walk" | "bob" | "none" | undefined): boolean {
  if (anim === "bob") return true;
  if (anim === "none" || anim === "walk") return false;
  // 바퀴 탈것·가로로 긴 물체·빠른 돌진(>=160px/s)은 발걸음 출렁임 없이 매끄럽게 미끄러진다.
  if (a.spec.width > a.spec.height * 1.25) return false;
  if (VEHICLE_ACTOR_NAME.test(a.spec.name)) return false;
  if (ms > 0 && travel / ms >= 0.16) return false;
  return travel >= 24 && ms >= 400;
}

export function compileStage(input: StageInput): StageResult {
  const { viewport: { width: W, height: H } } = input;
  const states = new Map<string, ActorState>();
  let whiteUp = false;
  const usedPictures = new Set<string>();
  input.actors.forEach((spec, index) => {
    if (states.has(spec.name)) throw new StageError(`배우 이름 '${spec.name}' 이 중복됩니다.`);
    // 같은 z 를 둔 배우가 같은 그림 번호를 쓰면 «지워지기 전에 다시 표시» 충돌이 난다 — 겹치면 한 칸씩 위로 민다(층 순서는 유지).
    let z = spec.z ?? 2 + index;
    while (usedPictures.has(`pic${z}`) || z === 90) z += 1;
    usedPictures.add(`pic${z}`);
    states.set(spec.name, { spec, pictureId: `pic${z}`, x: W / 2, y: H / 2, ...(spec.tile ? { tile: { ...spec.tile } } : {}), shown: false, pose: "default", walkPhase: 0 });
  });
  const actorOf = (name: unknown, stepIndex: number): ActorState => {
    const found = typeof name === "string" ? states.get(name) : undefined;
    if (!found) throw new StageError(`배우 '${String(name)}' 가 actors 에 없습니다(있는 배우: ${[...states.keys()].join(", ") || "없음"}).`, stepIndex);
    return found;
  };
  const box = (a: ActorState): { x0: number; y0: number; x1: number; y1: number } => ({ x0: a.x - a.spec.width / 2, y0: a.y - a.spec.height, x1: a.x + a.spec.width / 2, y1: a.y });
  const resourceOf = (a: ActorState): string => a.spec.poses[a.pose] ?? a.spec.poses.default!;

  const place = (a: ActorState, spec: PlaceSpec, stepIndex: number): { x: number; y: number } => {
    if (spec.offscreen) {
      const halfW = a.spec.width / 2 + 8;
      if (spec.offscreen === "left") return { x: -halfW, y: a.y };
      if (spec.offscreen === "right") return { x: W + halfW, y: a.y };
      if (spec.offscreen === "top") return { x: a.x, y: -8 };
      return { x: a.x, y: H + a.spec.height + 8 };
    }
    if (spec.touch !== undefined) {
      const other = actorOf(spec.touch, stepIndex);
      const ob = box(other);
      const overlap = Math.max(0.05, Math.min(0.95, spec.overlap ?? 0.35));
      const dive = overlap * other.spec.width;
      // 움직이는 배우의 앞면(바라보는 쪽 가장자리)이 상대 몸 안으로 dive 만큼 들어간다. 세로는 상대 발 높이 + dy.
      const cx = a.spec.facing === "left" ? ob.x1 - dive + a.spec.width / 2 : ob.x0 + dive - a.spec.width / 2;
      return { x: round(cx), y: round(other.y + (spec.dy ?? 0)) };
    }
    if (spec.at !== undefined) {
      const other = actorOf(spec.at, stepIndex);
      const ob = box(other);
      const gap = spec.gap ?? 2;
      let side = spec.side ?? "right";
      if (side === "front") side = other.spec.facing;
      if (side === "back") side = other.spec.facing === "left" ? "right" : "left";
      if (side === "left") return { x: round(ob.x0 - gap - a.spec.width / 2), y: round(other.y) };
      if (side === "right") return { x: round(ob.x1 + gap + a.spec.width / 2), y: round(other.y) };
      if (side === "top") return { x: round(other.x), y: round(ob.y0 - gap) };
      return { x: round(other.x), y: round(other.y + gap + a.spec.height) };
    }
    let x = a.x, y = a.y;
    if (spec.x !== undefined) x = spec.x;
    if (spec.fx !== undefined) x = spec.fx * W;
    if (spec.y !== undefined) y = spec.y;
    if (spec.fy !== undefined) y = spec.fy * H;
    if (spec.dx !== undefined) x += spec.dx;
    if (spec.dy !== undefined) y += spec.dy;
    return { x: round(x), y: round(y) };
  };

  const topLeft = (a: ActorState, x = a.x, y = a.y): { x: number; y: number } => ({ x: round(x - a.spec.width / 2), y: round(y - a.spec.height) });
  const showBeats = (a: ActorState): Record<string, unknown>[] => {
    if (a.spec.ghost || a.spec.mapTarget !== undefined) return [];
    const p = topLeft(a);
    // 이미 화면에 떠 있는 그림은 erase→show 대신 move(durationMs:0, resourceId)로 제자리 교체해 DOM 깜빡임과 show 중복 경고를 모두 피한다.
    if (a.shown) {
      return [
        { kind: "picture", action: "move", pictureId: a.pictureId, resourceId: resourceOf(a), x: p.x, y: p.y, durationMs: 0, ...(a.spec.scale && a.spec.scale !== 100 ? { scale: a.spec.scale } : {}) },
      ];
    }
    return [
      { kind: "picture", action: "show", pictureId: a.pictureId, resourceId: resourceOf(a), x: p.x, y: p.y, ...(a.spec.scale && a.spec.scale !== 100 ? { scale: a.spec.scale } : {}) },
    ];
  };

  const directionOf = (dx: number, dy: number): "up" | "down" | "left" | "right" => (Math.abs(dx) >= Math.abs(dy) ? (dx < 0 ? "left" : "right") : dy < 0 ? "up" : "down");

  /** 한 걸음 시퀀스 → 시각 표. 시작 시각 t0. */
  const moveEvents = (a: ActorState, to: { x: number; y: number }, ms: number, ease: keyof typeof EASE, anim: "walk" | "bob" | "none" | undefined, t0: number, order: { n: number }): TimedEvent[] => {
    const events: TimedEvent[] = [];
    const walkFrames = anim === "none" ? undefined : (a.spec.walk ? a.spec.walk?.[directionOf(to.x - a.x, to.y - a.y)] : undefined);
    const travel = Math.hypot(to.x - a.x, to.y - a.y);
    const bob = !walkFrames && shouldAutoBob(a, travel, ms, anim);
    if (!walkFrames && !bob) {
      // 발걸음·출렁임이 없는 이동(탈것 주행 등)은 단일 Move Picture + 네이티브 이징으로 60fps 매끄럽게 보간한다.
      const dest = topLeft(a, to.x, to.y);
      const nativeEasing = NATIVE_EASING[ease];
      events.push({
        t: t0,
        order: order.n++,
        beat: {
          kind: "picture",
          action: "move",
          pictureId: a.pictureId,
          x: dest.x,
          y: dest.y,
          durationMs: round(ms),
          ...(nativeEasing ? { easing: nativeEasing } : {}),
          ...(a.spec.scale && a.spec.scale !== 100 ? { scale: a.spec.scale } : {}),
        },
      });
      a.x = to.x; a.y = to.y;
      return events;
    }
    const segments = Math.max(1, round(ms / WALK_STEP_MS));
    const from = { x: a.x, y: a.y };
    for (let i = 1; i <= segments; i += 1) {
      const t = t0 + ((i - 1) * ms) / segments;
      const k = EASE[ease](i / segments);
      const px = from.x + (to.x - from.x) * k, py = from.y + (to.y - from.y) * k;
      const frame = walkFrames ? walkFrames[WALK_CYCLE[(a.walkPhase + i - 1) % WALK_CYCLE.length]!] : undefined;
      const dest = topLeft(a, px, py);
      // 출렁임(bob) 마지막 구간은 항상 땅(lift=0)에 내려앉아 공중에 뜬 채 끝나지 않게 한다.
      const lift = bob && i < segments && i % 2 === 1 ? Math.max(2, round(a.spec.height * 0.04)) : 0;
      events.push({
        t,
        order: order.n++,
        beat: {
          kind: "picture",
          action: "move",
          pictureId: a.pictureId,
          ...(frame ? { resourceId: frame } : {}),
          x: dest.x,
          y: dest.y - lift,
          durationMs: round(ms / segments),
          ...(a.spec.scale && a.spec.scale !== 100 ? { scale: a.spec.scale } : {}),
        },
      });
    }
    if (walkFrames) {
      a.walkPhase += segments;
      a.pose = "default";
    }
    a.x = to.x; a.y = to.y;
    return events;
  };

  /**
   * 대화창이 화면 위·아래 약 40%를 덮는다고 보고, 지금 화면에 있는 배우(그림·맵 위 주인공)와 덜 겹치는 쪽을 고른다.
   * 인물이 화면 아래쪽에 서 있으면 top, 위쪽이면 bottom. 명시(top·center·bottom)는 그대로 쓴다.
   */
  const sayPosition = (requested: "auto" | "top" | "center" | "bottom" | undefined): "top" | "center" | "bottom" => {
    if (requested === "top" || requested === "center" || requested === "bottom") return requested;
    const band = (y0: number, y1: number): number => {
      let area = 0;
      for (const a of states.values()) {
        if (!a.shown && !a.spec.ghost) continue;
        const b = box(a);
        const h = Math.max(0, Math.min(b.y1, y1) - Math.max(b.y0, y0));
        const w = Math.max(0, Math.min(b.x1, W) - Math.max(b.x0, 0));
        area += h * w;
      }
      return area;
    };
    return band(0, H * 0.4) < band(H * 0.6, H) ? "top" : "bottom";
  };

  /** 맵 위 배우의 도착 칸. tile 절대·at 상대(gap 은 칸)·dx/dy 상대 칸. */
  const tileTarget = (a: ActorState, spec: PlaceSpec, stepIndex: number): { x: number; y: number } => {
    if (!a.tile) throw new StageError(`맵 위 배우 '${a.spec.name}' 의 현재 칸을 모릅니다(이벤트 id 나 tile 필요).`, stepIndex);
    if (spec.tile) return { x: spec.tile.x, y: spec.tile.y };
    if (spec.at !== undefined) {
      const other = actorOf(spec.at, stepIndex);
      if (!other.tile) throw new StageError(`'${spec.at}' 는 맵 위 배우가 아니라 칸 기준 at 을 쓸 수 없습니다.`, stepIndex);
      const gap = Math.max(1, Math.round(spec.gap ?? 1));
      const side = spec.side ?? "right";
      const d = side === "left" ? { x: -gap, y: 0 } : side === "right" ? { x: gap, y: 0 } : side === "top" ? { x: 0, y: -gap } : { x: 0, y: gap };
      return { x: other.tile.x + d.x, y: other.tile.y + d.y };
    }
    return { x: a.tile.x + Math.round(spec.dx ?? 0), y: a.tile.y + Math.round(spec.dy ?? 0) };
  };
  const tilePath = (from: { x: number; y: number }, to: { x: number; y: number }): { kind: "move"; dir: "left" | "right" | "up" | "down" }[] => {
    const moves: { kind: "move"; dir: "left" | "right" | "up" | "down" }[] = [];
    for (let x = from.x; x !== to.x; x += Math.sign(to.x - from.x)) moves.push({ kind: "move", dir: to.x > from.x ? "right" : "left" });
    for (let y = from.y; y !== to.y; y += Math.sign(to.y - from.y)) moves.push({ kind: "move", dir: to.y > from.y ? "down" : "up" });
    return moves;
  };

  const out: Record<string, unknown>[] = [];
  const contacts: { step: number; pair: string; overlap: number }[] = [];
  let clock = 0;

  // 시작 상태: 배경, at 이 있는 배우는 처음부터 보인다.
  if (input.backdrop) {
    const scale = round((W / input.backdrop.width) * 100);
    out.push({ kind: "fade", direction: "out", durationMs: 0 });
    out.push({ kind: "picture", action: "show", pictureId: "pic1", resourceId: input.backdrop.id, x: 0, y: 0, scale });
  }
  for (const a of states.values()) {
    if (a.spec.ghost && !a.spec.at) throw new StageError(`배우 '${a.spec.name}' 는 ghost 라서 at(화면 자리)이 필요합니다.`);
    if (!a.spec.at) continue;
    const p = place(a, a.spec.at, -1);
    a.x = p.x; a.y = p.y;
    out.push(...showBeats(a));
    a.shown = true;
  }
  if (input.backdrop) out.push({ kind: "fade", direction: "in", durationMs: 700, wait: true });

  // 단계를 «같은 때» 묶음으로 나눈다.
  const groups: { index: number; step: TimedStep }[][] = [];
  input.steps.forEach((step, index) => {
    if (step.withPrevious && groups.length > 0) groups.at(-1)!.push({ index, step });
    else groups.push([{ index, step }]);
  });

  const flush = (events: TimedEvent[], duration: number): void => {
    const sorted = [...events].sort((x, y) => x.t - y.t || x.order - y.order);
    let at = 0;
    for (const event of sorted) {
      if (event.t > at) { out.push({ kind: "wait", ms: round(event.t - at) }); at = event.t; }
      out.push(event.beat);
    }
    if (duration > at) out.push({ kind: "wait", ms: round(duration - at) });
    clock += duration;
  };

  const lastImpactDir = new Map<string, Side>();
  for (const group of groups) {
    const events: TimedEvent[] = [];
    const order = { n: 0 };
    let duration = 0;
    // 충격 순간(flash/shake 와 fling 이 한 묶음일 때) 60ms 짧은 히트스톱으로 접촉 프레임을 각인한 뒤
    // 인물 탄도 날아감과 탈것 통과를 동시에 시작한다.
    const impactDelay = group.some((g) => g.step.do === "fling")
      && group.some((g) => g.step.do === "flash" || g.step.do === "shake")
      ? IMPACT_HITSTOP_MS
      : 0;
    for (const { index, step } of group) {
      const end = (ms: number): void => { duration = Math.max(duration, ms); };
      switch (step.do) {
        case "say": {
          if (group.length > 1) throw new StageError("say 는 다른 단계와 동시에(withPrevious) 할 수 없습니다 — 대사는 플레이어가 읽을 때까지 멈춥니다.", index);
          out.push({ kind: "say", ...(step.speaker ? { speaker: step.speaker } : {}), text: step.text, context: step.context ?? "speech", ...(step.autoAdvance ? { autoAdvance: true } : {}), position: sayPosition(step.position) });
          break;
        }
        case "wait": end(Math.max(0, step.ms)); break;
        case "show": {
          const a = actorOf(step.actor, index);
          if (step.pose) { if (!a.spec.poses[step.pose]) throw new StageError(`배우 '${a.spec.name}' 에 포즈 '${step.pose}' 가 없습니다(있는 포즈: ${Object.keys(a.spec.poses).join(", ")}).`, index); a.pose = step.pose; }
          if (step.to) { const p = place(a, step.to, index); a.x = p.x; a.y = p.y; }
          for (const beat of showBeats(a)) events.push({ t: 0, order: order.n++, beat });
          a.shown = true;
          break;
        }
        case "hide": {
          const a = actorOf(step.actor, index);
          events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: a.pictureId } });
          a.shown = false;
          break;
        }
        case "pose": {
          const a = actorOf(step.actor, index);
          // 맵 위 배우는 스프라이트 자세(눕기·웅크리기·뜨기)를 그대로 쓴다 — 회전으로 눕는 척하지 않는다.
          if (a.spec.mapTarget !== undefined && !a.spec.poses[step.pose] && (SPRITE_POSES as readonly string[]).includes(step.pose)) {
            out.push({ kind: "look", target: a.spec.mapTarget, pose: step.pose as SpritePose });
            break;
          }
          if (!a.spec.poses[step.pose]) throw new StageError(`배우 '${a.spec.name}' 에 포즈 '${step.pose}' 가 없습니다(있는 포즈: ${Object.keys(a.spec.poses).join(", ")}).`, index);
          a.pose = step.pose;
          for (const beat of showBeats(a)) events.push({ t: 0, order: order.n++, beat });
          a.shown = true;
          break;
        }
        case "move": {
          const a = actorOf(step.actor, index);
          if (a.spec.mapTarget !== undefined) {
            if (group.length > 1) throw new StageError("맵 위 배우의 move 는 다른 단계와 동시에(withPrevious) 할 수 없습니다 — 걷기가 끝날 때까지 기다립니다.", index);
            const target = tileTarget(a, step.to, index);
            const moves = tilePath(a.tile!, target);
            if (moves.length > 0) out.push({ kind: "moveActor", target: a.spec.mapTarget, moves, wait: true });
            a.tile = target;
            end(moves.length * 260);
            break;
          }
          if (!a.shown) throw new StageError(`배우 '${a.spec.name}' 가 아직 화면에 없습니다 — 먼저 show/enter 하세요.`, index);
          const ms = Math.max(0, step.ms ?? 500);
          const fromX = a.x, fromY = a.y;
          const target = place(a, step.to, index);
          if (step.to.touch !== undefined) {
            const dx = target.x - fromX, dy = target.y - fromY;
            lastImpactDir.set(step.to.touch, Math.abs(dx) >= Math.abs(dy) ? (dx < 0 ? "left" : "right") : dy < 0 ? "top" : "bottom");
          }
          events.push(...moveEvents(a, target, ms, step.ease ?? "linear", step.anim, 0, order));
          end(ms);
          break;
        }
        case "enter": {
          const a = actorOf(step.actor, index);
          const start = place(a, { offscreen: step.from }, index);
          // 들어오는 쪽 가장자리 바깥에서 목표의 높이로 시작한다(세로 진입이 아니면 y 는 목표 y).
          const target = place(a, step.to, index);
          a.x = step.from === "left" || step.from === "right" ? start.x : target.x;
          a.y = step.from === "left" || step.from === "right" ? target.y : start.y;
          if (step.from === "top" || step.from === "bottom") a.x = target.x;
          if (step.to.touch !== undefined) {
            const dx = target.x - a.x, dy = target.y - a.y;
            lastImpactDir.set(step.to.touch, Math.abs(dx) >= Math.abs(dy) ? (dx < 0 ? "left" : "right") : dy < 0 ? "top" : "bottom");
          }
          for (const beat of showBeats(a)) events.push({ t: 0, order: order.n++, beat });
          a.shown = true;
          const ms = Math.max(0, step.ms ?? 600);
          events.push(...moveEvents(a, target, ms, step.ease ?? "linear", step.anim, 0, order));
          end(ms);
          break;
        }
        case "exit": {
          const a = actorOf(step.actor, index);
          const ms = Math.max(0, step.ms ?? 600);
          events.push(...moveEvents(a, place(a, { offscreen: step.to }, index), ms, step.ease ?? "linear", step.anim, impactDelay, order));
          events.push({ t: impactDelay + ms, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: a.pictureId } });
          a.shown = false;
          end(impactDelay + ms);
          break;
        }
        case "fling": {
          const a = actorOf(step.actor, index);
          const ms = Math.max(120, step.ms ?? 560);
          const dir = step.dir ?? lastImpactDir.get(a.spec.name) ?? (a.spec.facing === "left" ? "left" : "right");
          if (a.spec.ghost || a.spec.mapTarget !== undefined) {
            if (a.spec.mapTarget !== undefined) {
              events.push({ t: impactDelay, order: order.n++, beat: { kind: "look", target: a.spec.mapTarget, pose: dir === "left" ? "fallenLeft" : "fallen" } });
            }
            a.shown = false;
            end(impactDelay + ms);
            break;
          }
          const p = topLeft(a);
          const baseScale = a.spec.scale ?? 100;
          const spinTotal = step.spin ?? (dir === "left" ? -540 : dir === "right" ? 540 : 360);
          const targetX = dir === "left"
            ? Math.min(p.x - W * 0.48, -a.spec.width - 20)
            : dir === "right"
              ? Math.max(p.x + W * 0.48, W + 20)
              : p.x;
          const arcPeak = Math.max(36, Math.min(72, round(a.spec.height * 1.6)));
          // 직선 유령 페이드 대신 포물선 탄도 + 중심 회전 + 불투명 유지로 튕겨 나간다.
          for (let i = 1; i <= FLING_ARC_SEGMENTS; i += 1) {
            const u = i / FLING_ARC_SEGMENTS;
            const segT = impactDelay + ((i - 1) * ms) / FLING_ARC_SEGMENTS;
            const segMs = round(ms / FLING_ARC_SEGMENTS);
            const horiz = 1 - Math.pow(1 - u, 1.35);
            const x = round(p.x + (targetX - p.x) * horiz);
            let y: number;
            if (dir === "top") {
              y = round(p.y - (p.y + a.spec.height + 24) * horiz);
            } else if (dir === "bottom") {
              y = round(p.y + (H + a.spec.height + 20 - p.y) * u * u);
            } else {
              // u=0.38 에서 정점(arcPeak 위)을 찍고 중력으로 살짝 꺾이며 화면 밖으로 날아간다.
              const apex = 0.38;
              const lift = arcPeak * (1 - Math.pow((u - apex) / apex, 2) * 0.45);
              y = round(p.y - lift);
            }
            // 정점 부근에서만 10% 안팎 살짝 커져 도트가 뭉개지지 않는다(기존 200% 확대 제거).
            const popScale = round(baseScale * (1 + 0.1 * Math.sin(u * Math.PI)));
            const opacity = i === FLING_ARC_SEGMENTS ? 0 : 255;
            events.push({
              t: segT,
              order: order.n++,
              beat: {
                kind: "picture",
                action: "move",
                pictureId: a.pictureId,
                x,
                y,
                scale: popScale,
                rotation: round(spinTotal * u),
                opacity,
                durationMs: segMs,
              },
            });
          }
          events.push({ t: impactDelay + ms, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: a.pictureId } });
          a.shown = false;
          end(impactDelay + ms);
          break;
        }
        case "flash": events.push({ t: 0, order: order.n++, beat: { kind: "flash", color: step.color ?? "white", durationMs: step.ms ?? 280, wait: false } }); break;
        case "dewhite": {
          const ms = step.ms ?? 1200;
          const scale = Math.max(W, H) * 50;
          events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "move", pictureId: "pic90", x: 0, y: 0, scale, opacity: 0, durationMs: ms } });
          events.push({ t: ms, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: "pic90" } });
          whiteUp = false;
          end(ms);
          break;
        }
        case "turn": {
          const a = actorOf(step.actor, index);
          if (a.spec.mapTarget === undefined) throw new StageError(`turn 은 맵 위 배우(ghost 주인공·NPC 이벤트)에만 쓴다 — '${a.spec.name}' 는 그림 배우입니다(그림 배우는 pose 로 방향 그림을 바꾸세요).`, index);
          events.push({ t: 0, order: order.n++, beat: { kind: "moveActor", target: a.spec.mapTarget, moves: [{ kind: "turn", dir: step.dir }], wait: step.wait !== false } });
          break;
        }
        case "animate": {
          const a = actorOf(step.actor, index);
          if (a.spec.mapTarget === undefined) throw new StageError(`animate 는 맵 위 배우(ghost 주인공·NPC 이벤트)에만 쓴다 — '${a.spec.name}' 는 그림 배우입니다.`, index);
          events.push({ t: 0, order: order.n++, beat: { kind: "animation", target: a.spec.mapTarget, animationId: step.animationId, wait: false } });
          end(step.ms ?? 900);
          break;
        }
        case "clear": {
          for (const a of states.values()) { if (a.shown && !a.spec.ghost && a.spec.mapTarget === undefined) events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: a.pictureId } }); a.shown = false; }
          if (input.backdrop) events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: "pic1" } });
          events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: "pic90" } });
          whiteUp = false;
          break;
        }
        case "transfer": {
          // 화면의 그림(배경·배우)은 새 장소로 가져가지 않는다. 흰 막이 올라와 있으면 이세계에서 깨어나며 걷어 준다 —
          // 안 그러면 새 맵이 영원히 하얗게 가려진다(2026-10-02 조수 시험: whiteout 뒤 dewhite 없이 transfer).
          for (const a of states.values()) { if (a.shown && !a.spec.ghost && a.spec.mapTarget === undefined) events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: a.pictureId } }); a.shown = false; }
          if (input.backdrop) events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: "pic1" } });
          events.push({ t: 0, order: order.n++, beat: { kind: "transfer", mapId: step.mapId, x: step.x, y: step.y, ...(step.facing ? { facing: step.facing } : {}), fade: step.fade ?? "black" } });
          if (whiteUp) {
            const ms = 1200;
            events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "move", pictureId: "pic90", x: 0, y: 0, scale: Math.max(W, H) * 50, opacity: 0, durationMs: ms } });
            events.push({ t: ms, order: order.n++, beat: { kind: "picture", action: "erase", pictureId: "pic90" } });
            whiteUp = false;
            end(600 + ms);
          } else end(600);
          break;
        }
        case "fade": events.push({ t: 0, order: order.n++, beat: { kind: "fade", direction: step.direction, durationMs: step.ms ?? 600, wait: true } }); end(step.ms ?? 600); break;
        case "tint": events.push({ t: 0, order: order.n++, beat: { kind: "tint", color: step.tintColor, durationMs: step.ms ?? 800, wait: false } }); break;
        case "weather": events.push({ t: 0, order: order.n++, beat: { kind: "weather", weather: step.weather, intensity: step.intensity ?? 0.6, durationMs: step.ms ?? 800 } }); break;
        case "letterbox": events.push({ t: 0, order: order.n++, beat: { kind: "letterbox", show: step.show, durationMs: step.ms ?? 500, keep: false } }); break;
        case "camera": events.push({ t: 0, order: order.n++, beat: { kind: "camera", mode: step.mode, ...(step.x !== undefined ? { x: step.x } : {}), ...(step.y !== undefined ? { y: step.y } : {}), ...(step.zoom !== undefined ? { zoom: step.zoom } : {}), durationMs: step.ms ?? 800, wait: false } }); end(step.ms ?? 800); break;
        case "smash": {
          const ms = step.ms ?? 900;
          const w = Math.max(1, Math.trunc(step.w ?? 1)), h = Math.max(1, Math.trunc(step.h ?? 1));
          events.push({ t: 0, order: order.n++, beat: { kind: "shake", intensity: step.intensity ?? 7, durationMs: ms, wait: false } });
          events.push({ t: 0, order: order.n++, beat: { kind: "particles", preset: step.effect ?? "dust", x: step.tile.x + Math.floor(w / 2), y: step.tile.y + Math.floor(h / 2), durationMs: Math.max(800, ms) } });
          if (step.resourceId) events.push({ t: 0, order: order.n++, beat: { kind: "music", action: "se", resourceId: step.resourceId } });
          if (input.mapId) events.push({ t: 0, order: order.n++, beat: { kind: "changeTile", mapId: input.mapId, x: step.tile.x, y: step.tile.y, w, h, layer: step.layer ?? "upper", tile: step.tileId ?? 0 } });
          end(ms);
          break;
        }
        case "shake": events.push({ t: 0, order: order.n++, beat: { kind: "shake", intensity: step.intensity ?? 9, durationMs: step.ms ?? 480, ...(step.axis ? { axis: step.axis } : {}), wait: false } }); break;
        case "se": events.push({ t: 0, order: order.n++, beat: { kind: "music", action: "se", resourceId: step.resourceId } }); break;
        case "bgm": events.push({ t: 0, order: order.n++, beat: { kind: "music", action: "bgm", resourceId: step.resourceId } }); break;
        case "whiteout": {
          const ms = step.ms ?? 900;
          const scale = Math.max(W, H) * 50;
          events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "show", pictureId: "pic90", resourceId: input.whiteResourceId, x: 0, y: 0, scale, opacity: 0 } });
          events.push({ t: 0, order: order.n++, beat: { kind: "picture", action: "move", pictureId: "pic90", x: 0, y: 0, scale, opacity: 255, durationMs: ms } });
          whiteUp = true;
          end(ms);
          break;
        }
        case "expect": {
          const [na, nb] = step.touching;
          const a = actorOf(na, index), b = actorOf(nb, index);
          if (!a.shown || !b.shown) throw new StageError(`expect: '${na}' 와 '${nb}' 가 모두 화면에 있어야 합니다(지금 '${!a.shown ? na : nb}' 는 숨겨져 있음).`, index);
          const ba = box(a), bb = box(b);
          const w = Math.max(0, Math.min(ba.x1, bb.x1) - Math.max(ba.x0, bb.x0)), h = Math.max(0, Math.min(ba.y1, bb.y1) - Math.max(ba.y0, bb.y0));
          const ratio = Math.max(w * h / (a.spec.width * a.spec.height), w * h / (b.spec.width * b.spec.height));
          const min = step.min ?? 0.1;
          contacts.push({ step: index, pair: `${na}↔${nb}`, overlap: Math.round(ratio * 100) / 100 });
          if (ratio < min) {
            throw new StageError(`'${na}' 와 '${nb}' 가 이 시점에 닿지 않습니다(겹침 ${Math.round(ratio * 100)}% < ${Math.round(min * 100)}%). 닿게 하려면 앞 단계의 to 를 {touch:'${nb}', overlap:0.35} 로 쓰세요.`, index);
          }
          break;
        }
      }
    }
    flush(events, duration);
  }

  const layout: Record<string, { x: number; y: number; width: number; height: number }> = {};
  for (const [name, a] of states) layout[name] = { x: round(a.x), y: round(a.y), width: a.spec.width, height: a.spec.height };
  return { beats: out, contacts, durationMs: clock, layout };
}
