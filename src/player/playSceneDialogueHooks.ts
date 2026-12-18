// player/playSceneDialogueHooks.ts — 대사 창이 맵 장면에 닿는 통로.
//
// 대사 UI(player/dialogue.ts)는 DOM 만 안다. 말풍선을 붙일 머리 위 한 점, [소리:…] 효과음,
// [화면흔들] 카메라 흔들기, 표정 이모트는 장면이 가진 것이라 여기서 콜백으로 건네준다.
//
// 「누가 말하나」 고르는 규칙은 대사 자동 돌아보기(playSceneDialogueFacing.ts)와 같은 정본
// (project/staging/dialogueActors.ts resolveSpeakerActor)을 따른다:
//   1. 명시된 speakerActor (@player / 이벤트 id)
//   2. 화자 이름이 비었으면 지금 말을 건 보이는 이벤트(투명 조사물·내레이션은 제외 → 상자 폴백)
//   3. 시스템·안내·내레이션·??? 같은 비인물 목소리는 제외(상자 폴백)
//   4. 주인공 이름 또는 맵 위 보이는 인물 중 이름 점수 최고치 — 동점(같은 이름 NPC 여럿)이면
//      지금 말을 건 이벤트(currentEventId) 우선, 그다음 플레이어에서 가장 가까운 인물
//   5. 이름이 어디에도 안 맞으면 지금 말을 건 보이는 이벤트(무명 NPC 이름표)
// 화면 좌표는 손 슬롯 칩(PlayScene.syncHandSlotChip)과 같은 식 — ((월드 − 카메라 원점) × 배율) ÷ 픽셀 밀도.

import { cameraViewOrigin } from "@/player/cameraScreen";
import { playerNames } from "@/player/playSceneDialogueFacing";
import { spriteReliefLiftPx } from "@/player/playSceneRelief";
import { runtimePixelDensity } from "@/player/runtimeViewScale";
import type Phaser from "phaser";
import { TILE_SIZE } from "@/assets/bundled";
import { playSoundEffect } from "@/player/audio";
import { showSceneEmote } from "@/player/playSceneEmotes";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { getCharacterProfile } from "@/project/characterProfiles";
import type { EmoteKind } from "@/project/emotes";
import { PLAYER_ACTOR, resolveSpeakerActor, type StageActorCandidate } from "@/project/staging/dialogueActors";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";

const HEAD_GAP_PX = 2;

export type DialogueBalloonAnchor = {
  readonly x: number;
  readonly y: number;
  readonly footY?: number;
};

export type DialogueSceneHooks = {
  readonly anchor: () => DialogueBalloonAnchor | undefined;
  readonly speakerKey: string;
  readonly onSound: (soundId: string) => void;
  readonly onScreenShake: () => void;
  readonly onEmote: (emote: EmoteKind) => void;
};

export function dialogueSceneHooks(
  scene: PlaySceneContext,
  line: { readonly speaker?: string; readonly speakerActor?: string; readonly currentEventId?: string },
): DialogueSceneHooks {
  const target = speakingTarget(scene, line);
  const sprite = (): Phaser.GameObjects.Sprite | undefined =>
    target === "player" ? scene.player : target ? scene.eventSprites.get(target) : undefined;
  return {
    speakerKey: target || line.speaker?.trim() || line.currentEventId || "",
    anchor: () => {
      const host = sprite();
      if (!host || host.visible === false || (typeof host.alpha === "number" && host.alpha <= 0.05)) return undefined;
      const camera = scene.cameras.main;
      const density = runtimePixelDensity(scene);
      const tile = mapTileSize(scene.map) || TILE_SIZE;
      const width = host.displayWidth > 0 ? host.displayWidth : tile;
      const height = host.displayHeight > 0 ? host.displayHeight : tile;
      const originX = typeof host.originX === "number" && Number.isFinite(host.originX) ? host.originX : 0.5;
      const originY = typeof host.originY === "number" && Number.isFinite(host.originY) ? host.originY : 1;
      const lift = spriteReliefLiftPx(scene.map, host);
      const worldX = host.x + (0.5 - originX) * width;
      const footWorldY = host.y + (1 - originY) * height - lift;
      const headWorldY = footWorldY - height - HEAD_GAP_PX;
      // 배율 ≠ 1 에서 scrollX/Y 는 화면 왼쪽 위가 아니다 — 카메라는 origin 을 기준으로 확대한다(cameraScreen.ts).
      // 작은 실내 맵 밀도 보정(playPixelDensity > 1)에서는 camera.zoom 에 밀도가 곱해져 있으므로 밀도로 나눠 논리 무대 px 로 맞춘다.
      const { left, top } = cameraViewOrigin(camera);
      const zoom = Number.isFinite(camera.zoom) && camera.zoom > 0 ? camera.zoom : 1;
      return {
        x: ((worldX - left) * zoom) / density,
        y: ((headWorldY - top) * zoom) / density,
        footY: ((footWorldY - top) * zoom) / density,
      };
    },
    onSound: (soundId) => {
      playSoundEffect(soundId, store.getCurrent());
    },
    onScreenShake: () => {
      scene.cameras.main.shake(220, 0.006);
    },
    onEmote: (emote) => {
      if (target) showSceneEmote(scene, target, emote);
    },
  };
}

function speakingTarget(
  scene: PlaySceneContext,
  line: { readonly speaker?: string; readonly speakerActor?: string; readonly currentEventId?: string },
): "player" | string {
  const project = store.getCurrent();
  const tile = mapTileSize(scene.map) || TILE_SIZE;
  const eventsById = new Map((scene.map?.events ?? []).map((ev) => [ev.id, ev]));
  const visible: StageActorCandidate[] = [];
  for (const [id, sp] of scene.eventSprites.entries()) {
    if (!sp || sp.visible === false || (typeof sp.alpha === "number" && sp.alpha <= 0.05)) continue;
    const ev = eventsById.get(id);
    const pos = scene.eventPositions?.[id];
    const profile = ev?.characterId ? getCharacterProfile(project, ev.characterId) : undefined;
    const x = typeof pos?.x === "number" ? pos.x : typeof ev?.x === "number" ? ev.x : Math.floor((sp.x ?? 0) / tile);
    const y = typeof pos?.y === "number" ? pos.y : typeof ev?.y === "number" ? ev.y : Math.floor((sp.y ?? 0) / tile);
    visible.push({
      id,
      names: [ev?.name?.trim() ?? "", profile?.displayName?.trim() ?? ""].filter(Boolean),
      x,
      y,
    });
  }
  const playerPos =
    typeof scene.tileX === "number" && typeof scene.tileY === "number"
      ? { x: scene.tileX, y: scene.tileY }
      : scene.player && typeof scene.player.x === "number" && typeof scene.player.y === "number"
        ? { x: Math.floor(scene.player.x / tile), y: Math.floor(scene.player.y / tile) }
        : null;
  const resolved = resolveSpeakerActor({
    speaker: line.speaker,
    speakerActor: line.speakerActor,
    currentEventId: line.currentEventId,
    playerNames: scene.session ? playerNames(project, scene.session) : [],
    visible,
    player: playerPos,
  });
  if (resolved === PLAYER_ACTOR) return "player";
  if (resolved && scene.eventSprites.has(resolved)) return resolved;
  return "";
}
