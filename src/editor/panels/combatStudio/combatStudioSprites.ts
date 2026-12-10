// editor/panels/combatStudio/combatStudioSprites.ts
// 전투 스튜디오 전용 2D 픽셀아트 캔버스 로더 (EasyRPG 8비트 컬러키 투명 처리 포함).

const spriteCache = new Map<string, Promise<CanvasImageSource | null>>();

export const CS_SPRITE_URLS = {
  actor1: "/assets/easyrpg/charset/Actor1.png",
  monster1: "/assets/easyrpg/charset/Monster1.png",
  monster2: "/assets/easyrpg/charset/Monster2.png",
  people1: "/assets/generated/charsets/FantasyPeople1.png",
  undeadBoss: "/assets/generated/boss-charsets/UndeadBoss1.png",
  fantasyBoss: "/assets/generated/boss-charsets/FantasyBoss1.png",
} as const;

export function loadCombatStudioSheet(url: string, colorKey = false): Promise<CanvasImageSource | null> {
  const cacheKey = `${url}::${colorKey ? "ck" : "raw"}`;
  const hit = spriteCache.get(cacheKey);
  if (hit) return hit;

  const job = new Promise<CanvasImageSource | null>((resolve) => {
    if (typeof Image === "undefined") {
      resolve(null);
      return;
    }
    let settled = false;
    const finish = (val: CanvasImageSource | null): void => {
      if (settled) return;
      settled = true;
      resolve(val);
    };
    const timer = globalThis.setTimeout(() => finish(null), 2500);
    const img = new Image();
    img.decoding = "async";
    img.onload = () => {
      globalThis.clearTimeout(timer);
      if (!colorKey || typeof document === "undefined") {
        finish(img);
        return;
      }
      try {
        const oc = document.createElement("canvas");
        oc.width = img.naturalWidth || img.width;
        oc.height = img.naturalHeight || img.height;
        const octx = oc.getContext("2d");
        if (!octx) {
          finish(img);
          return;
        }
        octx.drawImage(img, 0, 0);
        const imageData = octx.getImageData(0, 0, oc.width, oc.height);
        const d = imageData.data;
        const kr = d[0] ?? 0;
        const kg = d[1] ?? 0;
        const kb = d[2] ?? 0;
        const ka = d[3] ?? 0;
        if (ka > 0) {
          for (let i = 0; i < d.length; i += 4) {
            if (
              Math.abs((d[i] ?? 0) - kr) <= 2 &&
              Math.abs((d[i + 1] ?? 0) - kg) <= 2 &&
              Math.abs((d[i + 2] ?? 0) - kb) <= 2
            ) {
              d[i + 3] = 0;
            }
          }
          octx.putImageData(imageData, 0, 0);
        }
        finish(oc);
      } catch {
        finish(img);
      }
    };
    img.onerror = () => {
      globalThis.clearTimeout(timer);
      finish(null);
    };
    img.src = url;
  });

  spriteCache.set(cacheKey, job);
  return job;
}

export function drawStudioTileGrid(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  step = 28,
  _bg = "#1e3129",
  _line = "#263c33",
): void {
  const cols = Math.ceil(w / step);
  const rows = Math.ceil(h / step);
  for (let r = 0; r < rows; r += 1) {
    for (let c = 0; c < cols; c += 1) {
      const px = c * step;
      const py = r * step;
      const checker = (c + r) % 2 === 0;
      const variation = (c * 31 + r * 17) % 5 === 0;
      ctx.fillStyle = variation ? "#273e34" : checker ? "#1e3129" : "#22372e";
      ctx.fillRect(px, py, step, step);
      ctx.fillStyle = "rgba(255, 255, 255, 0.035)";
      ctx.fillRect(px + 1, py + 1, step - 2, 1);
      ctx.fillStyle = "rgba(10, 18, 15, 0.32)";
      ctx.fillRect(px, py + step - 1, step, 1);
      ctx.fillRect(px + step - 1, py, 1, step);
    }
  }
}

export function drawCharsetCell(
  ctx: CanvasRenderingContext2D,
  sheet: CanvasImageSource | null,
  slotIndex: number,
  dirRow: 0 | 1 | 2 | 3,
  patternCol: 0 | 1 | 2,
  dx: number,
  dy: number,
  scale: number,
  cellW = 24,
  cellH = 32,
): void {
  if (!sheet) return;
  ctx.imageSmoothingEnabled = false;
  const blockCol = slotIndex % 4;
  const blockRow = Math.floor(slotIndex / 4);
  const sx = (blockCol * 3 + patternCol) * cellW;
  const sy = (blockRow * 4 + dirRow) * cellH;
  ctx.drawImage(
    sheet,
    sx,
    sy,
    cellW,
    cellH,
    Math.round(dx),
    Math.round(dy),
    Math.round(cellW * scale),
    Math.round(cellH * scale),
  );
}
