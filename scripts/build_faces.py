import os
from PIL import Image, ImageDraw, ImageFont


FACE_DIR = os.path.join("assets", "faces")
SIZE = 512
CX = SIZE // 2
CY = SIZE // 2

EXPRESSIONS = [
    "neutral", "smile", "smug", "happy", "laugh", "shock", "wide_shock",
    "angry", "rage", "battle_focus", "sad", "scared", "deadpan",
    "suspicious", "wink", "hurt", "knocked_out", "evil_grin",
]

DRAMATIC_MOUTHS = {"shock", "wide_shock", "rage", "laugh"}

EYE_Y = CY - 24
BROW_Y = EYE_Y - 68
MOUTH_Y = CY + 55
EYE_R = 46
LEYE = (CX - 78, EYE_Y)
REYE = (CX + 78, EYE_Y)


def _font(size, bold=True):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/ariblk.ttf",
        "C:/Windows/Fonts/impact.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _draw_eye(d, cx, cy, r, wink=False, dead=False, narrowed=False):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=5)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(20, 20, 20, 255))
    d.ellipse([cx + 5, cy - 5, cx + 15, cy + 5], fill=(255, 255, 255, 255))
    d.arc([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], start=0, end=180, fill=(0, 0, 0, 255), width=4)
    if wink:
        d.line([cx - r, cy, cx + r, cy], fill=(0, 0, 0, 255), width=7)
    elif dead:
        d.line([cx - r, cy - 6, cx + r, cy + 6], fill=(0, 0, 0, 255), width=6)
        d.line([cx - r, cy + 6, cx + r, cy - 6], fill=(0, 0, 0, 255), width=6)
    elif narrowed:
        d.line([cx - r, cy - 5, cx + r, cy - 5], fill=(0, 0, 0, 255), width=8)
        d.line([cx - r, cy + 5, cx + r, cy + 5], fill=(0, 0, 0, 255), width=8)


def _draw_brow(d, cx, cy, shape, side):
    half = 52 // 2
    if shape == "angry":
        y1 = cy - 6 if side < 0 else cy + 6
        y2 = cy + 6 if side < 0 else cy - 6
        d.line([cx - half, y1, cx + half, y2], fill=(0, 0, 0, 255), width=9)
    elif shape == "rage":
        y1 = cy - 10 if side < 0 else cy + 10
        y2 = cy + 10 if side < 0 else cy - 10
        d.line([cx - half, y1, cx + half, y2], fill=(0, 0, 0, 255), width=12)
    elif shape == "battle_focus":
        y1 = cy - 3 if side < 0 else cy + 3
        y2 = cy + 3 if side < 0 else cy - 3
        d.line([cx - half, y1, cx + half, y2], fill=(0, 0, 0, 255), width=8)
    elif shape == "sad":
        d.arc([cx - half, cy - 10, cx + half, cy + 10], start=0, end=180, fill=(0, 0, 0, 255), width=8)
    elif shape == "scared":
        d.arc([cx - half, cy - 16, cx + half, cy + 16], start=0, end=180, fill=(0, 0, 0, 255), width=8)
    elif shape == "suspicious":
        d.line([cx - half, cy - 10, cx + half, cy - 10], fill=(0, 0, 0, 255), width=7)
        d.line([cx - half + 8, cy + 4, cx + half - 8, cy + 4], fill=(0, 0, 0, 255), width=7)
    elif shape == "smug":
        d.line([cx - half, cy - 12, cx + half, cy - 4], fill=(0, 0, 0, 255), width=7)
    elif shape == "evil_grin":
        y1 = cy - 10 if side < 0 else cy + 10
        y2 = cy + 10 if side < 0 else cy - 10
        d.line([cx - half, y1, cx + half, y2], fill=(0, 0, 0, 255), width=10)
    else:
        d.line([cx - half, cy - 4, cx + half, cy + 4], fill=(0, 0, 0, 255), width=7)


def _draw_mouth(d, expr, cx, cy):
    big = expr in DRAMATIC_MOUTHS
    if expr in ("neutral", "deadpan", "suspicious"):
        d.line([cx - 14, cy + 4, cx + 14, cy + 4], fill=(0, 0, 0, 255), width=6)
    elif expr == "battle_focus":
        d.line([cx - 18, cy + 6, cx + 18, cy + 6], fill=(0, 0, 0, 255), width=8)
        d.line([cx - 14, cy + 2, cx - 10, cy + 8], fill=(0, 0, 0, 255), width=5)
        d.line([cx + 10, cy + 2, cx + 14, cy + 8], fill=(0, 0, 0, 255), width=5)
    elif expr == "smile":
        d.arc([cx - 20, cy - 6, cx + 20, cy + 34], start=0, end=180, fill=(0, 0, 0, 255), width=7)
    elif expr == "smug":
        d.arc([cx - 16, cy + 4, cx + 16, cy + 32], start=0, end=180, fill=(0, 0, 0, 255), width=6)
    elif expr == "happy":
        d.arc([cx - 24, cy - 12, cx + 24, cy + 38], start=0, end=180, fill=(0, 0, 0, 255), width=8)
    elif expr == "laugh":
        d.arc([cx - 36, cy - 22, cx + 36, cy + 56], start=0, end=180, fill=(0, 0, 0, 255), width=10)
        d.line([cx - 30, cy + 44, cx + 30, cy + 44], fill=(0, 0, 0, 255), width=5)
    elif expr == "shock":
        d.ellipse([cx - 16, cy + 6, cx + 16, cy + 40], fill=(0, 0, 0, 255))
    elif expr == "wide_shock":
        d.ellipse([cx - 22, cy - 2, cx + 22, cy + 50], fill=(0, 0, 0, 255))
    elif expr == "angry":
        d.line([cx - 18, cy + 8, cx + 18, cy + 8], fill=(0, 0, 0, 255), width=8)
    elif expr == "rage":
        d.rectangle([cx - 26, cy + 2, cx + 26, cy + 46], fill=(0, 0, 0, 255))
    elif expr == "sad":
        d.arc([cx - 20, cy + 22, cx + 20, cy + 56], start=180, end=360, fill=(0, 0, 0, 255), width=7)
    elif expr == "scared":
        d.arc([cx - 16, cy + 4, cx + 16, cy + 32], start=180, end=360, fill=(0, 0, 0, 255), width=6)
    elif expr == "hurt":
        d.line([cx - 14, cy + 8, cx + 14, cy + 8], fill=(0, 0, 0, 255), width=6)
        d.line([cx - 10, cy + 4, cx - 4, cy + 10], fill=(0, 0, 0, 255), width=4)
        d.line([cx + 4, cy + 4, cx + 10, cy + 10], fill=(0, 0, 0, 255), width=4)
    elif expr == "knocked_out":
        d.line([cx - 16, cy + 12, cx + 16, cy + 12], fill=(0, 0, 0, 255), width=8)
    elif expr == "wink":
        d.arc([cx - 22, cy - 8, cx + 22, cy + 36], start=0, end=180, fill=(0, 0, 0, 255), width=8)
    elif expr == "evil_grin":
        d.arc([cx - 34, cy - 12, cx + 34, cy + 52], start=0, end=180, fill=(0, 0, 0, 255), width=10)
        d.line([cx - 30, cy + 46, cx + 30, cy + 46], fill=(0, 0, 0, 255), width=5)
        d.rectangle([cx - 6, cy + 34, cx + 6, cy + 46], fill=(0, 0, 0, 255))


def build_face(expr):
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    wink = expr == "wink"
    dead = expr == "knocked_out"
    narrowed = expr == "battle_focus"

    _draw_eye(d, *LEYE, EYE_R, wink=wink, dead=dead, narrowed=narrowed)
    _draw_eye(d, *REYE, EYE_R, wink=False, dead=dead, narrowed=narrowed)

    left_shape = "neutral"
    right_shape = "neutral"
    if expr == "angry":
        left_shape = right_shape = "angry"
    elif expr == "rage":
        left_shape = right_shape = "rage"
    elif expr == "battle_focus":
        left_shape = right_shape = "battle_focus"
    elif expr == "sad":
        left_shape = right_shape = "sad"
    elif expr == "scared":
        left_shape = right_shape = "scared"
    elif expr == "suspicious":
        left_shape = "smug"
        right_shape = "suspicious"
    elif expr == "smug":
        left_shape = "smug"
        right_shape = "neutral"
    elif expr == "evil_grin":
        left_shape = right_shape = "evil_grin"

    _draw_brow(d, *LEYE, left_shape, -1)
    _draw_brow(d, *REYE, right_shape, 1)

    _draw_mouth(d, expr, CX, MOUTH_Y)

    return img


def main():
    os.makedirs(FACE_DIR, exist_ok=True)
    for expr in EXPRESSIONS:
        img = build_face(expr)
        img.save(os.path.join(FACE_DIR, expr + ".png"))

    cols, rows = 6, 3
    cell = SIZE + 40
    sheet_w = cols * cell
    sheet_h = rows * cell + 60
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 30, 40, 255))
    sd = ImageDraw.Draw(sheet)
    label_font = _font(26)

    for i, expr in enumerate(EXPRESSIONS):
        r = i // cols
        c = i % cols
        ox = c * cell + 20
        oy = r * cell + 20
        face = Image.open(os.path.join(FACE_DIR, expr + ".png"))
        sheet.paste(face, (ox, oy), face)
        sd.text((ox + SIZE // 2 - 24, oy + SIZE + 6), expr, font=label_font, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))

    sheet.save(os.path.join(FACE_DIR, "face_sheet.png"))
    print("Built", len(EXPRESSIONS), "faces + contact sheet in", FACE_DIR)


if __name__ == "__main__":
    main()
