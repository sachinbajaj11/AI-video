import json

# ================= CONFIG =================

EDIT_PLAN_PATH = "output/edit_plan_with_audio.json"
AUDIO_MAP_PATH = "output/audios.json"
OUTPUT_AUDIO_TIMELINE = "output/resolved_audio_timeline.json"

# ========================================


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def resolve_audio_timeline(edit_plan, audio_map):
    events = []

    for scene in edit_plan:

        sentence_id = scene.get("sentence_id")

        motion = scene.get("motion")
        image = scene.get("image")

        # --------------------------------------------------
        # Determine Correct Start Time
        # --------------------------------------------------

        if motion and motion.get("start_motion") is not None:
            base_time = motion["start_motion"]

        elif image and image.get("start_image") is not None:
            base_time = image["start_image"]

        else:
            base_time = scene.get("start", 0)

        # ===============================
        # 1️⃣ MOTION AUDIO
        # ===============================
        if motion and "audio" in motion:
            motion_type = motion["type"]
            event = motion["audio"]["event"]

            audio_def = audio_map[motion_type][event]

            events.append({
                "time": round(base_time + audio_def.get("offset", 0), 3),
                "file": audio_def["file"],
                "volume": audio_def.get("volume", 1.0),
                "source": "motion",
                "motion_type": motion_type,
                "event": event,
                "sentence_id": sentence_id
            })

        # ===============================
        # 2️⃣ IMAGE / SCENE AUDIO
        # ===============================
        scene_audio = scene.get("audio")
        if scene_audio:
            audio_type = scene_audio["type"]
            event = scene_audio["event"]

            audio_def = audio_map[audio_type][event]

            events.append({
                "time": round(base_time + audio_def.get("offset", 0), 3),
                "file": audio_def["file"],
                "volume": audio_def.get("volume", 1.0),
                "source": "image",
                "motion_type": audio_type,
                "event": event,
                "sentence_id": sentence_id
            })

    return sorted(events, key=lambda x: x["time"])


def main():
    edit_plan = load_json(EDIT_PLAN_PATH)
    audio_map = load_json(AUDIO_MAP_PATH)

    resolved = resolve_audio_timeline(edit_plan, audio_map)

    with open(OUTPUT_AUDIO_TIMELINE, "w", encoding="utf-8") as f:
        json.dump(resolved, f, indent=2)

    print(f"\n✅ Audio timeline resolved")
    print(f"🔊 Total audio events: {len(resolved)}")
    print(f"📄 Output: {OUTPUT_AUDIO_TIMELINE}")


if __name__ == "__main__":
    main()
