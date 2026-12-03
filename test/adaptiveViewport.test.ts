import { describe, expect, it } from "vitest";
import { calculateAdaptiveViewport } from "@/player/playSurfaceScale";
import { calculateTouchLayout } from "@/player/playSurface";
import { BATTLE_WIDE_LOGICAL_WIDTH_MAX, calculateBattleAssetZoom, calculateBattleStageWidth } from "@/player/battleStageScale";
import {
  normalizePlaySurfaceScale,
  normalizePortraitLayout,
  resolvePlaySurfaceScaleMode,
  resolvePortraitLayout,
} from "@/project/playSurfaceScaleMode";
import { resolveStartViewProfile } from "@/start/projectStart";

const zeroSafe = { top: 0, right: 0, bottom: 0, left: 0 };

describe("adaptive viewport & portrait layout modes", () => {
  it("normalizes and resolves playSurfaceScale and portraitLayout defaults", () => {
    expect(normalizePlaySurfaceScale("adaptive")).toBe("adaptive");
    expect(normalizePlaySurfaceScale("integer")).toBe("integer");
    expect(normalizePlaySurfaceScale("fit")).toBe("fit");
    expect(normalizePlaySurfaceScale("unknown")).toBeUndefined();

    expect(normalizePortraitLayout("ds")).toBe("ds");
    expect(normalizePortraitLayout("fullbleed")).toBe("fullbleed");
    expect(normalizePortraitLayout("invalid")).toBeUndefined();

    expect(resolvePlaySurfaceScaleMode({
      meta: { title: "Demo" } as never,
      system: { playResolution: { width: 480, height: 270 } },
    })).toBe("adaptive");

    expect(resolvePlaySurfaceScaleMode({
      meta: { title: "VN" } as never,
      system: { playResolution: { width: 1024, height: 768 }, dialogueStyle: "dual-fullbody-veil" },
    })).toBe("integer");

    expect(resolvePlaySurfaceScaleMode({
      meta: { title: "Legacy" } as never,
      system: {},
    })).toBe("fit");

    // 고해상도(> 640×400) 또는 cameraZoom > 1 프로젝트는 adaptive 기본값으로 떨어져
    // 1440×900/1080p 에서 캔버스가 반토막 + 이중 확대되지 않도록 fit 을 기본으로 쓴다.
    expect(resolvePlaySurfaceScaleMode({
      meta: { title: "HD 720p" } as never,
      system: { playResolution: { width: 1280, height: 720 }, cameraZoom: 3 },
    })).toBe("fit");

    expect(resolvePlaySurfaceScaleMode({
      meta: { title: "HD 1080p" } as never,
      system: { playResolution: { width: 1920, height: 1080 } },
    })).toBe("fit");

    expect(resolvePlaySurfaceScaleMode({
      meta: { title: "Zoomed 480p" } as never,
      system: { playResolution: { width: 480, height: 270 }, cameraZoom: 2 },
    })).toBe("fit");

    // 명시적으로 저작한 playSurfaceScale 값은 고해상도에서도 그대로 존중한다.
    expect(resolvePlaySurfaceScaleMode({
      meta: { title: "Explicit Integer HD" } as never,
      system: { playResolution: { width: 1280, height: 720 }, playSurfaceScale: "integer" },
    })).toBe("integer");

    expect(resolvePortraitLayout({ system: {} })).toBe("ds");
    expect(resolvePortraitLayout({ system: { portraitLayout: "fullbleed" } })).toBe("fullbleed");
  });

  it("preserves logical dimensions for high-res (>640x400) canvases even if adaptive is explicitly selected", () => {
    // 1281px (+1px) 에서 z=2 로 튀어 641×360 으로 반토막 나던 6× 과대 확대 회귀 방지
    const cliff = calculateAdaptiveViewport(1281, 720, 1280, 720);
    expect(cliff.logicalWidth).toBe(1280);
    expect(cliff.logicalHeight).toBe(720);
    expect(cliff.scale).toBeCloseTo(1, 5);

    const laptop = calculateAdaptiveViewport(1440, 900, 1280, 720);
    expect(laptop.logicalWidth).toBe(1280);
    expect(laptop.logicalHeight).toBe(720);
    expect(laptop.scale).toBeCloseTo(1.125, 5);
    expect(laptop.stageWidth).toBeCloseTo(1440, 5);
    expect(laptop.stageHeight).toBeCloseTo(810, 5);

    const fhd = calculateAdaptiveViewport(1920, 1080, 1280, 720);
    expect(fhd.logicalWidth).toBe(1280);
    expect(fhd.logicalHeight).toBe(720);
    expect(fhd.scale).toBeCloseTo(1.5, 5);
    expect(fhd.stageWidth).toBeCloseTo(1920, 5);
    expect(fhd.stageHeight).toBeCloseTo(1080, 5);

    const qhd = calculateAdaptiveViewport(2560, 1440, 1280, 720);
    expect(qhd.logicalWidth).toBe(1280);
    expect(qhd.logicalHeight).toBe(720);
    expect(qhd.scale).toBeCloseTo(2, 5);
  });

  it("fills desktop & laptop viewports with crisp integer scaling and zero letterboxing", () => {
    // 1920x1080 FHD -> exact 4x 480x270
    const fhd = calculateAdaptiveViewport(1920, 1080, 480, 270);
    expect(fhd.scale).toBe(4);
    expect(fhd.logicalWidth).toBe(480);
    expect(fhd.logicalHeight).toBe(270);

    // 1440x900 Laptop -> crisp 3x 480x300 (zero letterbox!)
    const laptop = calculateAdaptiveViewport(1440, 900, 480, 270);
    expect(laptop.scale).toBe(3);
    expect(laptop.logicalWidth).toBe(480);
    expect(laptop.logicalHeight).toBe(300);

    // 2560x1440 QHD -> crisp 5x 512x288 (zero letterbox!)
    const qhd = calculateAdaptiveViewport(2560, 1440, 480, 270);
    expect(qhd.scale).toBe(5);
    expect(qhd.logicalWidth).toBe(512);
    expect(qhd.logicalHeight).toBe(288);

    // 1184x1123 square-ish store embed on UWQHD -> drop from 4x (296x281) to 3x (395x375)
    const embedSquare = calculateAdaptiveViewport(1184, 1123, 480, 270);
    expect(embedSquare.scale).toBe(3);
    expect(embedSquare.logicalWidth).toBe(395);
    expect(embedSquare.logicalHeight).toBe(375);

    // 1024x768 4:3 -> stays crisp 3x 342x256
    const xga = calculateAdaptiveViewport(1024, 768, 480, 270);
    expect(xga.scale).toBe(3);
    expect(xga.logicalWidth).toBe(342);
    expect(xga.logicalHeight).toBe(256);
  });

  it("renders mobile portrait in DS mode at 2x integer zoom in the upper ~55% with a 1x lower deck", () => {
    const layout = calculateTouchLayout(390, 844, 480, 270, zeroSafe, {
      scaleMode: "adaptive",
      portraitLayout: "ds",
    });
    expect(layout.mode).toBe("portrait");
    expect(layout.scale).toBe(2);
    expect(layout.logicalWidth).toBe(195);
    expect(layout.logicalHeight).toBeGreaterThanOrEqual(210);
    expect(layout.logicalHeight).toBeLessThanOrEqual(240);
    expect(layout.overlayControls).toBeUndefined();
    expect(layout.dock).not.toBeNull();
    expect(layout.dock!.scale).toBe(1);
    expect(layout.panel).not.toBeNull();
    expect(layout.panel!.scale).toBe(1);
  });

  it("renders mobile portrait in fullbleed mode at 2x integer zoom filling 100% with translucent overlay controls", () => {
    const layout = calculateTouchLayout(390, 844, 480, 270, zeroSafe, {
      scaleMode: "adaptive",
      portraitLayout: "fullbleed",
    });
    expect(layout.mode).toBe("portrait");
    expect(layout.scale).toBe(2);
    expect(layout.logicalWidth).toBe(195);
    expect(layout.logicalHeight).toBe(422);
    expect(layout.logicalHeight * layout.scale).toBeGreaterThanOrEqual(844);
    expect(layout.overlayControls).toBe(true);
    expect(layout.dock).not.toBeNull();
    expect(layout.dock!.scale).toBe(1);
  });

  it("assigns genre-tiered wide start resolutions and indoor smallMapFill defaults", () => {
    expect(resolveStartViewProfile("farm-life", "wide")).toEqual({
      resolution: { width: 640, height: 360 },
      smallMapFill: true,
    });
    expect(resolveStartViewProfile("action-rpg", "wide")).toEqual({
      resolution: { width: 640, height: 360 },
      smallMapFill: true,
    });
    expect(resolveStartViewProfile("adventure-jrpg", "wide")).toEqual({
      resolution: { width: 480, height: 270 },
    });
    expect(resolveStartViewProfile("story-cutscene", "wide")).toEqual({
      resolution: { width: 480, height: 270 },
    });
    expect(resolveStartViewProfile("horror-chase", "wide")).toEqual({
      resolution: { width: 384, height: 216 },
    });
    // 몬스터 수집은 에메랄드 전용 480×320 규격을 덮어쓰지 않는다.
    expect(resolveStartViewProfile("monster-collect", "wide")).toBeUndefined();
    expect(resolveStartViewProfile(null, "wide")).toEqual({
      resolution: { width: 480, height: 270 },
    });
    expect(resolveStartViewProfile("farm-life", "classic")).toBeUndefined();

    // 각 장르 기준 해상도에서 FHD(1920×1080)가 정확한 정수배(3x/4x/5x)로 떨어진다.
    expect(calculateAdaptiveViewport(1920, 1080, 640, 360)).toMatchObject({ scale: 3, logicalWidth: 640, logicalHeight: 360 });
    expect(calculateAdaptiveViewport(1920, 1080, 480, 270)).toMatchObject({ scale: 4, logicalWidth: 480, logicalHeight: 270 });
    expect(calculateAdaptiveViewport(1920, 1080, 384, 216)).toMatchObject({ scale: 5, logicalWidth: 384, logicalHeight: 216 });
  });

  it("keeps battle asset zoom bounded on narrow/superwide stages and supports 21:9 UWQHD battle width", () => {
    // 좁은 세로 폰(stageScale ~0.305), 좁은 데스크톱(0.328), 초광폭(0.375)에서 1.33~1.64배 폭주를 막는다.
    expect(calculateBattleAssetZoom(195 / 640).zoom).toBe(1);
    expect(calculateBattleAssetZoom(210 / 640).zoom).toBe(1);
    expect(calculateBattleAssetZoom(180 / 480).zoom).toBe(1);
    expect(calculateBattleAssetZoom(0.406).zoom).toBe(1);
    // 기존 표준 데스크톱 배율(320×240, 480×270, 640×360, 640×480)은 유지.
    expect(calculateBattleAssetZoom(0.5).zoom).toBeCloseTo(1, 5);
    expect(calculateBattleAssetZoom(0.5625).zoom).toBeCloseTo(1 / 1.125, 5);
    expect(calculateBattleAssetZoom(0.75).zoom).toBeCloseTo(2 / 1.5, 5);
    expect(calculateBattleAssetZoom(1).zoom).toBe(1);

    // UWQHD 3440×1440 (574×240): 21:9 논리 폭 1148 로 좌우 필러박스 0
    expect(calculateBattleStageWidth(574, 240, true)).toBe(1148);
    // Super-ultrawide 5120×1440 (640×180): 최대 21.6:9 상한(1152)에서 절제
    expect(calculateBattleStageWidth(640, 180, true)).toBe(BATTLE_WIDE_LOGICAL_WIDTH_MAX);
    // 16:9 FHD (480×270): 기존과 동일한 853
    expect(calculateBattleStageWidth(480, 270, true)).toBe(853);
  });
});
