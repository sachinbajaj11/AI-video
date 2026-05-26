import json
import os

# ================= CONFIG =================

EDIT_PLAN_IN = "output/edit_plan_enhanced.json"
EDIT_PLAN_OUT = "output/edit_plan_with_audio.json"
AUDIO_MAP_PATH = "output/audios.json"

# Default audio event per motion type
DEFAULT_MOTION_AUDIO_EVENT = {
    "counter": "entrance",
    "highlight": "entrance",
    "icon": "entrance",
    "chart": "main"
}

# Image audio → reuse chart.main (image.wav)
IMAGE_AUDIO_MOTION_TYPE = "chart"
IMAGE_AUDIO_EVENT = "main"

# ========================================

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    if not os.path.exists(EDIT_PLAN_IN):
        raise FileNotFoundError(EDIT_PLAN_IN)

    if not os.path.exists(AUDIO_MAP_PATH):
        raise FileNotFoundError(AUDIO_MAP_PATH)

    timeline = load_json(EDIT_PLAN_IN)
    audio_map = load_json(AUDIO_MAP_PATH)

    injected_motion = 0
    injected_image = 0

    for scene in timeline:
        motion = scene.get("motion")
        image = scene.get("image")

        # ===============================
        # 1️⃣ MOTION-BASED AUDIO
        # ===============================
        if motion and isinstance(motion, dict):
            motion_type = motion.get("type")

            if motion_type and "audio" not in motion:
                event = DEFAULT_MOTION_AUDIO_EVENT.get(motion_type)

                if (
                    event
                    and motion_type in audio_map
                    and event in audio_map[motion_type]
                ):
                    motion["audio"] = {"event": event}
                    injected_motion += 1

            # IMPORTANT: do NOT continue — image may also exist later
            # (but in your current data, motion+image never overlap)

        # ===============================
        # 2️⃣ IMAGE-BASED AUDIO (NO MOTION)
        # ===============================
        if (
            not motion
            and image
            and isinstance(image, dict)
            and image.get("use") is True
            and "audio" not in scene
        ):
            if (
                IMAGE_AUDIO_MOTION_TYPE in audio_map
                and IMAGE_AUDIO_EVENT in audio_map[IMAGE_AUDIO_MOTION_TYPE]
            ):
                scene["audio"] = {
                    "type": IMAGE_AUDIO_MOTION_TYPE,
                    "event": IMAGE_AUDIO_EVENT
                }
                injected_image += 1

    with open(EDIT_PLAN_OUT, "w", encoding="utf-8") as f:
        json.dump(timeline, f, indent=2)

    print("\n✅ Audio injection complete")
    print(f"🎵 Motion audio injected: {injected_motion}")
    print(f"🖼️ Image audio injected: {injected_image}")
    print(f"📄 Output file: {EDIT_PLAN_OUT}")


if __name__ == "__main__":
    main()
