#!/usr/bin/env python3
"""news-image-20261128: front page summing up Saturday 28 November 2026.

Stdlib-only Python. Draws a 1024x1024 PNG front page with a single-stroke
vector font of my own design (every letter is drawn from line segments,
never from a bitmap or a system font). Thirteen featured stories, each with
its own drawn scene and a REPORTED / CLAIM / ONGOING badge; a numbers band;
a day-in-order strip; 25 more stories; a world map whose pins are numbered
to match the featured stories; a DATE CHECK strip for stories that are NOT
from 28 November.

Facts checked against the day's wires on 29 Nov 2026 (Reuters/AP/AFP/BBC
as carried that day): Kunar school blast kills 7 students, wounds up to 99;
Russia claims 1,246 Ukrainian drones downed overnight (claim, unverified);
Saudi downs Houthi missile over Riyadh, third weapon in 72 hours; Israeli
strike kills 2 MSF staff in Gaza, charity toll 17; Liberals win Victoria
landslide, Jess Wilson first elected female premier; Taiwan votes locally
as China sends 33 warplanes and 8 warships; Germany passes record 556bn
euro budget 317-260; Mackenzie guilty over 123 cult deaths; Myanmar school
airstrike kills 30+; Peru helicopter crash kills 8; Netanyahu offers unity
deal to Eisenkot; Spain votes Sunday; US disables ship in Gulf of Oman.
NOT 28 Nov (DATE CHECK): Kuwait strike 27 Nov, EU summit 27 Nov,
Thanksgiving storms 27 Nov, Argentina vote 26 Nov, Jazan 26 Nov, Cairo
tanker fire 26 Nov, Hasina return announced 24 Nov.

Deterministic: no network, no clock, no randomness. Running it twice
writes identical bytes. Writes only to MAKEFUN_OUTPUT_DIR (default
/output).

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   ->  out/entry.png
"""
import hashlib
import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (18, 18, 20)
RED = (178, 34, 28)
NAVY = (24, 42, 78)
BLUE = (24, 62, 110)
GREY = (105, 105, 100)
LIGHT = (232, 226, 210)
DARK = (40, 40, 44)
GOLD = (176, 132, 30)
ORANGE = (224, 110, 30)
GREEN = (34, 120, 60)
AMBER = (176, 120, 20)
SKY = (58, 88, 130)
SKY_L = (150, 190, 220)
SAND = (222, 200, 150)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)
for _i in range(W * H):
    px[3 * _i] = PAPER[0]
    px[3 * _i + 1] = PAPER[1]
    px[3 * _i + 2] = PAPER[2]

CLIP = None


def put(x, y, c):
    if CLIP is not None:
        cx0, cy0, cx1, cy1 = CLIP
        if not (cx0 <= x < cx1 and cy0 <= y < cy1):
            return
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        px[o] = c[0]
        px[o + 1] = c[1]
        px[o + 2] = c[2]


def fill_rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        for xx in range(x0, x1):
            px[o] = c[0]
            px[o + 1] = c[1]
            px[o + 2] = c[2]
            o += 3


def disc(cx, cy, r, c):
    r = int(r)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + r:
                put(cx + dx, cy + dy, c)


def line(x0, y0, x1, y1, w, c):
    """Thick line: stamp discs along the segment."""
    x0 = int(round(x0))
    y0 = int(round(y0))
    x1 = int(round(x1))
    y1 = int(round(y1))
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    r = max(0, (w - 1) / 2.0)
    for i in range(steps + 1):
        t = i / steps
        disc(int(round(x0 + dx * t)), int(round(y0 + dy * t)), r, c)


def polyline(pts, w, c):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], w, c)


def polygon(pts, c):
    """Scanline fill of a simple polygon."""
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                put(x, y, c)


def circle_outline(cx, cy, r, w, c):
    prev = None
    for d in range(0, 361, 4):
        a = math.radians(d)
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev is not None:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def frame_rect(x, y, w, h, c, t=1):
    fill_rect(x, y, w, t, c)
    fill_rect(x, y + h - t, w, t, c)
    fill_rect(x, y, t, h, c)
    fill_rect(x + w - t, y, t, h, c)


# ------------------------------------------------- vector font (own design)
# Glyphs on a 10-wide x 14-tall grid (baseline y=12). Each glyph: (advance,
# [stroke, ...]); each stroke is a flat [x, y, x, y, ...] polyline.
def _g(adv, *strokes):
    return (adv, [[(s[i], s[i + 1]) for i in range(0, len(s), 2)] for s in strokes])


FONT = {
    'A': _g(11, [0, 12, 5, 0, 10, 12], [2, 8, 8, 8]),
    'B': _g(11, [0, 12, 0, 0, 6, 0, 8, 2, 8, 4, 6, 6, 0, 6],
            [6, 6, 8, 8, 8, 10, 6, 12, 0, 12]),
    'C': _g(11, [9, 2, 7, 0, 2, 0, 0, 3, 0, 9, 2, 12, 7, 12, 9, 10]),
    'D': _g(11, [0, 12, 0, 0, 6, 0, 9, 3, 9, 9, 6, 12, 0, 12]),
    'E': _g(11, [9, 0, 0, 0, 0, 12, 9, 12], [0, 6, 6, 6]),
    'F': _g(11, [0, 12, 0, 0, 9, 0], [0, 6, 6, 6]),
    'G': _g(11, [9, 2, 7, 0, 2, 0, 0, 3, 0, 9, 2, 12, 7, 12, 9, 10, 9, 6, 5, 6]),
    'H': _g(11, [0, 0, 0, 12], [10, 0, 10, 12], [0, 6, 10, 6]),
    'I': _g(6, [3, 0, 3, 12]),
    'J': _g(10, [8, 0, 8, 9, 6, 12, 2, 12, 0, 10]),
    'K': _g(11, [0, 0, 0, 12], [9, 0, 1, 6], [2, 5, 9, 12]),
    'L': _g(11, [0, 0, 0, 12, 9, 12]),
    'M': _g(13, [0, 12, 0, 0, 6, 7, 11, 0, 11, 12]),
    'N': _g(11, [0, 12, 0, 0, 10, 12, 10, 0]),
    'O': _g(11, [2, 0, 8, 0, 10, 3, 10, 9, 8, 12, 2, 12, 0, 9, 0, 3, 2, 0]),
    'P': _g(11, [0, 12, 0, 0, 7, 0, 9, 2, 9, 5, 7, 6, 0, 6]),
    'Q': _g(12, [2, 0, 8, 0, 10, 3, 10, 9, 8, 12, 2, 12, 0, 9, 0, 3, 2, 0],
            [6, 8, 11, 12]),
    'R': _g(11, [0, 12, 0, 0, 7, 0, 9, 2, 9, 5, 7, 6, 0, 6], [5, 6, 10, 12]),
    'S': _g(11, [8, 1, 6, 0, 2, 0, 0, 2, 0, 5, 2, 6, 6, 6, 9, 7, 9, 10,
            7, 12, 3, 12, 1, 11]),
    'T': _g(11, [0, 0, 10, 0], [5, 0, 5, 12]),
    'U': _g(11, [0, 0, 0, 9, 2, 12, 8, 12, 10, 9, 10, 0]),
    'V': _g(11, [0, 0, 5, 12, 10, 0]),
    'W': _g(13, [0, 0, 2, 12, 6, 5, 9, 12, 12, 0]),
    'X': _g(11, [0, 0, 10, 12], [10, 0, 0, 12]),
    'Y': _g(11, [0, 0, 5, 6, 10, 0], [5, 6, 5, 12]),
    'Z': _g(11, [0, 0, 10, 0, 0, 12, 10, 12]),
    '0': _g(11, [2, 0, 8, 0, 10, 3, 10, 9, 8, 12, 2, 12, 0, 9, 0, 3, 2, 0],
            [3, 10, 7, 2]),
    '1': _g(11, [2, 4, 5, 0, 5, 12], [2, 12, 8, 12]),
    '2': _g(11, [1, 1, 4, 0, 7, 1, 8, 3, 8, 5, 0, 12, 9, 12]),
    '3': _g(11, [1, 1, 4, 0, 7, 1, 8, 3, 8, 5, 5, 6],
            [5, 6, 8, 7, 8, 10, 7, 12, 3, 12, 1, 11]),
    '4': _g(11, [7, 0, 7, 12], [8, 0, 1, 8, 7, 8]),
    '5': _g(11, [9, 0, 0, 0, 0, 6, 6, 6, 8, 8, 8, 10, 6, 12, 2, 12, 0, 10]),
    '6': _g(11, [8, 0, 6, 0, 2, 2, 0, 5, 0, 9, 2, 12, 7, 12, 9, 10, 9, 7,
            7, 5, 2, 5]),
    '7': _g(11, [0, 0, 9, 0, 4, 12]),
    '8': _g(11, [3, 0, 6, 0, 8, 2, 8, 5, 6, 6, 3, 6, 1, 8, 1, 10, 3, 12,
            6, 12, 8, 10, 8, 8, 6, 6]),
    '9': _g(11, [2, 0, 7, 0, 9, 2, 9, 6, 7, 8, 2, 8, 0, 6, 0, 3, 2, 0],
            [8, 7, 9, 10, 7, 12, 3, 12]),
    '.': _g(6, [2, 11, 2, 12]),
    ',': _g(6, [2, 11, 2, 12, 1, 13]),
    ':': _g(6, [2, 4, 2, 5], [2, 10, 2, 11]),
    ';': _g(6, [2, 4, 2, 5], [2, 10, 2, 11, 1, 13]),
    "'": _g(6, [2, 0, 3, 3]),
    '-': _g(10, [1, 6, 8, 6]),
    '/': _g(10, [8, 0, 1, 12]),
    '(': _g(7, [5, 0, 2, 3, 2, 9, 5, 12]),
    ')': _g(7, [1, 0, 4, 3, 4, 9, 1, 12]),
    '%': _g(12, [8, 0, 1, 12], [2, 2, 4, 2, 4, 4, 2, 4],
            [7, 8, 9, 8, 9, 10, 7, 10]),
    '$': _g(11, [8, 1, 6, 0, 2, 0, 0, 2, 0, 5, 2, 6, 6, 6, 9, 7, 9, 10,
            7, 12, 3, 12, 1, 11], [5, 0, 5, 12]),
    '+': _g(11, [1, 6, 8, 6], [4, 2, 4, 10]),
    '=': _g(11, [1, 4, 8, 4], [1, 8, 8, 8]),
    '?': _g(11, [2, 1, 5, 0, 7, 1, 8, 3, 8, 5, 6, 6, 4, 6, 4, 8],
            [4, 11, 4, 12]),
    '!': _g(6, [2, 0, 2, 8], [2, 11, 2, 12]),
    '"': _g(9, [2, 0, 2, 3], [5, 0, 5, 3]),
    '&': _g(12, [9, 1, 7, 0, 3, 0, 1, 2, 1, 5, 3, 7, 6, 7, 9, 5, 9, 2],
            [3, 7, 8, 12]),
    '·': _g(6, [2, 5, 3, 5]),
    ' ': _g(6, []),
}


def text_w(s, sc):
    return sum(FONT.get(ch, FONT[' '])[0] for ch in s.upper()) * sc


def draw_text(x, y, s, sc, color, align='l'):
    """Draw text; y is the top of the cap height (glyph grid y=0)."""
    s = s.upper()
    wdt = max(1, int(round(sc))) if sc >= 1 else 1
    if align == 'c':
        x = x - text_w(s, sc) / 2
    elif align == 'r':
        x = x - text_w(s, sc)
    cx = x
    for ch in s:
        adv, strokes = FONT.get(ch, FONT[' '])
        for stroke in strokes:
            pts = [(cx + px_ * sc, y + py_ * sc) for px_, py_ in stroke]
            polyline(pts, wdt, color)
        cx += adv * sc


def wrap(text, sc, maxw):
    """Word-wrap to lines that fit maxw at scale sc."""
    words = text.split()
    lines = []
    cur = ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(trial, sc) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

# ------------------------------------------------------------ drawn scenes
# Each scene draws inside (x, y, w, h). Callers set CLIP to that box.
def _burst(cx, cy, r, c1, c2):
    disc(cx, cy, r, c1)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        line(cx, cy, cx + r * 1.7 * math.cos(a), cy + r * 1.7 * math.sin(a),
             2, c2)


def scene_school(x, y, w, h):
    """Kunar: schoolhouse at dawn, blast starburst, scattered books."""
    fill_rect(x, y, w, h, SKY_L)
    fill_rect(x, y + h * 3 // 4, w, h // 4, SAND)
    fill_rect(x + w // 5, y + h // 3, w * 3 // 5, h // 2, WHITE)
    frame_rect(x + w // 5, y + h // 3, w * 3 // 5, h // 2, INK, 2)
    polygon([(x + w // 5 - 6, y + h // 3), (x + w // 2, y + h // 8),
             (x + w * 4 // 5 + 6, y + h // 3)], RED)
    for i in range(3):
        fill_rect(x + w // 5 + 8 + i * w // 5, y + h // 2, w // 8, h // 4, SKY)
    _burst(x + w * 4 // 5, y + h // 4, 9, ORANGE, RED)
    disc(x + w // 4, y + h * 5 // 6, 2, INK)
    disc(x + w // 3, y + h * 7 // 8, 2, RED)


def scene_drones(x, y, w, h):
    """Drone battle: night sky, swarm dots, searchlights, flak bursts."""
    fill_rect(x, y, w, h, (14, 20, 44))
    for i in range(9):
        dx = x + w * (0.12 + 0.09 * i)
        dy = y + h * (0.15 + 0.07 * ((i * 7) % 5))
        disc(int(dx), int(dy), 2, WHITE)
        line(dx, dy, dx + 8, dy + 4, 1, GOLD)
    line(x + w // 6, y + h, x + w // 3, y + h // 4, 2, (200, 200, 140))
    line(x + w * 5 // 6, y + h, x + w * 2 // 3, y + h // 5, 2, (200, 200, 140))
    _burst(x + w // 2, y + h // 3, 7, ORANGE, (255, 220, 120))
    _burst(x + w * 3 // 4, y + h * 2 // 3, 5, RED, ORANGE)
    fill_rect(x, y + h * 5 // 6, w, h // 6, (30, 34, 40))


def scene_riyadh(x, y, w, h):
    """Riyadh: tower skyline, interceptor streak, explosion high above."""
    fill_rect(x, y, w, h, (24, 34, 64))
    for i, th in enumerate([0.55, 0.75, 0.5, 0.65]):
        bx = x + w // 8 + i * w // 5
        fill_rect(int(bx), int(y + h * (1 - th)), w // 7, int(h * th), (52, 62, 96))
        for wy in range(2):
            fill_rect(int(bx) + 3, int(y + h * (1 - th)) + 6 + wy * 12, 3, 5, GOLD)
    line(x + w // 2, y + h, x + w // 2 + 14, y + h // 5, 3, WHITE)
    _burst(x + w // 2 + 16, y + h // 5, 8, ORANGE, RED)
    disc(x + w // 4, y + h // 6, 2, WHITE)


def scene_gaza(x, y, w, h):
    """Gaza: clinic with red cross, ambulance, smoke column."""
    fill_rect(x, y, w, h, SKY_L)
    fill_rect(x, y + h * 3 // 4, w, h // 4, (150, 140, 120))
    fill_rect(x + w // 6, y + h // 3, w // 2, h // 2, WHITE)
    frame_rect(x + w // 6, y + h // 3, w // 2, h // 2, INK, 2)
    fill_rect(x + w // 3 - 2, y + h // 3 + 6, 4, 16, RED)
    fill_rect(x + w // 3 - 8, y + h // 3 + 11, 16, 4, RED)
    fill_rect(x + w * 2 // 3, y + h * 2 // 3, w // 5, h // 6, WHITE)
    frame_rect(x + w * 2 // 3, y + h * 2 // 3, w // 5, h // 6, RED, 2)
    disc(x + w * 3 // 4, y + h // 4, 5, (90, 90, 90))
    disc(x + w * 3 // 4 + 4, y + h // 4 - 8, 7, (110, 110, 110))
    disc(x + w * 3 // 4 - 4, y + h // 4 - 14, 5, (130, 130, 130))


def scene_victoria(x, y, w, h):
    """Victoria: ballot box, rising sun, landslide check mark."""
    fill_rect(x, y, w, h, (240, 220, 170))
    disc(x + w * 3 // 4, y + h // 4, 14, GOLD)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        line(x + w * 3 // 4, y + h // 4,
             x + w * 3 // 4 + 22 * math.cos(a), y + h // 4 + 22 * math.sin(a),
             2, GOLD)
    fill_rect(x + w // 6, y + h // 2, w // 3, h // 3, NAVY)
    frame_rect(x + w // 6, y + h // 2, w // 3, h // 3, INK, 2)
    line(x + w // 6 + 4, y + h // 2 - 8, x + w // 6 + w // 6, y + h // 2 - 8, 2, INK)
    polyline([(x + w // 6 + 4, y + h * 2 // 3), (x + w // 4, y + h * 5 // 6),
              (x + w // 2, y + h // 2)], 3, GREEN)


def scene_taiwan(x, y, w, h):
    """Taiwan: ballot box on shore, jets overhead, ships at sea."""
    fill_rect(x, y, w, h, SKY_L)
    fill_rect(x, y + h * 2 // 3, w, h // 3, (40, 90, 140))
    fill_rect(x + w // 8, y + h // 2, w // 4, h // 5, NAVY)
    frame_rect(x + w // 8, y + h // 2, w // 4, h // 5, INK, 2)
    polygon([(x + w * 2 // 3, y + h // 6), (x + w * 3 // 4, y + h // 6 + 6),
             (x + w * 2 // 3, y + h // 6 + 12)], DARK)
    line(x + w * 2 // 3, y + h // 6 + 6, x + w // 2, y + h // 6 + 10, 1, GREY)
    polygon([(x + w // 2, y + h * 3 // 4), (x + w * 2 // 3, y + h * 3 // 4),
             (x + w * 7 // 12, y + h * 2 // 3)], DARK)
    line(x + w // 2, y + h * 3 // 4, x + w * 5 // 6, y + h * 3 // 4, 2, WHITE)


def scene_budget(x, y, w, h):
    """Berlin: parliament dome, bar chart climbing steeply."""
    fill_rect(x, y, w, h, LIGHT)
    fill_rect(x + w // 8, y + h // 2, w * 3 // 4, h // 3, (200, 190, 160))
    polygon([(x + w // 8, y + h // 2), (x + w // 2, y + h // 5),
             (x + w * 7 // 8, y + h // 2)], NAVY)
    for i, bh in enumerate([0.18, 0.3, 0.45, 0.62]):
        bx = x + w // 6 + i * w // 5
        fill_rect(int(bx), int(y + h * 0.85 - h * bh), w // 8, int(h * bh),
                  GREEN if i < 3 else RED)
    line(x + w // 6, y + h * 0.85 - h * 0.62, x + w * 5 // 6, y + h * 0.2, 2, RED)


def scene_court(x, y, w, h):
    """Mombasa court: columns, gavel striking, scales of justice."""
    fill_rect(x, y, w, h, (235, 228, 205))
    for i in range(3):
        cx = x + w // 5 + i * w // 4
        fill_rect(int(cx), y + h // 4, 8, h // 2, WHITE)
        frame_rect(int(cx), y + h // 4, 8, h // 2, INK, 1)
    fill_rect(x + w // 8, y + h // 6, w * 3 // 4, h // 10, NAVY)
    line(x + w * 3 // 4, y + h // 3, x + w * 3 // 4 + 12, y + h // 3 + 10, 3, DARK)
    disc(x + w * 3 // 4 + 14, y + h // 3 + 12, 5, DARK)
    line(x + w * 3 // 4 - 6, y + h * 3 // 4, x + w * 3 // 4 + 20, y + h * 3 // 4,
         2, INK)


def scene_myanmar(x, y, w, h):
    """Myanmar: schoolhouse, jet overhead, smoke plume rising."""
    fill_rect(x, y, w, h, SKY_L)
    fill_rect(x, y + h * 3 // 4, w, h // 4, (170, 200, 140))
    fill_rect(x + w // 6, y + h // 2, w // 2, h // 3, WHITE)
    frame_rect(x + w // 6, y + h // 2, w // 2, h // 3, INK, 2)
    polygon([(x + w // 6 - 4, y + h // 2), (x + w * 5 // 12, y + h // 3),
             (x + w * 2 // 3 + 4, y + h // 2)], RED)
    polygon([(x + w * 2 // 3, y + h // 5), (x + w * 5 // 6, y + h // 5 + 5),
             (x + w * 2 // 3, y + h // 5 + 10)], DARK)
    disc(x + w // 4, y + h // 4, 5, (90, 90, 90))
    disc(x + w // 4 + 5, y + h // 4 - 9, 7, (110, 110, 110))
    _burst(x + w * 3 // 4, y + h * 2 // 3, 6, ORANGE, RED)


def scene_heli(x, y, w, h):
    """Peru: Andes peaks, helicopter tilted, smoke trail."""
    fill_rect(x, y, w, h, SKY_L)
    polygon([(x, y + h), (x + w // 4, y + h // 3), (x + w // 2, y + h)], (120, 140, 120))
    polygon([(x + w // 3, y + h), (x + w * 2 // 3, y + h // 4),
             (x + w, y + h)], (90, 115, 95))
    disc(x + w // 4, y + h // 5, 4, (90, 90, 90))
    disc(x + w // 4 + 6, y + h // 5 - 6, 6, (110, 110, 110))
    line(x + w // 2, y + h // 3, x + w * 3 // 4, y + h // 2, 2, DARK)
    disc(x + w * 3 // 4 + 8, y + h // 2 + 4, 6, RED)
    line(x + w * 3 // 4 - 14, y + h // 2 - 2, x + w * 3 // 4 + 22, y + h // 2 - 6,
         2, DARK)


def scene_unity(x, y, w, h):
    """Jerusalem: two figures shaking hands across a table, two flags."""
    fill_rect(x, y, w, h, (238, 232, 214))
    line(x + w // 5, y + h // 6, x + w // 5, y + h // 2, 2, INK)
    polygon([(x + w // 5, y + h // 6), (x + w // 5 + 16, y + h // 6 + 5),
             (x + w // 5, y + h // 6 + 10)], BLUE)
    line(x + w * 4 // 5, y + h // 6, x + w * 4 // 5, y + h // 2, 2, INK)
    polygon([(x + w * 4 // 5, y + h // 6), (x + w * 4 // 5 - 16, y + h // 6 + 5),
             (x + w * 4 // 5, y + h // 6 + 10)], WHITE)
    disc(x + w // 3, y + h // 3, 7, NAVY)
    disc(x + w * 2 // 3, y + h // 3, 7, RED)
    line(x + w // 3, y + h // 3 + 7, x + w // 2, y + h // 2, 2, NAVY)
    line(x + w * 2 // 3, y + h // 3 + 7, x + w // 2, y + h // 2, 2, RED)
    fill_rect(x + w // 6, y + h * 2 // 3, w * 2 // 3, h // 6, (150, 110, 70))


def scene_spain(x, y, w, h):
    """Spain: ballot box in front, small boat on waves behind."""
    fill_rect(x, y, w, h, SKY_L)
    fill_rect(x, y + h * 2 // 3, w, h // 3, (40, 90, 140))
    line(x, y + h * 3 // 4, x + w, y + h * 3 // 4, 2, WHITE)
    line(x, y + h * 5 // 6, x + w, y + h * 5 // 6, 2, WHITE)
    polygon([(x + w * 3 // 5, y + h // 2), (x + w * 4 // 5, y + h // 2),
             (x + w * 3 // 4, y + h * 5 // 8)], DARK)
    line(x + w * 7 // 10, y + h // 2, x + w * 7 // 10, y + h // 3, 2, INK)
    fill_rect(x + w // 8, y + h // 2, w // 4, h // 4, RED)
    frame_rect(x + w // 8, y + h // 2, w // 4, h // 4, INK, 2)
    line(x + w // 8 + 4, y + h // 2 - 8, x + w // 8 + w // 8, y + h // 2 - 8, 2, INK)


def scene_ship(x, y, w, h):
    """Gulf of Oman: grey warship beside a merchant ship, smoke, sea."""
    fill_rect(x, y, w, h, SKY_L)
    fill_rect(x, y + h * 2 // 3, w, h // 3, (40, 90, 140))
    polygon([(x + w // 8, y + h * 2 // 3), (x + w // 8 + 10, y + h // 2),
             (x + w // 2, y + h // 2), (x + w // 2, y + h * 2 // 3)], (90, 100, 110))
    line(x + w // 4, y + h // 2, x + w // 4, y + h // 3, 2, DARK)
    polygon([(x + w * 2 // 3, y + h * 2 // 3), (x + w * 2 // 3 + 8, y + h // 2 + 6),
             (x + w * 9 // 10, y + h // 2 + 6), (x + w * 9 // 10, y + h * 2 // 3)],
            (170, 120, 60))
    disc(x + w * 3 // 4, y + h // 3, 5, (90, 90, 90))
    disc(x + w * 3 // 4 + 5, y + h // 3 - 8, 7, (120, 120, 120))
    line(x, y + h * 5 // 6, x + w, y + h * 5 // 6, 2, WHITE)

# ------------------------------------------------------------------- map
def draw_map(x, y, w, h):
    """Stylised world map: ocean, rough continent blobs, graticule."""
    fill_rect(x, y, w, h, (170, 205, 230))
    for gx in range(1, 6):
        line(x + w * gx // 6, y, x + w * gx // 6, y + h, 1, (200, 220, 235))
    for gy in range(1, 4):
        line(x, y + h * gy // 4, x + w, y + h * gy // 4, 1, (200, 220, 235))

    def proj(lon, lat):
        return (x + (lon + 180.0) / 360.0 * w, y + (85.0 - lat) / 145.0 * h)

    def land(lonlat):
        polygon([proj(lo, la) for lo, la in lonlat], SAND)

    # North America
    land([(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80),
          (-75, 73), (-60, 60), (-70, 45), (-80, 32), (-90, 21), (-97, 26),
          (-105, 20), (-115, 30), (-125, 40), (-140, 60), (-165, 60)])
    # South America
    land([(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -22), (-55, -35),
          (-65, -45), (-70, -30), (-75, -18), (-80, -5)])
    # Africa
    land([(-17, 15), (-10, 31), (10, 37), (30, 31), (43, 12), (51, 11),
          (40, -5), (35, -18), (20, -35), (12, -18), (8, 4), (-8, 5)])
    # Eurasia
    land([(-10, 36), (-9, 43), (0, 48), (10, 58), (20, 70), (40, 68),
          (60, 70), (90, 75), (120, 73), (150, 70), (170, 66), (178, 65),
          (160, 60), (140, 40), (130, 33), (120, 22), (105, 10), (95, 8),
          (80, 7), (70, 20), (60, 25), (48, 30), (35, 36), (25, 36),
          (12, 44), (0, 36)])
    # Australia
    land([(113, -22), (122, -14), (135, -12), (142, -11), (150, -23),
          (153, -32), (140, -38), (129, -32), (115, -35), (113, -26)])
    frame_rect(x, y, w, h, INK, 1)


PINS = [
    # (label, lon, lat, leader dx, dy)
    ("1", 70.9, 34.9, 0, 0),
    ("2", 30.5, 50.45, 0, -18),
    ("3", 46.7, 24.7, -22, 8),
    ("4", 34.5, 31.5, -24, 14),
    ("5", 145.0, -37.8, 0, 0),
    ("6", 121.6, 25.0, 0, 0),
    ("7", 13.4, 52.5, 0, 0),
    ("8", 39.7, -4.05, 0, 0),
    ("9", 96.1, 21.9, 0, 0),
    ("10", -77.0, -12.0, 0, 0),
    ("11", 35.2, 31.8, 22, -14),
    ("12", -3.7, 40.4, 0, 0),
    ("13", 57.0, 24.0, 18, 16),
]


def draw_pins(x, y, w, h):
    """Map with numbered pins; clustered labels get leader offsets."""
    draw_map(x, y, w, h)

    def proj(lon, lat):
        return (x + (lon + 180.0) / 360.0 * w, y + (85.0 - lat) / 145.0 * h)
    for label, lon, lat, dx, dy in PINS:
        px_, py_ = proj(lon, lat)
        disc(int(px_), int(py_), 4, RED)
        lx, ly = int(px_) + dx, int(py_) + dy
        if dx or dy:
            line(px_, py_, lx, ly, 1, RED)
        disc(lx, ly, 8, RED)
        circle_outline(lx, ly, 8, 1, WHITE)
        draw_text(lx, ly - 5, label, 0.7, WHITE, align='c')


# ------------------------------------------------------------------- data
# (num, city, topic, headline, standfirst, source, badge, scene)
FEATURED = [
    (1, "KUNAR, AFGHANISTAN", "BLAST", "SCHOOL BLAST KILLS 7 STUDENTS",
     "Depot blast beside a school wounds up to 99, most of them children.",
     "AP / REUTERS", "REPORTED", scene_school),
    (2, "RUSSIA - UKRAINE", "DRONE WAR", "RUSSIA CLAIMS 1,246 DRONES DOWNED",
     "Record overnight claim, unverified; Ukraine says 10 killed in new attacks.",
     "REUTERS / AP", "CLAIM", scene_drones),
    (3, "RIYADH", "MISSILE", "SAUDI DOWNS HOUTHI MISSILE OVER RIYADH",
     "Third weapon fired at the kingdom in 72 hours; 15 wounded in Sanaa strikes.",
     "SPA / AFP", "REPORTED", scene_riyadh),
    (4, "GAZA CITY", "AID", "ISRAELI STRIKE KILLS 2 MSF STAFF",
     "MSF says 17 of its staff now killed in Gaza.",
     "REUTERS / BBC", "REPORTED", scene_gaza),
    (5, "VICTORIA", "ELECTION", "LIBERALS WIN VICTORIA LANDSLIDE",
     "Labor out after 12 years; Wilson first woman premier.",
     "ABC / AAP", "REPORTED", scene_victoria),
    (6, "TAIPEI, TAIWAN", "VOTE", "TAIWAN VOTES AS 33 JETS CIRCLE",
     "Taiwan votes locally as 33 jets, 8 ships circle island.",
     "AP / REUTERS", "REPORTED", scene_taiwan),
    (7, "BERLIN", "BUDGET", "GERMANY PASSES 556BN EURO BUDGET",
     "Bundestag 317-260; 210.4bn euros new borrowing.",
     "REUTERS", "REPORTED", scene_budget),
    (8, "MOMBASA, KENYA", "COURT", "MACKENZIE GUILTY OVER 123 DEATHS",
     "Cult leader guilty over 123 followers' deaths.",
     "AP", "REPORTED", scene_court),
    (9, "MYANMAR", "AIRSTRIKE", "SCHOOL AIRSTRIKE KILLS 30+",
     "School bombing kills 30+; pupils among the dead.",
     "REUTERS", "REPORTED", scene_myanmar),
    (10, "PERU", "CRASH", "HELICOPTER CRASH KILLS 8",
     "Aircraft down in the Andes; rescuers reach the wreck.",
     "REUTERS", "REPORTED", scene_heli),
    (11, "JERUSALEM", "POLITICS", "NETANYAHU OFFERS UNITY DEAL",
     "Premier courts Eisenkot amid coalition talks.",
     "REUTERS", "REPORTED", scene_unity),
    (12, "MADRID, SPAIN", "VOTE", "SPAIN VOTES SUNDAY",
     "Right ahead in snap vote; migrant boat sinks, 14 dead.",
     "REUTERS", "REPORTED", scene_spain),
    (13, "GULF OF OMAN", "BLOCKADE", "US DISABLES SHIP IN IRAN BLOCKADE",
     "US stops ship trying to run blockade of Iranian ports.",
     "AP / CENTCOM", "REPORTED", scene_ship),
]

PILLS = [
    ("EUROPE", 10, NAVY), ("N AMERICA", 8, BLUE), ("ASIA", 5, GREEN),
    ("M EAST", 6, RED), ("AFRICA", 3, AMBER), ("S AMERICA", 3, (120, 60, 120)),
    ("OCEANIA", 2, (30, 120, 120)), ("GLOBAL", 1, GREY),
]

NUMBERS = [
    ("1,246", "DRONES RUSSIA SAYS", "IT DOWNED OVERNIGHT"),
    ("7", "STUDENTS KILLED", "IN KUNAR SCHOOL BLAST"),
    ("123", "CULT DEATHS IN", "MACKENZIE VERDICT"),
    ("556BN", "EUROS: GERMANY'S", "RECORD 2027 BUDGET"),
    ("33", "WARPLANES SENT", "AROUND TAIWAN"),
    ("14", "MIGRANTS DEAD OFF", "SPAIN'S CANARIES"),
]

DAY_STRIP = [
    ("FIRST", "KUNAR BLAST"),
    ("THEN", "DRONE BATTLE"),
    ("MIDDAY", "RIYADH INTERCEPT"),
    ("AFTERNOON", "GERMAN BUDGET"),
    ("EVENING", "VICTORIA RESULT"),
    ("NIGHT", "TAIWAN VOTES"),
]

ALSO = [
    "ALBANIA PROTEST TURNS VIOLENT IN TIRANA",
    "FRANCE MARCHES: TURNOUT DOWN, 44,500 OUT",
    "HONDURAS BUS CRASH KILLS 9, INJURES 28",
    "LEBANON: PLAN TO KEEP UN PEACEKEEPERS",
    "EIGHT STATES URGE PALESTINE VOTE BY 2027",
    "ARGENTINA LOSES FALKLANDS DRILLING BID",
    "MEXICO SLAMS DEA TIP LINE AS MEDDLING",
    "UGANDA STARTS EBOLA VACCINE TRIAL",
    "NIGER ATTACK KILLS 13 NATIONAL GUARDS",
    "CANADA COURT UPHOLDS QUEBEC SYMBOLS BAN",
    "BRAZIL REJECTS MACRON ON MEAT QUALITY",
    "HACKERS BREACH US AIR FORCE CLOUD ONE",
    "FRANCE IN TECHNICAL RECESSION",
    "NORSE ATLANTIC BANKRUPT, FLIGHTS HALT",
    "PUTIN UNVEILS NUCLEAR SUB, HYPERSONICS",
    "CHINA SHOWS J-35A STEALTH JET AT ZHUHAI",
    "PAKISTAN, TURKEY VOW TO DEFEND SAUDI",
    "CANADA: 290,000 PETITION VS US ENVOY",
    "US BANK SEIZED, BIGGEST FAILURE SINCE 2024",
    "UK MINISTRY HIT BY CYBERATTACK",
    "INDIA INFLATION MAY RISE, REPORT SAYS",
    "MEXICO, CANADA REACH WOMEN'S WORLD CUP",
    "KABAYEL KEEPS WBC BELT, STOPS HYSA IN 2",
    "BLACK FRIDAY: SHOPPERS SPEND BILLIONS",
    "NZ FINAL COUNT: LUXON LOSES MAJORITY",
]

DATE_CHECK = ("DATE CHECK - NOT 28 NOVEMBER: KUWAIT STRIKE 27 NOV - EU "
              "SUMMIT 27 NOV - THANKSGIVING STORMS 27 NOV - ARGENTINA VOTE "
              "26 NOV - JAZAN 26 NOV - CAIRO TANKER FIRE 26 NOV - HASINA "
              "RETURN ANNOUNCED 24 NOV")

BADGE_COL = {"REPORTED": GREEN, "CLAIM": AMBER, "ONGOING": BLUE}


def card(x, y, w, h, num, city, topic, head, stand, src, badge, scene, scene_h,
         head_sc, stand_sc=0.75):
    global CLIP
    frame_rect(x, y, w, h, INK, 1)
    # scene
    CLIP = (x + 1, y + 1, x + w - 1, y + 1 + scene_h)
    scene(x + 1, y + 1, w - 2, scene_h)
    CLIP = None
    # story number disc on the scene
    disc(x + 14, y + 14, 11, RED)
    circle_outline(x + 14, y + 14, 11, 1, WHITE)
    draw_text(x + 14, y + 8, str(num), 0.85, WHITE, align='c')
    ty = y + scene_h + 5
    draw_text(x + 7, ty, city, 0.85, INK)
    draw_text(x + w - 7, ty, topic, 0.75, RED, align='r')
    hy = ty + 13
    lines = wrap(head, head_sc, w - 14)
    for ln in lines[:3]:
        draw_text(x + 7, hy, ln, head_sc, INK)
        hy += int(15 * head_sc) + 2
    slines = wrap(stand, stand_sc, w - 14)
    for ln in slines[:2]:
        draw_text(x + 7, hy + 1, ln, stand_sc, GREY)
        hy += int(14 * stand_sc) + 2
    # source bottom-left, badge bottom-right (source shrinks to fit)
    bw = int(text_w(badge, 0.65)) + 12
    ssc = min(0.65, (w - 14 - bw - 8) / max(1, text_w(src, 1.0)))
    draw_text(x + 7, y + h - 13, src, ssc, GREY)
    fill_rect(x + w - 7 - bw, y + h - 16, bw, 13, BADGE_COL[badge])
    draw_text(x + w - 7 - bw // 2, y + h - 14, badge, 0.65, WHITE, align='c')


def build():
    # frame
    fill_rect(8, 8, 1008, 3, INK)
    fill_rect(8, 1013, 1008, 3, INK)
    fill_rect(8, 8, 3, 1008, INK)
    fill_rect(1013, 8, 3, 1008, INK)
    # top navy band
    fill_rect(11, 11, 1002, 26, NAVY)
    draw_text(20, 16, "THE WORLD IN ONE DAY", 1.1, (247, 243, 232))
    draw_text(1004, 17, "38 STORIES - 8 REGIONS - ALL FROM THIS ONE DAY", 1.0,
              (247, 243, 232), align='r')
    # masthead: the date, huge
    draw_text(512, 42, "SATURDAY 28 NOVEMBER 2026", 3.5, NAVY, align='c')
    # standfirst: the three biggest stories
    draw_text(512, 90, "KUNAR SCHOOL BLAST KILLS 7 - RUSSIA CLAIMS 1,246 "
              "DRONES DOWNED - LIBERALS WIN VICTORIA LANDSLIDE",
              0.72, RED, align='c')
    # region pills, centred
    pill_ws = [int(text_w(lab + " " + str(n), 0.8)) + 18 for lab, n, _c in PILLS]
    total = sum(pill_ws) + 6 * (len(PILLS) - 1)
    px_ = 512 - total // 2
    for (lab, n, col), pw in zip(PILLS, pill_ws):
        fill_rect(px_, 108, pw, 22, col)
        draw_text(px_ + pw // 2, 113, lab + " " + str(n), 0.8, WHITE, align='c')
        px_ += pw + 6
    # day-in-order strip
    fill_rect(11, 136, 1002, 22, NAVY)
    strip = "  -  ".join(t + " " + s for t, s in DAY_STRIP)
    sc = min(0.62, 970 / max(1, text_w("THE DAY IN ORDER   " + strip, 1.0)))
    draw_text(20, 141, "THE DAY IN ORDER", sc, GOLD)
    draw_text(20 + int(text_w("THE DAY IN ORDER   ", sc)), 141, strip, sc, WHITE)
    # featured rows
    big_x = [16, 350, 684]
    for i in range(3):
        num, city, topic, head, stand, src, badge, scene = FEATURED[i]
        card(big_x[i], 164, 328, 214, num, city, topic, head, stand, src, badge,
             scene, 104, 1.3)
    med_x = [16 + i * 199 for i in range(5)]
    for i in range(5):
        num, city, topic, head, stand, src, badge, scene = FEATURED[3 + i]
        card(med_x[i], 384, 193, 164, num, city, topic, head, stand, src, badge,
             scene, 66, 1.0, 0.65)
    for i in range(5):
        num, city, topic, head, stand, src, badge, scene = FEATURED[8 + i]
        card(med_x[i], 554, 193, 144, num, city, topic, head, stand, src, badge,
             scene, 50, 1.0, 0.65)
    # numbers band
    for i, (num, l1, l2) in enumerate(NUMBERS):
        x = 17 + i * 166
        fill_rect(x, 704, 160, 54, LIGHT)
        frame_rect(x, 704, 160, 54, GREY, 1)
        nsc = min(1.5, 148 / max(1, text_w(num, 1.0)))
        draw_text(x + 80, 708, num, nsc, RED, align='c')
        draw_text(x + 80, 732, l1, 0.7, INK, align='c')
        draw_text(x + 80, 743, l2, 0.7, GREY, align='c')
    # also + map
    fill_rect(16, 764, 992, 2, INK)
    draw_text(16, 771, "ALSO ON SATURDAY 28 NOVEMBER - 25 MORE STORIES", 1.05, INK)
    draw_text(1008, 771, "WHERE IT HAPPENED - PINS ARE STORY NUMBERS", 1.0, GREY,
              align='r')
    for col in range(2):
        cx = 16 + col * 316
        items = ALSO[:13] if col == 0 else ALSO[13:]
        for i, it in enumerate(items):
            ry = 790 + i * 11
            draw_text(cx, ry, str(14 + col * 13 + i) + "  " + it, 0.7, INK)
    draw_pins(648, 790, 360, 140)
    # date check
    fill_rect(16, 938, 992, 30, RED)
    dlines = wrap(DATE_CHECK, 0.72, 968)
    dy = 941
    for ln in dlines[:2]:
        draw_text(512, dy, ln, 0.72, WHITE, align='c')
        dy += 12
    # footer
    draw_text(512, 974, "SOURCES: REUTERS - AP - AFP - BBC - AL JAZEERA - "
              "THE GUARDIAN", 0.7, GREY, align='c')
    draw_text(512, 985, "EVERY STORY ABOVE HAPPENED ON SATURDAY 28 NOVEMBER "
              "2026 (UTC). SCENES ARE DRAWN ILLUSTRATIONS, NOT PHOTOGRAPHS.",
              0.7, GREY, align='c')
    draw_text(512, 996, "HOW SURE: REPORTED = CARRIED BY THE DAY'S WIRES OR "
              "OFFICIALS - CLAIM = ONE SIDE'S ACCOUNT, LABELLED AS SUCH - "
              "ONGOING = STILL UNFOLDING", 0.7, GREY, align='c')


# ------------------------------------------------------------ PNG writer
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def write_png(path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += px[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def main():
    build()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    n = write_png(path)
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print(f"wrote {path} {n} bytes sha256={h}")


if __name__ == "__main__":
    main()
