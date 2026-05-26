import json
from google import genai
from collections import defaultdict

WORD_TIMESTAMPS_PATH = "output/word_timestamps.json"
EDIT_PLAN_PATH = "output/edit_plan_enhanced.json"
OUTPUT_STYLE_PATH = "output/word_styles.json"

MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyDXdZcRwo3u-aOJkZ_ihG55cTMTROWllb4"

client = genai.Client(api_key=API_KEY)

with open(WORD_TIMESTAMPS_PATH, "r", encoding="utf-8") as f:
    words = json.load(f)

with open(EDIT_PLAN_PATH, "r", encoding="utf-8") as f:
    edit_plan = json.load(f)


sentence_mode = {}

for scene in edit_plan:
    sid = scene["sentence_id"]

    has_motion = scene.get("motion") is not None
    has_image = isinstance(scene.get("image"), dict) and scene["image"].get("use") is True

    sentence_mode[sid] = {
        "cinematic": not has_motion and not has_image
    }


prompt = """
You are a subtitle editor.

Your ONLY task:
- Decide which words are IMPORTANT.

Return STRICT JSON only.
No markdown. No explanations.

Each item must contain:
word, sentence_id, important
"""

# ===================== GEMINI CALL =====================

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
    raise RuntimeError("Gemini returned empty output")

if raw.startswith("```"):
    raw = raw.strip("`")
    if raw.lower().startswith("json"):
        raw = raw[4:].strip()

importance_data = json.loads(raw)

# ===================== BUILD FINAL STYLES =====================

by_sentence = defaultdict(list)
for w in importance_data:
    by_sentence[w["sentence_id"]].append(w)

final_styles = []

for sid, word_list in by_sentence.items():
    cinematic = sentence_mode.get(sid, {}).get("cinematic", False)

    important_words = [w for w in word_list if w.get("important")]

    # ----------------------------
    # CASE 1: MOTION OR IMAGE
    # ----------------------------
    if not cinematic:
        for w in word_list:
            final_styles.append({
                "word": w["word"],
                "sentence_id": sid,
                "important": w.get("important", False),
                "color": "white",
                "background": "none",
                "big": False,
                "layer": "front",
                "group_id": -1
            })
        continue

    # ----------------------------
    # CASE 2: PURE TALKING (BIG)
    # ----------------------------
    group_id = sid * 100

    if not important_words:
        important_words = [max(word_list, key=lambda x: len(x["word"]))]

    for w in word_list:
        is_important = w in important_words

        final_styles.append({
            "word": w["word"],
            "sentence_id": sid,
            "important": is_important,
            "color": "yellow" if is_important else "white",
            "background": "black" if is_important else "none",
            "big": is_important,
            "layer": "back" if is_important else "front",
            "group_id": group_id if is_important else -1
        })

# ===================== SAVE =====================

with open(OUTPUT_STYLE_PATH, "w", encoding="utf-8") as f:
    json.dump(final_styles, f, indent=2, ensure_ascii=False)

print("✅ Subtitle styling complete")
