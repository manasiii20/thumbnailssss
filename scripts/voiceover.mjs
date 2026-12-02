// Add a Sarvam text-to-speech voiceover to an exported reel.
// Usage: node --env-file=.env scripts/voiceover.mjs <video.mp4> "<script text>"
//          [--speaker ritu_en_reels] [--lang en-IN] [--pace 1] [--out out.mp4]
// The video loops (the exports are seamless loops) until the narration ends.
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, parse } from "node:path";
import { parseArgs } from "node:util";
import { SarvamAIClient } from "sarvamai";

const { values: opts, positionals: [video, ...words] } = parseArgs({
  allowPositionals: true,
  options: {
    speaker: { type: "string", default: "ritu_en_reels" },
    lang: { type: "string", default: "en-IN" },
    pace: { type: "string", default: "1" },
    out: { type: "string" },
  },
});
const text = words.join(" ").trim();
if (!video || !text) {
  console.error('Usage: node --env-file=.env scripts/voiceover.mjs <video.mp4> "<script text>" [--speaker id] [--lang en-IN] [--pace 1] [--out file.mp4]');
  process.exit(1);
}
if (text.length > 2500) throw new Error(`Script is ${text.length} characters; Sarvam allows 2500 per request.`);

const client = new SarvamAIClient({ apiSubscriptionKey: process.env.SARVAM_API_KEY });
const { audios } = await client.textToSpeech.convert({
  text,
  language_code: opts.lang,
  model: "bulbul:v4-flash",
  speaker: opts.speaker,
  pace: Number(opts.pace),
  speech_sample_rate: 48000,
});

const tmp = mkdtempSync(join(tmpdir(), "sarvam-"));
const wav = join(tmp, "voice.wav");
writeFileSync(wav, Buffer.from(audios.join(""), "base64"));

const duration = (file) =>
  Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", file]).toString());
const voice = duration(wav);
const length = Math.max(duration(video), voice);

const { dir, name } = parse(video);
const out = opts.out ?? join(dir, `${name}-voiceover.mp4`);
execFileSync("ffmpeg", [
  "-y", "-v", "error",
  "-stream_loop", "-1", "-i", video,
  "-i", wav,
  "-map", "0:v", "-map", "1:a", "-af", "apad",
  "-t", length.toFixed(3),
  "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
  "-movflags", "+faststart",
  out,
], { stdio: "inherit" });
rmSync(tmp, { recursive: true });

console.log(`voice ${voice.toFixed(2)} s, ${opts.speaker} (${opts.lang}) -> ${out} (${length.toFixed(2)} s)`);
