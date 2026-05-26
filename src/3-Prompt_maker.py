import json
import os
from google import genai

MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyCof0CkHrBw4wGTPOIFhMxP8ZAKv3ARzMU"

client = genai.Client(api_key=API_KEY)


def load_annotated_lines(file_path="output/annotated_lines.json"):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"{file_path} not found.")
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─────────────────────────────────────────────
# STAGE 1: Understand what the user actually wants
# ─────────────────────────────────────────────
def understand_intent(raw_prompt, narration, style, duration):
    prompt = f"""
You are a senior motion graphics director. Analyze this animation request deeply.

NARRATION (what is being spoken during this animation):
"{narration}"

USER'S REQUEST:
"{raw_prompt}"

STYLE: {style}
DURATION: {duration:.2f} seconds

Return a JSON object with exactly these fields:

{{
  "core_visual": "One sentence. The single most important thing the viewer sees. Name specific objects, colors, actions.",
  "animation_category": "Pick ONE: text-reveal | counter-number | bar-chart | line-chart | icon-sequence | diagram-build | particle-scene | split-screen | zoom-reveal | typewriter | highlight-callout | abstract-loop",
  "scene_description": "2-3 sentences describing the full scene — spatial layout, foreground vs background, any text visible.",
  "animation_arc": "3 acts: what appears first | middle build | final hold frame. Include timing ratios like first 30% / middle 40% / last 30%.",
  "typography": {{
    "present": true or false,
    "content": "exact text strings that should appear on screen",
    "hierarchy": "which text is largest and most prominent"
  }},
  "color_palette": {{
    "primary": "#hexcode",
    "secondary": "#hexcode",
    "accent": "#hexcode",
    "background": "#hexcode",
    "rationale": "why these colors suit the content"
  }},
  "motion_feel": "Pick ONE: snappy | smooth-ease | bouncy | cinematic-slow | mechanical | organic-flow | electric",
  "key_moments": [
    {{"at_percent": 0, "description": "what is visible at frame 0"}},
    {{"at_percent": 50, "description": "what has changed at midpoint"}},
    {{"at_percent": 100, "description": "final hold frame"}}
  ],
  "avoid": "Specific things that would make this look cheap or wrong."
}}

Return ONLY valid JSON. No markdown, no explanation.
""".strip()

    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    text = response.text.strip()

    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip().rstrip("`")

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "core_visual": raw_prompt,
            "animation_category": "text-reveal",
            "scene_description": raw_prompt,
            "animation_arc": f"Fade in over {duration}s",
            "typography": {"present": False, "content": "", "hierarchy": ""},
            "color_palette": {"primary": "#ffffff", "secondary": "#aaaaaa", "accent": "#00e5ff", "background": "#0a0a0f", "rationale": "default"},
            "motion_feel": "smooth-ease",
            "key_moments": [],
            "avoid": "nothing specific"
        }


# ─────────────────────────────────────────────
# STAGE 2: Write the Remotion spec for Claude Code
# ─────────────────────────────────────────────
def build_remotion_spec(raw_prompt, style, duration, narration, intent):
    fps = 30
    total_frames = int(duration * fps)
    color = intent.get("color_palette", {})
    typo  = intent.get("typography", {})

    key_moment_lines = []
    for km in intent.get("key_moments", []):
        frame = int((km.get("at_percent", 0) / 100) * total_frames)
        key_moment_lines.append(f"Frame {frame} ({km.get('at_percent')}%): {km.get('description')}")

    prompt = f"""
Write a complete Remotion animation specification for Claude Code to implement.

CONTEXT
Narration: "{narration}"
User request: "{raw_prompt}"
Duration: {duration:.2f}s = {total_frames} frames at 30fps
Style: {style}
Animation category: {intent.get('animation_category')}

VISUAL CONCEPT
Core visual: {intent.get('core_visual')}
Scene: {intent.get('scene_description')}
Motion feel: {intent.get('motion_feel')}
Animation arc: {intent.get('animation_arc')}

Colors:
- Background: {color.get('background', '#0a0a0f')}
- Primary: {color.get('primary', '#ffffff')}
- Secondary: {color.get('secondary', '#888888')}
- Accent: {color.get('accent', '#00e5ff')}

Typography present: {typo.get('present', False)}
Text content: {typo.get('content', 'none')}
Text hierarchy: {typo.get('hierarchy', 'none')}

Key frames:
{chr(10).join(key_moment_lines) if key_moment_lines else 'Not specified'}

Avoid: {intent.get('avoid')}

WRITE THE SPEC WITH THESE EXACT SECTIONS:

## Component Overview
Component name, what it renders, one paragraph summary of the visual result.

## Canvas and Setup
- Dimensions: 1920x1080
- Background: exact color or gradient
- Total frames: {total_frames}
- FPS: 30

## Visual Layers (back to front)
Every layer with: name, type (shape/text/svg/gradient), position (x/y in px), size, base color.

## Animation Sequence
For every animated property write exactly:
[frames X to Y] element "name": property from VALUE to VALUE
Easing: spring({{damping: X, stiffness: X, mass: X}}) OR interpolate with Easing.out(Easing.cubic)

## Typography Details
Font family, size in px, weight (400/700/900), color hex, letter-spacing, exact string.

## Hero Frame
Describe frame {int(total_frames * 0.65)} in complete visual detail — every element, its position, opacity, and current animation state.

## Implementation Notes
- Which Remotion APIs to use
- Any npm packages needed (e.g. d3 for charts, @remotion/shapes)
- Edge cases Claude Code must handle

Rules: Use real numbers everywhere. Never write "slightly" or "subtly" — write the actual pixel or percentage value. If you say "smooth" specify the spring config. If you say "fade in" specify the frame range and easing.
""".strip()

    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text.strip()


# ─────────────────────────────────────────────
# PROCESS ENTRIES BY TYPE
# ─────────────────────────────────────────────
def process_entries(data):
    motion_results = []
    image_results  = []

    for entry in data:
        edit = entry.get("edit")
        if not edit:
            continue  # no edit on this entry, skip

        edit_type    = edit.get("edit_type")
        requirements = edit.get("requirements", {})
        idx          = entry.get("index")
        start        = entry.get("start")
        end          = entry.get("end")
        duration     = entry.get("duration") or (round(end - start, 3) if start and end else 3.0)
        narration    = entry.get("text", "")

        # ── MOTION ──────────────────────────────
        if edit_type == "motion":
            raw_prompt = requirements.get("prompt", "").strip().strip('"')
            style      = requirements.get("style", "Professional Visual Design")

            if not raw_prompt:
                print(f"  Skipping #{idx} (motion) — no prompt")
                continue

            print(f"\n{'─'*50}")
            print(f"  MOTION #{idx} | {duration:.2f}s")
            print(f"  Prompt: \"{raw_prompt[:70]}\"")
            print(f"  Narration: \"{narration[:60]}\"")

            print(f"  [1/2] Understanding intent...")
            intent = understand_intent(raw_prompt, narration, style, duration)
            print(f"        Category: {intent.get('animation_category')} | Feel: {intent.get('motion_feel')}")

            print(f"  [2/2] Writing Remotion spec...")
            spec = build_remotion_spec(raw_prompt, style, duration, narration, intent)
            print(f"        Done ({len(spec)} chars)")

            motion_results.append({
                "index":           idx,
                "start":           start,
                "end":             end,
                "duration":        duration,
                "narration":       narration,
                "style":           style,
                "original_prompt": raw_prompt,
                "intent":          intent,
                "remotion_spec":   spec
            })

        # ── IMAGE ───────────────────────────────
        elif edit_type == "image":
            source    = requirements.get("source")        # "prompt" or "file"
            prompt    = requirements.get("prompt", "").strip().strip('"')
            file_path = requirements.get("file_path", "")
            style     = requirements.get("style", "")

            print(f"\n{'─'*50}")
            print(f"  IMAGE #{idx} | {duration:.2f}s | source={source}")

            image_results.append({
                "index":     idx,
                "start":     start,
                "end":       end,
                "duration":  duration,
                "narration": narration,
                "source":    source,          # "prompt" → needs AI generation | "file" → use existing file
                "prompt":    prompt,          # used when source == "prompt"
                "file_path": file_path,       # used when source == "file"
                "style":     style
            })

        else:
            print(f"  Skipping #{idx} — unknown edit_type: {edit_type}")

    return motion_results, image_results


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def main():
    print("=" * 50)
    print("  SPEC GENERATOR")
    print("=" * 50)

    data = load_annotated_lines()

    motion_count = sum(1 for e in data if e.get("edit", {}).get("edit_type") == "motion")
    image_count  = sum(1 for e in data if e.get("edit", {}).get("edit_type") == "image")
    print(f"\nFound: {motion_count} motion | {image_count} image entries\n")

    motion_results, image_results = process_entries(data)

    os.makedirs("output", exist_ok=True)
    specs_dir = "output/specs"
    os.makedirs(specs_dir, exist_ok=True)

    # ── Save motion specs ──
    if motion_results:
        with open("output/remotion_specs.json", "w", encoding="utf-8") as f:
            json.dump(motion_results, f, indent=2, ensure_ascii=False)

        for r in motion_results:
            path = os.path.join(specs_dir, f"motion_spec_{r['index']:03d}.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"# Remotion Spec — Entry #{r['index']}\n\n")
                f.write(f"**Narration:** {r['narration']}\n\n")
                f.write(f"**Original prompt:** {r['original_prompt']}\n\n")
                f.write(f"**Duration:** {r['duration']:.2f}s ({int(r['duration'] * 30)} frames at 30fps)\n\n")
                f.write(f"**Style:** {r['style']}\n\n")
                f.write("---\n\n")
                f.write(r['remotion_spec'])

        print(f"\n  Motion specs -> output/remotion_specs.json")
        print(f"  MD files     -> output/specs/motion_spec_XXX.md")

    # ── Save image entries ──
    if image_results:
        with open("output/image_entries.json", "w", encoding="utf-8") as f:
            json.dump(image_results, f, indent=2, ensure_ascii=False)

        print(f"\n  Image entries -> output/image_entries.json")
        print(f"\n  Image entries summary:")
        for r in image_results:
            if r["source"] == "file":
                print(f"    #{r['index']} | USE FILE: {r['file_path']} | {r['duration']:.2f}s")
            else:
                print(f"    #{r['index']} | GENERATE: \"{r['prompt'][:60]}\" | style: {r['style']} | {r['duration']:.2f}s")

    print(f"\n{'='*50}")
    print(f"  Done. {len(motion_results)} motion specs, {len(image_results)} image entries.")
    print("=" * 50)


if __name__ == "__main__":
    main()