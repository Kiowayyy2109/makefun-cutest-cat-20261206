#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry (u-mfnakmal-cutest-cat-photo-contest-a8f65d39).

An ORIGINAL cat illustration drawn entirely in code: a ginger kitten sitting
in a sunny meadow, watching a butterfly. No photo, no copied artwork — every
pixel is produced by the shape-drawing helpers below.

Pure standard library only (struct + zlib hand-roll the PNG), so the program
runs in the grader sandbox with no third-party packages.

Writes one image to /output/entry.png.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
SKY_TOP = (255, 214, 165)      # warm peach morning sky
SKY_BOT = (255, 244, 214)
SUN = (255, 196, 66)
SUN_GLOW = (255, 222, 130)
CLOUD = (255, 255, 255)
GRASS = (126, 199, 110)
GRASS_DARK = (96, 175, 84)
FLOWER_PINK = (255, 150, 188)
FLOWER_YELLOW = (255, 213, 74)
FLOWER_WHITE = (255, 255, 255)
FUR = (245, 166, 84)           # ginger orange
FUR_LIGHT = (252, 199, 132)
FUR_DARK = (214, 120, 44)
CREAM = (255, 236, 205)        # chest / muzzle
PINK = (255, 158, 180)         # inner ear / nose / pads
PINK_DARK = (238, 110, 138)
EYE = (64, 112, 74)            # big green eyes
EYE_DARK = (28, 52, 34)
WHITE = (255, 255, 255)
BLACK = (46, 32, 24)
WHISKER = (120, 96, 74)
BUTTERFLY_A = (146, 120, 238)
BUTTERFLY_B = (255, 150, 188)
HEART = (255, 110, 140)

# ------------------------------------------------------------------ canvas --
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def blend(x, y, c, a):
    """Alpha-blend colour c over the pixel at (x, y); a in 0..1."""
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = int(px[i] * (1 - a) + c[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + c[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + c[2] * a)


def circle(cx, cy, r, c, a=1.0):
    r2 = r * r
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        dx = int(math.sqrt(max(0, r2 - dy * dy)))
        for x in range(int(cx - dx), int(cx + dx) + 1):
            if a >= 1.0:
                set_px(x, y, c)
            else:
                blend(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = int(rx * math.sqrt(max(0, 1 - dy * dy)))
        for x in range(int(cx - dx), int(cx + dx) + 1):
            if a >= 1.0:
                set_px(x, y, c)
            else:
                blend(x, y, c, a)


def poly(points, c, a=1.0):
    """Scanline fill of a simple polygon."""
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                if a >= 1.0:
                    set_px(x, y, c)
                else:
                    blend(x, y, c, a)


def thick_line(x1, y1, x2, y2, w, c, a=1.0):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) * 2 + 1
    for i in range(steps + 1):
        t = i / steps
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t
        circle(x, y, w / 2, c, a)


def vgrad(top, bot):
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        for x in range(W):
            set_px(x, y, c)


# -------------------------------------------------------------- background --
vgrad(SKY_TOP, SKY_BOT)

# sun with soft glow
for r, a in ((150, 0.18), (120, 0.25), (95, 0.45)):
    circle(830, 150, r, SUN_GLOW, a)
circle(830, 150, 62, SUN)
circle(818, 138, 12, (255, 232, 160))

# fluffy clouds
for cx, cy, s in ((180, 130, 1.0), (430, 90, 0.75), (640, 200, 0.6)):
    for dx, dy, r in ((-52, 8, 34), (0, -6, 44), (52, 8, 34), (-24, 16, 36), (26, 16, 36)):
        circle(cx + dx * s, cy + dy * s, r * s, CLOUD)

# rolling grass
ellipse(512, 1180, 900, 330, GRASS)
ellipse(120, 1120, 420, 200, GRASS_DARK)
ellipse(920, 1140, 430, 210, GRASS_DARK)

# grass blades
for gx in range(20, W, 34):
    hgt = 26 + (gx * 7) % 22
    thick_line(gx, 1010, gx + 8, 1010 - hgt, 4, GRASS_DARK, 0.8)
    thick_line(gx + 16, 1024, gx + 10, 1024 - hgt * 0.7, 4, GRASS, 0.8)


def flower(cx, cy, petal, centre):
    for k in range(6):
        ang = k * math.pi / 3
        ellipse(cx + math.cos(ang) * 13, cy + math.sin(ang) * 13, 12, 12, petal)
    circle(cx, cy, 9, centre)
    thick_line(cx, cy + 10, cx, cy + 52, 5, GRASS_DARK)


for fx, fy, p in ((120, 900, FLOWER_PINK), (905, 880, FLOWER_WHITE),
                  (180, 960, FLOWER_YELLOW), (850, 955, FLOWER_PINK),
                  (70, 830, FLOWER_WHITE), (950, 830, FLOWER_YELLOW)):
    flower(fx, fy, p, FLOWER_YELLOW if p != FLOWER_YELLOW else PINK_DARK)

# ------------------------------------------------------------------ kitten --
# tail curled around the body, drawn first so the body overlaps its base
for t in range(0, 101):
    ang = math.pi * (0.15 + 0.85 * t / 100)
    tx = 512 + math.cos(ang) * 250 - 60 * (t / 100)
    ty = 880 - math.sin(ang) * 150 + 60 * (t / 100)
    circle(tx, ty, 26 - 8 * (t / 100), FUR)
for t in range(0, 101, 12):
    ang = math.pi * (0.15 + 0.85 * t / 100)
    tx = 512 + math.cos(ang) * 250 - 60 * (t / 100)
    ty = 880 - math.sin(ang) * 150 + 60 * (t / 100)
    circle(tx, ty, 24, FUR_DARK, 0.55)
circle(512 + math.cos(math.pi) * 250 - 60, 880 - math.sin(math.pi) * 150 + 60,
       26, FUR_LIGHT)  # tail tip

# body: plump sitting loaf
ellipse(512, 800, 205, 190, FUR)
ellipse(512, 830, 165, 150, FUR_LIGHT)          # belly patch
ellipse(512, 860, 120, 105, CREAM)             # cream chest

# back stripes
for sx in (-120, -60, 0, 60, 120):
    ellipse(512 + sx, 690, 16, 60, FUR_DARK, 0.5)

# hind paws peeking out at the base
ellipse(380, 950, 62, 34, FUR)
ellipse(644, 950, 62, 34, FUR)
ellipse(380, 958, 40, 16, CREAM)
ellipse(644, 958, 40, 16, CREAM)
for px_ in (368, 392):
    circle(px_, 962, 6, PINK, 0.9)
for px_ in (632, 656):
    circle(px_, 962, 6, PINK, 0.9)

# front legs + paws
ellipse(448, 880, 42, 88, FUR)
ellipse(576, 880, 42, 88, FUR)
ellipse(448, 952, 46, 26, FUR_LIGHT)
ellipse(576, 952, 46, 26, FUR_LIGHT)
for dx in (-14, 0, 14):
    thick_line(448 + dx, 948, 448 + dx, 968, 3, FUR_DARK, 0.6)
    thick_line(576 + dx, 948, 576 + dx, 968, 3, FUR_DARK, 0.6)

# ears (behind head)
poly([(392, 480), (352, 330), (470, 400)], FUR)
poly([(632, 480), (672, 330), (554, 400)], FUR)
poly([(398, 452), (372, 356), (448, 402)], PINK)
poly([(626, 452), (652, 356), (576, 402)], PINK)
# ear tufts: little wisps of fur on the ear tips
for tx, ty, sgn in ((352, 330, 1), (672, 330, -1)):
    thick_line(tx, ty, tx + sgn * 26, ty - 22, 5, FUR, 0.9)
    thick_line(tx, ty, tx + sgn * 8, ty - 30, 5, FUR_LIGHT, 0.9)
# cheek tabby stripes
for cy_ in (640, 668):
    thick_line(392, cy_, 430, cy_ + 6, 7, FUR_DARK, 0.45)
    thick_line(632, cy_, 594, cy_ + 6, 7, FUR_DARK, 0.45)

# head
circle(512, 520, 175, FUR)
ellipse(512, 585, 118, 92, CREAM)              # muzzle / cheeks
# forehead stripes
for sx in (-70, -24, 24, 70):
    ellipse(512 + sx, 380, 13, 42, FUR_DARK, 0.55)

# eyes: big, round, green, sparkling
for ex in (442, 582):
    circle(ex, 505, 46, WHITE)
    circle(ex, 508, 36, EYE)
    circle(ex, 508, 20, EYE_DARK)
    circle(ex - 12, 494, 12, WHITE)            # sparkle
    circle(ex + 13, 520, 5, WHITE, 0.9)
    # upper lash line
    thick_line(ex - 34, 472, ex + 34, 472, 6, FUR_DARK, 0.85)

# blush
ellipse(392, 585, 26, 16, PINK, 0.55)
ellipse(632, 585, 26, 16, PINK, 0.55)

# nose + mouth: soft little "w" mouth
poly([(498, 566), (526, 566), (512, 584)], PINK_DARK)
thick_line(512, 584, 512, 596, 4, BLACK, 0.8)
for t in range(0, 21):
    a = math.pi * t / 20
    set_px(int(512 - 24 + 12 * math.cos(a)), int(596 + 8 * math.sin(a)), BLACK)
    set_px(int(512 + 12 * math.cos(a)), int(596 + 8 * math.sin(a)), BLACK)
for t in range(0, 21):
    a = math.pi * t / 20
    circle(512 - 24 + 12 * math.cos(a), 596 + 8 * math.sin(a), 2.5, BLACK, 0.9)
    circle(512 + 12 * math.cos(a), 596 + 8 * math.sin(a), 2.5, BLACK, 0.9)

# whiskers
for wy, wx2, sgn in ((560, 320, -1), (578, 322, -1), (596, 326, -1),
                     (560, 704, 1), (578, 702, 1), (596, 698, 1)):
    thick_line(512 + sgn * 108, wy, wx2, wy + (14 if wy == 596 else -6), 3,
               WHISKER, 0.75)

# ---------------------------------------------------------------- butterfly --
# a little butterfly the kitten is watching, upper right of its head
bx, by = 700, 330
for sgn in (-1, 1):
    ellipse(bx + sgn * 26, by - 14, 26, 34, BUTTERFLY_A if sgn < 0 else BUTTERFLY_B)
    ellipse(bx + sgn * 22, by + 22, 18, 24, BUTTERFLY_B if sgn < 0 else BUTTERFLY_A)
    circle(bx + sgn * 26, by - 14, 8, WHITE, 0.7)
thick_line(bx, by - 26, bx, by + 34, 6, BLACK)
thick_line(bx - 4, by - 26, bx - 16, by - 48, 3, BLACK, 0.9)
thick_line(bx + 4, by - 26, bx + 16, by - 48, 3, BLACK, 0.9)

# tiny floating hearts
for hx, hy, s in ((300, 300, 1.0), (760, 470, 0.8), (250, 470, 0.7)):
    circle(hx - 8 * s, hy - 4 * s, 10 * s, HEART, 0.85)
    circle(hx + 8 * s, hy - 4 * s, 10 * s, HEART, 0.85)
    poly([(hx - 16 * s, hy), (hx + 16 * s, hy), (hx, hy + 18 * s)], HEART, 0.85)

# a small daisy tucked between the front paws, as if the kitten found it
thick_line(512, 930, 512, 985, 5, GRASS_DARK)
for k in range(6):
    ang = k * math.pi / 3
    ellipse(512 + math.cos(ang) * 15, 922 + math.sin(ang) * 15, 13, 13, FLOWER_WHITE)
circle(512, 922, 10, FLOWER_YELLOW)

# ------------------------------------------------------------- PNG writing --
def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    size = write_png(out)
    print(f"wrote {out} ({W}x{H}, {size} bytes)")
