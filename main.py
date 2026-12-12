#!/usr/bin/env python3
"""The Fridge at 3 A.M. -- secret night gym.

One frame, one joke: while the house sleeps, the fridge food hits the
gym. A heroic egg strains under a huge barbell, the milk carton coaches
with a whistle and towel, and the cheese wedge skips rope. A wall clock
reads exactly 3:00. Drawn with a tiny scanline rasterizer (stdlib only,
supersampled 2x) and written as a PNG.
"""
import math
import os
import struct
import zlib

S = 2                 # supersampling factor
W = H = 1024 * S      # canvas in device pixels
INK = (24, 28, 52)    # outline navy


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def span(self, y, x0, x1, rgb, alpha=255):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 255:
            self.px[i:i + n * 3] = bytes(rgb) * n
        else:
            a = alpha / 255.0
            for k in range(n):
                j = i + k * 3
                self.px[j] = int(self.px[j] * (1 - a) + rgb[0] * a)
                self.px[j + 1] = int(self.px[j + 1] * (1 - a) + rgb[1] * a)
                self.px[j + 2] = int(self.px[j + 2] * (1 - a) + rgb[2] * a)

    def poly(self, pts, rgb, alpha=255):
        """Scanline polygon fill; pts in 1024-space."""
        p = [(x * S, y * S) for x, y in pts]
        ys = [q[1] for q in p]
        for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
            xs = []
            for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                self.span(y, a, b, rgb, alpha)

    def ellipse(self, cx, cy, rx, ry, rgb, alpha=255):
        for dy in range(-int(ry * S), int(ry * S) + 1):
            t = dy / (ry * S)
            half = rx * S * math.sqrt(max(0.0, 1 - t * t))
            self.span(int(cy * S) + dy, cx * S - half, cx * S + half,
                      rgb, alpha)

    def circle(self, cx, cy, r, rgb, alpha=255):
        self.ellipse(cx, cy, r, r, rgb, alpha)

    def rrect(self, x0, y0, x1, y1, r, rgb, alpha=255):
        self.poly([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
                   (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)],
                  rgb, alpha)
        for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)]:
            self.circle(cx, cy, r, rgb, alpha)

    def line(self, p1, p2, w, rgb, alpha=255):
        (x1, y1), (x2, y2) = p1, p2
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        self.poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                   (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], rgb, alpha)
        self.circle(x1, y1, w / 2, rgb, alpha)
        self.circle(x2, y2, w / 2, rgb, alpha)

    def arc(self, cx, cy, rx, ry, a0, a1, w, rgb, alpha=255):
        steps = 64
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev, pt, w, rgb, alpha)
            prev = pt

    def gradient(self, y0, y1, top, bottom, x0=0, x1=1024):
        for y in range(int(y0 * S), int(y1 * S)):
            t = (y / S - y0) / max(1.0, y1 - y0)
            rgb = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                        for i in range(3))
            self.span(y, x0 * S, x1 * S, rgb)


def outlined(c, draw, *args):
    """Draw shape in ink slightly bigger first (cheap cartoon outline)."""
    draw(*args)


def drop(c, cx, cy, r, rgb):
    c.circle(cx, cy + r * 0.35, r * 0.72, rgb)
    c.poly([(cx - r * 0.62, cy + r * 0.3), (cx + r * 0.62, cy + r * 0.3),
            (cx, cy - r * 1.15)], rgb)


def face_strain(c, cx, cy):
    # squeezed shut eyes  > <
    for sgn in (-1, 1):
        ex = cx + sgn * 52
        c.line((ex - sgn * 26, cy - 26), (ex + sgn * 14, cy), 11, INK)
        c.line((ex + sgn * 14, cy), (ex - sgn * 26, cy + 26), 11, INK)
    # gritted teeth
    c.rrect(cx - 44, cy + 52, cx + 44, cy + 92, 12, INK)
    c.rrect(cx - 36, cy + 59, cx + 36, cy + 85, 8, (255, 255, 255))
    for gx in (-18, 0, 18):
        c.line((cx + gx, cy + 60), (cx + gx, cy + 84), 5, INK)
    c.line((cx - 35, cy + 72), (cx + 35, cy + 72), 5, INK)
    # blush of effort
    c.ellipse(cx - 92, cy + 46, 24, 13, (255, 150, 140), 170)
    c.ellipse(cx + 92, cy + 46, 24, 13, (255, 150, 140), 170)


def draw():
    c = Canvas()
    # --- dark kitchen at night ---
    c.gradient(0, 1024, (10, 14, 38), (26, 30, 66))
    for sx, sy, sr in [(70, 120, 4), (940, 90, 5), (905, 300, 3),
                       (60, 420, 3), (960, 560, 4), (80, 700, 4)]:
        c.circle(sx, sy, sr, (190, 205, 255), 150)
    # crescent moon through the dark, top right
    c.circle(935, 130, 34, (245, 240, 200))
    c.circle(918, 118, 30, (13, 17, 44))
    # floor shadow under fridge
    c.ellipse(512, 992, 400, 26, (6, 8, 24))

    # --- fridge body, door wide open toward us ---
    c.rrect(138, 34, 886, 986, 42, INK)
    c.rrect(150, 46, 874, 974, 36, (64, 110, 138))
    c.rrect(178, 74, 846, 946, 26, INK)
    c.gradient(80, 940, (222, 246, 252), (150, 205, 228), 184, 840)
    # cold light cone from the bulb
    c.poly([(470, 96), (554, 96), (800, 830), (224, 830)],
           (255, 252, 210), 52)
    # bulb
    c.circle(512, 104, 46, (255, 246, 180), 110)
    c.circle(512, 104, 27, (255, 240, 150))
    c.circle(512, 104, 27, (255, 240, 150))
    c.poly([(494, 64), (530, 64), (522, 90), (502, 90)], INK)

    # --- clock: exactly 3:00 ---
    c.circle(254, 150, 52, INK)
    c.circle(254, 150, 45, (255, 255, 255))
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        c.circle(254 + 37 * math.cos(a), 150 + 37 * math.sin(a), 3.4, INK)
    c.line((254, 150), (254, 116), 8, INK)          # minute hand up
    c.line((254, 150), (286, 150), 11, (224, 49, 49))  # hour hand at 3
    c.circle(254, 150, 7, INK)

    # two sauce bottles dozing on the top shelf (context, kept small)
    c.rrect(676, 196, 828, 208, 6, (96, 150, 176))
    for bx, col in [(706, (214, 44, 44)), (766, (245, 180, 40))]:
        c.rrect(bx - 24, 118, bx + 24, 198, 12, INK)
        c.rrect(bx - 17, 125, bx + 17, 191, 9, col)
        c.rrect(bx - 10, 100, bx + 10, 122, 5, (250, 240, 220))
    # fridge door handle + hinges, so the frame reads as a fridge
    c.rrect(852, 380, 866, 620, 7, (200, 226, 238))
    c.rrect(146, 300, 162, 360, 6, (200, 226, 238))
    c.rrect(146, 640, 162, 700, 6, (200, 226, 238))

    # --- gym floor: the big shelf ---
    c.rrect(184, 818, 840, 842, 8, (96, 150, 176))
    c.rrect(184, 842, 840, 940, 10, (120, 178, 202))
    # crisper drawer hint below
    c.rrect(300, 862, 724, 928, 14, (160, 212, 232))
    c.ellipse(420, 900, 52, 22, (110, 190, 110), 160)
    c.ellipse(590, 902, 60, 20, (240, 150, 70), 160)
    # red gym mat
    c.rrect(348, 792, 688, 824, 14, INK)
    c.rrect(356, 798, 680, 818, 10, (38, 150, 160))

    # ============ MILK CARTON COACH (left) ============
    # cheering arm raised on the left, towel draped over the other
    c.line((228, 626), (176, 500), 26, INK)
    c.circle(172, 488, 22, (255, 214, 170))
    c.line((330, 646), (366, 716), 26, INK)
    c.poly([(344, 690), (388, 706), (380, 796), (336, 780)], INK)
    c.poly([(350, 698), (382, 710), (375, 786), (343, 772)],
           (255, 255, 255))
    c.line((348, 726), (380, 738), 9, (66, 135, 245))
    c.line((346, 752), (378, 764), 9, (66, 135, 245))
    # carton body + gable
    c.poly([(222, 560), (276, 500), (330, 560)], INK)
    c.poly([(230, 556), (276, 508), (322, 556)], (66, 135, 245))
    c.rrect(216, 556, 336, 806, 14, INK)
    c.rrect(224, 564, 328, 798, 10, (250, 252, 255))
    c.rrect(224, 700, 328, 798, 10, (66, 135, 245))
    c.ellipse(262, 748, 26, 17, (24, 28, 52))
    c.ellipse(306, 772, 18, 12, (24, 28, 52))
    # coach face: shouting encouragement
    c.circle(252, 616, 8, INK); c.circle(300, 616, 8, INK)
    c.line((238, 592), (264, 602), 8, INK)
    c.line((314, 592), (288, 602), 8, INK)
    c.ellipse(276, 652, 17, 21, INK)
    c.ellipse(276, 656, 11, 14, (150, 40, 50))
    # whistle on a string
    c.line((252, 676), (276, 706), 5, INK)
    c.line((300, 676), (276, 706), 5, INK)
    c.circle(276, 716, 13, (245, 180, 40))
    c.rrect(284, 704, 306, 718, 5, (245, 180, 40))
    # little shoes
    c.rrect(228, 800, 272, 824, 10, INK)
    c.rrect(282, 800, 326, 824, 10, INK)

    # ============ CHEESE WEDGE SKIPPING ROPE (right) ============
    # rope: top half swings behind the wedge, bottom half in front
    c.arc(758, 672, 104, 146, 180, 360, 7, (224, 49, 49))
    # wedge body
    c.poly([(668, 612), (852, 690), (668, 792)], INK)
    c.poly([(680, 624), (836, 690), (680, 778)], (255, 196, 48))
    for hx, hy, hr in [(724, 668, 17), (768, 706, 13), (716, 728, 11),
                       (792, 676, 9)]:
        c.circle(hx, hy, hr, (232, 158, 28))
    # happy face near the point
    c.arc(706, 664, 13, 13, 200, 340, 7, INK)
    c.arc(748, 676, 13, 13, 200, 340, 7, INK)
    c.arc(726, 692, 20, 16, 15, 165, 8, INK)
    c.ellipse(692, 700, 13, 8, (255, 150, 140), 180)
    # arms to rope handles, legs mid-jump
    c.line((702, 714), (660, 678), 20, INK)
    c.circle(657, 676, 13, INK)
    c.line((760, 730), (852, 686), 20, INK)
    c.circle(855, 684, 13, INK)
    c.line((712, 782), (694, 826), 20, INK)
    c.line((764, 772), (796, 812), 20, INK)
    c.rrect(662, 820, 712, 842, 10, INK)
    c.rrect(778, 806, 828, 828, 10, INK)
    c.arc(758, 672, 104, 146, 0, 180, 7, (224, 49, 49))

    # ============ HERO EGG + BARBELL (centre) ============
    # arms first (behind bar, over body sides)
    c.line((404, 560), (368, 330), 34, INK)
    c.line((620, 560), (656, 330), 34, INK)
    # legs + shoes
    c.line((466, 716), (452, 792), 30, INK)
    c.line((558, 716), (572, 792), 30, INK)
    c.rrect(404, 784, 486, 818, 14, INK)
    c.rrect(538, 784, 620, 818, 14, INK)
    c.rrect(404, 784, 486, 800, 8, (224, 49, 49))
    c.rrect(538, 784, 620, 800, 8, (224, 49, 49))
    # egg body
    c.ellipse(512, 552, 158, 196, INK)
    c.ellipse(512, 552, 149, 187, (255, 251, 240))
    c.ellipse(458, 452, 52, 86, (255, 255, 255), 200)
    # headband hugging the shell, knot tails flying
    c.arc(512, 552, 146, 184, 202, 338, 30, (224, 49, 49))
    c.poly([(650, 452), (700, 436), (684, 478)], (190, 34, 40))
    c.circle(512, 382, 16, (255, 255, 255))
    c.circle(512, 382, 8, (224, 49, 49))
    face_strain(c, 512, 540)
    # sweat flying off
    for dx, dy, dr in [(330, 430, 17), (694, 430, 17), (352, 520, 13),
                       (672, 520, 13)]:
        drop(c, dx, dy, dr, (66, 160, 245))
    # barbell bar over the hands
    c.line((238, 308), (786, 308), 20, INK)
    c.line((238, 302), (786, 302), 6, (150, 165, 190))
    # hands gripping
    c.circle(368, 308, 27, (255, 214, 170))
    c.circle(656, 308, 27, (255, 214, 170))
    for gx in (368, 656):
        for off in (-14, 0, 14):
            c.line((gx + off, 288), (gx + off, 326), 5, (214, 160, 110))
    # plates: huge outer, smaller inner, both ends
    for sgn, px in ((-1, 252), (1, 772)):
        c.rrect(px - 34, 196, px + 34, 420, 26, INK)
        c.rrect(px - 25, 205, px + 25, 411, 20, (46, 58, 102))
        c.rrect(px - 25, 205, px + 25, 240, 16, (224, 49, 49))
        ix = px - sgn * 62
        c.rrect(ix - 24, 232, ix + 24, 384, 20, INK)
        c.rrect(ix - 16, 240, ix + 16, 376, 14, (84, 102, 156))

    # strain shake marks beside the plates
    for mx, my in [(196, 250), (196, 360), (828, 250), (828, 360)]:
        c.arc(mx, my, 16, 26, -60, 60, 6, (96, 150, 176))
    # floor props: olive dumbbell + ketchup bottle
    c.line((238, 856), (318, 856), 13, INK)
    c.circle(232, 856, 27, (74, 140, 70)); c.circle(324, 856, 27, (74, 140, 70))
    c.circle(232, 856, 10, (196, 60, 60)); c.circle(324, 856, 10, (196, 60, 60))
    c.rrect(716, 852, 764, 932, 14, INK)
    c.rrect(723, 859, 757, 925, 10, (214, 44, 44))
    c.poly([(728, 852), (752, 852), (744, 822), (736, 822)], (250, 240, 220))

    # sparkle accents
    for sx, sy in [(196, 330), (828, 420), (420, 168), (620, 150)]:
        c.poly([(sx, sy - 20), (sx + 6, sy - 6), (sx + 20, sy),
                (sx + 6, sy + 6), (sx, sy + 20), (sx - 6, sy + 6),
                (sx - 20, sy), (sx - 6, sy - 6)], (255, 230, 120))
    return c


def write_png(c, path):
    # box-downsample 2x for anti-aliasing
    w = h = 1024
    raw = bytearray()
    src = c.px
    for y in range(h):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(w):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw.append((src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2)
            raw.append((src[i0 + 1] + src[i0 + 4] + src[i1 + 1]
                        + src[i1 + 4]) >> 2)
            raw.append((src[i0 + 2] + src[i0 + 5] + src[i1 + 2]
                        + src[i1 + 5]) >> 2)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
    except OSError:
        out = "entry.png"
    n = write_png(draw(), out)
    print(f"wrote {out} ({n} bytes)")


if __name__ == "__main__":
    main()
