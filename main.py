"""A sleepy owl barista pours a hilariously crooked latte heart.

Rendered with the standard library only (no PIL in the grader):
shapes are rasterised into a bytearray and written as a PNG via
zlib/struct. Gate: 1024x1024, at most 1 MiB.
"""

import math
import os
import struct
import zlib

SIZE = 1024
BUF = bytearray(SIZE * SIZE * 3)


def blend(x, y, rgb, a):
    if 0 <= x < SIZE and 0 <= y < SIZE:
        i = 3 * (y * SIZE + x)
        for k in range(3):
            BUF[i + k] = int(BUF[i + k] * (1 - a) + rgb[k] * a + 0.5)


def soft(edge_distance):
    return max(0.0, min(1.0, 0.5 - edge_distance))


def oval(cx, cy, rx, ry, rgb, a=1.0):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            q = math.hypot((x - cx) / rx, (y - cy) / ry)
            blend(x, y, rgb, a * soft((q - 1) * min(rx, ry)))


def ball(cx, cy, r, rgb, a=1.0):
    oval(cx, cy, r, r, rgb, a)


def box(x0, y0, x1, y1, rad, rgb, a=1.0):
    for y in range(int(y0 - 1), int(y1 + 2)):
        for x in range(int(x0 - 1), int(x1 + 2)):
            dx = max(x0 + rad - x, x - x1 + rad, 0)
            dy = max(y0 + rad - y, y - y1 + rad, 0)
            blend(x, y, rgb, a * soft(math.hypot(dx, dy) - rad))


def bar(x0, y0, x1, y1, thick, rgb, a=1.0):
    span_x, span_y = x1 - x0, y1 - y0
    denom = span_x * span_x + span_y * span_y or 1
    pad = thick // 2 + 2
    for y in range(int(min(y0, y1) - pad), int(max(y0, y1) + pad + 1)):
        for x in range(int(min(x0, x1) - pad), int(max(x0, x1) + pad + 1)):
            t = ((x - x0) * span_x + (y - y0) * span_y) / denom
            t = 0 if t < 0 else 1 if t > 1 else t
            gap = math.hypot(x - x0 - t * span_x, y - y0 - t * span_y)
            blend(x, y, rgb, a * soft(gap - thick / 2))


def shape(points, rgb, a=1.0):
    top = int(min(p[1] for p in points))
    bottom = int(max(p[1] for p in points))
    edges = list(zip(points, points[1:] + points[:1]))
    for y in range(top, bottom + 1):
        hits = sorted(ax + (y - ay) * (bx - ax) / (by - ay)
                      for (ax, ay), (bx, by) in edges
                      if ay <= y < by or by <= y < ay)
        for lo, hi in zip(hits[::2], hits[1::2]):
            for x in range(int(lo), int(hi) + 1):
                blend(x, y, rgb, a)


def cafe():
    for y in range(SIZE):
        f = y / SIZE
        row = bytes((round(255 - 18 * f), round(233 - 52 * f),
                     round(205 - 62 * f)))
        BUF[y * SIZE * 3:(y + 1) * SIZE * 3] = row * SIZE
    # Round dawn window, upper right, with a low sun.
    ball(806, 208, 148, (255, 248, 226))
    ball(806, 208, 128, (191, 224, 226))
    ball(764, 252, 44, (255, 204, 104))
    bar(806, 84, 806, 332, 12, (255, 248, 226))
    bar(682, 208, 930, 208, 12, (255, 248, 226))
    # Pendant lamp over the owl, still on because it is that early.
    bar(196, 0, 196, 118, 8, (96, 74, 66))
    shape([(128, 196), (264, 196), (222, 112), (170, 112)], (74, 140, 142))
    ball(196, 208, 30, (255, 214, 130))
    ball(196, 208, 62, (255, 214, 130), 0.22)
    # Menu board with chalk squiggles, no readable clutter.
    box(56, 300, 238, 470, 16, (88, 70, 60))
    box(72, 316, 222, 454, 10, (70, 86, 80))
    for i, width in enumerate((104, 76, 118, 62)):
        bar(94, 352 + 28 * i, 94 + width, 352 + 28 * i, 8,
            (240, 238, 220), 0.75)
    # Counter.
    shape([(0, 772), (1024, 744), (1024, 1024), (0, 1024)], (150, 92, 60))
    shape([(0, 772), (1024, 744), (1024, 790), (0, 822)], (190, 124, 78))
    for x in range(90, 1024, 170):
        bar(x, 842, x - 30, 1014, 5, (130, 76, 48), 0.5)


def owl():
    brown, dark = (146, 102, 72), (112, 74, 52)
    cream = (252, 238, 214)
    # Feet on the counter, then the round little body.
    for cx in (330, 452):
        for toe in (-26, 0, 26):
            bar(cx, 792, cx + toe, 820, 13, (238, 152, 72))
    oval(392, 560, 196, 252, dark)
    oval(392, 548, 184, 240, brown)
    # Ear tufts, one bent right over with tiredness.
    shape([(252, 372), (282, 252), (340, 338)], dark)
    shape([(520, 352), (586, 286), (548, 402)], dark)
    shape([(268, 356), (288, 288), (322, 342)], brown)
    # Face: two cream discs making the owl heart-mask.
    ball(330, 428, 86, cream)
    ball(456, 428, 86, cream)
    oval(393, 486, 92, 74, cream)
    # Left eye half-shut under a heavy lid; right eye wide, watching
    # the pour. That mismatch is the character.
    oval(332, 436, 34, 38, (52, 40, 36))
    ball(343, 450, 10, (255, 255, 255))
    oval(332, 404, 43, 27, brown)
    for t in range(13):
        a = math.pi * t / 12
        ball(332 - 40 * math.cos(a), 426 + 13 * math.sin(a), 6, dark)
    oval(458, 430, 40, 46, (255, 252, 244))
    ball(472, 444, 21, (52, 40, 36))
    ball(479, 436, 7, (255, 255, 255))
    bar(424, 376, 486, 366, 11, dark)   # raised brow, concentrating
    bar(300, 382, 356, 390, 10, dark)   # sleepy brow
    # Tiny beak, open a crack in concentration.
    shape([(374, 478), (414, 478), (394, 512)], (238, 152, 72))
    shape([(382, 492), (406, 492), (394, 512)], (214, 116, 58))
    oval(292, 492, 30, 16, (244, 150, 138), 0.7)
    oval(500, 492, 30, 16, (244, 150, 138), 0.7)
    # Ruffled chest feathers: short scallop strokes.
    for row, y in enumerate((548, 584, 620)):
        for x in range(300 + 22 * (row % 2), 500, 46):
            bar(x, y, x + 24, y + 12, 7, dark, 0.55)
    # Apron over the belly, with a pocket and a stitched heart.
    shape([(306, 600), (480, 600), (522, 812), (264, 812)], (84, 156, 150))
    shape([(306, 600), (480, 600), (490, 656), (296, 656)], (104, 176, 168))
    bar(282, 668, 504, 668, 9, (70, 136, 132))
    shape([(264, 660), (214, 632), (226, 692)], (84, 156, 150))
    shape([(264, 660), (220, 700), (262, 712)], (70, 136, 132))
    box(356, 716, 434, 786, 14, (70, 136, 132))
    ball(382, 682, 15, (255, 240, 220))
    ball(410, 682, 15, (255, 240, 220))
    shape([(368, 688), (424, 688), (396, 724)], (255, 240, 220))
    # Left wing hangs limp; right wing reaches out with the pitcher.
    oval(232, 624, 52, 128, dark)
    oval(240, 616, 40, 112, brown)
    for y in (560, 606, 652):
        bar(216, y, 262, y + 26, 8, dark, 0.6)
    bar(520, 612, 648, 520, 74, dark)
    bar(520, 612, 648, 520, 54, brown)
    # Drifting Z's, growing as they float away.
    for cx, cy, s, a in [(574, 300, 20, 0.85), (626, 238, 28, 0.65),
                         (692, 162, 38, 0.45)]:
        bar(cx - s, cy - s, cx + s, cy - s, 10, (122, 104, 168), a)
        bar(cx + s, cy - s, cx - s, cy + s, 10, (122, 104, 168), a)
        bar(cx - s, cy + s, cx + s, cy + s, 10, (122, 104, 168), a)


def pitcher_and_mug():
    # Steel milk pitcher, tipped well past careful.
    shape([(648, 452), (792, 500), (756, 640), (636, 596)], (196, 204, 210))
    shape([(648, 452), (792, 500), (780, 548), (642, 502)], (226, 232, 236))
    shape([(648, 452), (606, 500), (650, 520)], (176, 186, 194))  # spout
    for t in range(13):  # handle arc
        a0 = -1.2 + 2.4 * t / 12
        ball(788 + 44 * math.sin(a0), 566 - 58 * math.cos(a0), 11,
             (150, 160, 168))
    oval(716, 492, 62, 20, (255, 252, 246))  # milk surface, sloshing
    for dx, dy in [(0, 0), (16, 26), (30, 52)]:  # wing feathers gripping
        bar(632 + dx, 516 + dy, 664 + dx, 540 + dy, 17, (112, 74, 52))
    # The pour: one thin white stream into the mug.
    shape([(618, 512), (636, 518), (700, 700), (684, 704)],
          (255, 252, 246))
    for x, y, r in [(664, 690, 7), (716, 696, 6), (692, 668, 5)]:
        ball(x, y, r, (255, 252, 246))
    # Big coral mug in the foreground; the art must read at a glance.
    oval(716, 902, 238, 40, (238, 222, 200))          # saucer
    oval(716, 892, 238, 40, (252, 244, 228))
    shape([(540, 706), (892, 706), (856, 902), (576, 902)], (224, 96, 82))
    shape([(540, 706), (640, 706), (620, 902), (576, 902)], (238, 122, 104))
    for t in range(17):  # mug handle
        a0 = -1.35 + 2.7 * t / 16
        ball(884 + 62 * math.sin(a0), 802 - 82 * math.cos(a0), 20,
             (224, 96, 82))
    oval(716, 706, 178, 80, (252, 244, 228))          # rim, seen from above
    oval(716, 706, 160, 68, (110, 66, 42))            # coffee
    oval(716, 700, 148, 60, (128, 80, 50))
    # The crooked heart: one huge lobe, one apologetic nub, bent tip.
    cream = (255, 246, 230)
    shape([(606, 694), (788, 702), (662, 762)], cream)
    oval(660, 686, 56, 38, cream)
    oval(754, 698, 31, 24, cream)
    oval(662, 762, 17, 10, cream)
    oval(652, 678, 34, 20, (255, 252, 242))
    # A croissant on a side plate, untouched: the owl is working.
    oval(150, 902, 128, 30, (252, 244, 228))
    oval(150, 876, 92, 38, (216, 146, 78))
    oval(96, 884, 40, 28, (196, 122, 60))
    oval(204, 884, 40, 28, (196, 122, 60))
    for x in (118, 150, 182):
        bar(x, 850, x - 8, 896, 8, (170, 100, 48), 0.7)


def save_png(path):
    lines = [b"\x00" + bytes(BUF[y * SIZE * 3:(y + 1) * SIZE * 3])
             for y in range(SIZE)]

    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF))

    data = b"".join([
        b"\x89PNG\r\n\x1a\n",
        chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)),
        chunk(b"IDAT", zlib.compress(b"".join(lines), 9)),
        chunk(b"IEND", b""),
    ])
    assert len(data) <= 1048576, len(data)
    with open(path, "wb") as out:
        out.write(data)
    return len(data)


def main():
    cafe()
    owl()
    pitcher_and_mug()
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    print("entry.png 1024x1024", save_png(os.path.join(folder, "entry.png")),
          "bytes")


if __name__ == "__main__":
    main()
