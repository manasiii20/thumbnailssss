// Add a Sarvam text-to-speech voiceover to a reel.
//
//   node scripts/voiceover.mjs <video.mp4> <text | text-file> [options]
//
//   --lang     language code (en-IN, hi-IN, mr-IN, ta-IN, ...)   default en-IN
//   --speaker  bulbul:v4-flash voice, e.g. ritu_mr_narration     default: API default
//   --pace     0.5–2.0                                            default 1.0
//   --out      output .mp4                                        default <video>-voiceover-<lang>.mp4
//
// Writes the narration as a .wav next to the output too. If the narration is longer
// than the video, the (seamless) loop repeats until the narration ends; if shorter,
// the audio is padded with silence. The video stream is copied, not re-encoded.
// Needs: SARVAM_API_KEY in .env, ffmpeg + ffprobe on PATH.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { SarvamAIClient } from "sarvamai";

const [video, textArg, ...rest] = process.argv.slice(2);
if (!video || !textArg) {
  console.error("Usage: node scripts/voiceover.mjs <video.mp4> <text | text-file> [--lang mr-IN] [--speaker name] [--pace 1] [--out file.mp4]");
  process.exit(1);
}
const opt = { lang: "en-IN", pace: "1" };
for (let i = 0; i < rest.length; i += 2) opt[rest[i].replace(/^--/, "")] = rest[i + 1];

const text = (existsSync(textArg) ? readFileSync(textArg, "utf8") : textArg).trim();
if (text.length > 2500) throw new Error(`Narration is ${text.length} characters; Sarvam TTS takes up to 2,500 per call.`);

const out = opt.out ?? video.replace(/\.mp4$/i, "") + `-voiceover-${opt.lang}.mp4`;
const wav = out.replace(/\.mp4$/i, "") + ".wav";

process.loadEnvFile();
const client = new SarvamAIClient({ apiSubscriptionKey: process.env.SARVAM_API_KEY });
const res = await client.textToSpeech.convert({
  text,
  language_code: opt.lang,
  model: "bulbul:v4-flash",
  ...(opt.speaker && { speaker: opt.speaker }),
  pace: Number(opt.pace),
  speech_sample_rate: 48000,
});
writeFileSync(wav, Buffer.from(res.audios.join(""), "base64"));

const duration = (f) =>
  Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).toString());
const total = Math.max(duration(video), duration(wav));

execFileSync("ffmpeg", [
  "-y", "-loglevel", "error",
  "-stream_loop", "-1", "-i", video,
  "-i", wav,
  "-filter_complex", "[1:a]apad[a]",
  "-map", "0:v", "-map", "[a]",
  "-t", total.toFixed(3),
  "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
  "-movflags", "+faststart",
  out,
]);

console.log({ request_id: res.request_id, narration: wav, video: out, seconds: Number(total.toFixed(2)) });
