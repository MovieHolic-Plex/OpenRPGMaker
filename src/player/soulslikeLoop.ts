// 소울라이크(Soulslike) 런타임 루프: 화톳불(Bonfire) 체크포인트 · 혈흔(Bloodstain) 유실 골드/소울 회수 · 보스 안개문(Fog Gate) 판정.
// 세션별 WeakMap 으로 보관하여 기존 세이브 슬롯 직렬화 포맷과 100% 호환된다.

import { runtimeEventViewById, runtimeEventViewsForMap } from "@/project/runtimeEventState";
import type { PlaySession } from "@/project/session";
import { store } from "@/project/store";
import type { Command, Dir, GameMap, Project } from "@/project/types";
import type { PlaySceneContext } from "@/player/playSceneTypes";

export interface BonfireAnchor {
  readonly mapId: string;
  readonly x: number;
  readonly y: number;
  readonly facing: Dir;
  readonly label?: string;
}

export interface DroppedBloodstain {
  readonly mapId: string;
  readonly x: number;
  readonly y: number;
  readonly gold: number;
  readonly exp: number;
}

export interface SoulslikeSessionState {
  bonfire?: BonfireAnchor;
  bloodstain?: DroppedBloodstain;
  estusCharges?: number;
}

const SOULSLIKE_SESSION = new WeakMap<PlaySession, SoulslikeSessionState>();

export function getSoulslikeSessionState(session: PlaySession): SoulslikeSessionState {
  let state = SOULSLIKE_SESSION.get(session);
  if (!state) {
    state = {};
    SOULSLIKE_SESSION.set(session, state);
  }
  return state;
}

export function recordSoulslikeBonfire(
  session: PlaySession,
  anchor: BonfireAnchor,
  maxEstusCharges?: number,
): void {
  const state = getSoulslikeSessionState(session);
  state.bonfire = anchor;
  if (typeof maxEstusCharges === "number" && maxEstusCharges > 0) {
    state.estusCharges = maxEstusCharges;
  }
}

export function ensureInitialBonfireForScene(
  project: Project,
  map: GameMap,
  session: PlaySession,
  tileX: number,
  tileY: number,
  facing: Dir,
): BonfireAnchor {
  const state = getSoulslikeSessionState(session);
  if (state.bonfire) return state.bonfire;
  const arenaBonfire = map.actionArena?.bonfire;
  const anchor: BonfireAnchor = arenaBonfire
    ? { mapId: map.id, x: arenaBonfire.x, y: arenaBonfire.y, facing }
    : map.id === project.startMapId
      ? { mapId: project.startMapId, x: project.startPos.x, y: project.startPos.y, facing }
      : { mapId: map.id, x: tileX, y: tileY, facing };
  state.bonfire = anchor;
  return anchor;
}

/**
 * 사망 시 소지 골드(소울)를 현재 위치 혈흔으로 떨어뜨린다.
 * 이전 혈흔을 회수하기 전에 다시 죽으면 기존 혈흔은 영구 소멸한다(다크소울/엘든링 Corpse Run 규칙).
 */
export function dropBloodstainOnDeath(
  session: PlaySession,
  mapId: string,
  x: number,
  y: number,
): DroppedBloodstain | undefined {
  const state = getSoulslikeSessionState(session);
  const lostGold = Math.max(0, Math.floor(session.gold));
  session.gold = 0;
  // 아직 회수하지 못한 이전 혈흔은 덮어써져 소멸한다.
  if (lostGold <= 0) {
    // 골드가 0 이어도 상징적 소울 잔향(최소 표시용)을 남기거나 비운다.
    state.bloodstain = { mapId, x, y, gold: 0, exp: 0 };
    return state.bloodstain;
  }
  const stain: DroppedBloodstain = { mapId, x, y, gold: lostGold, exp: 0 };
  state.bloodstain = stain;
  return stain;
}

/** 주인공이 혈흔 칸(거리 <= 0.85)을 밟으면 유실 골드를 회수한다. */
export function tryReclaimBloodstain(
  session: PlaySession,
  mapId: string,
  tileX: number,
  tileY: number,
): DroppedBloodstain | null {
  const state = getSoulslikeSessionState(session);
  const stain = state.bloodstain;
  if (!stain || stain.mapId !== mapId) return null;
  if (Math.abs(stain.x - tileX) > 0 || Math.abs(stain.y - tileY) > 0) return null;
  session.gold += stain.gold;
  state.bloodstain = undefined;
  return stain;
}

function commandsContainTransfer(commands: readonly Command[] | undefined): boolean {
  if (!commands) return false;
  for (const cmd of commands) {
    if (cmd.kind === "transfer") return true;
    if (cmd.kind === "fork") {
      if (commandsContainTransfer(cmd.then) || commandsContainTransfer(cmd.else)) return true;
    }
  }
  return false;
}

/** 현재 맵에서 이동(transfer) 명령을 가진 출입구 이벤트 좌표 목록(보스 안개문 시각 표시용). */
export function collectArenaExitTiles(
  project: Project,
  map: GameMap,
  session: PlaySession,
  eventPositions: PlaySceneContext["eventPositions"],
): { readonly eventId: string; readonly x: number; readonly y: number }[] {
  const out: { eventId: string; x: number; y: number }[] = [];
  for (const view of runtimeEventViewsForMap(project, map, session, eventPositions)) {
    const cmds = view.page?.commands ?? view.event.commands;
    if (commandsContainTransfer(cmds)) {
      out.push({ eventId: view.event.id, x: view.x, y: view.y });
    }
  }
  return out;
}

/** 보스 안개문이 활성화된 동안 도주용 이동 이벤트를 가로막는다. */
export function isFogGateBlockingTransferEvent(scene: PlaySceneContext, eventId: string): boolean {
  const state = scene.actionCombatState;
  if (!state?.fogGateActive) return false;
  const project = store.getCurrent();
  const view = runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, eventId);
  if (!view) return false;
  const cmds = view.page?.commands ?? view.event.commands;
  if (!commandsContainTransfer(cmds)) return false;
  state.arenaBannerText = "안개문에 가로막혀 보스전 중에는 도망칠 수 없다!";
  state.arenaBannerMs = 2100;
  state.lastHudSignature = "";
  return true;
}
