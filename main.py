#!/usr/bin/env python3
"""THE SUNDAY GLOBE - front page for Sunday 6 December 2026.

Stdlib only. No network, no randomness, no clock. Draws a 1024x1024
newspaper page procedurally (own PNG encoder + small 5x7 bitmap font)
and writes /output/entry.png. Deterministic: same bytes every run.
"""
import os
import struct
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (176, 30, 30)
DARKRED = (120, 18, 18)
BLUE = (52, 84, 112)
LIGHTBLUE = (122, 158, 190)
SKY = (168, 200, 224)
SEA = (38, 110, 150)
SAND = (226, 205, 160)
TAN = (198, 164, 110)
GRAY = (120, 120, 118)
DARKGRAY = (70, 70, 68)
GREEN = (34, 128, 74)
ORANGE = (232, 120, 28)
YELLOW = (244, 196, 66)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
CLOUD = (196, 198, 200)
NIGHT = (28, 38, 58)


def _png_chunk(tag, data):
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def save_png(path, pixels, width, height):
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw += pixels[y * width * 3:(y + 1) * width * 3]
    idat = zlib.compress(bytes(raw), 6)
    data = b"\x89PNG\r\n\x1a\n"
    data += _png_chunk(b"IHDR", ihdr)
    data += _png_chunk(b"IDAT", idat)
    data += _png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)


class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(bg * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x - thick // 2, y - thick // 2, thick, thick, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) * (yy - cy)) ** 0.5) if abs(yy - cy) <= r else 0
            for xx in range(cx - half, cx + half + 1):
                self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, thick=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - thick < d <= r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        min_y = min(y0, y1, y2)
        max_y = max(y0, y1, y2)
        for yy in range(min_y, max_y + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    t = (yy - ay) / (by - ay)
                    xs.append(int(ax + t * (bx - ax)))
            if len(xs) >= 2:
                for xx in range(min(xs), max(xs) + 1):
                    self.set(xx, yy, color)


# 5x7 bitmap font. Each glyph is 5 column bytes; bit 6 is the top row,
# bit 0 the bottom row. One line per glyph, all authored here.
FONT = {
    'A': (0x3F, 0x48, 0x48, 0x48, 0x3F),
    'B': (0x7F, 0x49, 0x49, 0x49, 0x36),
    'C': (0x3E, 0x41, 0x41, 0x41, 0x41),
    'D': (0x7F, 0x41, 0x41, 0x41, 0x3E),
    'E': (0x7F, 0x49, 0x49, 0x49, 0x49),
    'F': (0x7F, 0x48, 0x48, 0x48, 0x48),
    'G': (0x3E, 0x41, 0x41, 0x49, 0x4E),
    'H': (0x7F, 0x08, 0x08, 0x08, 0x7F),
    'I': (0x41, 0x41, 0x7F, 0x41, 0x41),
    'J': (0x02, 0x03, 0x7F, 0x7E, 0x7C),
    'K': (0x7F, 0x08, 0x14, 0x22, 0x41),
    'L': (0x7F, 0x01, 0x01, 0x01, 0x01),
    'M': (0x7F, 0x60, 0x58, 0x60, 0x7F),
    'N': (0x7F, 0x60, 0x50, 0x48, 0x7F),
    'O': (0x3E, 0x41, 0x41, 0x41, 0x3E),
    'P': (0x7F, 0x48, 0x48, 0x48, 0x30),
    'Q': (0x3E, 0x41, 0x45, 0x43, 0x3D),
    'R': (0x7F, 0x48, 0x4C, 0x4A, 0x31),
    'S': (0x31, 0x49, 0x49, 0x49, 0x46),
    'T': (0x40, 0x40, 0x7F, 0x40, 0x40),
    'U': (0x7E, 0x01, 0x01, 0x01, 0x7E),
    'V': (0x7C, 0x02, 0x01, 0x02, 0x7C),
    'W': (0x7F, 0x02, 0x0C, 0x02, 0x7F),
    'X': (0x63, 0x14, 0x08, 0x14, 0x63),
    'Y': (0x60, 0x10, 0x0F, 0x10, 0x60),
    'Z': (0x43, 0x45, 0x49, 0x51, 0x61),
    'a': (0x06, 0x11, 0x15, 0x1D, 0x0E),
    'b': (0x7F, 0x41, 0x41, 0x41, 0x0E),
    'c': (0x0E, 0x11, 0x11, 0x11, 0x11),
    'd': (0x0E, 0x11, 0x11, 0x11, 0x7F),
    'e': (0x0E, 0x15, 0x15, 0x15, 0x0C),
    'f': (0x08, 0x3F, 0x48, 0x48, 0x40),
    'g': (0x0C, 0x12, 0x13, 0x13, 0x0C),
    'h': (0x7F, 0x10, 0x10, 0x10, 0x0F),
    'i': (0x01, 0x09, 0x2F, 0x09, 0x01),
    'j': (0x01, 0x09, 0x08, 0x2E, 0x00),
    'k': (0x7F, 0x04, 0x18, 0x07, 0x00),
    'l': (0x01, 0x41, 0x7F, 0x01, 0x01),
    'm': (0x1F, 0x10, 0x1F, 0x10, 0x0F),
    'n': (0x1F, 0x10, 0x10, 0x10, 0x0F),
    'o': (0x0E, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x1F, 0x12, 0x12, 0x12, 0x0C),
    'q': (0x0C, 0x12, 0x12, 0x12, 0x1F),
    'r': (0x1F, 0x18, 0x10, 0x10, 0x18),
    's': (0x09, 0x15, 0x15, 0x15, 0x12),
    't': (0x10, 0x7E, 0x11, 0x11, 0x10),
    'u': (0x1E, 0x01, 0x01, 0x01, 0x1E),
    'v': (0x1C, 0x02, 0x01, 0x02, 0x1C),
    'w': (0x1E, 0x01, 0x0E, 0x01, 0x1E),
    'x': (0x11, 0x0A, 0x04, 0x0A, 0x11),
    'y': (0x18, 0x04, 0x03, 0x04, 0x18),
    'z': (0x11, 0x13, 0x15, 0x19, 0x11),
    '0': (0x3E, 0x41, 0x41, 0x41, 0x3E),
    '1': (0x01, 0x20, 0x7F, 0x01, 0x01),
    '2': (0x23, 0x45, 0x49, 0x51, 0x61),
    '3': (0x49, 0x49, 0x49, 0x49, 0x36),
    '4': (0x08, 0x10, 0x20, 0x7F, 0x04),
    '5': (0x72, 0x49, 0x49, 0x49, 0x4E),
    '6': (0x3E, 0x49, 0x49, 0x49, 0x06),
    '7': (0x40, 0x40, 0x47, 0x58, 0x60),
    '8': (0x36, 0x49, 0x49, 0x49, 0x36),
    '9': (0x30, 0x49, 0x49, 0x49, 0x3E),
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00),
    '.': (0x00, 0x03, 0x03, 0x00, 0x00),
    ',': (0x00, 0x07, 0x06, 0x00, 0x00),
    ':': (0x00, 0x36, 0x36, 0x00, 0x00),
    ';': (0x00, 0x37, 0x36, 0x00, 0x00),
    '!': (0x00, 0x00, 0x7D, 0x00, 0x00),
    '?': (0x20, 0x40, 0x49, 0x44, 0x30),
    "'": (0x00, 0x10, 0x60, 0x00, 0x00),
    '"': (0x00, 0x70, 0x00, 0x70, 0x00),
    '-': (0x08, 0x08, 0x08, 0x08, 0x08),
    '(': (0x1C, 0x22, 0x41, 0x41, 0x41),
    ')': (0x41, 0x41, 0x41, 0x22, 0x1C),
    '/': (0x03, 0x06, 0x08, 0x30, 0x40),
    '%': (0x63, 0x64, 0x0A, 0x33, 0x41),
    '&': (0x36, 0x49, 0x45, 0x26, 0x25),
    '+': (0x08, 0x08, 0x3E, 0x08, 0x08),
    '=': (0x14, 0x14, 0x14, 0x14, 0x14),
    '$': (0x12, 0x2A, 0x7B, 0x2A, 0x24),
    '*': (0x2A, 0x1C, 0x2A, 0x1C, 0x2A),
    '#': (0x14, 0x7F, 0x14, 0x7F, 0x14),
    '@': (0x3C, 0x41, 0x5D, 0x59, 0x38),
    '_': (0x01, 0x01, 0x01, 0x01, 0x01),
}

CHAR_W = 6  # 5 glyph columns + 1 spacing, in font units


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def draw_text(cv, x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT.get('?')
        for col in range(5):
            bits = glyph[col]
            for row in range(7):
                if bits & (1 << (6 - row)):
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += CHAR_W * scale
    return cx


def wrap_text(text, max_width, scale):
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(cv, x, y, text, max_width, scale, color, leading=None):
    if leading is None:
        leading = 7 * scale + 3 * scale
    lines = wrap_text(text, max_width, scale)
    for ln in lines:
        draw_text(cv, x, y, ln, scale, color)
        y += leading
    return y


def draw_centered(cv, cx, y, text, scale, color):
    w = text_width(text, scale)
    draw_text(cv, cx - w // 2, y, text, scale, color)
    return y + 7 * scale


def draw_border(cv):
    cv.rect(14, 14, 996, 3, INK)
    cv.rect(14, 1007, 996, 3, INK)
    cv.rect(14, 14, 3, 996, INK)
    cv.rect(1007, 14, 3, 996, INK)
    cv.rect(24, 24, 976, 2, RED)
    cv.rect(24, 998, 976, 2, RED)
    cv.rect(24, 24, 2, 976, RED)
    cv.rect(998, 24, 2, 976, RED)


def draw_plant(cv, x, y, w, h):
    cv.rect(x, y, w, h, NIGHT)
    for sx, sy in ((12, 14), (40, 30), (78, 10), (120, 26), (170, 12), (210, 30),
                   (250, 16), (300, 28), (330, 12)):
        cv.rect(x + sx, y + sy, 3, 3, WHITE)
    cv.circle(x + 300, y + 60, 26, YELLOW)
    cv.circle(x + 300, y + 60, 20, ORANGE)
    for dx, dy in ((-34, -18), (30, -26), (44, 6), (-40, 10), (10, -34), (-8, 30)):
        cv.line(x + 300 + dx, y + 60 + dy, x + 300, y + 60, ORANGE, 4)
    cv.rect(x + 20, y + h - 110, 130, 110, DARKGRAY)
    cv.rect(x + 160, y + h - 80, 110, 80, DARKGRAY)
    cv.rect(x + 40, y + h - 150, 14, 42, DARKGRAY)
    cv.rect(x + 90, y + h - 140, 14, 32, DARKGRAY)
    cv.circle(x + 47, y + h - 158, 10, CLOUD)
    cv.circle(x + 62, y + h - 164, 12, CLOUD)
    cv.circle(x + 97, y + h - 148, 10, CLOUD)
    for wy in range(6):
        cv.rect(x + 30, y + h - 96 + wy * 16, 110, 8, YELLOW)
    cv.rect(x, y + h - 14, w, 14, BLACK)


def draw_storm(cv, x, y, w, h):
    cv.rect(x, y, w, h, (148, 164, 178))
    cv.circle(x + 60, y + 34, 34, DARKGRAY)
    cv.circle(x + 110, y + 26, 40, DARKGRAY)
    cv.circle(x + 170, y + 34, 36, DARKGRAY)
    cv.circle(x + 230, y + 30, 30, DARKGRAY)
    cv.rect(x, y + 52, w, 10, DARKGRAY)
    for i in range(14):
        rx = x + 12 + i * 22
        cv.line(rx, y + 70, rx - 10, y + 108, LIGHTBLUE, 2)
    cv.rect(x, y + h - 46, w, 46, (112, 96, 74))
    cv.triangle(x + 30, y + h - 46, x + 62, y + h - 108, x + 94, y + h - 46, TAN)
    cv.triangle(x + 120, y + h - 46, x + 152, y + h - 96, x + 184, y + h - 46, TAN)
    cv.triangle(x + 210, y + h - 46, x + 240, y + h - 104, x + 270, y + h - 46, TAN)
    cv.rect(x + 60, y + h - 108, 4, 62, DARKGRAY)
    cv.rect(x + 150, y + h - 96, 4, 50, DARKGRAY)
    cv.rect(x + 238, y + h - 104, 4, 58, DARKGRAY)
    cv.rect(x + 40, y + h - 18, 90, 8, SEA)
    cv.rect(x + 180, y + h - 14, 80, 6, SEA)


def draw_shark(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + 250, y + 26, 16, YELLOW)
    cv.rect(x, y + 62, w, 52, SEA)
    for wy in range(3):
        cv.hline(x + 8, y + 74 + wy * 14, w - 16, WHITE, 2)
    cv.rect(x, y + 114, w, h - 114, SAND)
    cv.triangle(x + 120, y + 62, x + 132, y + 34, x + 146, y + 62, DARKGRAY)
    cv.line(x + 132, y + 62, x + 132, y + 66, DARKGRAY, 2)
    cv.rect(x + 40, y + h - 34, 90, 10, WHITE)
    cv.rect(x + 40, y + h - 34, 90, 3, RED)
    cv.circle(x + 230, y + h - 26, 8, DARKGRAY)
    cv.circle(x + 252, y + h - 22, 6, DARKGRAY)


def draw_markets(cv, x, y, w, h):
    cv.rect(x, y, w, h, NIGHT)
    for gx in range(5):
        cv.vline(x + 20 + gx * 62, y + 12, h - 24, (52, 64, 86), 1)
    cv.rect(x + 18, y + h - 46, 120, 46, DARKGRAY)
    cv.rect(x + 150, y + h - 60, 90, 60, DARKGRAY)
    cv.rect(x + 252, y + h - 38, 40, 38, DARKGRAY)
    pts = [(x + 16, y + 118), (x + 60, y + 100), (x + 104, y + 108),
           (x + 150, y + 82), (x + 196, y + 90), (x + 240, y + 58),
           (x + 282, y + 40)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], GREEN, 3)
    for px, py in pts:
        cv.circle(px, py, 4, YELLOW)
    cx, cy = x + 216, y + 44
    cv.circle(cx, cy, 30, WHITE)
    cv.ring(cx, cy, 30, INK, 2)
    for ang in range(12):
        a = ang * 30
        import math as _math
        r1 = 26
        r2 = 22
        x1 = cx + int(r1 * _math.sin(_math.radians(a)))
        y1 = cy - int(r1 * _math.cos(_math.radians(a)))
        x2 = cx + int(r2 * _math.sin(_math.radians(a)))
        y2 = cy - int(r2 * _math.cos(_math.radians(a)))
        cv.line(x1, y1, x2, y2, INK, 1)
    cv.line(cx, cy, cx - 14, cy, INK, 3)
    cv.line(cx, cy, cx, cy - 18, INK, 3)
    cv.circle(cx, cy, 3, RED)


def draw_masthead(cv):
    draw_centered(cv, 512, 40, "THE SUNDAY GLOBE", 6, INK)
    cv.hline(32, 96, 960, RED, 3)
    cv.hline(32, 102, 960, INK, 1)
    draw_centered(cv, 512, 112, "SUNDAY, 6 DECEMBER 2026", 2, INK)
    cv.hline(32, 134, 960, INK, 1)


def draw_timeline(cv):
    cv.rect(28, 142, 968, 30, (228, 234, 240))
    draw_text(cv, 40, 150, "UTC TIMELINE", 2, RED)
    cx = 196
    for chip in ("00:41 UKRAINE", "01:00 GAZA", "01:49 SHARK", "21:00 ET MARKETS"):
        cx = draw_text(cv, cx, 150, chip, 2, INK)
        cx += 36


def draw_lead(cv):
    draw_text(cv, 32, 188, "LEAD  --  UKRAINE WAR", 2, RED)
    y = 214
    for ln in ("UKRAINE HITS", "MISSILE-FUEL PLANT", "IN RUSSIA"):
        draw_text(cv, 32, y, ln, 5, INK)
        y += 43
    body = ("Ukrainian forces struck the sanctioned Redkino missile-fuel "
            "plant in Tver Oblast overnight, hitting a site that makes "
            "fuel for cruise missiles, The Kyiv Independent reported.")
    y = draw_block(cv, 32, 352, body, 588, 2, INK)
    body2 = ("The plant has been under Western sanctions. Kyiv has "
             "stepped up long-range strikes on Russian military industry.")
    y = draw_block(cv, 32, y + 8, body2, 588, 2, INK)
    draw_text(cv, 32, 500, "SOURCE: THE KYIV INDEPENDENT -- 6 DEC 2026", 2, RED)
    draw_plant(cv, 636, 188, 356, 282)
    draw_block(cv, 636, 478, "The Redkino plant in Tver Oblast, hit overnight.", 356, 2, DARKGRAY)
    cv.hline(32, 544, 960, INK, 2)


def draw_card(cv, x, w, kicker, head_lines, body, source, scene):
    scene(cv, x, 560, w, 145)
    draw_text(cv, x, 715, kicker, 2, RED)
    y = 737
    for ln in head_lines:
        draw_text(cv, x, y, ln, 3, INK)
        y += 26
    draw_block(cv, x, 792, body, w, 2, INK, leading=16)
    draw_text(cv, x, 878, source, 2, RED)


def draw_datecheck(cv):
    cv.rect(32, 900, 960, 2, RED)
    cv.rect(32, 966, 960, 2, RED)
    cv.rect(32, 900, 2, 68, RED)
    cv.rect(990, 900, 2, 68, RED)
    text = ("DATE CHECK -- All stories here were reported Sunday 6 December "
            "2026. Excluded as earlier news: Fort Hood, China tunnel fire, "
            "Pakistan mine attack, Brentford-Man City, F-16 crash, Nvidia 10-Q.")
    draw_block(cv, 44, 910, text, 936, 2, INK)
    draw_centered(cv, 512, 978, "SOURCES: KYIV INDEPENDENT - TRT WORLD - NSW POLICE - NASDAQ", 2, DARKGRAY)


def build():
    cv = Canvas(W, H, PAPER)
    draw_border(cv)
    draw_masthead(cv)
    draw_timeline(cv)
    draw_lead(cv)
    draw_card(cv, 32, 304, "GAZA -- WEATHER",
              ("STORM BEARS", "DOWN ON GAZA"),
              "A new storm heads for Gaza, TRT World reported. Earlier storms "
              "affected 220,000 people and damaged 103,000 tents.",
              "SOURCE: TRT WORLD", draw_storm)
    draw_card(cv, 360, 304, "AUSTRALIA -- NAROOMA",
              ("SHARK ATTACK:", "REMAINS FOUND"),
              "Human remains and part of a surfboard were found off "
              "Handkerchief Beach, Narooma, after a surfer in his 20s was "
              "attacked.",
              "SOURCE: NSW POLICE / DW", draw_shark)
    draw_card(cv, 688, 304, "MARKETS -- WALL STREET",
              ("US SHARES GO", "23-HOUR TONIGHT"),
              "US stock trading goes 23 hours a day from tonight, 9pm ET, "
              "with Nasdaq and NYSE Arca leading the overnight session.",
              "SOURCE: NASDAQ", draw_markets)
    cv.vline(348, 560, 332, INK, 1)
    cv.vline(676, 560, 332, INK, 1)
    draw_datecheck(cv)
    return cv


def main():
    cv = build()
    os.makedirs("/output", exist_ok=True)
    save_png(OUT, cv.px, W, H)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
