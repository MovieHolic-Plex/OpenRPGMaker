import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { loadManifest, printRoundStatus, resolveExpectedClips, validateAndSaveVerdict } from './verdict';

const spawnNode = (file: string, argv: string[]): Promise<number> => new Promise((done, reject) => {
  const child = spawn(process.execPath, [resolve('src/harnesses/video-vqa/node', file), ...argv], { stdio: 'inherit', cwd: process.cwd() });
  child.once('error', reject);
  child.once('exit', (code) => done(code ?? 1));
});

export async function run(argv: string[]): Promise<number> {
  const stage = argv[0];
  const option = (name: string) => {
    const i = argv.indexOf(`--${name}`);
    return i >= 0 ? argv[i + 1] : undefined;
  };
  const rest = argv.slice(1);

  if (stage === 'list') {
    const seed = JSON.parse(readFileSync(resolve('harness-data/video-vqa/seed.json'), 'utf8')) as {
      title: string;
      contract: Record<string, unknown>;
      rubric: { total: number; axes: { id: string; label: string; max: number; checks: string[] }[] };
    };
    console.log(`${seed.title}`);
    console.log(`계약: watchedMode=${String(seed.contract.watchedMode)}, segmentSec=${String(seed.contract.segmentSecDefault)}s, requireAllClipsWatched=${String(seed.contract.requireAllClipsWatched)}`);
    for (const axis of seed.rubric.axes) {
      console.log(`- [${axis.max}점] ${axis.id} (${axis.label}): ${axis.checks.join(' · ')}`);
    }
    return 0;
  }

  if (stage === 'record') {
    return spawnNode('record.mjs', rest);
  }

  if (stage === 'clips') {
    const outDir = option('out');
    if (!outDir) throw Error('clips --out <qa/video 폴더>');
    const dir = resolve(outDir);
    const manifest = loadManifest(dir);
    const clips = resolveExpectedClips(dir, manifest);
    console.log(JSON.stringify({ videoDir: dir, clipCount: clips.length, clips }, null, 2));
    return 0;
  }

  if (stage === 'verdict') {
    const outDir = option('out');
    const file = option('file');
    if (!outDir || !file) {
      throw Error('verdict --out <qa/video 폴더> --file <verdict-input.json>');
    }
    const raw = JSON.parse(readFileSync(resolve(file), 'utf8'));
    const saved = validateAndSaveVerdict(resolve(outDir), raw);
    console.log(JSON.stringify({ ok: true, path: saved.path, totalScore: saved.verdict.totalScore, clipsVerified: saved.verdict.clipAudits.length }, null, 2));
    return 0;
  }

  if (stage === 'status') {
    const dir = option('dir');
    if (!dir) throw Error('status --dir <라운드 폴더>');
    printRoundStatus(resolve(dir));
    return 0;
  }

  if (stage === 'report') {
    return spawnNode('report.mjs', rest);
  }

  throw Error('단계: list | record | verdict | status | report');
}
