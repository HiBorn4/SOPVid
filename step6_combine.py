from moviepy import VideoFileClip, concatenate_videoclips
from pathlib import Path

def combine_video_scenes(folder_path, output_path):
    folder = Path(folder_path)
    scene_files = sorted(folder.glob("scene_*.mp4"))
    clips = [VideoFileClip(str(f)) for f in scene_files]

    final_clip = concatenate_videoclips(clips)
    final_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")

# === Example usage ===
if __name__ == "__main__":
    combine_video_scenes(
        folder_path=r"sop_outputs\DOC_UPLOAD_SOP\video_scenes",
        output_path=r"sop_outputs\DOC_UPLOAD_SOP\doc_upload_final_training_video.mp4"
    )
