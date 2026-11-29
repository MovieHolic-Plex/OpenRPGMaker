// start/firstRun/bladeScene.ts
// 첫 실행 사선 블레이드 5종의 라이브 도트 씬 DOM 빌더.
// AI 키비주얼 대신 OPRN Studio 실제 16비트 배경·캐릭터·몬스터·화톳불·조명 에셋만 조합한다.
import { el } from "@/util/dom";
import type { FirstRunBladeId } from "./firstRunBlades";

const BLADE_ASSET = "/assets/start/blades/";

function sprite(file: string, cls: string): HTMLImageElement {
  return el("img", {
    class: `fr-scene-px ${cls}`,
    attrs: { src: `${BLADE_ASSET}${file}`, alt: "", draggable: "false", decoding: "async", "aria-hidden": "true" },
  });
}

function swapPair(file1: string, file2: string, cls: string): HTMLElement {
  return el("div", {
    class: cls,
    attrs: { "aria-hidden": "true" },
    children: [sprite(file1, "fr-scene-f1"), sprite(file2, "fr-scene-f2")],
  });
}

export function buildBladeScene(id: FirstRunBladeId): HTMLElement {
  if (id === "rpg") {
    return el("div", {
      class: "fr-scene fr-scene-rpg",
      attrs: { "aria-hidden": "true" },
      children: [
        swapPair("rpg-dragon-idle.png", "rpg-dragon-breath.png", "fr-scene-rpg-dragon"),
        el("div", { class: "fr-scene-hud fr-scene-dmg", attrs: { "data-i18n-skip": "" }, text: "-148" }),
        el("div", {
          class: "fr-scene-rpg-party",
          children: [
            el("div", { class: "fr-scene-rpg-char", children: [sprite("rpg-hero.png", "fr-scene-fill")] }),
            el("div", { class: "fr-scene-rpg-char", children: [sprite("rpg-mage.png", "fr-scene-fill")] }),
            el("div", { class: "fr-scene-rpg-char", children: [sprite("rpg-archer.png", "fr-scene-fill")] }),
          ],
        }),
      ],
    });
  }

  if (id === "monster") {
    return el("div", {
      class: "fr-scene fr-scene-monster",
      attrs: { "aria-hidden": "true" },
      children: [
        el("div", {
          class: "fr-scene-hud fr-scene-mon-hud",
          children: [
            el("div", {
              class: "fr-scene-mon-top",
              children: [
                el("span", { text: "엠버킷" }),
                el("span", { attrs: { "data-i18n-skip": "" }, text: "Lv.5" }),
              ],
            }),
            el("div", { class: "fr-scene-mon-hp", children: [el("span", { class: "fr-scene-mon-hp-fill" })] }),
          ],
        }),
        sprite("monster-emberkit.png", "fr-scene-mon-enemy"),
        sprite("monster-trainer.png", "fr-scene-mon-trainer"),
      ],
    });
  }

  if (id === "story") {
    return el("div", {
      class: "fr-scene fr-scene-story",
      attrs: { "aria-hidden": "true" },
      children: [
        el("div", { class: "fr-scene-story-glow" }),
        el("span", { class: "fr-scene-petal fr-scene-p1" }),
        el("span", { class: "fr-scene-petal fr-scene-p2" }),
        el("span", { class: "fr-scene-petal fr-scene-p3" }),
        el("span", { class: "fr-scene-petal fr-scene-p4" }),
        el("div", { class: "fr-scene-hud fr-scene-story-emote", attrs: { "data-i18n-skip": "" }, text: "…" }),
        el("div", {
          class: "fr-scene-story-pair",
          children: [
            sprite("story-left.png", "fr-scene-story-char"),
            sprite("story-right.png", "fr-scene-story-char"),
          ],
        }),
      ],
    });
  }

  if (id === "souls") {
    return el("div", {
      class: "fr-scene fr-scene-souls",
      attrs: { "aria-hidden": "true" },
      children: [
        el("div", { class: "fr-scene-souls-glow" }),
        el("div", {
          class: "fr-scene-hud fr-scene-boss-bar",
          children: [
            el("div", { class: "fr-scene-boss-name", text: "철의 수호자" }),
            el("div", { class: "fr-scene-boss-hp", children: [el("span", { class: "fr-scene-boss-hp-fill" })] }),
          ],
        }),
        swapPair("souls-campfire-1.png", "souls-campfire-2.png", "fr-scene-souls-camp"),
        swapPair("souls-knight-ready.png", "souls-knight-slash.png", "fr-scene-souls-knight"),
        swapPair("souls-golem-idle.png", "souls-golem-punch.png", "fr-scene-souls-boss"),
      ],
    });
  }

  return el("div", {
    class: "fr-scene fr-scene-horror",
    attrs: { "aria-hidden": "true" },
    children: [
      el("div", { class: "fr-scene-hud fr-scene-horror-cone" }),
      sprite("horror-survivor.png", "fr-scene-horror-hero"),
      swapPair("horror-ghost-float.png", "horror-ghost-lunge.png", "fr-scene-horror-ghost"),
    ],
  });
}
