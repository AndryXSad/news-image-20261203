"""Draw Thursday 3 December 2026's world news as one 1024x1024 front-page image.

Pure Python 3.13 standard library (os, struct, zlib, binascii). No network,
no files read, no randomness, no clock: every run writes identical bytes.

The picture is a newspaper front page: a masthead naming the day, a lead
story (Kyiv), four half-page stories (China's space weapon, Kim and Xi,
the UN Lebanon report, the EU shadow-fleet boarding), two briefs
(Cape Town, Myanmar) and an ALSO ticker. Every headline was checked
against wire and newspaper reporting of 3 December 2026.
"""

import binascii
import math
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (246, 241, 227)
WHITE = (255, 255, 255)
NAVY = (22, 35, 60)
NAVY_LIGHT = (44, 62, 96)
INK = (28, 32, 40)
GREY = (92, 96, 104)
RED = (178, 44, 32)
GOLD = (212, 160, 60)
GOLD_LIGHT = (232, 196, 110)
TEAL = (24, 110, 96)
SKY = (126, 178, 214)
ORANGE = (232, 122, 36)
YELLOW = (244, 196, 66)
SMOKE = (150, 150, 148)

# ---------------------------------------------------------------- font ----
# A 5x7 bitmap font, one row string per glyph row. Only the characters the
# headlines use are defined; anything else renders as a blank.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}

BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per char cell)."""
    return len(text) * 6 * scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(background * (width * height))

    def _set(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = color[0]
            self.pixels[i + 1] = color[1]
            self.pixels[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if yy < 0 or yy >= self.height:
                continue
            base = (yy * self.width + max(x, 0)) * 3
            span = min(x + w, self.width) - max(x, 0)
            if span <= 0:
                continue
            self.pixels[base:base + span * 3] = bytes(color) * span

    def border(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self._set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            for xx in range(cx - half, cx + half + 1):
                self._set(xx, yy, color)

    def ring(self, cx, cy, r, color, thick=3, inner=None):
        self.disc(cx, cy, r, color)
        self.disc(cx, cy, r - thick, inner if inner is not None else PAPER)

    def poly(self, points, color):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if not points:
            return
        ys = [p[1] for p in points]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    t = (yy - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for xx in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self._set(xx, yy, color)

    def text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def para(self, x, y, text, scale, color, max_width, leading=None):
        """Draw wrapped text; returns the y just below the last line."""
        if leading is None:
            leading = 7 * scale + 3
        for line in wrap_text(text, scale, max_width):
            self.text(x, y, line, scale, color)
            y += leading
        return y


# ------------------------------------------------------------------ png ----
def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for yy in range(canvas.height):
        raw.append(0)
        raw += canvas.pixels[yy * stride:(yy + 1) * stride]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------- icons ----
# Small flat pictograms, one per story, drawn only from rectangles,
# lines, discs and polygons so the picture needs no image files.


def icon_skyline(cv, x, y, w, h):
    """City skyline at dusk with an explosion over it (Kyiv)."""
    base = y + h
    cv.rect(x, base - 6, w, 6, NAVY_LIGHT)
    towers = [(0, 0.62), (0.16, 0.45), (0.34, 0.70), (0.50, 0.38),
              (0.68, 0.58), (0.84, 0.48)]
    for fx, fh in towers:
        tw = int(w * 0.15)
        th = int(h * fh)
        tx = x + int(w * fx)
        cv.rect(tx, base - 6 - th, tw, th, NAVY)
        for wy in range(base - 6 - th + 8, base - 12, 16):
            for wx in range(tx + 4, tx + tw - 4, 10):
                cv.rect(wx, wy, 4, 5, GOLD_LIGHT)
    # Blast starburst above the middle tower.
    cx, cy = x + int(w * 0.58), y + int(h * 0.30)
    star = []
    for i in range(16):
        ang = math.pi * i / 8.0
        r = 34 if i % 2 == 0 else 15
        star.append((int(cx + r * math.cos(ang)),
                     int(cy + r * math.sin(ang))))
    cv.poly(star, ORANGE)
    cv.disc(cx, cy, 12, YELLOW)
    cv.disc(cx - 26, cy + 26, 10, SMOKE)
    cv.disc(cx + 30, cy + 20, 8, SMOKE)
    cv.disc(cx - 8, cy + 34, 7, SMOKE)


def icon_satellite(cv, x, y, w, h):
    """A satellite with two solar panels crossing a starry panel."""
    cx, cy = x + w // 2, y + h // 2
    for sx, sy in [(x + 8, y + 10), (x + w - 14, y + 26), (x + 20, y + h - 12),
                   (x + w - 30, y + h - 30), (x + w // 2, y + 8)]:
        cv.disc(sx, sy, 2, GOLD_LIGHT)
    cv.poly([(cx - 52, cy + 26), (cx - 18, cy - 8), (cx - 6, cy + 4),
             (cx - 40, cy + 38)], NAVY_LIGHT)
    cv.poly([(cx + 52, cy - 26), (cx + 18, cy + 8), (cx + 6, cy - 4),
             (cx + 40, cy - 38)], NAVY_LIGHT)
    cv.line(cx - 52, cy + 26, cx - 18, cy - 8, GOLD, 2)
    cv.line(cx + 52, cy - 26, cx + 18, cy + 8, GOLD, 2)
    cv.poly([(cx - 16, cy - 16), (cx + 16, cy - 16), (cx + 22, cy + 10),
             (cx - 10, cy + 22)], GOLD)
    cv.rect(cx - 16, cy - 16, 32, 6, YELLOW)
    cv.disc(cx + 26, cy - 18, 7, SKY)
    cv.line(cx + 22, cy - 12, cx + 14, cy - 4, SKY, 3)


def icon_train(cv, x, y, w, h):
    """Front of an armoured train on its rails (Kim's Beijing trip)."""
    cx = x + w // 2
    base = y + h
    cv.line(x + 6, base - 4, x + w - 6, base - 4, INK, 3)
    cv.line(x + 6, base - 14, x + w - 6, base - 14, INK, 2)
    for tx in range(x + 14, x + w - 10, 18):
        cv.line(tx, base - 14, tx, base - 4, INK, 2)
    cv.rect(cx - 46, y + 18, 92, 96, RED)
    cv.rect(cx - 46, y + 18, 92, 14, NAVY)
    cv.poly([(cx - 34, y + 42), (cx + 34, y + 42), (cx + 26, y + 72),
             (cx - 26, y + 72)], SKY)
    cv.line(cx, y + 42, cx, y + 72, WHITE, 2)
    cv.disc(cx - 28, y + 94, 7, YELLOW)
    cv.disc(cx + 28, y + 94, 7, YELLOW)
    cv.rect(cx - 46, y + 108, 92, 6, NAVY)
    cv.rect(cx - 52, y + 6, 8, 12, GOLD)
    cv.rect(cx + 44, y + 6, 8, 12, GOLD)


def icon_scales(cv, x, y, w, h):
    """Balanced scales of justice (UN report)."""
    cx, cy = x + w // 2, y + h // 2
    cv.rect(cx - 3, cy - 44, 6, 88, NAVY)
    cv.rect(cx - 22, cy + 44, 44, 8, NAVY)
    cv.line(cx - 46, cy - 30, cx + 46, cy - 30, NAVY, 4)
    cv.disc(cx, cy - 30, 6, GOLD)
    for side in (-1, 1):
        px = cx + side * 40
        cv.line(px, cy - 30, px - 16, cy - 2, NAVY, 2)
        cv.line(px, cy - 30, px + 16, cy - 2, NAVY, 2)
        cv.poly([(px - 20, cy - 2), (px + 20, cy - 2), (px, cy + 16)], GOLD)
    cv.disc(cx, cy - 44, 5, RED)


def icon_tanker(cv, x, y, w, h):
    """An oil tanker on waves, flagless (shadow fleet)."""
    cx = x + w // 2
    base = y + int(h * 0.62)
    cv.poly([(cx - 62, base), (cx + 62, base), (cx + 48, base + 30),
             (cx - 48, base + 30)], NAVY)
    cv.rect(cx - 62, base - 6, 124, 6, RED)
    cv.rect(cx - 44, base - 30, 30, 24, WHITE)
    cv.rect(cx - 8, base - 30, 26, 24, WHITE)
    cv.rect(cx + 28, base - 44, 12, 38, RED)
    cv.rect(cx + 28, base - 50, 12, 6, INK)
    for wy in (base + 44, base + 58, base + 72):
        for wx in range(x + 4, x + w - 4, 22):
            cv.line(wx, wy, wx + 12, wy, SKY, 3)
    cv.line(cx + 52, base - 62, cx + 52, base - 34, INK, 2)
    cv.poly([(cx + 52, base - 62), (cx + 70, base - 56), (cx + 52, base - 50)],
            GOLD)


def icon_magnifier(cv, x, y, w, h):
    """A magnifying glass over a file (Cape Town investigation)."""
    cx, cy = x + w // 2, y + h // 2 - 6
    cv.ring(cx, cy, 30, NAVY, 7, WHITE)
    cv.line(cx + 20, cy + 20, cx + 38, cy + 38, NAVY, 7)
    cv.text(cx - 9, cy - 8, "?", 2, NAVY)
    cv.rect(x + 10, y + h - 22, w - 20, 4, GOLD)


def icon_bus(cv, x, y, w, h):
    """A side view of a bus (Myanmar crash)."""
    cx = x + w // 2
    base = y + int(h * 0.68)
    cv.rect(cx - 52, base - 34, 104, 34, TEAL)
    cv.rect(cx - 52, base - 34, 104, 8, NAVY)
    for wx in range(cx - 46, cx + 44, 20):
        cv.rect(wx, base - 26, 14, 14, SKY)
    cv.rect(cx + 34, base - 26, 14, 14, YELLOW)
    cv.disc(cx - 30, base + 2, 9, INK)
    cv.disc(cx + 30, base + 2, 9, INK)
    cv.disc(cx - 30, base + 2, 4, GREY)
    cv.disc(cx + 30, base + 2, 4, GREY)
    cv.line(x + 6, base + 12, x + w - 6, base + 12, INK, 3)


# --------------------------------------------------------------- layout ----
def panel(cv, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.border(x, y, w, h, NAVY, 2)


def half_panel(cv, x, y, w, h, kicker, headline, deck, accent, icon):
    panel(cv, x, y, w, h)
    cv.text(x + 16, y + 14, kicker, 2, accent)
    head_lines = wrap_text(headline, 3, 300)
    yy = y + 40
    for line in head_lines:
        cv.text(x + 16, yy, line, 3, NAVY)
        yy += 24
    yy += 8
    for line in wrap_text(deck, 2, 300):
        cv.text(x + 16, yy, line, 2, GREY)
        yy += 17
    icon(cv, x + w - 150, y + 52, 134, 120)


def draw():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Masthead: the paper's name, the day, and what the picture is.
    cv.rect(0, 0, WIDTH, 116, NAVY)
    cv.rect(0, 116, WIDTH, 4, GOLD)
    cv.text(24, 14, "THE WORLD IN ONE PICTURE", 2, GOLD_LIGHT)
    cv.text(24, 40, "THURSDAY 3 DECEMBER 2026", 5, WHITE)
    cv.disc(946, 58, 34, TEAL)
    cv.line(946, 24, 946, 92, WHITE, 2)
    cv.line(912, 58, 980, 58, WHITE, 2)
    cv.ring(946, 58, 34, WHITE, 2, TEAL)
    cv.disc(930, 44, 5, GOLD_LIGHT)
    cv.text(24, 90, "WORLD NEWS - ONE DAY, ONE IMAGE", 2, (200, 205, 215))

    # Lead story: Kyiv.
    panel(cv, 24, 128, 976, 268)
    cv.text(44, 146, "UKRAINE - LEAD STORY", 2, RED)
    cv.rect(44, 168, 120, 3, RED)
    yy = 180
    for line in ("KYIV HIT AGAIN AS", "STRIKES KILL 9"):
        cv.text(44, yy, line, 4, NAVY)
        yy += 32
    yy += 10
    for line in wrap_text(
            "GERMAN EMBASSY DAMAGED IN A SECOND DAY OF ATTACKS "
            "ON THE CAPITAL", 2, 560):
        cv.text(44, yy, line, 2, GREY)
        yy += 17
    icon_skyline(cv, 648, 150, 320, 220)

    # Second row: space weapon, then Kim and Xi.
    half_panel(cv, 24, 408, 476, 224, "SPACE", "PENTAGON: CHINA "
               "TESTED A SPACE WEAPON", "KINETIC SYSTEM IN LOW "
               "ORBIT, US SAYS", RED, icon_satellite)
    half_panel(cv, 524, 408, 476, 224, "CHINA", "KIM AND XI PLEDGE "
               "CLOSER TIES", "FIRST STATE VISIT BY A NORTH KOREAN "
               "LEADER IN 44 YEARS", RED, icon_train)

    # Third row: the UN report, then the shadow fleet.
    half_panel(cv, 24, 644, 476, 224, "LEBANON", "UN: WAR CRIMES "
               "IN LEBANON", "REPORT FINDS ISRAEL AND HEZBOLLAH MAY "
               "HAVE COMMITTED WAR CRIMES", RED, icon_scales)
    half_panel(cv, 524, 644, 476, 224, "ARABIAN SEA", "EU BOARDS "
               "'SHADOW FLEET' TANKER", "FIRST ARABIAN SEA BOARDING; "
               "SHIP SAILED FLAGLESS", RED, icon_tanker)

    # Fourth row: two briefs.
    for x, kicker, headline, deck in (
            (24, "SOUTH AFRICA", "122 BODIES FOUND IN CAPE TOWN",
             "POLICE PROBE FUNERAL PARLOUR FRAUD"),
            (524, "MYANMAR", "BUS CRASH KILLS 24 IN MYANMAR",
             "STUDENTS AMONG THE DEAD")):
        panel(cv, x, 880, 476, 80)
        cv.rect(x, 880, 6, 80, GOLD)
        cv.text(x + 20, 890, kicker, 2, RED)
        cv.text(x + 20, 912, headline, 2, NAVY)
        cv.text(x + 20, 934, deck, 2, GREY)

    # Ticker: three more stories from the day.
    cv.rect(0, 968, WIDTH, 56, NAVY)
    cv.text(24, 971, "ALSO: EL SALVADOR OPENS MASS TRIAL OF 560 "
            "GANG SUSPECTS", 2, GOLD_LIGHT)
    cv.text(24, 987, "TRIBUTES POUR IN FOR BUFFETT, 96 - PANTONE "
            "PICKS 'AQUA SPLASH'", 2, WHITE)
    cv.text(24, 1003, "OPENAI COUNTERSUES APPLE", 2, WHITE)

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
