#!/usr/bin/env python3
"""Draw one picture summing up the world news of Friday 4 December 2026.

Standard library only, no network access, deterministic: running this
program twice writes byte-identical PNG files.

The picture is a newspaper front page: a masthead naming the day and six
story cards, each with a drawn pictogram, a short title and a one-line
caption. The six stories are the day's news as reported on 4 December 2026:

  1. The world passes 2C -- November 2026 was the first month ever more
     than 2.05C above pre-industrial levels (Copernicus data).
  2. Nvidia's chief Jensen Huang is grilled by the US Senate over AI
     chips said to have been smuggled into China.
  3. India's Parliament passes the women's reservation and delimitation
     bills.
  4. A magnitude 5.5 earthquake strikes Corum province, Turkey, and is
     felt in Ankara.
  5. Canada's prime minister Mark Carney drops the 2030 climate target
     as the major projects bill advances.
  6. Norway's ruling party ousts the Nobel Peace Prize committee chief.

Usage: python3 main.py [output-path]   (default: /output/entry.png)
"""

import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (248, 245, 236)   # warm newsprint
INK = (20, 33, 61)        # deep navy ink
RED = (176, 58, 46)       # masthead red
CAPTION = (61, 61, 61)    # grey body text
BORDER = (216, 210, 192)  # panel border
WHITE = (255, 255, 255)

# --- 5x7 bitmap font -------------------------------------------------------
# Each glyph is 7 rows of 5 cells; '1' is ink, '0' is blank.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '\u00b0': ("01100", "10010", "10010", "01100", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
}


class Canvas:
    """A plain RGB canvas backed by a bytearray."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            start = (yy * self.w + x0) * 3
            self.px[start:start + len(row)] = row

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        """Bresenham line, stamped with a thick x thick square."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thick // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, thick, thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def filled_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, thick):
        import math
        steps = max(32, int(2 * math.pi * r))
        for i in range(steps):
            a = 2 * math.pi * i / steps
            x = int(cx + r * math.cos(a))
            y = int(cy + r * math.sin(a))
            self.fill_rect(x - thick // 2, y - thick // 2, thick, thick, color)

    def poly(self, points, color):
        """Scanline fill of a simple polygon."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, color)

    # --- text ------------------------------------------------------------
    def text_width(self, s, scale, tracking=0):
        if not s:
            return 0
        return len(s) * (5 * scale) + (len(s) - 1) * (scale + tracking)

    def draw_text(self, x, y, s, scale, color, tracking=0):
        for ch in s:
            glyph = FONT[ch]  # raises KeyError on an unsupported character
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(x + col * scale, y + row * scale,
                                       scale, scale, color)
            x += 6 * scale + tracking
        return x

    def draw_text_centered(self, cx, y, s, scale, color, tracking=0):
        x = cx - self.text_width(s, scale, tracking) // 2
        self.draw_text(x, y, s, scale, color, tracking)

    def wrap(self, text, max_width, scale):
        words = text.split(' ')
        lines = []
        cur = ''
        for word in words:
            trial = word if not cur else cur + ' ' + word
            if self.text_width(trial, scale) <= max_width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# --- pictograms -------------------------------------------------------------
# Each draws a simple white pictogram centred on (cx, cy) inside a coloured
# band; `bg` is the band colour, used for cut-out details.

def pic_thermometer(cv, cx, cy, col, bg):
    # A thermometer: tube, round bulb, tick marks cut out of the tube.
    cv.fill_rect(cx - 10, cy - 36, 20, 54, col)
    cv.filled_circle(cx, cy + 24, 17, col)
    for i in range(3):
        cv.fill_rect(cx + 2, cy - 28 + i * 13, 8, 3, bg)


def pic_chip(cv, cx, cy, col, bg):
    # A microchip: square body, inner square, centre dot, pins on 4 sides.
    t = 4
    cv.fill_rect(cx - 32, cy - 32, 64, t, col)
    cv.fill_rect(cx - 32, cy + 28, 64, t, col)
    cv.fill_rect(cx - 32, cy - 32, t, 64, col)
    cv.fill_rect(cx + 28, cy - 32, t, 64, col)
    cv.fill_rect(cx - 14, cy - 14, 28, t, col)
    cv.fill_rect(cx - 14, cy + 10, 28, t, col)
    cv.fill_rect(cx - 14, cy - 14, t, 28, col)
    cv.fill_rect(cx + 10, cy - 14, t, 28, col)
    cv.filled_circle(cx, cy, 5, col)
    for i in range(3):
        off = -20 + i * 20
        cv.fill_rect(cx + off, cy - 42, 6, 10, col)
        cv.fill_rect(cx + off, cy + 32, 6, 10, col)
        cv.fill_rect(cx - 42, cy + off, 10, 6, col)
        cv.fill_rect(cx + 32, cy + off, 10, 6, col)


def pic_parliament(cv, cx, cy, col, bg):
    # A parliament building: dome, flag, entablature, columns, base.
    cv.filled_circle(cx, cy - 6, 26, col)
    cv.fill_rect(cx - 26, cy - 6, 52, 26, bg)
    cv.fill_rect(cx - 1, cy - 52, 2, 22, col)
    cv.poly([(cx + 1, cy - 52), (cx + 1, cy - 42), (cx + 17, cy - 47)], col)
    cv.fill_rect(cx - 42, cy - 6, 84, 8, col)
    for i in range(4):
        cv.fill_rect(cx - 36 + i * 20, cy + 2, 8, 24, col)
    cv.fill_rect(cx - 42, cy + 26, 84, 10, col)


def pic_seismograph(cv, cx, cy, col, bg):
    # A seismograph trace: a jagged line spiking up and down.
    pts = [(cx - 46, cy), (cx - 34, cy), (cx - 28, cy - 26),
           (cx - 22, cy + 22), (cx - 16, cy - 8), (cx - 10, cy + 6),
           (cx - 4, cy), (cx + 6, cy - 30), (cx + 12, cy + 26),
           (cx + 18, cy), (cx + 30, cy - 10), (cx + 36, cy + 8),
           (cx + 46, cy)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], col, 4)
    cv.fill_rect(cx - 46, cy + 34, 92, 3, col)


def pic_calendar(cv, cx, cy, col, bg):
    # A calendar page with a diagonal slash: a date struck off.
    cv.fill_rect(cx - 34, cy - 26, 68, 12, col)
    cv.fill_rect(cx - 34, cy - 26, 4, 56, col)
    cv.fill_rect(cx + 30, cy - 26, 4, 56, col)
    cv.fill_rect(cx - 34, cy + 26, 68, 4, col)
    cv.fill_rect(cx - 20, cy - 34, 6, 10, col)
    cv.fill_rect(cx + 14, cy - 34, 6, 10, col)
    cv.line(cx - 30, cy + 22, cx + 30, cy - 22, col, 6)


def pic_medal(cv, cx, cy, col, bg):
    # A prize medal on its ribbon.
    cv.line(cx - 16, cy - 42, cx, cy - 12, col, 6)
    cv.line(cx + 16, cy - 42, cx, cy - 12, col, 6)
    cv.ring(cx, cy + 10, 20, col, 5)
    cv.filled_circle(cx, cy + 10, 6, col)


PICTOGRAMS = {
    'thermometer': pic_thermometer,
    'chip': pic_chip,
    'parliament': pic_parliament,
    'seismograph': pic_seismograph,
    'calendar': pic_calendar,
    'medal': pic_medal,
}

# --- the six stories --------------------------------------------------------
# (band colour, pictogram, title, caption)
STORIES = [
    ((176, 58, 46), 'thermometer', "WORLD PASSES 2\u00b0C",
     "First month ever +2.05C above pre-industrial levels"),
    ((30, 132, 73), 'chip', "HUANG GRILLED IN SENATE",
     "Senators grill Nvidia chief over AI chips 'smuggled' to China"),
    ((202, 111, 30), 'parliament', "INDIA PASSES WOMEN'S SEATS LAW",
     "Parliament clears women's reservation and delimitation bills"),
    ((126, 81, 9), 'seismograph', "QUAKE SHAKES TURKEY",
     "Magnitude 5.5 tremor strikes Corum, felt in Ankara"),
    ((17, 122, 101), 'calendar', "CARNEY DROPS 2030 TARGET",
     "Carney drops Canada's 2030 climate target as projects bill advances"),
    ((36, 113, 163), 'medal', "NOBEL CHIEF OUSTED",
     "Norway's ruling party ousts the Nobel Peace Prize committee chief"),
]


def draw_panel(cv, x, y, w, h, band, pic, title, caption):
    cv.fill_rect(x, y, w, h, WHITE)
    # Border: 2 px on each side.
    cv.fill_rect(x, y, w, 2, BORDER)
    cv.fill_rect(x, y + h - 2, w, 2, BORDER)
    cv.fill_rect(x, y, 2, h, BORDER)
    cv.fill_rect(x + w - 2, y, 2, h, BORDER)
    # Pictogram band.
    band_h = 104
    cv.fill_rect(x, y, w, band_h, band)
    PICTOGRAMS[pic](cv, x + w // 2, y + band_h // 2, WHITE, band)
    # Title and caption, centred in the space below the band.
    text_w = w - 32
    title_lines = cv.wrap(title, text_w, 3)
    caption_lines = cv.wrap(caption, text_w, 2)
    block_h = len(title_lines) * 24 + 10 + len(caption_lines) * 16
    ty = y + band_h + (h - band_h - block_h) // 2
    for line in title_lines:
        cv.draw_text_centered(x + w // 2, ty, line, 3, INK)
        ty += 24
    ty += 10
    for line in caption_lines:
        cv.draw_text_centered(x + w // 2, ty, line, 2, CAPTION)
        ty += 16


def draw_page():
    cv = Canvas(W, H, PAPER)
    m = 28
    # Masthead.
    cv.draw_text_centered(W // 2, 30, "THE WORLD IN ONE PICTURE", 2, RED, tracking=2)
    cv.draw_text_centered(W // 2, 54, "FRIDAY 4 DECEMBER 2026", 6, INK)
    cv.fill_rect(m, 110, W - 2 * m, 4, RED)
    cv.draw_text_centered(W // 2, 124, "SIX STORIES THAT DEFINED THE DAY", 2, INK)
    # Story grid: 2 columns x 3 rows.
    pw, ph, gap = 476, 252, 16
    gy = 152
    for i, (band, pic, title, caption) in enumerate(STORIES):
        px = m + (i % 2) * (pw + gap)
        py = gy + (i // 2) * (ph + gap)
        draw_panel(cv, px, py, pw, ph, band, pic, title, caption)
    # Footer.
    cv.fill_rect(m, 950, W - 2 * m, 2, BORDER)
    cv.draw_text_centered(
        W // 2, 960,
        "Drawn from the day's news reports - no photographs, no borrowed images",
        2, CAPTION)
    return cv


# --- PNG encoding ------------------------------------------------------------
# Hand-rolled, deterministic: fixed compression level, no ancillary chunks,
# no timestamps, so identical input pixels always give identical bytes.

def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    data = png_bytes(draw_page())
    folder = os.path.dirname(out)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print("wrote %s: %d bytes sha256=%s"
          % (out, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main(sys.argv)
