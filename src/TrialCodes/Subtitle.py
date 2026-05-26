import json
from pathlib import Path

# ---------------- FILE PATHS ----------------
WORD_TIMES = "output/word_timestamps.json"
WORD_STYLES = "output/word_styles.json"
ASS_FILE = "output/subtitles.ass"

GROUP_SIZE = 4

# ---------------- LOAD DATA ----------------
with open(WORD_TIMES, "r", encoding="utf-8") as f:
    words = json.load(f)

with open(WORD_STYLES, "r", encoding="utf-8") as f:
    styles = json.load(f)

if len(words) != len(styles):
    print("⚠ Warning: words and styles length mismatch. Using safe fallback.")

# ---------------- ASS HELPERS ----------------
def ass_time(t):
    if t < 0:
        t = 0
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    cs = int((t - int(t)) * 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"

# ---------------- ASS HEADER ----------------
lines = [
    "[Script Info]",
    "Title: Smart Zoom Subtitles",
    "ScriptType: v4.00+",
    "WrapStyle: 2",
    "PlayResX: 1080",
    "PlayResY: 1920",
    "",
    "[V4+ Styles]",
    "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,"
    "Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,"
    "Alignment,MarginL,MarginR,MarginV,Encoding",

    "Style: Bottom,Arial Black,90,&H00FFFFFF,&H00000000,&H64000000,&H64000000,"
    "-1,0,0,0,100,100,0,0,1,3,2,2,40,40,120,1",

    "",
    "[Events]",
    "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"
]

# ---------------- SUBTITLE GENERATION ----------------
buffer = []
buffer_start = None
buffer_end = None

for i, w in enumerate(words):

    start = w["start"]
    end = w["end"]

    if end <= start:
        continue

    clean_word = w["word"].replace("{", "").replace("}", "")

    style_data = styles[i] if i < len(styles) else {}

    is_important = style_data.get("important", False)
    is_gap = style_data.get("gap_bold", False)

    # ================= IMPORTANT WORD =================
    if is_important:

        # Flush grouped buffer first
        if buffer:
            grouped_text = " ".join(buffer)

            if is_gap:
                grouped_text = f"{{\\b1}}{grouped_text}"

            lines.append(
                f"Dialogue: 0,{ass_time(buffer_start)},{ass_time(buffer_end)},Bottom,,0,0,0,,{grouped_text}"
            )

            buffer = []

        duration = end - start
        zoom_ms = int(min(0.15, duration) * 1000)

        text = clean_word

        # Bold if gap
        if is_gap:
            text = f"{{\\b1}}{text}"

        # Zoom animation
        text = (
            f"{{\\fscx140\\fscy140\\bord6"
            f"\\t(0,{zoom_ms},\\fscx100\\fscy100)}}"
            f"{text}"
        )

        lines.append(
            f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Bottom,,0,0,0,,{text}"
        )

        continue

    # ================= NON IMPORTANT =================
    if not buffer:
        buffer_start = start

    buffer.append(clean_word)
    buffer_end = end

    if len(buffer) >= GROUP_SIZE:
        grouped_text = " ".join(buffer)

        if is_gap:
            grouped_text = f"{{\\b1}}{grouped_text}"

        lines.append(
            f"Dialogue: 0,{ass_time(buffer_start)},{ass_time(buffer_end)},Bottom,,0,0,0,,{grouped_text}"
        )

        buffer = []

# Flush remaining words
if buffer:
    grouped_text = " ".join(buffer)
    lines.append(
        f"Dialogue: 0,{ass_time(buffer_start)},{ass_time(buffer_end)},Bottom,,0,0,0,,{grouped_text}"
    )

# ---------------- WRITE FILE ----------------
Path(ASS_FILE).write_text("\n".join(lines), encoding="utf-8")

print("✅ subtitles.ass generated successfully with grouping + zoom")
