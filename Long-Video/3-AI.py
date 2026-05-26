import json
import os
from google import genai

OUTPUT_PATH = "output/Divider.json"
INPUT_PATH = "output/sentences.json"
WORD_TIMESTAMPS_PATH = "output/word_timestamps.json"


MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyDXdZcRwo3u-aOJkZ_ihG55cTMTROWllb4"

client = genai.Client(api_key=API_KEY)

prompt = f"""
You are a senior video editor, copywriter, and viral content strategist.

You will receive a JSON array where each item has:
- start: start time in seconds
- end: end time in seconds
- text: spoken sentence

The array is in chronological order.

Your task:
1. Analyze the FULL transcript holistically.
2. Merge consecutive items that belong to the same idea, story, or argument.
3. Select only segments that are strong candidates for short-form video clips.

A good clip MUST:
- Have a strong hook, insight, story, or emotional payoff
- Be understandable without extra context
- Avoid filler, greetings, ads, or housekeeping
- Result in a clip length between 20 and 90 seconds

For each selected clip:
- start_time MUST be the "start" value of the FIRST merged item
- end_time MUST be the "end" value of the LAST merged item
- merged_text MUST concatenate the texts in order, cleaned but not rewritten

Additionally generate:
- caption: 1–2 short, punchy sentences optimized for short-form platforms
- hashtags: an array of 5–10 relevant hashtags based on the topic and tone

Caption rules:
- No emojis
- No hashtags inside the caption
- Should increase curiosity or clarity

Hashtag rules:
- Lowercase
- No spaces
- No generic spam unless clearly relevant
- Do NOT include the # symbol in the output (we’ll add it later)

Clip types:
["hook", "insight", "story", "educational", "emotional", "controversial"]

OUTPUT RULES (CRITICAL):
- Return ONLY valid JSON
- No markdown
- No explanations outside JSON
- Do NOT invent timestamps
- Use ONLY provided start/end values
- Preserve original wording as much as possible

Return format:
[
  {{
    "start_time": number,
    "end_time": number,
    "merged_text": string,
    "clip_type": string,
    "caption": string,
    "hashtags": [string],
    "reason": string
  }}
]

Input transcript:
{open(WORD_TIMESTAMPS_PATH).read()}
"""

response = client.models.generate_content(
    model=MODEL_NAME,
    contents=prompt
)

raw_text = response.text.strip()

# ---------- PARSE JSON ----------
try:
    clips = json.loads(raw_text)
except json.JSONDecodeError as e:
    raise ValueError("Gemini did not return valid JSON") from e

# ---------- SAVE ----------
os.makedirs("output", exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(clips, f, indent=2, ensure_ascii=False)

print(f"Saved {len(clips)} clips to {OUTPUT_PATH}")