#!/usr/bin/env python3
"""Sum up 29 November 2026 world news in one image.

Pure Python 3 standard library only. No network. Deterministic:
running twice writes the same bytes to /output/entry.png.

Output: 1024x1024 PNG, <= 1 MiB.
Run: python3 main.py
"""
import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024

# Colours (R, G, B)
PAPER = (248, 245, 238)
INK = (15, 23, 42)
NAVY = (11, 31, 58)
NAVY2 = (18, 48, 88)
RED = (192, 57, 43)
WHITE = (255, 255, 255)
GREY = (90, 100, 115)
LIGHT = (235, 232, 225)
CARD = (255, 255, 255)

# 5x7 bitmap font, uppercase only. Each glyph: 7 rows of 5 chars.
FONT = {
    "A": ("01110","10001","10001","11111","10001","10001","10001"),
    "B": ("11110","10001","10001","11110","10001","10001","11110"),
    "C": ("01110","10001","10000","10000","10000","10001","01110"),
    "D": ("11110","10001","10001","10001","10001","10001","11110"),
    "E": ("11111","10000","10000","11110","10000","10000","11111"),
    "F": ("11111","10000","10000","11110","10000","10000","10000"),
    "G": ("01110","10001","10000","10111","10001","10001","01111"),
    "H": ("10001","10001","10001","11111","10001","10001","10001"),
    "I": ("01110","00100","00100","00100","00100","00100","01110"),
    "J": ("00111","00010","00010","00010","00010","10010","01100"),
    "K": ("10001","10010","10100","11000","10100","10010","10001"),
    "L": ("10000","10000","10000","10000","10000","10000","11111"),
    "M": ("10001","11011","10101","10101","10001","10001","10001"),
    "N": ("10001","11001","10101","10011","10001","10001","10001"),
    "O": ("01110","10001","10001","10001","10001","10001","01110"),
    "P": ("11110","10001","10001","11110","10000","10000","10000"),
    "Q": ("01110","10001","10001","10001","10101","10010","01101"),
    "R": ("11110","10001","10001","11110","10100","10010","10001"),
    "S": ("01111","10000","10000","01110","00001","00001","11110"),
    "T": ("11111","00100","00100","00100","00100","00100","00100"),
    "U": ("10001","10001","10001","10001","10001","10001","01110"),
    "V": ("10001","10001","10001","10001","10001","01010","00100"),
    "W": ("10001","10001","10001","10101","10101","10101","01010"),
    "X": ("10001","10001","01010","00100","01010","10001","10001"),
    "Y": ("10001","10001","01010","00100","00100","00100","00100"),
    "Z": ("11111","00001","00010","00100","01000","10000","11111"),
    "0": ("01110","10001","10011","10101","11001","10001","01110"),
    "1": ("00100","01100","00100","00100","00100","00100","01110"),
    "2": ("01110","10001","00001","00110","01000","10000","11111"),
    "3": ("11111","00010","00100","00010","00001","10001","01110"),
    "4": ("00010","00110","01010","10010","11111","00010","00010"),
    "5": ("11111","10000","11110","00001","00001","10001","01110"),
    "6": ("00110","01000","10000","11110","10001","10001","01110"),
    "7": ("11111","00001","00010","00100","01000","01000","01000"),
    "8": ("01110","10001","10001","01110","10001","10001","01110"),
    "9": ("01110","10001","10001","01111","00001","00010","01100"),
    " ": ("00000","00000","00000","00000","00000","00000","00000"),
    ".": ("00000","00000","00000","00000","00000","01100","01100"),
    ",": ("00000","00000","00000","00000","01100","00100","01000"),
    ":": ("00000","01100","01100","00000","01100","01100","00000"),
    ";": ("00000","01100","01100","00000","01100","00100","01000"),
    "-": ("00000","00000","00000","01110","00000","00000","00000"),
    "'": ("00100","00100","01000","00000","00000","00000","00000"),
    "/": ("00001","00010","00010","00100","01000","01000","10000"),
    "(": ("00010","00100","01000","01000","01000","00100","00010"),
    ")": ("01000","00100","00010","00010","00010","00100","01000"),
    "%": ("11001","11010","00010","00100","01000","01011","10011"),
    "$": ("00100","01111","10100","01110","00101","11110","00100"),
    "&": ("01100","10010","10100","01000","10101","10010","01101"),
    "!": ("00100","00100","00100","00100","00100","00000","00100"),
    "?": ("01110","10001","00001","00110","00100","00000","00100"),
    "+": ("00000","00100","00100","01110","00100","00100","00000"),
    "=": ("00000","00000","11111","00000","11111","00000","00000"),
    "*": ("00000","10101","01110","11111","01110","10101","00000"),
}

CARDS = [
    {
        "tag": "SPAIN  -  ELECTION",
        "color": (192, 57, 43),
        "headline": "SANCHEZ CONCEDES AS RIGHT WINS SPAIN",
        "body": "PP and Vox head for a 178-seat majority, ending eight years of Socialist rule. Housing and immigration dominated the snap vote.",
    },
    {
        "tag": "ALASKA  -  QUAKE",
        "color": (21, 101, 160),
        "headline": "7.5 QUAKE OFF ALASKA, TSUNAMI WARNING",
        "body": "A powerful tremor hits the Aleutian Islands. A tsunami warning is issued as officials watch the Pacific coast.",
    },
    {
        "tag": "GAZA  -  CEASEFIRE",
        "color": (27, 122, 90),
        "headline": "ISRAEL APPROVES GAZA STABILISATION FORCE",
        "body": "Pilot entry of a foreign force to disarm Hamas is approved under the October ceasefire deal.",
    },
    {
        "tag": "TAIWAN  -  VOTE",
        "color": (120, 72, 160),
        "headline": "TAIWAN VOTES: DPP WINS 10 OF 22 RACES",
        "body": "Voters also back ending the nuclear-free homeland policy. Beijing insists on reunification.",
    },
    {
        "tag": "PAKISTAN / SAUDI",
        "color": (180, 120, 20),
        "headline": "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
        "body": "Deployment under a new defence pact after Houthi attacks. Riyadh intercepts missiles in Yemen.",
    },
    {
        "tag": "CALIFORNIA  -  QUAKE",
        "color": (200, 80, 40),
        "headline": "5.0 QUAKE RATTLES LOS ANGELES",
        "body": "Tremor off Manhattan Beach is followed by more than 90 aftershocks. No major damage reported.",
    },
]


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i], self.pix[i + 1], self.pix[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.pix[i], self.pix[i + 1], self.pix[i + 2] = color

    def rect(self, x, y, w, h, color, t=2):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def text_width(self, text, scale):
        return len(text) * (5 * scale + scale) - scale

    def draw_text(self, x, y, text, scale, color):
        text = text.upper()
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale, scale, scale, color)
            cx += 5 * scale + scale
        return cx

    def wrap(self, text, scale, max_w):
        words = text.upper().split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def draw_wrapped(self, x, y, text, scale, color, max_w, line_h):
        lines = self.wrap(text, scale, max_w)
        for line in lines:
            self.draw_text(x, y, line, scale, color)
            y += line_h
        return y


def png_bytes(canvas):
    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        c += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        start = y * canvas.w * 3
        raw += canvas.pix[start:start + canvas.w * 3]
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")


def main():
    c = Canvas(W, H, PAPER)

    # Header
    c.fill_rect(0, 0, W, 168, NAVY)
    c.fill_rect(0, 168, W, 6, RED)
    c.draw_text(32, 22, "THE WORLD IN ONE IMAGE", 2, (200, 210, 225))
    c.draw_text(32, 52, "SUNDAY 29 NOVEMBER 2026", 4, WHITE)
    c.draw_wrapped(32, 108, "SPAIN VOTES RIGHT  -  ALASKA QUAKE  -  GAZA FORCE  -  TAIWAN  -  PAKISTAN TO SAUDI  -  LA QUAKE", 2, (200, 210, 225), 960, 26)

    # Cards: 2 columns x 3 rows
    gx, gy = 24, 192
    cw, ch, gap = 488, 238, 16
    for idx, card in enumerate(CARDS):
        col = idx % 2
        row = idx // 2
        x = gx + col * (cw + gap)
        y = gy + row * (ch + gap)
        color = card["color"]
        c.fill_rect(x, y, cw, ch, CARD)
        c.rect(x, y, cw, ch, (210, 208, 200), 2)
        c.fill_rect(x, y, cw, 8, color)
        # number badge
        c.circle(x + 34, y + 44, 20, color)
        c.draw_text(x + 26, y + 34, str(idx + 1), 3, WHITE)
        c.draw_text(x + 64, y + 34, card["tag"], 2, color)
        # headline, wrapped, scale 3
        yy = c.draw_wrapped(x + 20, y + 72, card["headline"], 3, INK, cw - 40, 30)
        # body, scale 2
        c.draw_wrapped(x + 20, yy + 10, card["body"], 2, GREY, cw - 40, 24)

    # Footer ticker
    fy = 936
    c.fill_rect(0, fy, W, 88, NAVY2)
    c.draw_text(32, fy + 14, "ALSO ON 29 NOV:", 2, (255, 200, 80))
    c.draw_wrapped(32, fy + 42, "US BANK SEIZED IN $5.9BN FAILURE  -  BEACH BOYS CO-FOUNDER MIKE LOVE DIES AT 85  -  TRUMP CRYPTO TOKEN FALLS BY HALF  -  DUTERTE ICC TRIAL TO OPEN", 2, WHITE, 960, 24)

    data = png_bytes(c)

    # Primary output required by the bounty
    out = Path("/output/entry.png")
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        print(f"Wrote {out} ({len(data)} bytes, {W}x{H})")
    except OSError:
        alt = Path("output/entry.png")
        alt.parent.mkdir(parents=True, exist_ok=True)
        alt.write_bytes(data)
        print(f"Wrote {alt} ({len(data)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
