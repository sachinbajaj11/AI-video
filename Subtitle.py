import json
from pathlib import Path

# ---------------- FILE PATHS ----------------
WORD_TIMES = "output/word_timestamps.json"
WORD_STYLES = "output/word_styles.json"
EDIT_PLAN = "output/edit_plan.json"
ASS_FILE = "output/subtitles.ass"

# ---------------- LOAD DATA ----------------
with open(WORD_TIMES, "r", encoding="utf-8") as f:
    words = json.load(f)

with open(WORD_STYLES, "r", encoding="utf-8") as f:
    styles = {w["word"].lower(): w for w in json.load(f)}

with open(EDIT_PLAN, "r", encoding="utf-8") as f:
    edit_plan = json.load(f)

# ---------------- IMAGE RANGES ----------------
IMAGE_TIME_PADDING = 0.15  # seconds

IMAGE_RANGES = []

for scene in edit_plan:
    image = scene.get("image")

    if isinstance(image, dict) and image.get("use") is True:
        IMAGE_RANGES.append((
            scene["start"] - IMAGE_TIME_PADDING,
            scene["end"] + IMAGE_TIME_PADDING
        ))

def is_during_image(start, end):
    for s, e in IMAGE_RANGES:
        if start < e and end > s:
            return True
    return False

# ---------------- ASS HELPERS ----------------
def ass_time(t):
    if t < 0:
        t = 0
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    cs = int((t - int(t)) * 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"

def ass_color(color):
    mapping = {
        "white": "&H00FFFFFF",
        "yellow": "&H0000FFFF",
        "red": "&H000000FF",
        "cyan": "&H00FFFF00",
        "green": "&H0000FF00",
        "black": "&H00000000"
    }
    return mapping.get(color, "&H00FFFFFF")

# ---------------- ASS HEADER ----------------
lines = [
    "[Script Info]",
    "Title: AI Image-Aware Subtitles",
    "ScriptType: v4.00+",
    "WrapStyle: 2",
    "PlayResX: 1080",
    "PlayResY: 1920",
    "",
    "[V4+ Styles]",
    "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,"
    "Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,"
    "Alignment,MarginL,MarginR,MarginV,Encoding",

    # Bottom subtitles (default)
    "Style: Bottom,Arial Black,90,&H00FFFFFF,&H00000000,&H64000000,&H64000000,"
    "-1,0,0,0,100,100,0,0,1,3,2,2,40,40,120,1",

    # Center subtitles (during images)
    "Style: Center,Arial Black,90,&H00FFFFFF,&H00000000,&H64000000,&H64000000,"
    "-1,0,0,0,100,100,0,0,1,3,2,5,40,40,120,1",

    "",
    "[Events]",
    "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"
]

# ---------------- GENERATE SUBTITLES ----------------
for w in words:
    start = w["start"]
    end = w["end"]

    if end <= start:
        continue

    word = w["word"].replace("{", "").replace("}", "")
    key = word.lower()

    style_data = styles.get(key, {})
    text = word

    if style_data.get("important"):
        color = ass_color(style_data.get("color", "white"))
        bg = style_data.get("background", "none")

        text = f"{{\\c{color}}}{text}"

        if bg != "none":
            text = f"{{\\3c{ass_color(bg)}}}{text}"

    style_name = "Center" if is_during_image(start, end) else "Bottom"

    lines.append(
        f"Dialogue: 0,{ass_time(start)},{ass_time(end)},{style_name},,0,0,0,,{text}"
    )

# ---------------- WRITE FILE ----------------
Path(ASS_FILE).write_text("\n".join(lines), encoding="utf-8")
print("✅ subtitles.ass generated successfully:", ASS_FILE)
