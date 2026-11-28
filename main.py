#!/usr/bin/env python3
"""THE WORLD - newspaper front page summing up 27 November 2026.

Pure Python 3.13 standard library. Draws a 1024x1024 PNG with a hand-made
5x7 bitmap font, then writes it to /output/entry.png (or the directory named
by MAKEFUN_OUTPUT_DIR). No network, no randomness, no wall clock: two runs
produce byte-identical output.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 227)
INK = (17, 17, 17)
RED = (139, 26, 26)
BLUE = (31, 58, 110)
SKY = (43, 74, 122)
SKY2 = (107, 143, 196)
WOOD = (107, 74, 47)
GOLD = (233, 196, 52)
GREY = (90, 90, 84)

# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", "..#.."],
    ",": [".....", ".....", ".....", ".....", ".....", "..#..", "..#.."],
    ":": [".....", "..#..", ".....", ".....", ".....", "..#..", "....."],
    ";": [".....", "..#..", ".....", ".....", "..#..", "..#..", ".#..."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."],
    "(": ["...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"],
    ")": ["##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#..#", "#..##"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    '"': [".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "*": [".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "_": [".....", ".....", ".....", ".....", ".....", ".....", "#####"],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg[0] for _ in range(w * h * 3))
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                o = base + (xx - x0) * 3
                self.px[o] = color[0]
                self.px[o + 1] = color[1]
                self.px[o + 2] = color[2]

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                dx = xx - cx
                dy = yy - cy
                if dx * dx + dy * dy <= r * r:
                    if 0 <= xx < self.w and 0 <= yy < self.h:
                        o = (yy * self.w + xx) * 3
                        self.px[o] = color[0]
                        self.px[o + 1] = color[1]
                        self.px[o + 2] = color[2]

    def text_width(self, s, scale):
        return len(s) * (5 * scale + scale) - scale

    def draw_glyph(self, x, y, ch, scale, color, bold=False):
        g = FONT.get(ch, FONT[" "])
        for row in range(7):
            line = g[row]
            for col in range(5):
                if line[col] == "#":
                    self.rect(x + col * scale, y + row * scale,
                              scale, scale, color)
                    if bold:
                        self.rect(x + col * scale + max(1, scale // 3),
                                  y + row * scale, scale, scale, color)

    def draw_text(self, x, y, s, scale, color, bold=False):
        cx = x
        for ch in s:
            self.draw_glyph(cx, y, ch, scale, color, bold)
            cx += 5 * scale + scale
        return cx

    def draw_centered(self, y, s, scale, color, bold=False, cx=512):
        w = self.text_width(s, scale)
        return self.draw_text(cx - w // 2, y, s, scale, color, bold)

    def wrap(self, s, max_chars):
        words = s.split(" ")
        lines = []
        cur = ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def draw_para(self, x, y, s, scale, color, max_chars, lh=None, bold=False):
        if lh is None:
            lh = 7 * scale + 4
        for line in self.wrap(s, max_chars):
            self.draw_text(x, y, line, scale, color, bold)
            y += lh
        return y


def draw_summit_scene(c, x, y, w, h):
    """Stylised EU summit: blue hall, flags, long table, place cards."""
    c.rect(x, y, w, h, SKY)
    # lighter band at the top (windows)
    c.rect(x, y, w, 26, SKY2)
    for i in range(6):
        wx = x + 40 + i * 150
        c.rect(wx, y + 6, 90, 14, (210, 222, 240))
    # back wall panel
    c.rect(x, y + 60, w, h - 60, (36, 62, 102))
    # flags: blue rectangles with a ring of gold dots
    for i in range(7):
        fx = x + 60 + i * 128
        c.vline(fx + 8, y + 70, 66, (220, 220, 220), 3)
        c.rect(fx + 11, y + 70, 52, 34, (20, 40, 90))
        c.disc(fx + 37, y + 87, 9, GOLD)
        c.disc(fx + 37, y + 87, 6, (20, 40, 90))
    # long table
    c.rect(x + 30, y + 150, w - 60, 46, WOOD)
    c.rect(x + 30, y + 150, w - 60, 6, (140, 100, 66))
    # place cards and microphones along the table
    for i in range(9):
        px = x + 70 + i * 96
        c.rect(px, y + 158, 34, 16, (250, 248, 240))
        c.vline(px + 17, y + 176, 12, (30, 30, 30), 2)
        c.disc(px + 17, y + 174, 3, (30, 30, 30))
    # chairs (kept inside the scene, above its bottom edge)
    for i in range(9):
        px = x + 62 + i * 96
        c.rect(px, y + 184, 50, 12, (24, 24, 24))


def build():
    c = Canvas(W, H, PAPER)
    # top rule
    c.hline(24, 10, W - 48, INK, 4)

    # masthead
    c.draw_centered(26, "THE WORLD", 13, INK, bold=True)
    # date line
    c.hline(24, 132, W - 48, INK, 2)
    c.draw_centered(140, "FRIDAY, 27 NOVEMBER 2026", 3, RED, bold=True)
    c.hline(24, 168, W - 48, INK, 2)
    c.hline(24, 172, W - 48, INK, 1)

    # lead headline
    c.draw_centered(192, "EU SUMMIT FAILS ON BUDGET", 6, INK, bold=True)
    c.draw_centered(240, "AND UKRAINE LOAN", 6, INK, bold=True)
    c.draw_centered(
        292,
        "24 STATES BACKED THE EUR 45BN LOAN - NO DECISION UNTIL DECEMBER",
        2, INK)
    c.draw_centered(
        312,
        "LEADERS ENDED A 12-HOUR SUMMIT A DAY EARLY AFTER MACRON AND MERZ DISAGREED",
        2, INK)

    # summit scene
    draw_summit_scene(c, 40, 344, 944, 196)
    c.draw_text(
        40, 548,
        "EU LEADERS IN BRUSSELS AFTER 12 HOURS OF TALKS - NO DEAL ON THE 2028-2034",
        2, GREY)
    c.draw_text(
        40, 568,
        "BUDGET, WORTH ABOUT $1.7 TRILLION, OR THE EXTRA EUR 45BN LOAN FOR UKRAINE.",
        2, GREY)
    c.hline(40, 592, 944, INK, 2)

    # two columns
    col_y = 612
    # left column: Iran blockade
    c.draw_para(40, col_y,
                "US DISABLES SECOND SHIP IN IRAN BLOCKADE", 3, INK, 26,
                lh=26, bold=True)
    c.draw_para(
        40, col_y + 84,
        "US AIRCRAFT FIRED PRECISION MUNITIONS AT THE STERN OF A "
        "PALAU-FLAGGED MERCHANT SHIP IN THE GULF OF OMAN, KNOCKING OUT "
        "PROPULSION. THE CREW WAS UNHARMED. IT IS THE SECOND SHIP STOPPED "
        "THIS WAY. BRENT CRUDE ROSE TO ABOUT $97 A BARREL.",
        2, INK, 38)
    # right column: Zelensky
    c.draw_para(524, col_y,
                "ZELENSKY SLAMS TRUMP'S 'STRANGE' FRIENDSHIP WITH PUTIN",
                3, INK, 26, lh=26, bold=True)
    c.draw_para(
        524, col_y + 84,
        "IN A BBC INTERVIEW, PRESIDENT VOLODYMYR ZELENSKY SAID IT IS STRANGE "
        "FOR TRUMP TO CALL PUTIN A FRIEND, AND WARNED RUSSIA IS PREPARING A "
        "NEW MASS STRIKE. RUSSIA LAUNCHED 155 DRONES OVERNIGHT; 110 WERE "
        "DOWNED.",
        2, INK, 38)
    c.vline(508, col_y, 210, INK, 2)

    # bottom band
    c.hline(40, 838, 944, INK, 2)
    by = 856
    c.draw_text(40, by, "THANKSGIVING STORMS:", 2, RED, bold=True)
    c.draw_text(40, by + 20,
                "724,000 WITHOUT POWER, 400 FLIGHTS", 2, INK)
    c.draw_text(40, by + 40,
                "CANCELLED. MACY'S PARADE MOVED", 2, INK)
    c.draw_text(40, by + 74, "EBOLA IN CONGO PASSES 12,000 CASES:", 2, RED,
                bold=True)
    c.draw_text(40, by + 94, "12,021 INFECTIONS, 5,904 DEAD.", 2, INK)
    c.draw_text(524, by, "SPAIN VOTES SUNDAY IN SNAP ELECTION:", 2, RED,
                bold=True)
    c.draw_text(524, by + 20, "SANCHEZ BEHIND IN THE POLLS;", 2, INK)
    c.draw_text(524, by + 40, "PP LEADS.", 2, INK)
    c.draw_text(524, by + 74, "NEW ZEALAND COALITION ONE SEAT SHORT:", 2, RED,
                bold=True)
    c.draw_text(524, by + 94, "65 OF 130 SEATS; OPPORTUNITY DECIDES.", 2, INK)
    c.vline(508, by, 120, INK, 2)

    # footer
    c.hline(40, 992, 944, INK, 2)
    c.draw_centered(1000, "THE WORLD  -  27 NOVEMBER 2026", 2, INK, bold=True)
    return c


def png_bytes(c):
    raw = bytearray()
    for yy in range(c.h):
        raw.append(0)
        raw += c.px[yy * c.w * 3:(yy + 1) * c.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
