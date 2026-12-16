import {
  getAudioEngine,
  playAudioCommand,
  playMusicEffect,
  playSoundEffect,
  resolveAudioSource,
  stopAudioChannel,
} from "@/player/audio";
import { stopLowHpAlarm } from "@/player/audio/lowHpAlarm";
import { ASTRA_OST_LOOP_POINTS } from "@/assets/astraOstAssets";
import type { AudioTrackState, PlaySession } from "@/project/session";
import type { Project, SystemRecords } from "@/project/types";
import { systemAudioOverride } from "@/player/systemAudioSlots";
import { resolveBattleBgmResourceId } from "@/project/mapMusic";

const FIELD_BGM_RESUME_FADE_MS = 550;
const VICTORY_LOOP_FADE_MS = 40;
const PINCH_BGM_FADE_MS = 220;

export type BattleResultCueKind = "victory" | "defeat" | "escape";

export interface BattleAudioSession {
  readonly fieldBgmResourceId?: string;
  readonly fieldBgm?: AudioTrackState;
  readonly fieldBgmPositionSec?: number;
}

/** 필드 BGM 과 재생 위치를 기억하고 전투곡으로 갈아탄다. 같은 곡이면 건드리지 않는다. */
export function enterBattleAudio(project: Project, session: PlaySession): BattleAudioSession {
  const fieldBgm = session.audio.bgm ? { ...session.audio.bgm } : undefined;
  const fieldBgmResourceId = fieldBgm?.resourceId;
  const rawPos = typeof getAudioEngine === "function" ? getAudioEngine().getChannelPosition("bgm") : 0;
  const fieldBgmPositionSec = Number.isFinite(rawPos) && rawPos > 0 ? rawPos : undefined;
  const override = session.systemAudioOverrides?.bgm?.battle;
  // Two authoring surfaces choose the battle track: the override record (carries volume)
  // and the M2 system-audio slot. The record wins when present.
  const slotResourceId = systemAudioOverride(session.m2Runtime, "battle");
  const battleBgmResourceId = resolveBattleBgmResourceId(project, session.currentMapId, override?.resourceId, slotResourceId);
  if (override && !battleBgmResourceId) {
    stopAudioChannel("bgm", 0);
    session.audio.bgm = undefined;
  } else if (battleBgmResourceId && (override || battleBgmResourceId !== fieldBgmResourceId)) {
    const track = { resourceId: battleBgmResourceId, loop: true, ...(override ? { volume: override.volume } : {}) };
    playAudioCommand(track, project);
    session.audio.bgm = track;
  }
  return {
    fieldBgmResourceId,
    fieldBgm,
    ...(fieldBgmPositionSec === undefined ? {} : { fieldBgmPositionSec }),
  };
}

/**
 * 보스전 마지막 에이스 몬스터 등에서 긴박한 핀치 BGM(예: ah_bgm_boss_pinch)으로 즉시 전환한다.
 * URL 을 못 풀면 false 를 반환해 기존 전투곡을 유지한다.
 */
export function switchToPinchBattleBgm(
  resourceId: string | undefined,
  project: Pick<Project, "assets">,
  session?: Pick<PlaySession, "audio">,
): boolean {
  const id = resourceId?.trim();
  if (!id) return false;
  if (typeof resolveAudioSource === "function" && resolveAudioSource(id, project) === null) {
    return false;
  }
  const track: AudioTrackState = { resourceId: id, loop: true };
  playAudioCommand({ ...track, channel: "bgm" }, project, { fadeInMs: PINCH_BGM_FADE_MS });
  if (session) session.audio.bgm = track;
  return true;
}

/**
 * 승패·도주가 확정되는 순간 전투 BGM 과 저체력 경보를 끊는다.
 * 결과 화면에서 필드곡을 되돌리기 전에 팡파레가 묻히지 않게 하기 위함이다.
 */
export function beginBattleResultAudio(): void {
  stopLowHpAlarm();
  stopAudioChannel("bgm", 80);
}

export function authoredBattleResultResourceId(
  system: Pick<SystemRecords, "battleVictoryMeResourceId" | "battleDefeatSeResourceId" | "battleEscapeSeResourceId">,
  kind: BattleResultCueKind,
): string | undefined {
  if (kind === "victory") return system.battleVictoryMeResourceId;
  if (kind === "defeat") return system.battleDefeatSeResourceId;
  return system.battleEscapeSeResourceId;
}

/** 자료집에서 고른 승패 큐를 재생한다. 없거나 URL 을 못 풀면 false → 호출부가 폴백. */
export function playAuthoredBattleResultCue(project: Project, kind: BattleResultCueKind, session?: Pick<PlaySession, "m2Runtime">): boolean {
  const resourceId = (kind === "victory" ? undefined : systemAudioOverride(session?.m2Runtime, kind))
    ?? authoredBattleResultResourceId(project.system, kind);
  if (kind === "victory") {
    // 인트로+루프 포인트가 있는 승리곡(ah_me_victory_wild / ah_me_victory_boss 등)은 BGM 채널로
    // 끊김 없이 루프시켜 경험치·레벨업 결과 화면이 무음이 되지 않게 한다.
    if (resourceId && ASTRA_OST_LOOP_POINTS[resourceId]) {
      if (typeof resolveAudioSource === "function" && resolveAudioSource(resourceId, project) === null) {
        return false;
      }
      playAudioCommand({ resourceId, loop: true, channel: "bgm" }, project, { fadeInMs: VICTORY_LOOP_FADE_MS });
      return true;
    }
    return playMusicEffect(resourceId, project);
  }
  return playSoundEffect(resourceId, project);
}

/**
 * 전투 씬을 닫을 때 필드 BGM 을 전투 직전 위치에서 부드럽게 되돌린다.
 * 필드곡이 없으면 전투곡만 멈추고 세션 슬롯을 비운다 — 예전에는 `session.audio.bgm`
 * 만 지우고 엔진은 그대로 돌려서, 필드 무음 맵에서 전투곡이 맵까지 따라왔다.
 */
export function exitBattleAudio(project: Project, session: PlaySession, saved: BattleAudioSession): void {
  stopLowHpAlarm();
  stopAudioChannel("bgm");
  if (saved.fieldBgmResourceId) {
    const track = saved.fieldBgm ?? { resourceId: saved.fieldBgmResourceId, loop: true };
    // Name the channel on the playback request only; the session record stays channel-free.
    if (saved.fieldBgmPositionSec !== undefined && saved.fieldBgmPositionSec > 0) {
      playAudioCommand({ ...track, channel: "bgm" }, project, {
        startAtSec: saved.fieldBgmPositionSec,
        fadeInMs: FIELD_BGM_RESUME_FADE_MS,
      });
    } else {
      playAudioCommand({ ...track, channel: "bgm" }, project);
    }
    session.audio.bgm = { ...track };
    return;
  }
  session.audio.bgm = undefined;
}
