import { describe, expect, it } from "vitest";
import { preCheck } from "@/ai/v2/loop/argGuard";
import { getTool } from "@/editor/tools/toolRegistry";
import { runTool } from "@/editor/tools/toolRunner";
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
import { freshBlankProject } from "./support/blankProject";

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

    // set_vn_look({ preset: "dual-fullbody-veil" }) 는 dialogueStyle 없이 meta.oprnVnLook 만 기록한다.
    expect(resolvePlaySurfaceScaleMode({
      meta: { oprnVnLook: { version: 1, preset: "dual-fullbody-veil" } },
      system: { playResolution: { width: 1024, height: 768 }, cameraZoom: 3.2 },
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

  it("assigns genre-tiered 1280×720 HD wide start resolutions and indoor smallMapFill defaults", () => {
    expect(resolveStartViewProfile("farm-life", "wide")).toEqual({
      resolution: { width: 1280, height: 720 },
      cameraZoom: 2,
      smallMapFill: true,
    });
    expect(resolveStartViewProfile("action-rpg", "wide")).toEqual({
      resolution: { width: 1280, height: 720 },
      cameraZoom: 2,
      smallMapFill: true,
    });
    expect(resolveStartViewProfile("adventure-jrpg", "wide")).toEqual({
      resolution: { width: 1280, height: 720 },
      cameraZoom: 3,
    });
    expect(resolveStartViewProfile("story-cutscene", "wide")).toEqual({
      resolution: { width: 1280, height: 720 },
      cameraZoom: 3,
    });
    expect(resolveStartViewProfile("horror-chase", "wide")).toEqual({
      resolution: { width: 1280, height: 720 },
      cameraZoom: 4,
    });
    expect(resolveStartViewProfile("monster-collect", "wide")).toEqual({
      resolution: { width: 1280, height: 720 },
      cameraZoom: 4,
    });
    expect(resolveStartViewProfile(null, "wide")).toEqual({
      resolution: { width: 1280, height: 720 },
      cameraZoom: 3,
    });
    expect(resolveStartViewProfile("farm-life", "classic")).toBeUndefined();

    // 레트로 기준 해상도에서 FHD(1920×1080)가 정확한 정수배(3x/4x/5x)로 떨어진다.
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

  it("normalizes playResolution and clears stale playSurfaceScale='adaptive' in set_project_settings", () => {
    // 480×270 (cameraZoom 1, adaptive) → 320×240 기본 해상도로 내릴 때는 실효 해상도가 320×240(적격)이므로 adaptive 를 유지한다.
    const toDefaultCtx = { project: freshBlankProject() };
    toDefaultCtx.project.system.playResolution = { width: 480, height: 270 };
    toDefaultCtx.project.system.playSurfaceScale = "adaptive";
    const toDefault = runTool(toDefaultCtx, "set_project_settings", {
      playResolution: { width: 320, height: 240 },
    });
    expect(toDefault.ok).toBe(true);
    expect(toDefaultCtx.project.system.playResolution).toBeUndefined();
    expect(toDefaultCtx.project.system.playSurfaceScale).toBe("adaptive");
    expect(resolvePlaySurfaceScaleMode(toDefaultCtx.project)).toBe("adaptive");

    // 480×270 (adaptive) → 고해상도(1280×720) 로 올리면 adaptive 저장값이 정리되어 fit 으로 폴백한다.
    const hdOnlyCtx = { project: freshBlankProject() };
    hdOnlyCtx.project.system.playResolution = { width: 480, height: 270 };
    hdOnlyCtx.project.system.playSurfaceScale = "adaptive";
    const hdOnly = runTool(hdOnlyCtx, "set_project_settings", {
      playResolution: { width: 1280, height: 720 },
    });
    expect(hdOnly.ok).toBe(true);
    expect(hdOnlyCtx.project.system.playResolution).toEqual({ width: 1280, height: 720 });
    expect(hdOnlyCtx.project.system.playSurfaceScale).toBeUndefined();
    expect(resolvePlaySurfaceScaleMode(hdOnlyCtx.project)).toBe("fit");
    if (hdOnly.ok) {
      expect((hdOnly.data as { changed: string[] }).changed).toContain("화면맞춤=자동(fit)");
    }

    const ctx = { project: freshBlankProject() };
    ctx.project.system.playResolution = { width: 480, height: 270 };
    ctx.project.system.playSurfaceScale = "adaptive";

    // 고해상도(1280×720) + cameraZoom: 3 으로 올리면 adaptive 저장값이 정리되어 fit 으로 폴백한다.
    const upgrade = runTool(ctx, "set_project_settings", {
      playResolution: { width: 1280, height: 720 },
      cameraZoom: 3,
    });
    expect(upgrade.ok).toBe(true);
    expect(ctx.project.system.playResolution).toEqual({ width: 1280, height: 720 });
    expect(ctx.project.system.cameraZoom).toBe(3);
    expect(ctx.project.system.playSurfaceScale).toBeUndefined();
    expect(resolvePlaySurfaceScaleMode(ctx.project)).toBe("fit");
    if (upgrade.ok) {
      expect((upgrade.data as { changed: string[] }).changed).toContain("화면맞춤=자동(fit)");
    }

    // 기본값(320×240)은 normalizePlayResolution 규칙대로 생략 저장되며, 경계 밖 해상도는 클램프된다.
    const resetDefault = runTool(ctx, "set_project_settings", {
      playResolution: { width: 320, height: 240 },
      cameraZoom: 1,
    });
    expect(resetDefault.ok).toBe(true);
    expect(ctx.project.system.playResolution).toBeUndefined();

    // 스키마 경계 안의 소수/정규화 및 양쪽 전신(dual-fullbody-veil)에서의 keepDefault 확인
    const rawDraft = freshBlankProject();
    getTool("set_project_settings")!.run(rawDraft, {
      playResolution: { width: 2400, height: 1400 },
      cameraZoom: 4,
    });
    expect(rawDraft.system.playResolution).toEqual({ width: 1920, height: 1080 });

    // 양쪽 전신(dual-fullbody-veil)에서는 adaptive 정리 시 integer 로 폴백하고 320×240 도 명시 저장(keepDefault)을 유지한다.
    const vnCtx = { project: freshBlankProject() };
    vnCtx.project.system.dialogueStyle = "dual-fullbody-veil";
    vnCtx.project.system.playSurfaceScale = "adaptive";
    const vnUpgrade = runTool(vnCtx, "set_project_settings", {
      playResolution: { width: 1024, height: 768 },
      cameraZoom: 3.2,
    });
    expect(vnUpgrade.ok).toBe(true);
    expect(vnCtx.project.system.playSurfaceScale).toBeUndefined();
    if (vnUpgrade.ok) {
      expect((vnUpgrade.data as { changed: string[] }).changed).toContain("화면맞춤=자동(integer)");
    }
    const vnExplicitDefault = runTool(vnCtx, "set_project_settings", {
      playResolution: { width: 320, height: 240 },
      cameraZoom: 1,
    });
    expect(vnExplicitDefault.ok).toBe(true);
    expect(vnCtx.project.system.playResolution).toEqual({ width: 320, height: 240 });
  });

  it("rewrites set_play_settings playSurfaceScale='adaptive' on HD/zoomed/VN projects while allowing 480×270 1×", () => {
    const schema = getTool("set_play_settings")!.parameters;

    // 480×270 1× 도트 프로젝트에서는 adaptive 를 그대로 허용한다.
    const pixel = freshBlankProject();
    pixel.system.playResolution = { width: 480, height: 270 };
    delete pixel.system.cameraZoom;
    const okPixel = preCheck("set_play_settings", schema, { playSurfaceScale: "adaptive" }, pixel);
    expect(okPixel.kind).toBe("ok");
    if (okPixel.kind === "ok") {
      expect((okPixel.args as Record<string, unknown>).playSurfaceScale).toBe("adaptive");
      expect(okPixel.notes).toEqual([]);
    }

    // 기본 320×240(playResolution 생략) 1× 프로젝트에서도 명시적 adaptive 설정을 허용한다.
    const default320 = freshBlankProject();
    delete default320.system.playResolution;
    delete default320.system.cameraZoom;
    const okDefault320 = preCheck("set_play_settings", schema, { playSurfaceScale: "adaptive" }, default320);
    expect(okDefault320.kind).toBe("ok");
    if (okDefault320.kind === "ok") {
      expect((okDefault320.args as Record<string, unknown>).playSurfaceScale).toBe("adaptive");
      expect(okDefault320.notes).toEqual([]);
    }

    // HD 1280×720 + cameraZoom 3 프로젝트에서는 adaptive 를 fit 으로 교정하고 사유를 남긴다.
    const hd = freshBlankProject();
    hd.system.playResolution = { width: 1280, height: 720 };
    hd.system.cameraZoom = 3;
    const fixedHd = preCheck("set_play_settings", schema, { playSurfaceScale: "adaptive" }, hd);
    expect(fixedHd.kind).toBe("ok");
    if (fixedHd.kind === "ok") {
      expect((fixedHd.args as Record<string, unknown>).playSurfaceScale).toBe("fit");
      expect(fixedHd.notes.join(" ")).toContain("640×400");
      expect(fixedHd.notes.join(" ")).toContain('"fit"');
    }

    // 480×270 이라도 cameraZoom > 1 이면 adaptive 대신 fit 으로 교정한다.
    const zoomed = freshBlankProject();
    zoomed.system.playResolution = { width: 480, height: 270 };
    zoomed.system.cameraZoom = 2;
    const fixedZoomed = preCheck("set_play_settings", schema, { playSurfaceScale: "adaptive" }, zoomed);
    expect(fixedZoomed.kind).toBe("ok");
    if (fixedZoomed.kind === "ok") {
      expect((fixedZoomed.args as Record<string, unknown>).playSurfaceScale).toBe("fit");
      expect(fixedZoomed.notes.length).toBeGreaterThan(0);
    }

    // dual-fullbody-veil(meta.oprnVnLook 포함) 프로젝트에서는 adaptive 대신 integer 로 교정한다.
    const vn = freshBlankProject();
    vn.meta.oprnVnLook = { version: 1, preset: "dual-fullbody-veil" };
    vn.system.playResolution = { width: 1024, height: 768 };
    vn.system.cameraZoom = 3.2;
    const fixedVn = preCheck("set_play_settings", schema, { playSurfaceScale: "adaptive" }, vn);
    expect(fixedVn.kind).toBe("ok");
    if (fixedVn.kind === "ok") {
      expect((fixedVn.args as Record<string, unknown>).playSurfaceScale).toBe("integer");
      expect(fixedVn.notes.join(" ")).toContain('"integer"');
    }
  });
});
