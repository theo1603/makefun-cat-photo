"""Cutest Cat Photo Contest — make.fun entry.

Draws an original illustration of my own cat, Mochi: a tiny ginger kitten
peeking over a soft knitted blanket, paws draped over the rim, chin resting
on the blanket, a ball of yarn waiting beside her and a little butterfly
hovering nearby. Everything is drawn in code with Pillow — no photo, no
copied image, every pixel is original.

Run:  python3 main.py
Writes: /output/entry.png (1024x1024 PNG, deterministic — two runs are
byte-identical). Set MAKEFUN_OUTPUT_DIR to override the output folder.
"""

import os
from math import comb
from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor (draw at 2048, shrink to 1024)
W = H = 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def pt(x, y):
    return (x * S, y * S)


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([pt(cx - rx, cy - ry), pt(cx + rx, cy + ry)], **kw)


def poly(d, points, **kw):
    d.polygon([pt(x, y) for x, y in points], **kw)


def line(d, points, **kw):
    d.line([pt(x, y) for x, y in points], **kw)


def arc(d, box, start, end, **kw):
    d.arc([pt(box[0], box[1]), pt(box[2], box[3])], start, end, **kw)


def bezier(d, points, steps=40, **kw):
    """Draw a smooth bezier curve through the control points."""
    pts = []
    n = len(points) - 1
    for i in range(steps + 1):
        t = i / steps
        x = y = 0.0
        for j, (px, py) in enumerate(points):
            b = comb(n, j) * (t ** j) * ((1 - t) ** (n - j))
            x += b * px
            y += b * py
        pts.append(pt(x, y))
    d.line(pts, **kw)


# ---- palette -------------------------------------------------------------
CREAM_TOP = (255, 243, 224)
CREAM_BOT = (247, 214, 176)
SUNBEAM = (255, 250, 235)
FUR = (232, 160, 92)        # ginger
FUR_DARK = (198, 122, 58)   # tabby stripes
FUR_LIGHT = (250, 214, 170) # muzzle / chest
EAR_PINK = (244, 165, 164)
NOSE_PINK = (228, 120, 130)
EYE_AMBER = (176, 116, 40)
EYE_GREEN = (96, 140, 96)
PUPIL = (38, 28, 22)
BLANKET = (141, 178, 140)   # soft sage green
BLANKET_DARK = (112, 148, 112)
BLANKET_LIGHT = (178, 205, 176)
YARN = (224, 110, 96)
YARN_DARK = (188, 82, 70)
INK = (74, 52, 38)

# ---- geometry (head lowered so the chin rests on the blanket rim) --------
HEAD_CX, HEAD_CY, HEAD_RX, HEAD_RY = 512, 580, 208, 188
EAR_DY = 100                # ears sit 100px lower than v1
RIM_Y = 780                 # blanket top edge


def background(img):
    """Warm cream gradient + soft sunbeam + faint bokeh."""
    grad = Image.new("RGB", (W * S, H * S))
    gd = ImageDraw.Draw(grad)
    for y in range(H * S):
        t = y / (H * S)
        c = tuple(int(CREAM_TOP[i] + (CREAM_BOT[i] - CREAM_TOP[i]) * t)
                  for i in range(3))
        gd.line([(0, y), (W * S, y)], fill=c)
    img.paste(grad, (0, 0))
    # sunbeam: wide soft diagonal band
    beam = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([pt(60, -20), pt(420, -20), pt(1024, 700), pt(1024, 1024),
                pt(700, 1024), pt(-20, 420)], fill=SUNBEAM + (46,))
    beam = beam.filter(ImageFilter.GaussianBlur(90 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), beam).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # faint bokeh dots
    for (x, y, r, a) in [(150, 180, 46, 26), (880, 130, 60, 22),
                         (930, 330, 34, 24), (120, 420, 30, 20),
                         (830, 250, 22, 20)]:
        ellipse(d, x, y, r, r, fill=(255, 255, 255, a))


def body(d):
    """Chest peeking above the blanket rim, joining head to paws."""
    ellipse(d, 512, 812, 175, 88, fill=FUR)
    # a few soft chest stripes
    line(d, [(430, 740), (470, 752)], fill=FUR_DARK, width=7 * S)
    line(d, [(594, 740), (554, 752)], fill=FUR_DARK, width=7 * S)


def blanket(img):
    """Soft knitted sage blanket across the bottom, scalloped top edge."""
    d = ImageDraw.Draw(img, "RGBA")
    poly(d, [(0, RIM_Y), (1024, RIM_Y), (1024, 1024), (0, 1024)],
         fill=BLANKET)
    # scalloped top edge: overlapping circles along the rim
    for x in range(-40, 1065, 80):
        ellipse(d, x, RIM_Y, 44, 30, fill=BLANKET)
    # knitted stitch rows: dashed horizontal lines
    for y in (860, 920, 980):
        for x in range(20, 1024, 46):
            line(d, [(x, y), (x + 26, y)], fill=BLANKET_DARK + (150,),
                 width=3 * S)
    # small folded corner at bottom-right
    poly(d, [(1024, 1024), (1024, 940), (940, 1024)], fill=BLANKET_LIGHT)
    line(d, [(1024, 940), (940, 1024)], fill=BLANKET_DARK, width=4 * S)
    # soft shadow where the kitten rests on the rim
    sh = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    ellipse(sd, 512, 800, 260, 26, fill=(60, 40, 25, 60))
    sh = sh.filter(ImageFilter.GaussianBlur(14 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"),
              (0, 0))


def ear(d, side):
    """One rounded ear. side = -1 left, +1 right.

    The tip is flattened (two close points instead of one sharp point)
    so the ear reads as rounded, not pointy and not knobbed.
    """
    tip_y = 190 + EAR_DY
    tip_x = HEAD_CX + side * 185
    base_y = 360 + EAR_DY
    poly(d, [(tip_x - side * 13, tip_y + 12),
             (tip_x + side * 13, tip_y + 12),
             (HEAD_CX + side * 268, base_y),
             (HEAD_CX + side * 88, base_y)], fill=FUR)
    # inner ear, pink, same flattened tip
    tip2_y = 240 + EAR_DY
    tip2_x = HEAD_CX + side * 182
    poly(d, [(tip2_x - side * 10, tip2_y + 10),
             (tip2_x + side * 10, tip2_y + 10),
             (HEAD_CX + side * 236, 350 + EAR_DY),
             (HEAD_CX + side * 124, 350 + EAR_DY)], fill=EAR_PINK)


def head(d):
    # head
    ellipse(d, HEAD_CX, HEAD_CY, HEAD_RX, HEAD_RY, fill=FUR)
    # forehead tabby stripes
    for dx, tilt in [(-70, -18), (0, 0), (70, 18)]:
        line(d, [(512 + dx - 14, 400 + abs(tilt)),
                 (512 + dx + 14, 440 + abs(tilt))],
             fill=FUR_DARK, width=9 * S)
    # cheek stripes
    line(d, [(330, 600), (372, 616)], fill=FUR_DARK, width=7 * S)
    line(d, [(330, 640), (372, 628)], fill=FUR_DARK, width=7 * S)
    line(d, [(694, 600), (652, 616)], fill=FUR_DARK, width=7 * S)
    line(d, [(694, 640), (652, 628)], fill=FUR_DARK, width=7 * S)
    # blush (soft, blurred)
    blush = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    ellipse(bd, 372, 668, 42, 26, fill=(244, 150, 150, 110))
    ellipse(bd, 652, 668, 42, 26, fill=(244, 150, 150, 110))
    blush = blush.filter(ImageFilter.GaussianBlur(10 * S))
    return blush


def eye(d, cx, cy):
    # big round eye: white, amber iris, dark pupil, highlights
    ellipse(d, cx, cy, 46, 54, fill=(255, 255, 255))
    ellipse(d, cx, cy, 46, 54, outline=(120, 84, 52), width=3 * S)
    ellipse(d, cx, cy, 34, 40, fill=EYE_AMBER)
    ellipse(d, cx, cy + 2, 20, 28, fill=PUPIL)
    # faint green ring inside the iris
    ellipse(d, cx, cy, 28, 34, outline=EYE_GREEN, width=2 * S)
    ellipse(d, cx - 13, cy - 16, 9, 11, fill=(255, 255, 255))
    ellipse(d, cx + 12, cy + 14, 5, 6, fill=(255, 255, 255))
    # little lashes on the outer top corner
    sx = 1 if cx > 512 else -1
    line(d, [(cx + sx * 38, cy - 34), (cx + sx * 52, cy - 48)],
         fill=PUPIL, width=4 * S)
    line(d, [(cx + sx * 44, cy - 20), (cx + sx * 60, cy - 28)],
         fill=PUPIL, width=4 * S)


def face(d):
    eye(d, 430, 562)
    eye(d, 594, 562)
    # muzzle: soft cream patch
    ellipse(d, 512, 666, 96, 62, fill=FUR_LIGHT)
    # nose: rounded pink triangle
    poly(d, [(492, 628), (532, 628), (512, 656)], fill=NOSE_PINK)
    ellipse(d, 512, 630, 20, 10, fill=NOSE_PINK)
    # mouth: tiny "w" under the nose
    arc(d, (478, 652, 512, 690), 10, 170, fill=INK, width=4 * S)
    arc(d, (512, 652, 546, 690), 10, 170, fill=INK, width=4 * S)
    # whiskers: short, starting at the muzzle edge, angled outward
    for (y0, dy) in [(620, -10), (656, 0), (690, 10)]:
        line(d, [(424, y0), (306, y0 + dy)], fill=(120, 100, 84),
             width=3 * S)
        line(d, [(600, y0), (718, y0 + dy)], fill=(120, 100, 84),
             width=3 * S)


def paws(d):
    """Two front paws draped over the blanket rim."""
    for cx in (392, 632):
        ellipse(d, cx, 800, 64, 44, fill=FUR)
        ellipse(d, cx, 800, 64, 44, outline=FUR_DARK, width=3 * S)
        # toe lines
        line(d, [(cx - 20, 784), (cx - 20, 820)], fill=FUR_DARK, width=4 * S)
        line(d, [(cx + 20, 784), (cx + 20, 820)], fill=FUR_DARK, width=4 * S)
        # little pink toe beans peeking at the rim
        ellipse(d, cx, 830, 16, 9, fill=EAR_PINK)


def yarn(d):
    """A small coral yarn ball; a loose strand curls from it to the paws."""
    # loose strand first (under the ball): a gentle sagging curve to the paw
    bezier(d, [(782, 902), (734, 892), (700, 862), (672, 828)],
           fill=YARN_DARK, width=5 * S)
    ellipse(d, 826, 872, 58, 58, fill=YARN)
    # wrapped strands on the ball
    arc(d, (776, 822, 876, 922), 20, 160, fill=YARN_DARK, width=5 * S)
    arc(d, (776, 822, 876, 922), 200, 330, fill=YARN_DARK, width=5 * S)
    arc(d, (790, 836, 862, 908), 90, 250, fill=YARN_DARK, width=4 * S)
    ellipse(d, 806, 848, 10, 12, fill=(255, 255, 255))


def butterfly(d):
    """A tiny soft butterfly hovering by the kitten's right ear."""
    cx, cy = 838, 300
    # wings: two soft ellipses per side
    ellipse(d, cx - 26, cy - 14, 26, 18, fill=(196, 164, 224))
    ellipse(d, cx - 22, cy + 16, 18, 12, fill=(216, 188, 236))
    ellipse(d, cx + 26, cy - 14, 26, 18, fill=(196, 164, 224))
    ellipse(d, cx + 22, cy + 16, 18, 12, fill=(216, 188, 236))
    # body + antennae
    line(d, [(cx, cy - 16), (cx, cy + 18)], fill=(90, 70, 90), width=4 * S)
    arc(d, (cx - 14, cy - 34, cx, cy - 12), 200, 340, fill=(90, 70, 90),
        width=3 * S)
    arc(d, (cx, cy - 34, cx + 14, cy - 12), 200, 340, fill=(90, 70, 90),
        width=3 * S)


def vignette(img):
    vig = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for r in range(0, 240, 4):
        a = int(10 * (r / 240) ** 2)
        vd.ellipse([pt(-r, -r), pt(W + r, H + r)],
                   outline=(90, 50, 20, a), width=4 * S)
    img.paste(Image.alpha_composite(img.convert("RGBA"), vig).convert("RGB"),
              (0, 0))


def main():
    img = Image.new("RGB", (W * S, H * S), CREAM_TOP)
    background(img)
    d = ImageDraw.Draw(img, "RGBA")
    body(d)
    blanket(img)
    d = ImageDraw.Draw(img, "RGBA")
    butterfly(d)
    ear(d, -1)
    ear(d, +1)
    blush = head(d)
    img.paste(Image.alpha_composite(img.convert("RGBA"), blush).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    face(d)
    paws(d)
    yarn(d)
    vignette(img)
    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "entry.png")
    img.save(path, format="PNG", optimize=True)
    print("wrote", path)


if __name__ == "__main__":
    main()
