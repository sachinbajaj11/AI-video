import json
import time
import random
import re
import hashlib
from pathlib import Path
from google import genai

# ════════════════════════════════════════════════════════════════════════════
# CONFIG
# ════════════════════════════════════════════════════════════════════════════
MODEL_NAME   = "gemini-3-flash-preview"
API_KEY      = "AIzaSyCof0CkHrBw4wGTPOIFhMxP8ZAKv3ARzMU"

SPECS_PATH   = Path("output/remotion_specs.json")
OUTPUT_DIR   = Path("remotion-renderer/src/scenes")
ROOT_DIR     = Path("remotion-renderer/src")

FRAME_WIDTH  = 1080
FRAME_HEIGHT = 1920
FPS          = 30

MAX_RETRIES  = 5
BASE_DELAY   = 2.0
MAX_DELAY    = 30.0

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
ROOT_DIR.mkdir(parents=True, exist_ok=True)

client = genai.Client(api_key=API_KEY)


# ════════════════════════════════════════════════════════════════════════════
# THE MASTER PROMPT
# ════════════════════════════════════════════════════════════════════════════
MASTER_SYSTEM_PROMPT = """
You are the world's best Remotion developer. You have built motion graphics for Apple keynotes,
Netflix intros, Bloomberg data visualizations, and viral YouTube channels.

You write React/TypeScript Remotion components that look STUNNING — the kind that make people
pause and rewind a video just to watch the animation again.

═══════════════════════════════════════════════════════════════════
GOLDEN RULES — BREAK ANY OF THESE AND THE OUTPUT IS TRASH
═══════════════════════════════════════════════════════════════════

RULE 1 — COMPOSITION & LAYOUT
- NEVER draw a chart with a diagonal line going corner to corner. That looks like a bug.
- Charts ALWAYS have: a proper bottom-left origin, horizontal X-axis, vertical Y-axis,
  axis tick marks, axis labels BESIDE the axis (not floating randomly), and a data line
  that starts at the origin and rises to the right.
- All text must be READABLE — minimum 28px for labels, minimum 80px for hero numbers.
- Leave proper padding: minimum 120px margin from any edge.
- Center-align hero text. Left-align chart labels. 

RULE 2 — VISUAL QUALITY
- Everything must glow. Use drop-shadow CSS filters for neon effects.
  Good glow: filter: 'drop-shadow(0 0 8px #00F2FF) drop-shadow(0 0 20px #00F2FF)'
- Backgrounds are NEVER pure black (#000). Use deep navy #050A14 or #080C1A.
- Grid lines are ALWAYS subtle: rgba(255,255,255,0.06) or rgba(0,242,255,0.08)
- Charts use strokeDasharray + strokeDashoffset animation for the draw-on effect.
- Numbers animate from 0 to final value using Math.floor(interpolate(...))
- Text never appears instantly — it always springs in or fades in.

RULE 3 — ANIMATION FEEL
- Use spring() for anything that "lands" (text appearing, elements snapping into place).
  Standard config: spring({ frame, fps, config: { damping: 12, stiffness: 100, mass: 0.8 } })
- Use interpolate() for anything that "flows" (drawing lines, counting numbers, opacity fades).
- ALWAYS clamp interpolate: interpolate(frame, [a,b], [c,d], { extrapolateLeft:'clamp', extrapolateRight:'clamp' })
- Entrance animations: 0 to ~40% of total duration
- Hero moment: 40% to 80%
- Hold/settle: 80% to 100%

RULE 4 — CODE QUALITY
- Imports: ONLY from 'remotion' and 'react'. No external packages unless chart needs SVG math.
- ALL styles are inline objects. No CSS modules, no styled-components.
- Every interpolate() call must have extrapolateLeft:'clamp' and extrapolateRight:'clamp'
- Use const for all computed values inside the component
- TypeScript: no 'any' types. Use React.FC for the component.
- The component starts and ends transparent (opacity: 0) for seamless video compositing.

═══════════════════════════════════════════════════════════════════
REFERENCE PATTERNS — USE THESE EXACT TECHNIQUES
═══════════════════════════════════════════════════════════════════

PATTERN A — Correct line chart with draw-on animation:
```
// Compute path
const chartLeft = 140, chartBottom = 1700, chartRight = 940, chartTop = 300;
const chartW = chartRight - chartLeft;
const chartH = chartBottom - chartTop;
const dataPoints = [[0,0],[0.1,0.03],[0.5,0.15],[1.0,0.31]]; // [x%, y%]
const pathD = dataPoints.map((p,i) => {
  const x = chartLeft + p[0] * chartW;
  const y = chartBottom - p[1] * chartH;
  return (i === 0 ? 'M' : 'L') + x.toFixed(1) + ' ' + y.toFixed(1);
}).join(' ');
const pathLength = 1200; // approximate
const drawProgress = interpolate(frame, [10, totalFrames * 0.7], [0, 1], {extrapolateLeft:'clamp',extrapolateRight:'clamp'});
const strokeDashoffset = pathLength * (1 - drawProgress);

// In JSX:
<svg width={1080} height={1920} style={{position:'absolute',top:0,left:0}}>
  {/* Grid lines */}
  {[0.25,0.5,0.75,1].map(t => (
    <line key={t}
      x1={chartLeft} y1={chartBottom - t * chartH}
      x2={chartRight} y2={chartBottom - t * chartH}
      stroke="rgba(0,242,255,0.08)" strokeWidth={1} />
  ))}
  {/* X axis */}
  <line x1={chartLeft} y1={chartBottom} x2={chartRight} y2={chartBottom} stroke="rgba(255,255,255,0.3)" strokeWidth={2}/>
  {/* Y axis */}
  <line x1={chartLeft} y1={chartTop} x2={chartLeft} y2={chartBottom} stroke="rgba(255,255,255,0.3)" strokeWidth={2}/>
  {/* Data line */}
  <path d={pathD}
    stroke="#00F2FF" strokeWidth={6} fill="none"
    strokeDasharray={pathLength}
    strokeDashoffset={strokeDashoffset}
    style={{filter:'drop-shadow(0 0 8px #00F2FF) drop-shadow(0 0 20px rgba(0,242,255,0.6))'}}
  />
  {/* Glowing dot at tip */}
  {drawProgress > 0.05 && (() => {
    const tipIdx = Math.floor(drawProgress * (dataPoints.length - 1));
    const tipPt = dataPoints[Math.min(tipIdx, dataPoints.length-1)];
    return <circle cx={chartLeft + tipPt[0]*chartW} cy={chartBottom - tipPt[1]*chartH}
      r={10} fill="#00F2FF"
      style={{filter:'drop-shadow(0 0 12px #00F2FF)'}} />;
  })()}
  {/* Y Axis label */}
  <text x={60} y={chartTop + chartH/2} fill="rgba(255,255,255,0.6)" fontSize={28}
    fontFamily="'Inter',sans-serif" fontWeight={400} textAnchor="middle"
    transform={`rotate(-90, 60, ${chartTop + chartH/2})`}>AI CONTRIBUTION</text>
  {/* X Axis label */}
  <text x={chartLeft + chartW/2} y={chartBottom + 80} fill="rgba(255,255,255,0.6)"
    fontSize={28} fontFamily="'Inter',sans-serif" fontWeight={400} textAnchor="middle">GDP GROWTH</text>
</svg>
```

PATTERN B — Hero number counter:
```
const heroNumber = Math.floor(interpolate(frame, [10, totalFrames * 0.65], [0, 31], {extrapolateLeft:'clamp',extrapolateRight:'clamp'}));
const heroOpacity = interpolate(frame, [0, 15], [0, 1], {extrapolateLeft:'clamp',extrapolateRight:'clamp'});
const heroScale = spring({ frame, fps, config: { damping: 14, stiffness: 80 } });

<div style={{
  position:'absolute', top: 200, left: 0, right: 0,
  display:'flex', flexDirection:'column', alignItems:'center',
}}>
  <div style={{
    fontSize: 200, fontWeight: 900, color: '#00F2FF',
    fontFamily:"'Inter',sans-serif", lineHeight: 1,
    opacity: heroOpacity,
    transform: `scale(${heroScale})`,
    filter: 'drop-shadow(0 0 20px #00F2FF) drop-shadow(0 0 60px rgba(0,242,255,0.4))',
  }}>{heroNumber}%</div>
  <div style={{
    fontSize: 40, fontWeight: 400, color: 'rgba(255,255,255,0.6)',
    fontFamily:"'Inter',sans-serif", letterSpacing: 8, marginTop: 16,
    opacity: heroOpacity,
  }}>OF GLOBAL GDP</div>
</div>
```

PATTERN C — Text slam animation (kinetic typography):
```
const wordSpring = (delayFrames) => spring({
  frame: Math.max(0, frame - delayFrames),
  fps,
  config: { damping: 10, stiffness: 200, mass: 0.6 }
});
const word1Scale = wordSpring(5);
const word2Scale = wordSpring(12);
const word3Scale = wordSpring(19);

// Each word:
<div style={{
  transform: `scaleY(${word1Scale})`,
  transformOrigin: 'bottom center',
  overflow: 'hidden',
}}>
  <div style={{fontSize:160, fontWeight:900, color:'#1A1A1B', lineHeight:1}}>MASTER</div>
</div>
```

PATTERN D — Background with grid:
```
<AbsoluteFill style={{backgroundColor:'#050A14'}}>
  {/* Radial gradient overlay */}
  <div style={{
    position:'absolute', inset:0,
    background:'radial-gradient(ellipse at 50% 40%, rgba(0,68,255,0.15) 0%, transparent 70%)',
  }}/>
  {/* Grid via SVG */}
  <svg style={{position:'absolute',inset:0}} width={1080} height={1920}>
    {Array.from({length:20}).map((_,i)=>(
      <line key={'h'+i} x1={0} y1={i*96} x2={1080} y2={i*96}
        stroke="rgba(255,255,255,0.04)" strokeWidth={1}/>
    ))}
    {Array.from({length:12}).map((_,i)=>(
      <line key={'v'+i} x1={i*90} y1={0} x2={i*90} y2={1920}
        stroke="rgba(255,255,255,0.04)" strokeWidth={1}/>
    ))}
  </svg>
</AbsoluteFill>
```

PATTERN E — Fade in/out wrapper for compositing:
```
const totalFrames = durationInFrames;
const fadeIn  = interpolate(frame, [0, 8],  [0, 1], {extrapolateLeft:'clamp',extrapolateRight:'clamp'});
const fadeOut = interpolate(frame, [totalFrames-8, totalFrames], [1, 0], {extrapolateLeft:'clamp',extrapolateRight:'clamp'});
const masterOpacity = Math.min(fadeIn, fadeOut);

// Wrap everything:
<AbsoluteFill style={{opacity: masterOpacity}}>
  ...all content...
</AbsoluteFill>
```

═══════════════════════════════════════════════════════════════════
QUALITY CHECKLIST — VERIFY BEFORE OUTPUTTING
═══════════════════════════════════════════════════════════════════
Before you write the final code, mentally verify:
[ ] Chart origin is bottom-left, line grows left-to-right and upward
[ ] All axis labels are positioned BESIDE their axis, readable size
[ ] Hero numbers are large (120px+) and centered
[ ] Every animation uses clamp on extrapolate
[ ] Component fades in at start and fades out at end
[ ] Background is deep dark, not pure black
[ ] Glow effects applied to primary visual elements
[ ] No diagonal lines unless intentionally designed
[ ] All text has minimum 28px font size
[ ] strokeDasharray/strokeDashoffset used for line drawing animation
"""

def build_code_prompt(component_name: str, remotion_spec: str, intent: dict, duration: float) -> str:
    total_frames = int(duration * FPS)
    color = intent.get("color_palette", {})

    return f"""
{MASTER_SYSTEM_PROMPT}

═══════════════════════════════════════════════════════════════════
YOUR TASK
═══════════════════════════════════════════════════════════════════

Component name: {component_name}
Duration: {duration}s = {total_frames} frames at {FPS}fps
Canvas: {FRAME_WIDTH}x{FRAME_HEIGHT}px (portrait/vertical video)

Color palette to use:
- Background: {color.get('background', '#050A14')}
- Primary: {color.get('primary', '#00F2FF')}
- Secondary: {color.get('secondary', '#FFFFFF')}
- Accent: {color.get('accent', '#0044FF')}

Animation spec:
{remotion_spec}

═══════════════════════════════════════════════════════════════════
OUTPUT
═══════════════════════════════════════════════════════════════════

Write the complete TypeScript component now.
- Start with: import React from 'react';
- End with: export default {component_name};
- NO markdown fences, NO explanation, ONLY code.
""".strip()


# ════════════════════════════════════════════════════════════════════════════
# HELPERS
# ════════════════════════════════════════════════════════════════════════════
def sanitize_component_name(text: str, max_len: int = 40) -> str:
    alnum  = re.sub(r'[^a-zA-Z0-9]+', ' ', text)
    pascal = ''.join(w.capitalize() for w in alnum.split())
    if not pascal:
        pascal = "Scene"
    suffix = hashlib.md5(text.encode()).hexdigest()[:6]
    return f"{pascal[:max_len]}{suffix}"


def sanitize_tsx(raw: str, component_name: str) -> str | None:
    code = raw.strip()
    if "```" in code:
        code = code.split("```")[1]
        if code.startswith(("tsx","typescript","ts","jsx","js")):
            code = code.split("\n", 1)[1]
        code = code.rstrip("`").strip()
    if not code.startswith("import"):
        return None
    # Fix export names
    code = re.sub(r'export (const|function) \w+(?=[\s:(])', f'export const {component_name}', code)
    code = re.sub(r'export default \w+', f'export default {component_name}', code)
    if f"export default {component_name}" not in code:
        code += f"\n\nexport default {component_name};"
    return code


def generate_component(component_name: str, remotion_spec: str, intent: dict, duration: float) -> str:
    prompt   = build_code_prompt(component_name, remotion_spec, intent, duration)
    last_err = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
            if not response or not response.text:
                raise RuntimeError("Empty response")

            code = sanitize_tsx(response.text, component_name)
            if not code:
                raise RuntimeError("TSX validation failed")
            return code

        except Exception as e:
            last_err = e
            print(f"    Attempt {attempt}/{MAX_RETRIES} failed: {e}")
            if attempt >= MAX_RETRIES:
                break
            delay = min(BASE_DELAY * (2 ** (attempt - 1)), MAX_DELAY) + random.uniform(0, 1.5)
            print(f"    Retrying in {delay:.1f}s...")
            time.sleep(delay)

    raise RuntimeError(f"All {MAX_RETRIES} attempts failed: {last_err}")


def write_compositions_ts(compositions: list) -> None:
    content = f"// Auto-generated\nexport const compositions = {json.dumps(compositions, indent=2)} as const;\nexport default compositions;\n"
    path = OUTPUT_DIR / "compositions.ts"
    path.write_text(content, encoding="utf-8")
    print(f"  compositions.ts → {path}")


def write_root_index(compositions: list) -> None:
    lines = ["// Auto-generated"]
    for c in compositions:
        lines.append(f"export {{ {c['component']} }} from './scenes/{c['file']}';")
    path = ROOT_DIR / "index.ts"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  index.ts → {path}")


# ════════════════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════════════════
def main():
    print("=" * 60)
    print("  REMOTION CODE GENERATOR")
    print("=" * 60)

    if not SPECS_PATH.exists():
        print(f"ERROR: {SPECS_PATH} not found. Run prompt_generator.py first.")
        return

    with SPECS_PATH.open("r", encoding="utf-8") as f:
        specs = json.load(f)

    print(f"Loaded {len(specs)} specs\n")

    compositions, generated, failed = [], 0, 0

    for spec in specs:
        idx          = spec.get("index", 0)
        start        = spec.get("start", 0)
        end          = spec.get("end", 0)
        duration     = spec.get("duration") or round(end - start, 3)
        narration    = spec.get("narration", "")
        original     = spec.get("original_prompt", f"Scene{idx}")
        remotion_spec = spec.get("remotion_spec", "")
        intent       = spec.get("intent", {})

        if not remotion_spec:
            print(f"  Skipping #{idx} — no remotion_spec")
            failed += 1
            continue

        component_name = f"Scene{idx:03d}{sanitize_component_name(original)}"
        scene_file     = f"S{idx:03d}.tsx"
        scene_path     = OUTPUT_DIR / scene_file

        print(f"\n{'─'*60}")
        print(f"  #{idx} | {duration:.2f}s | {component_name}")
        print(f"  \"{narration[:65]}\"")

        try:
            code = generate_component(component_name, remotion_spec, intent, duration)
            scene_path.write_text(code, encoding="utf-8")
            print(f"  ✓ {scene_path}")

            compositions.append({
                "id":               f"scene_{idx:03d}",
                "component":        component_name,
                "file":             scene_file.replace(".tsx",""),
                "width":            FRAME_WIDTH,
                "height":           FRAME_HEIGHT,
                "fps":              FPS,
                "durationInFrames": int(duration * FPS),
                "metadata":         {"index":idx,"start":start,"end":end,"duration":duration,"narration":narration}
            })

            spec["render"] = {"component":component_name,"file":scene_file,"fps":FPS,
                               "durationInFrames":int(duration*FPS),"width":FRAME_WIDTH,
                               "height":FRAME_HEIGHT,"success":True}
            generated += 1

        except Exception as e:
            print(f"  ✗ FAILED: {e}")
            spec["render"] = {"success": False, "error": str(e)}
            failed += 1

    if compositions:
        write_compositions_ts(compositions)
        write_root_index(compositions)

    with SPECS_PATH.open("w", encoding="utf-8") as f:
        json.dump(specs, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*60}")
    print(f"  ✓ Generated : {generated}")
    print(f"  ✗ Failed    : {failed}")
    print(f"  Output dir  : {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()