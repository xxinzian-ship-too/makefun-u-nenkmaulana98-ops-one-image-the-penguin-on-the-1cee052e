#!/usr/bin/env python3
"""The Penguin on the Night Shift at the Tiny Lighthouse.

Draws a 1024x1024 PNG using only the Python standard library:
a penguin keeper beside a lit lighthouse, with sleepy boats at sea.
No text appears in the image.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def blend_px(x, y, color, alpha):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - alpha) + color[k] * alpha)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(color)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry if ry else 0
        half = int(rx * math.sqrt(max(0.0, 1 - t * t)))
        for x in range(max(0, cx - half), min(W, cx + half + 1)):
            if alpha >= 1.0:
                set_px(x, y, color)
            else:
                blend_px(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def triangle(p1, p2, p3, color, alpha=1.0):
    minx = max(0, min(p1[0], p2[0], p3[0]))
    maxx = min(W - 1, max(p1[0], p2[0], p3[0]))
    miny = max(0, min(p1[1], p2[1], p3[1]))
    maxy = min(H - 1, max(p1[1], p2[1], p3[1]))
    den = (p2[1] - p3[1]) * (p1[0] - p3[0]) + (p3[0] - p2[0]) * (p1[1] - p3[1])
    if den == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((p2[1] - p3[1]) * (x - p3[0]) + (p3[0] - p2[0]) * (y - p3[1])) / den
            b = ((p3[1] - p1[1]) * (x - p3[0]) + (p1[0] - p3[0]) * (y - p3[1])) / den
            c = 1 - a - b
            if a >= 0 and b >= 0 and c >= 0:
                if alpha >= 1.0:
                    set_px(x, y, color)
                else:
                    blend_px(x, y, color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, width // 2)
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        circle(x, y, r, color, alpha)


def gradient_sky():
    top = (10, 18, 52)
    mid = (28, 52, 105)
    low = (72, 105, 160)
    for y in range(0, 700):
        t = y / 700
        if t < 0.55:
            u = t / 0.55
            col = tuple(int(top[k] + (mid[k] - top[k]) * u) for k in range(3))
        else:
            u = (t - 0.55) / 0.45
            col = tuple(int(mid[k] + (low[k] - mid[k]) * u) for k in range(3))
        rect(0, y, W, y + 1, col)


def draw_sea():
    for y in range(680, H):
        t = (y - 680) / (H - 680)
        col = (int(24 + 10 * t), int(72 + 28 * t), int(118 + 34 * t))
        rect(0, y, W, y + 1, col)
    rng = random.Random(7)
    for _ in range(90):
        x = rng.randrange(0, W - 60)
        y = rng.randrange(700, 1000)
        length = rng.randrange(18, 62)
        thick_line(x, y, x + length, y, 3, (150, 195, 225), 0.35)
    # moonlight path on the water
    for y in range(690, 1010, 14):
        wob = int(18 * math.sin(y * 0.05))
        thick_line(800 + wob, y, 872 + wob, y, 5, (235, 225, 175), 0.28)


def draw_stars_and_moon():
    rng = random.Random(42)
    for _ in range(260):
        x = rng.randrange(0, W)
        y = rng.randrange(0, 620)
        r = rng.choice((1, 1, 2, 2, 3))
        circle(x, y, r, (255, 248, 215), rng.choice((0.55, 0.8, 1.0)))
    for x, y in ((140, 120), (330, 80), (700, 150), (930, 300), (90, 360)):
        thick_line(x - 12, y, x + 12, y, 3, (255, 250, 220), 0.85)
        thick_line(x, y - 12, x, y + 12, 3, (255, 250, 220), 0.85)
    circle(845, 138, 72, (250, 240, 200), 0.18)
    circle(845, 138, 54, (252, 244, 205))
    circle(822, 122, 10, (232, 220, 180))
    circle(862, 158, 8, (232, 220, 180))
    circle(848, 108, 6, (236, 226, 188))


def draw_boat(cx, cy, scale, hull, sail):
    s = scale
    triangle((cx - int(70 * s), cy), (cx + int(70 * s), cy),
             (cx + int(42 * s), cy + int(34 * s)), hull)
    triangle((cx - int(70 * s), cy), (cx - int(42 * s), cy + int(34 * s)),
             (cx + int(42 * s), cy + int(34 * s)), hull)
    rect(cx - int(72 * s), cy - int(8 * s), cx + int(72 * s), cy + 2, (92, 58, 38))
    thick_line(cx, cy - int(6 * s), cx, cy - int(118 * s), max(3, int(6 * s)), (80, 52, 34))
    triangle((cx + int(6 * s), cy - int(112 * s)), (cx + int(6 * s), cy - int(14 * s)),
             (cx + int(58 * s), cy - int(14 * s)), sail)
    triangle((cx - int(6 * s), cy - int(100 * s)), (cx - int(6 * s), cy - int(14 * s)),
             (cx - int(46 * s), cy - int(14 * s)), tuple(max(0, c - 28) for c in sail))
    # little sleeping lantern
    circle(cx + int(48 * s), cy - int(22 * s), max(4, int(9 * s)), (255, 205, 105), 0.35)
    circle(cx + int(48 * s), cy - int(22 * s), max(3, int(5 * s)), (255, 222, 140))
    ellipse(cx, cy + int(46 * s), int(78 * s), int(9 * s), (170, 210, 235), 0.30)


def draw_island_and_lighthouse():
    # rocky island
    ellipse(430, 880, 330, 130, (54, 62, 78))
    ellipse(430, 852, 300, 112, (72, 84, 102))
    ellipse(360, 820, 180, 70, (88, 102, 122))
    for x, y, rx, ry in ((210, 880, 62, 26), (620, 900, 74, 30), (300, 930, 80, 28)):
        ellipse(x, y, rx, ry, (62, 72, 90))
    # foam around the island
    for cx, cy, rx in ((170, 920, 90), (430, 965, 190), (680, 925, 95)):
        ellipse(cx, cy, rx, 14, (205, 232, 245), 0.45)

    # light beams first, so the tower sits over their roots
    triangle((505, 300), (60, 170), (80, 420), (255, 226, 140), 0.20)
    triangle((555, 300), (980, 180), (965, 430), (255, 226, 140), 0.20)
    triangle((505, 300), (120, 215), (135, 385), (255, 236, 170), 0.18)
    triangle((555, 300), (930, 225), (918, 390), (255, 236, 170), 0.18)

    # tapered tower with red and white bands
    top_x0, top_x1, bot_x0, bot_x1 = 472, 588, 438, 622
    top_y, bot_y = 352, 812
    bands = [(245, 242, 235), (198, 62, 58), (245, 242, 235),
             (198, 62, 58), (245, 242, 235), (198, 62, 58)]
    band_h = (bot_y - top_y) // len(bands)
    for i, col in enumerate(bands):
        y0 = top_y + i * band_h
        y1 = bot_y if i == len(bands) - 1 else y0 + band_h
        for y in range(y0, y1):
            t = (y - top_y) / (bot_y - top_y)
            x0 = int(top_x0 + (bot_x0 - top_x0) * t)
            x1 = int(top_x1 + (bot_x1 - top_x1) * t)
            rect(x0, y, x1, y + 1, col)
            rect(x1 - 16, y, x1, y + 1, tuple(max(0, c - 34) for c in col))
    # windows and door
    for wy in (430, 565, 690):
        rect(512, wy, 548, wy + 46, (52, 58, 78))
        rect(518, wy + 6, 542, wy + 40, (255, 214, 120))
        rect(528, wy + 6, 532, wy + 40, (52, 58, 78))
    ellipse(530, 792, 30, 34, (70, 44, 34))
    rect(500, 788, 560, 816, (70, 44, 34))
    circle(548, 796, 4, (240, 200, 110))

    # gallery, lamp room and roof
    rect(448, 330, 612, 356, (44, 50, 68))
    for x in range(458, 606, 18):
        rect(x, 306, x + 5, 332, (44, 50, 68))
    rect(452, 302, 608, 310, (44, 50, 68))
    rect(482, 238, 578, 306, (255, 220, 130))
    rect(482, 238, 578, 250, (44, 50, 68))
    rect(482, 294, 578, 306, (44, 50, 68))
    for x in (482, 524, 568):
        rect(x, 238, x + 10, 306, (44, 50, 68))
    circle(530, 272, 30, (255, 240, 180))
    circle(530, 272, 17, (255, 252, 225))
    triangle((462, 240), (598, 240), (530, 168), (176, 48, 50))
    circle(530, 164, 10, (240, 200, 110))
    circle(530, 272, 86, (255, 226, 140), 0.16)
    circle(530, 272, 120, (255, 226, 140), 0.07)


def draw_penguin():
    cx, cy = 300, 742
    ellipse(cx, cy + 118, 92, 16, (30, 36, 50), 0.35)
    # feet
    ellipse(cx - 38, cy + 112, 34, 13, (244, 160, 52))
    ellipse(cx + 40, cy + 112, 34, 13, (244, 160, 52))
    # body and belly
    ellipse(cx, cy, 86, 118, (34, 42, 60))
    ellipse(cx, cy + 30, 56, 82, (250, 248, 240))
    # flippers: one down, one raised holding a lantern
    ellipse(cx - 88, cy + 22, 24, 66, (28, 36, 52))
    thick_line(cx + 72, cy - 18, cx + 138, cy - 66, 34, (28, 36, 52))
    # scarf
    ellipse(cx, cy - 88, 62, 24, (206, 70, 66))
    rect(cx + 34, cy - 78, cx + 66, cy + 6, (206, 70, 66))
    rect(cx + 34, cy - 30, cx + 66, cy - 18, (245, 200, 90))
    rect(cx + 34, cy - 6, cx + 66, cy + 6, (245, 200, 90))
    # face
    ellipse(cx - 30, cy - 108, 17, 24, (250, 248, 240))
    ellipse(cx + 30, cy - 108, 17, 24, (250, 248, 240))
    circle(cx - 30, cy - 104, 8, (22, 26, 38))
    circle(cx + 30, cy - 104, 8, (22, 26, 38))
    circle(cx - 27, cy - 108, 3, (255, 255, 255))
    circle(cx + 33, cy - 108, 3, (255, 255, 255))
    ellipse(cx - 52, cy - 82, 14, 9, (248, 178, 168), 0.8)
    ellipse(cx + 52, cy - 82, 14, 9, (248, 178, 168), 0.8)
    triangle((cx - 16, cy - 92), (cx + 16, cy - 92), (cx, cy - 74), (244, 160, 52))
    # keeper cap
    ellipse(cx, cy - 140, 58, 22, (44, 74, 120))
    rect(cx - 58, cy - 146, cx + 58, cy - 132, (44, 74, 120))
    ellipse(cx, cy - 130, 66, 12, (32, 56, 94))
    circle(cx, cy - 158, 11, (245, 200, 90))
    # lantern in the raised flipper
    lx, ly = cx + 150, cy - 52
    circle(lx, ly, 52, (255, 214, 120), 0.22)
    thick_line(cx + 138, cy - 66, lx, ly - 34, 6, (60, 48, 36))
    rect(lx - 24, ly - 34, lx + 24, ly - 24, (60, 48, 36))
    rect(lx - 20, ly - 24, lx + 20, ly + 28, (255, 222, 140))
    rect(lx - 24, ly + 28, lx + 24, ly + 38, (60, 48, 36))
    for x in (lx - 20, lx - 3, lx + 14):
        rect(x, ly - 24, x + 6, ly + 28, (60, 48, 36))
    circle(lx, ly + 2, 11, (255, 248, 215))


def draw_extras():
    # a couple of sleepy gulls
    for x, y in ((180, 240), (262, 196), (720, 330)):
        thick_line(x - 26, y, x - 4, y - 12, 5, (225, 235, 248), 0.9)
        thick_line(x + 4, y - 12, x + 28, y, 5, (225, 235, 248), 0.9)
    # crates and a coiled rope by the door
    rect(648, 782, 724, 852, (128, 88, 54))
    rect(648, 782, 724, 796, (104, 70, 42))
    thick_line(648, 852, 724, 782, 6, (104, 70, 42))
    rect(668, 724, 730, 784, (146, 102, 62))
    rect(668, 724, 730, 736, (116, 80, 48))
    for r in (30, 22, 14):
        ellipse(392, 858, r, r // 2, (196, 164, 112))
        ellipse(392, 858, r - 6, max(3, r // 2 - 4), (88, 102, 122))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    gradient_sky()
    draw_stars_and_moon()
    draw_sea()
    draw_boat(150, 712, 0.72, (116, 66, 52), (238, 230, 214))
    draw_boat(868, 742, 0.92, (62, 92, 128), (244, 238, 222))
    draw_boat(742, 664, 0.5, (96, 74, 110), (232, 226, 210))
    draw_island_and_lighthouse()
    draw_penguin()
    draw_extras()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "output.png")
    size = write_png(out)
    print(f"wrote {out} ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
