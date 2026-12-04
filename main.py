#!/usr/bin/env python3
"""Draw one picture summarising the world news of Friday 4 December 2026.

Standard library only, no network access, deterministic output:
running it twice produces a byte-identical PNG.

Usage:  python3 main.py [output-path]
Default output is /output/entry.png (falling back to ./entry.png when
/output does not exist, e.g. when run locally for a quick check).
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
CREAM = (246, 241, 227)
NAVY = (20, 38, 74)
NAVY_DARK = (13, 25, 50)
GOLD = (212, 175, 55)
WHITE = (255, 255, 255)
INK = (28, 32, 40)
MUTED = (90, 96, 110)
CARD_LINE = (214, 206, 188)
RED = (178, 34, 34)
SAFFRON = (232, 126, 32)
TEAL = (0, 128, 128)
SKY = (70, 130, 200)
GREEN = (46, 139, 60)
YELLOW = (244, 196, 48)
BROWN = (120, 72, 32)

# ------------------------------------------------------------- bitmap font --
# 5x7 glyphs, rows top to bottom, '#' = ink.
FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("###  ", "#  # ", "#   #", "#   #", "#   #", "#  # ", "###  "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    '0': (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    '.': ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ',': ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    "'": ("  #  ", "  #  ", "  #  ", "     ", "     ", "     ", "     "),
    '-': ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    ':': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    '$': ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    '%': ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    '/': ("    #", "   # ", "   # ", "  #  ", "  #  ", " #   ", "#    "),
    '&': (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    '(': ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ')': (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    '+': ("     ", "  #  ", "  #  ", " ### ", "  #  ", "  #  ", "     "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '?': (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    '=': ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


# ------------------------------------------------------------------ canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, thick=3):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - thick) ** 2 <= d2 <= r * r:
                    self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # Fill a triangle by scanlines.
        ys = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys

        def interp(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(ay, cy + 1):
            if y < by:
                xl = interp(ax, ay, bx, by, y)
                xr = interp(ax, ay, cx, cy, y)
            else:
                xl = interp(bx, by, cx, cy, y)
                xr = interp(ax, ay, cx, cy, y)
            if xl > xr:
                xl, xr = xr, xl
            for x in range(int(xl), int(xr) + 1):
                self.set(x, y, c)

    def text(self, x, y, s, scale, c):
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch.upper(), FONT[' '])
            ox = x + ci * 6 * scale
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == '#':
                        self.rect(ox + col * scale, y + row * scale,
                                  scale, scale, c)

    def text_centred(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)


def wrap(text, max_chars):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

# -------------------------------------------------------------- pictograms --
def pic_train(cv, x, y):
    # Armoured train with two flags: Kim's state visit to China.
    cv.line(x + 20, y + 18, x + 20, y + 52, INK, 3)          # flag pole
    cv.rect(x + 23, y + 18, 46, 26, RED)                     # red flag
    cv.disc(x + 46, y + 31, 7, YELLOW)                       # star
    cv.rect(x + 8, y + 52, 150, 66, (34, 90, 52))            # train body
    cv.rect(x + 8, y + 44, 150, 10, (24, 64, 38))            # roof
    for wx in (x + 22, x + 52, x + 82, x + 112):
        cv.rect(wx, y + 62, 22, 22, (250, 220, 120))         # windows
    cv.rect(x + 136, y + 62, 14, 22, (250, 220, 120))
    cv.rect(x + 8, y + 92, 150, 8, GOLD)                     # stripe
    for wx in (x + 30, x + 70, x + 110, x + 140):
        cv.disc(wx, y + 126, 11, INK)                        # wheels
        cv.disc(wx, y + 126, 4, (200, 200, 200))
    cv.line(x + 4, y + 140, x + 164, y + 140, INK, 3)        # track


def pic_parliament(cv, x, y):
    # Parliament building with a dome and a small tricolour flag.
    cv.line(x + 84, y + 6, x + 84, y + 34, INK, 3)
    cv.rect(x + 87, y + 6, 40, 12, SAFFRON)
    cv.rect(x + 87, y + 18, 40, 12, WHITE)
    cv.rect(x + 87, y + 30, 40, 12, GREEN)
    cv.ellipse(x + 84, y + 58, 34, 26, (90, 60, 140))        # dome
    cv.rect(x + 50, y + 58, 68, 10, (90, 60, 140))
    cv.rect(x + 40, y + 68, 88, 34, (200, 190, 220))         # hall
    for cx in (x + 50, x + 70, x + 90, x + 110):
        cv.rect(cx, y + 70, 8, 30, WHITE)                    # columns
    cv.rect(x + 30, y + 102, 108, 8, (160, 150, 170))        # steps
    cv.rect(x + 22, y + 110, 124, 8, (140, 130, 150))
    cv.rect(x + 14, y + 118, 140, 8, (120, 110, 130))


def pic_chip(cv, x, y):
    # A computer chip: Nvidia's chief grilled in the US Senate.
    for i in range(5):
        cv.rect(x + 28 + i * 22, y + 8, 8, 18, INK)          # top pins
        cv.rect(x + 28 + i * 22, y + 124, 8, 18, INK)        # bottom pins
        cv.rect(x + 8, y + 28 + i * 22, 18, 8, INK)          # left pins
        cv.rect(x + 124, y + 28 + i * 22, 18, 8, INK)        # right pins
    cv.rect(x + 26, y + 26, 116, 116, (30, 30, 40))          # chip body
    cv.rect(x + 26, y + 26, 116, 8, (70, 70, 90))
    cv.rect(x + 52, y + 52, 64, 64, TEAL)                    # die
    cv.text_centred(x + 84, y + 72, "AI", 4, WHITE)


def pic_sun_waves(cv, x, y):
    # Record El Nino: blazing sun over hot ocean waves.
    for ang in range(0, 360, 30):
        import math
        r0, r1 = 34, 52
        a = math.radians(ang)
        cv.line(x + 84 + int(r0 * math.cos(a)), y + 52 + int(r0 * math.sin(a)),
                x + 84 + int(r1 * math.cos(a)), y + 52 + int(r1 * math.sin(a)),
                YELLOW, 5)
    cv.disc(x + 84, y + 52, 30, (255, 150, 30))
    cv.disc(x + 84, y + 52, 22, YELLOW)
    # Wavy ocean lines.
    import math
    for wy, col in ((y + 108, SKY), (y + 126, (40, 100, 180)),
                    (y + 144, SKY)):
        prev = None
        for wx in range(x + 8, x + 162, 4):
            wyy = wy + int(5 * math.sin((wx - x) / 14.0))
            if prev is not None:
                cv.line(prev[0], prev[1], wx, wyy, col, 5)
            prev = (wx, wyy)


def pic_shield(cv, x, y):
    # A shield under attack: Russia strikes Ukraine for a third day.
    cv.triangle(x + 84, y + 8, x + 30, y + 34, x + 138, y + 34, (40, 90, 180))
    cv.rect(x + 30, y + 34, 108, 44, (40, 90, 180))
    cv.ellipse(x + 84, y + 78, 54, 30, (40, 90, 180))
    cv.rect(x + 30, y + 62, 108, 16, (40, 90, 180))
    # Yellow burst / explosion marks.
    for (bx, by, ex, ey) in ((x + 20, y + 20, x + 2, y + 2),
                             (x + 148, y + 20, x + 166, y + 2),
                             (x + 12, y + 70, x - 4, y + 70),
                             (x + 156, y + 70, x + 172, y + 70),
                             (x + 40, y + 120, x + 28, y + 142),
                             (x + 128, y + 120, x + 140, y + 142)):
        cv.line(bx, by, ex, ey, YELLOW, 6)
    cv.disc(x + 84, y + 60, 16, YELLOW)
    cv.disc(x + 84, y + 60, 9, (255, 200, 60))


def pic_bowl(cv, x, y):
    # A bowl of food and a wheat stalk: the UN hunger appeal.
    cv.line(x + 60, y + 20, x + 52, y + 44, MUTED, 4)         # steam
    cv.line(x + 84, y + 16, x + 84, y + 44, MUTED, 4)
    cv.line(x + 108, y + 20, x + 116, y + 44, MUTED, 4)
    cv.ellipse(x + 84, y + 78, 62, 34, (200, 90, 60))        # bowl
    cv.rect(x + 22, y + 44, 124, 34, (200, 90, 60))
    cv.rect(x + 22, y + 44, 124, 8, (230, 130, 90))
    cv.rect(x + 64, y + 112, 40, 10, (150, 60, 40))          # foot
    # Wheat stalk.
    cv.line(x + 148, y + 130, x + 148, y + 30, GREEN, 4)
    for wy in (44, 62, 80, 98):
        cv.ellipse(x + 136, y + wy, 10, 6, YELLOW)
        cv.ellipse(x + 160, y + wy, 10, 6, YELLOW)
    cv.ellipse(x + 148, y + 30, 8, 12, YELLOW)


# ------------------------------------------------------------------ layout --
STORIES = [
    ("KIM HEADS HOME", RED, pic_train,
     "North Korea's leader ends his first state visit to China in 44 years."),
    ("INDIA'S WOMEN BILL", SAFFRON, pic_parliament,
     "Parliament passes women's reservation and delimitation bills."),
    ("HUANG GRILLED", TEAL, pic_chip,
     "Nvidia chief faces the US Senate over China chip ties."),
    ("RECORD EL NINO", GOLD, pic_sun_waves,
     "Strongest ever recorded, set to peak this winter, the UN says."),
    ("UKRAINE HIT AGAIN", SKY, pic_shield,
     "Russia strikes Ukraine for a third straight day."),
    ("HUNGER APPEAL", GREEN, pic_bowl,
     "UN seeks $2.8bn to fight famine in the Horn of Africa."),
]


def draw(cv):
    cv.rect(0, 0, W, H, CREAM)
    # Header.
    cv.rect(0, 0, W, 168, NAVY)
    cv.rect(0, 164, W, 4, GOLD)
    cv.text_centred(W // 2, 24, "THE WORLD IN ONE PICTURE", 2, (180, 200, 230))
    cv.text_centred(W // 2, 56, "FRIDAY 4 DECEMBER 2026", 6, WHITE)
    cv.text_centred(W // 2, 128, "SIX STORIES THAT DEFINED THE DAY", 2, GOLD)

    # Story cards: 2 columns x 3 rows.
    cw, ch, gap, top = 488, 258, 16, 184
    for i, (title, accent, pic, body) in enumerate(STORIES):
        cx = 16 + (i % 2) * (cw + gap)
        cy = top + (i // 2) * (ch + 14)
        cv.rect(cx, cy, cw, ch, WHITE)
        cv.rect(cx, cy, cw, ch, CARD_LINE)  # placeholder, overdrawn below
        cv.rect(cx + 1, cy + 1, cw - 2, ch - 2, WHITE)
        cv.rect(cx, cy, cw, 10, accent)
        cv.text(cx + 16, cy + 24, title, 3, INK)
        pic(cv, cx + 16, cy + 66)
        bx = cx + 206
        for li, line in enumerate(wrap(body, 21)):
            cv.text(bx, cy + 84 + li * 20, line, 2, MUTED)
        tag = ["ASIA", "ASIA", "TECH", "CLIMATE", "EUROPE", "AFRICA"][i]
        cv.rect(bx, cy + 196, text_width(tag, 2) + 16, 22, accent)
        cv.text(bx + 8, cy + 200, tag, 2, WHITE)

    # Footer.
    cv.text_centred(W // 2, 996,
                    "SOURCES: REUTERS - UNITED NATIONS - INDIAN PARLIAMENT - US SENATE",
                    2, MUTED)


# -------------------------------------------------------------- PNG writer --
def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(ctype, data):
        out = struct.pack(">I", len(data)) + ctype + data
        out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    if not os.path.isdir(os.path.dirname(out) or "."):
        out = "entry.png"
    cv = Canvas(W, H, CREAM)
    draw(cv)
    write_png(cv, out)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
