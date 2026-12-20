#!/usr/bin/env python3
"""The world's worst guard dog, caught mid-heist.

A big, dopey guard dog — cap, collar, gold star and all — proudly
boosts a tiny raccoon up to the kitchen counter so it can raid the
cookie jar, beaming like this is exactly what guarding means. The
raccoon, cheeks already stuffed, reaches for more.

Everything is drawn procedurally with the standard library only:
flat cartoon shapes rasterised at 2x and box-downscaled for smooth
edges, then written as a deterministic 1024x1024 PNG. No words,
letters or labels anywhere in the picture.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2  # supersampling factor
W = SIZE * SS

# Palette -----------------------------------------------------------------
INK = (59, 42, 32)          # warm dark outline
WALL_TOP = (250, 233, 199)
WALL_BOT = (243, 214, 168)
TILE = (168, 216, 208)
TILE_LINE = (140, 196, 188)
FLOOR = (196, 141, 90)
FLOOR_LINE = (172, 118, 70)
COUNTER_TOP = (146, 96, 58)
CABINET = (64, 138, 140)
CABINET_DARK = (50, 112, 116)
NIGHT = (39, 75, 109)
MOON = (250, 240, 200)
DOG = (232, 168, 84)        # golden coat
DOG_DARK = (198, 128, 58)   # ears / shading
CREAM = (252, 238, 214)     # belly, snout, paws
NAVY = (43, 62, 110)        # guard cap
NAVY_DARK = (32, 47, 86)
RED = (205, 64, 58)         # collar
GOLD = (245, 192, 64)       # star badge
PINK = (242, 140, 150)      # tongue / blush / hearts
RACCOON = (128, 134, 146)
RACCOON_DARK = (74, 79, 92)
RACCOON_LIGHT = (222, 226, 232)
COOKIE = (196, 132, 70)
COOKIE_DARK = (120, 74, 38)
GLASS = (205, 232, 239)
WHITE = (255, 253, 248)


class Canvas:
    """Tiny scanline rasteriser over an RGB bytearray (supersampled)."""

    def __init__(self):
        self.buf = bytearray(W * W * 3)

    def _row_span(self, y, x0, x1, color):
        if y < 0 or y >= W:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        start = (y * W + x0) * 3
        self.buf[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def gradient(self, top, bottom):
        for y in range(W):
            t = y / (W - 1)
            color = tuple(round(top[i] + (bottom[i] - top[i]) * t)
                          for i in range(3))
            self._row_span(y, 0, W - 1, color)

    def poly(self, pts, color):
        """Filled polygon, points in final-image coordinates."""
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        y_lo = max(0, int(math.floor(min(ys))))
        y_hi = min(W - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_lo, y_hi + 1):
            yc = y + 0.5
            nodes = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    nodes.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._row_span(y, int(round(nodes[i])),
                               int(round(nodes[i + 1])), color)

    def ellipse_pts(self, cx, cy, rx, ry, rot=0.0, steps=72):
        cr, sr = math.cos(rot), math.sin(rot)
        pts = []
        for i in range(steps):
            a = 2 * math.pi * i / steps
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
        return pts

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0):
        self.poly(self.ellipse_pts(cx, cy, rx, ry, rot), color)

    def ellipse_o(self, cx, cy, rx, ry, color, rot=0.0, lw=5):
        self.ellipse(cx, cy, rx + lw, ry + lw, INK, rot)
        self.ellipse(cx, cy, rx, ry, color, rot)

    def poly_o(self, pts, color, lw=5):
        self.poly(pts, color)
        for i in range(len(pts)):
            self.capsule(pts[i], pts[(i + 1) % len(pts)], lw * 2, INK)

    def capsule(self, p1, p2, width, color):
        (x1, y1), (x2, y2) = p1, p2
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                   (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
        self.ellipse(x1, y1, width / 2, width / 2, color)
        self.ellipse(x2, y2, width / 2, width / 2, color)

    def capsule_o(self, p1, p2, width, color, lw=5):
        self.capsule(p1, p2, width + lw * 2, INK)
        self.capsule(p1, p2, width, color)

    def curve_pts(self, p0, p1, p2, steps=28):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            pts.append((x, y))
        return pts

    def stroke(self, pts, width, color):
        for i in range(len(pts) - 1):
            self.capsule(pts[i], pts[i + 1], width, color)

    def stroke_o(self, pts, width, color, lw=5):
        self.stroke(pts, width + lw * 2, INK)
        self.stroke(pts, width, color)

    def rounded_rect_pts(self, x0, y0, x1, y1, r, steps=10):
        pts = []
        for cx, cy, start in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                              (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for i in range(steps + 1):
                a = math.radians(start + 90 * i / steps)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.poly(self.rounded_rect_pts(x0, y0, x1, y1, r), color)

    def rounded_rect_o(self, x0, y0, x1, y1, r, color, lw=5):
        self.rounded_rect(x0 - lw, y0 - lw, x1 + lw, y1 + lw, r + lw, INK)
        self.rounded_rect(x0, y0, x1, y1, r, color)

    def heart(self, cx, cy, s, color):
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            x = 16 * math.sin(t) ** 3
            y = (13 * math.cos(t) - 5 * math.cos(2 * t)
                 - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append((cx + x * s / 16, cy - y * s / 16))
        self.poly_o(pts, color, lw=3)

    def star(self, cx, cy, r, color, rot=-math.pi / 2):
        pts = []
        for i in range(10):
            rad = r if i % 2 == 0 else r * 0.45
            a = rot + i * math.pi / 5
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        self.poly_o(pts, color, lw=3)

    def downscale(self):
        """Box-average the supersampled buffer down to SIZE x SIZE."""
        src, out = self.buf, bytearray(SIZE * SIZE * 3)
        for y in range(SIZE):
            row0 = (2 * y) * W * 3
            row1 = (2 * y + 1) * W * 3
            dst = y * SIZE * 3
            for x in range(SIZE):
                i0 = row0 + 6 * x
                i1 = row1 + 6 * x
                o = dst + 3 * x
                out[o] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) // 4
                out[o + 1] = (src[i0 + 1] + src[i0 + 4] +
                              src[i1 + 1] + src[i1 + 4]) // 4
                out[o + 2] = (src[i0 + 2] + src[i0 + 5] +
                              src[i1 + 2] + src[i1 + 5]) // 4
        return bytes(out)


def cookie(c, cx, cy, r, rot=0.0):
    c.ellipse_o(cx, cy, r, r * 0.92, COOKIE, rot=rot, lw=4)
    for dx, dy in ((-0.4, -0.25), (0.3, -0.45), (0.05, 0.1),
                   (-0.25, 0.4), (0.45, 0.3)):
        c.ellipse(cx + dx * r, cy + dy * r, r * 0.13, r * 0.13, COOKIE_DARK)


def kitchen(c):
    c.gradient(WALL_TOP, WALL_BOT)
    # Night window, top right: the heist happens after dark.
    c.rounded_rect_o(728, 48, 978, 298, 26, NIGHT, lw=7)
    c.ellipse(905, 118, 34, 34, MOON)
    c.ellipse(888, 106, 30, 30, NIGHT)  # crescent bite
    for sx, sy in ((770, 95), (820, 160), (765, 215), (945, 215), (855, 70)):
        c.star(sx, sy, 9, MOON)
    c.capsule((853, 52), (853, 294), 10, INK)
    c.capsule((732, 173), (974, 173), 10, INK)
    # Tile backsplash behind the counter.
    c.poly([(420, 428), (1024, 428), (1024, 545), (420, 545)], TILE)
    for x in range(480, 1024, 76):
        c.capsule((x, 430), (x, 543), 4, TILE_LINE)
    c.capsule((422, 487), (1024, 487), 4, TILE_LINE)
    # Floor and rug.
    c.poly([(0, 898), (1024, 898), (1024, 1024), (0, 1024)], FLOOR)
    for x in range(90, 1024, 150):
        c.capsule((x, 902), (x - 40, 1024), 4, FLOOR_LINE)
    c.ellipse_o(330, 978, 272, 46, RED, lw=4)
    c.ellipse(330, 978, 205, 32, (222, 120, 96))
    # Counter and cabinets.
    c.poly_o([(428, 538), (1024, 538), (1024, 588), (428, 588)],
             COUNTER_TOP, lw=5)
    c.poly([(448, 588), (1024, 588), (1024, 1024), (448, 1024)], CABINET)
    for x0 in (478, 712):
        c.rounded_rect_o(x0, 628, x0 + 196, 958, 18, CABINET_DARK, lw=4)
        c.ellipse(x0 + 168, 792, 11, 11, GOLD)


def snacks(c):
    # Cookie jar, lid already off: glass first, cookies visible inside.
    c.rounded_rect_o(798, 398, 952, 540, 30, GLASS, lw=5)
    cookie(c, 845, 482, 34, rot=0.3)
    cookie(c, 908, 496, 36, rot=-0.2)
    cookie(c, 878, 444, 33, rot=0.15)
    cookie(c, 832, 432, 28, rot=-0.4)
    c.ellipse_o(875, 398, 80, 20, GLASS, lw=5)
    c.ellipse(875, 398, 58, 13, (238, 248, 250))
    cookie(c, 912, 388, 29, rot=0.35)    # one escaping over the rim
    c.ellipse_o(982, 524, 42, 17, RED, rot=-0.45, lw=5)  # lid, tossed aside
    c.ellipse(982, 516, 11, 8, GOLD)
    # Spilled cookies on the counter, one tumbling off the edge.
    cookie(c, 742, 528, 26, rot=0.2)
    cookie(c, 782, 540, 22, rot=-0.3)
    for ax, ay in ((726, 596), (756, 640)):
        c.stroke(c.curve_pts((ax - 26, ay), (ax, ay - 16), (ax + 26, ay)),
                 6, INK)
    cookie(c, 742, 690, 30, rot=0.5)
    for cx, cy in ((700, 640), (788, 668), (716, 736), (776, 728)):
        c.ellipse(cx, cy, 6, 6, COOKIE_DARK)


def dog(c):
    # Wagging tail behind the body.
    tail = c.curve_pts((185, 770), (60, 720), (78, 585))
    c.stroke_o(tail, 54, DOG, lw=5)
    c.ellipse_o(80, 578, 30, 38, CREAM, rot=0.4, lw=5)
    # Body and belly.
    c.ellipse_o(335, 688, 188, 278, DOG, rot=math.radians(-5), lw=6)
    c.ellipse(352, 738, 116, 188, CREAM, rot=math.radians(-5))
    # Feet planted proudly on the rug.
    for fx in (238, 438):
        c.ellipse_o(fx, 958, 74, 34, CREAM, lw=5)
        for tx in (-30, 0, 30):
            c.capsule((fx + tx, 936), (fx + tx, 954), 5, INK)
    # Waving paw, greeting the viewer like nothing is wrong.
    c.capsule_o((205, 585), (118, 452), 62, DOG, lw=5)
    c.ellipse_o(112, 432, 46, 52, CREAM, rot=math.radians(-18), lw=5)
    for tx, ty in ((-26, -34), (0, -44), (26, -34)):
        c.capsule((112 + tx, 432 + ty + 18), (112 + tx, 432 + ty + 40),
                   5, INK)
    # Boosting arm: one paw held flat as a platform for the thief.
    c.capsule_o((468, 612), (622, 522), 66, DOG, lw=5)
    c.ellipse_o(662, 506, 82, 30, CREAM, lw=5)
    for tx in (-48, -16, 16, 48):
        c.ellipse_o(662 + tx, 486, 17, 15, CREAM, lw=4)
    # Ears, then head.
    c.ellipse_o(196, 330, 58, 128, DOG_DARK, rot=math.radians(14), lw=6)
    c.ellipse_o(482, 330, 58, 128, DOG_DARK, rot=math.radians(-14), lw=6)
    c.ellipse_o(340, 308, 168, 158, DOG, lw=6)
    # Guard cap, worn at a jaunty angle.
    cap = [(340 + 152 * math.cos(a), 232 + 108 * math.sin(a))
           for a in [math.pi + i * math.pi / 24 for i in range(25)]]
    c.poly_o(cap, NAVY, lw=5)
    c.ellipse_o(340, 236, 182, 34, NAVY_DARK, rot=math.radians(-4), lw=5)
    c.ellipse_o(340, 128, 16, 13, GOLD, lw=3)
    # Collar and gold guard star first, so the tongue flops over them.
    collar = c.curve_pts((238, 448), (340, 512), (442, 448))
    c.stroke_o(collar, 34, RED, lw=4)
    c.star(340, 548, 40, GOLD)
    # Snout, nose, enormous grin, tongue lolling out.
    c.ellipse_o(340, 392, 100, 76, CREAM, lw=5)
    mouth = [(340 + 72 * math.cos(a), 408 + 54 * math.sin(a))
             for a in [i * math.pi / 20 for i in range(21)]]
    c.poly(mouth, (122, 52, 48))
    c.poly([(272, 404), (408, 404), (400, 430), (280, 430)], WHITE)
    c.ellipse_o(340, 474, 40, 54, PINK, lw=5)
    c.capsule((340, 438), (340, 502), 5, (214, 104, 118))
    c.ellipse_o(340, 356, 34, 25, INK, lw=3)
    c.ellipse(328, 348, 11, 7, WHITE)
    # Eyes squeezed shut with pride, cheeks flushed with joy.
    c.stroke(c.curve_pts((248, 292), (282, 258), (316, 292)), 11, INK)
    c.stroke(c.curve_pts((364, 292), (398, 258), (432, 292)), 11, INK)
    c.ellipse(232, 352, 26, 15, PINK, rot=math.radians(-12))
    c.ellipse(448, 352, 26, 15, PINK, rot=math.radians(12))
    # Wag motion arcs and floating hearts: pure, clueless delight.
    for ax, ay, s in ((38, 520, 30), (30, 640, 36)):
        c.stroke(c.curve_pts((ax, ay - s), (ax - 22, ay), (ax, ay + s)),
                 7, INK)
    c.heart(128, 168, 30, PINK)
    c.heart(548, 128, 22, PINK)
    c.heart(596, 208, 15, (246, 170, 178))


def raccoon(c):
    # Ringed tail curling behind, drawn first: alternating bands
    # stroked chunk by chunk along the curve.
    tail = c.curve_pts((600, 440), (500, 470), (492, 345), steps=36)
    c.stroke(tail, 66, INK)
    bands = 7
    for b in range(bands):
        lo = int(b * (len(tail) - 1) / bands)
        hi = int((b + 1) * (len(tail) - 1) / bands)
        color = RACCOON_DARK if b % 2 else RACCOON
        c.stroke(tail[lo:hi + 1], 56, color)
    # Body leaning toward the jar, standing on the dog's paw.
    c.ellipse_o(668, 392, 84, 104, RACCOON, rot=math.radians(10), lw=6)
    c.ellipse(682, 420, 50, 68, RACCOON_LIGHT, rot=math.radians(10))
    for fx in (628, 706):
        c.ellipse_o(fx, 482, 30, 16, RACCOON_DARK, lw=4)
    # Ears and head.
    c.poly_o([(622, 228), (606, 158), (668, 196)], RACCOON, lw=5)
    c.poly_o([(716, 200), (762, 146), (766, 222)], RACCOON, lw=5)
    c.poly([(626, 208), (620, 176), (650, 196)], PINK)
    c.poly([(728, 194), (752, 166), (754, 206)], PINK)
    c.ellipse_o(684, 268, 80, 74, RACCOON, lw=6)
    # Stuffed cheek pouches, bulging either side of the mask.
    c.ellipse_o(620, 316, 40, 36, RACCOON_LIGHT, lw=5)
    c.ellipse_o(750, 312, 40, 36, RACCOON_LIGHT, lw=5)
    # Bandit mask with smug, half-lidded eyes glancing at the loot.
    c.ellipse(684, 262, 72, 34, RACCOON_DARK, rot=math.radians(-4))
    for ex in (656, 712):
        c.ellipse(ex, 262, 15, 13, WHITE)
        c.ellipse(ex + 6, 264, 7, 7, INK)
        c.capsule((ex - 16, 250), (ex + 16, 248), 7, RACCOON_DARK)
    c.ellipse_o(686, 302, 13, 10, INK, lw=3)
    c.stroke(c.curve_pts((664, 322), (690, 336), (716, 318)), 6, INK)
    # One arm stretched into the jar, the other hugging stolen cookies.
    c.capsule_o((736, 356), (824, 392), 38, RACCOON, lw=5)
    cookie(c, 838, 398, 27, rot=0.4)
    c.capsule_o((612, 362), (648, 438), 38, RACCOON, lw=5)
    cookie(c, 640, 452, 30, rot=-0.2)
    cookie(c, 682, 466, 26, rot=0.3)
    # Crumbs on the stuffed cheeks, sparkles over the loot.
    for cx, cy in ((606, 300), (634, 330), (742, 296), (764, 326)):
        c.ellipse(cx, cy, 5, 5, COOKIE_DARK)
    c.star(796, 330, 13, GOLD)
    c.star(958, 336, 11, GOLD)


def draw():
    c = Canvas()
    kitchen(c)
    snacks(c)
    dog(c)
    raccoon(c)
    return c.downscale()


def png_bytes(rgb):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    data = png_bytes(draw())
    assert len(data) <= 1024 * 1024, "entry.png over the 1 MiB cap"
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = "entry.png"
    if not os.access(os.path.dirname(out) or ".", os.W_OK):
        out = "entry.png"
    with open(out, "wb") as fh:
        fh.write(data)
    print(f"wrote {out} ({len(data)} bytes, {SIZE}x{SIZE})")


if __name__ == "__main__":
    main()
