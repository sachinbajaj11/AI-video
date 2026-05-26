import json
from pathlib import Path
from google import genai

# ════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ════════════════════════════════════════════════════════════════════════════
MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyDXdZcRwo3u-aOJkZ_ihG55cTMTROWllb4"

EDIT_PLAN_PATH = Path("output/edit_plan_enhanced.json")
OUTPUT_DIR = Path("output/render")

FRAME_WIDTH = 1080
FRAME_HEIGHT = 1920

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

client = genai.Client(api_key=API_KEY)


# ════════════════════════════════════════════════════════════════════════════
# GSAP SYNC INJECTION CODE (ADDED FOR FRAME RENDERING)
# ════════════════════════════════════════════════════════════════════════════
GSAP_SYNC_INJECTION = """
<script>
// ═══════════════════════════════════════════════════════════════════════════
// INJECTED: GSAP FORCED TIMELINE SYNC FOR FRAME RENDERING
// ═══════════════════════════════════════════════════════════════════════════
(function() {
  console.log("[SCENE] Installing GSAP forced timeline sync");
  
  window.__SCENE_TIME__ = 0;
  let syncInstalled = false;
  
  function installSync() {
    if (syncInstalled) return;
    
    // Wait for GSAP to load
    if (!window.gsap || !window.gsap.globalTimeline) {
      setTimeout(installSync, 50);
      return;
    }
    
    syncInstalled = true;
    console.log("[SCENE] GSAP detected, overriding ticker");
    
    // Disable lag smoothing for deterministic rendering
    window.gsap.ticker.lagSmoothing(0);
    
    // Listen for time updates from parent
    window.addEventListener("message", function(e) {
      if (e.data && e.data.type === "SET_TIME") {
        window.__SCENE_TIME__ = e.data.time;
        
        // Method 1: Directly seek the global timeline
        if (window.gsap.globalTimeline) {
          window.gsap.globalTimeline.time(e.data.time);
        }
        
        // Method 2: Force update root (belt and suspenders)
        if (window.gsap.updateRoot) {
          window.gsap.updateRoot(e.data.time);
        }
      }
    });
    
    // Notify parent we're ready
    window.parent.postMessage({ type: "SCENE_READY" }, "*");
    console.log("[SCENE] SCENE_READY sent to parent");
  }
  
  // Install when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', installSync);
  } else {
    installSync();
  }
  
  // Also try immediately
  installSync();
})();
// ═══════════════════════════════════════════════════════════════════════════
</script>
"""


def resolve_render_dimensions(cover):
    if cover is None:
        return FRAME_WIDTH, FRAME_HEIGHT, "fullscreen"
    height = int(cover.get("height", FRAME_HEIGHT))
    if height >= FRAME_HEIGHT:
        return FRAME_WIDTH, FRAME_HEIGHT, "fullscreen"
    return FRAME_WIDTH, height, "top-overlay"


# ════════════════════════════════════════════════════════════════════════════
# PERFECT PROMPT - FIXES THE BACKGROUND ISSUE
# ════════════════════════════════════════════════════════════════════════════
def build_motion_prompt(motion_type, motion_prompt, width, height, render_mode, duration=3.0):
    
    prompt = f"""
You are an ELITE motion graphics developer creating CINEMATIC HTML animations for professional video.

Your work must look like Apple keynote presentations or Netflix documentary graphics.

═══════════════════════════════════════════════════════════════════════════════
🎯 CRITICAL TECHNICAL REQUIREMENTS
═══════════════════════════════════════════════════════════════════════════════

CANVAS: {width}px × {height}px
MODE: {render_mode}
DURATION: ~{duration} seconds
TYPE: {motion_type}

MANDATORY OUTPUT STRUCTURE:
✓ Complete HTML5 document starting with <!DOCTYPE html>
✓ ALL CSS in <style> tags
✓ ALL JavaScript in <script> tags
✓ Body EXACTLY {width}×{height}px with overflow: hidden
✓ Body background MUST be transparent (background: transparent;)
✓ NO markdown blocks, NO explanations
✓ Start with <!DOCTYPE html>


═══════════════════════════════════════════════════════════════════════════════
🚨 CRITICAL BACKGROUND RULES (READ CAREFULLY)
═══════════════════════════════════════════════════════════════════════════════

BODY STYLING (MANDATORY):
body {{
  margin: 0;
  padding: 0;
  width: {width}px;
  height: {height}px;
  overflow: hidden;
  background: transparent;  /* ← CRITICAL: Body is ALWAYS transparent */
  position: relative;
}}

CONTENT CONTAINER (WHERE THE BACKGROUND GOES):
The motion graphic content itself MUST have a rich, dark, cinematic background.
Create a container DIV that holds all visual elements:

<div class="motion-container">
  <!-- All your content goes here -->
</div>

.motion-container {{
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  
  /* RICH GRADIENT BACKGROUND (on the container, NOT body) */
  background: radial-gradient(
    ellipse at top center, 
    #1e3a5f 0%, 
    #0f1923 40%, 
    #000000 100%
  );
  
  /* OR use this alternative gradient */
  background: linear-gradient(
    180deg,
    #0f1419 0%,
    #000000 100%
  );
}}

SUMMARY:
- <body> = transparent background
- .motion-container = rich dark gradient background
- This allows overlay on video without ugly edges


═══════════════════════════════════════════════════════════════════════════════
🎨 LAYERED VISUAL SYSTEM (INSIDE CONTAINER)
═══════════════════════════════════════════════════════════════════════════════

LAYER 1 — Animated Particles (depth effect):
<div class="particles"></div>

.particles {{
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image: 
    radial-gradient(circle, rgba(255,255,255,0.08) 1px, transparent 1px);
  background-size: 40px 40px;
  opacity: 0.4;
  animation: particleDrift 25s linear infinite;
  pointer-events: none;
}}

@keyframes particleDrift {{
  0% {{ transform: translate(0, 0); }}
  100% {{ transform: translate(-40px, -40px); }}
}}


LAYER 2 — Subtle Gradient Overlay (color richness):
<div class="gradient-overlay"></div>

.gradient-overlay {{
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    135deg,
    rgba(59, 130, 246, 0.08) 0%,
    rgba(139, 92, 246, 0.06) 50%,
    rgba(236, 72, 153, 0.08) 100%
  );
  pointer-events: none;
  opacity: 0.6;
}}


LAYER 3 — Glass Container (holds content):
<div class="glass-panel">
  <!-- Main content here: charts, numbers, text, etc. -->
</div>

.glass-panel {{
  position: absolute;
  
  /* Positioning based on content */
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  
  /* Glass morphism effect */
  background: rgba(15, 20, 30, 0.85);
  backdrop-filter: blur(30px) saturate(180%);
  
  /* Borders and shadows */
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 24px;
  
  /* Multi-layer shadow for depth */
  box-shadow:
    0 8px 32px rgba(0, 0, 0, 0.6),
    0 2px 8px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.08);
  
  /* Sizing */
  padding: 60px 80px;
  min-width: 500px;
  
  /* Subtle glow effect */
  position: relative;
}}

.glass-panel::before {{
  content: '';
  position: absolute;
  top: -2px;
  left: -2px;
  right: -2px;
  bottom: -2px;
  background: linear-gradient(
    135deg,
    rgba(59, 130, 246, 0.4),
    rgba(139, 92, 246, 0.3),
    rgba(236, 72, 153, 0.4)
  );
  border-radius: 25px;
  z-index: -1;
  opacity: 0.5;
  filter: blur(15px);
  animation: glowPulse 4s ease-in-out infinite;
}}

@keyframes glowPulse {{
  0%, 100% {{ opacity: 0.4; }}
  50% {{ opacity: 0.7; }}
}}


HTML STRUCTURE EXAMPLE:
<body>
  <div class="motion-container">
    <div class="particles"></div>
    <div class="gradient-overlay"></div>
    
    <div class="glass-panel">
      <!-- Your chart/counter/text content -->
    </div>
  </div>
</body>


═══════════════════════════════════════════════════════════════════════════════
✨ TYPOGRAPHY SYSTEM (BOLD & CINEMATIC)
═══════════════════════════════════════════════════════════════════════════════

FONT IMPORTS (always include):
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Space+Grotesk:wght@600;700&family=JetBrains+Mono:wght@700;800&display=swap" rel="stylesheet">

MASSIVE NUMBERS (counters, stats):
.number {{
  font-family: 'JetBrains Mono', 'SF Mono', monospace;
  font-size: 160px;
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1;
  
  /* Gradient text effect */
  background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 50%, #f472b6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  
  /* Intense glow */
  filter: drop-shadow(0 0 50px rgba(96, 165, 250, 0.9))
          drop-shadow(0 0 100px rgba(167, 139, 250, 0.6));
  
  text-align: center;
  margin: 0;
}}

HEADLINES (powerful):
.headline {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 56px;
  font-weight: 700;
  color: #ffffff;
  text-transform: uppercase;
  letter-spacing: -0.02em;
  margin: 0 0 24px 0;
  text-shadow:
    0 2px 8px rgba(0, 0, 0, 0.6),
    0 4px 16px rgba(0, 0, 0, 0.4);
}}

LABELS (clean):
.label {{
  font-family: 'Inter', sans-serif;
  font-size: 24px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.7);
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin: 0;
}}


═══════════════════════════════════════════════════════════════════════════════
🔧 MANDATORY LIBRARIES
═══════════════════════════════════════════════════════════════════════════════

ALWAYS INCLUDE GSAP:
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>

{get_type_libraries(motion_type)}


═══════════════════════════════════════════════════════════════════════════════
📊 TYPE-SPECIFIC IMPLEMENTATION GUIDE
═══════════════════════════════════════════════════════════════════════════════

{get_complete_implementation_guide(motion_type)}


═══════════════════════════════════════════════════════════════════════════════
🎬 YOUR CREATIVE BRIEF
═══════════════════════════════════════════════════════════════════════════════

ANIMATION DESCRIPTION:
{motion_prompt}

IMPLEMENTATION CHECKLIST:
✓ <body> has transparent background
✓ .motion-container has rich dark gradient
✓ Add particles layer for depth
✓ Add gradient overlay for color
✓ Content in glass-panel with blur/glow
✓ Use GSAP for all animations
✓ Typography is bold and readable
✓ Numbers/stats have gradient + glow
✓ Smooth easing (power3.out, back.out)
✓ Multi-layer shadows for depth

QUALITY STANDARD:
Make it look like a $20,000 motion graphics piece from Apple or Netflix.

OUTPUT: Complete HTML starting with <!DOCTYPE html>
NO markdown blocks, NO explanations, ONLY the code.
""".strip()

    return prompt


# ════════════════════════════════════════════════════════════════════════════
# TYPE-SPECIFIC LIBRARIES
# ════════════════════════════════════════════════════════════════════════════
def get_type_libraries(motion_type):
    libs = []
    
    if motion_type == "chart":
        libs.append('<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>')
    
    if motion_type == "counter":
        libs.append('<script src="https://cdnjs.cloudflare.com/ajax/libs/countup.js/2.6.2/countUp.umd.min.js"></script>')
    
    if motion_type == "icon":
        libs.append('<script src="https://unpkg.com/feather-icons"></script>')
    
    if libs:
        return "TYPE-SPECIFIC LIBRARIES:\n" + '\n'.join(libs)
    return ""


# ════════════════════════════════════════════════════════════════════════════
# COMPLETE IMPLEMENTATION GUIDES
# ════════════════════════════════════════════════════════════════════════════
def get_complete_implementation_guide(motion_type):
    
    guides = {
        "chart": """
CHART IMPLEMENTATION — COMPLETE CODE EXAMPLE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

HTML STRUCTURE:
<body>
  <div class="motion-container">
    <div class="particles"></div>
    <div class="gradient-overlay"></div>
    
    <div class="glass-panel">
      <div class="chart-header">
        <div class="label">DATA SCIENCE & ML</div>
        <div class="headline">50% Growth</div>
      </div>
      <div class="chart-wrapper">
        <canvas id="myChart" width="700" height="400"></canvas>
      </div>
    </div>
  </div>
</body>

CSS STYLING:
.chart-header {{
  text-align: center;
  margin-bottom: 40px;
}}

.chart-wrapper {{
  width: 700px;
  height: 400px;
  position: relative;
}}

CHART.JS DARK THEME:
<script>
window.addEventListener('DOMContentLoaded', () => {{
  const ctx = document.getElementById('myChart').getContext('2d');
  
  // Create gradient for bars
  const gradient = ctx.createLinearGradient(0, 0, 0, 400);
  gradient.addColorStop(0, 'rgba(96, 165, 250, 0.9)');
  gradient.addColorStop(1, 'rgba(96, 165, 250, 0.3)');
  
  const chart = new Chart(ctx, {{
    type: 'bar',
    data: {{
      labels: ['2022', '2023', '2024'],
      datasets: [{{
        label: 'Growth',
        data: [30, 40, 50],
        backgroundColor: gradient,
        borderColor: '#60a5fa',
        borderWidth: 2,
        borderRadius: 16,
        barThickness: 90
      }}]
    }},
    options: {{
      responsive: false,
      maintainAspectRatio: false,
      plugins: {{
        legend: {{ display: false }},
        tooltip: {{ enabled: false }}
      }},
      scales: {{
        x: {{
          grid: {{ display: false }},
          ticks: {{
            color: 'rgba(255, 255, 255, 0.7)',
            font: {{ size: 18, family: 'Inter', weight: '600' }}
          }}
        }},
        y: {{
          grid: {{
            color: 'rgba(255, 255, 255, 0.1)',
            lineWidth: 1
          }},
          ticks: {{
            color: 'rgba(255, 255, 255, 0.7)',
            font: {{ size: 16, family: 'Inter' }},
            callback: (value) => value + '%'
          }}
        }}
      }},
      animation: {{
        duration: 2000,
        easing: 'easeInOutQuart'
      }}
    }}
  }});
  
  // GSAP entrance animation
  gsap.timeline()
    .from('.glass-panel', {{
      scale: 0.9,
      opacity: 0,
      duration: 0.8,
      ease: 'back.out(1.4)'
    }})
    .from('.label', {{
      y: -20,
      opacity: 0,
      duration: 0.6
    }}, '-=0.4')
    .from('.headline', {{
      y: -20,
      opacity: 0,
      duration: 0.6
    }}, '-=0.3');
}});
</script>
""",

        "counter": """
COUNTER IMPLEMENTATION — COMPLETE CODE EXAMPLE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

HTML STRUCTURE:
<body>
  <div class="motion-container">
    <div class="particles"></div>
    <div class="gradient-overlay"></div>
    
    <div class="glass-panel">
      <div class="counter-display">
        <div class="number" id="counter">0%</div>
        <div class="glow-ring"></div>
      </div>
      <div class="label">Average Growth</div>
    </div>
  </div>
</body>

CSS STYLING:
.glass-panel {{
  text-align: center;
  padding: 80px 100px;
}}

.counter-display {{
  position: relative;
  display: inline-block;
  margin-bottom: 40px;
}}

.glow-ring {{
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 450px;
  height: 450px;
  border-radius: 50%;
  background: conic-gradient(
    from 0deg,
    #60a5fa,
    #a78bfa,
    #f472b6,
    #60a5fa
  );
  filter: blur(50px);
  opacity: 0.5;
  z-index: -1;
  animation: rotate 10s linear infinite;
}}

@keyframes rotate {{
  100% {{ transform: translate(-50%, -50%) rotate(360deg); }}
}}

COUNTER ANIMATION:
<script>
window.addEventListener('DOMContentLoaded', () => {{
  // Animate with CountUp.js
  const counter = new countUp.CountUp('counter', 50, {{
    duration: 2.5,
    suffix: '%',
    useEasing: true,
    easingFn: (t, b, c, d) => {{
      return c * ((t = t / d - 1) * t * t + 1) + b;
    }}
  }});
  
  // GSAP timeline
  const tl = gsap.timeline();
  
  tl.from('.glass-panel', {{
    scale: 0.85,
    opacity: 0,
    duration: 0.8,
    ease: 'back.out(1.4)'
  }})
  .add(() => {{
    counter.start();
  }})
  .to('.number', {{
    scale: 1.08,
    duration: 0.3,
    repeat: 1,
    yoyo: true,
    ease: 'power2.inOut'
  }}, '+=2.3')
  .from('.label', {{
    y: 30,
    opacity: 0,
    duration: 0.6
  }}, '-=0.5');
}});
</script>
""",

        "highlight": """
HIGHLIGHT/KEYWORDS — COMPLETE CODE EXAMPLE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

HTML STRUCTURE:
<body>
  <div class="motion-container">
    <div class="particles"></div>
    <div class="gradient-overlay"></div>
    
    <div class="glass-panel">
      <div class="keywords">
        <div class="keyword-item">
          <div class="keyword-badge">01</div>
          <div class="keyword-text">SPEED</div>
        </div>
        <div class="keyword-item">
          <div class="keyword-badge">02</div>
          <div class="keyword-text">COST</div>
        </div>
        <div class="keyword-item">
          <div class="keyword-badge">03</div>
          <div class="keyword-text">RELIABILITY</div>
        </div>
      </div>
    </div>
  </div>
</body>

CSS STYLING:
.keywords {{
  display: flex;
  flex-direction: column;
  gap: 50px;
}}

.keyword-item {{
  display: flex;
  align-items: center;
  gap: 30px;
  opacity: 0;
}}

.keyword-badge {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 36px;
  font-weight: 700;
  color: rgba(255, 255, 255, 0.3);
  min-width: 80px;
}}

.keyword-text {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 56px;
  font-weight: 700;
  color: #ffffff;
  text-shadow: 0 0 40px rgba(96, 165, 250, 0.6);
  position: relative;
}}

.keyword-text::after {{
  content: '';
  position: absolute;
  bottom: -10px;
  left: 0;
  width: 0;
  height: 4px;
  background: linear-gradient(90deg, #60a5fa, #a78bfa);
  box-shadow: 0 0 20px rgba(96, 165, 250, 0.8);
  transition: width 0.6s ease;
}}

GSAP ANIMATION:
<script>
window.addEventListener('DOMContentLoaded', () => {{
  const tl = gsap.timeline();
  
  tl.from('.glass-panel', {{
    scale: 0.9,
    opacity: 0,
    duration: 0.8,
    ease: 'back.out'
  }})
  .to('.keyword-item', {{
    opacity: 1,
    x: 0,
    duration: 0.7,
    stagger: 0.3,
    ease: 'power3.out',
    onComplete: () => {{
      document.querySelectorAll('.keyword-text').forEach(el => {{
        el.style.setProperty('--width', '100%');
      }});
    }}
  }}, '-=0.4');
  
  // Animate underlines
  gsap.to('.keyword-text::after', {{
    width: '100%',
    duration: 0.6,
    stagger: 0.3,
    delay: 0.5
  }});
}});
</script>
""",

        "icon": """
ICON VISUALIZATION — COMPLETE CODE EXAMPLE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

HTML STRUCTURE:
<body>
  <div class="motion-container">
    <div class="particles"></div>
    <div class="gradient-overlay"></div>
    
    <div class="glass-panel">
      <div class="icon-wrapper">
        <div class="icon-glow"></div>
        <i data-feather="shield" class="main-icon"></i>
      </div>
      <div class="label">Security Risk</div>
    </div>
  </div>
  
  <svg width="0" height="0">
    <defs>
      <linearGradient id="iconGradient" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#60a5fa" />
        <stop offset="100%" style="stop-color:#a78bfa" />
      </linearGradient>
    </defs>
  </svg>
</body>

CSS STYLING:
.glass-panel {{
  text-align: center;
  padding: 80px 100px;
}}

.icon-wrapper {{
  width: 280px;
  height: 280px;
  margin: 0 auto 50px;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}}

.icon-glow {{
  position: absolute;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: radial-gradient(
    circle,
    rgba(96, 165, 250, 0.6) 0%,
    rgba(96, 165, 250, 0) 70%
  );
  filter: blur(40px);
  animation: iconPulse 3s ease-in-out infinite;
}}

@keyframes iconPulse {{
  0%, 100% {{ transform: scale(1); opacity: 0.6; }}
  50% {{ transform: scale(1.15); opacity: 0.9; }}
}}

.main-icon {{
  width: 160px;
  height: 160px;
  stroke: url(#iconGradient);
  stroke-width: 3;
  filter: drop-shadow(0 0 30px rgba(96, 165, 250, 0.8));
  z-index: 1;
}}

ICON ANIMATION:
<script>
window.addEventListener('DOMContentLoaded', () => {{
  // Replace Feather icons
  feather.replace();
  
  const tl = gsap.timeline();
  
  tl.from('.glass-panel', {{
    scale: 0.8,
    opacity: 0,
    duration: 0.8,
    ease: 'back.out(1.4)'
  }})
  .from('.main-icon', {{
    scale: 0,
    rotation: -180,
    opacity: 0,
    duration: 1.2,
    ease: 'elastic.out(1, 0.6)'
  }}, '-=0.4')
  .from('.label', {{
    y: 30,
    opacity: 0,
    duration: 0.6
  }}, '-=0.5');
}});
</script>
""",

        "underline": """
UNDERLINE/EMPHASIS — COMPLETE CODE EXAMPLE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

HTML STRUCTURE:
<body>
  <div class="motion-container">
    <div class="particles"></div>
    <div class="gradient-overlay"></div>
    
    <div class="text-container">
      <h1 class="main-text">
        Master <span class="emphasized">Prompt Engineering</span>
      </h1>
    </div>
  </div>
</body>

CSS STYLING:
.text-container {{
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  max-width: 900px;
  padding: 60px;
}}

.main-text {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 72px;
  font-weight: 700;
  color: #ffffff;
  line-height: 1.2;
  margin: 0;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.6);
}}

.emphasized {{
  position: relative;
  display: inline-block;
  background: linear-gradient(135deg, #60a5fa, #a78bfa, #f472b6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}}

.emphasized::after {{
  content: '';
  position: absolute;
  bottom: -12px;
  left: 0;
  width: 100%;
  height: 5px;
  background: linear-gradient(90deg, #60a5fa, #a78bfa, #f472b6);
  border-radius: 3px;
  transform: scaleX(0);
  transform-origin: left;
  box-shadow: 0 0 25px rgba(96, 165, 250, 0.8);
}}

UNDERLINE ANIMATION:
<script>
window.addEventListener('DOMContentLoaded', () => {{
  gsap.timeline()
    .from('.main-text', {{
      y: 60,
      opacity: 0,
      duration: 0.8,
      ease: 'power3.out'
    }})
    .to('.emphasized::after', {{
      scaleX: 1,
      duration: 0.8,
      ease: 'power2.inOut'
    }}, '-=0.2');
}});
</script>
"""
    }
    
    return guides.get(motion_type, guides["chart"])


# ════════════════════════════════════════════════════════════════════════════
# HTML SANITIZER
# ════════════════════════════════════════════════════════════════════════════
def sanitize_html(html: str) -> str:
    html = html.strip()
    
    if html.startswith("```"):
        lines = html.split('\n')
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        html = '\n'.join(lines)
    
    lower = html.lower()
    end_tag = "</html>"
    if end_tag in lower:
        idx = lower.find(end_tag)
        return html[:idx + len(end_tag)]
    
    return html


# ════════════════════════════════════════════════════════════════════════════
# INJECT GSAP SYNC CODE INTO HTML
# ════════════════════════════════════════════════════════════════════════════
def inject_gsap_sync(html_code: str) -> str:
    """
    Inject GSAP synchronization code into the HTML.
    Inserts before </head> tag, or at start of <body> if no </head>.
    """
    # Try to inject before </head>
    if '</head>' in html_code.lower():
        # Find the position of </head> (case-insensitive)
        import re
        pattern = re.compile(r'</head>', re.IGNORECASE)
        html_code = pattern.sub(GSAP_SYNC_INJECTION + '\n</head>', html_code, count=1)
    # Fallback: inject after <body>
    elif '<body' in html_code.lower():
        import re
        pattern = re.compile(r'(<body[^>]*>)', re.IGNORECASE)
        html_code = pattern.sub(r'\1\n' + GSAP_SYNC_INJECTION, html_code, count=1)
    else:
        # Last resort: prepend to content
        html_code = GSAP_SYNC_INJECTION + '\n' + html_code
    
    return html_code


# ════════════════════════════════════════════════════════════════════════════
# MAIN GENERATION
# ════════════════════════════════════════════════════════════════════════════
print("🎬 Loading edit plan...")
with EDIT_PLAN_PATH.open("r", encoding="utf-8") as f:
    edit_plan = json.load(f)

print(f"✅ Loaded {len(edit_plan)} sentences\n")
print("🎨 Generating CINEMATIC motion graphics with GSAP sync...\n")

generated_count = 0

for idx, block in enumerate(edit_plan):
    motion = block.get("motion")
    
    if not motion:
        continue
    
    motion_prompt_text = motion.get("prompt")
    motion_type = motion.get("type", "ui")
    cover = motion.get("cover")
    
    if not motion_prompt_text:
        continue
    
    start = block.get("start", 0)
    end = block.get("end", 3)
    duration = end - start
    
    width, height, render_mode = resolve_render_dimensions(cover)
    
    print(f"✨ Scene {idx:02d} | {motion_type.upper()} | {render_mode} | {duration:.1f}s")
    
    prompt = build_motion_prompt(
        motion_type=motion_type,
        motion_prompt=motion_prompt_text,
        width=width,
        height=height,
        render_mode=render_mode,
        duration=duration
    )
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt]
        )
        
        raw_html = response.text
        html_code = sanitize_html(raw_html)
        
        # 🔥 NEW: Inject GSAP sync code
        html_code = inject_gsap_sync(html_code)
        
        scene_filename = f"scene_{idx:02d}.html"
        output_path = OUTPUT_DIR / scene_filename
        output_path.write_text(html_code, encoding="utf-8")
        
        block["file"] = scene_filename
        block["render"] = {
            "mode": render_mode,
            "width": width,
            "height": height,
            "duration": duration,
            "theme": "dark",
            "alignment": "top"
        }
        
        generated_count += 1
        print(f"   ✅ CINEMATIC + SYNC — {scene_filename}")
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        continue

print(f"\n🎉 Generated {generated_count} CINEMATIC motion graphics with GSAP sync!")
print(f"📂 Output: {OUTPUT_DIR}")

with EDIT_PLAN_PATH.open("w", encoding="utf-8") as f:
    json.dump(edit_plan, f, indent=2, ensure_ascii=False)

print("✅ Edit plan updated with render metadata")
print("✅ All scenes include GSAP forced timeline sync for frame rendering")