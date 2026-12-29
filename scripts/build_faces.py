import os
import math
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


def _draw_eye(d, cx, cy, r, wink=False, dead=False, scared=False, suspicious=False):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=6)
    d.ellipse([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], fill=(20, 20, 20, 255))
    d.ellipse([cx + 4, cy - 4, cx + 14, cy + 6], fill=(255, 255, 255, 255))
    d.arc([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], start=0, end=180, fill=(0, 0, 0, 255), width=5)
    if wink:
        d.line([cx - r, cy, cx + r, cy], fill=(0, 0, 0, 255), width=7)
    if dead:
        d.line([cx - r, cy - 6, cx + r, cy + 6], fill=(0, 0, 0, 255), width=6)
        d.line([cx - r, cy + 6, cx + r, cy - 6], fill=(0, 0, 0, 255), width=6)
    if scared:
        d.ellipse([cx + 6, cy + 2, cx + 14, cy + 10], fill=(0, 0, 0, 255))
    if suspicious:
        d.arc([cx - r - 4, cy - 4, cx + r + 4, cy + r + 4], start=180, end=360, fill=(0, 0, 0, 255), width=5)


def _draw_brow(d, cx, cy, angle_deg, angry=False, sad=False, scared=False, suspicious=False):
    r = 42
    start = math.radians(180 + angle_deg)
    end = math.radians(360 + angle_deg)
    if angry:
        d.arc([cx - r, cy - 20, cx + r, cy + 20], start=math.degrees(start), end=math.degrees(end), fill=(0, 0, 0, 255), width=10)
    elif sad:
        d.arc([cx - r, cy - 10, cx + r, cy + 10], start=math.degrees(start), end=math.degrees(end), fill=(0, 0, 0, 255), width=8)
    elif scared:
        d.arc([cx - r, cy - 15, cx + r, cy + 15], start=math.degrees(start), end=math.degrees(end), fill=(0, 0, 0, 255), width=7)
    elif suspicious:
        d.line([cx - r, cy - 5, cx + r, cy - 5], fill=(0, 0, 0, 255), width=7)
        d.line([cx - r + 4, cy + 3, cx + r - 4, cy + 3], fill=(0, 0, 0, 255), width=7)
    else:
        d.arc([cx - r, cy - 15, cx + r, cy + 15], start=math.degrees(start), end=math.degrees(end), fill=(0, 0, 0, 255), width=7)


def _draw_mouth(d, expr, cx, cy):
    big = expr in DRAMATIC_MOUTHS
    if expr in ("neutral", "deadpan", "suspicious", "battle_focus"):
        d.line([cx - 14, cy + 6, cx + 14, cy + 6], fill=(0, 0, 0, 255), width=6 if not big else 9)
    elif expr == "smile":
        d.arc([cx - 20, cy - 5, cx + 20, cy + 35], start=0, end=180, fill=(0, 0, 0, 255), width=7)
    elif expr == "smug":
        d.arc([cx - 16, cy + 2, cx + 16, cy + 30], start=0, end=180, fill=(0, 0, 0, 255), width=6)
    elif expr == "happy":
        d.arc([cx - 22, cy - 10, cx + 22, cy + 40], start=0, end=180, fill=(0, 0, 0, 255), width=8)
    elif expr == "laugh":
        d.arc([cx - 34, cy - 20, cx + 34, cy + 55], start=0, end=180, fill=(0, 0, 0, 255), width=10)
        d.line([cx - 28, cy + 40, cx + 28, cy + 40], fill=(0, 0, 0, 255), width=5)
    elif expr == "shock":
        d.ellipse([cx - 16, cy + 5, cx + 16, cy + 41], fill=(0, 0, 0, 255))
    elif expr == "wide_shock":
        d.ellipse([cx - 22, cy - 2, cx + 22, cy + 52], fill=(0, 0, 0, 255))
    elif expr == "angry":
        d.line([cx - 16, cy + 10, cx + 16, cy + 10], fill=(0, 0, 0, 255), width=8)
    elif expr == "rage":
        d.rectangle([cx - 24, cy + 2, cx + 24, cy + 46], fill=(0, 0, 0, 255))
    elif expr == "sad":
        d.arc([cx - 20, cy + 20, cx + 20, cy + 55], start=180, end=360, fill=(0, 0, 0, 255), width=7)
    elif expr == "scared":
        d.arc([cx - 16, cy + 2, cx + 16, cy + 32], start=180, end=360, fill=(0, 0, 0, 255), width=6)
    elif expr == "hurt":
        d.line([cx - 14, cy + 8, cx + 14, cy + 8], fill=(0, 0, 0, 255), width=6)
        d.line([cx - 10, cy + 4, cx - 4, cy + 10], fill=(0, 0, 0, 255), width=4)
        d.line([cx + 4, cy + 4, cx + 10, cy + 10], fill=(0, 0, 0, 255), width=4)
    elif expr == "knocked_out":
        d.line([cx - 16, cy + 12, cx + 16, cy + 12], fill=(0, 0, 0, 255), width=8)
    elif expr == "evil_grin":
        d.arc([cx - 30, cy - 10, cx + 30, cy + 50], start=0, end=180, fill=(0, 0, 0, 255), width=10)
        d.line([cx - 26, cy + 44, cx + 26, cy + 44], fill=(0, 0, 0, 255), width=5)


def build_face(expr):
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    head_r = 190
    d.ellipse([CX - head_r, CY - head_r + 20, CX + head_r, CY + head_r - 20],
              fill=(247, 200, 160, 255), outline=(0, 0, 0, 255), width=8)

    eye_r = 46
    leye = (CX - 78, CY - 24)
    reye = (CX + 78, CY - 24)

    wink = expr == "wink"
    dead = expr == "knocked_out"
    scared = expr == "scared"
    suspicious = expr == "suspicious"

    _draw_eye(d, *leye, eye_r, wink=wink, dead=dead, scared=scared, suspicious=suspicious)
    _draw_eye(d, *reye, eye_r, wink=False, dead=dead, scared=scared, suspicious=suspicious)

    brow_angry = expr in ("angry", "rage")
    brow_sad = expr == "sad"
    brow_scared = expr == "scared"
    brow_suspicious = expr == "suspicious"

    _draw_brow(d, *leye, -25, angry=brow_angry, sad=brow_sad, scared=brow_scared, suspicious=brow_suspicious)
    _draw_brow(d, *reye, 25, angry=brow_angry, sad=brow_sad, scared=brow_scared, suspicious=brow_suspicious)

    _draw_mouth(d, expr, CX, CY + 55)

    if expr == "evil_grin":
        d.line([CX - 100, CY - 40, CX + 100, CY - 40], fill=(0, 0, 0, 255), width=6)
        d.line([CX - 95, CY - 36, CX + 95, CY - 36], fill=(0, 0, 0, 255), width=6)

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
