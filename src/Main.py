from flask import Flask, render_template, jsonify, request, send_from_directory, send_file
import json
import os

app = Flask(__name__, static_folder='static', template_folder='templates')

WORD_JSON  = "output/word_timestamps.json"
FINAL_JSON = "output/lines.json"
ANN_JSON   = "output/annotated_lines.json"   # annotations saved here


# ── helpers ───────────────────────────────────────────────────────────────────

def load_lines_data():
    if not os.path.exists(FINAL_JSON):
        return []
    with open(FINAL_JSON, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_annotated_data():
    """Load annotated file if it exists, fall back to raw lines."""
    if os.path.exists(ANN_JSON):
        with open(ANN_JSON, 'r', encoding='utf-8') as f:
            return json.load(f)
    return load_lines_data()

def save_annotated_data(data):
    os.makedirs('output', exist_ok=True)
    with open(ANN_JSON, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── pages ─────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/viewer')
def viewer():
    return render_template('Edit.html')

@app.route('/annotator')
def annotator():
    return render_template('annotator_v4.html')


# ── API: words ────────────────────────────────────────────────────────────────

@app.route('/api/words')
def get_words():
    if not os.path.exists(WORD_JSON):
        demo = [
            {"word": "First,",     "start": 0.0,  "end": 0.76},
            {"word": "let's",      "start": 1.14, "end": 1.36},
            {"word": "talk",       "start": 1.36, "end": 1.5},
            {"word": "about",      "start": 1.5,  "end": 1.72},
            {"word": "the",        "start": 1.72, "end": 1.84},
            {"word": "market",     "start": 1.84, "end": 2.1},
            {"word": "size.",      "start": 2.1,  "end": 2.6},
            {"word": "Global",     "start": 3.0,  "end": 3.4},
            {"word": "smartphone", "start": 3.4,  "end": 3.9},
            {"word": "users",      "start": 3.9,  "end": 4.2},
            {"word": "reached",    "start": 4.2,  "end": 4.6},
            {"word": "6.8",        "start": 4.6,  "end": 4.9},
            {"word": "billion",    "start": 4.9,  "end": 5.3},
            {"word": "in",         "start": 5.3,  "end": 5.45},
            {"word": "2023.",      "start": 5.45, "end": 6.0},
            {"word": "This",       "start": 6.5,  "end": 6.7},
            {"word": "marks",      "start": 6.7,  "end": 6.95},
            {"word": "a",          "start": 6.95, "end": 7.05},
            {"word": "4%",         "start": 7.05, "end": 7.4},
            {"word": "increase",   "start": 7.4,  "end": 7.9},
            {"word": "from",       "start": 7.9,  "end": 8.1},
            {"word": "last",       "start": 8.1,  "end": 8.3},
            {"word": "year.",      "start": 8.3,  "end": 8.8},
        ]
        return jsonify({"words": demo, "source": "demo"})

    with open(WORD_JSON, 'r', encoding='utf-8') as f:
        words = json.load(f)
    return jsonify({"words": words, "source": "file"})


# ── API: lines ────────────────────────────────────────────────────────────────

@app.route('/api/save_lines', methods=['POST'])
def save_lines():
    data = request.json
    lines = data.get('lines', [])
    os.makedirs('output', exist_ok=True)
    with open(FINAL_JSON, 'w', encoding='utf-8') as f:
        json.dump(lines, f, indent=2, ensure_ascii=False)
    return jsonify({"success": True, "count": len(lines), "path": FINAL_JSON})

@app.route('/api/load_lines')
def load_lines():
    lines = load_annotated_data()
    return jsonify({"lines": lines})


# ── API: annotation ───────────────────────────────────────────────────────────

@app.route('/api/save_annotation', methods=['POST'])
def save_annotation():
    """
    Save annotation for a single line and persist to annotated_lines.json.

    Request body:
    {
        "line_index": 3,
        "annotation": {
            "contentType": "motion",
            "prompt": "Flying GDP numbers with orange particles",
            "style": "Kinetic Typography"
        }
    }

    Writes into each line:
    {
        "annotation": { ...raw frontend data... },
        "edit": {
            "edit_type": "motion",
            "motion_prompt": "...",
            "motion_style": "..."
        }
    }
    """
    body = request.get_json(force=True)
    line_index = body.get('line_index')
    annotation = body.get('annotation', {})

    if line_index is None:
        return jsonify({"success": False, "error": "line_index missing"}), 400

    lines = load_annotated_data()

    if line_index < 0 or line_index >= len(lines):
        return jsonify({"success": False, "error": f"line_index {line_index} out of range"}), 400

    content_type = annotation.get('contentType')

    # Build structured edit block
    if content_type == 'motion':
        edit_block = {
            "edit_type": "motion",
            "requirements": {
                "prompt": annotation.get('prompt', ''),
                "style":  annotation.get('style', '') or None
            }
        }

    elif content_type == 'broll':
        edit_block = {
            "edit_type":         "broll",
            "broll_description": annotation.get('description', ''),
            "broll_mood":        annotation.get('mood', ''),
            "broll_shot":        annotation.get('shot', '')
        }

    elif content_type == 'image':
        prompt        = annotation.get('prompt', '').strip()
        uploaded_file = annotation.get('uploadedFileName', '').strip()

        if uploaded_file:
            # User uploaded a file — no prompt, style is null
            requirements = {
                "source":    "file",
                "file_path": f"input/{uploaded_file}",
                "style":     None
            }
        else:
            # User wrote a prompt — include style if selected
            requirements = {
                "source": "prompt",
                "prompt": prompt,
                "style":  annotation.get('imgStyle', '') or None
            }

        edit_block = {
            "edit_type":    "image",
            "requirements": requirements
        }

    elif content_type == 'zoom':
        edit_block = {
            "edit_type":     "zoom",
            "zoom_style":    annotation.get('zoomStyle', ''),
            "zoom_scale":    annotation.get('zoomScale', 1.2),
            "zoom_duration": annotation.get('zoomDuration', 0.5),
            "zoom_easing":   annotation.get('zoomEasing', '')
        }

    elif content_type == 'subtitle':
        edit_block = {
            "edit_type":       "subtitle",
            "subtitle_style":  annotation.get('subtitleStyle', ''),
            "font_weight":     annotation.get('fontWeight', ''),
            "text_color":      annotation.get('textColor', '#ffffff'),
            "highlight_color": annotation.get('highlightColor', '#00e5ff'),
            "anim_in":         annotation.get('animIn', '')
        }

    elif content_type is None:
        # User cleared — remove annotation and edit, reorder remaining keys
        line = lines[line_index]
        CORE_KEYS = ['type', 'index', 'text', 'start', 'end', 'duration']
        ordered = {}
        for k in CORE_KEYS:
            if k in line:
                ordered[k] = line[k]
        for k, v in line.items():
            if k not in CORE_KEYS and k not in ('annotation', 'edit'):
                ordered[k] = v
        lines[line_index] = ordered
        save_annotated_data(lines)
        return jsonify({"success": True, "line_index": line_index, "edit": None})

    else:
        return jsonify({"success": False, "error": f"Unknown contentType: {content_type}"}), 400

    # Rebuild the line with fixed key order:
    # core fields first (type, index, text, start, end, duration), then annotation + edit at the bottom
    line = lines[line_index]
    CORE_KEYS = ['type', 'index', 'text', 'start', 'end', 'duration']

    ordered = {}
    for k in CORE_KEYS:
        if k in line:
            ordered[k] = line[k]
    # carry over any other non-annotation keys (future-proof)
    for k, v in line.items():
        if k not in CORE_KEYS and k not in ('annotation', 'edit'):
            ordered[k] = v
    # annotation and edit always last
    ordered['edit']        = edit_block

    lines[line_index] = ordered
    save_annotated_data(lines)

    return jsonify({
        "success":    True,
        "line_index": line_index,
        "edit":       edit_block
    })


@app.route('/api/save_all_annotations', methods=['POST'])
def save_all_annotations():
    """
    Save all annotations at once when user clicks Save JSON button.
    Merges frontend annotation state into the lines and writes annotated_lines.json.

    Request body:
    {
        "annotations": {
            "1": { "contentType": "motion", "prompt": "...", "style": "..." },
            "5": { "contentType": "image", "prompt": "..." },
            ...
        }
    }
    """
    CORE_KEYS = ['type', 'index', 'text', 'start', 'end', 'duration']
    EDIT_TYPE_MAP = {'motion':'motion','broll':'broll','image':'image','zoom':'zoom','subtitle':'subtitle'}

    body        = request.get_json(force=True)
    ann_map     = body.get('annotations', {})   # keys are strings from JS
    lines       = load_annotated_data()
    annotated   = 0

    for line_index, line in enumerate(lines):
        annotation   = ann_map.get(str(line_index)) or {}
        content_type = annotation.get('contentType')

        # Build edit block
        if content_type == 'motion':
            edit_block = {
                "edit_type": "motion",
                "requirements": {
                    "prompt": annotation.get('prompt', ''),
                    "style":  annotation.get('style', '') or None
                }
            }
        elif content_type == 'broll':
            edit_block = {
                "edit_type": "broll",
                "requirements": {
                    "description": annotation.get('description', ''),
                    "mood":        annotation.get('mood', '') or None,
                    "shot":        annotation.get('shot', '') or None
                }
            }
        elif content_type == 'image':
            prompt        = annotation.get('prompt', '').strip()
            uploaded_file = annotation.get('uploadedFileName', '').strip()
            if uploaded_file:
                requirements = {"source": "file", "file_path": f"input/{uploaded_file}", "style": None}
            else:
                requirements = {"source": "prompt", "prompt": prompt, "style": annotation.get('imgStyle', '') or None}
            edit_block = {"edit_type": "image", "requirements": requirements}
        elif content_type == 'zoom':
            edit_block = {
                "edit_type": "zoom",
                "requirements": {
                    "zoom_style":    annotation.get('zoomStyle', '') or None,
                    "zoom_scale":    annotation.get('zoomScale', 1.2),
                    "zoom_duration": annotation.get('zoomDuration', 0.5),
                    "zoom_easing":   annotation.get('zoomEasing', '') or None
                }
            }
        elif content_type == 'subtitle':
            edit_block = {
                "edit_type": "subtitle",
                "requirements": {
                    "subtitle_style":  annotation.get('subtitleStyle', '') or None,
                    "font_weight":     annotation.get('fontWeight', '') or None,
                    "text_color":      annotation.get('textColor', '#ffffff'),
                    "highlight_color": annotation.get('highlightColor', '#00e5ff'),
                    "anim_in":         annotation.get('animIn', '') or None
                }
            }
        else:
            # No annotation or unknown — strip edit block, keep core keys only
            edit_block = None
            annotation = None

        # Rebuild line with fixed key order
        ordered = {}
        for k in CORE_KEYS:
            if k in line:
                ordered[k] = line[k]
        for k, v in line.items():
            if k not in CORE_KEYS and k not in ('annotation', 'edit'):
                ordered[k] = v
        if edit_block:
            ordered['edit'] = edit_block
            annotated += 1

        lines[line_index] = ordered

    save_annotated_data(lines)
    return jsonify({"success": True, "total": len(lines), "annotated": annotated})


@app.route('/api/load_annotated')
def load_annotated():
    """Return annotated_lines.json — useful for your pipeline."""
    lines = load_annotated_data()
    return jsonify({"lines": lines, "count": len(lines)})


# ── video ─────────────────────────────────────────────────────────────────────

@app.route('/input/video.mp4')
def serve_video():
    video_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'input', 'video.mp4')
    return send_file(video_path, mimetype='video/mp4', conditional=True)


if __name__ == '__main__':
    app.run(debug=True, port=5000)


# ── one-time fix: reorder all lines in annotated_lines.json ──────────────────

@app.route('/api/reorder_all', methods=['POST'])
def reorder_all():
    """
    One-shot endpoint to clean up an existing annotated_lines.json.
    Reorders every line so core fields come first, annotation+edit last.
    Also removes stale edit blocks where edit_type doesn't match contentType.
    Call once via: fetch('/api/reorder_all', {method:'POST'})
    """
    EDIT_TYPE_MAP = {
        'motion':   'motion',
        'broll':    'broll',
        'image':    'image',
        'zoom':     'zoom',
        'subtitle': 'subtitle',
    }
    CORE_KEYS = ['type', 'index', 'text', 'start', 'end', 'duration']

    lines = load_annotated_data()
    fixed = []

    for line in lines:
        ann       = line.get('annotation')
        edit      = line.get('edit')
        content_t = ann.get('contentType') if isinstance(ann, dict) else None

        # Drop stale edit block if edit_type doesn't match contentType
        if isinstance(edit, dict) and content_t:
            if edit.get('edit_type') != EDIT_TYPE_MAP.get(content_t):
                edit = None
        # Drop boolean edit values (old schema artefacts)
        if not isinstance(edit, dict):
            edit = None

        ordered = {}
        for k in CORE_KEYS:
            if k in line:
                ordered[k] = line[k]
        for k, v in line.items():
            if k not in CORE_KEYS and k not in ('annotation', 'edit'):
                ordered[k] = v

        if edit:    
            ordered['edit'] = edit

        fixed.append(ordered)

    save_annotated_data(fixed)
    return jsonify({"success": True, "fixed": len(fixed)})