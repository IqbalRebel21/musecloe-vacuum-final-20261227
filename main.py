#!/usr/bin/env python3
"""Wordless Standoff: a round robot vacuum and one stubborn sock face off
in a western high-noon duel on a living-room rug. Stdlib only: the picture
is rasterised by hand (supersampled spans) and written as a PNG."""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024 * S

INK = (40, 30, 27)
WALL_A = (252, 219, 170)
WALL_B = (243, 192, 141)
FLOOR = (171, 110, 64)
FLOOR_D = (146, 90, 50)
RUG_RED = (176, 50, 43)
RUG_IN = (240, 208, 162)
RUG_TEAL = (35, 116, 120)
TEAL = (20, 130, 143)
TEAL_L = (72, 184, 197)
TEAL_XL = (120, 212, 220)
TEAL_D = (14, 76, 92)
BUMPER = (34, 40, 50)
CREAM = (252, 246, 232)
SOCK_RED = (206, 54, 49)
HAT = (150, 94, 48)
HAT_D = (112, 66, 32)
SUN = (255, 205, 64)
RAY = (255, 233, 178)
DUST = (232, 216, 192)
SHADOW = (206, 168, 126)
WHITE = (255, 255, 255)
SWEAT = (90, 180, 235)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def span(self, y, x0, x1, c):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0))
        x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0 * S), int(y1 * S) + 1):
            self.span(y, x0 * S, x1 * S, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            t = (yy / S - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, (cx - dx) * S, (cx + dx) * S, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
            y = yy / S
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, xs[i] * S, xs[i + 1] * S, c)

    def rot_ellipse(self, cx, cy, rx, ry, deg, c):
        a = math.radians(deg)
        pts = []
        for i in range(56):
            t = 2 * math.pi * i / 56
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * math.cos(a) - ey * math.sin(a),
                        cy + ex * math.sin(a) + ey * math.cos(a)))
        self.poly(pts, c)

    def line(self, x0, y0, x1, y1, w, c):
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln * w / 2, dx / ln * w / 2
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                   (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], c)
        self.ellipse(x0, y0, w / 2, w / 2, c)
        self.ellipse(x1, y1, w / 2, w / 2, c)

    def path(self, pts, w, c, closed=False):
        seq = list(pts) + ([pts[0]] if closed else [])
        for i in range(len(seq) - 1):
            self.line(seq[i][0], seq[i][1], seq[i + 1][0], seq[i + 1][1], w, c)

    def arc(self, cx, cy, rx, ry, a0, a1, w, c):
        steps = max(12, int(abs(a1 - a0) * 40))
        prev = None
        for i in range(steps + 1):
            t = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], w, c)
            prev = p


def cowboy_hat(cv, cx, cy, scale, tilt):
    # brim
    cv.rot_ellipse(cx, cy, 148 * scale, 40 * scale, tilt, INK)
    cv.rot_ellipse(cx, cy - 4 * scale, 140 * scale, 34 * scale, tilt, HAT)
    # crown dome
    a = math.radians(tilt)
    pts = []
    for i in range(25):
        t = math.pi * i / 24
        ex, ey = 82 * scale * math.cos(t), -86 * scale * math.sin(t)
        pts.append((cx + ex * math.cos(a) - ey * math.sin(a),
                    cy - 6 * scale + ex * math.sin(a) + ey * math.cos(a)))
    cv.poly(pts, INK)
    pts2 = [(cx + (x - cx) * 0.92, cy - 8 * scale + (y - cy) * 0.92)
            for x, y in pts]
    cv.poly(pts2, HAT)
    # hat band
    band = []
    for i in range(25):
        t = math.pi * i / 24
        ex, ey = 84 * scale * math.cos(t), -20 * scale * math.sin(t)
        band.append((cx + ex * math.cos(a) - ey * math.sin(a),
                     cy - 4 * scale + ex * math.sin(a) + ey * math.cos(a)))
    cv.path(band, 15 * scale, HAT_D)
    # crown dent highlight
    cv.arc(cx, cy - 52 * scale, 40 * scale, 16 * scale, 200, 340,
           7 * scale, HAT_D)


def angry_eye(cv, cx, cy, rx, ry, look):
    cv.ellipse(cx, cy, rx + 5, ry + 5, INK)
    cv.ellipse(cx, cy, rx, ry, WHITE)
    cv.ellipse(cx + look, cy + 4, rx * 0.42, ry * 0.48, INK)
    cv.ellipse(cx + look + rx * 0.16, cy - ry * 0.18,
               rx * 0.14, ry * 0.14, WHITE)


def gritted_mouth(cv, cx, cy, w, h):
    cv.rect(cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4, INK)
    cv.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, WHITE)
    for i in range(-1, 2):
        cv.line(cx + i * w / 4, cy - h / 2, cx + i * w / 4, cy + h / 2, 4, INK)
    cv.line(cx - w / 2, cy, cx + w / 2, cy, 4, INK)


def sweat(cv, x, y, s):
    pts = [(x, y - 26 * s)]
    for i in range(17):
        t = math.pi * i / 16
        pts.append((x - 15 * s * math.sin(t), y + 8 * s - 20 * s * math.cos(t)))
    for i in range(17):
        t = math.pi * i / 16
        pts.append((x + 15 * s * math.sin(t), y + 8 * s + 20 * s * math.cos(t)))
    cv.poly(pts, INK)
    cv.poly([(x + (px - x) * 0.78, y + (py - y) * 0.78) for px, py in pts],
            SWEAT)
    cv.ellipse(x - 5 * s, y + 6 * s, 4 * s, 7 * s, WHITE)


def dust_puff(cv, cx, cy, r):
    for dx, dy, rr in [(-0.7, 0.15, 0.62), (0, -0.25, 0.8), (0.7, 0.15, 0.62),
                       (-0.35, 0.35, 0.55), (0.4, 0.35, 0.55)]:
        cv.ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.78, DUST)
    cv.arc(cx, cy, r * 0.95, r * 0.62, 25, 155, 5, (205, 186, 158))


def draw():
    cv = Canvas()
    # ---- room: wall gradient, floor planks, baseboard
    for y in range(0, 548):
        t = y / 548
        c = tuple(int(WALL_A[i] + (WALL_B[i] - WALL_A[i]) * t)
                  for i in range(3))
        cv.rect(0, y, 1024, y + 1, c)
    cv.rect(0, 548, 1024, 1024, FLOOR)
    for i, y in enumerate(range(600, 1024, 62)):
        cv.rect(0, y, 1024, y + 5, FLOOR_D)
        for x in range((i % 3) * 170, 1024, 340):
            cv.rect(x, y - 57, x + 5, y, FLOOR_D)
    cv.rect(0, 534, 1024, 552, (255, 244, 224))
    cv.rect(0, 548, 1024, 554, INK)

    # ---- window with high-noon sun, centre top
    cv.rect(402, 46, 622, 316, INK)
    cv.rect(416, 60, 608, 302, (168, 224, 245))
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        cv.line(512 + 62 * math.cos(a), 158 + 62 * math.sin(a),
                512 + 84 * math.cos(a), 158 + 84 * math.sin(a), 9, SUN)
    cv.ellipse(512, 158, 56, 56, INK)
    cv.ellipse(512, 158, 50, 50, SUN)
    cv.ellipse(496, 142, 15, 11, (255, 232, 150))
    cv.poly([(416, 302), (480, 238), (545, 302)], (120, 190, 120))
    cv.poly([(500, 302), (562, 246), (608, 302)], (96, 168, 104))
    cv.rect(505, 60, 519, 302, INK)
    cv.rect(416, 176, 608, 188, INK)
    # curtains
    for x0, flip in [(356, 1), (622, -1)]:
        pts = [(x0, 36), (x0 + 52 * flip, 36), (x0 + 40 * flip, 200),
               (x0 + 54 * flip, 330), (x0 + 6 * flip, 330),
               (x0 + 16 * flip, 190)]
        cv.poly(pts, INK)
        cv.poly([(x + 5 * flip, y) for x, y in pts], SOCK_RED)
    cv.line(340, 34, 684, 34, 10, INK)

    # sun rays pooling on the rug between the rivals
    cv.poly([(430, 316), (594, 316), (720, 800), (310, 800)], RAY)
    cv.ellipse(512, 790, 250, 62, RAY)

    # picture frames (no text) and a floor lamp / plant at the edges
    for fx, fy in [(120, 120), (800, 110)]:
        cv.rect(fx, fy, fx + 150, fy + 112, INK)
        cv.rect(fx + 10, fy + 10, fx + 140, fy + 102, (190, 226, 238))
        cv.ellipse(fx + 108, fy + 38, 18, 18, SUN)
        cv.poly([(fx + 10, fy + 102), (fx + 62, fy + 52),
                 (fx + 104, fy + 102)], (110, 176, 112))
        cv.poly([(fx + 70, fy + 102), (fx + 112, fy + 62),
                 (fx + 140, fy + 102)], (88, 152, 96))
    cv.line(64, 300, 64, 560, 10, INK)
    cv.poly([(24, 300), (104, 300), (88, 222), (40, 222)], INK)
    cv.poly([(30, 294), (98, 294), (84, 228), (44, 228)], (255, 214, 130))
    cv.ellipse(64, 566, 42, 12, INK)
    cv.poly([(930, 560), (1004, 560), (990, 640), (944, 640)], INK)
    cv.poly([(938, 566), (996, 566), (984, 632), (950, 632)], (196, 96, 58))
    for ang, ln in [(-70, 120), (-40, 150), (-8, 165), (24, 140), (55, 110)]:
        a = math.radians(ang - 90)
        ex, ey = 967 + ln * math.cos(a), 560 + ln * math.sin(a)
        cv.line(967, 560, ex, ey, 9, (52, 132, 70))
        cv.rot_ellipse(ex, ey, 34, 15, ang, (66, 158, 84))

    # ---- big rug
    cv.ellipse(512, 782, 486, 205, INK)
    cv.ellipse(512, 778, 478, 198, RUG_RED)
    cv.ellipse(512, 778, 428, 168, RUG_IN)
    cv.ellipse(512, 778, 380, 140, RUG_RED)
    cv.ellipse(512, 778, 348, 124, RUG_IN)
    for i in range(14):
        t = 2 * math.pi * i / 14
        x, y = 512 + 404 * math.cos(t), 778 + 154 * math.sin(t)
        cv.poly([(x, y - 17), (x + 15, y), (x, y + 17), (x - 15, y)], RUG_TEAL)
    cv.ellipse(512, 792, 262, 66, RAY)          # noon light pool

    # shadows
    cv.ellipse(278, 828, 238, 40, SHADOW)
    cv.ellipse(752, 812, 196, 36, SHADOW)

    dust_puff(cv, 120, 800, 52)
    dust_puff(cv, 880, 786, 48)

    # ================= ROBOT VACUUM (left, huge) =================
    vx, vy = 272, 652
    # spinning side brush, far side
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        cv.line(88, 742, 88 + 52 * math.cos(a), 742 + 30 * math.sin(a),
                11, INK)
        cv.line(88, 742, 88 + 48 * math.cos(a), 742 + 27 * math.sin(a),
                6, SUN)
    cv.ellipse(88, 742, 17, 13, INK)
    # body disc
    cv.ellipse(vx, vy, 232, 168, INK)
    cv.ellipse(vx, vy - 6, 224, 160, TEAL)
    cv.ellipse(vx, vy - 52, 192, 112, TEAL_L)          # top dome
    cv.ellipse(vx - 6, vy - 66, 132, 74, TEAL_XL)      # top panel
    cv.ellipse(vx - 52, vy - 92, 58, 26, (190, 238, 244))   # shine
    # front bumper crescent
    cv.arc(vx, vy + 6, 208, 146, 18, 162, 34, BUMPER)
    cv.arc(vx, vy + 6, 208, 146, 30, 150, 8, (92, 104, 122))
    # sensor eyes strip on the bumper (robot tell)
    for sx in (150, 205, 340, 395):
        cv.ellipse(sx, vy + 128 - abs(sx - vx) * 0.16, 13, 9, (255, 90, 80))
    # lidar turret with a red eye, clear of the hat on the left deck
    cv.rect(104, 478, 176, 532, INK)
    cv.rect(112, 485, 168, 526, TEAL_D)
    cv.ellipse(140, 480, 40, 16, INK)
    cv.ellipse(140, 478, 34, 13, TEAL_L)
    cv.ellipse(140, 506, 16, 16, INK)
    cv.ellipse(140, 506, 11, 11, (255, 70, 60))
    cv.ellipse(136, 502, 4, 4, WHITE)
    # top buttons
    cv.ellipse(vx + 62, vy - 104, 15, 11, INK)
    cv.ellipse(vx + 62, vy - 105, 11, 8, SUN)
    cv.ellipse(vx + 102, vy - 88, 12, 9, INK)
    cv.ellipse(vx + 102, vy - 89, 8, 6, SOCK_RED)
    # face: narrowed eyes glaring right, gritted teeth
    angry_eye(cv, 318, 622, 33, 40, 15)
    angry_eye(cv, 402, 622, 33, 40, 15)
    cv.line(278, 566, 348, 592, 15, INK)        # brows slanting down-in
    cv.line(442, 566, 372, 592, 15, INK)
    gritted_mouth(cv, 360, 700, 86, 34)
    # disc seam: the flat top deck of the robot, seen at an angle
    cv.arc(vx, vy - 58, 196, 104, 195, 345, 7, TEAL_D)
    cv.arc(vx - 6, vy - 66, 132, 74, 200, 340, 5, TEAL)
    # little drive wheels peeking under the disc
    for wx in (150, 398):
        cv.ellipse(wx, vy + 160, 30, 19, INK)
        cv.ellipse(wx, vy + 160, 19, 11, BUMPER)
        cv.ellipse(wx, vy + 160, 7, 5, (150, 160, 175))
    # bristle "gunslinger hand" hovering at its side, fingers twitching
    cv.line(468, 726, 524, 672, 30, INK)
    cv.line(468, 726, 524, 672, 19, TEAL_D)
    cv.ellipse(532, 664, 24, 24, INK)
    cv.ellipse(532, 664, 18, 18, TEAL)
    for ex, ey in [(586, 606), (598, 640), (600, 678), (588, 714),
                   (562, 738)]:
        cv.line(538, 664, ex, ey, 13, INK)
        cv.line(538, 664, ex, ey, 7, SUN)
    # cowboy hat, tilted low over the glare
    cowboy_hat(cv, 338, 486, 1.0, -7)
    sweat(cv, 96, 436, 1.0)
    sweat(cv, 498, 462, 0.8)

    # ================= STUBBORN SOCK (right, huge) =================
    sock = [(700, 270), (762, 254), (822, 260), (838, 342), (843, 472),
            (841, 592), (849, 666), (839, 730), (801, 764), (702, 780),
            (622, 777), (579, 761), (563, 723), (576, 686), (611, 663),
            (666, 633), (693, 586), (689, 472), (691, 362)]
    cv.poly(sock, CREAM)
    # stripes down the leg (inset so they stay inside the outline)
    cv.rect(694, 306, 838, 338, SOCK_RED)
    cv.rect(693, 352, 840, 376, RUG_TEAL)
    cv.rect(692, 566, 841, 592, SOCK_RED)
    # cuff with ribs
    cv.rect(693, 256, 836, 300, SOCK_RED)
    for x in range(712, 830, 22):
        cv.line(x, 260, x, 296, 6, (168, 38, 34))
    # heel patch and toe cap, kept to the back and tip of the foot
    cv.ellipse(812, 712, 30, 46, SOCK_RED)
    cv.ellipse(588, 722, 24, 40, SOCK_RED)
    cv.arc(812, 712, 30, 46, 90, 270, 6, (168, 38, 34))
    cv.arc(588, 722, 24, 40, 270, 90, 6, (168, 38, 34))
    # shading down the back edge
    cv.path([(822, 300), (836, 470), (834, 600)], 16, (238, 226, 204))
    cv.path(sock, 11, INK, closed=True)
    # arms akimbo, hands on hips: not moving an inch
    cv.path([(694, 512), (638, 574), (702, 624)], 17, INK)
    cv.path([(694, 512), (638, 574), (702, 624)], 9, CREAM)
    cv.path([(840, 512), (898, 570), (834, 626)], 17, INK)
    cv.path([(840, 512), (898, 570), (834, 626)], 9, CREAM)
    cv.ellipse(704, 626, 19, 19, INK)
    cv.ellipse(704, 626, 13, 13, CREAM)
    cv.ellipse(832, 628, 19, 19, INK)
    cv.ellipse(832, 628, 13, 13, CREAM)
    # face: eyes glaring left-down at the vacuum
    angry_eye(cv, 728, 438, 30, 38, -14)
    angry_eye(cv, 802, 438, 30, 38, -14)
    cv.line(692, 384, 756, 408, 14, INK)
    cv.line(838, 384, 774, 408, 14, INK)
    gritted_mouth(cv, 765, 512, 78, 32)
    # little cowboy hat of its own, tilted the other way, cuff showing
    cowboy_hat(cv, 764, 230, 0.72, 8)
    sweat(cv, 646, 372, 0.9)
    sweat(cv, 888, 420, 0.75)
    # toe tapping: motion arcs at the toe
    cv.arc(566, 716, 44, 58, 130, 230, 7, INK)
    cv.arc(566, 716, 66, 82, 140, 220, 6, INK)

    # ---- dust-bunny tumbleweed rolling between them
    bx, by = 516, 752
    cv.ellipse(bx, by + 42, 52, 12, SHADOW)
    for r, a0, a1 in [(46, 0, 360), (36, 30, 330), (27, 90, 420)]:
        cv.arc(bx, by, r, r * 0.9, a0, a1, 7, (150, 128, 104))
    for ang in range(0, 360, 36):
        a = math.radians(ang)
        cv.line(bx, by, bx + 50 * math.cos(a), by + 45 * math.sin(a),
                5, (172, 150, 124))
    cv.ellipse(bx - 14, by - 6, 9, 11, WHITE)
    cv.ellipse(bx + 14, by - 6, 9, 11, WHITE)
    cv.ellipse(bx - 18, by - 4, 4, 5, INK)
    cv.ellipse(bx + 18, by - 4, 4, 5, INK)
    dust_puff(cv, 446, 786, 40)
    dust_puff(cv, 596, 792, 36)

    # tension spark where the glares cross, between the two faces
    sx, sy = 518, 532
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        cv.line(sx + 10 * math.cos(a), sy + 10 * math.sin(a),
                sx + 26 * math.cos(a), sy + 26 * math.sin(a), 6, SUN)
    cv.ellipse(sx, sy, 10, 10, SUN)
    return cv


def write_png(cv, path):
    # box-downsample the supersampled canvas to 1024x1024
    out = bytearray(1024 * 1024 * 3)
    src = cv.px
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            out[j + 1] = (src[i0 + 1] + src[i0 + 4] + src[i1 + 1]
                          + src[i1 + 4]) >> 2
            out[j + 2] = (src[i0 + 2] + src[i0 + 5] + src[i1 + 2]
                          + src[i1 + 5]) >> 2
    raw = b"".join(b"\x00" + bytes(out[y * 3072:(y + 1) * 3072])
                   for y in range(1024))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    cv = draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        write_png(cv, os.path.join(out_dir, "entry.png"))
    except OSError:
        write_png(cv, "entry.png")


if __name__ == "__main__":
    main()
