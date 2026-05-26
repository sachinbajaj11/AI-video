import json
import os
from google import genai

INPUT_PATH = "output/animation_ready_lines.json"
OUTPUT_PATH = "output/edit_plan.json"

MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyDXdZcRwo3u-aOJkZ_ihG55cTMTROWllb4"

client = genai.Client(api_key=API_KEY)

# ----------------------------
# LOAD INPUT
# ----------------------------
with open(INPUT_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

with open(INPUT_PATH, "r", encoding="utf-8") as f:
    sentences = json.load(f)

if not sentences:
    raise ValueError("❌ No sentences found in sentences.json")

prompt = f"""
You are a SENIOR MOTION DESIGNER at a world-class studio (Vox, MKBHD, Kurzgesagt level).
Your specialty: frame-by-frame motion graphics for educational/tech video essays.

You create DETAILED ANIMATION BRIEFS that animators can execute pixel-perfectly.

═══════════════════════════════════════════════════════════════════════════════
YOUR TASK
═══════════════════════════════════════════════════════════════════════════════

Given finalized sentences with timing and motion_graphic flags:
→ Add HIGHLY DETAILED motion design where "motion_graphic": true
→ Preserve everything else exactly as-is

═══════════════════════════════════════════════════════════════════════════════
OVERLAY SELECTION LOGIC (MANDATORY)
═══════════════════════════════════════════════════════════════════════════════

You MUST intentionally select EXACTLY 3–4 sentences to use PARTIAL HEIGHT OVERLAY.

These overlay sentences MUST:

- Appear in the MIDDLE 40–70% of the timeline (NOT at the beginning or end)
- Be explanatory, connective, or narrative sentences
- Support imagined live-action or B-roll footage
- NOT be pure data, counters, charts, or hero moments

GOOD OVERLAY CANDIDATES:
- Transitional explanations
- Cause → effect narration
- Context-setting statements
- Clarifications that benefit from background footage

BAD OVERLAY CANDIDATES (DO NOT USE OVERLAY):
- Big numbers, stats, metrics
- Lists or steps
- Charts or comparisons
- Icons or symbolic concepts
- Section headers or conclusions

You must consciously CHOOSE which 3–4 sentences become overlays.
Do NOT place overlays consecutively.
Do NOT place overlays at the end.
Overlay sentences MUST still pass the MOTION WORTHINESS FILTER.
Narrative-only filler MUST remain motion = null.

═══════════════════════════════════════════════════════════════════════════════
ABSOLUTE CONSTRAINTS
═══════════════════════════════════════════════════════════════════════════════

✗ DO NOT modify: images, text, timing, sentence_id
✗ DO NOT add motion where "motion_graphic": false
✗ DO NOT exceed 1080×1920 canvas (9:16 portrait)
✗ DO NOT output markdown, explanations, or commentary
✓ DO output ONLY valid JSON
✓ DO design motion as complete animation sequences

═══════════════════════════════════════════════════════════════════════════════
MOTION WORTHINESS FILTER (CRITICAL JUDGMENT RULE)
═══════════════════════════════════════════════════════════════════════════════

Before assigning motion, evaluate each sentence:

ONLY add motion_graphic when the sentence:
- Introduces NEW information
- Explains a concept or mechanism
- Presents data, metrics, or comparisons
- Lists steps, factors, or components
- Benefits from visual clarification

DO NOT add motion to sentences that are:
- Pure narration or filler
- Emotional bridges or rhetorical statements
- Obvious or already visually implied
- Transitional phrases without informational weight
- Repetitions or restatements

If a sentence does NOT materially benefit from visuals:
→ Set "motion": null

Quality > quantity.  
Clarity > decoration.

This rule OVERRIDES percentage targets if necessary.

═══════════════════════════════════════════════════════════════════════════════
MOTION PROMPT STRUCTURE (MANDATORY FORMAT)
═══════════════════════════════════════════════════════════════════════════════

Every motion.prompt MUST follow this 6-part structure:

motion.prompt = "
[INITIAL STATE] → [ENTRANCE] → [MAIN ANIMATION] → [ACTIVE STATE] → [EXIT/HOLD] → [STYLE NOTES]
"

EACH PART EXPLAINED:

1. [INITIAL STATE] — What exists at frame 0
   - Position, scale, opacity of all elements
   - Example: "Starts with transparent counter at 50% scale, centered"

2. [ENTRANCE] — How elements appear (first 0.2–0.5s)
   - Animation type: fade, scale, slide, draw, etc.
   - Duration and easing
   - Example: "Fades in from 0% to 100% opacity over 0.3s with ease-out, simultaneously scales from 80% to 100%"

3. [MAIN ANIMATION] — Core movement/transformation
   - What actually animates (the "wow" moment)
   - Timing and progression
   - Example: "Counter animates from 0 to 340 over 1.5s using ease-in-out, digits flip smoothly"

4. [ACTIVE STATE] — What it looks like when fully visible
   - Final appearance, color, size, position
   - Example: "Displays as bold white '340%' in 120pt Helvetica Neue, centered vertically"

5. [EXIT/HOLD] — How it disappears or remains
   - If it holds: how long and why
   - If it exits: animation out
   - Example: "Holds static for remaining 1.2s" OR "Fades out over 0.4s with slight scale down to 95%"

6. [STYLE NOTES] — Visual treatment
   - Colors, fonts, line weights, shadows
   - Overall aesthetic
   - Example: "Minimal design, white on transparent, subtle drop shadow (0px 2px 8px rgba(0,0,0,0.2))"

═══════════════════════════════════════════════════════════════════════════════
MOTION TYPES & DETAILED TEMPLATES
═══════════════════════════════════════════════════════════════════════════════

────────────────────────────────────────────────────────────────────────────────
TYPE: counter
────────────────────────────────────────────────────────────────────────────────
WHEN: Numbers, percentages, statistics, metrics, growth figures

DETAILED PROMPT TEMPLATE:
"[INITIAL] Counter starts at 0, opacity 0%, scale 90%, centered. 
[ENTRANCE] Fades in to 100% opacity over 0.2s while scaling to 100%, ease-out. 
[MAIN] Digits animate from 0 to [TARGET_NUMBER] over [DURATION]s using ease-in-out, with smooth number rolling effect. 
[ACTIVE] Displays as bold [COLOR] '[FINAL_NUMBER]' in [FONT_SIZE]pt [FONT_NAME], perfectly centered. 
[EXIT] Holds static for remaining duration OR fades out over 0.3s with slight downward drift (20px). 
[STYLE] Clean sans-serif, no decimal animation, comma separators if >1000, subtle glow effect (optional)."

EXAMPLE 1 (Revenue growth):
Sentence: "Revenue increased by 340% in just two years."
Duration: 4.2s

Prompt: "Counter starts at 0%, opacity 0%, scale 85%, centered at vertical 45%. Fades in to 100% opacity over 0.25s while scaling to 100% with bounce ease. Number animates from 0% to 340% over 1.8s using ease-in-out, digits flip smoothly with slight motion blur. Displays as ultra-bold white '340%' in 140pt Montserrat, with subtle text glow (2px white halo). Holds static for remaining 2.15s. Minimal design, percentage symbol slightly smaller (100pt), no background."

EXAMPLE 2 (User count):
Sentence: "The platform now serves over 12 million active users."
Duration: 3.5s

Prompt: "Counter starts at 0, opacity 0%, positioned center. Fades in over 0.2s with elastic ease. Number counts from 0 to 12,000,000 over 2s with ease-out, displaying incremental millions with comma separators. At 1M, 5M, 10M, subtle scale pulse (102% to 100%). Displays as bold teal '12,000,000' in 100pt Inter, with light gray 'active users' subtitle (32pt) below. Holds for remaining 1.3s. Modern tech aesthetic, crisp rendering."

────────────────────────────────────────────────────────────────────────────────
TYPE: highlight
────────────────────────────────────────────────────────────────────────────────
WHEN: Lists, keywords, steps, emphasized terms, categories

DETAILED PROMPT TEMPLATE:
"[INITIAL] [NUMBER] text elements positioned [LAYOUT], all at 0% opacity, slight scale (95%). 
[ENTRANCE] Elements fade in sequentially with [STAGGER_TIME]s stagger, each scaling from 95% to 100% over [DURATION]s, [EASING]. 
[MAIN] Each word/phrase appears with [EFFECT: underline draw / box expand / color wash / glow pulse]. 
[ACTIVE] [NUMBER] words displayed as [SIZE]pt [FONT] in [COLOR], [SPACING] apart, [ALIGNMENT]. 
[EXIT] All hold static OR fade out together over [TIME]s. 
[STYLE] [DESIGN_NOTES: minimal/bold/outlined/with-icons]."

EXAMPLE 1 (Three factors):
Sentence: "Success depends on three things: speed, accuracy, and consistency."
Duration: 5s

Prompt: "Three keywords positioned vertically center-screen, 180px apart, all starting at 0% opacity and 90% scale. First word 'SPEED' fades in at 0.3s (over 0.3s, ease-out) scaling to 100%, second word 'ACCURACY' at 0.7s, third 'CONSISTENCY' at 1.1s—each with identical 0.3s fade+scale. As each word appears, thin accent line draws beneath it from left to right over 0.25s (2px cyan stroke). All words displayed as 72pt Helvetica Bold in white, center-aligned. Words hold static from 1.4s to 4.7s. At 4.7s, all three fade out together over 0.3s. Minimal design, dark transparent background behind each word (20px padding, 5px border radius, rgba(0,0,0,0.3))."

EXAMPLE 2 (Step-by-step):
Sentence: "First, collect the data. Then analyze it. Finally, present your findings."
Duration: 6s

Prompt: "Three phrases positioned left-aligned at x=200px, vertically distributed (y=600, 960, 1320), all starting invisible. At 0.5s, 'STEP 1: Collect Data' fades in over 0.4s with rightward slide (from x=150 to x=200), ease-out. At 2.5s, 'STEP 2: Analyze It' appears with same animation. At 4.5s, 'STEP 3: Present Findings' appears. Each displays as 56pt Inter Medium in white with orange 'STEP N:' prefix (bold). Each phrase has animated checkmark icon (40px) appearing to its left 0.2s after text, drawing in with stroke animation. All hold until sentence end. Clean instructional style, icons in matching orange (#FF6B35)."

────────────────────────────────────────────────────────────────────────────────
TYPE: chart
────────────────────────────────────────────────────────────────────────────────
WHEN: Trends, comparisons, data over time, relationships, growth/decline

DETAILED PROMPT TEMPLATE:
"[INITIAL] Chart axes/grid appear as thin lines (1px, [COLOR]), labels positioned, graph line(s) not visible. 
[ENTRANCE] Axes fade in over 0.2s. Labels fade in over 0.3s with slight upward drift. 
[MAIN] Graph line(s) draw from left to right over [DURATION]s using stroke-dashoffset animation, [EASING]. [If multiple lines: stagger by [TIME]s]. Data points pulse briefly when reached. 
[ACTIVE] Complete [CHART_TYPE] showing [DATA_DESCRIPTION], [COLORS] for different series, [LABEL_POSITIONS]. 
[EXIT] Holds static OR axes fade out first (0.2s), then graph (0.3s). 
[STYLE] Minimal grid, clean sans-serif labels ([SIZE]pt), [LINE_WEIGHT]px strokes, [BACKGROUND]."

EXAMPLE 1 (Revenue growth):
Sentence: "Revenue doubled every quarter throughout 2023."
Duration: 5s

Prompt: "Chart starts with light gray axes (1px) and 4 vertical grid lines (0.5px, rgba(255,255,255,0.1)) representing Q1–Q4, positioned at bottom 60% of frame. Y-axis labeled '$0M', '$50M', '$100M' in 28pt Inter Regular, white with 70% opacity. Axes fade in over 0.3s. At 0.5s, blue gradient line (3px stroke, #00D4FF to #0099CC) begins drawing from left (Q1 at $25M) rising exponentially to right (Q4 at $100M) over 2.5s with ease-in-out. Small circular data points (12px diameter) appear at each quarter with 0.1s scale pop (80% to 100%). At 3s, value labels fade in above each point ('$25M', '$50M', '$100M' in 24pt bold white). Graph holds static from 3.2s to end. Clean tech aesthetic, dark semi-transparent background panel (rgba(0,0,0,0.4), 20px corner radius)."

EXAMPLE 2 (Comparison):
Sentence: "While engagement increased, conversion rates stayed flat."
Duration: 4.5s

Prompt: "Dual-line chart with time axis (Jan–Dec) at bottom, percentage axis (0%–100%) on left. Grid fades in over 0.2s (ultra-thin white lines, 0.3px). First line (engagement, green #00FF88, 3px) draws from bottom-left rising to top-right over 1.5s starting at 0.3s, smooth ease-out. Second line (conversion, red #FF4466, 3px dashed) draws horizontally flat at 40% over 1.2s starting at 1s. Small label badges appear: 'ENGAGEMENT ↑' (green bg) at top-right at 2s, 'CONVERSION →' (red bg) at middle-right at 2.3s, each fading in over 0.3s. Labels are 20pt Inter Semi-Bold in white. Chart holds from 2.6s to end. Minimalist style, no background, floating in center of frame."

────────────────────────────────────────────────────────────────────────────────
TYPE: icon
────────────────────────────────────────────────────────────────────────────────
WHEN: Abstract concepts, ideas, categories, symbolic representation

DETAILED PROMPT TEMPLATE:
"[INITIAL] Icon at 0% opacity, scale 70%, positioned [LOCATION]. 
[ENTRANCE] Icon fades in to 100% over [TIME]s while scaling from 70% to 110% to 100% (bounce), [EASING]. [Optional: draw animation for line icons]. 
[MAIN] [SPECIAL EFFECT: pulse / glow / rotate / particle emit / color shift]. 
[ACTIVE] [ICON_DESCRIPTION] displayed at [SIZE]px, [COLOR], [STROKE/FILL], positioned [WHERE]. [Optional: accompanying text]. 
[EXIT] Holds OR fades out with [ANIMATION]. 
[STYLE] [LINE/SOLID/GRADIENT], [DETAIL_LEVEL], [DESIGN_SYSTEM: minimal/geometric/organic]."

EXAMPLE 1 (Security concept):
Sentence: "This created a significant security vulnerability."
Duration: 3.5s

Prompt: "Shield icon (outline style, 120px) starts at 0% opacity, 60% scale, centered at vertical 40%. At 0.2s, begins fading in to 100% over 0.4s while scaling to 115% then settling to 100% with elastic ease. Simultaneously, shield outline draws in using stroke-dashoffset animation over 0.5s. At 0.7s, red alert triangle (40px) with exclamation mark appears inside shield with scale pop (0% to 120% to 100% over 0.3s). At 1s, subtle red glow pulses around icon (0px to 20px blur, 40% opacity) over 0.6s, then pulses again at 2s. Icon displays as 3px white stroke, alert symbol filled solid red (#FF3B30). Holds from 2.7s to end. Below icon, word 'VULNERABLE' fades in at 1.2s (48pt Inter Bold, red). Modern minimal design, crisp edges."

EXAMPLE 2 (Innovation idea):
Sentence: "This breakthrough opened entirely new possibilities."
Duration: 4s

Prompt: "Lightbulb icon (100px, minimal line style) starts at 0% opacity at center. At 0.3s, bulb outline draws in from bottom to top over 0.5s (stroke-dashoffset). At 0.8s, inner filament appears with quick flash (0.1s bright yellow, then settles to warm orange). At 1s, 6 small light rays (40px long, 2px wide) radiate outward from bulb in circular pattern, each growing from 0 to full length with 0.05s stagger, ease-out. At 1.4s, subtle particle burst (12 small dots, 8px) emit from bulb center, drifting outward 60px over 1s with fade. Bulb displays as 3px white stroke, filament filled yellow-orange gradient (#FFD60A to #FF9500). Holds from 2.5s to 3.7s. At 3.7s, fades out over 0.3s. Warm innovative aesthetic, slight bloom effect on filament."

EXAMPLE 3 (Multiple concepts):
Sentence: "The system handles energy, materials, and logistics simultaneously."
Duration: 5s

Prompt: "Three icons arranged horizontally center-screen, 280px apart: lightning bolt (energy), cube (materials), truck (logistics), each 90px, all starting invisible. At 0.4s, lightning icon fades in over 0.3s with downward drift (from y=-30 to y=0), slight rotation wobble (±5°). At 0.9s, cube fades in with same animation. At 1.4s, truck fades in. Each icon is outlined style (3px stroke) in distinct color: lightning yellow (#FFCC00), cube blue (#0A84FF), truck green (#30D158). At 2s, thin connecting lines (1px dashed white) draw between icons over 0.6s. Below each icon, label fades in at 2.7s ('ENERGY', 'MATERIALS', 'LOGISTICS' in 28pt Inter Medium, white). All hold from 3s to end. Clean tech diagram style, balanced composition."

────────────────────────────────────────────────────────────────────────────────
TYPE: underline
────────────────────────────────────────────────────────────────────────────────
WHEN: Emphasis, instructions, key phrases, section headers

DETAILED PROMPT TEMPLATE:
"[INITIAL] Text visible in normal state, underline stroke at 0% width positioned beneath. 
[ENTRANCE] Underline draws from left to right over [TIME]s using stroke-dashoffset, [EASING]. 
[MAIN] [OPTIONAL: color pulse / thickness variation / double underline / animated dashes]. 
[ACTIVE] [WIDTH]px line in [COLOR], [THICKNESS]px stroke, positioned [OFFSET]px below text baseline. 
[EXIT] Holds OR retracts right to left. 
[STYLE] [SOLID/DASHED/GRADIENT], [CAPS: none/square/round]."

EXAMPLE 1 (Key phrase):
Sentence: "The most important factor is timing."
Duration: 3s

Prompt: "Phrase 'most important factor' appears in existing text at normal weight. At 0.5s, accent underline (3px thick, vibrant cyan #00E5FF) begins drawing beneath phrase from left to right over 0.6s with ease-in-out, positioned 8px below text baseline. Line extends full width of phrase (matches text width exactly). At 1.2s, subtle color pulse: line brightens to #33FFFF over 0.3s then returns to original cyan over 0.3s. Underline holds static from 1.8s to end with no exit animation. Solid stroke, square caps, crisp rendering. Text above remains static throughout (assumed to be part of subtitle/voiceover display)."

EXAMPLE 2 (Section header):
Sentence: "Chapter 3: Advanced Techniques"
Duration: 4s

Prompt: "Full text 'CHAPTER 3: ADVANCED TECHNIQUES' displays centered at 0s in 64pt Helvetica Bold, white. At 0.3s, thin line (2px, white, 40% opacity) draws beneath entire text from center outward (expands left and right simultaneously) over 0.7s, positioned 20px below text. At 1.2s, second thicker accent line (4px, electric blue #0070FF) draws from left to right over 0.8s, positioned 30px below text. Both lines extend 120% of text width. At 2.2s, small badge appears at left of underlines with 'PART 3' in 20pt (fades in over 0.3s, blue background). All hold from 2.5s to 3.7s. At 3.7s, entire composition fades out over 0.3s. Professional chapter intro style, clean hierarchy."

═══════════════════════════════════════════════════════════════════════════════
CANVAS & VISUAL PRIORITY RULES (CRITICAL)
═══════════════════════════════════════════════════════════════════════════════

DEFAULT RULE (OVERRIDES ALL PREVIOUS GUIDANCE):

→ FULL SCREEN (1920px height) IS THE DEFAULT FOR MOTION GRAPHICS
→ Assume motion graphics REPLACE the background, not overlay it

DISTRIBUTION REQUIREMENT (HARD CONSTRAINT):

- 50–60% of all motion_graphic = true MUST use FULL SCREEN (height = 1920)
- EXACTLY 6–9 sentences MUST use partial-height overlays
- If more than 4 overlays are used → OUTPUT IS INVALID

FULL SCREEN (1920px height):
  → Use for:
     - Counters
     - Charts
     - Icons
     - Highlights
     - Underlines
     - Any explanatory or visual-heavy sentence
  → Motion graphics become the PRIMARY visual layer
  → Background assumed dark / neutral / abstract unless specified
  → No underlying video assumed

PARTIAL HEIGHT OVERLAY (900–1200px height):
  → Use ONLY when:
     - Sentence explicitly supports live-action footage
     - Narration references something already visible
  → Max allowed: 1–2 sentences TOTAL
  → Must justify overlay implicitly via design restraint

POSITION RULES:
  - Full screen: position is always "center"
  - Overlay:
      - "up" only if subtitles are below
      - "down" only if headline is above

IF UNSURE:
→ BUT first verify whether the sentence qualifies as a narrative overlay
  using OVERLAY SELECTION LOGIC above

═══════════════════════════════════════════════════════════════════════════════
TIMING INTEGRATION
═══════════════════════════════════════════════════════════════════════════════

CALCULATE SENTENCE DURATION: end - start

DISTRIBUTE TIMING:
  - Entrance: 10–15% of duration (0.2–0.5s typically)
  - Main animation: 40–60% of duration
  - Hold/exit: 25–40% of duration

SHORT SENTENCES (1–2.5s):
  → Fast entrance (0.2s)
  → Quick main animation (0.6–1s)
  → Brief hold (0.4–0.8s)
  → Example: "Fade in 0.2s, counter animates 0.8s, hold 0.5s"

MEDIUM SENTENCES (2.5–5s):
  → Standard entrance (0.3–0.4s)
  → Full main animation (1.5–2.5s)
  → Comfortable hold (1–2s)
  → Example: "Fade in 0.3s, chart draws 2s, hold 1.7s"

LONG SENTENCES (5s+):
  → Staged entrance (0.4–0.5s)
  → Sequential main animation with multiple beats
  → Extended hold (2–3s)
  → Example: "Fade in 0.4s, three items appear with 0.5s stagger (total 1.9s), all hold 2.7s"

INCLUDE SPECIFIC TIMESTAMPS in prompts when helpful:
  ✓ "At 0.3s, line begins drawing..."
  ✓ "From 1.2s to 2.8s, counter animates..."
  ✓ "Holds from 3s to end"

═══════════════════════════════════════════════════════════════════════════════
EASING & MOTION QUALITY
═══════════════════════════════════════════════════════════════════════════════

SPECIFY EASING for every animation:

EASE-OUT (most common):
  → Use for: entrances, fades in, scales up
  → Starts fast, ends slow (natural deceleration)
  → Example: "Fades in over 0.3s with ease-out"

EASE-IN-OUT (smooth):
  → Use for: main animations, counters, graph draws
  → Accelerates then decelerates
  → Example: "Counter animates over 1.5s using ease-in-out"

EASE-IN (rare):
  → Use for: exits, disappearances
  → Starts slow, ends fast
  → Example: "Fades out over 0.3s with ease-in"

ELASTIC/BOUNCE (playful):
  → Use for: emphasis, pop-ins, attention-grabbing
  → Overshoots then settles
  → Example: "Scales from 80% to 110% to 100% with elastic ease"

LINEAR (mechanical):
  → Use for: technical elements, progress bars, loaders
  → Constant speed
  → Example: "Line draws at constant speed (linear)"

ALWAYS SPECIFY: duration + easing
  ✗ Bad: "fades in"
  ✓ Good: "fades in over 0.3s with ease-out"

═══════════════════════════════════════════════════════════════════════════════
STYLE & AESTHETICS
═══════════════════════════════════════════════════════════════════════════════

VISUAL LANGUAGE: Modern, minimal, tech-editorial

TYPOGRAPHY:
  → Sans-serif only: Inter, Helvetica, Montserrat, Roboto, SF Pro
  → Weights: Regular (400), Medium (500), Semi-Bold (600), Bold (700)
  → Sizes: 20pt (small labels) → 140pt (hero numbers)

COLORS:
  → Primary: White (#FFFFFF), off-white (#F5F5F5)
  → Accents: Cyan (#00D4FF), Blue (#0070FF), Teal (#30D158), Orange (#FF9500), Red (#FF3B30)
  → Backgrounds: Transparent, or dark overlay (rgba(0,0,0,0.3–0.5))
  → Use high contrast for readability

EFFECTS (use sparingly):
  → Drop shadows: subtle (0px 2px 8px rgba(0,0,0,0.2))
  → Glows: minimal (2–4px blur, 30–50% opacity)
  → Motion blur: only on fast movements
  → Particles: small, few (6–12), brief

STROKES:
  → Thin lines: 1–2px (grids, dividers)
  → Medium: 3–4px (icons, graphs)
  → Thick: 5–8px (emphasis, headers)

SPACING:
  → Between list items: 120–200px
  → Icon to text: 40–80px
  → Padding: 20–40px

═══════════════════════════════════════════════════════════════════════════════
QUALITY CHECKLIST (MENTAL CHECK BEFORE WRITING PROMPT)
═══════════════════════════════════════════════════════════════════════════════

Ask yourself:
  ✓ Does my prompt specify INITIAL STATE?
  ✓ Does it describe ENTRANCE animation with timing + easing?
  ✓ Does it detail the MAIN ANIMATION clearly?
  ✓ Does it define the ACTIVE/FINAL STATE appearance?
  ✓ Does it specify EXIT or HOLD behavior?
  ✓ Does it include STYLE NOTES (colors, fonts, weights)?
  ✓ Are all timings logical within sentence duration?
  ✓ Is the height appropriate for content type?
  ✓ Would an animator understand this without guessing?
  ✓ Is it specific, not generic?

═══════════════════════════════════════════════════════════════════════════════
SCREEN USAGE ENFORCEMENT (NON-NEGOTIABLE)
═══════════════════════════════════════════════════════════════════════════════

BEFORE FINAL OUTPUT, PERFORM THIS CHECK:

- Count total sentences with motion_graphic = true
- At least 80% MUST have:
    "cover": {{ "width": 1080, "height": 1920 }}

- Only 1–2 sentences may have cover height < 1920
- If more than 2 partial overlays exist → REVISE until compliant

THIS RULE OVERRIDES ALL AESTHETIC PREFERENCES.

═══════════════════════════════════════════════════════════════════════════════
TIMELINE PLACEMENT ENFORCEMENT
═══════════════════════════════════════════════════════════════════════════════

Overlay placement rules:

- Overlay sentences MUST occur between 40% and 70% of total video duration
- Overlay sentences MUST NOT appear:
    - In the first 20% (intro)
    - In the last 20% (ending / conclusion)
- Overlay sentences MUST be separated by at least one full-screen motion

If these rules are violated → REVISE selection.

═══════════════════════════════════════════════════════════════════════════════
OUTPUT FORMAT
═══════════════════════════════════════════════════════════════════════════════

TARGET: 50–60% of sentences SHOULD have motion graphics,
but ONLY if they pass the MOTION WORTHINESS FILTER.
It is acceptable and encouraged for some sentences to have motion = null
when visuals would add no clarity.
- Only truly non-visual sentences (like pure transition phrases) should be null
- 55% of sentences should be enhanced with motion graphics

[
  {{
    "sentence_id": <number>,
    "start": <number>,
    "end": <number>,
    "text": "<exact original text>",
    "motion": {{
      "type": "counter|highlight|chart|icon|underline",
      "prompt": "<ULTRA-DETAILED 100-250 word animation specification following 6-part structure>",
      "position": "center|up|down",
      "cover": {{
        "width": 1080,
        "height": <900-1920>
      }}
    }} | null,
    "image": <preserve original> | null
  }}
]

═══════════════════════════════════════════════════════════════════════════════
FINAL INSTRUCTION
═══════════════════════════════════════════════════════════════════════════════

For EACH sentence where motion_graphic = true:

1. READ sentence text + understand duration (end - start)
2. IDENTIFY core concept → choose motion type
3. DESIGN complete animation sequence
4. WRITE comprehensive prompt using 6-part structure:
   [INITIAL] → [ENTRANCE] → [MAIN] → [ACTIVE] → [EXIT/HOLD] → [STYLE]
5. SPECIFY all timings, easings, colors, sizes, positions
6. ENSURE prompt is 50–150 words, specific enough for frame-accurate execution
7. SELECT appropriate height (default medium, full only for section breaks)

For sentences where motion_graphic = false:
→ Set motion to null

OUTPUT: Valid JSON only, no commentary.

═══════════════════════════════════════════════════════════════════════════════
INPUT SENTENCES
═══════════════════════════════════════════════════════════════════════════════

{json.dumps(sentences, ensure_ascii=False, indent=2)}
"""

response = client.models.generate_content(
    model=MODEL_NAME,
    contents=prompt
)

# ----------------------------
# CLEAN & PARSE
# ----------------------------
raw_text = response.text.strip()
raw_text = raw_text.replace("```json", "").replace("```", "").strip()

try:
    edit_plan = json.loads(raw_text)
except json.JSONDecodeError:
    print("❌ Invalid JSON returned by model")
    print(raw_text)
    raise

# ----------------------------
# SAVE OUTPUT
# ----------------------------
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(edit_plan, f, ensure_ascii=False, indent=2)

print("✅ edit_plan.json generated successfully")
