import { describe, expect, it } from "vitest";
import { assessOpeningQuality, isMovingPictureShot } from "@/project/openingQuality";
import { jrpgCompletionGaps, openingIsOnlyTitleCard } from "@/qa/gameCheck/jrpgCompletion";
import { buildFallenStarOpening } from "@/project/flagship/fallenStarOpening";
import { createBlankProject } from "@/project/defaults";
import { gridFitScale, gridPaletteSampleTimes } from "@/player/openingAnimaticRenderer";
import type { CinematicScene, CinematicSequence } from "@/project/cinematicSettings";
import type { Project } from "@/project/types";

// 2026-11-29 오너 「오프닝을 강제로 렌더링 다운그레이드」: 완료 검사가 pixelGrid 384×216 샷만 세던 것을 「움직이는 그림 샷」 기준으로 바꿨다.
const picture = { id: "bg", kind: "image" as const, role: "background" as const, resourceId: "oprn-still-harbor", x: 0, y: 0, width: 480, height: 270, anchorX: 0, anchorY: 0 };
const caption = { id: "cap", kind: "caption" as const, x: 0, y: 0, width: 480, height: 40, caption: { cues: [{ atMs: 300, text: "항구의 아침" }] } };
function shot(id: string, extra: Record<string, unknown> = {}, durationMs = 7000): CinematicScene {
  return {
    id, kind: "animatic", narration: "", durationMs,
    composition: {
      width: 480, height: 270, upscale: "smooth", layers: [picture, caption],
      camera: { x: 240, y: 135, zoom: 1, keys: { zoom: [{ atMs: 0, value: 1.03 }, { atMs: durationMs, value: 1.15 }] } },
      ...extra,
    },
  } as CinematicScene;
}
const seq = (scenes: CinematicScene[], more: Partial<CinematicSequence> = {}): CinematicSequence => ({ enabled: true, skippable: true, scenes, ...more } as CinematicSequence);

function jrpg(opening: CinematicSequence): Project {
  const talk = (id: string, x: number) => ({ id, name: id, x, y: 2, pages: [{ id: `${id}_p`, trigger: { kind: "action" }, commands: [{ kind: "text", body: "안녕" }] }] });
  return {
    meta: { title: "버들나루의 봉인" },
    system: { genre: "adventure-jrpg", titleScreen: { title: "버들나루의 봉인" }, opening },
    startMapId: "m1",
    maps: { m1: { id: "m1", name: "마을", events: [talk("a", 1), talk("b", 3), talk("c", 5)] } },
    endings: [], commonEvents: [],
  } as unknown as Project;
}
const openingGaps = (opening: CinematicSequence) => jrpgCompletionGaps(jrpg(opening), "", { task: "판타지 JRPG 만들어 줘" }).filter((g) => g.includes("오프닝"));

describe("opening quality (format-agnostic)", () => {
  it("accepts a compose_opening style 480×270 opening without pixelGrid", () => {
    const opening = seq([shot("key-cg"), shot("map-tour"), shot("title")]);
    expect(assessOpeningQuality(opening).ok).toBe(true);
    expect(openingGaps(opening)).toEqual([]);
  });

  it("accepts the shipped Fallen Star opening (480×270, upscale nearest, no grid)", () => {
    const project = createBlankProject();
    buildFallenStarOpening(project);
    const q = assessOpeningQuality(project.system.opening);
    expect(q.gridShots).toBe(0);
    expect(q.movingShots.length).toBe(6);
    expect(q.ok).toBe(true);
    expect(openingGaps(project.system.opening!)).toEqual([]);
  });

  it("still accepts a retro pixel-grid opening — grid is allowed, just not required", () => {
    const opening = seq([shot("a", { pixelGrid: { width: 384, height: 216 } }), shot("b", { pixelGrid: { width: 384, height: 216 } })]);
    expect(assessOpeningQuality(opening).ok).toBe(true);
  });

  it("rejects still pictures, text cards, and too-short or motionless openings", () => {
    const still = seq([{ id: "s", kind: "image", resourceId: "oprn-still-harbor", narration: "항구", durationMs: 4000, motion: "none" } as CinematicScene]);
    expect(openingIsOnlyTitleCard(still)).toBe(true);
    expect(openingGaps(still).length).toBe(1);
    const frozen = shot("frozen", { camera: { x: 240, y: 135 } });
    expect(isMovingPictureShot(frozen)).toBe(false);
    expect(assessOpeningQuality(seq([frozen, frozen])).ok).toBe(false);
    const short = seq([shot("a", {}, 3000), shot("b", {}, 3000)]);
    expect(assessOpeningQuality(short).shortfalls.join()).toContain("길이");
    expect(openingGaps(short).length).toBe(1);
    const one = seq([shot("only", {}, 20000)]);
    expect(assessOpeningQuality(one).ok).toBe(false);
    const textOnly: CinematicScene = { id: "t", kind: "animatic", narration: "", durationMs: 8000, composition: { width: 480, height: 270, layers: [{ id: "x", kind: "text", text: "제목", x: 0, y: 0, width: 200, height: 40, keys: { opacity: [{ atMs: 0, value: 0 }, { atMs: 800, value: 1 }] } }] } } as CinematicScene;
    expect(isMovingPictureShot(textOnly)).toBe(false);
  });

  it("counts an engine stage as one moving shot", () => {
    const opening = seq([shot("key-cg")], { stage: { mapId: "m1", x: 1, y: 1, eventId: "e" } });
    expect(assessOpeningQuality(opening).ok).toBe(true);
  });
});

describe("pixel-grid renderer helpers", () => {
  it("fills the canvas instead of a 1× island with 20% borders when the grid is smaller than the stage", () => {
    expect(gridFitScale(480, 270, 384, 216)).toBeCloseTo(1.25);
    expect(gridFitScale(1152, 648, 384, 216)).toBe(3);
    expect(gridFitScale(1440, 810, 384, 216)).toBeCloseTo(3.75); // 정수 3배는 맞춤의 80%뿐(<85%) — 테두리 대신 꽉 채운다
  });

  it("samples the palette across the whole shot, not one early frame", () => {
    const times = gridPaletteSampleTimes({ width: 480, height: 270, layers: [], transition: { kind: "fade", durationMs: 600 } }, 18000);
    expect(times.length).toBe(6);
    expect(times[0]).toBeGreaterThan(600);
    expect(times.at(-1)).toBeGreaterThan(15000);
  });
});
