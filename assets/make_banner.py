"""Generate the animated dashboard banner for the GitHub profile README.

Usage (from the repo root):
    python -m pip install Pillow
    python assets/make_banner.py

Writes assets/banner.gif: one terminal window with three panes that animate
at the same time, one per project, and a quiet row of tech icons. Every motion is a function of p = frame / FRAMES, so the
last frame flows straight back into the first and the GIF loops without a
visible jump. Drawn only with Pillow primitives, no image assets.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 960, 500
FRAMES = 120
FRAME_MS = 80
OUT = Path(__file__).with_name("banner.gif")

BG = (13, 17, 23)
PANEL = (22, 27, 34)
PANE = (17, 21, 27)
BORDER = (48, 54, 61)
TEXT = (230, 237, 243)
DIM = (125, 133, 144)
DARK = (33, 38, 45)
CYAN = (34, 211, 238)
PURPLE = (167, 139, 250)
GREEN = (74, 222, 128)
RED = (248, 113, 113)
YELLOW = (250, 204, 21)
ORANGE = (251, 146, 60)


def load_font(size, bold=False):
    names = ["consolab.ttf", "DejaVuSansMono-Bold.ttf"] if bold else ["consola.ttf", "DejaVuSansMono.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


F_TINY = load_font(11, bold=True)
F_SMALL = load_font(13)
F_BOLD = load_font(14, bold=True)
F_NAME = load_font(26, bold=True)

GRID_TOP, GRID_BOTTOM, GAP, SIDE = 84, H - 64, 12, 20
PANE_W = (W - 2 * SIDE - GAP) // 2
PANE_H = (GRID_BOTTOM - GRID_TOP - GAP) // 2


def typed(text, p, start, end):
    if p <= start:
        return ""
    return text[: int(len(text) * min(1.0, (p - start) / (end - start)))]


def ramp(p, start, end):
    return max(0.0, min(1.0, (p - start) / (end - start)))


def lerp(a, b, k):
    return a + (b - a) * k


# ---------------------------------------------------------------- small icons

def draw_server(d, x, y, p):
    for i in range(3):
        uy = y + i * 22
        d.rounded_rectangle((x, uy, x + 76, uy + 18), radius=3, outline=CYAN, width=2)
        for j in range(3):
            on = int(p * 6 + i + j) % 3 == 0
            d.ellipse((x + 50 + j * 8, uy + 7, x + 55 + j * 8, uy + 12), fill=GREEN if on else BORDER)
        d.line((x + 8, uy + 9, x + 36, uy + 9), fill=BORDER, width=2)


def draw_cylinder(d, x, y, w, h, colour):
    d.rectangle((x, y + 6, x + w, y + h - 6), fill=DARK)
    d.ellipse((x, y + h - 12, x + w, y + h), fill=DARK, outline=colour, width=2)
    d.line((x, y + 6, x, y + h - 6), fill=colour, width=2)
    d.line((x + w, y + 6, x + w, y + h - 6), fill=colour, width=2)
    d.ellipse((x, y, x + w, y + 12), fill=PANE, outline=colour, width=2)


def draw_robot(d, x, y, t):
    d.line((x + 18, y, x + 18, y + 6), fill=CYAN, width=2)
    d.ellipse((x + 15, y - 4, x + 21, y + 2), fill=YELLOW)
    d.rounded_rectangle((x, y + 6, x + 36, y + 34), radius=7, outline=CYAN, width=2)
    if t % 24 < 2:
        d.line((x + 8, y + 18, x + 15, y + 18), fill=CYAN, width=2)
        d.line((x + 21, y + 18, x + 28, y + 18), fill=CYAN, width=2)
    else:
        d.ellipse((x + 8, y + 14, x + 15, y + 21), fill=CYAN)
        d.ellipse((x + 21, y + 14, x + 28, y + 21), fill=CYAN)
    d.line((x + 12, y + 27, x + 24, y + 27), fill=CYAN, width=2)


def draw_shield(d, x, y, colour):
    d.polygon([(x, y + 4), (x + 15, y), (x + 30, y + 4), (x + 28, y + 22), (x + 15, y + 34), (x + 2, y + 22)],
              outline=colour, width=2)
    d.line((x + 8, y + 16, x + 13, y + 22, x + 23, y + 10), fill=colour, width=3)


def draw_train(d, x, y):
    d.rounded_rectangle((x, y, x + 120, y + 22), radius=6, fill=CYAN)
    d.rectangle((x + 104, y + 4, x + 116, y + 12), fill=DARK)
    for i in range(5):
        wx = x + 8 + i * 19
        d.rectangle((wx, y + 5, wx + 12, y + 12), fill=DARK)
    for wx in (x + 14, x + 34, x + 86, x + 106):
        d.ellipse((wx - 4, y + 19, wx + 4, y + 27), fill=DIM)


def draw_bus(d, x, y):
    d.rounded_rectangle((x, y, x + 78, y + 24), radius=5, fill=YELLOW)
    d.rectangle((x + 2, y + 5, x + 12, y + 13), fill=DARK)
    for i in range(4):
        wx = x + 18 + i * 14
        d.rectangle((wx, y + 5, wx + 10, y + 13), fill=DARK)
    for wx in (x + 16, x + 62):
        d.ellipse((wx - 5, y + 20, wx + 5, y + 30), fill=DIM)


# ---------------------------------------------------------------- tech logos (stylised)

def logo_cpp(d, cx, cy, t):
    pts = [(cx + 16 * math.cos(math.pi / 3 * k + math.pi / 6), cy + 16 * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)]
    d.polygon(pts, fill=(0, 89, 156))
    d.text((cx, cy), "C++", font=F_TINY, fill=TEXT, anchor="mm")


def logo_python(d, cx, cy, t):
    d.rounded_rectangle((cx - 14, cy - 14, cx + 4, cy + 4), radius=5, fill=(55, 118, 171))
    d.rounded_rectangle((cx - 4, cy - 4, cx + 14, cy + 14), radius=5, fill=(255, 212, 59))
    d.ellipse((cx - 10, cy - 11, cx - 7, cy - 8), fill=TEXT)
    d.ellipse((cx + 7, cy + 8, cx + 10, cy + 11), fill=TEXT)


def logo_java(d, cx, cy, t):
    for k in (-5, 2):
        off = 2 if (t // 3 + k) % 2 else -2
        d.line((cx + k, cy - 16, cx + k + off, cy - 11, cx + k, cy - 6), fill=DIM, width=2)
    d.rounded_rectangle((cx - 12, cy - 4, cx + 8, cy + 14), radius=4, fill=(231, 111, 0))
    d.arc((cx + 3, cy, cx + 15, cy + 10), start=270, end=90, fill=(231, 111, 0), width=3)
    d.line((cx - 15, cy + 16, cx + 11, cy + 16), fill=(231, 111, 0), width=2)


def logo_linux(d, cx, cy, t):
    d.ellipse((cx - 11, cy - 16, cx + 11, cy + 14), fill=(20, 20, 20), outline=DIM)
    d.ellipse((cx - 7, cy - 4, cx + 7, cy + 12), fill=TEXT)
    d.ellipse((cx - 6, cy - 11, cx - 2, cy - 7), fill=TEXT)
    d.ellipse((cx + 2, cy - 11, cx + 6, cy - 7), fill=TEXT)
    d.polygon([(cx - 3, cy - 6), (cx + 3, cy - 6), (cx, cy - 2)], fill=YELLOW)
    d.ellipse((cx - 12, cy + 11, cx - 2, cy + 17), fill=YELLOW)
    d.ellipse((cx + 2, cy + 11, cx + 12, cy + 17), fill=YELLOW)


def logo_docker(d, cx, cy, t):
    blue = (36, 150, 237)
    for i in range(3):
        d.rectangle((cx - 12 + i * 7, cy - 6, cx - 7 + i * 7, cy - 1), fill=blue)
    d.rectangle((cx - 5, cy - 13, cx, cy - 8), fill=blue)
    d.rounded_rectangle((cx - 16, cy + 1, cx + 14, cy + 13), radius=6, fill=blue)
    d.ellipse((cx - 10, cy + 5, cx - 7, cy + 8), fill=PANEL)
    spout = 2 if t % 8 < 4 else 0
    d.line((cx + 14, cy + 2, cx + 18, cy - 3 - spout), fill=blue, width=2)


def logo_mcp(d, cx, cy, t):
    d.rounded_rectangle((cx - 20, cy - 11, cx + 20, cy + 11), radius=6, fill=PURPLE)
    d.text((cx, cy), "MCP", font=F_TINY, fill=BG, anchor="mm")


def logo_ai(d, cx, cy, t):
    r = 14 + (2 if t % 12 < 6 else 0)
    pts = []
    for k in range(8):
        rad = r if k % 2 == 0 else r / 3
        a = math.pi / 4 * k - math.pi / 2
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    d.polygon(pts, fill=CYAN)
    d.ellipse((cx + 8, cy - 15, cx + 13, cy - 10), fill=PURPLE)


LOGOS = [("C++", logo_cpp), ("Python", logo_python), ("Java", logo_java), ("Linux", logo_linux),
         ("Docker", logo_docker), ("MCP", logo_mcp), ("AI agents", logo_ai)]


# ---------------------------------------------------------------- panes

def pane_arena(d, p, t, w):
    """ArenaServer: the top-down arena the server is being built for (in progress)."""
    ax0, ay0, ax1, ay1 = 14, 30, 520, PANE_H - 12
    d.rectangle((ax0, ay0, ax1, ay1), outline=BORDER, width=2)
    for x in range(ax0 + 24, ax1, 24):
        d.line((x, ay0 + 2, x, ay1 - 2), fill=(24, 29, 36))
    for y in range(ay0 + 24, ay1, 24):
        d.line((ax0 + 2, y, ax1 - 2, y), fill=(24, 29, 36))
    d.rectangle((180, 70, 196, 120), fill=BORDER)  # walls
    d.rectangle((330, 50, 390, 62), fill=BORDER)
    for cx, cy in ((90, 60), (260, 140), (440, 100), (360, 130)):
        d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=YELLOW)  # coins
    players = ((CYAN, 120, 95, 60, 30, 1, 0.0), (PURPLE, 300, 95, 90, 35, 1, 0.3),
               (GREEN, 420, 90, 50, 40, 2, 0.6), (ORANGE, 250, 105, 140, 25, 1, 0.8))
    for colour, cx, cy, rx, ry, k, ph in players:
        a = 2 * math.pi * (p * k + ph)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        d.rounded_rectangle((x - 7, y - 7, x + 7, y + 7), radius=3, fill=colour)
    draw_server(d, 560, 40, p)
    for i in range(4):
        y = 52 + i * 18
        d.line((520, 70 + i * 6, 560, y), fill=BORDER, width=1)
    d.text((660, 46), "C++20 · Linux epoll", font=F_SMALL, fill=TEXT)
    d.text((660, 66), "WebSockets · GoogleTest", font=F_SMALL, fill=DIM)
    d.rounded_rectangle((660, 92, 790, 114), radius=7, outline=ORANGE, width=2)
    d.text((725, 103), "in progress", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((560, 134), "CI: gcc + clang, sanitizers on", font=F_TINY, fill=DIM)


def pane_mcp(d, p, t):
    w = PANE_W
    d.rounded_rectangle((12, 28, 142, 50), radius=7, fill=DARK)
    d.text((22, 39), typed("next train?", p, 0.0, 0.1), font=F_SMALL, fill=TEXT, anchor="lm")
    logo_mcp(d, 210, 39, t)
    draw_cylinder(d, 300, 22, 44, 36, CYAN if 0.3 < p < 0.42 else BORDER)
    d.text((322, 66), "GTFS", font=F_TINY, fill=DIM, anchor="mm")
    if 0.12 < p < 0.42:
        x = lerp(146, 298, ramp(p, 0.12, 0.32))
        d.ellipse((x - 4, 35, x + 4, 43), fill=PURPLE)
    if 0.42 < p < 0.56:
        x = lerp(298, 146, ramp(p, 0.42, 0.54))
        d.ellipse((x - 4, 35, x + 4, 43), fill=GREEN)
    if p > 0.54:
        d.rounded_rectangle((362, 28, 436, 50), radius=7, outline=GREEN, width=2)
        d.text((399, 39), "0.71 ms", font=F_TINY, fill=GREEN, anchor="mm")
    d.line((0, 134, w, 134), fill=BORDER, width=1)
    d.line((0, PANE_H - 6, w, PANE_H - 6), fill=BORDER, width=3)
    for sx in range(0, w, 16):
        d.line((sx, PANE_H - 8, sx + 7, PANE_H - 4), fill=BORDER)
    draw_bus(d, w + 10 - (p % 1) * (w + 100), 104)
    draw_train(d, -130 + ((p + 0.45) % 1) * (w + 140), PANE_H - 34)


def pane_health(d, p, t):
    w = PANE_W
    d.rounded_rectangle((60, 28, 250, 50), radius=7, fill=DARK)
    d.text((70, 39), typed("allergic to peanuts", p, 0.0, 0.12), font=F_SMALL, fill=TEXT, anchor="lm")
    draw_robot(d, 14, 60, t)
    if p > 0.14:
        d.text((62, 76), typed('{"allergies": ["peanuts"]}', p, 0.14, 0.26), font=F_SMALL, fill=YELLOW)
    stores = (("ChromaDB", 40), ("Redis", 170), ("profile", 300))
    if 0.26 < p < 0.36:
        x = lerp(160, 330, ramp(p, 0.26, 0.36))
        y = lerp(92, 112, ramp(p, 0.26, 0.36))
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=YELLOW)
    for name, x in stores:
        lit = name == "profile" and 0.34 < p < 0.48
        draw_cylinder(d, x, 110, 60, 40, GREEN if lit else BORDER)
        d.text((x + 30, 160), name, font=F_TINY, fill=GREEN if lit else DIM, anchor="mm")
    if p > 0.5:
        draw_shield(d, w - 56, 58, GREEN)
        d.text((w - 41, 100), "safe", font=F_TINY, fill=GREEN, anchor="mm")


WIDE_W = W - 2 * SIDE

# (label, draw, x, y, width)
PANES = [
    ("~/adelaide-metro-mcp   Python · MCP", pane_mcp, SIDE, GRID_TOP, PANE_W),
    ("~/ai-health-assistant   agentic AI", pane_health, SIDE + PANE_W + GAP, GRID_TOP, PANE_W),
    ("~/arena-server   real-time multiplayer game server", lambda d, p, t: pane_arena(d, p, t, WIDE_W),
     SIDE, GRID_TOP + PANE_H + GAP, WIDE_W),
]


def frame(t):
    p = t / FRAMES
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, W - 7, H - 7), radius=10, fill=PANEL, outline=BORDER, width=2)
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((20 + i * 18, 16, 30 + i * 18, 26), fill=c)
    d.text((W // 2, 21), "niranjen@adelaide: ~", font=F_SMALL, fill=DIM, anchor="mm")

    d.text((SIDE + 4, 58), "Niranjen", font=F_NAME, fill=TEXT, anchor="lm")
    d.text((SIDE + 140, 60), "Software Engineer  |  Master of Computer Science, University of Adelaide",
           font=F_SMALL, fill=DIM, anchor="lm")

    for label, draw, x, y, pw in PANES:
        pane = Image.new("RGB", (pw, PANE_H), PANE)
        pd = ImageDraw.Draw(pane)
        pd.text((12, 8), label, font=F_SMALL, fill=DIM)
        draw(pd, p, t)
        im.paste(pane, (x, y))
        d.rounded_rectangle((x - 1, y - 1, x + pw, y + PANE_H), radius=6, outline=BORDER, width=1)

    # quiet, static logo row
    spacing = 96
    start = W // 2 - spacing * (len(LOGOS) - 1) // 2
    for i, (name, draw_logo) in enumerate(LOGOS):
        cx = start + i * spacing
        draw_logo(d, cx, H - 40, 0)
        d.text((cx, H - 14), name, font=F_TINY, fill=DIM, anchor="mm")
    return im


def main():
    frames = [frame(t).quantize(colors=96, method=Image.Quantize.MEDIANCUT) for t in range(FRAMES)]
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=FRAME_MS, loop=0, optimize=True)
    print(f"wrote {OUT} ({len(frames)} frames, {OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
