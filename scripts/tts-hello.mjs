// First Sarvam call: text to speech → exports/sarvam-hello.wav
// Usage: node scripts/tts-hello.mjs
import { writeFileSync } from "node:fs";
import { SarvamAIClient } from "sarvamai";

process.loadEnvFile(); // reads SARVAM_API_KEY from .env
const client = new SarvamAIClient({ apiSubscriptionKey: process.env.SARVAM_API_KEY });

const res = await client.textToSpeech.convert({
  text: "Hello from Thumbnail Studio. This is the first Sarvam voiceover test.",
  language_code: "en-IN",
  model: "bulbul:v4-flash",
});

const out = "exports/sarvam-hello.wav";
writeFileSync(out, Buffer.from(res.audios[0], "base64"));
console.log({ request_id: res.request_id, audios: res.audios.length, saved: out });
