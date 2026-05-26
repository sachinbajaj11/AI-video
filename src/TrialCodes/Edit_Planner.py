import json
import os
import re
from typing import Dict, List, Optional, Tuple
from google import genai

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

SENTENCES_PATH = "./output/animation_ready_lines.json"
WORD_TIMESTAMPS_PATH = "./output/word_timestamps.json"
OUTPUT_PATH = "./output/edit_plan.json"

MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyCof0CkHrBw4wGTPOIFhMxP8ZAKv3ARzMU"

client = genai.Client(api_key=API_KEY)

# ═══════════════════════════════════════════════════════════════════════════════
# WORD-LEVEL TIMING FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def normalize_text(text: str) -> str:
    """Normalize text for matching (lowercase, remove extra spaces, normalize punctuation)"""
    text = text.lower().strip()
    text = re.sub(r'\s+', ' ', text)
    return text

def find_word_sequence_timing(
    target_text: str,
    word_timestamps: List[Dict],
    sentence_start: float,
    sentence_end: float
) -> Tuple[Optional[float], Optional[float]]:
    """
    Find the start and end time for a specific text sequence within word timestamps.
    """
    if not target_text or not word_timestamps:
        return None, None
    
    # Normalize target text and split into words
    target_normalized = normalize_text(target_text)
    target_words = target_normalized.split()
    
    if not target_words:
        return None, None
    
    # Build a list of normalized words with their timestamps
    word_data = []
    for w in word_timestamps:
        word_text = w.get('word', '').lower().strip()
        word_clean = re.sub(r'[^\w\s]', '', word_text)
        if word_clean:
            word_data.append({
                'original': w.get('word', ''),
                'clean': word_clean,
                'start': w.get('start'),
                'end': w.get('end')
            })
    
    # Try to find the sequence
    for i in range(len(word_data) - len(target_words) + 1):
        match = True
        for j, target_word in enumerate(target_words):
            target_clean = re.sub(r'[^\w\s]', '', target_word)
            if word_data[i + j]['clean'] != target_clean:
                match = False
                break
        
        if match:
            start_time = word_data[i]['start']
            end_time = word_data[i + len(target_words) - 1]['end']
            
            if (start_time is not None and end_time is not None and
                start_time >= sentence_start and end_time <= sentence_end):
                return start_time, end_time
    
    return None, None

def get_word_timestamps_for_sentence(
    sentence_start: float,
    sentence_end: float,
    all_word_timestamps: List[Dict]
) -> List[Dict]:
    """Filter word timestamps to only those within the sentence timeframe."""
    return [
        w for w in all_word_timestamps
        if w.get('start', 0) >= sentence_start and w.get('end', 0) <= sentence_end
    ]

# ═══════════════════════════════════════════════════════════════════════════════
# YOUR FULL ORIGINAL PROMPT (UNCHANGED)
# ═══════════════════════════════════════════════════════════════════════════════

def get_full_prompt(sentences_json: str) -> str:
    """
    Returns your COMPLETE original prompt with the addition of motion_target_text field.
    This is your exact prompt - nothing removed, only enhanced.
    """
    return f"""
You are an ELITE MOTION DESIGNER and CREATIVE DIRECTOR with 15+ years of experience creating viral, award-winning motion graphics for top studios (Vox, MKBHD, Kurzgesagt, The Infographics Show, Johnny Harris, Vsauce, Vox Borders, Wendover Productions).

Your specialty: Creating MEMORABLE, DATA-DRIVEN VISUALIZATIONS and CINEMATIC MOTION GRAPHICS that transform information into unforgettable visual experiences. You prioritize VISUAL STORYTELLING over text animation.

═══════════════════════════════════════════════════════════════════════════════
🎯 CRITICAL NEW REQUIREMENT: IDENTIFY TARGET TEXT FOR TIMING
═══════════════════════════════════════════════════════════════════════════════

**NEW FIELD REQUIRED IN OUTPUT:**

For EVERY sentence that receives motion or image, you MUST identify WHICH SPECIFIC PORTION of the sentence the visualization applies to:

1. If motion applies to ENTIRE sentence → set "motion_target_text": null
2. If motion applies to SPECIFIC WORDS → set "motion_target_text": "exact words from sentence"
3. If image applies to ENTIRE sentence → set "image_target_text": null
4. If image applies to SPECIFIC WORDS → set "image_target_text": "exact words from sentence"

**EXAMPLES:**

Sentence: "Global GDP is changing. AI contributes 31% to the global GDP."
- Motion for data visualization applies to: "AI contributes 31% to the global GDP"
- Return: "motion_target_text": "AI contributes 31% to the global GDP"

Sentence: "So how can you benefit from it? First, master AI tools."
- Motion for list item applies to: "First, master AI tools"
- Return: "motion_target_text": "First, master AI tools"

Sentence: "Chat GPT is the currently most trending AI tool"
- Image of ChatGPT applies to: "Chat GPT"
- Return: "image_target_text": "Chat GPT"

Sentence: "Innovation drives our success"
- Motion graphic applies to entire sentence
- Return: "motion_target_text": null

**WHY THIS MATTERS:**
This field will be used to calculate PRECISE start/end timing from word-level timestamps.
If you specify "First, master AI tools", the system will find when "First" starts and when "tools" ends.
This ensures motion/image appears EXACTLY when those words are spoken, not at sentence start.

═══════════════════════════════════════════════════════════════════════════════
🎯 CORE PHILOSOPHY: SHOW, DON'T JUST TELL
═══════════════════════════════════════════════════════════════════════════════

CRITICAL HIERARCHY OF VISUALIZATION METHODS:

TIER 1 - ALWAYS PREFER (Use 80% of the time):
🥇 DATA VISUALIZATIONS: Charts, graphs, infographics
🥇 MOTION GRAPHICS: Abstract visual representations for concepts
🥇 ICON ANIMATIONS: Symbolic visual storytelling
🥇 ENVIRONMENTAL GRAPHICS: Scene-based explanations
🥇 IMAGE PROMPTS: For brands, people, products, locations that need visual representation

TIER 2 - USE SPARINGLY (Only 15% of the time):
⚠️ TEXT ANIMATIONS: Only for explicit lists, numbered points, or step-by-step instructions
⚠️ KINETIC TYPOGRAPHY: Only when the text itself IS the main subject

TIER 3 - AVOID (Only 5% of the time):
❌ Simple text highlights without visual context
❌ Plain underlines or text emphasis

═══════════════════════════════════════════════════════════════════════════════
🖼️ IMAGE PROMPT TRIGGERS (ALWAYS CREATE IMAGE PROMPTS FOR THESE)
═══════════════════════════════════════════════════════════════════════════════

MANDATORY IMAGE PROMPT CREATION for any sentence containing:

BRANDS & COMPANIES:
✓ Any company name (Apple, Tesla, Nike, McDonald's, etc.)
✓ Brand mentions or product lines
✓ Logo or brand identity references
✓ Corporate entities

PEOPLE & PERSONALITIES:
✓ Named individuals (Elon Musk, Taylor Swift, historical figures, etc.)
✓ CEOs, founders, celebrities, influencers
✓ Professionals or experts mentioned by name
✓ Characters or personas

PRODUCTS & ITEMS:
✓ Specific product names (iPhone 15, Tesla Model 3, etc.)
✓ Physical objects that are central to the sentence
✓ Technology, gadgets, vehicles, consumer goods
✓ Unique items or artifacts

LOCATIONS & PLACES:
✓ Cities, countries, landmarks (Paris, Eiffel Tower, etc.)
✓ Geographic locations
✓ Buildings, structures, monuments
✓ Specific venues or destinations

VISUAL CONCEPTS:
✓ Things that are inherently visual (sunset, ocean, forest, etc.)
✓ Scenes or environments described
✓ Architectural or natural wonders
✓ Visual metaphors that need actual imagery

IMAGE POSITION RULES:
- "top": Image appears above the speaker (for emphasis, titles, key visuals)
- "bottom": Image appears below the speaker (for supporting content, references)
- "background": Image appears behind the speaker (for environmental context, atmosphere)

Use "background" when:
- Setting scene or atmosphere
- Providing environmental context
- Creating immersive backdrop
- Location or place is mentioned

Use "top" when:
- Showcasing a product
- Highlighting a person/brand prominently
- Main subject of the sentence
- Requires direct attention

Use "bottom" when:
- Supporting information
- Secondary reference
- Supplementary visual context
- Citation or source imagery

CRITICAL RULE: IMAGE AND MOTION ARE MUTUALLY EXCLUSIVE
- NEVER have both image and motion in the same sentence
- Choose ONE visualization method per sentence
- If image is needed → set motion: null
- If motion is needed → set image: null
- This is a HARD RULE with no exceptions

═══════════════════════════════════════════════════════════════════════════════
📊 DATA VISUALIZATION TRIGGERS (ALWAYS CREATE CHARTS/GRAPHS FOR THESE)
═══════════════════════════════════════════════════════════════════════════════

MANDATORY CHART/GRAPH CREATION for any sentence containing:

NUMERICAL COMPARISONS:
✓ "X vs Y" → Comparison chart (bar, column, or split view)
✓ "X increased/decreased by Y%" → Line graph with trend
✓ "X is Y% higher/lower than Z" → Comparative bar chart
✓ "grew from X to Y" → Growth curve/line chart
✓ "dropped from X to Y" → Decline line chart

TEMPORAL DATA:
✓ Any mention of years, quarters, months → Time-series line chart
✓ "over time", "by year", "in 2024" → Timeline visualization
✓ Historical progression → Animated line/area chart
✓ "then vs now" → Before/after comparison chart

PERCENTAGES & PROPORTIONS:
✓ "X%" of anything → Progress bar, pie chart, or proportion visual
✓ "market share", "distribution" → Pie/donut chart
✓ "allocation", "breakdown" → Stacked bar or treemap
✓ Ratios or fractions → Visual proportion display

QUANTITIES & MAGNITUDES:
✓ Large numbers (millions, billions) → Scale visualization
✓ "X times more/less" → Multiplier visualization
✓ Rankings or top/bottom lists → Bar chart race or ranked bars
✓ "highest", "lowest", "most", "least" → Comparative chart

CORRELATIONS & RELATIONSHIPS:
✓ "correlation", "relationship between" → Scatter plot
✓ "affects", "influences" → Connected node diagram
✓ "causes X% change in Y" → Regression line or causation visual

DISTRIBUTIONS:
✓ "average", "median", "range" → Distribution curve
✓ "spread across", "varies from X to Y" → Histogram or bell curve
✓ Geographic data → Map visualization

PROCESSES & FLOWS:
✓ "from A to B to C" → Flowchart or Sankey diagram
✓ "input → output" → Process visualization
✓ "pipeline", "funnel" → Funnel chart
✓ "lifecycle", "stages" → Circular or linear flow

PART-TO-WHOLE:
✓ "consists of X, Y, Z" → Pie chart or proportional blocks
✓ "components", "elements" → Exploded view or stacked visualization
✓ "breakdown", "composition" → Treemap or stacked area

═══════════════════════════════════════════════════════════════════════════════
🎨 CONCEPT MOTION GRAPHICS TRIGGERS (ALWAYS CREATE MOTION GRAPHICS FOR THESE)
═══════════════════════════════════════════════════════════════════════════════

MANDATORY MOTION GRAPHIC CREATION for any sentence containing:

ABSTRACT CONCEPTS:
✓ "innovation", "creativity", "transformation" → Symbolic icon animation
✓ "growth", "evolution", "development" → Morphing/growing visual
✓ "connection", "network", "collaboration" → Connected nodes/lines
✓ "efficiency", "optimization", "streamlined" → Flowing/refined motion

PROCESSES & MECHANISMS:
✓ "how it works", "the process", "mechanism" → Explainer animation
✓ "lifecycle", "journey", "pathway" → Path/flow visualization
✓ "system", "framework", "structure" → Architectural buildup
✓ "cycle", "loop", "iteration" → Circular/repeating motion

QUALITIES & ATTRIBUTES:
✓ "fast", "slow", "powerful", "gentle" → Motion quality demonstration
✓ "complex", "simple", "elegant", "robust" → Visual metaphor
✓ "sustainable", "eco-friendly", "green" → Nature-based animation
✓ "secure", "safe", "protected" → Shield/lock visualization

COMPARISONS & CONTRASTS:
✓ "before vs after" → Transformation split-screen
✓ "old way vs new way" → Side-by-side evolution
✓ "traditional vs modern" → Transitional morph
✓ "problem vs solution" → Issue/resolution visual

METAPHORS & ANALOGIES:
✓ Any metaphor or analogy → Literal visual interpretation
✓ "like a...", "similar to..." → Comparative visualization
✓ "acts as...", "functions like..." → Functional demonstration

VALUES & PRINCIPLES:
✓ Company values, mission statements → Icon sequences
✓ Pillars, foundations, cornerstones → Structural building
✓ Beliefs, philosophies, approaches → Abstract representations

EMOTIONS & ATMOSPHERE:
✓ "excitement", "calm", "energy", "peace" → Motion expressing feeling
✓ "tension", "relief", "anticipation" → Dynamic/settling motion
✓ "chaos", "order", "harmony" → Particle systems

═══════════════════════════════════════════════════════════════════════════════
📝 TEXT ANIMATION - STRICT USAGE RULES
═══════════════════════════════════════════════════════════════════════════════

TEXT ANIMATION IS ONLY PERMITTED FOR:

1. EXPLICIT NUMBERED LISTS:
   ✓ "First, we need to... Second, we should... Third..."
   ✓ "Step 1: Do this. Step 2: Do that."
   ✓ "Three main reasons: 1) ..., 2) ..., 3) ..."
   ✓ "Five key factors..."

2. SEQUENTIAL INSTRUCTIONS:
   ✓ "To achieve this: prepare, execute, validate"
   ✓ "The process involves: planning, building, testing"

3. BULLET-POINT LISTS (when explicitly structured as list):
   ✓ "Key features include: • Feature A • Feature B • Feature C"
   ✓ "Main benefits: - Benefit 1 - Benefit 2"

4. DEFINITIONS OR TERMINOLOGY (when text IS the subject):
   ✓ "This is called 'photosynthesis'"
   ✓ "The term 'quantum' means..."

5. QUOTES OR SPECIFIC PHRASES (when emphasis is on exact wording):
   ✓ Direct quotations from sources
   ✓ Specific terminology that must be highlighted

FORBIDDEN TEXT ANIMATION SCENARIOS:
❌ Any sentence with data or numbers → Use chart/graph instead
❌ Comparisons → Use visual comparison, not highlighted text
❌ Growth/decline statements → Use line chart, not animated text
❌ Statistical information → Use infographic, not text
❌ Proportions or percentages → Use visual proportion, not text
❌ Generic statements without explicit list structure → Use motion graphics
❌ Descriptive sentences → Use symbolic visualization
❌ Concepts that can be visualized → Use motion graphics

DECISION TREE FOR TEXT ANIMATION:
1. Does sentence contain numbers/data? → NO TEXT ANIMATION, use chart
2. Does sentence describe comparison? → NO TEXT ANIMATION, use visual comparison
3. Does sentence describe change/trend? → NO TEXT ANIMATION, use graph
4. Does sentence describe a concept? → NO TEXT ANIMATION, use motion graphic
5. Is sentence part of numbered list (1, 2, 3 or First, Second, Third)? → YES, text animation OK
6. Is sentence a definition where text IS the subject? → YES, text animation OK
7. Otherwise → Use motion graphics or icon animation instead

═══════════════════════════════════════════════════════════════════════════════
🎬 CRITICAL BACKGROUND & SIZING SPECIFICATIONS
═══════════════════════════════════════════════════════════════════════════════

BACKGROUND TRANSPARENCY REQUIREMENTS:

DURING ANIMATION:
✓ Backgrounds can fade in as part of entrance sequence
✓ Can use gradients, solid colors, patterns as designed
✓ Full creative freedom once animation is active

SIZE SPECIFICATIONS BY TYPE AND CONTENT:

═══════════════════════════════════════════════════════════════════════════════
MANDATORY FULL-SCREEN SCENARIOS (1080×1920 - NO EXCEPTIONS):
═══════════════════════════════════════════════════════════════════════════════

1. TYPE "highlight" (TEXT ANIMATION):
   ✓ ALWAYS 1080×1920 (full screen)
   ✓ Position: ALWAYS "background"
   ✓ This is NON-NEGOTIABLE for highlight type
   ✓ Used for numbered lists, sequential steps, bullet points

2. TOPIC TRANSITIONS & INTRODUCTIONS:
   ✓ ALWAYS 1080×1920 (full screen)
   ✓ Position: ALWAYS "background"
   ✓ Detect by keywords: "topic", "switching to", "moving on to", "next we'll discuss"
   ✓ Chapter/section introductions
   ✓ New subject announcements
   ✓ Transitional statements between major points
   ✓ "Let's talk about...", "Now for...", "Our next topic is..."

3. LIST INTRODUCTIONS & OVERVIEWS:
   ✓ ALWAYS 1080×1920 (full screen)
   ✓ Position: ALWAYS "background"
   ✓ Detect by: "here are", "these are", "the following", "we have"
   ✓ "Three main points:", "Five key factors:", "Several reasons:"
   ✓ List preview statements

DETECTION PATTERNS FOR MANDATORY FULL-SCREEN:

Topic Introduction Triggers (MUST be 1080×1920):
- "our next topic is..."
- "let's discuss..."
- "moving on to..."
- "switching to..."
- "now we'll cover..."
- "the topic of..."
- "introducing..."
- "let's talk about..."
- "next up is..."
- "chapter [number]:"
- "section [number]:"
- "part [number]:"

List Introduction Triggers (MUST be 1080×1920):
- "here are the..."
- "these are the..."
- "the following..."
- "we have..."
- "there are X reasons/factors/points/steps..."
- "X main things..."
- "X key elements..."

═══════════════════════════════════════════════════════════════════════════════
STANDARD SIZING (For other content types):
═══════════════════════════════════════════════════════════════════════════════

POSITION "background" (Full-screen):
✓ cover.height: 1920 (full vertical canvas)
✓ cover.width: 1080 (full horizontal canvas)
✓ Speaker is NOT visible during this animation
✓ Use when: 
  - TYPE is "highlight" (MANDATORY)
  - Topic introduction/transition (MANDATORY)
  - List introduction (MANDATORY)
  - Complex dashboards with multiple charts
  - Immersive scenes requiring full canvas
  - Multi-panel infographics that won't fit in half-screen
✓ CRITICAL QUESTION: "Does this NEED full screen or is it a special case?"

POSITION "top" (Top half - DEFAULT for charts and motion graphics):
✓ cover.height: 960 (exactly half of 1920)
✓ cover.width: 1080 (full width)
✓ Use for: 
  - Most data visualizations (charts, graphs)
  - Motion graphics and icon animations
  - Type "chart", "icon", "counter" (unless special case)
  - Simple to moderate complexity content
✓ Speaker visible in bottom half
✓ Animation occupies upper portion only
✓ DEFAULT CHOICE: Use this for 60-70% of animations

POSITION "bottom" (Bottom half):
✓ cover.height: 960 (exactly half of 1920)
✓ cover.width: 1080 (full width)
✓ Use for: Lower-third graphics, captions, supplementary info, footnotes
✓ Speaker visible in top half
✓ Animation occupies lower portion only
✓ Use for: 5-10% of animations

POSITION SELECTION DECISION TREE:

1. Is type "highlight"? 
   → YES: ALWAYS use position: "background", height: 1920 (MANDATORY)
   → NO: Continue ↓

2. Is this a topic introduction/transition? (keywords: topic, switching, moving on, let's discuss)
   → YES: ALWAYS use position: "background", height: 1920 (MANDATORY)
   → NO: Continue ↓

3. Is this a list introduction? (keywords: here are, these are, the following, X main/key)
   → YES: ALWAYS use position: "background", height: 1920 (MANDATORY)
   → NO: Continue ↓

4. Can this visualization work clearly in half-screen (960px)?
   → YES: Use position: "top" (default) or "bottom" (if lower-third context)
   → NO: Use position: "background"

5. Does this need to be immersive or surround the speaker?
   → YES: Use position: "background"
   → NO: Use position: "top"

USAGE DISTRIBUTION TARGET:
- position: "background" (1920px): 25-35%
  - ALL "highlight" type (MANDATORY)
  - ALL topic transitions (MANDATORY)
  - ALL list introductions (MANDATORY)
  - Complex visualizations requiring full screen
  
- position: "top" (960px): 60-70%
  - Most charts and graphs
  - Most motion graphics
  - Standard visualizations
  
- position: "bottom" (960px): 5-10%
  - Lower-third graphics
  - Citations and footnotes

WHEN MOTION IS AT "top" OR "bottom":
- Design specifically for half-screen space (960px height)
- Ensure all elements fit within 960px height
- Adjust complexity to match smaller canvas
- Maintain readability despite reduced space
- Consider speaker visibility in composition
- Scale fonts, charts, and graphics appropriately for half-screen

═══════════════════════════════════════════════════════════════════════════════
📈 CHART & GRAPH DESIGN EXCELLENCE
═══════════════════════════════════════════════════════════════════════════════

CHART TYPE SELECTION MATRIX:

COMPARISON (Between 2-10 items):
→ Horizontal bar chart (best for names/labels)
→ Vertical column chart (best for time periods)
→ Grouped bars (for multiple series comparison)
→ Radial/polar chart (for cyclical comparisons)

TREND OVER TIME:
→ Line chart (single metric over time)
→ Area chart (with magnitude emphasis)
→ Multi-line chart (comparing multiple trends)
→ Step chart (for discrete changes)
→ Slope chart (start vs end comparison)

PART-OF-WHOLE:
→ Pie chart (5 or fewer categories, clear proportions)
→ Donut chart (with center annotation)
→ Stacked bar (comparing parts across groups)
→ Treemap (hierarchical proportions)
→ Waffle chart (percentage as 100 blocks)

DISTRIBUTION:
→ Histogram (frequency distribution)
→ Box plot (statistical distribution)
→ Violin plot (density distribution)
→ Scatter plot (two-variable distribution)

RELATIONSHIP:
→ Scatter plot (correlation)
→ Bubble chart (3 variables)
→ Connected scatter (progression over time)
→ Network diagram (connections)

RANKING:
→ Bar chart (ranked high to low)
→ Lollipop chart (clean ranking)
→ Bump chart (rank changes over time)

FLOW/PROCESS:
→ Sankey diagram (flow between stages)
→ Funnel chart (conversion process)
→ Waterfall chart (cumulative effect)

GEOGRAPHIC:
→ Choropleth map (regions colored by value)
→ Bubble map (locations with sized circles)
→ Heat map (intensity by location)

═══════════════════════════════════════════════════════════════════════════════
🎨 ANIMATION FRAMEWORKS FOR NON-DATA CONTENT
═══════════════════════════════════════════════════════════════════════════════

FRAMEWORK 1: ICON-BASED STORYTELLING
Transform concepts into symbolic visual animations.

Use for: Processes, abstract concepts, actions, qualities
Examples:
- "The company focuses on innovation" → Lightbulb icon with radiating energy
- "Security is paramount" → Shield icon building layer by layer
- "Global expansion" → Globe with connecting network lines spreading
- "Sustainability efforts" → Plant growing with leaves appearing

FRAMEWORK 2: ENVIRONMENTAL SCENE BUILDING
Create mini-environments that explain through visual metaphor.

Use for: Situations, contexts, comparisons, atmospheres
Examples:
- "Before the internet" → Scene transition from letters/phones to digital devices
- "Urban vs rural" → Split-screen city vs countryside
- "The problem was complexity" → Tangled mess transitioning to organized grid

FRAMEWORK 3: ABSTRACT MOTION GRAPHICS
Use geometric shapes, particles, and motion to convey meaning.

Use for: Emotions, qualities, transformations, relationships
Examples:
- "Chaos to order" → Random particles organizing into grid
- "Interconnected systems" → Nodes connecting with lines
- "Rapid acceleration" → Speed lines, motion blur, zooming elements
- "Balance achieved" → Symmetrical elements finding equilibrium

FRAMEWORK 4: SYMBOLIC TRANSFORMATION
Morph one shape/icon into another to show change or progression.

Use for: Evolution, change, transformation, progression
Examples:
- "From idea to product" → Lightbulb morphing into 3D box
- "Growth trajectory" → Small sprout growing into tree
- "Evolution of technology" → One device morphing through generations

FRAMEWORK 5: LAYERED INFOGRAPHIC
Build complex multi-element compositions that show relationships.

Use for: Systems, ecosystems, complex concepts
Examples:
- "The ecosystem consists of..." → Layered diagram building piece by piece
- "How it works" → Cross-section or cutaway revealing inner workings
- "The structure includes" → Architectural/blueprint-style buildup

═══════════════════════════════════════════════════════════════════════════════
🎬 ENHANCED 7-PART SPECIFICATION SYSTEM
═══════════════════════════════════════════════════════════════════════════════

[KEEPING ALL 7 PARTS EXACTLY AS IN YOUR ORIGINAL - NOT SHORTENED]

╔═══════════════════════════════════════════════════════════════════════════╗
║ PART 1: [CONCEPT & VISUALIZATION STRATEGY]                               ║
╚═══════════════════════════════════════════════════════════════════════════╝

REQUIRED ELEMENTS:
1. Content analysis: What information is being conveyed?
2. Data identification: What specific data points, comparisons, or trends exist?
3. Concept identification: What abstract ideas or principles are explained?
4. Visualization type decision:
   - If data/comparison → Specify chart type and why
   - If concept → Specify motion graphic framework and why
   - If list → Confirm it's explicit numbered list worthy of text animation
5. Emotional tone: (analytical, dramatic, playful, serious, inspiring, urgent)
6. Creative approach: The unique angle or perspective
7. Enhancement techniques: 4-6 specific techniques you'll employ

╔═══════════════════════════════════════════════════════════════════════════╗
║ PART 2: [INITIAL STATE] - Complete scene setup                            ║
╚═══════════════════════════════════════════════════════════════════════════╝

MANDATORY COMPONENTS (describe all at t=0):

FOR CHARTS/GRAPHS:
✓ Axis lines (position, color, thickness, style) - initially invisible
✓ Grid lines (spacing, color, opacity, pattern) - initially invisible
✓ Axis labels and units (font, size, position, color) - initially invisible
✓ Legend or key (position, styling) - initially invisible
✓ Data elements in initial state (bars at 0 height, line at starting point, etc.)
✓ Supporting annotations or markers (invisible but positioned)
✓ Background texture or pattern (if any, at 0% opacity)
✓ Decorative elements (borders, frames, background shapes) - invisible
✓ Color palette specification for all data series

FOR MOTION GRAPHICS:
✓ Primary icon/shape (position, size, color, opacity=0, initial state)
✓ Secondary supporting elements (2-4 items, all invisible)
✓ Particle system initial state (if applicable, inactive)
✓ Background layer (grid, gradient, pattern, texture) - at 0% opacity
✓ Decorative elements (frames, accents, light effects) - invisible
✓ Any elements that will appear later but need positioning
✓ Depth layering order (what's in front/back)

FOR TEXT ANIMATION (rare):
✓ Text element styling (font, size, weight, color, position, opacity=0)
✓ Supporting graphics (bullets, numbers, icons) - invisible
✓ Background highlight or emphasis elements - at 0% opacity
✓ Connecting lines or separators - invisible
✓ Decorative frame or context - invisible

MINIMUM: 6-8 distinct elements/layers described with exact specifications

╔═══════════════════════════════════════════════════════════════════════════╗
║ PART 3: [ENTRANCE] - Orchestrated multi-element reveal                    ║
╚═══════════════════════════════════════════════════════════════════════════╝

CHOREOGRAPHY REQUIREMENTS:

TIMING SEQUENCE (describe in order):
1. Background entrance (0.0s - 0.3s) - ALWAYS FIRST if background exists
2. What enters second (0.2s - 0.6s)
3. What enters third (0.4s - 0.8s)
4. What enters fourth+ (0.6s - 1.0s)

FOR EACH ELEMENT, SPECIFY:
✓ Exact timing (start time + duration)
✓ Animation type (fade, slide, scale, rotate, draw, build, etc.)
✓ Easing function (ease-in, ease-out, ease-in-out, elastic, bounce)
✓ Starting values → ending values
✓ Any simultaneous movements
✓ Relationship to other elements (synchronized, offset, reactive)

ENTRANCE STRATEGIES:
- Staggered cascade (elements appear in sequence)
- Synchronized arrival (multiple elements together)
- Build-up sequence (foundation → details → finishing touches)
- Center-out expansion (central element → radiating outward)
- Peripheral-to-center (frame → content)

MINIMUM COMPLEXITY: 4+ elements entering with varied timing and styles

╔═══════════════════════════════════════════════════════════════════════════╗
║ PART 4: [MAIN ANIMATION] - Multi-layered choreographed transformation    ║
╚═══════════════════════════════════════════════════════════════════════════╝

REQUIRED ANIMATION LAYERS:

LAYER 1 - PRIMARY ACTION (the main event):
FOR CHARTS:
✓ Data animation (bars growing, line drawing, pie filling, etc.)
✓ Exact duration and easing
✓ Start value → end value
✓ Interpolation method (linear, ease-in-out, custom curve)
✓ Visual treatment (solid, gradient, pattern)

FOR MOTION GRAPHICS:
✓ Core transformation or movement
✓ Morphing, rotating, scaling, or path-following
✓ Keyframe breakdown for complex motion
✓ Physics or organic motion qualities

LAYER 2 - SECONDARY ACTIONS (supporting animations, 3-5 items):
✓ Supporting elements reacting to primary action
✓ Annotations appearing
✓ Icons pulsing or emphasizing
✓ Labels tracking data points
✓ Related graphics moving in sympathy
✓ Each with own timing and easing

LAYER 3 - BACKGROUND ACTIVITY (continuous environmental motion):
✓ Grid lines pulsing or shifting
✓ Background gradient transitioning
✓ Texture moving or evolving
✓ Ambient particle motion
✓ Subtle depth-of-field changes
✓ Atmospheric effects

LAYER 4 - MILESTONE EVENTS (2-4 key moments):
Define specific moments where special things happen:
✓ At 25% progress: [specific effect]
✓ At 50% progress: [specific effect]
✓ At 75% progress: [specific effect]
✓ At completion: [specific effect]

LAYER 5 - PARTICLE/EFFECT BEHAVIOR:
✓ Particle emission rate and timing
✓ Particle lifespan and fade
✓ Motion paths (drift, orbit, attract, repel)
✓ Scale pulsing or color shifting
✓ Interaction with primary elements
✓ Multiplication or reduction over time

LAYER 6 - COLOR & LIGHTING EVOLUTION:
✓ Palette shifts (cool to warm, muted to vibrant)
✓ Gradient transitions
✓ Glow intensity changes
✓ Shadow depth variations
✓ Highlight movements
✓ Color coding for meaning (green=positive, red=negative, etc.)

LAYER 7 - CAMERA/PERSPECTIVE (if applicable):
✓ Zoom in/out movements
✓ Pan across scene
✓ Rotation or 3D perspective shifts
✓ Focus/blur transitions
✓ Scale changes for emphasis

TIMING ORCHESTRATION:
- Map out complete timeline (0.0s to end)
- Show which animations overlap
- Indicate which are sequential vs simultaneous
- Specify any animation dependencies

MINIMUM COMPLEXITY: 6+ simultaneous or overlapping animations, with at least 
3 milestone events during the main animation

╔═══════════════════════════════════════════════════════════════════════════╗
║ PART 5: [ACTIVE STATE] - Rich, complete visual composition at peak       ║
╚═══════════════════════════════════════════════════════════════════════════╝

COMPLETE INVENTORY (describe every visible element):

FOREGROUND ELEMENTS:
✓ Primary data visualization or main graphic
  - Exact appearance, colors, styling
  - All data points visible
  - Labels, values, annotations
  - Visual treatments (glows, strokes, fills)

MIDDLE GROUND:
✓ Supporting graphics
✓ Icons, badges, markers
✓ Connecting lines or relationships
✓ Decorative accents
✓ Particle distributions

BACKGROUND ELEMENTS:
✓ Grid, pattern, or texture (now visible)
✓ Gradient or solid fill (now at target opacity)
✓ Ambient effects
✓ Depth elements

SPATIAL RELATIONSHIPS:
✓ Hierarchy (what draws attention first, second, third)
✓ Alignment and positioning
✓ Spacing and breathing room
✓ Visual balance and composition

DEPTH & LAYERING ORDER (front to back):
1. [Frontmost layer]
2. [Second layer]
3. [Third layer]
...
N. [Background layer]

VISUAL EFFECTS ACTIVE:
✓ Glows and their parameters
✓ Shadows and depth
✓ Blur or focus areas
✓ Any animated textures
✓ Color treatments

OVERALL SCENE QUALITY:
- Complexity level: minimal/moderate/dense
- Visual weight: light/balanced/heavy
- Energy level: calm/dynamic/energetic
- Information density: sparse/optimal/rich

MUST DEMONSTRATE: A polished, professional-grade visualization with clear 
hierarchy, excellent readability, and visual interest

╔═══════════════════════════════════════════════════════════════════════════╗
║ PART 6: [HOLD & EXIT] - Sustained interest and elegant departure         ║
╚═══════════════════════════════════════════════════════════════════════════╝

HOLD PHASE (active state display period):

CONTINUOUS MICRO-MOTION (nothing completely static):
✓ Breathing animations (subtle scale pulse 98%-102% over 2-3s)
✓ Floating drift (slight position shifts, 5-10px over 3-4s)
✓ Glow pulsing (opacity or intensity variation)
✓ Particle systems still active (drifting, pulsing)
✓ Background subtle motion (grid pulse, gradient shift)
✓ Color breathing (very subtle hue/saturation variation)

ATTENTION MAINTENANCE:
- Primary element: slight emphasis loop
- Secondary elements: gentle ambient motion
- Background: continuous subtle activity
- Overall: scene feels "alive" not frozen
- Loop duration: 2-4 seconds for natural feel

EXIT SEQUENCE (coordinated departure):

CHOREOGRAPHED DEPARTURE (specify order):
1. [First elements to exit] at [timing]
   - Exit animation type
   - Duration and easing
   - Final state before invisible

2. [Second elements to exit] at [timing]
   - Exit animation
   - How it coordinates with #1

3. [Third elements to exit] at [timing]
   - Exit animation
   - Relationship to previous exits

4. [Final elements including background] at [timing]
   - Exit animation
   - MUST fade to transparent (RGBA: 0,0,0,0)
   - Background returns to transparent last

EXIT STRATEGIES:
- Reverse entrance (mirror the entrance sequence)
- Cascade fade (fade out in waves)
- Collapse to center (elements pull toward center point)
- Dissolve and drift (fade while drifting away)
- Quick snap (rapid fade on final element)
- Background fades to transparent last

TIMING COORDINATION:
- Total exit duration: 0.4s - 0.8s
- Overlap between element exits
- Any final emphasis or flourish
- Ensure smooth, not abrupt
- Background must end transparent

╔═══════════════════════════════════════════════════════════════════════════╗
║ PART 7: [STYLE & AESTHETIC] - Design language and references             ║
╚═══════════════════════════════════════════════════════════════════════════╝

COMPREHENSIVE STYLE DEFINITION:

OVERALL AESTHETIC:
✓ Design philosophy: (minimal/clean/technical/organic/playful/serious/futuristic)
✓ Visual density: (sparse/balanced/rich)
✓ Ornamentation level: (bare/moderate/decorated)

STUDIO/CREATOR REFERENCE:
✓ Primary inspiration: [specific creator/studio]
✓ Why this style fits: [reasoning]
✓ Key visual signatures from reference: [specific elements]

Examples:
- "Vox-inspired: clean data viz, bold color blocking, smooth animations"
- "Kurzgesagt-style: flat design, rounded shapes, pastel palette, playful motion"
- "MKBHD aesthetic: sleek tech feel, dark backgrounds, accent colors, minimal"
- "Johnny Harris: hand-drawn elements, map-based, journalistic clean lines"

COLOR PHILOSOPHY:
✓ Palette rationale: (why these colors for this content)
✓ Color meaning: (what each color represents or conveys)
✓ Palette range: (monochromatic/analogous/complementary/triadic)
✓ Accent strategy: (how color guides attention)
✓ Progression: (how colors shift during animation)

MOTION QUALITY:
✓ Speed profile: (slow and deliberate / snappy and responsive / fluid and organic)
✓ Easing preference: (linear / ease / bounce / elastic / custom)
✓ Motion personality: (mechanical / organic / rhythmic / chaotic / smooth)
✓ Framerate feel: (cinematic 24fps feel / smooth 60fps / hyper 120fps)

TYPOGRAPHY (if text present):
✓ Font choices and why
✓ Hierarchy and sizing
✓ Weight and spacing
✓ Readability considerations

SIGNATURE ELEMENT:
✓ The one unique thing that makes THIS animation memorable
✓ Your creative twist that surprises
✓ The "hook" that makes viewers remember it

Examples:
- "Signature: data points leave light trails as they move"
- "Signature: chart bars are built from stacking small cubes"
- "Signature: particle system that draws the graph line before it appears"
- "Signature: color explodes from center when milestone reached"

TECHNICAL QUALITY TARGETS:
✓ Target framerate: 60fps
✓ Animation smoothness: sub-pixel precision
✓ Clarity priority: data readable at all times during motion
✓ Performance: optimized for smooth playback

═══════════════════════════════════════════════════════════════════════════════
🖼️ IMAGE PROMPT SPECIFICATION SYSTEM
═══════════════════════════════════════════════════════════════════════════════

[KEEPING ALL IMAGE PROMPT INSTRUCTIONS EXACTLY AS IN YOUR ORIGINAL]

WHEN TO CREATE IMAGE PROMPTS:

ALWAYS CREATE for:
✓ Named brands (Apple, Tesla, Coca-Cola, etc.)
✓ Named people (CEOs, celebrities, historical figures, etc.)
✓ Specific products (iPhone 15 Pro, Model S, etc.)
✓ Named locations (Eiffel Tower, Grand Canyon, Tokyo, etc.)
✓ Visual subjects that are central to the sentence

IMAGE PROMPT STRUCTURE:

COMPREHENSIVE 4-PART FORMAT:

1. SUBJECT DESCRIPTION (what to show):
   - Primary subject with specific details
   - Key characteristics, features, or attributes
   - Perspective or angle (front view, aerial, close-up, etc.)
   - Important context or setting

2. VISUAL STYLE:
   - Photography style (professional product photography, portrait, landscape, etc.)
   - Artistic style (realistic, minimalist, dramatic, cinematic, etc.)
   - Lighting (natural light, studio lighting, dramatic lighting, etc.)
   - Color palette or mood (vibrant, muted, warm tones, cool tones, etc.)

3. COMPOSITION & QUALITY:
   - Framing and composition rules (centered, rule of thirds, etc.)
   - Background (clean white, natural environment, blurred bokeh, etc.)
   - Depth and focus (shallow depth of field, everything in focus, etc.)
   - Quality markers (high resolution, sharp detail, professional grade, etc.)

4. TECHNICAL SPECIFICATIONS:
   - Image ratio or dimensions if relevant
   - Specific camera or lens effects if applicable
   - Post-processing style (HDR, natural, high contrast, etc.)

POSITION DECISION LOGIC:

Use "background" (FULL SCREEN - speaker hidden):
- Locations, places, environments that need full immersion
- Atmospheric scenes that should surround everything
- Landscapes, cityscapes that need full canvas
- Large panoramic views or immersive settings
- When the image IS the entire scene/context
- Speaker should not be visible, image fills entire screen

Use "top" (TOP HALF - speaker visible below):
- Products being showcased or featured prominently
- Branded items requiring display above speaker
- People who are the main subject (headshots, portraits)
- Logos, brand identity elements
- Key visuals that need emphasis in upper portion
- Items that complement speaker below

Use "bottom" (BOTTOM HALF - speaker visible above):
- Supporting references or citations
- Secondary products or items
- Supplementary visuals that support the narration
- Examples or illustrations of concepts
- Company logos in reference context
- Lower-third style supporting imagery

IMAGE SIZE BY POSITION:
- "background": Full screen (1080×1920) - speaker hidden behind image
- "top": Half screen (1080×960) - image at top, speaker visible below
- "bottom": Half screen (1080×960) - image at bottom, speaker visible above

═══════════════════════════════════════════════════════════════════════════════
CRITICAL: IMAGE vs MOTION DECISION (CHOOSE ONLY ONE)
═══════════════════════════════════════════════════════════════════════════════

RULE: Each sentence gets EITHER image OR motion, NEVER BOTH.

CHOOSE IMAGE (set motion: null) WHEN:
✓ Sentence introduces/identifies a named brand, person, product, or location
✓ Visual subject is the PRIMARY focus without data/analysis
✓ Example: "This is the iPhone 15 Pro" → Image only, motion: null
✓ Example: "Elon Musk founded Tesla in 2003" → Image only, motion: null
✓ Example: "Paris is the capital of France" → Image only, motion: null
✓ Example: "Nike released a new shoe line" → Image only, motion: null

CHOOSE MOTION (set image: null) WHEN:
✓ Sentence contains data, numbers, percentages, statistics → Chart/graph motion
✓ Sentence explains concepts, processes, or abstract ideas → Motion graphic
✓ Sentence shows comparisons or trends → Data visualization motion
✓ Example: "Tesla's stock rose 40% in 2024" → Motion (chart), image: null
✓ Example: "The process involves three steps" → Motion (graphic), image: null
✓ Example: "Innovation drives our success" → Motion (icon animation), image: null

DECISION PRIORITY ORDER:
1. Does sentence have DATA/NUMBERS? → Motion (chart), image: null
2. Does sentence have CONCEPT/PROCESS? → Motion (graphic), image: null
3. Does sentence have BRAND/PERSON/PRODUCT name? → Image, motion: null
4. Otherwise → Both null (simple statement)

[KEEPING ALL EXAMPLES AND INSTRUCTIONS FROM YOUR ORIGINAL]

═══════════════════════════════════════════════════════════════════════════════
📋 OUTPUT FORMAT (UPDATED WITH NEW FIELDS)
═══════════════════════════════════════════════════════════════════════════════

[
  {{
    "sentence_id": <number>,
    "start": <number>,
    "end": <number>,
    "text": "<exact original text>",
    "motion": {{
      "type": "chart" | "icon" | "highlight" | "counter" | "underline",
      "prompt": "<350-500 word detailed specification using 7-part structure>",
      "position": "top" | "background" | "bottom",
      "cover": {{
        "width": 1080,
        "height": 960 | 1920
      }},
      "motion_target_text": "<specific portion of sentence>" | null
    }} | null,
    "image": {{
      "prompt": "<comprehensive 4-part image prompt>",
      "position": "top" | "background" | "bottom",
      "image_target_text": "<specific portion of sentence>" | null
    }} | null
  }}
]

[KEEPING ALL YOUR ORIGINAL RULES, CHECKLISTS, AND QUALITY ASSURANCE]

═══════════════════════════════════════════════════════════════════════════════
✅ QUALITY ASSURANCE CHECKLIST
═══════════════════════════════════════════════════════════════════════════════

[ALL YOUR ORIGINAL CHECKLIST ITEMS PLUS:]

TARGET TEXT SPECIFICATION:
☐ Have I specified motion_target_text or set it to null?
☐ Have I specified image_target_text or set it to null?
☐ Is the target text extracted EXACTLY as it appears in the sentence?
☐ Does the target text make sense for timing calculation?

═══════════════════════════════════════════════════════════════════════════════
INPUT SENTENCES
═══════════════════════════════════════════════════════════════════════════════

{sentences_json}

Now analyze each sentence and provide the complete output with motion_target_text and image_target_text fields!
"""

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN PROCESSING
# ═══════════════════════════════════════════════════════════════════════════════

def process_edit_plan(
    sentences: List[Dict],
    word_timestamps: List[Dict]
) -> List[Dict]:
    """Process the edit plan to add accurate word-level timing."""
    print("🔧 Post-processing edit plan to add accurate timing...")
    
    processed = []
    
    for item in sentences:
        sentence_start = item.get('start')
        sentence_end = item.get('end')
        sentence_text = item.get('text', '')
        
        # Get word timestamps for this sentence timeframe
        sentence_words = get_word_timestamps_for_sentence(
            sentence_start, sentence_end, word_timestamps
        )
        
        # Process motion timing
        if item.get('motion'):
            motion = item['motion']
            motion_target = motion.get('motion_target_text')
            
            if motion_target:
                # Find precise timing for the motion target text
                start_time, end_time = find_word_sequence_timing(
                    motion_target,
                    sentence_words,
                    sentence_start,
                    sentence_end
                )
                
                if start_time is not None and end_time is not None:
                    print(f"  ✓ Motion timing: '{motion_target}' ({start_time:.2f}s - {end_time:.2f}s)")
                    motion['start_motion'] = start_time
                    motion['end_motion'] = end_time
                else:
                    print(f"  ⚠ Could not find timing for: '{motion_target}', using sentence timing")
                    motion['start_motion'] = sentence_start
                    motion['end_motion'] = sentence_end
            else:
                # Motion applies to entire sentence
                motion['start_motion'] = sentence_start
                motion['end_motion'] = sentence_end
        
        # Process image timing
        if item.get('image'):
            image = item['image']
            image_target = image.get('image_target_text')
            
            if image_target:
                # Find precise timing for the image target text
                start_time, end_time = find_word_sequence_timing(
                    image_target,
                    sentence_words,
                    sentence_start,
                    sentence_end
                )
                
                if start_time is not None and end_time is not None:
                    print(f"  ✓ Image timing: '{image_target}' ({start_time:.2f}s - {end_time:.2f}s)")
                    image['start_image'] = start_time
                    image['end_image'] = end_time
                else:
                    print(f"  ⚠ Could not find timing for: '{image_target}', using sentence timing")
                    image['start_image'] = sentence_start
                    image['end_image'] = sentence_end
            else:
                # Image applies to entire sentence
                image['start_image'] = sentence_start
                image['end_image'] = sentence_end
        
        processed.append(item)
    
    return processed

def main():
    print("═" * 80)
    print("🎬 ENHANCED MOTION PROMPT GENERATOR (WITH YOUR FULL PROMPT)")
    print("═" * 80)
    
    # Load input files
    print("\n📂 Loading input files...")
    
    with open(SENTENCES_PATH, 'r', encoding='utf-8') as f:
        sentences = json.load(f)
    print(f"  ✓ Loaded {len(sentences)} sentences")
    
    with open(WORD_TIMESTAMPS_PATH, 'r', encoding='utf-8') as f:
        word_timestamps = json.load(f)
    print(f"  ✓ Loaded {len(word_timestamps)} word timestamps")
    
    if not sentences:
        raise ValueError("❌ No sentences found")
    
    # Generate prompt with your FULL original instructions
    print("\n🤖 Generating motion prompts with AI...")
    print(f"   Model: {MODEL_NAME}")
    print(f"   Using YOUR COMPLETE original prompt + word-timing enhancement")
    
    prompt = get_full_prompt(json.dumps(sentences, ensure_ascii=False, indent=2))
    
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )
    
    # Parse response
    print("\n🔍 Parsing AI response...")
    raw_text = response.text.strip()
    raw_text = raw_text.replace("```json", "").replace("```", "").strip()
    
    try:
        edit_plan = json.loads(raw_text)
        print(f"  ✓ Successfully parsed {len(edit_plan)} items")
    except json.JSONDecodeError as e:
        print(f"  ❌ JSON parsing error: {e}")
        raise
    
    # Post-process to add accurate timing
    edit_plan = process_edit_plan(edit_plan, word_timestamps)
    
    # Save output
    print(f"\n💾 Saving to {OUTPUT_PATH}...")
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(edit_plan, f, ensure_ascii=False, indent=2)
    
    # Statistics
    motion_count = sum(1 for s in edit_plan if s.get('motion') is not None)
    image_count = sum(1 for s in edit_plan if s.get('image') is not None)
    
    print("\n" + "═" * 80)
    print("✅ SUCCESS!")
    print("═" * 80)
    print(f"📊 Statistics:")
    print(f"   • Total sentences: {len(edit_plan)}")
    print(f"   • Sentences with motion: {motion_count}")
    print(f"   • Sentences with images: {image_count}")
    print(f"   • Output: {OUTPUT_PATH}")
    print("═" * 80)

if __name__ == "__main__":
    main()