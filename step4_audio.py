import azure.cognitiveservices.speech as speechsdk
import json
import os
from pathlib import Path
from dotenv import load_dotenv

# === Load Azure TTS credentials ===
load_dotenv()
speech_key = os.getenv("AZURE_SPEECK_API_KEY")
service_region = os.getenv("AZURE_SPEECH_REGION")

speech_config = speechsdk.SpeechConfig(
    subscription=speech_key,
    region=service_region
)
speech_config.speech_synthesis_voice_name = "en-IN-AartiNeural"
speech_config.set_speech_synthesis_output_format(
    speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3
)

# ---- Set Azure Speech TTS Pricing (INR) ----
CHAR_PRICE = 1275.469  # INR per 1M chars (real-time and batch as of today)

def synthesize_to_file(text: str, output_path: str):
    audio_stream = speechsdk.AudioConfig(filename=str(output_path))
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=audio_stream
    )
    result = synthesizer.speak_text_async(text).get()

    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        print(f"✅ Audio saved to: {output_path}")
    else:
        print("❌ Synthesis failed:")
        print(result)

def generate_audio_from_json(json_path: str, output_dir: str):
    # Load the enriched JSON
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    sop_name = data.get("sop_name", "SOP")
    steps = data.get("steps", [])

    total_chars = 0
    total_price = 0.0
    step_count = 0

    for step in steps:
        step_no = step.get("step_no")
        narration = step.get("narration", "").strip()
        if not narration:
            print(f"⚠️ Step {step_no} has no narration.")
            continue

        filename = f"{sop_name}_scene_{step_no:02d}.mp3"
        filepath = output_dir / filename

        print(f"🎤 Generating audio for Step {step_no}...")

        # Count characters and compute price for this step in INR
        char_count = len(narration)
        price = (char_count / 1_000_000) * CHAR_PRICE
        print(f"Step {step_no}: {char_count} chars, Est. Price: ₹{price:.2f} INR")

        total_chars += char_count
        total_price += price
        step_count += 1

        synthesize_to_file(narration, filepath)

        # Update JSON with audio file info
        step["audio_file"] = filename
        step["audio_path"] = str(filepath)

    # Save the updated JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"\n✅ Updated JSON saved with audio file paths: {json_path}")

    # ---- Print overall stats ----
    if step_count > 0:
        avg_price = total_price / step_count
        print(f"\n===== AUDIO GENERATION COST SUMMARY =====")
        print(f"Total Steps with Audio: {step_count}")
        print(f"Total Characters Synthesized: {total_chars}")
        print(f"Total Estimated Price: ₹{total_price:.2f} INR")
        print(f"Average Price per Step: ₹{avg_price:.2f} INR")
        print(f"=========================================")
    else:
        print("No narrations found, so no audio cost.")

# === Example Usage ===
if __name__ == "__main__":
    generate_audio_from_json(
        json_path=r"sop_outputs\DOC_UPLOAD_SOP\DOC_UPLOAD_SOP_structured.json",
        output_dir=r"sop_outputs\DOC_UPLOAD_SOP\audio_narratives"
    )
