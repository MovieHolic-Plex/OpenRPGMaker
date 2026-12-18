import { describe, expect, it } from "vitest";
import {
  computeWaterReflectionSlices,
  LIQUID_LAVA,
  LIQUID_WATER,
  type WaterReflectionSlice,
} from "@/player/playSceneWaterFx";
import { RELIEF_LIFTED_SHADOW_DEPTH, reliefRowDepth } from "@/player/playSceneRelief";
import { reliefLiftField } from "@/project/relief/screen";

function makeMasks(w: number, h: number, waterCells: readonly [number, number][], coveredCells: readonly [number, number][] = []) {
  const liquidMask = new Uint8Array(w * h);
  const coveredMask = new Uint8Array(w * h);
  for (const [x, y] of waterCells) liquidMask[y * w + x] = LIQUID_WATER;
  for (const [x, y] of coveredCells) coveredMask[y * w + x] = 1;
  return { liquidMask, coveredMask };
}

/**
 * Phaser 4.2.1 WebGL `TransformerImage.js` (L115-177) 와 동일한 변환으로
 * 슬라이스 1장이 실제 화면에 차지하는 사각형([left, right] × [top, bottom])을 계산한다.
 */
function renderedQuadBounds(s: WaterReflectionSlice, frameW: number, frameH: number) {
  const displayOriginX = frameW * s.originX;
  const displayOriginY = frameH * s.originY;
  let lx = -displayOriginX + s.cropX;
  let ly = -displayOriginY + s.cropY;
  let fx = 1;
  let fy = 1;
  if (s.flipX) {
    lx += -frameW + displayOriginX * 2;
    fx = -1;
  }
  if (s.flipY) {
    ly += -frameH + displayOriginY * 2;
    fy = -1;
  }
  const sx = s.scaleX * fx;
  const sy = s.scaleY * fy;
  const x0 = s.x + lx * sx;
  const x1 = s.x + (lx + s.cropW) * sx;
  const y0 = s.y + ly * sy;
  const y1 = s.y + (ly + s.cropH) * sy;
  return {
    left: Math.min(x0, x1),
    right: Math.max(x0, x1),
    top: Math.min(y0, y1),
    bottom: Math.max(y0, y1),
  };
}

describe("playSceneWaterFx — 물가 캐릭터 거울상 클리핑·지형·예외 처리", () => {
  const W = 8;
  const H = 8;
  const SIZE = 16;

  it("1칸 폭 가로 개울에서는 실제 렌더 쿼드가 건너편 육지(80px 이하)로 삐져나오지 않고 정확히 66..80 에 놓인다", () => {
    const { liquidMask, coveredMask } = makeMasks(W, H, [[2, 4], [3, 4], [4, 4]]);
    const slices = computeWaterReflectionSlices({
      map: { width: W, height: H },
      size: SIZE,
      liquidMask,
      coveredMask,
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, frameWidth: 24, frameHeight: 32 },
      tick: 0,
    });
    expect(slices).toHaveLength(1);
    const s = slices[0]!;
    expect(s.waterRow).toBe(4);
    expect(s.flipY).toBe(false);
    expect(s.scaleY).toBeLessThan(0);
    const quad = renderedQuadBounds(s, 24, 32);
    expect(quad.top).toBeCloseTo(66, 5);
    expect(quad.bottom).toBeCloseTo(80, 5);
    expect(quad.left).toBeCloseTo(44, 5);
    expect(quad.right).toBeCloseTo(68, 5);
  });

  it("1칸 폭 세로 수로에서는 flipX 여부와 무관하게 실제 렌더 쿼드가 48..64(16px 수로) 안에만 놓인다", () => {
    const { liquidMask, coveredMask } = makeMasks(W, H, [[3, 4], [3, 5]]);
    for (const flipX of [false, true]) {
      const slices = computeWaterReflectionSlices({
        map: { width: W, height: H },
        size: SIZE,
        liquidMask,
        coveredMask,
        player: { x: 3 * SIZE + 8, y: 4 * SIZE, flipX, frameWidth: 24, frameHeight: 32 },
        tick: 0,
      });
      expect(slices).toHaveLength(2);
      for (const s of slices) {
        expect(s.flipX).toBe(false);
        expect(s.cropW).toBe(16);
        const quad = renderedQuadBounds(s, 24, 32);
        expect(quad.left).toBeCloseTo(3 * SIZE, 5);
        expect(quad.right).toBeCloseTo(4 * SIZE, 5);
      }
      expect(renderedQuadBounds(slices[0]!, 24, 32).top).toBeCloseTo(66, 5);
      expect(renderedQuadBounds(slices[0]!, 24, 32).bottom).toBeCloseTo(80, 5);
      expect(renderedQuadBounds(slices[1]!, 24, 32).top).toBeCloseTo(80, 5);
      expect(renderedQuadBounds(slices[1]!, 24, 32).bottom).toBeCloseTo(66 + 32 * 0.82, 5);
    }
  });

  it("물에서 2칸 떨어져 바로 아래(pty+1)가 마른 땅이면 거울상을 띄우지 않는다", () => {
    const { liquidMask, coveredMask } = makeMasks(W, H, [[2, 5], [3, 5], [4, 5]]);
    const slices = computeWaterReflectionSlices({
      map: { width: W, height: H },
      size: SIZE,
      liquidMask,
      coveredMask,
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, frameWidth: 24, frameHeight: 32 },
      tick: 0,
    });
    expect(slices).toEqual([]);
  });

  it("L자 연못 모서리에서는 각 수면 행의 실제 수면 칸 폭에 맞춰 행별로 따로 클리핑된다", () => {
    const { liquidMask, coveredMask } = makeMasks(W, H, [[3, 4], [2, 5], [3, 5]]);
    const slices = computeWaterReflectionSlices({
      map: { width: W, height: H },
      size: SIZE,
      liquidMask,
      coveredMask,
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, frameWidth: 24, frameHeight: 32 },
      tick: 0,
    });
    expect(slices).toHaveLength(2);
    // 행 4는 열 3만 수면(폭 16), 행 5는 열 2~3이 수면이라 왼쪽 4px 포함 폭 20
    expect(slices[0]!.cropW).toBe(16);
    expect(slices[1]!.cropW).toBe(20);
  });

  it("절벽 위에서 아래 단 수면을 내려다볼 때는 반사를 차단하고, 같은 단 고원 호수에서는 들림·depth 를 맞춘다", () => {
    const { liquidMask, coveredMask } = makeMasks(W, H, [[2, 4], [3, 4], [4, 4], [2, 5], [3, 5], [4, 5]]);
    // 절벽(북쪽 행 0..3 = 1단, 남쪽 물 행 4..7 = 0단)
    const cliffLevels = new Array<number>(W * H).fill(0);
    for (let y = 0; y <= 3; y++) for (let x = 0; x < W; x++) cliffLevels[y * W + x] = 1;
    const cliffRelief = { width: W, height: H, levels: cliffLevels, ramps: new Array<number>(W * H).fill(0), style: "sheer" as const };
    const cliffField = reliefLiftField(cliffRelief);
    expect(computeWaterReflectionSlices({
      map: { width: W, height: H, relief: cliffRelief },
      size: SIZE,
      liquidMask,
      coveredMask,
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, frameWidth: 24, frameHeight: 32 },
      tick: 0,
      reliefField: cliffField,
      playerLiftPx: 3 * SIZE,
    })).toEqual([]);

    // 같은 1단 고원 위의 호수(전체 1단 sheer → 들림 48px)
    const plateauLevels = new Array<number>(W * H).fill(1);
    const plateauRelief = { width: W, height: H, levels: plateauLevels, ramps: new Array<number>(W * H).fill(0), style: "sheer" as const };
    const plateauField = reliefLiftField(plateauRelief);
    const slices = computeWaterReflectionSlices({
      map: { width: W, height: H, relief: plateauRelief },
      size: SIZE,
      liquidMask,
      coveredMask,
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, frameWidth: 24, frameHeight: 32 },
      tick: 0,
      reliefField: plateauField,
      playerLiftPx: 3 * SIZE,
    });
    expect(slices.length).toBeGreaterThanOrEqual(1);
    expect(renderedQuadBounds(slices[0]!, 24, 32).top).toBeCloseTo(4 * SIZE - 3 * SIZE + 2, 5);
    expect(slices[0]!.depth).toBe(reliefRowDepth(4, SIZE, RELIEF_LIFTED_SHADOW_DEPTH + 0.01));
  });

  it("다리 위·탈것 탑승·용암에서는 반사를 끄고, 점프 중에는 아래로 밀리며 옅어지고 비바닥 앵커도 보정된다", () => {
    const { liquidMask, coveredMask } = makeMasks(W, H, [[3, 3], [3, 4], [3, 5]], [[3, 3]]);
    // 다리 위(수면 칸 + covered)
    expect(computeWaterReflectionSlices({
      map: { width: W, height: H }, size: SIZE, liquidMask, coveredMask,
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, frameWidth: 24, frameHeight: 32 }, tick: 0,
    })).toEqual([]);

    // 비행선 탑승
    const clean = makeMasks(W, H, [[3, 4], [3, 5]]);
    expect(computeWaterReflectionSlices({
      map: { width: W, height: H }, size: SIZE, ...clean,
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, frameWidth: 24, frameHeight: 32 },
      boardedVehicle: "airship", tick: 0,
    })).toEqual([]);

    // 용암
    const lavaMask = new Uint8Array(W * H);
    lavaMask[4 * W + 3] = LIQUID_LAVA;
    expect(computeWaterReflectionSlices({
      map: { width: W, height: H }, size: SIZE, liquidMask: lavaMask, coveredMask: new Uint8Array(W * H),
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, frameWidth: 24, frameHeight: 32 }, tick: 0,
    })).toEqual([]);

    // 점프(originY = 1.25 → hopLiftPx = 8px)
    const ground = computeWaterReflectionSlices({
      map: { width: W, height: H }, size: SIZE, ...clean,
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, originY: 1, frameWidth: 24, frameHeight: 32 }, tick: 0,
    });
    const hopping = computeWaterReflectionSlices({
      map: { width: W, height: H }, size: SIZE, ...clean,
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, originY: 1.25, frameWidth: 24, frameHeight: 32 }, tick: 0,
    });
    expect(hopping.length).toBeGreaterThanOrEqual(1);
    expect(renderedQuadBounds(hopping[0]!, 24, 32).top).toBeCloseTo(renderedQuadBounds(ground[0]!, 24, 32).top + 8, 5);
    expect(hopping[0]!.alpha).toBeLessThan(ground[0]!.alpha);

    // 저작된 발 앵커가 프레임 바닥 위(baseOrigin.y = 0.75)일 때도 반사 하단이 위로 당겨져 수면에서 내려앉지 않는다
    const raisedAnchor = computeWaterReflectionSlices({
      map: { width: W, height: H }, size: SIZE, ...clean,
      baseOrigin: { x: 0.5, y: 0.75 },
      player: { x: 3 * SIZE + 8, y: 4 * SIZE, originY: 0.75, frameWidth: 24, frameHeight: 32 }, tick: 0,
    });
    expect(raisedAnchor.length).toBeGreaterThanOrEqual(1);
    const raisedBottom = renderedQuadBounds(raisedAnchor[raisedAnchor.length - 1]!, 24, 32).bottom;
    const groundBottom = renderedQuadBounds(ground[ground.length - 1]!, 24, 32).bottom;
    expect(raisedBottom).toBeLessThan(groundBottom);
  });
});
