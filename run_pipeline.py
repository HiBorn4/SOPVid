"""
SOPVid - Full Pipeline Runner
Usage: python run_pipeline.py --sop "path/to/your_sop.pdf"
"""

import argparse
import sys
from pathlib import Path

from step1_extract import main as step1
from step2_describe import add_image_description
from step3_narrate import generate_and_update_narratives
from step4_audio import generate_audio_from_json
from step5_video import generate_all_scenes
from step6_combine import combine_video_scenes


def run(sop_path: str):
    sop = Path(sop_path)
    if not sop.exists():
        print(f"ERROR: SOP file not found: {sop_path}")
        sys.exit(1)

    sop_name = sop.stem.strip().replace(" ", "_").replace("-", "_")
    base_dir   = Path("sop_outputs") / sop_name
    image_dir  = base_dir / "images"
    audio_dir  = base_dir / "audio_narratives"
    video_dir  = base_dir / "video_scenes"
    final_out  = base_dir / f"{sop_name}_final_video.mp4"
    json_path  = base_dir / f"{sop_name}_structured.json"

    print(f"\n{'='*60}")
    print(f"  SOPVid Pipeline  |  {sop.name}")
    print(f"{'='*60}\n")

    print("[1/6] Extracting text and images from PDF...")
    step1(str(sop))

    print("\n[2/6] Describing images with GPT-4o mini (vision)...")
    add_image_description(str(image_dir), str(json_path))

    print("\n[3/6] Generating spoken narrations per step...")
    generate_and_update_narratives(str(json_path))

    print("\n[4/6] Synthesizing audio with Azure TTS...")
    generate_audio_from_json(str(json_path), str(audio_dir))

    print("\n[5/6] Rendering video scenes...")
    generate_all_scenes(str(json_path), str(video_dir))

    print("\n[6/6] Combining all scenes into final video...")
    combine_video_scenes(str(video_dir), str(final_out))

    print(f"\n{'='*60}")
    print(f"  Done!  Final video: {final_out}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SOPVid - SOP to Training Video Pipeline")
    parser.add_argument("--sop", required=True, help="Path to the input SOP PDF file")
    args = parser.parse_args()
    run(args.sop)
