import json
import os
from google import genai

INPUT_PATH = "./output/animation_ready_lines.json"
OUTPUT_PATH = "output/master_motion_prompt.json"

MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyBzDGldfMOKHrMF7tZhUMs2-bXKMeXvtD4"

client = genai.Client(api_key=API_KEY)

# ----------------------------
# LOAD INPUT
# ----------------------------
with open(INPUT_PATH, "r", encoding="utf-8") as f:
    sentences = json.load(f)

if not sentences:
    raise ValueError("❌ No sentences found in animation_ready_lines.json")

# Calculate total duration
total_duration = sentences[-1]["end"] if sentences else 0

prompt = f"""
You are an ELITE AI PROMPT ARCHITECT specialized in creating EXECUTABLE MOTION GRAPHIC SPECIFICATIONS for Remotion code generation.

Your output will be consumed by another AI system that generates Remotion (React-based video framework) code. Every specification must be PRECISE, TECHNICAL, and DIRECTLY IMPLEMENTABLE.

═══════════════════════════════════════════════════════════════════════════════
🎯 MISSION: INTELLIGENT TEXT-TO-MOTION MAPPING
═══════════════════════════════════════════════════════════════════════════════

Analyze the script's SEMANTIC CONTENT and create motion graphics that:
1. **VISUALIZE** the actual meaning, not random decorations
2. **MATCH** the narrative structure and information hierarchy
3. **TRANSLATE** abstract concepts into concrete visual metaphors
4. **GENERATE** Remotion-compatible specifications

CRITICAL: Every motion decision must be JUSTIFIED by the text content.

═══════════════════════════════════════════════════════════════════════════════
📊 VIDEO DATA
═══════════════════════════════════════════════════════════════════════════════

Total Duration: {total_duration} seconds
Total Segments: {len(sentences)}
Canvas: 1080×1920 (vertical video)
Target Framework: Remotion (React + TypeScript)

COMPLETE SCRIPT:
{json.dumps(sentences, ensure_ascii=False, indent=2)}

═══════════════════════════════════════════════════════════════════════════════
🧠 SEMANTIC ANALYSIS FRAMEWORK
═══════════════════════════════════════════════════════════════════════════════

For EACH sentence, perform deep semantic analysis:

**STEP 1: CONTENT CLASSIFICATION**

Identify the sentence type:
- NUMERICAL_DATA: Contains numbers, percentages, statistics, measurements
- COMPARISON: Compares two or more entities (X vs Y, more/less than)
- TEMPORAL: Time-based progression (before/after, growth over time)
- CAUSAL: Cause-effect relationships (because, therefore, leads to)
- LIST_ITEM: Part of enumerated sequence (first, second, third)
- DEFINITION: Explains what something is or means
- PROCESS: Describes how something works or happens
- CONCEPT: Abstract idea or principle
- ENTITY_INTRODUCTION: Names a person, brand, product, location
- TRANSITION: Shifts between topics or sections
- EMPHASIS: Highlights importance or key point

**STEP 2: EXTRACT KEY INFORMATION**

For numerical data:
- Extract: exact numbers, units, percentages
- Identify: trend direction (increase/decrease), magnitude
- Context: what do these numbers represent?

For comparisons:
- Extract: entities being compared, comparison dimension
- Quantify: how different are they? By how much?
- Direction: which is larger/better/faster?

For concepts:
- Core idea: what's the fundamental concept?
- Attributes: what qualities does it have?
- Visual metaphor: what real-world object/scene represents this?

For entities:
- Type: person/brand/product/location
- Characteristics: key visual attributes
- Context: how does it relate to the narrative?

**STEP 3: DETERMINE VISUALIZATION STRATEGY**

Based on content analysis, choose:

**DATA VISUALIZATION** (for numerical content):
- Line Chart: trends over time, continuous change
- Bar Chart: discrete comparisons, rankings
- Pie/Donut: proportions, parts of whole
- Area Chart: cumulative values, magnitude over time
- Scatter Plot: correlations, relationships
- Gauge/Meter: single metric with target/threshold
- Counter Animation: animated number counting
- Infographic: multi-metric dashboard

**MOTION GRAPHICS** (for conceptual content):
- Icon Transformation: concept A morphing into concept B
- Particle System: representing growth, spread, connection
- Network Graph: showing relationships, connections
- Flow Diagram: illustrating processes, sequences
- Geometric Abstraction: shapes representing qualities
- Scene Building: environmental storytelling
- Timeline Animation: chronological progression

**IMAGERY** (for entity introduction):
- Product Showcase: 3D rotation, feature highlights
- Portrait/Headshot: for people
- Logo Animation: for brands
- Location Reveal: for places
- Screenshot/Interface: for digital products

**STEP 4: DEFINE MOTION PARAMETERS**

Specify exactly:
- **What** appears (every element, precise description)
- **When** it appears (exact timing in seconds)
- **How** it appears (animation type, duration, easing)
- **Where** it's positioned (x, y coordinates, alignment)
- **Why** it appears (what meaning does it convey)

═══════════════════════════════════════════════════════════════════════════════
🎨 REMOTION-SPECIFIC REQUIREMENTS
═══════════════════════════════════════════════════════════════════════════════

Your specifications must be implementable in Remotion:

**ANIMATION PRIMITIVES:**
- spring(): Physics-based animations (config: mass, damping, stiffness)
- interpolate(): Value mapping with easing functions
- useCurrentFrame(): Frame-based animation control
- Sequence: Time-based composition management

**LAYOUT SYSTEM:**
- Absolute positioning: {'{'}x, y, width, height{'}'}
- Flexbox: {'{'}display: 'flex', justifyContent, alignItems{'}'}
- Transform: {'{'}translateX, translateY, scale, rotate{'}'}

**VISUAL ELEMENTS:**
- SVG shapes: rect, circle, path, line, polygon
- Text: font family, size, weight, color, letter spacing
- Images: src, fit, opacity
- Gradients: linear, radial

**COMPOSITION:**
- Layer order: z-index stacking
- Opacity: 0-1 for visibility
- Blend modes: normal, multiply, screen, overlay

═══════════════════════════════════════════════════════════════════════════════
📋 OUTPUT FORMAT: MASTER MOTION SPECIFICATION
═══════════════════════════════════════════════════════════════════════════════

Generate a JSON with this exact structure:

{{
  "meta": {{
    "video_duration": <total seconds>,
    "canvas": {{"width": 1080, "height": 1920}},
    "fps": 30,
    "total_segments": <count>
  }},
  
  "theme": {{
    "visual_style": "<overall aesthetic: minimal/tech/organic/bold/elegant>",
    "color_palette": {{
      "primary": "#HEX",
      "secondary": "#HEX",
      "accent": "#HEX",
      "background": "#HEX",
      "text": "#HEX"
    }},
    "typography": {{
      "heading": {{"family": "...", "weight": 700, "size": 48}},
      "body": {{"family": "...", "weight": 400, "size": 24}},
      "caption": {{"family": "...", "weight": 300, "size": 16}}
    }},
    "animation_style": "<smooth/snappy/elastic/organic>",
    "design_philosophy": "<150 words: unifying concept connecting all visuals>"
  }},
  
  "segments": [
    {{
      "id": <segment_number>,
      "time_range": {{"start": <seconds>, "end": <seconds>}},
      "duration": <seconds>,
      "text": "<original sentence>",
      
      "semantic_analysis": {{
        "content_type": "<classification from Step 1>",
        "key_entities": ["<extracted entities>"],
        "key_numbers": [<extracted numbers>],
        "key_concepts": ["<extracted concepts>"],
        "narrative_function": "<what role this sentence plays in the story>"
      }},
      
      "visualization": {{
        "type": "<chart|motion_graphic|image|text_animation|hybrid>",
        "subtype": "<specific type: line_chart, icon_morph, product_showcase, etc>",
        "rationale": "<why this visualization matches the content - 50 words>",
        "complexity": "<simple|moderate|complex>",
        "visibility_mode": "<FULL_SCREEN|HALF_TOP|HALF_BOTTOM|TRANSPARENT>"
      }},
      
      "elements": [
        {{
          "element_id": "element_1",
          "type": "<svg_shape|text|image|chart_component|icon>",
          "purpose": "<what information this conveys>",
          
          "layout": {{
            "position": {{"x": <pixels>, "y": <pixels>}},
            "size": {{"width": <pixels>, "height": <pixels>}},
            "alignment": "<center|left|right|top|bottom>",
            "z_index": <number>
          }},
          
          "appearance": {{
            "fill": "#HEX or gradient config",
            "stroke": "#HEX",
            "stroke_width": <pixels>,
            "opacity": <0-1>,
            "font": "<if text element>",
            "additional_styles": {{}}
          }},
          
          "animation": {{
            "entrance": {{
              "type": "<fade|slide|scale|draw|morph|spring>",
              "start_frame": <frame_number>,
              "duration_frames": <frames>,
              "from": {{"<property>": <start_value>}},
              "to": {{"<property>": <end_value>}},
              "easing": "<linear|easeIn|easeOut|easeInOut|spring>",
              "spring_config": {{"mass": <>, "damping": <>, "stiffness": <>}}
            }},
            
            "active": {{
              "type": "<pulse|float|rotate|none>",
              "loop_duration_frames": <frames>,
              "parameters": {{}}
            }},
            
            "exit": {{
              "type": "<fade|slide|scale|dissolve>",
              "start_frame": <frame_number>,
              "duration_frames": <frames>,
              "to": {{"<property>": <end_value>}},
              "easing": "<easing_function>"
            }}
          }},
          
          "data_binding": {{
            "source": "<if data-driven: where data comes from>",
            "value": "<actual value to display>",
            "format": "<how to format: percentage, currency, decimal places>"
          }}
        }}
      ],
      
      "interactions": [
        {{
          "trigger": "<frame_number or event>",
          "action": "<what happens>",
          "affected_elements": ["<element_ids>"],
          "description": "<50 words: what this interaction achieves>"
        }}
      ],
      
      "transitions": {{
        "transition_from_previous": {{
          "type": "<cut|fade|slide|morph|zoom>",
          "duration_frames": <frames>,
          "description": "<how this connects to previous segment>"
        }},
        "transition_to_next": {{
          "type": "<cut|fade|slide|morph|zoom>",
          "duration_frames": <frames>,
          "description": "<how this leads to next segment>"
        }}
      }}
    }}
  ],
  
  "continuity_elements": [
    {{
      "element_name": "<persistent element across segments>",
      "segments": [<segment_ids where this appears>],
      "purpose": "<why this element persists>",
      "behavior": "<how it adapts across segments>"
    }}
  ],
  
  "implementation_notes": {{
    "performance_considerations": ["<optimization tips>"],
    "fallback_strategies": ["<simpler alternatives if performance issues>"],
    "responsive_behavior": "<how to adapt to different screen sizes>",
    "accessibility": ["<alt text, captions, color contrast notes>"]
  }}
}}

═══════════════════════════════════════════════════════════════════════════════
🎯 QUALITY STANDARDS FOR AI CODE GENERATION
═══════════════════════════════════════════════════════════════════════════════

**PRECISION REQUIREMENTS:**

1. **Numerical Exactness:**
   ✓ All coordinates in pixels (integers)
   ✓ All timings in frames (30 fps) or seconds (2 decimals)
   ✓ All colors in hex format (#RRGGBB) or rgba(r,g,b,a)
   ✓ All percentages as decimals (0.5 not 50%)

2. **Animation Completeness:**
   ✓ Every element has entrance, active, and exit defined
   ✓ No gaps in timeline (exit of element N at frame X, entrance of element N+1 at frame X)
   ✓ Spring physics parameters provided when used
   ✓ Easing functions specified

3. **Semantic Justification:**
   ✓ Every visualization choice explained
   ✓ Clear connection between text content and visual treatment
   ✓ No arbitrary or decorative-only elements
   ✓ Each element serves the narrative

4. **Implementation Clarity:**
   ✓ Enough detail for AI to generate working Remotion code
   ✓ No ambiguous instructions
   ✓ Component hierarchy clear
   ✓ Data flow specified

═══════════════════════════════════════════════════════════════════════════════
🔍 EXAMPLES: TEXT ANALYSIS → MOTION SPECIFICATION
═══════════════════════════════════════════════════════════════════════════════

**EXAMPLE 1: Numerical Data**

Text: "Tesla's revenue grew 45% from $31.5B in 2020 to $81.5B in 2023"

Semantic Analysis:
- Content type: NUMERICAL_DATA + TEMPORAL
- Key entities: ["Tesla"]
- Key numbers: [45, 31.5, 81.5, 2020, 2023]
- Narrative function: Demonstrates growth success

Visualization Decision:
- Type: chart (line_chart with area fill)
- Rationale: "Growth over time best shown with upward trending line. Area fill emphasizes magnitude of growth. Four year span fits well on x-axis."
- Visibility: HALF_TOP (speaker presents while chart shows data)

Elements Specification:
1. Y-axis: revenue in billions, range $0-$100B, gridlines every $20B
2. X-axis: years 2020-2023, labeled
3. Line: green (#10B981), stroke-width 4px, smooth curve
4. Area fill: green gradient (opacity 0.3 to 0)
5. Data points: circles at each year, pulse on appearance
6. Annotation: "45% growth" callout with arrow pointing to trend
7. Start/end values: "$31.5B" and "$81.5B" labels

Animation Sequence:
- Frame 0-30: Axes fade in
- Frame 30-90: Line draws from left to right (60 frames)
- Frame 45-105: Area fill follows line
- Frame 60-75: Data point circles appear (staggered)
- Frame 90-120: Growth annotation slides in from right
- Active state: Line has subtle upward float animation
- Exit: Fade to transparency over 20 frames

**EXAMPLE 2: Conceptual Process**

Text: "Innovation transforms ideas into reality through experimentation"

Semantic Analysis:
- Content type: PROCESS + CONCEPT
- Key concepts: ["innovation", "ideas", "reality", "experimentation", "transformation"]
- Narrative function: Explains how innovation works

Visualization Decision:
- Type: motion_graphic (icon_transformation)
- Rationale: "Abstract concept needs symbolic representation. Transformation metaphor suggests morphing visuals. Three-stage process (idea→experiment→reality) maps to visual sequence."
- Visibility: FULL_SCREEN (immersive conceptual explanation)

Elements Specification:
1. Stage 1 - "Ideas": Lightbulb icon, glowing, particles emanating
2. Transition: Lightbulb dissolves into geometric fragments
3. Stage 2 - "Experimentation": Fragments rearrange into gear/flask hybrid, rotating
4. Transition: Gears transform into building blocks
5. Stage 3 - "Reality": Blocks assemble into solid 3D cube representing product
6. Background: Gradient shifting from blue (idea) to purple (experiment) to green (reality)
7. Connecting element: Energy beam/particle trail showing transformation flow

Animation Sequence:
- Frame 0-45: Lightbulb fades in, glows, particles float
- Frame 45-60: Lightbulb fragments into pieces
- Frame 60-105: Pieces rotate and form gear/flask, spins
- Frame 105-120: Gear morphs into building blocks
- Frame 120-165: Blocks stack and form cube
- Active state: Subtle rotation of final cube
- Exit: Cube scales down and fades

═══════════════════════════════════════════════════════════════════════════════
⚡ YOUR EXECUTION INSTRUCTIONS
═══════════════════════════════════════════════════════════════════════════════

1. **READ** the entire script to understand narrative arc
2. **ANALYZE** each sentence for semantic content (not surface text)
3. **MAP** content to appropriate visualization strategies
4. **DESIGN** a cohesive visual system with consistent theme
5. **SPECIFY** every element with Remotion-implementable precision
6. **JUSTIFY** every choice based on text content
7. **OUTPUT** complete JSON following the exact format above

CRITICAL RULES:
✓ No random or decorative-only elements
✓ Every visual must communicate information from the text
✓ All parameters must be concrete numbers, not ranges or approximations
✓ Provide enough detail that AI can generate working code without guessing
✓ Maintain visual continuity and theme consistency
✓ Balance complexity (not too simple, not overwhelming)
✓ Ensure smooth transitions between segments

BEGIN YOUR MASTER MOTION SPECIFICATION NOW.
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
    master_motion = json.loads(raw_text)
except json.JSONDecodeError as e:
    print(f"❌ JSON parsing error: {e}")
    print(f"Raw response preview:\n{raw_text[:1000]}...")
    raise

# ----------------------------
# VALIDATION & STATS
# ----------------------------
print("✅ Master motion specification generated successfully!")
print(f"📁 Output will be saved to: {OUTPUT_PATH}")

# Validate structure
required_keys = ["meta", "theme", "segments"]
for key in required_keys:
    if key not in master_motion:
        print(f"⚠️  Warning: Missing required key '{key}'")

# Print statistics
if "segments" in master_motion:
    print(f"\n📊 MOTION SPECIFICATION STATS:")
    print(f"   Total segments: {len(master_motion['segments'])}")
    
    # Count visualization types
    viz_types = {}
    visibility_modes = {}
    min_elements = float('inf')
    max_elements = 0
    
    for seg in master_motion["segments"]:
        viz_type = seg.get("visualization", {}).get("type", "unknown")
        viz_types[viz_type] = viz_types.get(viz_type, 0) + 1
        
        vis_mode = seg.get("visualization", {}).get("visibility_mode", "unknown")
        visibility_modes[vis_mode] = visibility_modes.get(vis_mode, 0) + 1
        
        # Count elements per segment
        num_elements = len(seg.get("elements", []))
        min_elements = min(min_elements, num_elements)
        max_elements = max(max_elements, num_elements)
    
    print(f"\n   Visualization Types:")
    for vtype, count in viz_types.items():
        print(f"     • {vtype}: {count}")
    
    print(f"\n   Visibility Modes:")
    for vmode, count in visibility_modes.items():
        print(f"     • {vmode}: {count}")
    
    if min_elements != float('inf'):
        print(f"\n   Elements per segment: {min_elements}-{max_elements}")

if "theme" in master_motion:
    print(f"\n🎨 THEME:")
    print(f"   Style: {master_motion['theme'].get('visual_style', 'N/A')}")
    print(f"   Animation: {master_motion['theme'].get('animation_style', 'N/A')}")

# ----------------------------
# SAVE OUTPUT
# ----------------------------
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(master_motion, f, ensure_ascii=False, indent=2)

print(f"\n✅ Saved to: {OUTPUT_PATH}")
print(f"📦 File size: {os.path.getsize(OUTPUT_PATH) / 1024:.2f} KB")
print("\n🚀 This specification is ready for AI code generation in Remotion!")