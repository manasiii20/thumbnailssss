// First Sarvam text-to-speech call: writes exports/sarvam-hello.wav
// Run: node --env-file=.env scripts/sarvam-tts.mjs
import { writeFileSync } from "node:fs";
import { SarvamAIClient } from "sarvamai";

const client = new SarvamAIClient({ apiSubscriptionKey: process.env.SARVAM_API_KEY });

const response = await client.textToSpeech.convert({
  text: "Hitachi and Bosch. One shared vision for smarter mobility.",
  language_code: "en-IN",
  model: "bulbul:v4-flash",
  speaker: "ritu_en_reels",
});

const audio = Buffer.from(response.audios.join(""), "base64");
writeFileSync("exports/sarvam-hello.wav", audio);
console.log(`request_id: ${response.request_id}`);
console.log(`saved exports/sarvam-hello.wav (${audio.length} bytes)`);
