import os
import json
from PIL import Image

# ================= CONFIG =================

FPS = 30

SPEAKER_DIR = "output_final"
UI_DIR = "ui_frames"
FINAL_DIR = "final_frames"
BACKGROUND_PATH = "backgrounds/bg.png"

TIMELINE_FILE = "output/edit_plan_enhanced.json"

VALID_EXT = (".png", ".jpg", ".jpeg")

OUT_W = 1080
OUT_H = 1920

# PiP settings
PIP_SCALE = 0.55
BOTTOM_PADDING = 30
RIGHT_SHIFT_RATIO = 0.9

# Top-overlay speaker shift
TOP_OVERLAY_SPEAKER_SHIFT_Y = 180

# ========================================

os.makedirs(FINAL_DIR, exist_ok=True)

# ---------- LOAD TIMELINE ----------
with open(TIMELINE_FILE, "r", encoding="utf-8") as f:
    timeline = json.load(f)

# ---------- HELPERS ----------

def get_scene_data(t: float):
    for item in timeline:
        if item["start"] <= t <= item["end"]:
            render = item.get("render") or {}
            mode = render.get("mode", "normal")

            image = item.get("image")
            has_image = image is not None and image.get("use", False) is True
            has_motion = item.get("motion") is not None

            return {
                "mode": mode,
                "has_motion": has_motion,
                "has_image": has_image,
            }

    return {
        "mode": "normal",
        "has_motion": False,
        "has_image": False,
    }


def resize_cover(img, w, h):
    scale = max(w / img.width, h / img.height)
    nw, nh = int(img.width * scale), int(img.height * scale)
    img = img.resize((nw, nh), Image.LANCZOS)

    x = (nw - w) // 2
    y = (nh - h) // 2
    return img.crop((x, y, x + w, y + h))


def make_speaker_pip(speaker):
    target_h = int(OUT_H * PIP_SCALE)
    ratio = target_h / speaker.height
    target_w = int(speaker.width * ratio)
    return speaker.resize((target_w, target_h), Image.LANCZOS)


# ---------- LOAD BACKGROUND ----------
background_master = Image.open(BACKGROUND_PATH).convert("RGBA")

# ---------- PROCESS ----------
frames = sorted(os.listdir(SPEAKER_DIR))

for file in frames:
    if not file.lower().endswith(VALID_EXT):
        continue

    try:
        frame_number = int(file.split("_")[1].split(".")[0])
    except Exception:
        print(f"SKIP | Invalid filename: {file}")
        continue

    timestamp = (frame_number - 1) / FPS
    scene = get_scene_data(timestamp)

    mode = scene["mode"]
    has_image = scene["has_image"]

    speaker_path = os.path.join(SPEAKER_DIR, file)
    ui_path = os.path.join(UI_DIR, file)
    out_path = os.path.join(FINAL_DIR, file)

    speaker = Image.open(speaker_path).convert("RGBA")

    # ============================================================
    # IMAGE PRESENT → FORCE PiP (fullscreen-style behavior)
    # ============================================================
    if has_image and os.path.exists(ui_path):
        ui = Image.open(ui_path).convert("RGBA")
        ui = resize_cover(ui, OUT_W, OUT_H)

        speaker_pip = make_speaker_pip(speaker)

        center_x = (OUT_W - speaker_pip.width) // 2
        right_shift = int(OUT_W * RIGHT_SHIFT_RATIO)

        x = center_x + right_shift
        y = OUT_H - speaker_pip.height - BOTTOM_PADDING
        x = max(0, min(x, OUT_W - speaker_pip.width))

        ui.paste(speaker_pip, (x, y), speaker_pip)
        ui.save(out_path)

        print(f"PIP | {file} | image-present")
        continue

    # ============================================================
    # FULLSCREEN MODE (explicit)
    # ============================================================
    if mode == "fullscreen" and os.path.exists(ui_path):
        ui = Image.open(ui_path).convert("RGBA")
        ui = resize_cover(ui, OUT_W, OUT_H)

        speaker_pip = make_speaker_pip(speaker)

        center_x = (OUT_W - speaker_pip.width) // 2
        right_shift = int(OUT_W * RIGHT_SHIFT_RATIO)

        x = center_x + right_shift
        y = OUT_H - speaker_pip.height - BOTTOM_PADDING
        x = max(0, min(x, OUT_W - speaker_pip.width))

        ui.paste(speaker_pip, (x, y), speaker_pip)
        ui.save(out_path)

        print(f"PIP | {file} | fullscreen")
        continue

    # ============================================================
    # TOP-OVERLAY MODE
    # ============================================================
    if mode == "top-overlay":
        speaker_full = resize_cover(speaker, OUT_W, OUT_H)

        bg = resize_cover(background_master, OUT_W, OUT_H)
        bg.paste(
            speaker_full,
            (0, TOP_OVERLAY_SPEAKER_SHIFT_Y),
            speaker_full
        )
        base = bg

        if os.path.exists(ui_path):
            ui = Image.open(ui_path).convert("RGBA")
            ui = resize_cover(ui, OUT_W, OUT_H)
            base = Image.alpha_composite(base, ui)

        base.save(out_path)
        print(f"TOP | {file}")
        continue

    # ============================================================
    # NORMAL MODE (pure talking head)
    # ============================================================
    speaker_full = resize_cover(speaker, OUT_W, OUT_H)
    bg = resize_cover(background_master, OUT_W, OUT_H)
    bg.paste(speaker_full, (0, 0), speaker_full)
    bg.save(out_path)

    print(f"BG | {file} | normal")

print("\n✅ Final frames ready.")
