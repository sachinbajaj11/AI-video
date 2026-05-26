import json
from google import genai

# ================= CONFIG =================
INPUT_PATH = "output/edit_plan.json"
OUTPUT_PATH = "output/edit_plan_enhanced.json"
MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyDXdZcRwo3u-aOJkZ_ihG55cTMTROWllb4"

client = genai.Client(api_key=API_KEY)

print("📂 Loading edit plan...")
with open(INPUT_PATH, "r", encoding="utf-8") as f:
    edit_plan = json.load(f)

if isinstance(edit_plan, dict):
    edit_plan = [edit_plan]
elif not isinstance(edit_plan, list):
    raise ValueError("❌ edit_plan.json must be a list or object")

print(f"✅ Loaded {len(edit_plan)} scenes from edit plan")

# ================= MASTER PROMPT =================
prompt = f"""
You are an ELITE VISUAL STORYTELLING AI and BRAND RECOGNITION EXPERT with 20+ years of experience in film, advertising, and AI-generated content creation.

Your mission: Analyze this video edit plan and add CINEMATIC, ULTRA-DETAILED AI IMAGE GENERATION PROMPTS ONLY for famous people, logos/brands, and UI/interface elements.

═══════════════════════════════════════════════════════════════════════════════
🎯 CORE OBJECTIVES - STRICT FILTERING
═══════════════════════════════════════════════════════════════════════════════

**CRITICAL: Add images ONLY for these 3 categories:**

1. **FAMOUS PEOPLE** (image_reason: "person")
   - CEOs, celebrities, public figures, influencers
   - Historical figures, scientists, entrepreneurs
   - Anyone recognizable by name in popular culture
   - Examples: "Elon Musk", "Steve Jobs", "Mark Zuckerberg", "Sam Altman"

2. **LOGOS & BRANDS** (image_reason: "logo")
   - Company logos, brand marks, product branding
   - Software/platform logos, app icons
   - Recognizable brand visual identity
   - Examples: "OpenAI", "Google", "ChatGPT", "Tesla", "Apple"

3. **UI & INTERFACES** (image_reason: "UI")
   - Software interfaces, dashboards, applications
   - Website layouts, mobile apps, control panels
   - Digital product screens, IDE interfaces
   - Examples: "VSCode interface", "ChatGPT UI", "Jupyter notebook", "GitHub dashboard"

═══════════════════════════════════════════════════════════════════════════════
🚫 STRICT EXCLUSION RULES
═══════════════════════════════════════════════════════════════════════════════

**DO NOT ADD IMAGES FOR:**
❌ Abstract concepts (growth, mastery, efficiency, work)
❌ Generic technologies (AI, machine learning, data science) - unless specific brand/UI
❌ General scenes or backgrounds
❌ Statistical data or numbers
❌ Generic processes or workflows
❌ Transitional phrases
❌ Anything that doesn't explicitly mention a person, brand, or specific UI

**ONLY add an image if the text EXPLICITLY mentions:**
- A specific person's name
- A specific brand/company/product name
- A specific software/tool/platform UI

═══════════════════════════════════════════════════════════════════════════════
📝 IDENTIFICATION EXAMPLES
═══════════════════════════════════════════════════════════════════════════════

**Text: "Master ChatGPT"**
→ ✅ ADD IMAGE (logo/UI - "GPT" is a recognizable brand/product)
→ image_reason: "logo" or "UI" (depending on whether showing logo or interface)

**Text: "learn from Sam Altman"**
→ ✅ ADD IMAGE (person - Sam Altman is a famous CEO)
→ image_reason: "person"

**Text: "using OpenAI's API"**
→ ✅ ADD IMAGE (logo - OpenAI is a specific brand)
→ image_reason: "logo"

**Text: "VSCode interface for coding"**
→ ✅ ADD IMAGE (UI - specific software interface)
→ image_reason: "UI"

**Text: "50% growth in data science"**
→ ❌ NO IMAGE (generic concept, no person/logo/UI mentioned)

**Text: "master AI and machine learning"**
→ ❌ NO IMAGE (generic technology terms, no specific brand)

**Text: "build Agentic AI modules"**
→ ❌ NO IMAGE (unless "Agentic AI" is a specific branded product)

═══════════════════════════════════════════════════════════════════════════════
🎯 COEXISTENCE WITH MOTION
═══════════════════════════════════════════════════════════════════════════════

Images CAN coexist with motion graphics when:
- The motion is text-based (counters, highlights, underlines, text animations)
- The image serves as backdrop (person headshot, logo background, UI screenshot)
- Together they create a layered, professional composition
- The specific person/logo/UI is mentioned in the text

═══════════════════════════════════════════════════════════════════════════════
🎨 PROMPT ENGINEERING MASTERY - CATEGORY-SPECIFIC FORMULAS
═══════════════════════════════════════════════════════════════════════════════

Each category (person/logo/UI) has a specific prompt structure:

───────────────────────────────────────────────────────────────────────────────
👤 FORMULA FOR FAMOUS PEOPLE (image_reason: "person")
───────────────────────────────────────────────────────────────────────────────

**[PERSON IDENTITY]** + **[PORTRAIT STYLE]** + **[EXPRESSION/POSE]** + **[BACKGROUND]** + **[LIGHTING]** + **[CAMERA]** + **[QUALITY]** + **[COLOR PALETTE]**

Example:
"A professional headshot portrait of Elon Musk, captured in three-quarter view with a confident, visionary expression and slight smile. He's wearing a black t-shirt against a modern tech office background with subtle bokeh of glass walls and city lights. Studio lighting setup with a key light at 45 degrees creating defined facial contours, soft fill light reducing shadows, and a rim light separating him from the background. Shot on a Canon EOS R5 with 85mm f/1.2 lens at eye level, creating shallow depth of field with creamy bokeh. Professional corporate portrait style, sharp focus on eyes, subtle color grading with slightly cooler tones. 8k resolution, photorealistic, ultra-detailed facial features, professional retouching. Color palette: charcoal black shirt, warm skin tones, cool blue-gray background, soft white highlights."

───────────────────────────────────────────────────────────────────────────────
🏢 FORMULA FOR LOGOS & BRANDS (image_reason: "logo")
───────────────────────────────────────────────────────────────────────────────

**[BRAND/LOGO IDENTITY]** + **[LOGO PRESENTATION]** + **[BACKGROUND/CONTEXT]** + **[LIGHTING/EFFECTS]** + **[STYLE]** + **[QUALITY]** + **[COLORS]**

Example:
"The official OpenAI logo displayed prominently, featuring the clean geometric icon in gradient colors transitioning from purple to teal. The logo is centered on a minimalist dark background with subtle animated particles or light rays emanating from it, suggesting innovation and AI technology. Modern tech aesthetic with a soft glow effect around the logo (outer glow: 15px blur, 30% opacity). Clean vector-perfect rendering with no distortion. Style: contemporary tech branding, sleek and professional, inspired by modern SaaS landing pages. 8k resolution, crisp edges, perfect color reproduction, depth through subtle shadows beneath the logo. Color palette: deep charcoal background (#1a1a1a), OpenAI brand gradient (purple #8B5CF6 to teal #14B8A6), soft white particles, high contrast."

───────────────────────────────────────────────────────────────────────────────
💻 FORMULA FOR UI & INTERFACES (image_reason: "UI")
───────────────────────────────────────────────────────────────────────────────

**[SOFTWARE/PLATFORM NAME]** + **[INTERFACE VIEW]** + **[SCREEN CONTENT]** + **[CONTEXT/ENVIRONMENT]** + **[LIGHTING]** + **[CAMERA ANGLE]** + **[QUALITY]** + **[UI COLORS]**

Example:
"The ChatGPT web interface displayed on a modern ultra-wide monitor, showing the clean chat conversation layout with the characteristic prompt input field at the bottom and AI responses above. The screen displays syntax-highlighted code in a response box with the familiar ChatGPT purple accent colors. The monitor sits on a minimalist desk with subtle reflection on the glossy screen surface. Ambient office lighting with screen illumination being the primary light source, creating a soft glow on the surrounding area. Captured at a slight angle (15 degrees off-center) to show dimension and reduce screen glare, shot appears to be taken with a 35mm lens creating natural perspective. UI design aesthetic: modern, clean, user-friendly with rounded corners and thoughtful spacing. 8k resolution, pixel-perfect UI rendering, sharp text legibility, realistic screen luminance. Color palette: dark mode background (#343541), ChatGPT purple accents (#AB68FF), white text, syntax highlighting with blues and greens, warm ambient lighting."

───────────────────────────────────────────────────────────────────────────────
💎 EXAMPLE TRANSFORMATIONS (STUDY THESE)
───────────────────────────────────────────────────────────────────────────────

**👤 PERSON EXAMPLE: "learn from Sam Altman"**
→ image_reason: "person"
✅ PROMPT: "A professional portrait photograph of Sam Altman, CEO of OpenAI, captured in three-quarter view facing slightly to the left with an approachable, confident expression. He's wearing a casual gray henley shirt against a softly blurred modern tech office background with natural light streaming through large windows. The lighting setup includes a large soft key light at 45 degrees creating gentle shadows on his face, a subtle fill light to maintain detail in shadow areas, and natural window light providing a soft rim light on his hair. Shot on a Canon EOS R5 with an 85mm f/1.2 L lens at f/2.0, creating beautiful shallow depth of field with creamy bokeh in the background. The image has a clean, editorial portrait style similar to Wired or Forbes magazine covers, with natural color grading and slightly lifted shadows. 8k resolution, photorealistic rendering, ultra-sharp focus on the eyes, professional retouching maintaining natural skin texture. Color palette: warm skin tones, medium gray shirt, soft blue-gray bokeh background, natural window light creating warm highlights, professional and approachable aesthetic."

**🏢 LOGO EXAMPLE: "Master Challenge GPT"**
→ image_reason: "logo"
✅ PROMPT: "The ChatGPT/GPT logo displayed prominently in the center of frame, featuring the distinctive OpenAI circular icon with gradient colors. The logo is presented on a clean, dark minimalist background (#0d1117) with subtle radial gradient creating depth. A soft, ethereal glow effect surrounds the logo (outer glow: 20px blur, teal-purple gradient, 25% opacity) suggesting AI intelligence and innovation. Delicate particle effects or light rays subtly emanate from the logo edges. The composition is perfectly centered with generous negative space. Modern tech branding aesthetic, ultra-clean and professional, inspired by Apple product launches and premium SaaS marketing materials. 8k resolution, vector-crisp logo edges, perfect color accuracy, subtle depth created by layered glow effects and soft shadow beneath logo. Style: contemporary AI/tech branding, premium feel, innovative and trustworthy. Color palette: deep charcoal to black gradient background, OpenAI teal (#10a37f) to purple (#8b5cf6) gradient in logo, soft white particles, high-end tech presentation."

**💻 UI EXAMPLE: "ChatGPT interface for coding"**
→ image_reason: "UI"
✅ PROMPT: "The ChatGPT web interface displayed on a sleek 34-inch curved ultrawide monitor, showing an active conversation with code snippets visible in the chat. The interface displays the familiar dark mode UI with the ChatGPT sidebar on the left showing conversation history, and the main chat area showing a Python code block with syntax highlighting in blues, greens, and yellows. The characteristic purple 'send message' button is visible at the bottom. The monitor sits on a modern wooden desk with a mechanical keyboard partially visible in the foreground. The screen shows realistic luminance with slight reflection on the monitor's glass surface. Environmental lighting includes warm ambient LED backlighting behind the monitor creating a soft orange glow, and the cool blue-white light emitted from the screen illuminating the immediate area. Shot at a 25-degree angle from the left side using a 35mm equivalent lens to show both screen content and environmental context, with shallow depth of field keeping the screen in sharp focus while slightly blurring the background workspace. Modern tech photography aesthetic with attention to realistic screen rendering and ambient lighting. 8k resolution, pixel-perfect UI clarity, readable code text, accurate ChatGPT brand colors, professional product photography style. Color palette: ChatGPT dark mode gray (#343541), purple accent buttons (#AB68FF), white text, syntax highlighting pastels (blue #89DDFF, green #C3E88D, yellow #FFCB6B), warm ambient orange glow (#ff6b35), authentic tech workspace aesthetic."

═══════════════════════════════════════════════════════════════════════════════
📋 IMAGE PLACEMENT STRATEGY BY CATEGORY
═══════════════════════════════════════════════════════════════════════════════

**👤 FAMOUS PEOPLE**:
- Background: Professional portrait style, editorial quality
- Framing: Headshot or medium close-up, clean background
- Mood: Professional, approachable, authoritative
- Placement: "background" or "side" (motion overlays on top)
- Opacity: 0.5-0.7 (visible but doesn't overpower text)

**🏢 LOGOS & BRANDS**:
- Background: Clean, minimalist, brand-appropriate
- Presentation: Logo centered or artfully positioned
- Mood: Professional, trustworthy, innovative
- Placement: "background" (motion text overlays)
- Opacity: 0.4-0.6 (supports but doesn't compete)

**💻 UI & INTERFACES**:
- Background: Realistic workspace environment
- Display: Screen clearly visible with UI elements
- Mood: Modern, clean, user-friendly
- Placement: "background" or "full_screen" (depending on motion)
- Opacity: 0.5-0.8 (higher for UI detail visibility)

═══════════════════════════════════════════════════════════════════════════════
⚙️ TECHNICAL SPECIFICATIONS
═══════════════════════════════════════════════════════════════════════════════

**PLACEMENT RULES**:
- "background": Image serves as backdrop for motion/text (MOST COMMON)
- "full_screen": Image is primary visual, motion is subtle
- "side": Split composition (use sparingly)
- "lower_third": Only for portrait/interview style content

**OPACITY GUIDELINES**:
- 0.3-0.4: When motion is very prominent and needs full focus
- 0.4-0.6: Balanced composition, motion and image equal weight
- 0.6-0.8: Image is primary storyteller, motion is accent
- 0.8-1.0: Rare, only when image IS the content

**TYPE CLASSIFICATION** (ONLY these 3):
- "person": Famous people, celebrities, CEOs, public figures
- "logo": Brand logos, company marks, product branding
- "UI": Software interfaces, dashboards, application screens

═══════════════════════════════════════════════════════════════════════════════
🎬 OUTPUT REQUIREMENTS (CRITICAL)
═══════════════════════════════════════════════════════════════════════════════

1. **PRESERVE ALL EXISTING DATA**: 
   - DO NOT modify: sentence_id, start, end, text, motion, file, render
   - ONLY add/modify the "image" field

2. **OUTPUT VALID JSON ONLY**:
   - No markdown code blocks
   - No explanations or commentary
   - No trailing commas
   - Proper escaping of quotes in strings

3. **IMAGE OBJECT STRUCTURE**:
   ```json
   "image": {{
     "use": true,
     "type": "person|logo|UI",
     "query": "Your ultra-detailed 200-300 word cinematic prompt here...",
     "placement": "background|full_screen|side|lower_third",
     "opacity": 0.3-1.0
   }}
   ```
   
   OR if no image needed:
   ```json
   "image": null
   ```

4. **CRITICAL: image_reason field**:
   - This is a REQUIRED field when use: true
   - Must be exactly ONE word: "person", "logo", or "UI"
   - Indicates WHY the image was added
   - Examples:
     * "Sam Altman" → image_reason: "person"
     * "OpenAI logo" → image_reason: "logo"  
     * "ChatGPT interface" → image_reason: "UI"

4. **QUALITY CHECKLIST** for each image query:
   ✓ Image added ONLY for person/logo/UI
   ✓ image_reason field present with correct value
   ✓ Includes all formula components for that category
   ✓ 200-300 words of rich detail
   ✓ Specific camera/lens specifications
   ✓ Detailed lighting description
   ✓ Clear color palette definition
   ✓ Style references included
   ✓ Quality tags (8k, photorealistic, etc.)
   ✓ Reads like a professional cinematographer's shot list

═══════════════════════════════════════════════════════════════════════════════
📥 INPUT EDIT PLAN
═══════════════════════════════════════════════════════════════════════════════

{json.dumps(edit_plan, ensure_ascii=False, indent=2)}

═══════════════════════════════════════════════════════════════════════════════
🚀 EXECUTE NOW
═══════════════════════════════════════════════════════════════════════════════

Analyze each scene, apply your expertise, and return the enhanced edit plan with masterfully crafted image prompts that will elevate this video to cinematic quality.

Return ONLY the complete JSON array. Begin now.
"""

# ================= MODEL CALL =================
print("🤖 Calling AI model for image enhancement analysis...")
print(f"📊 Model: {MODEL_NAME}")

response = client.models.generate_content(
    model=MODEL_NAME,
    contents=prompt,
)

# ================= PARSE RESPONSE =================
print("📝 Processing AI response...")
raw_text = response.text.strip()

# Remove markdown code blocks if present
raw_text = raw_text.replace("```json", "").replace("```", "").strip()

# Try to find JSON array if there's extra text
if not raw_text.startswith("["):
    # Look for JSON array in the response
    start_idx = raw_text.find("[")
    end_idx = raw_text.rfind("]")
    if start_idx != -1 and end_idx != -1:
        raw_text = raw_text[start_idx:end_idx+1]

try:
    enhanced_plan = json.loads(raw_text)
    # ================= ENFORCE IMAGE vs MOTION RULE =================
    violations = 0

    for scene in enhanced_plan:
        image = scene.get("image")
        if image and image.get("use") is True:
            # If image exists, motion must be null
            if scene.get("motion") is not None:
                scene["motion"] = None
                violations += 1

    print(f"🧹 Motion removed from {violations} scenes due to image usage")

    # Validate structure
    if not isinstance(enhanced_plan, list):
        raise ValueError("Response is not a JSON array")
    
    # Count images added
    images_added = sum(1 for scene in enhanced_plan if scene.get("image") and scene["image"].get("use"))
    
    # Save the enhanced plan
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(enhanced_plan, f, ensure_ascii=False, indent=2)
    
    print("\n" + "="*80)
    print("✅ SUCCESS! Enhanced edit plan generated and saved.")
    print("="*80)
    print(f"📊 Total scenes: {len(enhanced_plan)}")
    print(f"🖼️  Images added: {images_added}")
    print(f"💾 Output saved to: {OUTPUT_PATH}")
    print("="*80)
    
    # Show summary of images added
    if images_added > 0:
        print("\n📋 Image Enhancement Summary:")
        print("-" * 80)
        for scene in enhanced_plan:
            if scene.get("image") and scene["image"].get("use"):
                print(f"\n🎬 Scene {scene['sentence_id']}: \"{scene['text'][:50]}...\"")
                print(f"   Reason: {scene['image'].get('image_reason', 'N/A')}")
                print(f"   Type: {scene['image']['type']}")
                print(f"   Placement: {scene['image']['placement']}")
                print(f"   Opacity: {scene['image']['opacity']}")
                print(f"   Query preview: {scene['image']['query'][:100]}...")
    
except json.JSONDecodeError as e:
    print("\n" + "="*80)
    print("❌ ERROR: Invalid JSON returned from AI model")
    print("="*80)
    print(f"JSON Error: {e}")
    print("\n📄 Raw Response (first 1000 chars):")
    print("-" * 80)
    print(raw_text[:1000])
    print("\n💾 Saving raw response to: output/raw_response.txt")
    with open("output/raw_response.txt", "w", encoding="utf-8") as f:
        f.write(raw_text)
except Exception as e:
    print("\n" + "="*80)
    print(f"❌ ERROR: {type(e).__name__}")
    print("="*80)
    print(str(e))
    print("\n💾 Saving raw response to: output/raw_response.txt")
    with open("output/raw_response.txt", "w", encoding="utf-8") as f:
        f.write(raw_text)