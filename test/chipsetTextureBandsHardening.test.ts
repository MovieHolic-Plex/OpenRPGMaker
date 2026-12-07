// 대형 타일셋(10,784px → 24,000px+) 분할 텍스처 로더 보강 검증:
// 1) applyRememberedChipsetBands 가 이미 올라간 band 0(source[0]·__BASE)를 보존하고 1번 띠부터 추가한다.
// 2) installLazyTileFrames 가 초장신(24,000px · 72,000칸) 시트에서도 정확한 sourceIndex·띠 내부 좌표로 지연 등록한다.
// 3) textureSunlightArt 가 다중 띠 + 지연 프레임 텍스처에서 tile_N 마스크를 정상 조회한다.
// 4) bakeTilesetTextureBands 가 2048px 초과 이식·투명색 시트를 중간 초대형 캔버스 없이 ≤2048px 띠들에 직접 굽는다.
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  applyRememberedChipsetBands,
  CHIPSET_TEXTURE_MAX_EDGE,
  chipsetBandRects,
  clearRememberedChipsetImages,
  frameOriginForTexture,
  installLazyTileFrames,
  markChipsetTextureKey,
  rememberChipsetImage,
} from "@/assets/chipsetTextureBands";
import { bakeTilesetTextureBands } from "@/assets/tileGraftTexture";
import { textureSunlightArt } from "@/project/sunlightArtCanvas";
import type { TilesetDef } from "@/project/types";
import type Phaser from "phaser";

type FakeCanvas = {
  width: number;
  height: number;
  drawCalls: unknown[][];
  clearCalls: unknown[][];
  getContext: () => {
    imageSmoothingEnabled: boolean;
    drawImage: (...args: unknown[]) => void;
    clearRect: (...args: unknown[]) => void;
    getImageData: (x: number, y: number, w: number, h: number) => { data: Uint8ClampedArray; width: number; height: number };
    putImageData: () => void;
  };
};

function installMockDocument(created: FakeCanvas[]): () => void {
  const prevDoc = (globalThis as { document?: unknown }).document;
  const prevCanvasCtor = (globalThis as { HTMLCanvasElement?: unknown }).HTMLCanvasElement;
  const prevImageCtor = (globalThis as { HTMLImageElement?: unknown }).HTMLImageElement;
  class MockImage {
    width = 0;
    height = 0;
    naturalWidth = 0;
    naturalHeight = 0;
  }
  class MockCanvas implements FakeCanvas {
    width = 0;
    height = 0;
    drawCalls: unknown[][] = [];
    clearCalls: unknown[][] = [];
    getContext() {
      const self = this;
      return {
        imageSmoothingEnabled: true,
        drawImage(...args: unknown[]) { self.drawCalls.push(args); },
        clearRect(...args: unknown[]) { self.clearCalls.push(args); },
        getImageData(_x: number, _y: number, w: number, h: number) {
          const data = new Uint8ClampedArray(w * h * 4);
          for (let i = 0; i < data.length; i += 4) {
            data[i] = 200;
            data[i + 1] = 160;
            data[i + 2] = 120;
            data[i + 3] = 255;
          }
          return { data, width: w, height: h };
        },
        putImageData() {},
      };
    }
  }
  (globalThis as { HTMLCanvasElement?: unknown }).HTMLCanvasElement = MockCanvas;
  (globalThis as { HTMLImageElement?: unknown }).HTMLImageElement = MockImage;
  (globalThis as { document?: unknown }).document = {
    createElement(tag: string) {
      if (tag !== "canvas") throw new Error(`unexpected tag ${tag}`);
      const c = new MockCanvas();
      created.push(c);
      return c;
    },
  };
  return () => {
    clearRememberedChipsetImages();
    if (prevDoc === undefined) delete (globalThis as { document?: unknown }).document;
    else (globalThis as { document?: unknown }).document = prevDoc;
    if (prevCanvasCtor === undefined) delete (globalThis as { HTMLCanvasElement?: unknown }).HTMLCanvasElement;
    else (globalThis as { HTMLCanvasElement?: unknown }).HTMLCanvasElement = prevCanvasCtor;
    if (prevImageCtor === undefined) delete (globalThis as { HTMLImageElement?: unknown }).HTMLImageElement;
    else (globalThis as { HTMLImageElement?: unknown }).HTMLImageElement = prevImageCtor;
  };
}

describe("paged chipset texture loader hardening", () => {
  let restore: (() => void) | null = null;
  afterEach(() => {
    restore?.();
    restore = null;
  });

  it("preserves existing band 0 (source[0] & __BASE) and appends only bands 1..N-1 in applyRememberedChipsetBands", () => {
    const created: FakeCanvas[] = [];
    restore = installMockDocument(created);

    const key = "tex_tall_modern_test";
    markChipsetTextureKey(key, 16);
    const fullImg = { width: 768, height: 10784, naturalWidth: 768, naturalHeight: 10784 } as unknown as HTMLImageElement;
    rememberChipsetImage(key, fullImg);

    const setSource = vi.fn();
    const tex = {
      key,
      source: [{ width: 768, height: 2048 }],
      setSource,
    };
    applyRememberedChipsetBands(tex);

    expect(setSource).toHaveBeenCalledTimes(1);
    const [tailCanvases, startIndex, renew] = setSource.mock.calls[0]!;
    expect(startIndex).toBe(1);
    expect(renew).toBe(true);
    expect(tailCanvases).toHaveLength(5); // 6 bands total (5x2048 + 1x544); band 0 kept in place!
    expect(tailCanvases[4].height).toBe(544);
    expect(created.every((c) => c.height <= CHIPSET_TEXTURE_MAX_EDGE)).toBe(true);
  });

  it("lazily resolves tile_N and quarter frames across a 24,000px (72,000-tile, 12-band) sheet", () => {
    const rects = chipsetBandRects(768, 24000, 16)!;
    expect(rects).toHaveLength(12);
    expect(rects.every((r) => r.height <= CHIPSET_TEXTURE_MAX_EDGE)).toBe(true);

    const frames: Record<string, { sourceIndex: number; x: number; y: number; w: number; h: number }> = {};
    const tex = {
      source: rects.map((r) => ({ width: r.width, height: r.height })),
      frames,
      __oprnBandCols: rects[0]!.columns,
      add(name: string | number, sourceIndex: number, x: number, y: number, w: number, h: number) {
        const f = { sourceIndex, x, y, w, h };
        frames[String(name)] = f;
        return f;
      },
      get(name?: string | number) {
        return frames[String(name)];
      },
      has(name: string) {
        return Boolean(frames[name]);
      },
    };

    installLazyTileFrames(tex, 72000, 16, 48);
    expect(Object.keys(frames)).toHaveLength(0);

    // Tile 65000 lies well past 16,384px (row 1354 -> y=21664 -> band 10, local y=1184)
    expect(tex.has("tile_65000")).toBe(true);
    const f = tex.get("tile_65000") as { sourceIndex: number; x: number; y: number; w: number; h: number };
    const expected = frameOriginForTexture(tex, 65000, 48, 16);
    expect(f).toEqual({ sourceIndex: expected.sourceIndex, x: expected.x, y: expected.y, w: 16, h: 16 });
    expect(f.sourceIndex).toBe(10);
    expect(f.y).toBe(1184);
    expect(tex.has("tile_65000_se")).toBe(true);
  });

  it("resolves sunlight masks on multi-band & lazy-frame textures via texture.get('tile_N')", () => {
    const created: FakeCanvas[] = [];
    restore = installMockDocument(created);

    const bandImg = document.createElement("canvas");
    bandImg.width = 768;
    bandImg.height = 2048;
    const frames: Record<string, { source: { image: CanvasImageSource }; cutX: number; cutY: number }> = {};
    const getSpy = vi.fn((name?: string | number) => {
      if (name === "tile_12345" && !frames[name]) {
        frames[name] = { source: { image: bandImg }, cutX: 32, cutY: 64 };
      }
      return name !== undefined ? frames[String(name)] : undefined;
    });
    const tex = {
      key: "tex_modern_city",
      source: [{ image: bandImg }, { image: bandImg }, { image: bandImg }],
      frames,
      get: getSpy,
    };

    const art = textureSunlightArt(tex, 16, 48);
    expect(art).toBeDefined();
    const mask = art!.tileMask(12345);
    expect(getSpy).toHaveBeenCalledWith("tile_12345");
    expect(mask).toBeInstanceOf(Uint8Array);
    expect(mask!.length).toBe(16); // SUN_ART_RESOLUTION (4) x 4
    expect(mask![0]).toBe(1);
  });

  it("bakes tall (>2048px) grafted + color-keyed tilesets directly into <=2048px bands with zero giant intermediate canvas", () => {
    const created: FakeCanvas[] = [];
    restore = installMockDocument(created);

    const baseCanvas = document.createElement("canvas");
    baseCanvas.width = 768;
    baseCanvas.height = 6144;
    const graftSrc = document.createElement("canvas");
    graftSrc.width = 256;
    graftSrc.height = 256;

    created.length = 0; // Reset tracker before bake!

    const scene = {
      textures: {
        exists: (k: string) => k === "tex_tall_base" || k === "tex_graft_src",
        get: (k: string) => ({
          getSourceImage: () => (k === "tex_tall_base" ? baseCanvas : graftSrc),
        }),
      },
    } as unknown as Phaser.Scene;

    const tileset = {
      id: "ts_tall",
      name: "Tall",
      tileSize: 16,
      tilesPerRow: 48,
      count: 48 * 384, // 6144px tall (3 bands)
      image: { type: "bundled", id: "tex_tall_base" },
      transparentColor: "#ff00ff",
      tileGrafts: [{ targetTile: 48 * 200 + 5, sourceChipset: "tex_graft_src", sourceTile: 3 }],
    } as unknown as TilesetDef;

    const baked = bakeTilesetTextureBands(scene, tileset, "tex_tall_base");
    expect(baked).not.toBeNull();
    expect(baked!.canvases).toHaveLength(3);
    expect(baked!.width).toBe(768);
    expect(baked!.height).toBe(6144);
    // Critical guarantee: NO canvas taller than 2048px was ever created during bake!
    expect(created).toHaveLength(3);
    expect(created.every((c) => c.width <= CHIPSET_TEXTURE_MAX_EDGE && c.height <= CHIPSET_TEXTURE_MAX_EDGE)).toBe(true);
    // Graft at row 200 (y=3200) lands directly inside band 1 (y=2048..4096, localY=1152)
    expect(created[1]!.clearCalls).toEqual([[5 * 16, 200 * 16 - 2048, 16, 16]]);
  });
});
