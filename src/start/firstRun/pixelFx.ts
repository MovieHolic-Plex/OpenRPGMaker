// start/firstRun/pixelFx.ts
// 480×270 단일 픽셀 그리드 전용 16비트 픽셀 VFX 렌더러.
// 뭉개지는 벡터 스트로크·네모 박스 대신 정수 픽셀 단위 포획구·화염구·얼음 결정·지반 충격파·검기를 그린다.

export function drawPixelBall(ctx: CanvasRenderingContext2D, cx: number, cy: number, blinkRed = false, tilt = 0): void {
  const ox = Math.round(cx + tilt);
  const oy = Math.round(cy);
  // 12×12 둥근 픽셀 몬스터볼 (네모 박스 금지 — 모서리 깎은 진성 픽셀 원)
  const rows: readonly [number, number][] = [
    [-3, 6],
    [-4, 8],
    [-5, 10],
    [-6, 12],
    [-6, 12],
    [-6, 12],
    [-6, 12],
    [-6, 12],
    [-6, 12],
    [-5, 10],
    [-4, 8],
    [-3, 6],
  ];
  // 1. 외곽선 (진한 남흑색)
  ctx.fillStyle = "#111827";
  for (let r = 0; r < rows.length; r += 1) {
    const [dx, w] = rows[r]!;
    ctx.fillRect(ox + dx, oy - 6 + r, w, 1);
  }
  // 2. 상단 크림슨 돔 (내부)
  ctx.fillStyle = "#dc2626";
  ctx.fillRect(ox - 3, oy - 5, 6, 1);
  ctx.fillRect(ox - 4, oy - 4, 8, 1);
  ctx.fillRect(ox - 5, oy - 3, 10, 2);
  ctx.fillStyle = "#ef4444";
  ctx.fillRect(ox - 3, oy - 4, 5, 2);
  // 3. 상단 하이라이트 반짝임
  ctx.fillStyle = "#fecaca";
  ctx.fillRect(ox - 3, oy - 4, 2, 1);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(ox - 3, oy - 4, 1, 1);
  // 4. 하단 순백 돔 (내부)
  ctx.fillStyle = "#f8fafc";
  ctx.fillRect(ox - 5, oy + 1, 10, 2);
  ctx.fillRect(ox - 4, oy + 3, 8, 1);
  ctx.fillRect(ox - 3, oy + 4, 6, 1);
  ctx.fillStyle = "#cbd5e1";
  ctx.fillRect(ox - 3, oy + 4, 6, 1);
  ctx.fillRect(ox + 2, oy + 2, 3, 2);
  // 5. 중앙 검은 띠 + 중앙 버튼 (흔들릴 때 붉게 점멸)
  ctx.fillStyle = "#111827";
  ctx.fillRect(ox - 5, oy - 1, 10, 2);
  ctx.fillRect(ox - 2, oy - 2, 4, 4);
  ctx.fillStyle = blinkRed ? "#f87171" : "#ffffff";
  ctx.fillRect(ox - 1, oy - 1, 2, 2);
}

export function drawPixelStar(ctx: CanvasRenderingContext2D, cx: number, cy: number, color = "#fde047"): void {
  const x = Math.round(cx);
  const y = Math.round(cy);
  ctx.fillStyle = "#111827";
  ctx.fillRect(x - 1, y - 3, 3, 7);
  ctx.fillRect(x - 3, y - 1, 7, 3);
  ctx.fillStyle = color;
  ctx.fillRect(x, y - 2, 1, 5);
  ctx.fillRect(x - 2, y, 5, 1);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(x, y, 1, 1);
}

export function drawPixelFireball(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  dirX: number,
  dirY: number,
  t: number,
): void {
  const rx = Math.round(x);
  const ry = Math.round(y);
  const len = Math.hypot(dirX, dirY) || 1;
  const nx = -dirX / len;
  const ny = -dirY / len;

  // 꼬리 불꽃 픽셀 (흔들리는 3단 불길)
  for (let i = 3; i >= 1; i -= 1) {
    const wig = Math.round(Math.sin(t * 28 + i * 1.9) * 2);
    const tx = Math.round(rx + nx * (i * 4 + 2) + ny * wig);
    const ty = Math.round(ry + ny * (i * 4 + 2) - nx * wig);
    const sz = Math.max(2, 6 - i);
    ctx.fillStyle = i === 3 ? "rgba(220, 38, 38, 0.72)" : i === 2 ? "#ea580c" : "#f97316";
    ctx.fillRect(tx - Math.floor(sz / 2), ty - Math.floor(sz / 2), sz, sz);
  }
  // 둥근 픽셀 화염구 헤드 (외곽 붉은색 → 주황 → 노랑 → 흰 코어)
  ctx.fillStyle = "#991b1b";
  ctx.fillRect(rx - 4, ry - 5, 8, 10);
  ctx.fillRect(rx - 5, ry - 4, 10, 8);
  ctx.fillStyle = "#ef4444";
  ctx.fillRect(rx - 3, ry - 4, 6, 8);
  ctx.fillRect(rx - 4, ry - 3, 8, 6);
  ctx.fillStyle = "#fb923c";
  ctx.fillRect(rx - 3, ry - 2, 6, 4);
  ctx.fillRect(rx - 2, ry - 3, 4, 6);
  ctx.fillStyle = "#fef08a";
  ctx.fillRect(rx - 2, ry - 1, 4, 2);
  ctx.fillRect(rx - 1, ry - 2, 2, 4);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(rx - 1, ry - 1, 2, 2);
}

export function drawPixelFrostShard(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  t: number,
): void {
  const rx = Math.round(x);
  const ry = Math.round(y);
  // 뒤쪽 서리 반짝이 꼬리
  ctx.fillStyle = "rgba(186, 230, 253, 0.75)";
  ctx.fillRect(rx + 5, ry - 2 + Math.round(Math.sin(t * 24)), 2, 2);
  ctx.fillRect(rx + 8, ry + 1, 1, 1);
  // 다이아몬드형 얼음 결정 (외곽 남청색 → 시안 → 순백 광채)
  ctx.fillStyle = "#0369a1";
  ctx.fillRect(rx - 4, ry - 1, 9, 3);
  ctx.fillRect(rx - 2, ry - 3, 5, 7);
  ctx.fillRect(rx - 1, ry - 4, 3, 9);
  ctx.fillStyle = "#38bdf8";
  ctx.fillRect(rx - 3, ry, 7, 1);
  ctx.fillRect(rx - 1, ry - 2, 3, 5);
  ctx.fillStyle = "#e0f2fe";
  ctx.fillRect(rx - 1, ry - 1, 3, 3);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(rx, ry, 1, 1);
}

export function drawPixelSlash(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  angle: number,
  p: number,
  color: string,
  radius = 22,
  heavy = false,
): void {
  if (p < 0 || p > 1) return;
  const alpha = p < 0.18 ? 1 : Math.max(0, 1 - (p - 0.18) / 0.82);
  const r = radius + p * (heavy ? 11 : 7);
  const span = heavy ? 2.55 : 2.15;
  const headFrac = Math.min(1, p * 2.5);
  const tailFrac = Math.max(0, (p - 0.2) * 1.25);
  ctx.save();
  ctx.globalAlpha = alpha;
  const steps = heavy ? 22 : 16;
  for (let i = 0; i <= steps; i += 1) {
    const frac = i / steps;
    if (frac > headFrac || frac < tailFrac) continue;
    const a = angle - span * 0.5 + frac * span;
    const bell = Math.sin(frac * Math.PI);
    const thick = Math.max(1, Math.round((heavy ? 4 : 3) * bell));
    const sx = Math.round(cx + Math.cos(a) * r);
    const sy = Math.round(cy + Math.sin(a) * r);
    ctx.fillStyle = color;
    ctx.fillRect(sx - Math.floor(thick / 2), sy - Math.floor(thick / 2), thick + 1, thick + 1);
    const ix = Math.round(cx + Math.cos(a) * (r + 1.5));
    const iy = Math.round(cy + Math.sin(a) * (r + 1.5));
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(ix, iy, Math.max(1, thick - 1), Math.max(1, thick - 1));
  }
  ctx.restore();
}

export function drawPixelHitFlash(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  p: number,
  color = "#fde047",
  heavy = false,
): void {
  if (p < 0 || p > 1) return;
  const rx = Math.round(cx);
  const ry = Math.round(cy);
  ctx.save();

  // 1. 타격 직후 컴팩트 대각 X-코어 섬광 (긴 직교 십자 빔 제거!)
  if (p < 0.45) {
    const fp = p / 0.45;
    const ray = Math.round((heavy ? 10 : 7) + fp * (heavy ? 5 : 3));
    const core = Math.max(2, Math.round((heavy ? 6 : 4) * (1 - fp * 0.5)));
    ctx.globalAlpha = 1 - fp * 0.45;
    ctx.fillStyle = color;
    for (let d = -ray; d <= ray; d += 2) {
      ctx.fillRect(rx + d, ry + d, 2, 2);
      ctx.fillRect(rx + d, ry - d, 2, 2);
    }
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(rx - Math.floor(core / 2), ry - Math.floor(core / 2), core, core);
  }

  // 2. 퍼져 나가는 16비트 픽셀 충격파 파편 링
  const ringR = Math.round((heavy ? 9 : 6) + p * (heavy ? 22 : 14));
  const dots = heavy ? 16 : 12;
  ctx.globalAlpha = Math.max(0, 1 - p);
  for (let i = 0; i < dots; i += 1) {
    const a = (i / dots) * Math.PI * 2 + p * 0.45;
    const px = Math.round(rx + Math.cos(a) * ringR);
    const py = Math.round(ry + Math.sin(a) * ringR);
    ctx.fillStyle = i % 2 === 0 ? "#ffffff" : color;
    ctx.fillRect(px, py, heavy && i % 2 === 0 ? 2 : 1, heavy && i % 2 === 0 ? 2 : 1);
  }
  ctx.restore();
}

export function drawPixelMagicBolt(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  dirX: number,
  dirY: number,
  t: number,
): void {
  const rx = Math.round(x);
  const ry = Math.round(y);
  const len = Math.hypot(dirX, dirY) || 1;
  const nx = -dirX / len;
  const ny = -dirY / len;
  // 꼬리 마법 별빛 입자
  for (let i = 3; i >= 1; i -= 1) {
    const wig = Math.round(Math.sin(t * 26 + i * 2.1) * 2);
    const tx = Math.round(rx + nx * (i * 4 + 2) + ny * wig);
    const ty = Math.round(ry + ny * (i * 4 + 2) - nx * wig);
    ctx.fillStyle = i === 3 ? "rgba(125, 211, 252, 0.7)" : i === 2 ? "#38bdf8" : "#a855f7";
    ctx.fillRect(tx - 1, ty - 1, 2, 2);
  }
  // 마법탄 코어 (진청 테두리 → 시안/보라 → 순백 십자)
  ctx.fillStyle = "#1e3a8a";
  ctx.fillRect(rx - 3, ry - 4, 6, 8);
  ctx.fillRect(rx - 4, ry - 3, 8, 6);
  ctx.fillStyle = "#38bdf8";
  ctx.fillRect(rx - 2, ry - 3, 4, 6);
  ctx.fillRect(rx - 3, ry - 2, 6, 4);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(rx - 1, ry - 2, 2, 4);
  ctx.fillRect(rx - 2, ry - 1, 4, 2);
}

export function drawPixelGroundSlam(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  p: number,
  t = 0,
): void {
  if (p < 0 || p > 1) return;
  const rx = Math.round(cx);
  const ry = Math.round(cy);
  const spread = Math.round(14 + p * 54);
  const fade = p < 0.25 ? 1 : Math.max(0, 1 - (p - 0.25) / 0.75);
  ctx.save();

  // 1. 타격 직후 바닥 백열 코어 폭발 (0 ~ 0.32)
  if (p < 0.34) {
    const fp = p / 0.34;
    const br = Math.round(16 + fp * 22);
    ctx.globalAlpha = 1 - fp * 0.65;
    ctx.fillStyle = "#f97316";
    ctx.fillRect(rx - br, ry - Math.round(br * 0.35), br * 2, Math.round(br * 0.7));
    ctx.fillStyle = "#fef08a";
    ctx.fillRect(rx - Math.round(br * 0.65), ry - Math.round(br * 0.22), Math.round(br * 1.3), Math.round(br * 0.44));
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(rx - Math.round(br * 0.35), ry - 2, Math.round(br * 0.7), 5);
  }

  // 2. 사방으로 갈라지는 6갈래 용암 지반 균열 (픽셀 지그재그)
  ctx.globalAlpha = fade;
  const crackAngles = [-2.85, -2.2, -1.0, -0.3, 0.38, 2.55];
  for (let c = 0; c < crackAngles.length; c += 1) {
    const baseA = crackAngles[c]!;
    const maxLen = Math.min(spread * 0.92, 16 + p * 46);
    let px = rx;
    let py = ry;
    for (let seg = 1; seg <= 6; seg += 1) {
      const step = maxLen / 6;
      const jig = ((c + seg) % 2 === 0 ? 1 : -1) * 2.5;
      const nx = Math.round(rx + Math.cos(baseA) * (seg * step) + Math.sin(baseA) * jig);
      const ny = Math.round(ry + Math.sin(baseA) * (seg * step * 0.48));
      const midX = Math.round((px + nx) / 2);
      const midY = Math.round((py + ny) / 2);
      ctx.fillStyle = "#450a0a";
      ctx.fillRect(midX - 2, midY - 1, 5, 3);
      ctx.fillStyle = seg <= 3 ? "#fef08a" : "#ef4444";
      ctx.fillRect(midX - 1, midY, 3, 1);
      ctx.fillRect(nx - 1, ny, 2, 1);
      px = nx;
      py = ny;
    }
  }

  // 3. 이중 팽창 충격파 링 (외곽 화염 파편 + 내곽 백열 링)
  const pts = 28;
  for (let i = 0; i < pts; i += 1) {
    const a = (i / pts) * Math.PI * 2;
    const px = Math.round(rx + Math.cos(a) * spread);
    const py = Math.round(ry + Math.sin(a) * (spread * 0.44));
    ctx.fillStyle = i % 2 === 0 ? "#dc2626" : "#fb923c";
    ctx.fillRect(px - 2, py - 1, 4, 3);
    if (p < 0.65) {
      ctx.fillStyle = "#fef08a";
      ctx.fillRect(px - 1, py - 1, 2, 1);
    }
    if (p < 0.55) {
      const ir = Math.round(spread * 0.62);
      const ix = Math.round(rx + Math.cos(a) * ir);
      const iy = Math.round(ry + Math.sin(a) * (ir * 0.44));
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(ix, iy, 2, 1);
    }
  }

  // 4. 지면에서 치솟는 3줄기 용암 기둥 + 붉은 번개!
  if (p < 0.78) {
    const gp = p / 0.78;
    drawPixelFirePillar(ctx, rx, ry, gp, 66, t);
    if (p > 0.08) {
      const sideP = (p - 0.08) / 0.7;
      drawPixelFirePillar(ctx, rx - 26, ry + 3, sideP, 46, t + 1.3);
      drawPixelFirePillar(ctx, rx + 24, ry + 2, sideP, 42, t + 2.4);
    }
  }
  if (p < 0.52) {
    drawPixelLightningArc(ctx, rx - 4, ry - 64, rx - 14, ry - 2, Math.floor(t * 18), "#f87171");
    drawPixelLightningArc(ctx, rx + 8, ry - 52, rx + 20, ry + 2, Math.floor(t * 18) + 7, "#fbbf24");
  }

  // 5. 솟구치는 14개 암석·불똥 파편
  for (let i = 0; i < 14; i += 1) {
    const side = ((i - 6.5) / 6.5) * 44;
    const dx = Math.round(rx + side * (0.28 + p * 0.95));
    const arcH = 18 + (i % 4) * 9;
    const dy = Math.round(ry - Math.sin(p * Math.PI) * arcH);
    ctx.fillStyle = i % 3 === 0 ? "#475569" : i % 3 === 1 ? "#fb923c" : "#fef08a";
    const sz = i % 4 === 0 ? 3 : 2;
    ctx.fillRect(dx, dy, sz, sz);
  }
  ctx.restore();
}

export function drawPixelBossSigil(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  rx: number,
  ry: number,
  t: number,
  color = "#ef4444",
): void {
  const ox = Math.round(cx);
  const oy = Math.round(cy);
  const pulse = 0.55 + 0.45 * Math.sin(t * 18);
  ctx.save();
  // 내부 어두운 진홍 마법진 광채
  ctx.fillStyle = `rgba(185, 28, 28, ${(0.18 + pulse * 0.16).toFixed(2)})`;
  ctx.beginPath();
  ctx.ellipse(ox, oy, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();

  // 회전하는 외곽 룬 링 (픽셀 점)
  const dots = 24;
  for (let i = 0; i < dots; i += 1) {
    const a = (i / dots) * Math.PI * 2 + t * 2.2;
    const px = Math.round(ox + Math.cos(a) * rx);
    const py = Math.round(oy + Math.sin(a) * ry);
    ctx.fillStyle = i % 3 === 0 ? "#fef08a" : color;
    ctx.fillRect(px - 1, py - 1, i % 3 === 0 ? 3 : 2, 2);
  }
  // 내곽 육망성/마름모 룬 꼭짓점 6개
  for (let i = 0; i < 6; i += 1) {
    const a1 = (i / 6) * Math.PI * 2 - t * 3.0;
    const a2 = ((i + 2) / 6) * Math.PI * 2 - t * 3.0;
    const x1 = ox + Math.cos(a1) * (rx * 0.72);
    const y1 = oy + Math.sin(a1) * (ry * 0.72);
    const x2 = ox + Math.cos(a2) * (rx * 0.72);
    const y2 = oy + Math.sin(a2) * (ry * 0.72);
    for (let s = 0; s <= 8; s += 1) {
      const f = s / 8;
      ctx.fillStyle = s === 0 ? "#ffffff" : "#fb923c";
      ctx.fillRect(Math.round(x1 + (x2 - x1) * f), Math.round(y1 + (y2 - y1) * f), 1, 1);
    }
  }
  ctx.restore();
}

export function drawPixelBossCleave(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  dirSign: 1 | -1,
  p: number,
  outerColor = "#dc2626",
  midColor = "#fb923c",
  radius = 52,
): void {
  if (p < 0 || p > 1) return;
  const alpha = p < 0.2 ? 1 : Math.max(0, 1 - (p - 0.2) / 0.8);
  const r = radius + p * 14;
  const headFrac = Math.min(1, p * 2.6);
  const tailFrac = Math.max(0, (p - 0.16) * 1.25);
  const baseAngle = dirSign < 0 ? Math.PI : 0;
  const span = 2.55;
  ctx.save();
  ctx.globalAlpha = alpha;
  const steps = 28;
  for (let i = 0; i <= steps; i += 1) {
    const frac = i / steps;
    if (frac > headFrac || frac < tailFrac) continue;
    const a = baseAngle + (dirSign < 0 ? 1 : -1) * (-span * 0.52 + frac * span);
    const bell = Math.sin(frac * Math.PI);
    const w = Math.max(2, Math.round(9 * bell));
    const sx = Math.round(cx + Math.cos(a) * r);
    const sy = Math.round(cy + Math.sin(a) * r * 0.76);
    // 1. 암흑 윤곽
    ctx.fillStyle = "rgba(18, 4, 8, 0.82)";
    ctx.fillRect(sx - Math.floor(w / 2) - 1, sy - Math.floor(w / 2) - 1, w + 3, w + 3);
    // 2. 진홍 외곽 화염
    ctx.fillStyle = outerColor;
    ctx.fillRect(sx - Math.floor(w / 2), sy - Math.floor(w / 2), w + 1, w + 1);
    // 3. 주황-황금 중간 검기
    const mw = Math.max(1, w - 2);
    const mx = Math.round(cx + Math.cos(a) * (r + 2));
    const my = Math.round(cy + Math.sin(a) * (r + 2) * 0.76);
    ctx.fillStyle = midColor;
    ctx.fillRect(mx - Math.floor(mw / 2), my - Math.floor(mw / 2), mw, mw);
    // 4. 순백 칼날 선단
    const ix = Math.round(cx + Math.cos(a) * (r + 4));
    const iy = Math.round(cy + Math.sin(a) * (r + 4) * 0.76);
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(ix - 1, iy - 1, Math.max(1, Math.floor(w * 0.45)), Math.max(1, Math.floor(w * 0.45)));
  }
  ctx.restore();
}

export function drawPixelFirePillar(
  ctx: CanvasRenderingContext2D,
  x: number,
  baseY: number,
  p: number,
  maxH = 82,
  t = 0,
): void {
  if (p < 0 || p > 1) return;
  const rx = Math.round(x);
  const ry = Math.round(baseY);
  const rise = p < 0.18 ? p / 0.18 : 1;
  const shrink = p > 0.62 ? Math.max(0, 1 - (p - 0.62) / 0.38) : 1;
  const h = Math.max(14, Math.round(maxH * rise));
  const maxHalfW = Math.max(4, Math.round(13 * shrink));
  ctx.save();
  ctx.globalAlpha = Math.min(1, shrink * 1.25);

  // 1. 지면 용암 균열 분출구 (동심원/계란후라이 대신 납작하고 날카로운 용암 균열!)
  const bw = Math.round(maxHalfW * 2.5);
  ctx.fillStyle = "#450a0a";
  ctx.fillRect(rx - Math.floor(bw / 2) - 1, ry - 3, bw + 2, 7);
  ctx.fillStyle = "#dc2626";
  ctx.fillRect(rx - Math.floor(bw / 2), ry - 2, bw, 4);
  ctx.fillStyle = "#fb923c";
  ctx.fillRect(rx - Math.floor(bw * 0.34), ry - 1, Math.round(bw * 0.68), 2);
  ctx.fillStyle = "#fef08a";
  ctx.fillRect(rx - Math.floor(bw * 0.18), ry - 1, Math.round(bw * 0.36), 1);

  // 2. 16비트 톱니 테이퍼 화염 기둥 (2px 스캔라인별 불규칙 톱니 파동 + 3갈래 불꽃 혀!)
  for (let dy = 0; dy < h; dy += 2) {
    const frac = dy / h; // 0 = 바닥, 1 = 꼭대기
    const taper = Math.pow(1 - frac, 0.72);
    const wave = Math.sin(frac * 9.5 - t * 18) * 3.2 + Math.cos(frac * 15 - t * 24) * 1.8;
    const serrate = ((Math.floor(dy / 4 + t * 20) % 3) - 1) * (1.8 * (1 - frac * 0.4));
    const hw = Math.max(1, Math.round(maxHalfW * taper + serrate));
    const cx = Math.round(rx + wave * (0.35 + frac * 0.75));
    const py = ry - 2 - dy;

    // 어두운 진홍 윤곽
    ctx.fillStyle = "#7f1d1d";
    ctx.fillRect(cx - hw - 1, py, hw * 2 + 2, 2);
    // 적홍 본체
    ctx.fillStyle = frac > 0.68 ? "#b91c1c" : "#dc2626";
    ctx.fillRect(cx - hw, py, hw * 2, 2);
    // 주황 내곽
    const ow = Math.max(1, Math.round(hw * 0.72));
    if (frac < 0.88) {
      ctx.fillStyle = "#f97316";
      ctx.fillRect(cx - ow, py, ow * 2, 2);
    }
    // 황금 심지
    const yw = Math.max(1, Math.round(hw * 0.44));
    if (frac < 0.72 && hw >= 3) {
      ctx.fillStyle = "#facc15";
      ctx.fillRect(cx - yw, py, yw * 2, 2);
    }
    // 백열 코어 (하단 분출부)
    const ww = Math.max(1, Math.round(hw * 0.22));
    if (frac < 0.42 && hw >= 5) {
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(cx - ww, py, ww * 2, 2);
    }

    // 측면에서 갈라져 치솟는 뾰족한 2차 불꽃 혀(Side Flame Forks)
    if (frac > 0.22 && frac < 0.78 && dy % 10 === 0) {
      const side = ((dy / 10) % 2 === 0 ? 1 : -1);
      const fx = cx + side * (hw + 2);
      ctx.fillStyle = "#dc2626";
      ctx.fillRect(fx, py - 4, 2, 6);
      ctx.fillStyle = "#fb923c";
      ctx.fillRect(fx, py - 2, 1, 3);
    }
  }

  // 3. 상단으로 흩날리는 날카로운 불티 파편 9개
  for (let i = 0; i < 9; i += 1) {
    const prog = ((p * 1.7 + i * 0.14) % 1);
    const spread = (i % 2 === 0 ? 1 : -1) * (4 + (i % 4) * 4 + prog * 11);
    const ex = Math.round(rx + spread);
    const ey = Math.round(ry - 10 - prog * (h + 24));
    ctx.fillStyle = i % 3 === 0 ? "#ffffff" : i % 3 === 1 ? "#fef08a" : "#fb923c";
    ctx.fillRect(ex, ey, i % 3 === 0 ? 2 : 1, i % 2 === 0 ? 3 : 2);
  }
  ctx.restore();
}

export function drawPixelLightningArc(
  ctx: CanvasRenderingContext2D,
  x1: number,
  y1: number,
  x2: number,
  y2: number,
  seed: number,
  color = "#f87171",
): void {
  const segs = 7;
  let px = Math.round(x1);
  let py = Math.round(y1);
  ctx.save();
  for (let i = 1; i <= segs; i += 1) {
    const f = i / segs;
    const hash = Math.sin(seed * 12.9898 + i * 78.233) * 43758.5453;
    const r = hash - Math.floor(hash);
    const jitter = i === segs ? 0 : Math.round((r - 0.5) * 18);
    const nx = Math.round(x1 + (x2 - x1) * f + jitter);
    const ny = Math.round(y1 + (y2 - y1) * f);
    // 계단식 정수 픽셀 선분 보간
    const steps = Math.max(Math.abs(nx - px), Math.abs(ny - py), 1);
    for (let s = 0; s <= steps; s += 2) {
      const bx = Math.round(px + ((nx - px) * s) / steps);
      const by = Math.round(py + ((ny - py) * s) / steps);
      ctx.fillStyle = color;
      ctx.fillRect(bx - 1, by - 1, 3, 3);
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(bx, by, 1, 1);
    }
    px = nx;
    py = ny;
  }
  ctx.restore();
}

export function drawPixelWeaponSwing(
  ctx: CanvasRenderingContext2D,
  hx: number,
  hy: number,
  dirSign: 1 | -1,
  p: number,
  style: "holy" | "greatsword" | "crit" = "holy",
): void {
  if (p < 0 || p > 1) return;
  const cx = Math.round(hx + dirSign * 6);
  const cy = Math.round(hy - 15);
  // 16비트 오버헤드 → 수평·약하향 강타 (-125° → +32°), 바닥에 박히지 않고 보스 흉부를 정확히 관통!
  const ease = 1 - Math.pow(1 - Math.min(1, p * 1.18), 2.8);
  const startA = dirSign > 0 ? -2.2 : Math.PI + 2.2;
  const endA = dirSign > 0 ? 0.56 : Math.PI - 0.56;
  const curA = startA + (endA - startA) * ease;
  const bladeLen = style === "greatsword" ? 36 : style === "crit" ? 38 : 34;
  const bladeMain = style === "crit" ? "#fde047" : style === "greatsword" ? "#fb923c" : "#fef08a";
  const trailColor = style === "crit" ? "#fbbf24" : style === "greatsword" ? "#f97316" : "#fbbf24";
  const alpha = p > 0.78 ? Math.max(0, 1 - (p - 0.78) / 0.22) : 1;

  ctx.save();
  ctx.globalAlpha = alpha;

  // 1. 칼날이 지나간 밀도 높은 부채꼴 면 스미어(Smear Arc — 빗살 줄무늬 제거!)
  const smearSteps = 30;
  for (let s = 0; s < smearSteps; s += 1) {
    const frac = s / smearSteps;
    const a = curA - (endA - startA) * (0.56 * frac);
    const sa = alpha * (1 - frac) * 0.76;
    ctx.globalAlpha = sa;
    for (let r = 8; r <= bladeLen; r += 2) {
      const sx = Math.round(cx + Math.cos(a) * r);
      const sy = Math.round(cy + Math.sin(a) * r);
      ctx.fillStyle = r > bladeLen - 7 ? "#ffffff" : trailColor;
      ctx.fillRect(sx - 1, sy - 1, 3, 3);
    }
  }

  // 2. 도트 대검/성검 본체 — Pass 1(검정 외곽선 전체) → Pass 2(자루·가드·빛나는 검신·순백 날끝) 2루프 분리!
  ctx.globalAlpha = alpha;
  const cos = Math.cos(curA);
  const sin = Math.sin(curA);
  const pxN = -sin;
  const pyN = cos;
  const gx = cx + cos * 7;
  const gy = cy + sin * 7;

  // Pass 1: 외곽선 전체를 먼저 그려 내부 검신이 절대 덮어쓰이지 않게 보장!
  ctx.fillStyle = "#0f172a";
  for (let r = 2; r <= bladeLen; r += 1) {
    const bx = Math.round(cx + cos * r);
    const by = Math.round(cy + sin * r);
    const w = r < 7 ? 3 : r < bladeLen - 5 ? 4 : 2;
    ctx.fillRect(bx - 1, by - 1, w + 2, w + 2);
  }
  for (let g = -5; g <= 5; g += 1) {
    ctx.fillRect(Math.round(gx + pxN * g) - 1, Math.round(gy + pyN * g) - 1, 3, 3);
  }

  // Pass 2: 자루·가드·선명한 검신·순백 칼날 하이라이트!
  for (let r = 2; r <= bladeLen; r += 1) {
    const bx = Math.round(cx + cos * r);
    const by = Math.round(cy + sin * r);
    const w = r < 7 ? 3 : r < bladeLen - 5 ? 4 : 2;
    ctx.fillStyle = r < 6 ? "#92400e" : r === 7 ? "#fbbf24" : r > bladeLen - 7 ? "#ffffff" : bladeMain;
    ctx.fillRect(bx, by, w, w);
    if (r >= 8 && r <= bladeLen - 3) {
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(Math.round(bx + pxN * 1), Math.round(by + pyN * 1), 2, 2);
    }
  }
  ctx.fillStyle = "#facc15";
  for (let g = -5; g <= 5; g += 1) {
    ctx.fillRect(Math.round(gx + pxN * g), Math.round(gy + pyN * g), 2, 2);
  }
  ctx.restore();
}

export function drawHurtVignette(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  strength: number,
): void {
  if (strength <= 0.01) return;
  const a = Math.min(0.68, strength);
  ctx.save();
  // 사방 가장자리 진홍 피격 경고 비네트 + 순간 붉은 플래시
  const g = ctx.createRadialGradient(w * 0.5, h * 0.5, h * 0.24, w * 0.5, h * 0.5, w * 0.64);
  g.addColorStop(0, `rgba(220, 38, 38, ${(a * 0.14).toFixed(2)})`);
  g.addColorStop(0.65, `rgba(185, 28, 28, ${(a * 0.42).toFixed(2)})`);
  g.addColorStop(1, `rgba(127, 29, 29, ${(a * 0.88).toFixed(2)})`);
  ctx.fillStyle = g;
  ctx.fillRect(-10, -10, w + 20, h + 20);
  // 상·하·좌·우 4px 진홍 픽셀 경고 프레임
  ctx.fillStyle = `rgba(239, 68, 68, ${(a * 0.72).toFixed(2)})`;
  ctx.fillRect(0, 0, w, 4);
  ctx.fillRect(0, h - 4, w, 4);
  ctx.fillRect(0, 0, 4, h);
  ctx.fillRect(w - 4, 0, 4, h);
  ctx.restore();
}

export function drawPixelDangerZone(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  rx: number,
  ry: number,
  pulse: number,
): void {
  ctx.save();
  // 도트 픽셀 점선 위험 구역 (부드러운 벡터 원 대신 도트 감성 유지)
  ctx.fillStyle = `rgba(239, 68, 68, ${(0.12 + pulse * 0.14).toFixed(2)})`;
  ctx.beginPath();
  ctx.ellipse(Math.round(cx), Math.round(cy), rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();
  const dots = 28;
  ctx.fillStyle = `rgba(248, 113, 113, ${(0.55 + pulse * 0.42).toFixed(2)})`;
  for (let i = 0; i < dots; i += 1) {
    const a = (i / dots) * Math.PI * 2;
    const dx = Math.round(cx + Math.cos(a) * rx);
    const dy = Math.round(cy + Math.sin(a) * ry);
    ctx.fillRect(dx - 1, dy - 1, 2, 2);
  }
  ctx.restore();
}
