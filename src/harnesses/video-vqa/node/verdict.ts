import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

export interface ClipManifestEntry {
  readonly index: number;
  readonly tag?: string;
  readonly startSec: number;
  readonly endSec: number;
  readonly mp4: string;
  readonly bytes?: number;
  readonly sha256?: string;
}

export interface VideoManifest {
  readonly schema?: string;
  readonly projectDir: string;
  readonly livePath: string;
  readonly liveSha256?: string;
  readonly bootMs?: number | null;
  readonly fullMp4: string;
  readonly totalSec: number;
  readonly segmentSec: number;
  readonly clipCount: number;
  readonly clips: readonly ClipManifestEntry[];
  readonly stills?: Record<string, string>;
  readonly errors?: readonly string[];
}

export interface ClipAuditEntry {
  readonly clip: string;
  readonly sha256: string;
  readonly observations: string;
  readonly defects?: readonly string[];
}

export interface VideoVqaScores {
  readonly uiTypography: number;
  readonly visualsSprites: number;
  readonly combatMenuMotion: number;
  readonly narrativeReliability: number;
}

export interface VideoVqaVerdict {
  readonly schema: 'video-vqa-verdict/1';
  readonly gameId: string;
  readonly title?: string;
  readonly watchedMode: 'direct-mp4';
  readonly auditedAt: string;
  readonly auditor?: string;
  readonly scores: VideoVqaScores;
  readonly totalScore: number;
  readonly clipAudits: readonly ClipAuditEntry[];
  readonly defects: readonly {
    readonly severity: 'P0' | 'P1' | 'P2';
    readonly area: string;
    readonly timestamp?: string;
    readonly summary: string;
  }[];
  readonly notes?: string;
}

function sha256Of(filePath: string): string {
  return createHash('sha256').update(readFileSync(filePath)).digest('hex');
}

export function findManifestPath(videoDir: string): string | null {
  for (const name of ['video-manifest.json', 'manifest.json']) {
    const p = resolve(videoDir, name);
    if (existsSync(p)) return p;
  }
  return null;
}

export function loadManifest(videoDir: string): VideoManifest {
  const manifestPath = findManifestPath(videoDir);
  if (!manifestPath) {
    throw Error(`video-manifest.json / manifest.json not found in ${videoDir}. Run "npm run harness -- video-vqa record ..." first.`);
  }
  return JSON.parse(readFileSync(manifestPath, 'utf8')) as VideoManifest;
}

/**
 * Ensure manifest clips have fresh SHA-256 hashes (also supports legacy R1/R2 video-manifest.json without sha256).
 */
export function resolveExpectedClips(videoDir: string, manifest: VideoManifest): { file: string; path: string; sha256: string }[] {
  return manifest.clips.map((c) => {
    const mp4Path = existsSync(c.mp4) ? c.mp4 : resolve(videoDir, c.mp4.split('/').pop() ?? '');
    if (!existsSync(mp4Path)) throw Error(`Missing recorded MP4 clip: ${mp4Path}`);
    const hash = c.sha256 ?? sha256Of(mp4Path);
    const file = mp4Path.split('/').pop() ?? mp4Path;
    return { file, path: mp4Path, sha256: hash };
  });
}

export function validateAndSaveVerdict(videoDir: string, rawInput: unknown): { path: string; verdict: VideoVqaVerdict } {
  const manifest = loadManifest(videoDir);
  const expectedClips = resolveExpectedClips(videoDir, manifest);
  if (expectedClips.length === 0) throw Error(`No MP4 clips in ${videoDir}`);

  const obj = rawInput as Record<string, unknown>;
  if (!obj || typeof obj !== 'object') throw Error('Verdict JSON must be an object.');
  if (obj.watchedMode !== 'direct-mp4') {
    throw Error(`Invalid watchedMode "${String(obj.watchedMode)}": video-vqa REQUIRES watchedMode === "direct-mp4" (contact-sheet-only grading is forbidden).`);
  }

  const rawScores = obj.scores as Record<string, unknown> | undefined;
  const axes = ['uiTypography', 'visualsSprites', 'combatMenuMotion', 'narrativeReliability'] as const;
  const scores: Record<string, number> = {};
  let totalScore = 0;
  for (const axis of axes) {
    const v = Number(rawScores?.[axis]);
    if (!Number.isFinite(v) || v < 0 || v > 25) {
      throw Error(`scores.${axis} must be a number in [0, 25], got ${String(rawScores?.[axis])}`);
    }
    scores[axis] = Math.round(v * 10) / 10;
    totalScore += scores[axis]!;
  }
  totalScore = Math.round(totalScore * 10) / 10;

  const rawAudits = Array.isArray(obj.clipAudits) ? (obj.clipAudits as Record<string, unknown>[]) : [];
  if (rawAudits.length < expectedClips.length) {
    throw Error(`Incomplete MP4 audit: expected all ${expectedClips.length} clips watched, got ${rawAudits.length}.`);
  }

  const clipAudits: ClipAuditEntry[] = [];
  for (const exp of expectedClips) {
    const hit = rawAudits.find((a) => {
      const name = String(a?.clip ?? '').split('/').pop();
      return name === exp.file;
    });
    if (!hit) throw Error(`Missing direct-MP4 audit for clip "${exp.file}". Watch EVERY 10s MP4 clip directly via read_file.`);
    const givenHash = String(hit.sha256 ?? '').trim().toLowerCase();
    if (givenHash !== exp.sha256.toLowerCase()) {
      throw Error(`SHA-256 mismatch for "${exp.file}": got "${givenHash}", expected "${exp.sha256}".`);
    }
    const observations = String(hit.observations ?? '').trim();
    if (observations.length < 15) {
      throw Error(`Clip "${exp.file}" observations too short (${observations.length} chars) — record real timestamped findings from watching the MP4.`);
    }
    const defects = Array.isArray(hit.defects) ? hit.defects.map(String).filter(Boolean) : undefined;
    clipAudits.push({
      clip: exp.file,
      sha256: exp.sha256,
      observations,
      ...(defects?.length ? { defects } : {}),
    });
  }

  const defects = Array.isArray(obj.defects)
    ? (obj.defects as Record<string, unknown>[]).map((d) => ({
        severity: (d.severity === 'P0' || d.severity === 'P1' || d.severity === 'P2' ? d.severity : 'P1') as 'P0' | 'P1' | 'P2',
        area: String(d.area ?? 'general'),
        ...(d.timestamp ? { timestamp: String(d.timestamp) } : {}),
        summary: String(d.summary ?? ''),
      })).filter((d) => d.summary.length > 0)
    : [];

  const verdict: VideoVqaVerdict = {
    schema: 'video-vqa-verdict/1',
    gameId: String(obj.gameId ?? videoDir.split('/').slice(-3)[0] ?? 'game'),
    ...(obj.title ? { title: String(obj.title) } : {}),
    watchedMode: 'direct-mp4',
    auditedAt: new Date().toISOString(),
    ...(obj.auditor ? { auditor: String(obj.auditor) } : {}),
    scores: scores as unknown as VideoVqaScores,
    totalScore,
    clipAudits,
    defects,
    ...(obj.notes ? { notes: String(obj.notes) } : {}),
  };

  const outPath = resolve(videoDir, 'verdict.json');
  writeFileSync(outPath, JSON.stringify(verdict, null, 2));
  return { path: outPath, verdict };
}

export function printRoundStatus(roundDir: string): void {
  if (!existsSync(roundDir)) throw Error(`Round directory not found: ${roundDir}`);
  const entries = readdirSync(roundDir).sort();
  console.log('GAME\tCLIPS\tMODE\tSCORE\tUI\tVIS\tCBT\tREL\tP0\tP1\tBATTLE');
  let count = 0;
  let scoreSum = 0;
  for (const name of entries) {
    const videoDir = resolve(roundDir, name, 'qa', 'video');
    const manifestPath = findManifestPath(videoDir);
    if (!manifestPath) continue;
    const manifest = JSON.parse(readFileSync(manifestPath, 'utf8')) as VideoManifest;
    const verdictPath = resolve(videoDir, 'verdict.json');
    const hasBattle = Boolean(manifest.stills?.battle && existsSync(manifest.stills.battle));
    if (existsSync(verdictPath)) {
      const v = JSON.parse(readFileSync(verdictPath, 'utf8')) as VideoVqaVerdict;
      const p0 = v.defects.filter((d) => d.severity === 'P0').length;
      const p1 = v.defects.filter((d) => d.severity === 'P1').length;
      console.log(`${name}\t${manifest.clips.length}\t${v.watchedMode}\t${v.totalScore}\t${v.scores.uiTypography}\t${v.scores.visualsSprites}\t${v.scores.combatMenuMotion}\t${v.scores.narrativeReliability}\t${p0}\t${p1}\t${hasBattle ? 'YES' : 'NO'}`);
      count += 1;
      scoreSum += v.totalScore;
    } else {
      console.log(`${name}\t${manifest.clips.length}\tpending\t—\t—\t—\t—\t—\t—\t—\t${hasBattle ? 'YES' : 'NO'}`);
    }
  }
  if (count > 0) {
    console.log(`AVG(${count})\t—\tdirect-mp4\t${(scoreSum / count).toFixed(1)}`);
  }
}
