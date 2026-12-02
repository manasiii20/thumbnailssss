// First Sarvam text-to-speech call: writes exports/sarvam-hello-hi.wav (Hindi)
// Run: node --env-file=.env scripts/sarvam-tts.mjs
import { writeFileSync } from "node:fs";
import { SarvamAIClient } from "sarvamai";

const client = new SarvamAIClient({ apiSubscriptionKey: process.env.SARVAM_API_KEY });

const response = await client.textToSpeech.convert({
  text: "हिताची और बॉश। स्मार्ट मोबिलिटी के लिए एक साझा सोच।",
  language_code: "hi-IN",
  model: "bulbul:v4-flash",
  speaker: "ritu_hi_reels",
});

const audio = Buffer.from(response.audios.join(""), "base64");
writeFileSync("exports/sarvam-hello-hi.wav", audio);
console.log(`request_id: ${response.request_id}`);
console.log(`saved exports/sarvam-hello-hi.wav (${audio.length} bytes)`);
