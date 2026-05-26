import json
import os
import subprocess

# -------- PATHS --------
INPUT_VIDEO = "input/video.mp4"
DIVIDER_JSON = "output/Divider.json"
OUTPUT_DIR = "output/video"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------- LOAD CLIPS --------
with open(DIVIDER_JSON, "r", encoding="utf-8") as f:
    clips = json.load(f)

# -------- PROCESS EACH CLIP --------
for idx, clip in enumerate(clips, start=1):
    start = clip["start_time"]
    end = clip["end_time"]
    duration = end - start

    output_path = os.path.join(OUTPUT_DIR, f"clip_{idx}.mp4")

    cmd = [
        "ffmpeg",
        "-y",
        "-ss", str(start),
        "-t", str(duration),
        "-i", INPUT_VIDEO,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
        "-af", "loudnorm",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-movflags", "+faststart",
        output_path
    ]

    print(f"Creating {output_path}")
    subprocess.run(cmd, check=True)

print("All clips generated successfully.")
