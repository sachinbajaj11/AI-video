import json
from pathlib import Path
from google import genai
from typing import Dict, Any, List
import time
import random
import re
import hashlib

# ════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ════════════════════════════════════════════════════════════════════════════
MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyBzDGldfMOKHrMF7tZhUMs2-bXKMeXvtD4"

MASTER_MOTION_PATH = Path("output/master_motion_prompt.json")
OUTPUT_DIR = Path("remotion-renderer/src/scenes")
ROOT_DIR = Path("remotion-renderer/src")

MAX_RETRIES = 5
BASE_DELAY = 2.0
MAX_DELAY = 30.0

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

client = genai.Client(api_key=API_KEY)

# ════════════════════════════════════════════════════════════════════════════
# MASTER REMOTION GENERATION PROMPT
# ════════════════════════════════════════════════════════════════════════════

def build_master_remotion_prompt(
    component_name: str,
    video_meta: Dict[str, Any],
    theme: Dict[str, Any],
    segments: List[Dict[str, Any]],
    continuity_elements: List[Dict[str, Any]]
) -> str:
    """
    Generate a comprehensive Remotion prompt that creates a single component
    for the entire video with all segments orchestrated together.
    """
    
    segments_json = json.dumps(segments, indent=2)
    continuity_json = json.dumps(continuity_elements, indent=2)
    
    return f"""
You are an ELITE REMOTION DEVELOPER creating a SINGLE, COHESIVE VIDEO COMPOSITION that orchestrates multiple animated segments into one seamless experience.

Your mission: Generate ONE COMPLETE Remotion component that renders the entire video with all segments, transitions, and continuity elements perfectly synchronized.

═══════════════════════════════════════════════════════════════════════════════
🎯 CRITICAL REQUIREMENTS
═══════════════════════════════════════════════════════════════════════════════

1. SINGLE COMPONENT ARCHITECTURE:
   - Create ONE React component that handles ALL segments
   - Use Remotion's <Sequence> to orchestrate timing
   - Each segment renders at its specified time_range
   - Smooth transitions between segments
   - Continuity elements persist across multiple segments

2. COMPONENT NAME (NON-NEGOTIABLE):
   - Component MUST be named: {component_name}
   - Export statement MUST be: export default {component_name};
   - Do NOT use any other name

3. OUTPUT FORMAT:
   - ONLY valid TypeScript/React code
   - No markdown, no explanations, no comments outside code
   - Complete, standalone Remotion component
   - Start with imports, end with export default

4. REMOTION STRUCTURE:
   ```typescript
   import React from 'react';
   import {{ 
     AbsoluteFill, 
     useCurrentFrame, 
     useVideoConfig, 
     Sequence,
     spring, 
     interpolate 
   }} from 'remotion';
   import {{ Easing }} from 'remotion';

   export const {component_name}: React.FC = () => {{
     const frame = useCurrentFrame();
     const {{ fps }} = useVideoConfig();
     
     return (
       <AbsoluteFill style={{{{ backgroundColor: '#020617' }}}}>
         {{/* Continuity elements that persist across segments */}}
         <ContinuityLayer frame={{frame}} fps={{fps}} />
         
         {{/* Individual segments using Sequence */}}
         <Sequence from={{segment1StartFrame}} durationInFrames={{segment1Duration}}>
           <Segment1 />
         </Sequence>
         
         <Sequence from={{segment2StartFrame}} durationInFrames={{segment2Duration}}>
           <Segment2 />
         </Sequence>
         
         {{/* ... more segments ... */}}
       </AbsoluteFill>
     );
   }};
   
   export default {component_name};
   ```

═══════════════════════════════════════════════════════════════════════════════
📊 VIDEO METADATA
═══════════════════════════════════════════════════════════════════════════════

Total Duration: {video_meta.get('video_duration', 0)} seconds
Canvas: {video_meta.get('canvas', {}).get('width', 1080)}×{video_meta.get('canvas', {}).get('height', 1920)}
FPS: {video_meta.get('fps', 30)}
Total Segments: {video_meta.get('total_segments', 0)}

═══════════════════════════════════════════════════════════════════════════════
🎨 THEME & DESIGN SYSTEM
═══════════════════════════════════════════════════════════════════════════════

Visual Style: {theme.get('visual_style', 'minimal')}
Animation Style: {theme.get('animation_style', 'smooth')}

Color Palette:
- Primary: {theme.get('color_palette', {}).get('primary', '#22D3EE')}
- Secondary: {theme.get('color_palette', {}).get('secondary', '#0F172A')}
- Accent: {theme.get('color_palette', {}).get('accent', '#F59E0B')}
- Background: {theme.get('color_palette', {}).get('background', '#020617')}
- Text: {theme.get('color_palette', {}).get('text', '#F8FAFC')}

Typography:
- Heading: {theme.get('typography', {}).get('heading', {}).get('family', 'Inter')} {theme.get('typography', {}).get('heading', {}).get('weight', 700)} {theme.get('typography', {}).get('heading', {}).get('size', 48)}px
- Body: {theme.get('typography', {}).get('body', {}).get('family', 'Inter')} {theme.get('typography', {}).get('body', {}).get('weight', 400)} {theme.get('typography', {}).get('body', {}).get('size', 24)}px
- Caption: {theme.get('typography', {}).get('caption', {}).get('family', 'Inter')} {theme.get('typography', {}).get('caption', {}).get('weight', 300)} {theme.get('typography', {}).get('caption', {}).get('size', 16)}px

Design Philosophy:
{theme.get('design_philosophy', 'Create cohesive, engaging visual experience')}

═══════════════════════════════════════════════════════════════════════════════
🎬 SEGMENTS SPECIFICATION
═══════════════════════════════════════════════════════════════════════════════

{segments_json}

═══════════════════════════════════════════════════════════════════════════════
🔄 CONTINUITY ELEMENTS
═══════════════════════════════════════════════════════════════════════════════

{continuity_json}

═══════════════════════════════════════════════════════════════════════════════
📐 IMPLEMENTATION GUIDELINES
═══════════════════════════════════════════════════════════════════════════════

1. SEGMENT IMPLEMENTATION:
   
   For each segment in the segments array:
   
   a) Calculate timing:
   ```typescript
   const startFrame = Math.floor(segment.time_range.start * fps);
   const endFrame = Math.floor(segment.time_range.end * fps);
   const duration = endFrame - startFrame;
   ```
   
   b) Handle visibility modes:
   
   FULL_SCREEN: Fill entire 1080×1920 canvas
   ```typescript
   <AbsoluteFill style={{{{ backgroundColor: theme.background }}}}>
     {{/* Full screen content */}}
   </AbsoluteFill>
   ```
   
   HALF_TOP: Top 960px, bottom transparent for speaker
   ```typescript
   <AbsoluteFill style={{{{ backgroundColor: 'transparent' }}}}>
     <div style={{{{
       position: 'absolute',
       top: 0,
       width: 1080,
       height: 960,
       backgroundColor: theme.background
     }}}}>
       {{/* Top half content */}}
     </div>
   </AbsoluteFill>
   ```
   
   HALF_BOTTOM: Bottom 960px, top transparent for speaker
   ```typescript
   <AbsoluteFill style={{{{ backgroundColor: 'transparent' }}}}>
     <div style={{{{
       position: 'absolute',
       bottom: 0,
       width: 1080,
       height: 960,
       backgroundColor: theme.background
     }}}}>
       {{/* Bottom half content */}}
     </div>
   </AbsoluteFill>
   ```
   
   TRANSPARENT: No graphics, speaker fully visible
   ```typescript
   <AbsoluteFill style={{{{ backgroundColor: 'transparent' }}}} />
   ```

2. ELEMENT RENDERING:
   
   For each element in segment.elements:
   
   ```typescript
   const elementFrame = frame - segmentStartFrame;
   
   // Entrance animation
   const entranceProgress = interpolate(
     elementFrame,
     [element.animation.entrance.start_frame, 
      element.animation.entrance.start_frame + element.animation.entrance.duration_frames],
     [0, 1],
     {{ extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }}
   );
   
   // Apply element's appearance and animation
   const opacity = element.appearance.opacity * entranceProgress;
   const transform = `translate(${{element.layout.position.x}}px, ${{element.layout.position.y}}px)`;
   ```

3. CHART/GRAPH GENERATION:
   
   Based on visualization.type and visualization.subtype:
   
   - "chart" + "line_chart" → Animated line graph
   - "chart" + "bar_chart" → Animated bar chart
   - "chart" + "pie_chart" → Animated pie/donut chart
   - "chart" + "gauge" → Animated gauge/meter
   - "chart" + "donut_chart" → Animated donut chart
   
   Use SVG for precision, animate with interpolate()

4. MOTION GRAPHICS:
   
   Based on visualization.type and visualization.subtype:
   
   - "motion_graphic" + "flow_diagram" → Animated process flow
   - "motion_graphic" + "icon_morph" → Icon transformations
   - "motion_graphic" + "particle_system" → Particle animations
   - "motion_graphic" + "geometric_abstraction" → Abstract shapes
   - "motion_graphic" + "scene_building" → Environment creation

5. TEXT ANIMATION:
   
   - "text_animation" + "kinetic_typography" → Animated text
   - Implement entrance effects (fade, slide, type-on)
   - Handle multi-line and list formatting

6. TRANSITIONS:
   
   Implement segment.transitions.transition_to_next:
   - "fade": Crossfade between segments
   - "slide": Slide transition
   - "zoom": Zoom in/out
   - "cut": Hard cut (no transition)

7. CONTINUITY ELEMENTS:
   
   Render elements that persist across segments:
   - Progress bar: Shows video progress
   - Step counter: Tracks which step user is on
   - Background patterns: Consistent visual thread
   
   Check continuity_elements.segments array to determine when to show

═══════════════════════════════════════════════════════════════════════════════
⚡ DATA VISUALIZATION EXAMPLES
═══════════════════════════════════════════════════════════════════════════════

DONUT CHART (for percentage data):
```typescript
const DonutChart: React.FC<{{ value: number; progress: number }}> = ({{ value, progress }}) => {{
  const radius = 200;
  const strokeWidth = 60;
  const circumference = 2 * Math.PI * radius;
  const fillPercent = (value / 100) * progress;
  const dashOffset = circumference * (1 - fillPercent);
  
  return (
    <svg width="600" height="600" viewBox="0 0 600 600">
      <circle
        cx="300"
        cy="300"
        r={{radius}}
        fill="transparent"
        stroke="#1e293b"
        strokeWidth={{strokeWidth}}
      />
      <circle
        cx="300"
        cy="300"
        r={{radius}}
        fill="transparent"
        stroke="#22D3EE"
        strokeWidth={{strokeWidth}}
        strokeDasharray={{circumference}}
        strokeDashoffset={{dashOffset}}
        transform="rotate(-90 300 300)"
        strokeLinecap="round"
      />
      <text
        x="300"
        y="320"
        textAnchor="middle"
        fontSize="84"
        fontWeight="800"
        fill="#F8FAFC"
      >
        {{Math.round(value * progress)}}%
      </text>
    </svg>
  );
}};
```

LINE CHART (for trends):
```typescript
const LineChart: React.FC<{{ data: any[]; progress: number }}> = ({{ data, progress }}) => {{
  const width = 800;
  const height = 400;
  const padding = 60;
  
  const points = data.map((d, i) => ({{
    x: padding + (i / (data.length - 1)) * (width - 2 * padding),
    y: height - padding - ((d.value / 100) * (height - 2 * padding))
  }}));
  
  const pathLength = points.length * 100;
  const drawLength = pathLength * progress;
  
  const pathD = points.map((p, i) => 
    `${{i === 0 ? 'M' : 'L'}} ${{p.x}},${{p.y}}`
  ).join(' ');
  
  return (
    <svg width={{width}} height={{height}}>
      <path
        d={{pathD}}
        stroke="#22D3EE"
        strokeWidth="4"
        fill="none"
        strokeDasharray={{pathLength}}
        strokeDashoffset={{pathLength - drawLength}}
      />
    </svg>
  );
}};
```

GAUGE METER:
```typescript
const GaugeMeter: React.FC<{{ value: number; progress: number }}> = ({{ value, progress }}) => {{
  const angle = (value / 100) * 180 * progress - 90;
  
  return (
    <svg width="500" height="300" viewBox="0 0 500 300">
      <path
        d="M 50 250 A 200 200 0 0 1 450 250"
        stroke="#1e293b"
        strokeWidth="20"
        fill="none"
      />
      <path
        d="M 50 250 A 200 200 0 0 1 450 250"
        stroke="#22D3EE"
        strokeWidth="20"
        fill="none"
        strokeDasharray="628"
        strokeDashoffset={{628 * (1 - progress)}}
      />
      <line
        x1="250"
        y1="250"
        x2={{250 + Math.cos(angle * Math.PI / 180) * 180}}
        y2={{250 + Math.sin(angle * Math.PI / 180) * 180}}
        stroke="#F59E0B"
        strokeWidth="4"
      />
    </svg>
  );
}};
```

═══════════════════════════════════════════════════════════════════════════════
🎭 MOTION GRAPHICS EXAMPLES
═══════════════════════════════════════════════════════════════════════════════

FLOW DIAGRAM:
```typescript
const FlowDiagram: React.FC<{{ progress: number }}> = ({{ progress }}) => {{
  const stages = [
    {{ x: 200, label: 'Input' }},
    {{ x: 540, label: 'Process' }},
    {{ x: 880, label: 'Output' }}
  ];
  
  return (
    <svg width="1080" height="960">
      {{stages.map((stage, i) => (
        <g key={{i}}>
          <circle
            cx={{stage.x}}
            cy="480"
            r="80"
            fill="#22D3EE"
            opacity={{interpolate(progress, [i * 0.3, i * 0.3 + 0.2], [0, 1])}}
          />
          {{i < stages.length - 1 && (
            <line
              x1={{stage.x + 80}}
              y1="480"
              x2={{stages[i + 1].x - 80}}
              y2="480"
              stroke="#F59E0B"
              strokeWidth="4"
              strokeDasharray="10"
              opacity={{interpolate(progress, [i * 0.3 + 0.2, i * 0.3 + 0.4], [0, 1])}}
            />
          )}}
        </g>
      ))}}
    </svg>
  );
}};
```

PARTICLE SYSTEM:
```typescript
const ParticleSystem: React.FC<{{ progress: number }}> = ({{ progress }}) => {{
  const particles = Array.from({{ length: 50 }}).map((_, i) => {{
    const angle = (i / 50) * Math.PI * 2;
    const distance = progress * 300;
    const x = 540 + Math.cos(angle) * distance;
    const y = 960 + Math.sin(angle) * distance;
    const opacity = Math.max(0, 1 - progress);
    
    return {{ x, y, opacity, key: i }};
  }});
  
  return (
    <svg width="1080" height="1920">
      {{particles.map(p => (
        <circle
          key={{p.key}}
          cx={{p.x}}
          cy={{p.y}}
          r="4"
          fill="#22D3EE"
          opacity={{p.opacity}}
        />
      ))}}
    </svg>
  );
}};
```

ICON TRANSFORMATION:
```typescript
const IconMorph: React.FC<{{ progress: number }}> = ({{ progress }}) => {{
  const scale1 = interpolate(progress, [0, 0.3], [1, 0], {{ extrapolateRight: 'clamp' }});
  const scale2 = interpolate(progress, [0.3, 0.7], [0, 1, 0], {{ extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }});
  const scale3 = interpolate(progress, [0.7, 1], [0, 1], {{ extrapolateLeft: 'clamp' }});
  
  return (
    <g>
      {{/* Icon 1 */}}
      <circle cx="540" cy="960" r="100" fill="#22D3EE" transform={{`scale(${{scale1}})`}} />
      
      {{/* Icon 2 */}}
      <rect x="490" y="910" width="100" height="100" fill="#F59E0B" transform={{`scale(${{scale2}})`}} />
      
      {{/* Icon 3 */}}
      <polygon points="540,860 640,1010 440,1010" fill="#10B981" transform={{`scale(${{scale3}})`}} />
    </g>
  );
}};
```

═══════════════════════════════════════════════════════════════════════════════
⚡ YOUR EXECUTION TASK
═══════════════════════════════════════════════════════════════════════════════

Generate ONE COMPLETE Remotion component that:

1. ✅ Uses <Sequence> to orchestrate all {video_meta.get('total_segments', 0)} segments
2. ✅ Implements each segment based on its specification
3. ✅ Renders correct visualization type (chart, motion_graphic, text, image)
4. ✅ Handles all visibility modes (FULL_SCREEN, HALF_TOP, HALF_BOTTOM, TRANSPARENT)
5. ✅ Creates smooth transitions between segments
6. ✅ Renders continuity elements that persist across segments
7. ✅ Uses theme colors, typography, and design philosophy
8. ✅ Implements all elements with proper animations (entrance, active, exit)
9. ✅ Maintains timing precision (start_frame, duration_frames)
10. ✅ Creates professional, cinematic quality output

CRITICAL RULES:
- Component name MUST be: {component_name}
- Output ONLY code, no explanations
- Use TypeScript and React
- Must be complete and runnable
- Follow Remotion best practices
- Match specifications EXACTLY

BEGIN GENERATING THE COMPLETE REMOTION COMPONENT NOW:
"""

# ════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ════════════════════════════════════════════════════════════════════════════

def sanitize_component_name(text: str) -> str:
    """Create a valid React component name."""
    # Remove special characters, keep alphanumeric
    clean = re.sub(r'[^a-zA-Z0-9]', '', text)
    # Ensure starts with capital letter
    if not clean or not clean[0].isupper():
        clean = 'Scene' + clean
    return clean[:50]  # Limit length

def sanitize_tsx_output(raw: str, component_name: str) -> str:
    """Clean and validate TSX output from LLM."""
    if not raw:
        return None
    
    # Remove markdown fences
    code = raw.strip()
    if code.startswith("```"):
        lines = code.split("\n")
        code = "\n".join(lines[1:])
    if code.endswith("```"):
        code = code.rsplit("\n", 1)[0]
    
    code = code.strip()
    
    # Validate it starts with import
    if not code.startswith("import"):
        return None
    
    # Validate it has the correct export
    export_line = f"export default {component_name}"
    if export_line not in code:
        return None
    
    return code

def generate_remotion_component_with_retry(
    component_name: str,
    video_meta: Dict[str, Any],
    theme: Dict[str, Any],
    segments: List[Dict[str, Any]],
    continuity_elements: List[Dict[str, Any]]
) -> str:
    """Generate Remotion component with retry logic."""
    
    prompt = build_master_remotion_prompt(
        component_name=component_name,
        video_meta=video_meta,
        theme=theme,
        segments=segments,
        continuity_elements=continuity_elements
    )
    
    last_error = None
    
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"   Attempt {attempt}/{MAX_RETRIES}...")
            
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            
            if not response or not response.text:
                raise RuntimeError("Empty LLM response")
            
            raw_code = response.text.strip()
            clean_code = sanitize_tsx_output(raw_code, component_name)
            
            if clean_code is None:
                raise RuntimeError("Invalid TSX output from LLM")
            
            print(f"   ✅ Generated successfully on attempt {attempt}")
            return clean_code
            
        except Exception as e:
            last_error = e
            print(f"   ⚠️  Attempt {attempt} failed: {str(e)[:100]}")
            
            if attempt >= MAX_RETRIES:
                break
            
            # Exponential backoff with jitter
            delay = min(BASE_DELAY * (2 ** (attempt - 1)), MAX_DELAY)
            delay += random.uniform(0, 1.5)
            print(f"   Waiting {delay:.1f}s before retry...")
            time.sleep(delay)
    
    raise RuntimeError(
        f"Failed to generate {component_name} after {MAX_RETRIES} attempts. "
        f"Last error: {last_error}"
    )

# ════════════════════════════════════════════════════════════════════════════
# MAIN EXECUTION
# ════════════════════════════════════════════════════════════════════════════

def main():
    print("🎬 Master Motion to Remotion Code Generator")
    print("=" * 80)
    
    # Load master motion prompt
    if not MASTER_MOTION_PATH.exists():
        print(f"❌ Master motion file not found: {MASTER_MOTION_PATH}")
        print("   Please run generate_master_motion_prompt.py first")
        return
    
    print(f"📂 Loading master motion from: {MASTER_MOTION_PATH}")
    
    with MASTER_MOTION_PATH.open("r", encoding="utf-8") as f:
        master_motion = json.load(f)
    
    # Extract components
    video_meta = master_motion.get("meta", {})
    theme = master_motion.get("theme", {})
    segments = master_motion.get("segments", [])
    continuity_elements = master_motion.get("continuity_elements", [])
    
    print(f"✅ Loaded {len(segments)} segments")
    print(f"   Duration: {video_meta.get('video_duration', 0)}s")
    print(f"   Canvas: {video_meta.get('canvas', {}).get('width', 1080)}×{video_meta.get('canvas', {}).get('height', 1920)}")
    print(f"   FPS: {video_meta.get('fps', 30)}")
    
    # Generate component name
    component_name = "MasterVideoComposition"
    component_file = "MasterVideo.tsx"
    
    print(f"\n🎨 Generating Remotion component: {component_name}")
    print(f"   Output file: {component_file}")
    
    try:
        # Generate the master component
        component_code = generate_remotion_component_with_retry(
            component_name=component_name,
            video_meta=video_meta,
            theme=theme,
            segments=segments,
            continuity_elements=continuity_elements
        )
        
        # Save component file
        output_path = OUTPUT_DIR / component_file
        with output_path.open("w", encoding="utf-8") as f:
            f.write(component_code)
        
        print(f"\n✅ Component generated successfully!")
        print(f"   Saved to: {output_path}")
        
        # Generate composition config
        composition = {
            "id": "master-video",
            "component": component_name,
            "file": component_file.replace(".tsx", ""),
            "width": video_meta.get('canvas', {}).get('width', 1080),
            "height": video_meta.get('canvas', {}).get('height', 1920),
            "fps": video_meta.get('fps', 30),
            "durationInFrames": int(video_meta.get('video_duration', 0) * video_meta.get('fps', 30))
        }
        
        # Save compositions.ts
        compositions_path = OUTPUT_DIR / "compositions.ts"
        compositions_content = (
            "const compositions = [\n"
            + "  " + json.dumps(composition, indent=2).replace("\n", "\n  ")
            + "\n];\n\nexport default compositions;\n"
        )
        
        with compositions_path.open("w", encoding="utf-8") as f:
            f.write(compositions_content)
        
        print(f"   Composition config: {compositions_path}")
        
        # Update index.ts
        index_path = ROOT_DIR / "index.ts"
        index_content = f"""
import {{ registerRoot }} from "remotion";
import {{ RemotionRoot }} from "./Root";

registerRoot(RemotionRoot);

export {{ default as {component_name} }} from './scenes/{component_file.replace(".tsx", "")}';
"""
        
        with index_path.open("w", encoding="utf-8") as f:
            f.write(index_content.strip() + "\n")
        
        print(f"   Index updated: {index_path}")
        
        print("\n" + "=" * 80)
        print("🎉 SUCCESS! Your master video composition is ready!")
        print("=" * 80)
        print(f"\n📋 Summary:")
        print(f"   • Component: {component_name}")
        print(f"   • File: {output_path}")
        print(f"   • Segments: {len(segments)}")
        print(f"   • Duration: {video_meta.get('video_duration', 0)}s ({composition['durationInFrames']} frames)")
        print(f"\n🚀 Next steps:")
        print(f"   1. cd remotion-renderer")
        print(f"   2. npm install")
        print(f"   3. npm start")
        print(f"   4. Preview your video at http://localhost:3000")
        
    except Exception as e:
        print(f"\n❌ ERROR: Failed to generate component")
        print(f"   {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()