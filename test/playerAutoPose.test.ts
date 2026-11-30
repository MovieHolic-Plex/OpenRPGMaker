import { describe, expect, it } from "vitest";
import {
  ACTOR_POSES_CHARSET_ASSETS,
  ACTOR_POSES_CHARSET_SEMANTICS,
  actor1PoseSheetsForIndex,
} from "@/assets/actorPosesCharsets";
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { applyPlayerHopAutoPose, restorePlayerBasePose, syncPlayerAutoPose } from "@/player/playerAutoPose";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { resolvePlayerSpriteResource } from "@/player/playerSpriteResources";
import { createBlankProject } from "@/project/defaults";
import { startSession } from "@/project/session";
import { store } from "@/project/store";

function createFullPlayerDouble(initialKey: string) {
  const calls: Array<{ kind: "texture" | "frame"; value: string | number }> = [];
  const sprite = {
    texture: { key: initialKey },
    frame: { name: "0" },
    setTexture(nextKey: string) {
      this.texture = { key: nextKey };
      calls.push({ kind: "texture", value: nextKey });
      return this;
    },
    setFrame(nextFrame: string | number) {
      this.frame = { name: String(nextFrame) };
      calls.push({ kind: "frame", value: nextFrame });
      return this;
    },
  };
  return { sprite, calls };
}

describe("Actor1 8-party pose catalog & runtime auto-pose", () => {
  it("maps all 8 Actor1 party indices (0..7) to unique 5-track sheet bundles across ActorPoses1..40", () => {
    expect(ACTOR_POSES_CHARSET_ASSETS).toHaveLength(40);
    expect(ACTOR_POSES_CHARSET_SEMANTICS).toHaveLength(320);
    const seenKeys = new Set<string>();
    for (let idx = 0; idx < 8; idx += 1) {
      const bundle = actor1PoseSheetsForIndex(idx);
      expect(bundle).not.toBeNull();
      const keys = [
        bundle!.dailyTextureKey,
        bundle!.minigameTextureKey,
        bundle!.combatTextureKey,
        bundle!.exploreTextureKey,
        bundle!.dramaTextureKey,
      ];
      for (const key of keys) {
        expect(seenKeys.has(key)).toBe(false);
        seenKeys.add(key);
      }
    }
    expect(seenKeys.size).toBe(40);
    expect(actor1PoseSheetsForIndex(0)?.combatTextureKey).toBe("tex_oprn_charset_actor_poses17");
    expect(actor1PoseSheetsForIndex(7)?.combatTextureKey).toBe("tex_oprn_charset_actor_poses38");
    expect(actor1PoseSheetsForIndex(7)?.exploreTextureKey).toBe("tex_oprn_charset_actor_poses39");
    expect(actor1PoseSheetsForIndex(7)?.dramaTextureKey).toBe("tex_oprn_charset_actor_poses40");
    expect(actor1PoseSheetsForIndex(-1)).toBeNull();
    expect(actor1PoseSheetsForIndex(8)).toBeNull();
  });

  it("applies dash and hop poses for Actor1 party members and restores base texture when finished", () => {
    const project = createBlankProject();
    const lead = project.database.actors[0]!;
    delete lead.appearanceId;
    lead.characterResourceId = "tex_easyrpg_charset_actor1";
    lead.characterIndex = 7;
    store.replace(project);
    const session = startSession(project);
    const playerSprite = resolvePlayerSpriteResource(project, session);
    expect(playerSprite.texture).toBe("tex_easyrpg_charset_actor1");
    expect(playerSprite.characterIndex).toBe(7);
    const { sprite } = createFullPlayerDouble(playerSprite.texture);

    const scene = {
      session,
      player: sprite,
      playerSprite,
      textures: { exists: () => true },
      facing: "right",
      moving: true,
      dashing: true,
      walkFrame: 1,
      moveElapsedFrames: 0,
      moveProgress: 0,
      playerHop: null,
      playerSlideKind: null,
      actionCombatState: null,
    } as unknown as PlaySceneContext;

    syncPlayerAutoPose(scene);
    expect(sprite.texture.key).toBe("tex_oprn_charset_actor_poses38");
    expect(sprite.frame.name).toBe(
      String(charsetFrameIndex({ characterIndex: 0, direction: "right", pattern: 1 })),
    );

    scene.dashing = false;
    scene.moving = false;
    syncPlayerAutoPose(scene);
    expect(sprite.texture.key).toBe("tex_easyrpg_charset_actor1");
    expect(sprite.frame.name).toBe(String(playerSprite.idleFrameFor("right")));

    expect(applyPlayerHopAutoPose(scene, 0.5)).toBe(true);
    expect(sprite.texture.key).toBe("tex_oprn_charset_actor_poses39");
    expect(sprite.frame.name).toBe(
      String(charsetFrameIndex({ characterIndex: 0, direction: "right", pattern: 1 })),
    );

    restorePlayerBasePose(scene);
    expect(sprite.texture.key).toBe("tex_easyrpg_charset_actor1");
  });

  it("leaves partial sprite doubles without setTexture untouched instead of throwing", () => {
    const project = createBlankProject();
    store.replace(project);
    const session = startSession(project);
    const playerSprite = resolvePlayerSpriteResource(project, session);
    const partialPlayer = {
      texture: { key: "test_sprite" },
      frame: { name: "0" },
      setFrame(value: string | number) {
        this.frame.name = String(value);
        return this;
      },
    };
    const scene = {
      session,
      player: partialPlayer,
      playerSprite,
      textures: { exists: () => true },
      facing: "down",
      moving: true,
      dashing: true,
      walkFrame: 0,
      moveElapsedFrames: 0,
      moveProgress: 0,
      playerHop: null,
      playerSlideKind: null,
      actionCombatState: null,
    } as unknown as PlaySceneContext;

    expect(() => restorePlayerBasePose(scene)).not.toThrow();
    expect(() => syncPlayerAutoPose(scene)).not.toThrow();
    expect(applyPlayerHopAutoPose(scene, 0.5)).toBe(false);
    expect(partialPlayer.texture.key).toBe("test_sprite");
  });
});
