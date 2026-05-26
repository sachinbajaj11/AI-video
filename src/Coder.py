import json
from pathlib import Path
from google import genai
from typing import Dict, Any, Optional
import time
import random

MAX_RETRIES = 5
BASE_DELAY = 2.0
MAX_DELAY = 30.0

# ════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ════════════════════════════════════════════════════════════════════════════
MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyCof0CkHrBw4wGTPOIFhMxP8ZAKv3ARzMU"

EDIT_PLAN_PATH = Path("output/edit_plan.json")
OUTPUT_DIR = Path("remotion-renderer/src/scenes")
ROOT_DIR = Path("remotion-renderer/src")

FRAME_WIDTH = 1080
FRAME_HEIGHT = 1920
FPS = 60

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

client = genai.Client(api_key=API_KEY)

# ════════════════════════════════════════════════════════════════════════════
# REMOTION CODE GENERATION PROMPT
# ════════════════════════════════════════════════════════════════════════════

def build_remotion_prompt(component_name: str, motion_type: str, position: str,width: int,height: int,duration: float,fps: int, motion_prompt: str,) -> str:
  return f"""
You are an ELITE REMOTION DEVELOPER and ANIMATION WIZARD who creates PRODUCTION-GRADE, CINEMATIC motion graphics using React and Remotion.

Your mission: Generate a COMPLETE, READY-TO-USE Remotion component that brings the motion design specification to life with pixel-perfect execution.

═══════════════════════════════════════════════════════════════════════════════
🎯 CRITICAL REQUIREMENTS
═══════════════════════════════════════════════════════════════════════════════

1. OUTPUT FORMAT:
   - Generate ONLY valid TypeScript/React code
   - No markdown, no explanations, no comments outside the code
   - Must be a complete, standalone Remotion component
   - Start with imports, end with export default

2. REMOTION BEST PRACTICES:
   - Use Remotion's timing primitives: spring(), interpolate(), useCurrentFrame(), useVideoConfig()
   - Leverage @remotion/animation-utils for advanced effects
   - Implement smooth, production-quality animations
   - Handle transparency correctly (RGBA values)
   - Use AbsoluteFill for full-screen layouts

3. ANIMATION EXCELLENCE:
   - Follow the 7-part specification structure precisely
   - Implement ALL described animations (entrance, main, hold, exit)
   - Use proper easing functions (Easing.bezier, spring physics)
   - Coordinate multi-element timing exactly as specified
   - Create particle systems, gradients, glows as described

   🚨 COMPONENT NAME (NON-NEGOTIABLE)

- The React component MUST be named EXACTLY:

  {component_name}

- The function declaration MUST use this name
- The final line of the file MUST be:

  export default {component_name};

- DO NOT invent any other component names
- DO NOT rename the component

4. CODE STRUCTURE:
   ```typescript
   import React from 'react';
   import {{ AbsoluteFill, useCurrentFrame, useVideoConfig, spring, interpolate }} from 'remotion';
   import {{ Easing }} from 'remotion';
   
   interface Props {{
     // Define any props needed
   }}
   
   export const {component_name}: React.FC<Props> = () => {{
     const frame = useCurrentFrame();
     const {{ fps, durationInFrames }} = useVideoConfig();
     
     // Implement all animations here
     
     return (
       <AbsoluteFill style={{ backgroundColor: '#0b0f1a' }}>
         {{/* Your animation elements */}}
       </AbsoluteFill>
     );
   }};
   
   export default {component_name};
   ```

5. RESPONSIVE TO SPECIFICATIONS:
   - Extract canvas size from motion specification
   - Implement exact timing sequences
   - Create described visual elements (charts, icons, particles, etc.)
   - Match color schemes and styling precisely
   - Handle position-based rendering (top/background/bottom)

═══════════════════════════════════════════════════════════════════════════════
📊 COMPONENT GENERATION RULES BY TYPE
═══════════════════════════════════════════════════════════════════════════════

TYPE "chart":
- Parse data visualization requirements (bar, line, pie, area, etc.)
- Use SVG for chart rendering
- Animate data points with interpolate()
- Create axis, labels, grid with proper timing
- Implement milestone events at specified percentages

TYPE "icon":
- Create SVG-based icon animations
- Implement morphing, scaling, rotating as described
- Use particle systems for effects
- Build layered compositions with depth
- Synchronize multi-icon sequences

TYPE "highlight":
- Render text with proper typography
- Animate text appearance (fade, slide, type-on effects)
- Create background highlights, underlines, boxes
- Stagger multi-line animations
- Handle numbered lists with badges

TYPE "counter":
- Animate numbers from start to end value
- Use spring() for smooth counting
- Add supporting graphics and emphasis
- Implement formatting (commas, decimals, units)
- Create rich visual context around numbers

═══════════════════════════════════════════════════════════════════════════════
🎨 ANIMATION IMPLEMENTATION PATTERNS
═══════════════════════════════════════════════════════════════════════════════

ENTRANCE ANIMATION (first 0.5-1.0s):
```typescript
const entranceProgress = spring({{
  frame: frame,
  fps,
  config: {{ damping: 100, stiffness: 200, mass: 1 }}
}});

const opacity = interpolate(frame, [0, fps * 0.3], [0, 1], {{
  extrapolateLeft: 'clamp',
  extrapolateRight: 'clamp'
}});
```

MAIN ANIMATION (middle section):
```typescript
const mainStart = fps * 1.0;
const mainDuration = fps * 2.0;
const mainProgress = interpolate(
  frame,
  [mainStart, mainStart + mainDuration],
  [0, 1],
  {{ extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.4, 0.0, 0.2, 1) }}
);
```

HOLD ANIMATION (breathing effects):
```typescript
const holdStart = fps * 3.0;
const breathe = Math.sin((frame - holdStart) / fps * Math.PI) * 0.02 + 1;
const scale = frame > holdStart ? breathe : 1;
```

EXIT ANIMATION (last 0.4-0.8s):
```typescript
const exitStart = durationInFrames - fps * 0.5;
const exitProgress = interpolate(
  frame,
  [exitStart, durationInFrames],
  [1, 0],
  {{ extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }}
);
```

PARTICLE SYSTEMS:
```typescript
const particles = Array.from({{ length: 20 }}).map((_, i) => {{
  const particleProgress = interpolate(
    frame,
    [fps * 1.0 + i * 2, fps * 3.0 + i * 2],
    [0, 1]
  );
  const x = Math.cos(i * 0.5) * particleProgress * 100;
  const y = -particleProgress * 200;
  const opacity = 1 - particleProgress;
  
  return {{ x, y, opacity, key: i }};
}});
```

MILESTONE EVENTS:
```typescript
// At 25% progress
if (mainProgress >= 0.25 && mainProgress < 0.26) {{
  // Trigger burst effect
}}

// At 50% progress
const midpointFlash = mainProgress > 0.5 && mainProgress < 0.52 ? 1 : 0;
```

═══════════════════════════════════════════════════════════════════════════════
🎬 POSITION-BASED RENDERING
═══════════════════════════════════════════════════════════════════════════════

POSITION "top" (960px height):
```typescript
<AbsoluteFill style={{ backgroundColor: 'transparent' }}>
  <div style={{
    position: 'absolute',
    top: 0,
    left: 0,
    width: 1080,
    height: 960,
    backgroundColor: '#0b0f1a',
    overflow: 'hidden'
  }}>
    {{/* Animation content */}}
  </div>
</AbsoluteFill>
```

POSITION "background" (1920px height):
```typescript
<AbsoluteFill style={{ backgroundColor: '#0b0f1a'}}>
  {{/* Full screen content */}}
</AbsoluteFill>
```

POSITION "bottom" (960px height):
```typescript
<AbsoluteFill style={{ backgroundColor: 'transparent' }}>
  <div style={{
    position: 'absolute',
    bottom: 0,
    left: 0,
    width: 1080,
    height: 960,
    backgroundColor: '#0b0f1a',
    overflow: 'hidden'
  }}>
    {{/* Animation content */}}
  </div>
</AbsoluteFill>
```

═══════════════════════════════════════════════════════════════════════════════
📐 CHART GENERATION EXAMPLES
═══════════════════════════════════════════════════════════════════════════════

LINE CHART:
```typescript
const dataPoints = [
  {{ x: 200, y: 700, value: 50 }},
  {{ x: 400, y: 600, value: 65 }},
  {{ x: 600, y: 500, value: 85 }},
  {{ x: 800, y: 400, value: 105 }},
  {{ x: 1000, y: 300, value: 120 }}
];

const pathLength = 1000; // Total path length
const drawProgress = interpolate(mainProgress, [0, 1], [0, pathLength]);

<svg width="1080" height="960">
  <path
    d={{`M ${{dataPoints.map((p, i) => `${{p.x}},${{p.y}}`).join(' L ')}}`}}
    stroke="#00d4ff"
    strokeWidth="4"
    fill="none"
    strokeDasharray={{pathLength}}
    strokeDashoffset={{pathLength - drawProgress}}
  />
</svg>
```

BAR CHART:
```typescript
const bars = [
  {{ label: '2020', value: 50, x: 200 }},
  {{ label: '2021', value: 65, x: 400 }},
  {{ label: '2022', value: 85, x: 600 }},
  {{ label: '2023', value: 105, x: 800 }},
  {{ label: '2024', value: 120, x: 1000 }}
];

{{bars.map((bar, i) => {{
  const barHeight = interpolate(
    mainProgress,
    [i * 0.2, i * 0.2 + 0.2],
    [0, bar.value * 3],
    {{ extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }}
  );
  
  return (
    <rect
      key={{i}}
      x={{bar.x - 40}}
      y={{800 - barHeight}}
      width={80}
      height={{barHeight}}
      fill="#00d4ff"
      rx={4}
    />
  );
}})}}
```

PIE CHART:
```typescript
const segments = [
  {{ percent: 40, color: '#ff6b6b', startAngle: 0 }},
  {{ percent: 30, color: '#4ecdc4', startAngle: 144 }},
  {{ percent: 30, color: '#45b7d1', startAngle: 252 }}
];

const drawSegment = (percent: number, startAngle: number, color: string) => {{
  const radius = 200;
  const cx = 540;
  const cy = 480;
  const angle = (percent / 100) * 360 * mainProgress;
  const endAngle = startAngle + angle;
  
  const x1 = cx + radius * Math.cos((startAngle - 90) * Math.PI / 180);
  const y1 = cy + radius * Math.sin((startAngle - 90) * Math.PI / 180);
  const x2 = cx + radius * Math.cos((endAngle - 90) * Math.PI / 180);
  const y2 = cy + radius * Math.sin((endAngle - 90) * Math.PI / 180);
  
  const largeArc = angle > 180 ? 1 : 0;
  
  return (
    <path
      d={{`M ${{cx}},${{cy}} L ${{x1}},${{y1}} A ${{radius}},${{radius}} 0 ${{largeArc}},1 ${{x2}},${{y2}} Z`}}
      fill={{color}}
    />
  );
}};
```

═══════════════════════════════════════════════════════════════════════════════
🎭 ADVANCED EFFECTS
═══════════════════════════════════════════════════════════════════════════════

GLOW EFFECT:
```typescript
<filter id="glow">
  <feGaussianBlur stdDeviation={{glowIntensity}} result="coloredBlur"/>
  <feMerge>
    <feMergeNode in="coloredBlur"/>
    <feMergeNode in="SourceGraphic"/>
  </feMerge>
</filter>
```

PARTICLE SYSTEM:
```typescript
const ParticleSystem: React.FC<{{ count: number; progress: number }}> = ({{ count, progress }}) => {{
  return (
    <>
      {{Array.from({{ length: count }}).map((_, i) => {{
        const angle = (i / count) * Math.PI * 2;
        const distance = progress * 200;
        const x = 540 + Math.cos(angle) * distance;
        const y = 480 + Math.sin(angle) * distance;
        const opacity = 1 - progress;
        
        return (
          <circle
            key={{i}}
            cx={{x}}
            cy={{y}}
            r={4}
            fill="#00d4ff"
            opacity={{opacity}}
          />
        );
      }})}}
    </>
  );
}};
```

GRADIENT BACKGROUNDS:
```typescript
<defs>
  <linearGradient id="bgGradient" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stopColor="#0f1820" stopOpacity={{entranceProgress}} />
    <stop offset="100%" stopColor="#04070e" stopOpacity={{entranceProgress}} />
  </linearGradient>
</defs>
<rect width="1080" height="960" fill="url(#bgGradient)" />
```

TEXT ANIMATION:
```typescript
const TypeOnText: React.FC<{{ text: string; progress: number }}> = ({{ text, progress }}) => {{
  const visibleChars = Math.floor(text.length * progress);
  
  return (
    <text
      x="540"
      y="480"
      fontSize="48"
      fill="white"
      textAnchor="middle"
    >
      {{text.substring(0, visibleChars)}}
    </text>
  );
}};
```

═══════════════════════════════════════════════════════════════════════════════
⚡ YOUR TASK
═══════════════════════════════════════════════════════════════════════════════

Given the motion specification below, generate a COMPLETE Remotion component that:

1. ✅ Implements ALL 7 parts of the specification (Initial State, Entrance, Main Animation, Active State, Hold & Exit)
2. ✅ Uses proper Remotion timing primitives (useCurrentFrame, interpolate, spring)
3. ✅ Handles transparency correctly (starts transparent, fades in, fades out to transparent)
4. ✅ Matches the described visual style and creative approach
5. ✅ Creates all described elements (charts, icons, particles, text, backgrounds)
6. ✅ Implements exact timing sequences and milestone events
7. ✅ Uses the correct canvas size and position from the motion metadata
8. ✅ Exports a ready-to-use React component

IMPORTANT RULES:
- Output ONLY the code, no explanations
- Use TypeScript and React
- Import from 'remotion' package
- Component must be self-contained and complete
- Follow Remotion best practices
- Create production-quality, cinematic animations
- Match the specification EXACTLY

═══════════════════════════════════════════════════════════════════════════════
INPUT MOTION SPECIFICATION
═══════════════════════════════════════════════════════════════════════════════

TYPE: {motion_type}
POSITION: {position}
CANVAS SIZE: {width}×{height}
DURATION: {duration} seconds
FPS: {fps}

MOTION DESIGN SPECIFICATION:
{motion_prompt}

═══════════════════════════════════════════════════════════════════════════════
OUTPUT
═══════════════════════════════════════════════════════════════════════════════

Generate the complete Remotion component code now:
"""

# ════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ════════════════════════════════════════════════════════════════════════════

def sanitize_filename(text: str) -> str:
    """Create a safe filename from text."""
    # Take first 50 chars, replace spaces/special chars
    safe = "".join(c if c.isalnum() or c in ('-', '_') else '_' for c in text[:50])
    return safe.strip('_') or 'scene'


import hashlib

def sanitize_component_name(text: str, max_len: int = 40) -> str:
    # Keep only alphanumerics
    alnum = re.sub(r'[^a-zA-Z0-9]+', ' ', text)

    # Convert to PascalCase
    pascal = ''.join(word.capitalize() for word in alnum.split())

    if not pascal:
        pascal = "Scene"

    # Prevent name collisions
    hash_suffix = hashlib.md5(text.encode("utf-8")).hexdigest()[:6]

    return f"{pascal[:max_len]}{hash_suffix}"

def get_alignment_from_position(position: str) -> str:
    """Convert position to alignment for render metadata."""
    mapping = {
        'top': 'top',
        'background': 'center',
        'bottom': 'bottom'
    }
    return mapping.get(position, 'center')

def create_remotion_component_with_retry(
    motion_type: str,
    position: str,
    width: int,
    height: int,
    duration: float,
    motion_prompt: str,
    component_name: str
) -> str:
    """
    Generate Remotion component code with retry on transient failures.
    """

    prompt = build_remotion_prompt(
        component_name=component_name,
        motion_type=motion_type,
        position=position,
        width=width,
        height=height,
        duration=duration,
        fps=FPS,
        motion_prompt=motion_prompt,
    )

    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if not response or not response.text:
                raise RuntimeError("Empty LLM response")

            code = response.text.strip()

            # Strip markdown fences
            if code.startswith("```"):
                code = code.split("\n", 1)[1]
                if code.endswith("```"):
                    code = code.rsplit("\n", 1)[0]

            code = code.replace("SceneName", component_name)
            code = code.replace(
                "export const SceneName",
                f"export const {component_name}"
            )
            code = code.replace(
                "export default SceneName",
                f"export default {component_name}"
            )

            return code

        except Exception as e:
            last_error = e

            if attempt >= MAX_RETRIES:
                break

            # Exponential backoff + jitter
            delay = min(BASE_DELAY * (2 ** (attempt - 1)), MAX_DELAY)
            delay += random.uniform(0, 1.5)

            time.sleep(delay)

    # HARD FAIL after retries
    raise RuntimeError(
        f"❌ Failed to generate {component_name} after {MAX_RETRIES} attempts: {last_error}"
    )

def create_composition_config(
    sentence_id: int,
    component_name: str,
    width: int,
    height: int,
    duration_frames: int,
    alignment: str
) -> Dict[str, Any]:
    """Create Remotion composition configuration."""
    return {
        "id": f"scene_{sentence_id}",
        "component": component_name,
        "width": width,
        "height": height,
        "fps": FPS,
        "durationInFrames": duration_frames,
        "metadata": {
            "alignment": alignment,
            "sentenceId": sentence_id
        }
    }

# ════════════════════════════════════════════════════════════════════════════
# MAIN EXECUTION
# ════════════════════════════════════════════════════════════════════════════

import re

def make_remotion_id(component_name: str) -> str:
    # Replace underscores with hyphens
    safe = component_name.replace("_", "-")
    # Remove anything not allowed
    safe = re.sub(r"[^a-zA-Z0-9\-一-龯ぁ-んァ-ン]", "", safe)
    return safe

def sanitize_tsx_output(raw: str, component_name: str) -> str | None:
    """
    Extract valid TSX code from LLM output.
    Returns cleaned code or None if invalid.
    """

    if not raw:
        return None

    lines = raw.splitlines()
    cleaned = []

    export_line = f"export default {component_name}"

    for line in lines:
        cleaned.append(line)
        if export_line in line:
            break

    code = "\n".join(cleaned).strip()

    # 🔒 Hard validation
    if not code.startswith("import"):
        return None

    if export_line not in code:
        return None

    # 🚫 Detect explanation leakage
    forbidden_markers = [
        "说明",
        "解释",
        "Here is",
        "Explanation",
        "展现",
        "设计",
        "SPECIFICATION",
        "—",
    ]

    for marker in forbidden_markers:
        if marker in code:
            return None

    return code

def make_scene_filename(idx: int) -> str:
    return f"S{idx+1:03d}.tsx"

def update_index_file(path, new_content):
    if not path.exists():
        raise RuntimeError("index.ts does not exist")

    old = path.read_text(encoding="utf-8")

    Main_Script = """
      import { registerRoot } from "remotion";
      import { RemotionRoot } from "./Root";

      registerRoot(RemotionRoot);
      """

    updated = (
       Main_Script
        + "\n"
        + new_content.strip()
        + "\n"
    )

    path.write_text(updated, encoding="utf-8")

def main():

    if not EDIT_PLAN_PATH.exists():
        return

    with EDIT_PLAN_PATH.open("r", encoding="utf-8") as f:
        edit_plan = json.load(f)

    generated_count = 0
    compositions = []

    try:
        for idx, block in enumerate(edit_plan):
            if "render" in block:
              continue
            
            motion = block.get("motion")
            if not motion:
                continue

            motion_prompt_text = motion.get("prompt")
            if not motion_prompt_text:
                continue

            motion_type = motion.get("type", "icon")
            position = motion.get("position", "top")
            cover = motion.get("cover", {})

            start = block.get("start", 0)
            end = block.get("end", 3)
            duration = end - start
            duration_frames = int(duration * FPS)

            width = cover.get("width", FRAME_WIDTH)
            height = cover.get("height", FRAME_HEIGHT)

            sentence_text = block.get("text", f"Scene {idx + 1}")
            scene_index = f"{idx+1:03d}"
            component_name = f"Scene{scene_index}{sanitize_component_name(sentence_text)}"

            scene_filename = make_scene_filename(idx)
            scene_filepath = OUTPUT_DIR / scene_filename

            raw_code = create_remotion_component_with_retry(
                motion_type=motion_type,
                position=position,
                width=width,
                height=height,
                duration=duration,
                motion_prompt=motion_prompt_text,
                component_name=component_name
            )

            clean_code = sanitize_tsx_output(raw_code, component_name)

            if clean_code is None:
                continue

            with scene_filepath.open("w", encoding="utf-8") as f:
                f.write(clean_code)

            compositions.append({
                "id": make_remotion_id(component_name),   
                "component": component_name,
                "file": scene_filename.replace(".tsx", ""),
                "width": width,
                "height": height,
                "fps": FPS,
                "durationInFrames": duration_frames,
                "metadata": {
                    "alignment": get_alignment_from_position(position),
                    "sentenceId": idx
                }
            })

            block["render"] = {
                "component": component_name,
                "file": scene_filename,
                "fps": FPS,
                "durationInFrames": duration_frames,
                "width": width,
                "height": height,
                "alignment": get_alignment_from_position(position)
            }

            generated_count += 1
            print(f"Generated {generated_count}")

    finally:
      if compositions:
          # compositions.ts
          compositions_path = OUTPUT_DIR / "compositions.ts"
          ts_content = (
              "const compositions = "
              + json.dumps(compositions, indent=2)
              + ";\n\nexport default compositions;\n"
          )
          with compositions_path.open("w", encoding="utf-8") as f:
              f.write(ts_content)

          # index.ts (for animation exports only)
          index_content = generate_index_file(compositions)
          update_index_file(ROOT_DIR / "index.ts", index_content)


      # 💾 WRITE UPDATED EDIT PLAN BACK TO DISK
      with EDIT_PLAN_PATH.open("w", encoding="utf-8") as f:
          json.dump(edit_plan, f, indent=2, ensure_ascii=False)


def generate_index_file(compositions: list) -> str:
    lines = [
        "// Auto-generated. Do not edit.",
        ""
    ]

    for comp in compositions:
        lines.append(
            f"export {{ default as {comp['component']} }} from './scenes/{comp['file']}';"
        )

    return "\n".join(lines)

if __name__ == "__main__":
    main()