#!/usr/bin/env python3
"""World news of Saturday 28 November 2026, drawn as one front page.

Stdlib only. Draws a 1024x1024 PNG to /output/entry.png with a fixed
palette and a hand-built 5x7 bitmap font, so two runs are byte-identical.
Stories were verified against Reuters, AP, CNN, USGS and Adobe Analytics
reporting of 28 November 2026 before this program was written.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (20, 33, 61)
RED = (180, 35, 24)
TEAL = (14, 124, 123)
OCHRE = (180, 120, 20)
SLATE = (62, 92, 138)
GREEN = (46, 125, 50)
GREY = (90, 96, 110)
WHITE = (255, 255, 255)
RULE = (20, 33, 61)

# 5x7 bitmap font. Each glyph is 7 rows of 5 cells, '#' on, '.' off.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
}

# Stories of 28 November 2026: (kicker, headline, fact, accent colour).
STORIES = [
    (
        "ISRAEL - POLITICS",
        "NETANYAHU OFFERS UNITY GOVERNMENT LED FIRST BY RIVAL EISENKOT",
        "Netanyahu says he will give up power first in a rotation deal. - Reuters",
        RED,
    ),
    (
        "GULF OF OMAN - SECURITY",
        "US FORCES DISABLE TANKER ACCUSED OF RUNNING IRAN BLOCKADE",
        "Ship stopped after warnings, US Central Command says. - Reuters",
        SLATE,
    ),
    (
        "MYANMAR - CONFLICT",
        "MYANMAR STRIKES KILL 49, HITTING A WEDDING AND A MARKET",
        "Residents say 21 died at a wedding in Mobye, 28 in Mrauk-U.",
        OCHRE,
    ),
    (
        "CALIFORNIA - EARTHQUAKE",
        "MAGNITUDE 5.0 QUAKE RATTLES LOS ANGELES",
        "9:30 a.m. tremor off Manhattan Beach shattered glass at LAX. - USGS",
        TEAL,
    ),
    (
        "ECONOMY - RETAIL",
        "BLACK FRIDAY ONLINE SALES HIT A RECORD $13.1 BILLION",
        "Online spending rose 11% on toys and AI gadgets. - Adobe Analytics",
        GREEN,
    ),
]


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, color):
    """Draw text left-aligned at (x, y). The font is uppercase only,
    so mixed-case input is uppercased here before drawing."""
    text = text.upper()
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            set_px(px, cx + col * scale + dx,
                                   y + row * scale + dy, color)
        cx += 6 * scale
    return cx


def draw_centered(px, cx, y, text, scale, color):
    draw_text(px, cx - text_width(text, scale) // 2, y, text, scale, color)


def set_px(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(px, x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(px, xx, yy, color)


def hline(px, x, y, w, color, thick=1):
    fill_rect(px, x, y, w, thick, color)


def wrap(text, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(px, x, y, w, story, number, head_scale, fact_scale):
    """One story row: colour chip with number, kicker, headline, fact."""
    kicker, headline, fact, accent = story
    fill_rect(px, x, y, 108, 118, accent)
    draw_centered(px, x + 54, y + 34, str(number), 7, WHITE)
    tx = x + 128
    tw = w - 128
    draw_text(px, tx, y + 2, kicker, 2, RED)
    lines = wrap(headline, tw // (6 * head_scale))
    yy = y + 24
    for ln in lines:
        draw_text(px, tx, yy, ln, head_scale, INK)
        yy += 7 * head_scale + 4
    facts = wrap(fact, tw // (6 * fact_scale))
    for ln in facts:
        draw_text(px, tx, yy, ln, fact_scale, GREY)
        yy += 7 * fact_scale + 3
    return yy


def build():
    px = bytearray(PAPER * (W * H))
    # Outer frame.
    fill_rect(px, 0, 0, W, 10, INK)
    fill_rect(px, 0, H - 10, W, 10, INK)
    fill_rect(px, 0, 0, 10, H, INK)
    fill_rect(px, W - 10, 0, 10, H, INK)

    # Masthead.
    draw_centered(px, W // 2, 34, "THE WORLD IN ONE PAGE", 6, INK)
    hline(px, 36, 128, W - 72, RED, 5)
    draw_centered(px, W // 2, 148, "SATURDAY, 28 NOVEMBER 2026", 3, RED)
    draw_centered(px, W // 2, 176,
                  "FIVE STORIES THAT DEFINED THE DAY", 2, GREY)
    hline(px, 36, 206, W - 72, INK, 3)

    # Lead story: full width, larger headline.
    lead = STORIES[0]
    draw_text(px, 36, 228, lead[0], 2, RED)
    lines = wrap(lead[1], (W - 72) // (6 * 4))
    yy = 252
    for ln in lines:
        draw_text(px, 36, yy, ln, 4, INK)
        yy += 7 * 4 + 5
    for ln in wrap(lead[2], (W - 72) // (6 * 2)):
        draw_text(px, 36, yy, ln, 2, GREY)
        yy += 7 * 2 + 3
    hline(px, 36, yy + 12, W - 72, INK, 2)

    # Remaining four stories as rows.
    y = yy + 30
    for i, story in enumerate(STORIES[1:], start=2):
        draw_block(px, 36, y, W - 72, story, i, 3, 2)
        y += 136
        if i < 5:
            hline(px, 36, y - 12, W - 72, (200, 192, 172), 1)

    # Footer: sources and the date, restated so the day is unmistakable.
    hline(px, 36, 940, W - 72, INK, 3)
    draw_centered(px, W // 2, 956,
                  "SOURCES: REUTERS - AP - CNN - USGS - ADOBE ANALYTICS", 2, INK)
    draw_centered(px, W // 2, 980,
                  "ALL FIVE STORIES HAPPENED OR WERE FIRST REPORTED ON 28 NOV 2026",
                  2, RED)
    return px


def write_png(px, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    px = build()
    size = write_png(px, out)
    print("wrote %s (%d bytes)" % (out, size))


if __name__ == "__main__":
    main()
