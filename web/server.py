import io
from flask import Flask, Response, request, render_template, jsonify
from PIL import Image, ImageOps, UnidentifiedImageError
from core import pure, corrupted
from core.effects import Delay
from core.pipeline import preview, preview_layers, render_layers
from core.registry import EFFECTS

app = Flask(__name__)

img = Image.open("test images/hall.JPG")

MODES = {"pure": pure, "corrupted": corrupted}

app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024
MAX_SIDE = 2400
MAX_PIXELS = 40_000_000


def load_upload(file_storage):
    try:
        candidate = Image.open(file_storage.stream)
        if candidate.width * candidate.height > MAX_PIXELS:
            raise ValueError("that image has too many pixels")
        candidate = ImageOps.exif_transpose(candidate)
        candidate = candidate.convert("RGB")
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError):
        raise ValueError("that file isn't an image I can read")
    candidate.thumbnail((MAX_SIDE, MAX_SIDE))
    return candidate


@app.errorhandler(413)
def too_large(e):
    return "file is too big (25 MB max)", 413

def clamp(value, low, high):
    return max(low, min(value, high))

def build_chain(items):
    chain = []
    for item in items:
        name = item.get("effect")
        if name not in EFFECTS:
            raise ValueError("unknown effect: " + str(name))
        spec = EFFECTS[name]
        values = {}
        for pname, rules in spec["params"].items():
            raw = item.get("params", {}).get(pname, rules["default"])
            convert = int if rules["type"] == "int" else float
            values[pname] = clamp(convert(raw), rules["min"], rules["max"])
        chain.append(spec["class"](**values))
    return chain

def parse_mask(data):
    if not data:
        return None, False
    shapes = []
    for poly in data.get("shapes", [])[:20]:
        pts = [(clamp(float(x), 0.0, 1.0), clamp(float(y), 0.0, 1.0)) for x, y in poly[:500]]
        if len(pts) >= 3:
            shapes.append(pts)
    return (shapes or None), bool(data.get("inclusive", False))

def parse_layers(items):
    layers = []
    for item in items[:12]:
        if not item.get("visible", True):
            continue
        mode_name = item.get("mode", "pure")
        if mode_name not in MODES:
            raise ValueError("unknown mode: " + str(mode_name))
        chain = build_chain(item.get("chain", []))
        shapes, inclusive = parse_mask(item.get("mask"))
        layers.append({
            "name": str(item.get("name", "layer"))[:40],
            "mode": MODES[mode_name],
            "chain": chain,
            "shapes": shapes,
            "inclusive": inclusive,
        })
    return layers

def to_png(image):
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return Response(buf.getvalue(), mimetype="image/png")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/effects")
def effects_route():
    return jsonify({
        name: {"params": spec["params"]}
        for name, spec in EFFECTS.items()
    })


@app.route("/preview")
def preview_route():
    try:
        delay = int(request.args.get("delay", 300))
        feedback = float(request.args.get("feedback", 0.5))
    except ValueError:
        return "delay must be a whole number and feedback a decimal", 400

    mode_name = request.args.get("mode", "pure")
    if mode_name not in MODES:
        return "unknown mode", 400
    mode = MODES[mode_name]

    delay = clamp(delay, 0, 20000)
    feedback = clamp(feedback, 0.0, 0.95)

    chain = [Delay(delay, feedback)]
    image, ok, message = preview(img, chain, mode)
    if not ok:
        return message, 500
    return to_png(image)


@app.route("/render", methods=["POST"])
def render_route():
    data = request.get_json(silent=True)
    if not data:
        return "expected JSON", 400

    try:
        layers = parse_layers(data.get("layers", []))
    except (ValueError, TypeError, AttributeError) as e:
        return str(e), 400

    image, ok, message = preview_layers(img, layers)
    if not ok:
        return message, 500
    return to_png(image)

@app.route("/export", methods=["POST"])
def export_route():
    data = request.get_json(silent=True)
    if not data:
        return "expected JSON", 400

    try:
        layers = parse_layers(data.get("layers", []))
    except (ValueError, TypeError, AttributeError) as e:
        return str(e), 400

    image, ok, message = render_layers(img, layers)
    if not ok:
        return message, 500

    response = to_png(image)
    response.headers["Content-Disposition"] = "attachment; filename=corrupted_visions.png"
    return response


@app.route("/upload", methods=["POST"])
def upload_route():
    global img
    file = request.files.get("photo")
    if not file or not file.filename:
        return "no file chosen", 400
    try:
        img = load_upload(file)
    except ValueError as e:
        return str(e), 400
    return jsonify({"width": img.width, "height": img.height})


if __name__ == "__main__":
    app.run(debug=True)