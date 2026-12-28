#!/usr/bin/env python3
"""Generates the favicons, Open Graph images, press-kit logo files and the
SVG device frame (iPad Pro 13" + Magic Keyboard) used as a placeholder while
real captures are pending.

Run from anywhere:  python3 tools/make-assets.py
Needs Pillow and NumPy (pip install pillow numpy). Uses the macOS system font for
the text in the Open Graph images; the logo is drawn from tools/logo-paths.json.
Everything it writes is committed, so the site itself has no build step.
"""
import json
import math
import os
import re

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "/System/Library/Fonts/SFNS.ttf"

# The app's colours (MimacPad/Brand/Brand.swift): top of the gradient, then bottom.
CORAL, COBALT, VIOLET = ("#FF9A7E", "#FF3F78"), ("#4F9BFF", "#3A3CF2"), ("#5A2FB0", "#2B0F73")
# The same two on violet, and what they make together there.
LIGHT_CORAL, LIGHT_COBALT, LIGHT = ("#FFAB93", "#FF6B93"), ("#8FC0FF", "#6F86FF"), ("#FFFFFF", "#F1E6FF")
INK = VIOLET[1]
GROUND = ("#241066", "#140638")     # behind the panes, as in site.css
WHITE, WHITE2 = (255, 255, 255), (226, 218, 243)

# The logo's outlines, written out by the app's own LogoShape (MimacPad/Brand/MimacLogo.swift).
with open(os.path.join(ROOT, "tools/logo-paths.json")) as f:
    LOGO = json.load(f)


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def out(path):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


# ---------------------------------------------------------------- drawing outlines
def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def outlines(d):
    """The closed outlines of path data made of M, L, Q, C and Z, as lists of points."""
    found, pts = [], []
    for op, rest in re.findall(r"([MLQCZ])([^MLQCZ]*)", d):
        n = [float(v) for v in rest.split()]
        if op == "M":
            pts = [tuple(n)]
        elif op == "L":
            pts.append(tuple(n))
        elif op in "QC":
            a, e = pts[-1], n[-2:]
            # A curve with one handle is one with two, each two thirds of the way to it.
            b, c = (n[0:2], n[2:4]) if op == "C" else [[p[k] + (n[k] - p[k]) * 2 / 3 for k in (0, 1)] for p in (a, e)]
            for i in range(1, 25):
                t, u = i / 24, 1 - i / 24
                pts.append(tuple(u**3 * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t**3 * e[k] for k in (0, 1)))
        elif op == "Z":
            found.append(pts)
    return found


def mask(size, shapes, scale=1.0, x=0.0, y=0.0):
    """How much of each pixel the shapes cover. A shape inside another is a hole."""
    ss = 4
    m = Image.new("1", (size[0] * ss, size[1] * ss))
    for pts in shapes:
        one = Image.new("1", m.size)
        ImageDraw.Draw(one).polygon([((x + px * scale) * ss, (y + py * scale) * ss) for px, py in pts], fill=1)
        m = ImageChops.logical_xor(m, one)
    return m.convert("L").resize(size, Image.BOX)


def gradient(size, colors, start, end):
    """A straight run from one colour to the other between two points."""
    yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32) + 0.5
    dx, dy = end[0] - start[0], end[1] - start[1]
    t = np.clip(((xx - start[0]) * dx + (yy - start[1]) * dy) / (dx * dx + dy * dy), 0, 1)[..., None]
    a, b = (np.array(rgb(c), np.float32) for c in colors)
    return Image.fromarray(np.uint8(np.round(a + (b - a) * t)), "RGB")


def draw_logo(img, x, y, height, light=False, letters=True):
    """The name, or the M alone, with its top left corner at (x, y). `light`: for light grounds."""
    s = height / LOGO["height"]
    coral, cobalt, both = (CORAL, COBALT, VIOLET) if light else (LIGHT_CORAL, LIGHT_COBALT, LIGHT)
    size, pane = img.size, (242 * s, 417 * s)

    def fill(name, colors, start, end, part=None):
        m = mask(size, outlines(LOGO[name]), s, x, y)
        if part:
            m = ImageChops.multiply(m, mask(size, [part], s, x, y))
        img.paste(gradient(size, colors, start, end), (0, 0), m)

    first, second = (x, y), (x + 242 * s, y)
    half = [(313, 0), (626, 0), (626, 446), (313, 446)]
    fill("web", coral, first, (first[0] + pane[0], y + pane[1]))
    fill("web", cobalt, second, (second[0] + pane[0], y + pane[1]), half)
    fill("first", coral, first, (first[0] + pane[0], y + pane[1]))
    fill("second", cobalt, second, (second[0] + pane[0], y + pane[1]))
    fill("overlap", both, (x, y), (x, y + height))
    if letters:
        img.paste(rgb(INK) if light else WHITE, (0, 0), mask(size, outlines(LOGO["letters"]), s, x, y))


# ---------------------------------------------------------------- logo files and icons
def logo_svg(light=False, letters=True, tile=None):
    """`tile`: the M's share of the width of a rounded violet square."""
    coral, cobalt, both = (CORAL, COBALT, VIOLET) if light else (LIGHT_CORAL, LIGHT_COBALT, LIGHT)
    w, h = (LOGO["width"] if letters else LOGO["markWidth"]), LOGO["height"]

    def run(name, colors, x1, y1, x2, y2):
        return ('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%g" y1="%g" x2="%g" y2="%g">'
                '<stop stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (name, x1, y1, x2, y2, *colors))

    defs = (run("a", coral, 0, 0, 242, 417) + run("b", cobalt, 242, 0, 484, 417) + run("o", both, 0, 0, 0, 446)
            + '<clipPath id="r"><path d="M313 0H626V446H313Z"/></clipPath>')
    art = ('<path fill="url(#a)" d="%(web)s"/><path fill="url(#b)" clip-path="url(#r)" d="%(web)s"/>'
           '<path fill="url(#a)" d="%(first)s"/><path fill="url(#b)" d="%(second)s"/><path fill="url(#o)" d="%(overlap)s"/>' % LOGO)
    if letters:
        art += '<path fill="%s" fill-rule="evenodd" d="%s"/>' % (INK if light else "#fff", LOGO["letters"])
    box, size = "0 0 %g %g" % (w, h), 'width="%g" height="100"' % round(w / h * 100, 1)
    if tile:
        s = 1024 * tile / w
        defs += run("v", VIOLET, 0, 0, 1024, 1024)
        art = ('<rect width="1024" height="1024" rx="230" fill="url(#v)"/><g transform="translate(%.1f %.1f) scale(%.4f)">%s</g>'
               % (512 - w * s / 2, 515 - h * s / 2, s, art))
        box, size = "0 0 1024 1024", 'width="100" height="100"'
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" %s role="img" aria-label="Mimac"><title>Mimac</title>'
            '<defs>%s</defs>%s</svg>\n' % (box, size, defs, art))


def icon_png(size, share=626 / 1024, corner=0.0):
    """The app icon: the M on violet. Small ones have a larger M and rounded corners."""
    img = gradient((size, size), VIOLET, (0, 0), (size, size))
    h = size * share * LOGO["height"] / LOGO["markWidth"]
    draw_logo(img, size * (1 - share) / 2, size * 515 / 1024 - h / 2, h, letters=False)
    if corner:
        img = img.convert("RGBA")
        big = Image.new("L", (size * 4, size * 4))
        ImageDraw.Draw(big).rounded_rectangle([0, 0, size * 4 - 1, size * 4 - 1], radius=size * 4 * corner, fill=255)
        img.putalpha(big.resize((size, size), Image.BOX))
    return img


def icons():
    for name, svg in (("favicon.svg", logo_svg(letters=False, tile=0.74)),
                      ("assets/press/mimac-mark.svg", logo_svg(letters=False, tile=626 / 1024)),
                      ("assets/press/mimac-logo.svg", logo_svg()),
                      ("assets/press/mimac-logo-on-light.svg", logo_svg(light=True))):
        with open(out(name), "w") as f:
            f.write(svg)
    frames = [icon_png(s, share=0.78, corner=0.22) for s in (16, 32, 48)]
    # From the largest: sizes larger than the picture that is saved are left out.
    frames[2].save(out("favicon.ico"), format="ICO", sizes=[(16, 16), (32, 32), (48, 48)], append_images=frames[:2])
    icon_png(180).save(out("apple-touch-icon.png"), optimize=True)
    icon_png(1024).save(out("assets/press/mimac-icon-1024.png"), optimize=True)
    icon_png(512).save(out("assets/press/mimac-icon-512.png"), optimize=True)
    # The name on a clear background, for people who cannot use the SVG.
    for name, light in (("mimac-wordmark-on-dark.png", False), ("mimac-wordmark-on-light.png", True)):
        size = (round(LOGO["width"] / LOGO["height"] * 400), 400)
        flat = Image.new("RGB", size, rgb(INK) if light else WHITE)
        draw_logo(flat, 0, 0, 400, light=light)
        alpha = Image.new("L", size)
        for part in ("web", "first", "second", "letters"):
            alpha = ImageChops.lighter(alpha, mask(size, outlines(LOGO[part]), 400 / LOGO["height"]))
        flat.putalpha(alpha)
        flat.save(out("assets/press/" + name), optimize=True)


# ---------------------------------------------------------------- Open Graph images
def wrap(text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def balanced(text, f, width):
    """The same number of lines, as even as they can be, so that no word is left alone."""
    many = len(wrap(text, f, width))
    while len(wrap(text, f, width - 8)) == many and max(map(f.getlength, text.split())) < width - 8:
        width -= 8
    return wrap(text, f, width)


def pane(cx, cy, half_w, half_h, radius, lean):
    """The outline of a pane that leans `lean` radians, clockwise."""
    pts = []
    for sx, sy, start in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for i in range(17):
            a = math.radians(start + i * 90 / 16)
            px, py = sx * (half_w - radius) + radius * math.cos(a), sy * (half_h - radius) + radius * math.sin(a)
            pts.append((cx + px * math.cos(lean) - py * math.sin(lean), cy + px * math.sin(lean) + py * math.cos(lean)))
    return pts


def glass(W, H):
    """The two panes, each the other's mirror image, and the violet they make where they overlap."""
    img = gradient((W, H), GROUND, (0, 0), (0, H))
    left = mask((W, H), [pane(W / 2 - 104, H / 2, 520, 285, 74, 0.05)])
    right = left.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    both = ImageChops.multiply(left, right)
    for m, colors, run in ((left, CORAL, (0, W * 0.5)), (right, COBALT, (W * 0.55, W))):
        shade = m.filter(ImageFilter.GaussianBlur(28)).point(lambda v: v * 0.45)
        img.paste(rgb("#0E0330"), (0, 14), shade)
        img.paste(gradient((W, H), colors, (run[0], 0), (run[1], H)), (0, 0), m)
    img.paste(rgb("#0E0330"), (0, 10), both.filter(ImageFilter.GaussianBlur(22)).point(lambda v: v * 0.4))
    img.paste(gradient((W, H), VIOLET, (W * 0.3, 0), (W * 0.7, H)), (0, 0), both)
    return img


def og(name, title, subtitle, ground=[]):
    W, H = 1200, 630
    if not ground:
        ground.append(glass(W, H))
        draw_logo(ground[0], (W - 48 * LOGO["width"] / LOGO["height"]) / 2, 112, 48)
    img = ground[0].copy()
    d = ImageDraw.Draw(img)
    size = 62
    while len(wrap(title, font(size), 700)) > 2 and size > 48:
        size -= 2
    lines, small = balanced(title, font(size), 700), font(28, "Regular")
    below = balanced(subtitle, small, 640)
    tall = len(lines) * size * 1.16 + 22 + len(below) * 38
    y = 350 - tall / 2
    for ln in lines:
        d.text((W / 2, y + size * 0.58), ln, font=font(size), fill=WHITE, anchor="mm")
        y += size * 1.16
    y += 22
    for ln in below:
        d.text((W / 2, y + 19), ln, font=small, fill=WHITE2, anchor="mm")
        y += 38
    d.text((W / 2, 530), "mimac.ai", font=font(24, "Semibold"), fill=WHITE2, anchor="mm")
    img.save(out("assets/og/%s.png" % name), optimize=True)


OG_PAGES = [
    ("home", "Your Mac, on iPad Pro and iPhone.", "120 fps on iPad Pro. By touch on iPhone. One purchase, forever."),
    ("mac", "Mimac Connect for Mac", "The free menu-bar host app. Apple silicon, macOS 15 or later."),
    ("pricing", "$49.99 once. Free for 7 days.", "Every feature in the trial. No subscription, no account."),
    ("compare-jump-desktop", "Mimac vs Jump Desktop", "An honest side-by-side for reaching a Mac from iPad and iPhone."),
    ("compare-workbench", "Mimac vs Astropad Workbench", "An honest side-by-side for headless Mac minis."),
    ("compare-screens", "Mimac vs Screens 5", "An honest side-by-side for reaching a Mac from iPad and iPhone."),
    ("compare-luna-display", "Mimac vs Luna Display", "Remote desktop or second display? The honest answer."),
    ("compare-splashtop", "Mimac vs Splashtop Personal", "An honest side-by-side for reaching a Mac from iPad and iPhone."),
    ("guide-headless-mac-mini-ipad-pro", "Headless Mac mini with an iPad Pro", "Step-by-step setup, no monitor required."),
    ("guide-remote-mac-with-tailscale", "Reach your Mac from anywhere with Tailscale", "Off-LAN setup for Mimac, step by step."),
    ("guide-magic-keyboard-shortcuts", "Magic Keyboard shortcuts in Mimac", "Which chords go to the Mac and which stay on the iPad."),
    ("guide-mac-mini-for-ai-agents", "A Mac mini for AI agents, driven from an iPad", "Screenshots to clipboard, dictation, unattended restarts."),
    ("support", "Mimac Support", "Requirements, FAQ, known limitations, and how to reach us."),
    ("privacy", "Mimac Privacy Policy", "No accounts, no servers, no analytics."),
    ("press", "Mimac Press Kit", "Logo, icon, descriptions and the build story."),
]


# ---------------------------------------------------------------- device frame (perspective)
CY = 24.0       # camera height above the keyboard deck, cm
F = 5000.0      # focal length, px
ZP = 100.0      # iPad glass plane distance, cm


def proj(x, y, z):
    return (F * x / z, -F * (y - CY) / z)


def rrect_path(x, y, w, h, r):
    return ("M%.1f %.1f H%.1f A%.1f %.1f 0 0 1 %.1f %.1f V%.1f A%.1f %.1f 0 0 1 %.1f %.1f H%.1f "
            "A%.1f %.1f 0 0 1 %.1f %.1f V%.1f A%.1f %.1f 0 0 1 %.1f %.1f Z" % (
                x + r, y, x + w - r, r, r, x + w, y + r, y + h - r, r, r, x + w - r, y + h,
                x + r, r, r, x, y + h - r, y + r, r, r, x + r, y))


def frame_svg():
    pad_w, pad_h = 28.16, 21.55
    pad_y0 = 2.4
    bezel = 0.84
    scr_w, scr_h = pad_w - 2 * bezel, pad_h - 2 * bezel
    base_w, base_d, base_t = 28.6, 22.0, 0.62
    z_rear, z_front = ZP + 2.2, ZP + 2.2 - base_d

    # projected iPad rectangle (front-facing plane => a true rectangle)
    (px0, py_top) = proj(-pad_w / 2, pad_y0 + pad_h, ZP)
    (px1, py_bot) = proj(pad_w / 2, pad_y0, ZP)
    # keyboard front edge
    (_, y_front) = proj(0, -base_t, z_front)
    margin = 40
    ox = 800.0
    oy = -py_top + margin
    W = 1600
    Hfull = int(y_front + oy + margin)
    # crop the front of the deck with a fade; keep the trackpad partly visible
    H = int(min(Hfull, (py_bot + oy) + 0.5 * (y_front - py_bot)))

    def P(x, y, z):
        X, Y = proj(x, y, z)
        return (X + ox, Y + oy)

    def poly(pts, fill, extra=""):
        return '<polygon points="%s" fill="%s"%s/>' % (
            " ".join("%.1f,%.1f" % p for p in pts), fill, extra)

    parts = []
    parts.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H))
    parts.append('<defs>'
                 '<linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="0" y1="%.0f" x2="0" y2="%.0f">'
                 '<stop offset="0" stop-color="#fff"/><stop offset="0.62" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                 '<mask id="fm"><rect x="0" y="0" width="%d" height="%d" fill="url(#fade)"/></mask>'
                 '<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B404B"/><stop offset="1" stop-color="#1B1E25"/></linearGradient>'
                 '<linearGradient id="deck" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2F333C"/><stop offset="1" stop-color="#1E2128"/></linearGradient>'
                 '<filter id="blur" x="-20%%" y="-50%%" width="140%%" height="200%%"><feGaussianBlur stdDeviation="22"/></filter>'
                 '</defs>' % (py_bot + oy, H, W, H))

    # --- keyboard deck (masked so it fades toward the viewer)
    kb = []
    deck_top = [P(-base_w / 2, 0, z_rear), P(base_w / 2, 0, z_rear), P(base_w / 2, 0, z_front), P(-base_w / 2, 0, z_front)]
    kb.append(poly(deck_top, "url(#deck)"))
    front_face = [P(-base_w / 2, 0, z_front), P(base_w / 2, 0, z_front), P(base_w / 2, -base_t, z_front), P(-base_w / 2, -base_t, z_front)]
    kb.append(poly(front_face, "#111318"))
    # shadow of the floating iPad on the deck
    sx0, sy0 = P(-pad_w / 2 + 1, 0, ZP - 0.5)
    sx1, sy1 = P(pad_w / 2 - 1, 0, ZP - 6)
    kb.append('<ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f" fill="#000" opacity="0.55" filter="url(#blur)"/>' % (
        (sx0 + sx1) / 2, (sy0 + sy1) / 2, (sx1 - sx0) / 2, max(14, (sy1 - sy0) / 2)))
    # keys
    pitch = 26.6 / 14.5
    gap = 0.22
    rows = [
        (0.58, [1.036] * 14),
        (1.0, [1] * 13 + [1.5]),
        (1.0, [1.5] + [1] * 12 + [1]),
        (1.0, [1.75] + [1] * 11 + [1.75]),
        (1.0, [2.25] + [1] * 10 + [2.25]),
        (1.0, [1, 1, 1, 1.25, 5.0, 1.25, 1, 1, 1, 1]),
    ]
    z = z_rear - 1.7
    for hfrac, widths in rows:
        depth = pitch * hfrac
        x = -sum(widths) * pitch / 2
        for wu in widths:
            w = wu * pitch
            q = [P(x + gap / 2, 0.16, z), P(x + w - gap / 2, 0.16, z), P(x + w - gap / 2, 0.16, z - depth + gap), P(x + gap / 2, 0.16, z - depth + gap)]
            kb.append(poly(q, "#363A44"))
            x += w
        z -= depth
    # trackpad
    tz0 = z - 0.5
    tp = [P(-5.9, 0.05, tz0), P(5.9, 0.05, tz0), P(5.9, 0.05, tz0 - 6.2), P(-5.9, 0.05, tz0 - 6.2)]
    kb.append(poly(tp, "#282C35", ' stroke="#3A3E48" stroke-width="1"'))
    # hinge bar along the rear edge and the arm rising to the iPad
    hinge = [P(-13.9, 0, z_rear), P(13.9, 0, z_rear), P(13.9, 1.1, z_rear - 0.8), P(-13.9, 1.1, z_rear - 0.8)]
    kb.append(poly(hinge, "#1A1D23"))
    arm = [P(-13.4, 1.1, z_rear - 0.8), P(13.4, 1.1, z_rear - 0.8), P(13.4, pad_y0 + 0.2, ZP + 0.4), P(-13.4, pad_y0 + 0.2, ZP + 0.4)]
    kb.append(poly(arm, "#15181E"))
    parts.append('<g mask="url(#fm)">%s</g>' % "".join(kb))

    # --- iPad body with a transparent screen cutout
    bx, by = px0 + ox, py_top + oy
    bw, bh = px1 - px0, py_bot - py_top
    sx, sy = bx + bezel / pad_w * bw, by + bezel / pad_h * bh
    sw, sh = scr_w / pad_w * bw, scr_h / pad_h * bh
    parts.append('<path fill-rule="evenodd" fill="url(#rim)" d="%s %s"/>' % (
        rrect_path(bx - 6, by - 6, bw + 12, bh + 12, 92), rrect_path(bx, by, bw, bh, 86)))
    parts.append('<path fill-rule="evenodd" fill="#0A0B0E" d="%s %s"/>' % (
        rrect_path(bx, by, bw, bh, 86), rrect_path(sx, sy, sw, sh, 40)))
    # camera dot (landscape: on the long edge, top center)
    parts.append('<circle cx="%.0f" cy="%.0f" r="5" fill="#1C2029"/>' % (bx + bw / 2, by + (sy - by) / 2))
    parts.append('</svg>\n')
    with open(out("assets/img/ipad-frame.svg"), "w") as f:
        f.write("".join(parts))
    # Screen cutout as percentages of the frame box, for the CSS
    print("frame %dx%d  screen: left %.3f%% top %.3f%% width %.3f%% height %.3f%%  aspect %.4f" % (
        W, H, sx / W * 100, sy / H * 100, sw / W * 100, sh / H * 100, sw / sh))


if __name__ == "__main__":
    icons()
    for name, title, sub in OG_PAGES:
        og(name, title, sub)
    frame_svg()
    print("ok")
