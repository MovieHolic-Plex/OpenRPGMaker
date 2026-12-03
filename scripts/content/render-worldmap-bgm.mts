// 월드맵 OST 12곡. 악보는 여기가 정본이고, 소리는 src/assets/originalMusic.ts 가 굽는다.
// 실행: node --experimental-strip-types scripts/content/render-worldmap-bgm.mts
// 산출: public/assets/oprn-worldmap-bgm/<slug>.ogg (루프, 경계 무음 없음)
import { spawnSync } from "node:child_process";
import { mkdirSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { renderOriginalMusic, type MusicInstrument, type MusicNote, type MusicScore } from "../../src/assets/originalMusic.ts";

const OUT = path.resolve("public/assets/oprn-worldmap-bgm");
const SCALES = {
  major: [0, 2, 4, 5, 7, 9, 11],
  minor: [0, 2, 3, 5, 7, 8, 10],
  dorian: [0, 2, 3, 5, 7, 9, 10],
  mix: [0, 2, 4, 5, 7, 9, 10],
} as const;
type Scale = keyof typeof SCALES;

const pitch = (root: number, scale: Scale, degree: number): number => {
  const steps = SCALES[scale];
  const wrapped = ((degree % steps.length) + steps.length) % steps.length;
  const oct = Math.floor(degree / steps.length);
  return root + steps[wrapped]! + oct * 12;
};

type Part = { instrument: MusicInstrument; gain: number; pan: number; notes: MusicNote[] };

const line = (
  root: number, scale: Scale, instrument: MusicInstrument, gain: number, pan: number,
  start: number, degrees: readonly number[], step = 1, dur = 0.9, vel = 0.72,
): Part => ({
  instrument, gain, pan,
  notes: degrees.map((degree, index) => ({
    pitch: Math.max(36, Math.min(96, pitch(root, scale, degree))),
    beat: start + index * step,
    duration: dur,
    velocity: vel,
  })),
});

const chords = (root: number, scale: Scale, degrees: readonly number[], gain: number): Part => ({
  instrument: "strings", gain, pan: 0,
  notes: degrees.flatMap((degree, bar) => [0, 2, 4].map((tone) => ({
    pitch: Math.max(36, Math.min(84, pitch(root, scale, degree + tone) - 7)),
    beat: bar * 4,
    duration: 3.8,
    velocity: 0.42,
  }))),
});

const bass = (root: number, scale: Scale, degrees: readonly number[], gain: number): Part => ({
  instrument: "bass", gain, pan: 0,
  notes: degrees.flatMap((degree, bar) => [0, 2].map((beat) => ({
    pitch: Math.max(36, Math.min(55, pitch(root, scale, degree) - 14)),
    beat: bar * 4 + beat,
    duration: 1.4,
    velocity: 0.7,
  }))),
});

const drums = (bars: number, gain: number, vel = 0.45): Part => ({
  instrument: "drum", gain, pan: 0,
  notes: Array.from({ length: bars * 2 }, (_, index) => ({
    pitch: 40,
    beat: index * 2,
    duration: 0.25,
    velocity: index % 2 === 0 ? vel : vel * 0.55,
  })),
});

type Piece = {
  slug: string;
  tempo: number;
  scale: Scale;
  root: number;
  harmony: readonly number[];
  melody: readonly number[];
  lead: MusicInstrument;
  counter?: MusicInstrument;
  drums: boolean;
  drumGain: number;
};

const pieces: readonly Piece[] = [
  { slug: "world-field", tempo: 104, scale: "major", root: 60, lead: "flute", counter: "bell", drums: true, drumGain: 0.28,
    harmony: [0, 0, 4, 4, 5, 5, 3, 3, 0, 0, 4, 4, 5, 5, 3, 0],
    melody: [7, 7, 9, 7, 4, 5, 7, 4, 7, 9, 11, 9, 7, 5, 4, 2, 4, 5, 7, 4, 2, 0, 2, 4, 5, 7, 4, 5, 7, 9, 7, 4] },
  { slug: "world-plains", tempo: 84, scale: "major", root: 67, lead: "piano", drums: false, drumGain: 0,
    harmony: [0, 5, 3, 4, 0, 5, 3, 4, 0, 2, 5, 4, 0, 5, 3, 0],
    melody: [4, 7, 4, 2, 0, 2, 4, 0, 5, 4, 2, 4, 7, 5, 4, 2, 0, 4, 7, 9, 7, 4, 2, 0, 2, 4, 5, 4, 2, 0, 2, 0] },
  { slug: "world-snow", tempo: 76, scale: "minor", root: 69, lead: "bell", counter: "flute", drums: false, drumGain: 0,
    harmony: [0, 5, 2, 6, 0, 5, 3, 6, 0, 5, 2, 6, 0, 3, 5, 0],
    melody: [7, 8, 7, 5, 4, 5, 7, 4, 8, 7, 5, 4, 2, 4, 5, 2, 7, 8, 10, 8, 7, 5, 4, 2, 4, 5, 7, 5, 4, 2, 0, 2] },
  { slug: "world-desert", tempo: 96, scale: "dorian", root: 62, lead: "pluck", counter: "flute", drums: true, drumGain: 0.34,
    harmony: [0, 3, 0, 6, 0, 3, 4, 6, 0, 3, 0, 6, 0, 4, 3, 0],
    melody: [0, 3, 4, 7, 4, 3, 0, 3, 7, 4, 3, 4, 6, 4, 3, 0, 4, 7, 9, 7, 4, 3, 4, 0, 3, 4, 7, 6, 4, 3, 0, 0] },
  { slug: "world-ocean", tempo: 88, scale: "mix", root: 64, lead: "flute", counter: "strings", drums: false, drumGain: 0,
    harmony: [0, 3, 0, 4, 0, 3, 5, 4, 0, 3, 0, 4, 0, 5, 3, 0],
    melody: [4, 7, 4, 2, 0, 2, 4, 7, 9, 7, 4, 2, 4, 2, 0, 2, 7, 9, 7, 4, 2, 4, 7, 4, 2, 0, 2, 4, 2, 0, -1, 0, 0] },
  { slug: "world-sky", tempo: 112, scale: "major", root: 65, lead: "flute", counter: "bell", drums: true, drumGain: 0.22,
    harmony: [0, 4, 5, 2, 0, 4, 5, 2, 3, 4, 0, 4, 5, 2, 4, 0],
    melody: [7, 11, 9, 7, 4, 7, 9, 7, 11, 12, 11, 9, 7, 4, 7, 4, 9, 7, 4, 7, 11, 9, 7, 4, 2, 4, 7, 4, 2, 0, 4, 0] },
  { slug: "world-night", tempo: 72, scale: "minor", root: 57, lead: "piano", counter: "bell", drums: false, drumGain: 0,
    harmony: [0, 3, 5, 2, 0, 3, 5, 6, 0, 3, 5, 2, 0, 5, 3, 0],
    melody: [7, 5, 4, 2, 0, 2, 4, 0, 5, 4, 2, 0, 2, 4, 5, 2, 4, 7, 5, 4, 2, 0, 2, 4, 0, 2, 4, 2, 0, -1, 0, 0] },
  { slug: "world-ruin", tempo: 80, scale: "minor", root: 50, lead: "strings", counter: "piano", drums: true, drumGain: 0.2,
    harmony: [0, 5, 3, 4, 0, 5, 6, 4, 0, 5, 3, 4, 0, 6, 5, 0],
    melody: [0, 3, 5, 3, 0, -1, 0, 3, 7, 5, 3, 0, 3, 5, 3, 0, 5, 7, 5, 3, 0, 3, 5, 0, 3, 0, -2, 0, 3, 0, 0] },
  { slug: "world-ending", tempo: 78, scale: "major", root: 60, lead: "piano", counter: "flute", drums: false, drumGain: 0,
    harmony: [0, 3, 5, 4, 0, 3, 5, 4, 2, 5, 3, 4, 0, 5, 4, 0],
    melody: [4, 7, 9, 7, 4, 2, 4, 0, 5, 4, 2, 4, 7, 4, 2, 0, 2, 4, 7, 4, 2, 0, 2, 4, 0, 4, 2, 0, 2, 4, 0, 0] },
  { slug: "world-home", tempo: 92, scale: "major", root: 67, lead: "flute", counter: "piano", drums: true, drumGain: 0.18,
    harmony: [0, 4, 5, 3, 0, 4, 5, 3, 0, 2, 5, 4, 0, 3, 4, 0],
    melody: [0, 2, 4, 7, 4, 2, 0, 4, 7, 4, 2, 4, 5, 4, 2, 0, 4, 7, 9, 7, 4, 2, 0, 2, 4, 7, 4, 2, 0, 2, 0, 0] },
  { slug: "world-forest", tempo: 98, scale: "minor", root: 64, lead: "flute", counter: "pluck", drums: true, drumGain: 0.24,
    harmony: [0, 5, 2, 6, 0, 5, 3, 6, 0, 5, 2, 6, 0, 3, 5, 0],
    melody: [4, 7, 4, 2, 0, 4, 7, 4, 8, 7, 4, 2, 4, 2, 0, 2, 7, 8, 7, 4, 2, 4, 7, 4, 2, 0, 2, 4, 2, 0, 0, 0] },
  { slug: "world-frontier", tempo: 90, scale: "minor", root: 53, lead: "flute", counter: "strings", drums: true, drumGain: 0.22,
    harmony: [0, 5, 2, 6, 0, 5, 3, 4, 0, 5, 2, 6, 0, 3, 5, 0],
    melody: [7, 5, 4, 7, 4, 2, 0, 4, 5, 4, 2, 0, 2, 4, 5, 2, 4, 7, 5, 4, 2, 0, 2, 0, 4, 2, 0, -1, 0, 2, 0, 0] },
];

const scoreOf = (piece: Piece): MusicScore => {
  const bars = 16;
  // 선율은 2박, 화음 진행은 1마디. 16마디 = 선율 32음.
  const harmony = piece.harmony.slice(0, bars);
  const tracks: Part[] = [
    chords(piece.root, piece.scale, harmony, 0.46),
    bass(piece.root, piece.scale, harmony, 0.62),
    line(piece.root, piece.scale, piece.lead, 0.78, -0.15, 0, piece.melody.slice(0, 32), 2, 1.7, 0.8),
  ];
  if (piece.counter) {
    const echo = piece.melody.slice(0, 32).map((degree) => degree - 2);
    tracks.push(line(piece.root, piece.scale, piece.counter, 0.34, 0.35, 1, echo, 2, 1.2, 0.45));
  }
  if (piece.drums) tracks.push(drums(bars, piece.drumGain));
  return { tempo: piece.tempo, bars, loop: true, tracks };
};

mkdirSync(OUT, { recursive: true });
for (const piece of pieces) {
  const score = scoreOf(piece);
  const notes = score.tracks.reduce((sum, track) => sum + track.notes.length, 0);
  if (score.tracks.length > 5 || notes > 512 || score.tracks.some((track) => track.notes.length > 128)) {
    throw new Error(`${piece.slug}: tracks ${score.tracks.length}, notes ${notes}`);
  }
  const rendered = renderOriginalMusic(score);
  const wav = path.join(tmpdir(), `${piece.slug}.wav`);
  const ogg = path.join(OUT, `${piece.slug}.ogg`);
  writeFileSync(wav, rendered.bytes);
  const encoded = spawnSync("ffmpeg", ["-y", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg], { stdio: "pipe" });
  rmSync(wav, { force: true });
  if (encoded.status !== 0) throw new Error(encoded.stderr.toString());
  console.log(`${piece.slug} ${rendered.durationSeconds.toFixed(1)}s peak ${rendered.peak.toFixed(2)} rms ${rendered.rms.toFixed(3)} notes ${notes}`);
}
