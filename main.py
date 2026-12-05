#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Friday 4 December 2026.

A one-page newspaper front page that sums up 4 December 2026's world news
in a single 1024x1024 PNG. Drawn entirely in code: Python standard library
only (zlib + struct for the PNG encoder), a hand-built 5x7 bitmap font, and
small geometric pictograms. No network, no assets, no image file is read.

Run:  python3 main.py            (writes entry.png next to this file)
      MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.png)
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)   # warm newsprint
PANEL = (255, 255, 255)   # panel card
INK = (28, 26, 23)        # near-black text
MUTED = (110, 104, 92)    # secondary text
BORDER = (206, 198, 182)  # hairlines

# ---------------------------------------------------------------------------
# 5x7 bitmap font, drawn from scratch for this page. Each glyph is 7 rows of
# 5 bits; rows are top to bottom, '1' is an inked pixel. Lowercase letters
# sit on the same baseline with descenders on rows 5-6.
# ---------------------------------------------------------------------------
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
    'g': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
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
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "10001", "01111", "00001"),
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
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10001", "10001", "01010", "10100", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}

CHAR_W, CHAR_H = 6, 7  # glyph cell incl. 1px spacing


class Canvas:
    """A plain RGB pixel buffer with tiny vector helpers."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0, y0, t, t, color)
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
            half = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.fill_rect(cx - half, yy, half * 2 + 1, 1, color)

    def text(self, x, y, s, scale, color):
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                raise ValueError("no glyph for %r" % ch)
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == '1':
                        self.fill_rect(x + col * scale, y + row * scale,
                                       scale, scale, color)
            x += CHAR_W * scale
        return x

    def text_w(self, s, scale):
        return len(s) * CHAR_W * scale


def wrap(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    lines, cur = [], ""
    for word in text.split(" "):
        if len(word) > max_chars:  # hard-split a very long word
            if cur:
                lines.append(cur)
                cur = ""
            while len(word) > max_chars:
                lines.append(word[:max_chars])
                word = word[max_chars:]
            cur = word
            continue
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(kind, payload):
        out = struct.pack(">I", len(payload)) + kind + payload
        return out + struct.pack(">I", zlib.crc32(kind + payload) & 0xffffffff)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------------------
# Pictograms: one small geometric icon per story, drawn in the panel's
# accent colour inside a 56x56 box at the panel's bottom right.
# ---------------------------------------------------------------------------
def icon_parliament(c, x, y, col):
    # pediment, four columns, base
    c.line(x + 4, y + 16, x + 28, y + 2, col, 3)
    c.line(x + 52, y + 16, x + 28, y + 2, col, 3)
    c.fill_rect(x + 2, y + 16, 52, 4, col)
    for cx in (6, 19, 32, 45):
        c.fill_rect(x + cx, y + 22, 5, 22, col)
    c.fill_rect(x + 2, y + 46, 52, 4, col)
    c.fill_rect(x + 8, y + 50, 40, 3, col)


def icon_bubble(c, x, y, col):
    # speech bubble with an exclamation mark (scam warning)
    c.rect(x + 6, y + 6, 44, 34, col, 3)
    c.line(x + 16, y + 40, x + 12, y + 52, col, 3)
    c.line(x + 16, y + 40, x + 26, y + 40, col, 3)
    c.fill_rect(x + 25, y + 13, 6, 16, col)
    c.fill_rect(x + 25, y + 32, 6, 6, col)


def icon_lock(c, x, y, col):
    # padlock: shackle, body, keyhole
    c.rect(x + 18, y + 6, 20, 18, col, 4)
    c.fill_rect(x + 18, y + 18, 20, 6, col)
    c.fill_rect(x + 10, y + 22, 36, 26, col)
    c.disc(x + 28, y + 32, 4, PAPER)
    c.fill_rect(x + 26, y + 34, 4, 8, PAPER)


def icon_cross(c, x, y, col):
    # cross above a domed arch
    c.fill_rect(x + 25, y + 2, 6, 20, col)
    c.fill_rect(x + 17, y + 8, 22, 6, col)
    c.rect(x + 10, y + 26, 36, 26, col, 3)
    c.line(x + 10, y + 26, x + 28, y + 14, col, 3)
    c.line(x + 46, y + 26, x + 28, y + 14, col, 3)


def icon_wheat(c, x, y, col):
    # a stalk of wheat: central stem, paired grains
    c.fill_rect(x + 27, y + 6, 3, 46, col)
    for gy in (8, 18, 28):
        c.line(x + 27, y + gy + 4, x + 14, y + gy - 2, col, 3)
        c.line(x + 30, y + gy + 4, x + 43, y + gy - 2, col, 3)
    c.line(x + 27, y + 40, x + 16, y + 50, col, 3)
    c.line(x + 30, y + 40, x + 41, y + 50, col, 3)


def icon_chip(c, x, y, col):
    # microchip: body, die, pins
    for px in (12, 22, 32, 42):
        c.fill_rect(x + px, y + 2, 4, 8, col)
        c.fill_rect(x + px, y + 46, 4, 8, col)
        c.fill_rect(x + 2, y + px, 8, 4, col)
        c.fill_rect(x + 46, y + px, 8, 4, col)
    c.rect(x + 10, y + 10, 36, 36, col, 3)
    c.fill_rect(x + 21, y + 21, 14, 14, col)


ICONS = {
    "parliament": icon_parliament,
    "bubble": icon_bubble,
    "lock": icon_lock,
    "cross": icon_cross,
    "wheat": icon_wheat,
    "chip": icon_chip,
}

# ---------------------------------------------------------------------------
# The six stories. Every one happened, or was first reported, on Friday
# 4 December 2026, and was verified against wire/press reports that day:
#   1. India - parliament passes the women's reservation / delimitation
#      bills (Jagran Josh, Mathrubhumi, ABP Live, 4 Dec).
#   2. EU - Brussels accuses Meta of failing to protect users from scam
#      ads (South China Morning Post, 4 Dec 00:32).
#   3. UK - schools and hospitals to be banned from paying ransomware
#      demands (The Japan Times, 4 Dec).
#   4. Vatican - internal panel says the Church "gaslit" abuse victims
#      (South China Morning Post, 4 Dec 00:14).
#   5. Africa - UN seeks $2.8bn to fight hunger in the Horn of Africa
#      (Jagran Josh, 4 Dec).
#   6. USA - Trump speaks at the TSMC groundbreaking in Arizona and the
#      Reagan National Defense Forum in California (Reuters, 4 Dec).
# ---------------------------------------------------------------------------
STORIES = [
    dict(kicker="INDIA - POLITICS", accent=(198, 90, 32), icon="parliament",
         headline=["PARLIAMENT PASSES", "WOMEN'S QUOTA BILLS"],
         body="Both houses clear three bills paving the way for reserved "
              "seats for women in parliament and state assemblies.",
         source="SOURCE: JAGRAN JOSH"),
    dict(kicker="EUROPE - TECH", accent=(43, 94, 167), icon="bubble",
         headline=["EU ACCUSES META", "OVER SCAM ADS"],
         body="Brussels says Meta failed to assess the risks of scam ads "
              "and protect users, in a new crackdown on big tech.",
         source="SOURCE: SCMP"),
    dict(kicker="BRITAIN - CYBER", accent=(169, 50, 38), icon="lock",
         headline=["RANSOM PAYMENTS", "TO BE BANNED"],
         body="Schools and hospitals will be barred from paying ransomware "
              "demands under a new British crackdown on cyber-extortion.",
         source="SOURCE: JAPAN TIMES"),
    dict(kicker="VATICAN - FAITH", accent=(168, 124, 22), icon="cross",
         headline=["VATICAN PANEL: CHURCH", "'GASLIT' VICTIMS"],
         body="A Vatican review says survivors were repeatedly denied "
              "justice, and accuses Church leaders of gaslighting those "
              "who spoke up.",
         source="SOURCE: SCMP"),
    dict(kicker="AFRICA - AID", accent=(46, 110, 138), icon="wheat",
         headline=["UN SEEKS $2.8BN", "TO FIGHT HUNGER"],
         body="The UN appeals for $2.8 billion as famine risk grows across "
              "the Horn of Africa, with millions facing acute hunger.",
         source="SOURCE: JAGRAN JOSH"),
    dict(kicker="AMERICA - POLITICS", accent=(31, 56, 100), icon="chip",
         headline=["TRUMP AT TSMC PLANT", "AND DEFENSE FORUM"],
         body="The president speaks at the TSMC chip plant groundbreaking "
              "in Arizona, then at the Reagan National Defense Forum in "
              "California.",
         source="SOURCE: REUTERS"),
]


def draw_panel(c, x0, y0, w, h, story):
    c.fill_rect(x0, y0, w, h, PANEL)
    c.rect(x0, y0, w, h, BORDER, 1)
    c.fill_rect(x0, y0, w, 8, story["accent"])
    # kicker
    c.text(x0 + 18, y0 + 20, story["kicker"], 2, story["accent"])
    # headline, two lines at 3x
    hy = y0 + 48
    for line in story["headline"]:
        if c.text_w(line, 3) > w - 36:
            print("WARN headline too wide: %r" % line)
        c.text(x0 + 18, hy, line, 3, INK)
        hy += 27
    # body, wrapped at 2x, max 4 lines of 38 chars
    lines = wrap(story["body"], 38)
    if len(lines) > 4:
        print("WARN body wraps to %d lines: %r" % (len(lines), story["body"]))
    by = y0 + 116
    for line in lines:
        c.text(x0 + 18, by, line, 2, INK)
        by += 19
    # pictogram, bottom right
    ICONS[story["icon"]](c, x0 + w - 18 - 56, y0 + h - 18 - 56, story["accent"])
    # source line, bottom left
    c.text(x0 + 18, y0 + h - 32, story["source"], 2, MUTED)


def main():
    c = Canvas(W, H, PAPER)

    # ---- masthead ----
    title = "THE WORLD IN ONE DAY"
    c.text((W - c.text_w(title, 5)) // 2, 20, title, 5, INK)
    date = "FRIDAY, 4 DECEMBER 2026"
    c.text((W - c.text_w(date, 2)) // 2, 66, date, 2, (169, 50, 38))
    tag = "SIX STORIES FROM AROUND THE WORLD IN ONE PICTURE"
    c.text((W - c.text_w(tag, 2)) // 2, 92, tag, 2, MUTED)
    c.fill_rect(14, 116, W - 28, 3, INK)
    c.fill_rect(14, 122, W - 28, 1, INK)

    # ---- 2 x 3 grid of story panels ----
    pw, ph, gap, mx = 490, 264, 14, 14
    gy = 132
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        draw_panel(c, mx + col * (pw + gap), gy + row * (ph + gap),
                   pw, ph, story)

    # ---- footer ----
    foot = "Compiled from reports published on Friday 4 December 2026."
    c.text((W - c.text_w(foot, 2)) // 2, 968, foot, 2, MUTED)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    path = os.path.join(outdir, "entry.png") if outdir else "entry.png"
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    size = write_png(c, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
