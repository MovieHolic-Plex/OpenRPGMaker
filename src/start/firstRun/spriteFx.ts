// start/firstRun/spriteFx.ts
// OpenRPGMaker 정본 핸드-픽셀 VFX 스프라이트시트(64×64 / 128×128 멀티프레임)와
// 5프레임 상호작용 월드 오브젝트(interactive-props)를 1:1 정수 픽셀로 렌더링하는 공용 로더/렌더러.

const FX_BASE = "/assets/generated/pixel-fx/";
const PROP_BASE = "/assets/harnesses/interactive-props/";

export type FxStripKey =
  | "demonInfernoSky"
  | "monFlamePillar"
  | "darkKnightDoomSky"
  | "guardQuakeRing"
  | "golemPillars"
  | "paladinHolySlash"
  | "paladinExcaliburHit"
  | "demonKnightSlash"
  | "demonKnightX"
  | "thunder"
  | "dragonewtFrost"
  | "mageFireBurst"
  | "flowerStorm"
  | "ghostPossess";

type FxSpec = { readonly file: string; readonly frames: number; readonly fw: number; readonly fh: number };

const FX_SPECS: Record<FxStripKey, FxSpec> = {
  demonInfernoSky: { file: "demon_inferno_sky.png", frames: 12, fw: 128, fh: 128 },
  monFlamePillar: { file: "mon_flame_pillar.png", frames: 10, fw: 64, fh: 64 },
  darkKnightDoomSky: { file: "dark_knight_doom_sky.png", frames: 12, fw: 128, fh: 128 },
  guardQuakeRing: { file: "guard_quake_ring.png", frames: 8, fw: 128, fh: 128 },
  golemPillars: { file: "golem_pal_pillars.png", frames: 10, fw: 64, fh: 64 },
  paladinHolySlash: { file: "paladin_holy_slash.png", frames: 8, fw: 64, fh: 64 },
  paladinExcaliburHit: { file: "paladin_excalibur_hit.png", frames: 10, fw: 64, fh: 64 },
  demonKnightSlash: { file: "demon_knight_slash.png", frames: 8, fw: 64, fh: 64 },
  demonKnightX: { file: "demon_knight_x.png", frames: 10, fw: 64, fh: 64 },
  thunder: { file: "thunder.png", frames: 8, fw: 64, fh: 64 },
  dragonewtFrost: { file: "dragonewt_frost.png", frames: 10, fw: 64, fh: 64 },
  mageFireBurst: { file: "mage_fire_burst.png", frames: 8, fw: 64, fh: 64 },
  flowerStorm: { file: "flower_girl_storm.png", frames: 10, fw: 64, fh: 64 },
  ghostPossess: { file: "ghost_pal_possess.png", frames: 10, fw: 64, fh: 64 },
};

export type PropStripKey =
  | "brazier"
  | "magicPedestal"
  | "crystalCluster"
  | "iceCrystal"
  | "skyAltar"
  | "knightStatue"
  | "sarcophagus"
  | "vending"
  | "plazaLamp"
  | "hauntedMirror"
  | "weepingAngel"
  | "worklamp";

type PropSpec = { readonly file: string; readonly frames: number; readonly fw: number; readonly fh: number };

const PROP_SPECS: Record<PropStripKey, PropSpec> = {
  brazier: { file: "dungeon-brazier.png", frames: 5, fw: 16, fh: 28 },
  magicPedestal: { file: "dungeon-magic-pedestal.png", frames: 5, fw: 16, fh: 32 },
  crystalCluster: { file: "dungeon-crystal-smash.png", frames: 5, fw: 42, fh: 34 },
  iceCrystal: { file: "dungeon-ice-crystal-smash.png", frames: 5, fw: 28, fh: 34 },
  skyAltar: { file: "sky-seal-altar.png", frames: 5, fw: 32, fh: 32 },
  knightStatue: { file: "horror-knight-statue.png", frames: 5, fw: 16, fh: 48 },
  sarcophagus: { file: "dungeon-sarcophagus.png", frames: 5, fw: 24, fh: 32 },
  vending: { file: "modern-vending.png", frames: 5, fw: 32, fh: 48 },
  plazaLamp: { file: "steampunk-plaza-lamp.png", frames: 5, fw: 16, fh: 48 },
  hauntedMirror: { file: "horror-standing-mirror.png", frames: 5, fw: 32, fh: 48 },
  weepingAngel: { file: "horror-weeping-angel.png", frames: 5, fw: 32, fh: 48 },
  worklamp: { file: "horror-worklamp-flicker.png", frames: 5, fw: 16, fh: 32 },
};

const cache = new Map<string, HTMLImageElement>();

function loadImg(url: string): HTMLImageElement | null {
  if (typeof Image === "undefined") return null;
  let img = cache.get(url);
  if (!img) {
    img = new Image();
    img.decoding = "async";
    img.src = url;
    cache.set(url, img);
  }
  return img.complete && img.naturalWidth > 0 ? img : null;
}

const ACTIVE_PRELOAD_FX: readonly FxStripKey[] = [
  "paladinHolySlash",
  "paladinExcaliburHit",
  "demonKnightSlash",
  "demonKnightX",
  "thunder",
  "dragonewtFrost",
  "mageFireBurst",
  "ghostPossess",
];

export function preloadAllSpriteFx(): void {
  for (const key of ACTIVE_PRELOAD_FX) {
    loadImg(`${FX_BASE}${FX_SPECS[key].file}`);
  }
}

export function drawFxStrip(
  ctx: CanvasRenderingContext2D,
  key: FxStripKey,
  cx: number,
  cy: number,
  progress: number,
  flipX = false,
  alpha = 1,
): void {
  if (progress < 0 || progress >= 1) return;
  const spec = FX_SPECS[key];
  const img = loadImg(`${FX_BASE}${spec.file}`);
  if (!img) return;
  const fi = Math.max(0, Math.min(spec.frames - 1, Math.floor(progress * spec.frames)));
  const sx = fi * spec.fw;
  ctx.save();
  ctx.globalAlpha = Math.max(0, Math.min(1, alpha));
  ctx.translate(Math.round(cx), Math.round(cy));
  if (flipX) ctx.scale(-1, 1);
  ctx.drawImage(
    img,
    sx,
    0,
    spec.fw,
    spec.fh,
    -Math.round(spec.fw / 2),
    -Math.round(spec.fh / 2),
    spec.fw,
    spec.fh,
  );
  ctx.restore();
}

export function drawPropStrip(
  ctx: CanvasRenderingContext2D,
  key: PropStripKey,
  x: number,
  bottomY: number,
  frameIdx: number,
  glow?: { color: string; radius: number; offsetY?: number },
): void {
  const spec = PROP_SPECS[key];
  const img = loadImg(`${PROP_BASE}${spec.file}`);
  const rx = Math.round(x);
  const ry = Math.round(bottomY);
  const fi = Math.max(0, Math.min(spec.frames - 1, Math.floor(frameIdx)));

  if (glow) {
    const gy = ry - Math.round(spec.fh * 0.55) + (glow.offsetY ?? 0);
    const g = ctx.createRadialGradient(rx, gy, 2, rx, gy, glow.radius);
    g.addColorStop(0, glow.color);
    g.addColorStop(1, "rgba(0, 0, 0, 0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(rx, gy, glow.radius, 0, Math.PI * 2);
    ctx.fill();
  }

  // 접지 픽셀 그림자
  const shW = Math.min(34, Math.max(12, Math.round(spec.fw * 0.72)));
  ctx.fillStyle = "rgba(0, 0, 0, 0.42)";
  ctx.fillRect(rx - Math.floor(shW / 2), ry - 2, shW, 4);

  if (!img) return;
  ctx.drawImage(
    img,
    fi * spec.fw,
    0,
    spec.fw,
    spec.fh,
    rx - Math.floor(spec.fw / 2),
    ry - spec.fh + 2,
    spec.fw,
    spec.fh,
  );
}
