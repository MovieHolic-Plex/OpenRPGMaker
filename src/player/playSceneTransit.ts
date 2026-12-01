// 맵 위를 다니는 탈것(승용차 흐름·버스·노면전차·전철·지하철) — 맵의 `transit` 설정을 순수 시뮬레이션
// (project/mapTransit.ts)으로 돌리고, 탈것마다 스프라이트·접지 그림자·야간 전조등/후미등을 60Hz/120Hz 보간으로 그린다.
//
// - 탈것은 주인공을 막고(playerCanStep), 주인공·걷는 인물이 길에 서 있으면 그 앞에서 기다린다(stepTransitSim 의 isBlocked).
// - 정류장에서 문을 연 탈것 옆에서 「조사」하면 정류장의 board 목적지로 이동한다(tryBoardTransit).
// - 상태는 세이브하지 않는다. 맵에 들어올 때마다 처음부터(미리 90초 돌린 상태로) 시작한다.
import type Phaser from "phaser";
import { characterDepth } from "@/player/characterDepth";
import { ensureSceneImageTexture } from "@/player/playSceneImageTexture";
import { seMixScale } from "@/player/audio";
import { withInlineAsset } from "@/assets/inlineAssetStore";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import type { LightTilePosition } from "@/project/lightingRules";
import type { LightSource } from "@/project/types";
import {
  createTransitSim, stepTransitSim, transitBoardingAt, transitCellBlocked, transitClearPeople,
  transitInterpolatedPos, transitPose, transitPoseAt,
  type TransitFrameName, type TransitSim, type TransitVehicleDef,
} from "@/project/mapTransit";
import { mapTileSize } from "@/project/tileGeometry";

/** 시트 그림의 한 칸 = 16px(jp_city · modern_city). 맵 칸 크기가 다르면 비율로 늘린다. */
const SPRITE_CELL = 16;
const STEP_SEC = 1 / 60;
/** 맵에 들어온 뒤 처음 이만큼의 프레임 동안 사람 위의 차를 치운다 — 화면이 밝아지는 동안(첫 프레임 간격이 길어도 횟수로 센다). */
const TRANSIT_SETTLE_FRAMES = 30;

interface TransitVisuals {
  sprite: Phaser.GameObjects.Image;
  shadow: Phaser.GameObjects.Ellipse;
  wasYielding?: boolean;
  wasOpen?: boolean;
}

type TransitScene = PlaySceneContext & {
  transitSim?: TransitSim;
  transitMapId?: string;
  transitVisuals?: Map<number, TransitVisuals>;
  transitAccumulatorSec?: number;
  /** 맵에 들어온 뒤 사람 위에 놓인 차를 치우는 남은 프레임(transitClearPeople). */
  transitSettleFrames?: number;
  transitLastHornSec?: number;
  transitShutdownHooked?: boolean;
};

let transitAudioCtx: AudioContext | null = null;
function getTransitAudioCtx(): AudioContext | null {
  if (typeof window === "undefined") return null;
  const Ctor = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!Ctor) return null;
  if (!transitAudioCtx) {
    try { transitAudioCtx = new Ctor(); } catch { return null; }
  }
  if (transitAudioCtx.state !== "running") return null;
  return transitAudioCtx;
}

/** 플레이어 앞에서 급정거할 때 짧고 부드러운 경적("빵") — Web Audio 가 열려 있을 때만 조용히 울린다. */
function playSoftHorn(): void {
  const scale = seMixScale();
  if (!(scale > 0)) return;
  const ctx = getTransitAudioCtx();
  if (!ctx) return;
  try {
    const now = ctx.currentTime;
    const master = ctx.createGain();
    master.gain.setValueAtTime(0.0001, now);
    master.gain.linearRampToValueAtTime(0.042 * Math.min(1.2, scale), now + 0.015);
    master.gain.exponentialRampToValueAtTime(0.0001, now + 0.14);
    master.connect(ctx.destination);
    for (const freq of [415, 523]) {
      const osc = ctx.createOscillator();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(freq, now);
      osc.connect(master);
      osc.start(now);
      osc.stop(now + 0.15);
    }
  } catch {
    // 오디오 정책/헤드리스 환경에서는 조용히 무시
  }
}

/** 버스 정차 문 개폐 에어브레이크/치익 효과음. */
function playBusDoorHiss(): void {
  const scale = seMixScale();
  if (!(scale > 0)) return;
  const ctx = getTransitAudioCtx();
  if (!ctx) return;
  try {
    const len = Math.floor(ctx.sampleRate * 0.16);
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i += 1) data[i] = (Math.random() * 2 - 1) * (1 - i / len);
    const src = ctx.createBufferSource();
    src.buffer = buf;
    const filter = ctx.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = 2600;
    filter.Q.value = 1.6;
    const gain = ctx.createGain();
    const now = ctx.currentTime;
    gain.gain.setValueAtTime(0.025 * Math.min(1.2, scale), now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.16);
    src.connect(filter).connect(gain).connect(ctx.destination);
    src.start(now);
  } catch {
    // 헤드리스/잠금 환경 무시
  }
}

function destroyVisual(vis: TransitVisuals): void {
  vis.sprite.destroy();
  vis.shadow.destroy();
}

function ensureFrames(phaser: Phaser.Scene, def: TransitVehicleDef): boolean {
  const key = `transit-vehicle:${def.id}`;
  if (!phaser.textures.exists(key)) {
    // 문서 기준 상대 경로로 읽는다. 차량 정의는 `/assets/...` 로 적혀 있는데, 출하 판본은
    // `<게임>/<판>/index.html` 아래에 있어 루트 절대 경로는 게임 폴더 밖을 가리켜 404 가 난다
    // (사용자 2026-10-31 「첫사랑에서 차가 여전히 안 뜬다」 — #3978 은 그림을 실었지만 주소가 틀렸다).
    void ensureSceneImageTexture(phaser, key, withInlineAsset(def.image));
    return false;
  }
  const tex = phaser.textures.get(key);
  for (const [name, r] of Object.entries(def.frames)) {
    if (r && !tex.has(name)) tex.add(name, 0, r.x, r.y, r.w, r.h);
  }
  return true;
}

/** 맵을 불러올 때 — 이전 맵의 탈것을 치우고 새 맵 설정으로 다시 만든다. */
export function syncTransitForMap(scene: PlaySceneContext): void {
  const s = scene as TransitScene;
  for (const vis of s.transitVisuals?.values() ?? []) destroyVisual(vis);
  s.transitVisuals = new Map();
  s.transitAccumulatorSec = 0;
  s.transitLastHornSec = -99;
  s.transitMapId = scene.map?.id;
  s.transitSettleFrames = TRANSIT_SETTLE_FRAMES;
  s.transitSim = scene.map?.transit?.routes?.length
    ? createTransitSim(scene.map.transit, { width: scene.map.width, height: scene.map.height })
    : undefined;
  if (s.transitSim) for (const v of s.transitSim.vehicles) ensureFrames(scene as unknown as Phaser.Scene, v.def);
  if (!s.transitShutdownHooked) {
    s.transitShutdownHooked = true;
    scene.events?.once?.("shutdown", () => {
      s.transitVisuals?.forEach(destroyVisual);
      s.transitVisuals = undefined;
      s.transitSim = undefined;
      s.transitShutdownHooked = false;
    });
  }
}

const STEP_DELTA: Record<string, { x: number; y: number }> = { up: { x: 0, y: -1 }, down: { x: 0, y: 1 }, left: { x: -1, y: 0 }, right: { x: 1, y: 0 } };

/**
 * 차가 양보할 칸 — 주인공과 걸어 다니는 인물(자율 이동 NPC)이 서 있거나, 걸음 도중이거나, 곧 디딜 칸.
 * 걸음은 시작할 때 자리를 도착 칸으로 옮기므로 떠나는 칸(from)도 넣고, 걷는 중이면 같은 방향의 다음 칸도 넣는다
 * — 차선 옆 보도에서 차도로 걸어 들어오는 사람 앞에서 차가 먼저 선다(첫사랑 r4: 횡단보도 행인을 차가 뚫고 지나감).
 * 서 있는 인물은 제 칸만 센다(차도 옆에 서서 보는 사람이 차를 영영 묶지 않게). 투명한(opacity 0) 인물은 세지 않는다.
 */
function playerBlocksCell(scene: PlaySceneContext): (x: number, y: number) => boolean {
  const cells = new Set<number>();
  const add = (x: number, y: number): void => { cells.add(y * 4096 + x); };
  add(scene.tileX, scene.tileY);
  if (scene.moving) {
    if (scene.movingFrom) add(scene.movingFrom.x, scene.movingFrom.y);
    if (scene.movingTo) add(scene.movingTo.x, scene.movingTo.y);
  }
  const positions = scene.eventPositions ?? {};
  for (const [id, mover] of scene.autonomousNPCs?.entries?.() ?? []) {
    const pos = positions[id];
    if (!pos || scene.eventSprites?.get(id)?.visible === false || mover.opacity === 0) continue;
    add(pos.x, pos.y);
    const move = mover.activeMove;
    if (move) {
      add(move.fromX, move.fromY);
      add(move.toX, move.toY);
      const d = STEP_DELTA[move.dir];
      if (d && !move.hop) add(move.toX + d.x, move.toY + d.y);
    }
  }
  return (x, y) => cells.has(y * 4096 + x);
}

export interface TransitLightEntry {
  readonly source: LightSource;
  readonly anchor: LightTilePosition;
}

/**
 * 야간/황혼 조명 마스크(playSceneLighting.ts)에 합류할 주행 차량 동적 광원 목록.
 * - `normalizeLightAnchor` 의 정수 절삭(`Math.trunc`)을 거치지 않도록 서브타일 부동소수 `anchor` 를 함께 반환해
 *   60fps 주행 중 빛이 타일 경계로 툭툭 끊기거나 왼쪽으로 치우치지 않게 한다.
 * - 날카로운 직선 경계의 삼각/부채꼴 폴리곤 대신, 헤드램프 렌즈 → 근·중·원거리 도로 풀로 단계적으로 퍼지는
 *   다단 방사형 그라디언트로 자연스러운 전조등 빔과 좌·우 트윈 후미등을 표현한다.
 */
export function transitLightSources(
  scene: PlaySceneContext,
  isOpaqueTile?: (tx: number, ty: number) => boolean
): readonly TransitLightEntry[] {
  const s = scene as TransitScene;
  const sim = s.transitSim;
  if (!sim || sim.vehicles.length === 0) return [];
  const alpha = Math.min(1, Math.max(0, (s.transitAccumulatorSec ?? 0) / STEP_SEC));
  const out: TransitLightEntry[] = [];

  const push = (id: string, wx: number, wy: number, radius: number, intensity: number, color: string): void => {
    out.push({
      source: { id, at: { x: Math.floor(wx), y: Math.floor(wy) }, radius, intensity, color },
      anchor: { x: wx - 0.5, y: wy - 0.5 },
    });
  };

  const rayBlocked = (ox: number, oy: number, dx: number, dy: number, dist: number): boolean => {
    if (!isOpaqueTile) return false;
    const steps = Math.max(1, Math.ceil(dist * 2));
    for (let i = 1; i <= steps; i += 1) {
      const t = (dist * i) / steps;
      if (isOpaqueTile(Math.floor(ox + dx * t), Math.floor(oy + dy * t))) return true;
    }
    return false;
  };

  for (const v of sim.vehicles) {
    const route = sim.routes[v.routeIndex]!;
    const interpPos = transitInterpolatedPos(route, v.prevPos ?? v.pos, v.pos, alpha);
    const pose = transitPoseAt(sim, v, interpPos);
    const r = pose.rect;
    const braking = v.braking === true;
    const isMoto = v.def.kind === "moto";

    if (pose.dir === "right" || pose.dir === "left") {
      const dirX = pose.dir === "right" ? 1 : -1;
      const noseX = pose.dir === "right" ? r.x + r.w - 0.14 : r.x + 0.14;
      const rearX = pose.dir === "right" ? r.x + 0.14 : r.x + r.w - 0.14;
      const cy = r.y + r.h * 0.62;
      // 헤드램프 렌즈 광점 + 전방 아스팔트로 점차 넓어지며 사위는 다단 방사형 빔
      push(`__tr_hl0_${v.key}`, noseX, cy, isMoto ? 0.62 : 0.78, isMoto ? 0.54 : 0.62, "#fff8df");
      const stages: readonly (readonly [number, number, number, number, string])[] = isMoto
        ? [[0.90, 0.04, 1.00, 0.42, "#fff0c4"], [1.95, 0.08, 1.35, 0.22, "#ffe09a"]]
        : [
            [0.95, 0.05, 1.32, 0.50, "#fff0c4"],
            [2.15, 0.10, 1.75, 0.34, "#ffe29e"],
            [3.45, 0.14, 2.10, 0.18, "#ffd27a"],
          ];
      for (let i = 0; i < stages.length; i += 1) {
        const [dist, dropY, rad, inten, col] = stages[i]!;
        if (rayBlocked(noseX, cy, dirX, 0, dist)) break;
        push(`__tr_hl${i + 1}_${v.key}`, noseX + dirX * dist, cy + dropY, rad, inten, col);
      }
      // 후미등·브레이크등 글로우
      push(`__tr_tl_${v.key}`, rearX, cy, braking ? 1.45 : 0.85, braking ? 0.72 : 0.30, "#ff3528");
    } else {
      const dirY = pose.dir === "down" ? 1 : -1;
      const cx = r.x + r.w * 0.5;
      const noseY = pose.dir === "down" ? r.y + r.h - 0.24 : r.y + 0.32;
      const rearY = pose.dir === "down" ? r.y + 0.44 : r.y + r.h - 0.26;
      const halfSpan = isMoto ? 0 : Math.min(0.50, r.w * 0.28);
      if (isMoto) {
        push(`__tr_hl0_${v.key}`, cx, noseY, 0.60, 0.54, "#fff8df");
        if (!rayBlocked(cx, noseY, 0, dirY, 0.85)) push(`__tr_hl1_${v.key}`, cx, noseY + dirY * 0.85, 0.98, 0.42, "#fff0c4");
        if (!rayBlocked(cx, noseY, 0, dirY, 1.90)) push(`__tr_hl2_${v.key}`, cx, noseY + dirY * 1.90, 1.30, 0.22, "#ffe09a");
        push(`__tr_tl_${v.key}`, cx, rearY, braking ? 1.15 : 0.70, braking ? 0.68 : 0.28, "#ff3528");
      } else {
        // 좌·우 트윈 헤드램프 렌즈 광점 → 근거리 트윈 겹침 → 중·원거리 통합 부드러운 로드 빔
        push(`__tr_hl0L_${v.key}`, cx - halfSpan, noseY, 0.70, 0.56, "#fff8df");
        push(`__tr_hl0R_${v.key}`, cx + halfSpan, noseY, 0.70, 0.56, "#fff8df");
        if (!rayBlocked(cx, noseY, 0, dirY, 0.85)) {
          push(`__tr_hl1L_${v.key}`, cx - halfSpan * 0.65, noseY + dirY * 0.85, 1.08, 0.42, "#fff0c4");
          push(`__tr_hl1R_${v.key}`, cx + halfSpan * 0.65, noseY + dirY * 0.85, 1.08, 0.42, "#fff0c4");
        }
        if (!rayBlocked(cx, noseY, 0, dirY, 2.00)) {
          push(`__tr_hl2_${v.key}`, cx, noseY + dirY * 2.00, 1.65, 0.34, "#ffe29e");
        }
        if (!rayBlocked(cx, noseY, 0, dirY, 3.25)) {
          push(`__tr_hl3_${v.key}`, cx, noseY + dirY * 3.25, 2.05, 0.18, "#ffd27a");
        }
        // 좌·우 트윈 후미등·브레이크등
        const tlRad = braking ? 1.15 : 0.70;
        const tlInt = braking ? 0.62 : 0.24;
        push(`__tr_tlL_${v.key}`, cx - halfSpan * 0.9, rearY, tlRad, tlInt, "#ff3528");
        push(`__tr_tlR_${v.key}`, cx + halfSpan * 0.9, rearY, tlRad, tlInt, "#ff3528");
      }
    }

    // 경광등 차량(경찰차·구급차·소방차)은 지붕 적·청 점멸 빛 추가
    if (v.def.beacon) {
      const beaconRed = (Math.floor(sim.clockSec / 0.25) & 1) === 0;
      push(`__tr_bcn_${v.key}`, r.x + r.w * 0.5, r.y + r.h * 0.42, 1.8, 0.44, beaconRed ? "#ff2e3b" : "#2e7bff");
    }
  }
  return out;
}

export function updateTransit(scene: PlaySceneContext, deltaMs: number): void {
  const s = scene as TransitScene;
  if (s.transitMapId !== scene.map?.id) syncTransitForMap(scene);
  const sim = s.transitSim;
  if (!sim) return;
  s.transitAccumulatorSec = Math.min(0.5, (s.transitAccumulatorSec ?? 0) + Math.max(0, deltaMs) / 1000);
  const blocked = playerBlocksCell(scene);
  // 들어온 직후 잠깐: 미리 돌리기로 사람 위에 놓인 차를 치운다(행인·이벤트는 맵을 지은 뒤 첫 몇 걸음 안에 자리를 잡는다).
  if ((s.transitSettleFrames ?? 0) > 0) {
    transitClearPeople(sim, blocked);
    s.transitSettleFrames = (s.transitSettleFrames ?? 0) - 1;
  }
  const switches = scene.session?.switches;
  const switchOn = (id: string): boolean => switches?.[id] === true;
  while (s.transitAccumulatorSec >= STEP_SEC) {
    stepTransitSim(sim, STEP_SEC, blocked, switchOn);
    s.transitAccumulatorSec -= STEP_SEC;
  }
  syncTransitSprites(scene);
}

export function syncTransitSprites(scene: PlaySceneContext): void {
  const s = scene as TransitScene;
  const sim = s.transitSim;
  if (!sim) return;
  const phaser = scene as unknown as Phaser.Scene;
  const tile = mapTileSize(scene.map);
  const scale = tile / SPRITE_CELL;
  const visuals = s.transitVisuals ??= new Map();
  const alive = new Set<number>();
  // 60Hz/120Hz 서브프레임 보간 비율(0..1) — 틱 사이를 부드럽게 이어 뚝뚝 끊김을 없앤다.
  const alpha = Math.min(1, Math.max(0, (s.transitAccumulatorSec ?? 0) / STEP_SEC));

  for (const v of sim.vehicles) {
    alive.add(v.key);
    if (!ensureFrames(phaser, v.def)) continue;
    const route = sim.routes[v.routeIndex]!;
    const interpPos = transitInterpolatedPos(route, v.prevPos ?? v.pos, v.pos, alpha);
    const pose = transitPoseAt(sim, v, interpPos);
    // 시뮬레이션이 판정한 실제 정차/제동 상태 — 60Hz 홀수 프레임마다 브레이크등이 깜빡이던 버그를 근본 제거.
    const moving = !(v.stopped === true);
    const braking = v.braking === true;
    // 경광등 차는 바퀴 위상의 홀짝(_1/_3 = 켜짐)을 0.25초 시계로 정한다 — 서 있어도(브레이크 칸 대신) 적·청이 번갈아 깜빡인다.
    const beaconLit = Math.floor(sim.clockSec / 0.25) & 1;
    const phase = v.def.beacon ? ((moving ? Math.floor(interpPos * 4) & 2 : 0) | beaconLit) : Math.floor(interpPos * 4) & 3;
    let frameName: TransitFrameName = pose.dir;
    // 방향지시등: 0.4초 켜짐 / 0.4초 꺼짐(시트에 _sigL/_sigR 칸이 있는 차만).
    const blinkOn = pose.blinker && Math.floor(sim.clockSec / 0.4) % 2 === 0;
    const sigFrame = pose.blinker ? (`${pose.dir}_sig${pose.blinker === "left" ? "L" : "R"}` as TransitFrameName) : null;
    if (pose.open && (pose.dir === "right" || pose.dir === "left") && v.def.frames[`${pose.dir}_open`]) {
      frameName = `${pose.dir}_open`;
    } else if (blinkOn && sigFrame && v.def.frames[sigFrame]) {
      frameName = sigFrame;
    } else if (braking && !v.def.beacon && v.def.frames[`${pose.dir}_brake` as TransitFrameName]) {
      frameName = `${pose.dir}_brake`;
    } else if ((moving || v.def.beacon) && v.def.frames[`${pose.dir}_${phase}` as TransitFrameName]) {
      frameName = `${pose.dir}_${phase}` as TransitFrameName;
    }
    const frameRect = v.def.frames[frameName];
    if (!frameRect) continue;
    const key = `transit-vehicle:${v.def.id}`;
    let vis = visuals.get(v.key);
    if (!vis) {
      const shadow = phaser.add.ellipse(0, 0, 16, 8, 0x070c18, 0.34).setOrigin(0.5, 0.5);
      const sprite = phaser.add.image(0, 0, key, frameName).setOrigin(0.5, 1);
      vis = { sprite, shadow };
      visuals.set(v.key, vis);
    } else if (vis.sprite.frame.name !== frameName) {
      vis.sprite.setFrame(frameName);
    }
    // 그림 아래 가장자리 가운데 = 발자국 아래 가장자리 가운데. pixelArt 모드에서 저해상도 회전 계단 깨짐을 막기 위해 각도는 0으로 유지한다.
    const cx = (pose.rect.x + pose.rect.w / 2) * tile;
    const baseY = (pose.rect.y + pose.rect.h) * tile;
    // 과속방지턱 통과 시에만 차체가 부드럽게 1~2px 튀어 오르고 그림자는 도로에 붙어 있는다.
    const bumpLift = (v.bumpSec ?? 0) > 0 ? Math.sin((v.bumpSec! / 0.28) * Math.PI) * 1.8 * scale : 0;
    const depth = characterDepth("same", Math.round(baseY));
    vis.sprite.setPosition(cx, baseY - bumpLift).setScale(scale).setAngle(0).setDepth(depth);
    // 접지 그림자: 차량 발자국 아래쪽에 차체 폭에 맞춰 깐다.
    const shW = Math.max(tile * 1.4, pose.rect.w * tile * 0.88);
    const shH = Math.max(tile * 0.45, (pose.dir === "left" || pose.dir === "right" ? tile * 0.58 : pose.rect.h * tile * 0.26));
    vis.shadow.setPosition(cx, baseY - shH * 0.3).setSize(shW, shH).setAngle(0).setDepth(depth - 1);

    // 효과음: 플레이어 바로 앞 급정거 시 짧은 경적(7초 쿨다운), 근처 버스 문 열릴 때 에어브레이크음.
    const distToPlayer = Math.hypot((pose.rect.x + pose.rect.w / 2) - scene.tileX, (pose.rect.y + pose.rect.h / 2) - scene.tileY);
    if (v.yieldedToPlayer && !vis.wasYielding && distToPlayer <= 4.5 && sim.clockSec - (s.transitLastHornSec ?? -99) >= 7) {
      s.transitLastHornSec = sim.clockSec;
      playSoftHorn();
    }
    if (pose.open && !vis.wasOpen && v.def.kind === "bus" && distToPlayer <= 9) {
      playBusDoorHiss();
    }
    vis.wasYielding = v.yieldedToPlayer === true;
    vis.wasOpen = pose.open;
  }
  for (const [key, vis] of visuals) if (!alive.has(key)) { destroyVisual(vis); visuals.delete(key); }
}

/** (x, y) 칸이 탈것 몸에 덮였는가 — playerCanStep 이 부른다. */
export function transitBlocksCell(scene: Pick<PlaySceneContext, "map">, x: number, y: number): boolean {
  return transitCellBlocked((scene as TransitScene).transitSim, x, y);
}

/** 정류장에 문 열고 선 탈것 앞에서 조사 → 정류장의 board 목적지로 이동. 처리했으면 true. */
export function tryBoardTransit(scene: Pick<PlaySceneContext, "map" | "running"> & { transferTo?: PlaySceneContext["transferTo"] }, tx: number, ty: number): boolean {
  const target = transitBoardingAt((scene as TransitScene).transitSim, tx, ty);
  if (!target || scene.running || !scene.transferTo) return false;
  void scene.transferTo({ mapId: target.mapId, x: target.x, y: target.y, fade: "black", direction: target.dir ?? "retain" });
  return true;
}

/** QA·시험용 현재 상태(탈것 key·id·머리 칸·방향·정차·막힌 초, 그려진 스프라이트 프레임). */
export function transitDebugState(scene: PlaySceneContext): {
  routes: string[];
  vehicles: { key: number; id: string; route: string; rect: { x: number; y: number; w: number; h: number }; dir: string; blinker: string | null; open: boolean; braking: boolean; vel: number; blockedSec: number; stopAt: number | null; sprite: { frame: string; x: number; y: number; angle: number; visible: boolean } | null }[];
} | null {
  const s = scene as TransitScene;
  const sim = s.transitSim;
  if (!sim) return null;
  return {
    routes: sim.routes.map((r) => r.id),
    vehicles: sim.vehicles.map((v) => {
      const p = transitPose(sim, v);
      const sp = s.transitVisuals?.get(v.key)?.sprite;
      return {
        key: v.key, id: v.def.id, route: sim.routes[v.routeIndex]!.id, rect: p.rect, dir: p.dir, blinker: p.blinker ?? null, open: p.open,
        braking: v.braking === true, vel: +(v.vel ?? 0).toFixed(2), blockedSec: +v.blockedSec.toFixed(2), stopAt: v.stopAt,
        sprite: sp ? { frame: String(sp.frame.name), x: Math.round(sp.x), y: Math.round(sp.y), angle: +sp.angle.toFixed(1), visible: sp.visible } : null,
      };
    }),
  };
}
