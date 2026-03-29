import json
from pathlib import Path
from moviepy import VideoFileClip, TextClip, CompositeVideoClip
from moviepy.video.VideoClip import ImageClip
from moviepy.audio.io.AudioFileClip import AudioFileClip
from nltk.tokenize import sent_tokenize
import nltk

nltk.download("punkt")

def generate_subtitles(text, duration):
    sentences = sent_tokenize(text)
    n = len(sentences)
    if n == 0:
        return []

    per_sentence_duration = duration / n
    return [(sentence.strip(), i * per_sentence_duration, (i + 1) * per_sentence_duration)
            for i, sentence in enumerate(sentences)]

def create_video_scene(image_path, audio_path, subtitles, output_path, resolution=(1280, 720)):
    audio = AudioFileClip(audio_path)
    image = ImageClip(image_path)
    image = image.resized(resolution) 
    image = image.with_duration(audio.duration)
    image = image.with_audio(audio)

    subtitle_clips = [
        TextClip(
            font=r"arial\ARIAL.TTF",
            text=text,
            font_size=40,
            color="white",
            bg_color="black",
            size=(1200, None),
            method="caption"
        ).with_start(start).with_duration(end - start).with_position("bottom")
        for text, start, end in subtitles
    ]

    final = CompositeVideoClip([image, *subtitle_clips])
    final.write_videofile(output_path, fps=24, codec="libx264", audio_codec="aac")

def generate_all_scenes(json_path, output_dir):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    steps = data.get("steps", [])
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for step in steps:
        step_no = step.get("step_no")
        narration = step.get("narration", "").strip()
        audio_path = step.get("audio_path", "").strip()

        # Skip if no valid image with description
        images = step.get("images", [])
        valid_images = [img for img in images if img.get("description", "").strip().upper() != "NA"]
        if not valid_images:
            print(f"⚠️ Skipping Step {step_no}: all image descriptions are 'NA'")
            continue

        image_path = valid_images[0].get("path", "").strip()

        if not narration or not audio_path or not image_path:
            print(f"⚠️ Skipping Step {step_no}: missing narration, image path, or audio path")
            continue

        audio_file = Path(audio_path)
        image_file = Path(image_path)
        output_path = output_dir / f"scene_{step_no:02d}.mp4"

        if not audio_file.exists():
            print(f"⚠️ Audio file not found: {audio_file}")
            continue
        if not image_file.exists():
            print(f"⚠️ Image file not found: {image_file}")
            continue

        print(f"🎬 Rendering video for Step {step_no}...")
        audio = AudioFileClip(str(audio_file))
        subtitles = generate_subtitles(narration, audio.duration)

        create_video_scene(str(image_file), str(audio_file), subtitles, str(output_path))

# === Example usage ===
if __name__ == "__main__":
    generate_all_scenes(
        json_path=r"sop_outputs\DOC_UPLOAD_SOP\DOC_UPLOAD_SOP_structured.json",
        output_dir=r"sop_outputs\DOC_UPLOAD_SOP\video_scenes"
    )
