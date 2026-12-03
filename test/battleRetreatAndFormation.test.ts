/** @vitest-environment happy-dom */
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  BATTLER_PLACEMENTS,
  retroEnemyFormation,
  spreadEnemyFormation,
  type FormationBox,
} from "@/battle/battlerPlacements";
import { createBattleRuntime } from "@/battle/runtime";
import { battleResultPanel } from "@/player/battleDirectorDom";
import { mountBattleScene, type BattleDomController } from "@/player/battleDom";
import { keepResultPanelOffParty } from "@/player/battleResultPlacement";
import { deserialize } from "@/project/io";
import { store } from "@/project/store";
import battleFixture from "./fixtures/projects/battle-v3.json";

let controller: BattleDomController | undefined;

afterEach(() => {
  controller?.destroy();
  controller = undefined;
  document.body.replaceChildren();
  vi.clearAllTimers();
  vi.useRealTimers();
  vi.restoreAllMocks();
});

function boxForFieldWidth(groupWidth: number, groupHeight: number, spritePx: number, plateWidthPx = 0, plateDropPx = 0): FormationBox {
  const unitX = groupWidth / 320;
  const unitY = groupHeight / 160;
  const spriteHalfX = (spritePx * 0.8) / 2 / unitX;
  const halfX = Math.max(spriteHalfX, plateWidthPx / 2 / unitX);
  return {
    left: -halfX,
    right: halfX,
    top: -(spritePx * 0.85) / unitY,
    bottom: Math.max(0, plateDropPx / unitY),
  };
}

describe("battle retreat (escape) presentation", () => {
  it("renders retreat subtitle and skips party-avoidance shift on escape panels", () => {
    const project = deserialize(JSON.stringify(battleFixture));
    project.system.battleUiStyle = "retro2003";
    store.replace(project);

    const panel = battleResultPanel({
      result: "escape",
      actors: [],
      enemies: [],
      rewards: { exp: 0, gold: 0, items: [] },
      eventState: { gold: 0, inventory: {} },
      participatingActorIds: [],
    } as never);
    expect(panel).toBeTruthy();
    expect(panel!.querySelector(".battle-result-title")?.textContent).toBe("후퇴");
    expect(panel!.querySelector(".battle-result-subtitle")?.textContent).toBe("무사히 전투에서 빠져나왔다.");

    const root = document.createElement("div");
    root.dataset.battleUiStyle = "classic";
    const actorGroup = document.createElement("div");
    actorGroup.className = "battle-actor-group";
    const actor = document.createElement("div");
    actor.className = "battle-actor";
    actorGroup.append(actor);
    root.append(actorGroup, panel!);
    document.body.append(root);

    vi.spyOn(root, "getBoundingClientRect").mockReturnValue(new DOMRect(0, 0, 640, 480));
    vi.spyOn(panel!, "getBoundingClientRect").mockReturnValue(new DOMRect(120, 140, 400, 160));
    vi.spyOn(actor, "getBoundingClientRect").mockReturnValue(new DOMRect(420, 160, 96, 96));

    keepResultPanelOffParty(root, panel!);
    expect(panel!.style.translate).toBe("");
    expect(panel!.dataset.resultAvoidsParty).toBeUndefined();
  });

  it("shows the retreat result panel without triggering a defeat red flash", () => {
    vi.useFakeTimers();
    const project = deserialize(JSON.stringify(battleFixture));
    project.system.battleUiStyle = "retro2003";
    store.replace(project);

    const host = document.createElement("div");
    document.body.append(host);
    const runtime = createBattleRuntime({
      project,
      troopId: "troop_slime",
      canEscape: true,
      canLose: true,
      battleFlow: "strict",
      rng: () => 0,
    });
    controller = mountBattleScene({ host, runtime, onResult: () => undefined, introHold: false });
    for (let i = 0; i < 200 && runtime.snapshot().phase !== "actorCommand"; i += 1) runtime.tick(1000);
    vi.advanceTimersByTime(3000);

    let sawDefeatFlash = false;
    const origAdd = controller.root.classList.add.bind(controller.root.classList);
    vi.spyOn(controller.root.classList, "add").mockImplementation((...tokens: string[]) => {
      if (tokens.includes("battle-flash-defeat")) sawDefeatFlash = true;
      return origAdd(...tokens);
    });

    controller.root.querySelector<HTMLButtonElement>("[data-testid='actor-command-escape']")?.click();
    vi.advanceTimersByTime(8000);

    const panel = controller.root.querySelector<HTMLElement>("[data-testid='battle-result-panel']");
    expect(panel?.dataset.battleResult).toBe("escape");
    expect(panel?.querySelector(".battle-result-subtitle")?.textContent).toBe("무사히 전투에서 빠져나왔다.");
    expect(controller.root.dataset.battleDirectorStep).toBe("result");
    expect(sawDefeatFlash).toBe(false);
    expect(controller.root.classList.contains("battle-flash-defeat")).toBe(false);
    expect(panel?.style.translate).toBe("");
  });
});

describe("screen-size-adaptive monster formation layout", () => {
  it("defaults 4-monster retro formations to a 2x2 staggered layout with distinct columns", () => {
    const seats = retroEnemyFormation(4);
    expect(seats).toHaveLength(4);
    const xs = new Set(seats.map((seat) => seat.x));
    const ys = new Set(seats.map((seat) => seat.y));
    expect(xs.size).toBe(4);
    expect(ys.size).toBe(2);
  });

  it.each([
    ["4:3 zoomed 480x204", 480, 204, 194],
    ["compact 640x204", 640, 204, 202],
    ["standard 853x272", 853, 272, 206],
    ["FHD 960x306", 960, 306, 206],
    ["ultrawide 1148x272", 1148, 272, 206],
  ])("keeps 4- and 5-monster formations inside [8, maxX] on %s", (_label, width, height, maxX) => {
    for (const [count, variant] of [[4, 0], [4, 1], [4, 2], [5, 0]] as const) {
      const seats = retroEnemyFormation(count, variant);
      const boxes = seats.map(() => boxForFieldWidth(width, height, 128, 112, 30));
      const spread = spreadEnemyFormation(seats, boxes, { minX: 8, maxX, allowed: 0 });
      expect(spread).toHaveLength(count);
      for (const [index, pos] of spread.entries()) {
        const box = boxes[index]!;
        expect(pos.x + box.left).toBeGreaterThanOrEqual(7.9);
        expect(pos.x + box.right).toBeLessThanOrEqual(maxX + 0.1);
      }
    }
  });

  it("keeps 4- and 5-enemy pokemon formations clear of the player side", () => {
    for (const count of [4, 5]) {
      const seats = Array.from({ length: count }, (_, i) => BATTLER_PLACEMENTS.pokemon.enemy(i, count));
      for (const seat of seats) {
        expect(seat.x).toBeGreaterThanOrEqual(112);
        expect(seat.x).toBeLessThanOrEqual(268);
      }
    }
  });
});
