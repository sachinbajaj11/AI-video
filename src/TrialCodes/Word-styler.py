import json
import os
from google import genai

# ===================== CONFIG =====================

WORD_TIMESTAMPS_PATH = "output/word_timestamps.json"
EDIT_PLAN_PATH = "output/edit_plan.json"
OUTPUT_STYLE_PATH = "output/word_styles.json"

MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyCof0CkHrBw4wGTPOIFhMxP8ZAKv3ARzMU"

GAP_THRESHOLD = 0.5  # seconds

if not API_KEY:
    raise RuntimeError("❌ GEMINI_API_KEY not set in environment variables")

client = genai.Client(api_key=API_KEY)

# ===================== LOAD FILES =====================

with open(WORD_TIMESTAMPS_PATH, "r", encoding="utf-8") as f:
    words = json.load(f)

with open(EDIT_PLAN_PATH, "r", encoding="utf-8") as f:
    edit_plan = json.load(f)

# ===================== DETECT MOTION GAPS =====================

gap_ranges = []

for i in range(len(edit_plan) - 1):
    current_scene = edit_plan[i]
    next_scene = edit_plan[i + 1]

    current_end = None
    next_start = None

    if current_scene.get("motion"):
        current_end = current_scene["motion"].get("end_motion")

    if next_scene.get("motion"):
        next_start = next_scene["motion"].get("start_motion")

    if current_end is None or next_start is None:
        continue

    gap = next_start - current_end

    if gap > GAP_THRESHOLD:
        gap_ranges.append((current_end, next_start))

print("Detected gap ranges:", gap_ranges)

def is_in_gap(start, end):
    for gs, ge in gap_ranges:
        if start < ge and end > gs:
            return True
    return False

# ===================== GEMINI IMPORTANCE =====================

prompt = """
You are a subtitle editor.

Your ONLY task:
- Decide which words are IMPORTANT.

Return STRICT JSON only.
No markdown. No explanations.

Each item must contain:
word, important

The output must match the same word order as input.
"""

response = client.models.generate_content(
    model=MODEL_NAME,
    contents=(
        prompt
        + "\n\nWORDS:\n"
        + json.dumps(words, ensure_ascii=False)
    )
)

raw = (response.text or "").strip()

if not raw:
    raise RuntimeError("❌ Gemini returned empty output")

if raw.startswith("```"):
    raw = raw.strip("`")
    if raw.lower().startswith("json"):
        raw = raw[4:].strip()

importance_data = json.loads(raw)

# ===================== MATCH IMPORTANCE BY INDEX =====================

if len(importance_data) != len(words):
    print("⚠ Warning: importance count mismatch. Falling back to all non-important.")
    importance_flags = [False] * len(words)
else:
    importance_flags = [w.get("important", False) for w in importance_data]

# ===================== BUILD FINAL STYLES =====================

final_styles = []

for i, w in enumerate(words):
    is_important = importance_flags[i]
    in_gap = is_in_gap(w["start"], w["end"])

    final_styles.append({
        "word": w["word"],
        "important": is_important,
        "gap_bold": in_gap,
        "color": "yellow" if is_important else "white"
    })

# ===================== SAVE =====================

with open(OUTPUT_STYLE_PATH, "w", encoding="utf-8") as f:
    json.dump(final_styles, f, indent=2, ensure_ascii=False)

print("✅ word_styles.json generated successfully (gap-aware + zoom-ready)")
