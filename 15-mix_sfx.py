import json
import subprocess
import os


# ================= CONFIG =================

AUDIO_EVENTS_PATH = "output/resolved_audio_timeline.json"
AUDIO_ASSETS_DIR = "output/audio"
OUTPUT_SFX = "output/sfx.wav"

print("RUNNING FILE:", __file__)
print("AUDIO DIR:", AUDIO_ASSETS_DIR)

# ========================================

def load_events(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    events = load_events(AUDIO_EVENTS_PATH)

    if not events:
        raise RuntimeError("No audio events found")

    inputs = []
    filters = []
    mix_inputs = []

    for i, e in enumerate(events):
        file_path = os.path.join(AUDIO_ASSETS_DIR, e["file"])
        delay_ms = int(e["time"] * 1000)
        volume = e.get("volume", 1.0)

        inputs += ["-i", file_path]

        filters.append(
            f"[{i}:a]adelay={delay_ms}|{delay_ms},volume={volume}[a{i}]"
        )
        mix_inputs.append(f"[a{i}]")

    filter_complex = ";".join(filters) + ";" + "".join(mix_inputs) + \
        f"amix=inputs={len(events)}:normalize=0"

    cmd = [
        "ffmpeg",
        "-y",
        *inputs,
        "-filter_complex", filter_complex,
        OUTPUT_SFX
    ]

    print("Running FFmpeg:")
    print(" ".join(cmd))

    subprocess.run(cmd, check=True)
    print(f"\n✅ SFX mix created: {OUTPUT_SFX}")


if __name__ == "__main__":
    main()
