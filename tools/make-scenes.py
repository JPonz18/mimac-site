#!/usr/bin/env python3
"""Generates the abstract macOS "desktop" scenes shown inside the SVG device
frame until real iPad captures exist. 1376x1032 points (4:3, same aspect as
the 13" iPad Pro at 2752x2064). Deliberately abstract: bars instead of text,
so nobody mistakes them for real screenshots.

Run:  python3 tools/make-scenes.py
"""
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1376, 1032
ACC, CORAL = "#8FC0FF", "#FFAB93"   # as in site.css
FONT = "-apple-system, 'SF Pro Text', Inter, system-ui, sans-serif"


def out(name, body):
    p = os.path.join(ROOT, "assets", "img", name)
    with open(p, "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H))
        f.write('<defs>'
                '<linearGradient id="wp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5A2FB0"/><stop offset="1" stop-color="#2B0F73"/></linearGradient>'
                '<radialGradient id="glow" cx="0.05" cy="0.05" r="0.75"><stop offset="0" stop-color="#FF6F78" stop-opacity="0.85"/><stop offset="1" stop-color="#FF6F78" stop-opacity="0"/></radialGradient>'
                '<radialGradient id="glow2" cx="0.95" cy="0.95" r="0.75"><stop offset="0" stop-color="#4482FC" stop-opacity="0.85"/><stop offset="1" stop-color="#4482FC" stop-opacity="0"/></radialGradient>'
                '<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="18" stdDeviation="22" flood-color="#000" flood-opacity="0.55"/></filter>'
                '<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter>'
                '<linearGradient id="av" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF9A7E"/><stop offset="1" stop-color="#FF3F78"/></linearGradient>'
                '</defs>')
        f.write(body)
        f.write('</svg>\n')
    print("wrote", p, os.path.getsize(p), "bytes")


def rr(x, y, w, h, r, fill, extra=""):
    return '<rect x="%.0f" y="%.0f" width="%.0f" height="%.0f" rx="%.0f" fill="%s"%s/>' % (x, y, w, h, r, fill, extra)


def wallpaper():
    return (rr(0, 0, W, H, 0, "url(#wp)") + rr(0, 0, W, H, 0, "url(#glow)") + rr(0, 0, W, H, 0, "url(#glow2)"))


def menubar(mic=False, dim=False):
    s = rr(0, 0, W, 28, 0, "#1C1438", ' opacity="0.92"')
    # left: app name + menus as bars
    s += rr(20, 11, 14, 7, 3, "#DAD4EA")  # stand-in for the menu-bar logo slot
    x = 52
    for wdt, col in ((54, "#F0ECF8"), (34, "#A59CC2"), (40, "#A59CC2"), (30, "#A59CC2"), (46, "#A59CC2"), (38, "#A59CC2")):
        s += rr(x, 11, wdt, 7, 3, col)
        x += wdt + 22
    # right: status items
    x = W - 24
    for wdt in (46, 12, 12, 16, 12):
        x -= wdt
        s += rr(x, 10, wdt, 8, 3, "#A59CC2")
        x -= 16
    if mic:
        s += '<circle cx="%d" cy="14" r="5" fill="%s"/>' % (x - 6, ACC)
    return s


def window(x, y, w, h, kind, seed=1, active=True):
    rnd = random.Random(seed)
    s = '<g filter="url(#sh)">' + rr(x, y, w, h, 12, "#1A1433") + '</g>'
    s += rr(x, y, w, 40, 12, "#2A2148") + rr(x, y + 28, w, 12, 0, "#2A2148")
    s += '<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="none" stroke="#FFFFFF" stroke-opacity="0.08"/>' % (x, y, w, h)
    for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        s += '<circle cx="%d" cy="%d" r="6" fill="%s"/>' % (x + 20 + i * 20, y + 20, c if active else "#4D4177")
    s += rr(x + w / 2 - 60, y + 16, 120, 8, 4, "#756A98")
    bx, by, bw, bh = x, y + 40, w, h - 40
    if kind == "code":
        s += rr(bx, by, 190, bh, 0, "#140E2B")
        # file list
        for i in range(12):
            s += rr(bx + 22, by + 26 + i * 26, 60 + (i * 37) % 80, 8, 4, "#4D4177" if i != 3 else "#A59CC2")
        # code lines
        cols = [ACC, "#B0A7CC", "#E3B341", "#7EE787", "#C792EA"]
        for i in range(int((bh - 40) / 24)):
            s += rr(bx + 208, by + 24 + i * 24, 18, 8, 4, "#4D4177")
            xx = bx + 244 + (rnd.choice((0, 0, 24, 48, 72)))
            for j in range(rnd.randint(2, 6)):
                wdt = rnd.randint(30, 140)
                if xx + wdt > bx + bw - 40:
                    break
                col = rnd.choice(cols)
                s += rr(xx, by + 24 + i * 24, wdt, 8, 4, col, ' opacity="%.2f"' % (0.55 + rnd.random() * 0.4))
                xx += wdt + 14
    elif kind == "terminal":
        s += rr(bx, by, bw, bh, 0, "#110A28")
        s += rr(bx, by + bh - 12, bw, 12, 12, "#110A28")
        yy = by + 22
        for i in range(int((bh - 40) / 22)):
            if i % 5 == 0:
                s += rr(bx + 22, yy, 10, 8, 3, "#7EE787")
                s += rr(bx + 40, yy, rnd.randint(120, 300), 8, 4, "#DAD4EA")
            else:
                s += rr(bx + 22, yy, rnd.randint(80, bw - 80), 8, 4, "#756A98")
            yy += 22
        s += rr(bx + 22, yy, 10, 14, 2, ACC)
    elif kind == "canvas":
        s += rr(bx, by, 220, bh, 0, "#171130")
        s += rr(bx + bw - 240, by, 240, bh, 0, "#171130")
        for i in range(14):
            s += rr(bx + 24, by + 24 + i * 28, 40 + (i * 53) % 120, 8, 4, "#4D4177")
        for i in range(10):
            s += rr(bx + bw - 216, by + 24 + i * 40, 90, 8, 4, "#4D4177")
            s += rr(bx + bw - 110, by + 24 + i * 40, 70, 8, 4, "#3A2F5F")
        cx0, cy0 = bx + 220, by
        cw, ch = bw - 460, bh
        s += rr(cx0, cy0, cw, ch, 0, "#211A3D")
        # frames on the canvas
        frames = [(60, 60, 300, 220), (420, 60, 260, 380), (60, 320, 300, 200), (420, 480, 260, 120)]
        for i, (fx, fy, fw, fh) in enumerate(frames):
            if fx + fw > cw - 30 or fy + fh > ch - 30:
                continue
            s += rr(cx0 + fx, cy0 + fy, fw, fh, 8, "#F6F3FC" if i == 0 else "#3A2F5F")
            s += rr(cx0 + fx + 20, cy0 + fy + 20, fw * 0.5, 10, 5, "#110A28" if i == 0 else "#5C5088")
            s += rr(cx0 + fx + 20, cy0 + fy + 44, fw * 0.7, 8, 4, "#B0A7CC" if i == 0 else "#4D4177")
            if i == 0:
                s += '<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="%s" stroke-width="2"/>' % (cx0 + fx, cy0 + fy, fw, fh, ACC)
                for hx, hy in ((0, 0), (fw, 0), (0, fh), (fw, fh)):
                    s += rr(cx0 + fx + hx - 5, cy0 + fy + hy - 5, 10, 10, 2, "#fff", ' stroke="%s" stroke-width="2"' % ACC)
    elif kind == "chat":
        s += rr(bx, by, bw, bh, 0, "#1A1433")
        yy = by + 24
        for i in range(5):
            mine = i % 2 == 1
            mw = rnd.randint(200, min(360, bw - 60))
            mh = 46 if i != 2 else 130
            xx = bx + bw - 24 - mw if mine else bx + 24
            s += rr(xx, yy, mw, mh, 14, "#3A2F5F" if not mine else "#33349E")
            if i == 2:
                # a pasted screenshot thumbnail
                s += rr(xx + 14, yy + 14, mw - 28, 70, 6, "#110A28", ' stroke="%s" stroke-opacity="0.6"' % ACC)
                s += rr(xx + 26, yy + 26, (mw - 52) * 0.5, 6, 3, ACC, ' opacity="0.7"')
                s += rr(xx + 26, yy + 40, (mw - 52) * 0.8, 6, 3, "#756A98")
                s += rr(xx + 26, yy + 54, (mw - 52) * 0.6, 6, 3, "#756A98")
                s += rr(xx + 14, yy + 98, mw * 0.6, 8, 4, "#DAD4EA")
            else:
                s += rr(xx + 16, yy + 14, mw * 0.7, 8, 4, "#DAD4EA")
                s += rr(xx + 16, yy + 28, mw * 0.45, 8, 4, "#A59CC2")
            yy += mh + 16
        s += rr(bx + 24, by + bh - 60, bw - 48, 40, 20, "#2A2148", ' stroke="#FFFFFF" stroke-opacity="0.08"')
        s += rr(bx + 44, by + bh - 44, 120, 8, 4, "#756A98")
    elif kind == "text":
        s += rr(bx, by, bw, bh, 0, "#F7F7F9")
        s += rr(bx, by + bh - 12, bw, 12, 12, "#F7F7F9")
        yy = by + 40
        s += rr(bx + 60, yy, 300, 14, 6, "#1D1636")
        yy += 40
        for i in range(12):
            wdt = bw - 120 if i % 4 != 3 else (bw - 120) * 0.55
            s += rr(bx + 60, yy, wdt, 9, 4, "#A59CC2" if i < 9 else "#BDB6D2")
            yy += 24
    return s


def dock(dim=False):
    n = 10
    size, gap = 52, 14
    total = n * size + (n - 1) * gap + 60
    x0 = (W - total) / 2
    y = H - 84
    s = rr(x0, y - 14, total, size + 28, 22, "#271D4A", ' opacity="0.85" stroke="#FFFFFF" stroke-opacity="0.1"')
    cols = ["#2E9BFF", "#A59CC2", "#7EE787", "#FF7A59", "#C792EA", ACC, "#E3B341", "#5C5088", "#FF5F57", "#756A98"]
    for i in range(n):
        x = x0 + 30 + i * (size + gap)
        s += rr(x, y, size, size, 13, cols[i])
        s += rr(x + 12, y + 12, size - 24, size - 24, 7, "#110A28", ' opacity="0.35"')
    return s


def scene_desktop():
    return wallpaper() + window(40, 60, 820, 700, "code", seed=3) + window(900, 60, 436, 420, "chat", seed=5) + window(620, 520, 716, 400, "terminal", seed=7) + dock() + menubar()


def scene_switcher():
    s = scene_desktop()
    s += rr(0, 0, W, H, 0, "#000", ' opacity="0.42"')
    pw, ph = 760, 190
    px, py = (W - pw) / 2, (H - ph) / 2 - 40
    s += '<g filter="url(#sh)">' + rr(px, py, pw, ph, 26, "#271D4A", ' opacity="0.97" stroke="#FFFFFF" stroke-opacity="0.12"') + '</g>'
    cols = ["#2E9BFF", "#7EE787", ACC, "#C792EA", "#E3B341", "#FF7A59"]
    n = 6
    size, gap = 84, 28
    x = px + (pw - (n * size + (n - 1) * gap)) / 2
    for i in range(n):
        if i == 2:
            s += rr(x - 14, py + 24, size + 28, 142, 18, "#FFFFFF", ' opacity="0.12"')
        s += rr(x, py + 40, size, size, 20, cols[i])
        s += rr(x + 20, py + 60, size - 40, size - 40, 10, "#110A28", ' opacity="0.35"')
        s += rr(x + size / 2 - 26, py + 140, 52, 8, 4, "#F0ECF8" if i == 2 else "#756A98")
        x += size + gap
    return s


def scene_pinch():
    s = wallpaper() + window(30, 50, W - 60, H - 130, "canvas", seed=11) + dock() + menubar()
    # two touch points spreading apart
    for cx, cy, dx in ((560, 520, -1), (760, 440, 1)):
        s += '<circle cx="%d" cy="%d" r="34" fill="%s" fill-opacity="0.16" stroke="%s" stroke-opacity="0.9" stroke-width="3"/>' % (cx, cy, ACC, ACC)
        s += '<circle cx="%d" cy="%d" r="8" fill="%s"/>' % (cx, cy, ACC)
        ax = cx + dx * 60
        s += '<path d="M%d %d L%d %d" stroke="%s" stroke-width="3" stroke-linecap="round" stroke-opacity="0.8"/>' % (cx + dx * 44, cy - dx * 18, ax + dx * 30, cy - dx * 40, ACC)
    return s


def scene_login():
    s = wallpaper()
    s += '<circle cx="%d" cy="%d" r="330" fill="%s" fill-opacity="0.10" filter="url(#soft)"/>' % (W / 2, H / 2 - 40, ACC)
    # clock
    s += rr(W / 2 - 90, 90, 180, 34, 10, "#F0ECF8", ' opacity="0.9"')
    s += rr(W / 2 - 40, 140, 80, 10, 5, "#A59CC2")
    # avatar
    s += '<clipPath id="avc"><circle cx="%d" cy="%d" r="72"/></clipPath>' % (W / 2, H / 2 - 40)
    s += '<circle cx="%d" cy="%d" r="72" fill="url(#av)"/>' % (W / 2, H / 2 - 40)
    s += '<g clip-path="url(#avc)" fill="#110A28" opacity="0.45"><circle cx="%d" cy="%d" r="26"/><ellipse cx="%d" cy="%d" rx="52" ry="44"/></g>' % (W / 2, H / 2 - 62, W / 2, H / 2 + 24)
    s += rr(W / 2 - 60, H / 2 + 52, 120, 12, 6, "#F0ECF8")
    # password pill
    s += rr(W / 2 - 150, H / 2 + 92, 300, 44, 22, "#FFFFFF", ' opacity="0.14" stroke="#FFFFFF" stroke-opacity="0.2"')
    for i in range(6):
        s += '<circle cx="%d" cy="%d" r="4" fill="#F0ECF8"/>' % (W / 2 - 110 + i * 16, H / 2 + 114)
    s += '<circle cx="%d" cy="%d" r="14" fill="#FFFFFF" opacity="0.25"/>' % (W / 2 + 120, H / 2 + 114)
    # footer buttons
    for i in range(3):
        s += '<circle cx="%d" cy="%d" r="18" fill="#FFFFFF" opacity="0.12"/>' % (W / 2 - 80 + i * 80, H - 90)
        s += rr(W / 2 - 100 + i * 80, H - 58, 40, 7, 3, "#A59CC2")
    return s


def scene_dictation():
    s = wallpaper() + window(80, 70, 900, 800, "text", seed=21) + dock() + menubar(mic=True)
    # caret + live waveform pill near the current line
    s += rr(80 + 60 + 300, 70 + 40 + 40 + 9 * 24 - 4, 3, 18, 1, ACC)
    px, py = 80 + 60 + 320, 70 + 40 + 40 + 9 * 24 - 30
    s += '<g filter="url(#sh)">' + rr(px, py, 190, 44, 22, "#271D4A", ' stroke="#FFFFFF" stroke-opacity="0.12"') + '</g>'
    s += '<circle cx="%d" cy="%d" r="7" fill="%s"/>' % (px + 24, py + 22, ACC)
    rnd = random.Random(4)
    for i in range(22):
        h = rnd.randint(6, 26)
        s += rr(px + 46 + i * 6, py + 22 - h / 2, 3, h, 1.5, ACC, ' opacity="0.85"')
    # small "Sound input" panel with the Mimac Microphone row selected
    wx, wy, ww = 1000, 560, 336
    s += '<g filter="url(#sh)">' + rr(wx, wy, ww, 240, 14, "#271D4A", ' stroke="#FFFFFF" stroke-opacity="0.1"') + '</g>'
    s += '<text x="%d" y="%d" font-family="%s" font-size="13" font-weight="600" fill="#B0A7CC">Input</text>' % (wx + 18, wy + 30, FONT)
    rows = ("iPad Pro Microphone", "Mimac Microphone", "Studio Display Microphone")
    for i, name in enumerate(rows):
        ry = wy + 48 + i * 56
        if i == 1:
            s += rr(wx + 10, ry - 6, ww - 20, 48, 10, ACC, ' opacity="0.16"')
        s += '<circle cx="%d" cy="%d" r="12" fill="%s"/>' % (wx + 34, ry + 18, ACC if i == 1 else "#4D4177")
        s += '<text x="%d" y="%d" font-family="%s" font-size="15" font-weight="%s" fill="%s">%s</text>' % (
            wx + 58, ry + 23, FONT, "600" if i == 1 else "400", "#F6F3FC" if i == 1 else "#A59CC2", name)
    return s


def scene_agents():
    s = wallpaper() + window(40, 60, 640, 860, "terminal", seed=31) + window(720, 60, 616, 500, "chat", seed=33) + window(720, 600, 616, 320, "terminal", seed=35) + dock() + menubar()
    # screenshot marquee being dragged over the terminal
    s += '<rect x="90" y="300" width="500" height="260" fill="%s" fill-opacity="0.10" stroke="%s" stroke-width="2" stroke-dasharray="8 6"/>' % (ACC, ACC)
    for hx, hy in ((90, 300), (590, 300), (90, 560), (590, 560)):
        s += rr(hx - 5, hy - 5, 10, 10, 2, "#fff", ' stroke="%s" stroke-width="2"' % ACC)
    s += rr(600, 566, 160, 30, 15, "#271D4A", ' stroke="#FFFFFF" stroke-opacity="0.12"')
    s += '<text x="%d" y="%d" font-family="%s" font-size="13" fill="#F0ECF8">1000 × 520 · Copied</text>' % (614, 586, FONT)
    return s


def scene_markup():
    """Apple Pencil markup: the screen paused under red ink, the copy bar up."""
    # A wide canvas window so all four canvas frames land; the ink is placed against
    # their absolute positions (canvas origin = window x+220, y+40).
    wx, wy, ww, wh = 80, 90, W - 160, 800
    s = wallpaper() + window(wx, wy, ww, wh, "canvas", seed=41) + dock() + menubar()
    ink = "#FF3B30"
    # A ring around the tall frame, an arrow up to it from a written note, and a line
    # under the title of the selected frame.
    strokes = (
        "M866 168c112 6 168 62 164 190-4 128-2 176-18 208-16 32-118 44-186 34"
        "-68-10-96-40-100-140-4-100-2-192 16-236 18-44 62-58 124-56z",
        "M566 700c46-58 92-136 150-206",
        "M700 470c22 10 38 16 46 16-14 10-26 24-34 40",
        "M380 258c72-14 138-10 176 6",
    )
    s += '<g fill="none" stroke="%s" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">' % ink
    for d in strokes:
        s += '<path d="%s"/>' % d
    s += '</g>'
    s += '<text x="360" y="762" font-family="%s" font-size="32" font-style="italic" fill="%s">ship this one</text>' % (FONT, ink)
    # Mimac's markup bar, drawn the way the app draws it.
    bx, by, bw, bh = (W - 624) / 2, 40, 624, 52
    s += rr(bx, by, bw, bh, 26, "#000000", ' opacity="0.85"')
    s += '<rect x="%.0f" y="%.0f" width="%.0f" height="%.0f" rx="26" fill="none" stroke="#FFFFFF" stroke-opacity="0.12"/>' % (bx, by, bw, bh)
    s += '<path d="M%.0f %.0fl6-18 14 4-14 14z" fill="#F0ECF8"/>' % (bx + 28, by + 38)
    s += rr(bx + 28, by + 14, 14, 6, 3, "#F0ECF8")
    s += '<text x="%.0f" y="%.0f" font-family="%s" font-size="18" fill="#F0ECF8" opacity="0.9">Screen paused for markup</text>' % (bx + 56, by + 32, FONT)
    s += rr(bx + 292, by + 12, 40, 28, 14, "#FFFFFF", ' opacity="0.12"')
    s += '<path d="M%.0f %.0fh14M%.0f %.0fl5-5M%.0f %.0fl5 5" stroke="#F0ECF8" stroke-width="2" stroke-linecap="round" fill="none" opacity="0.8"/>' % (
        bx + 306, by + 26, bx + 306, by + 26, bx + 306, by + 26)
    s += rr(bx + 342, by + 10, 182, 32, 16, "#4080FF")
    s += '<text x="%.0f" y="%.0f" font-family="%s" font-size="17" font-weight="600" fill="#FFFFFF">Copy Screenshot</text>' % (bx + 366, by + 32, FONT)
    s += rr(bx + 534, by + 12, 74, 28, 14, "#FFFFFF", ' opacity="0.12"')
    s += '<text x="%.0f" y="%.0f" font-family="%s" font-size="15" fill="#F0ECF8" opacity="0.75">Discard</text>' % (bx + 548, by + 31, FONT)
    # The pencil, tip landing on the arrowhead.
    s += ('<g transform="rotate(38 1150 300)">'
          + rr(1134, 150, 32, 300, 16, "#F0ECF8")
          + '<rect x="1134" y="150" width="32" height="300" rx="16" fill="none" stroke="#110A28" stroke-opacity="0.15"/>'
          + rr(1134, 300, 32, 10, 0, "#DAD4EA", ' opacity="0.7"')
          + '<path d="M1134 450h32l-16 34z" fill="#B9BFCA"/><path d="M1142 470h16l-8 18z" fill="#3A3F49"/>'
          + '</g>')
    return s


def scene_connect():
    """The Mimac connect screen: host list and a pairing code prompt."""
    s = wallpaper()
    px, py, pw, ph = W / 2 - 250, H / 2 - 180, 500, 360
    s += '<g filter="url(#sh)">' + rr(px, py, pw, ph, 28, "#271D4A", ' opacity="0.97" stroke="#FFFFFF" stroke-opacity="0.12"') + '</g>'
    s += rr(px + 40, py + 40, 200, 14, 7, "#F0ECF8")
    s += rr(px + 40, py + 70, 300, 9, 4, "#756A98")
    for i in range(2):
        ry = py + 110 + i * 70
        s += rr(px + 40, ry, pw - 80, 56, 14, "#FFFFFF", ' opacity="%s"' % ("0.10" if i == 0 else "0.05"))
        s += '<circle cx="%d" cy="%d" r="6" fill="%s"/>' % (px + 64, ry + 28, CORAL if i == 0 else "#756A98")
        s += rr(px + 84, ry + 18, 140 - i * 30, 9, 4, "#F0ECF8")
        s += rr(px + 84, ry + 34, 180 - i * 40, 7, 3, "#A59CC2")
    s += rr(px + 40, py + ph - 76, pw - 80, 48, 24, "#FFFFFF")
    s += rr(px + pw / 2 - 40, py + ph - 57, 80, 10, 5, "#2B0F73")
    return s


if __name__ == "__main__":
    out("scene-desktop.svg", scene_desktop())
    out("scene-switcher.svg", scene_switcher())
    out("scene-pinch.svg", scene_pinch())
    out("scene-login.svg", scene_login())
    out("scene-dictation.svg", scene_dictation())
    out("scene-agents.svg", scene_agents())
    out("scene-markup.svg", scene_markup())
    out("scene-connect.svg", scene_connect())
