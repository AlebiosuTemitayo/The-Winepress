"""
Generate the Winepress Media app icons: a metallic brushed-gold camera
aperture emblem with a berry-cluster motif on a dark background.

Run from the project root:
    .venv/bin/python scripts/generate_icons.py

Outputs (all derived from one supersampled 2048px master):
    static/icons/icon-512.png          PWA any/maskable (dark square)
    static/icons/icon-192.png          PWA
    static/icons/apple-touch-icon.png  iOS home screen (180px)
    static/icons/favicon.png           browser tab favicon (64px)
    static/icons/emblem.png            transparent emblem for in-app brand marks
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "static" / "icons"

# --- palette ---------------------------------------------------------------
BG_TOP = (12, 16, 29)        # #0c101d
BG_BOTTOM = (20, 27, 46)     # #141b2e
GOLD_LIGHT = (245, 215, 142)  # #f5d78e
GOLD_MID = (217, 165, 58)     # #d9a53a
GOLD_DARK = (157, 122, 54)    # #9d7a36
GOLD_DEEPER = (138, 100, 32)  # #8a6420
HOLE = (10, 13, 22)           # #0a0d16
BERRY_FILL = (12, 16, 29)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def polar(cx, cy, r, deg):
    rad = math.radians(deg)
    return (cx + r * math.cos(rad), cy + r * math.sin(rad))


def vgrad(size, c1, c2):
    strip = Image.new("RGB", (1, size))
    for y in range(size):
        strip.putpixel((0, y), lerp(c1, c2, y / (size - 1)))
    return strip.resize((size, size), Image.LANCZOS)


def circle_mask(size, cx, cy, r, fill=255):
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse(
        [cx - r, cy - r, cx + r, cy + r], fill=fill
    )
    return mask


def annulus_mask(size, cx, cy, r_outer, r_inner):
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=255)
    d.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], fill=0)
    return mask


def draw_emblem(canvas, cx, cy, R, include_star=True):
    """Draws the gold aperture emblem centered at (cx, cy) with outer radius R."""
    d = ImageDraw.Draw(canvas)
    W, H = canvas.size

    R_BORDER = R                     # outer raised border
    R_RING_OUT = R - 0.012 * R       # wide brushed ring outer edge
    R_RING_IN = R - 0.115 * R        # wide ring inner edge
    R_IRIS = R_RING_IN               # central aperture radius

    # --- outer raised border (embossed ring) ---
    d.ellipse([cx - R_BORDER, cy - R_BORDER, cx + R_BORDER, cy + R_BORDER],
              outline=GOLD_MID, width=int(0.011 * R))
    d.arc([cx - R_BORDER, cy - R_BORDER, cx + R_BORDER, cy + R_BORDER],
          start=120, end=320, fill=GOLD_LIGHT, width=int(0.008 * R))
    d.arc([cx - R_BORDER, cy - R_BORDER, cx + R_BORDER, cy + R_BORDER],
          start=300, end=480, fill=GOLD_DARK, width=int(0.008 * R))

    # --- wide brushed ring: radial gold gradient ---
    steps = max(1, int(R_RING_OUT - R_RING_IN))
    for r in range(int(R_RING_OUT), int(R_RING_IN), -1):
        t = (r - R_RING_IN) / (R_RING_OUT - R_RING_IN)
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  outline=lerp(GOLD_DARK, GOLD_LIGHT, t), width=2)

    # brushed vertical texture, alpha-blended and clipped to the ring
    brush = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(brush)
    x0 = int(cx - R_RING_OUT) - 4
    x1 = int(cx + R_RING_OUT) + 4
    for x in range(x0, x1, 13):
        color = (255, 255, 255, 16) if (x // 13) % 2 == 0 else (0, 0, 0, 24)
        bd.line([(x, cy - R_RING_OUT), (x, cy + R_RING_OUT)], fill=color, width=3)
    blended = Image.alpha_composite(canvas, brush)
    canvas = Image.composite(blended, canvas, annulus_mask(W, cx, cy, R_RING_OUT, R_RING_IN))

    # separator ring between the ring and the iris
    d.ellipse([cx - R_RING_IN, cy - R_RING_IN, cx + R_RING_IN, cy + R_RING_IN],
              outline=GOLD_DARK, width=int(0.006 * R))

    # --- central aperture: dark bed + 8 gold iris blades ---
    d.ellipse([cx - R_IRIS, cy - R_IRIS, cx + R_IRIS, cy + R_IRIS],
              fill=HOLE)

    for i in range(8):
        a = i * 45 - 22.5
        p1 = polar(cx, cy, R_IRIS, a - 11)
        p2 = polar(cx, cy, R_IRIS, a + 11)
        p3 = polar(cx, cy, R_IRIS * 0.42, a + 26)
        d.polygon([p1, p2, p3], fill=GOLD_MID)

    # radial depth shading over the blades: a filled disc, dark at the
    # aperture hole and warming toward the gold rim (drawn largest-first so
    # each inner disc wins and the color at radius r is its own gradient step).
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for r in range(int(R_IRIS), -1, -2):
        t = r / R_IRIS
        col = lerp((74, 54, 18), (235, 203, 116), t)
        sd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    canvas = Image.alpha_composite(canvas, shade)
    d = ImageDraw.Draw(canvas)

    # blade separation lines
    for i in range(8):
        a = i * 45 - 22.5
        p1 = polar(cx, cy, R_IRIS, a - 11)
        p2 = polar(cx, cy, R_IRIS, a + 11)
        p3 = polar(cx, cy, R_IRIS * 0.42, a + 26)
        d.line([p1, p2, p3, p1], fill=GOLD_DEEPER, width=int(0.004 * R))

    # dark aperture hole
    d.ellipse([cx - R_IRIS * 0.30, cy - R_IRIS * 0.30,
               cx + R_IRIS * 0.30, cy + R_IRIS * 0.30], fill=HOLE)

    # --- berry cluster, protruding from the bottom-right of the ring ---
    theta = 44
    bx, by = polar(cx, cy, R * 0.965, theta)
    r_b = R * 0.085
    berries = [(bx - r_b * 0.74, by - r_b * 0.80),
               (bx + r_b * 0.74, by - r_b * 0.80),
               (bx, by + r_b * 0.84)]
    for (px, py) in berries:
        d.ellipse([px - r_b, py - r_b, px + r_b, py + r_b],
                  fill=BERRY_FILL, outline=GOLD_MID, width=int(0.007 * R))

    # two leaves pointing up from the cluster
    for sign in (-1, 1):
        lx = bx + sign * r_b * 0.62
        ly = by - r_b * 1.62
        leaf = [(lx - r_b * 0.48, ly - r_b * 0.12),
                (lx, ly - r_b * 0.92),
                (lx + r_b * 0.48, ly - r_b * 0.12),
                (lx, ly + r_b * 0.38)]
        d.polygon(leaf, fill=BERRY_FILL, outline=GOLD_LIGHT)

    # small glint highlight near the cluster
    glint = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glint)
    gx, gy = polar(cx, cy, R * 0.99, theta - 14)
    gd.ellipse([gx - R * 0.02, gy - R * 0.02, gx + R * 0.02, gy + R * 0.02],
               fill=(255, 255, 255, 130))
    canvas = Image.alpha_composite(canvas, glint)
    d = ImageDraw.Draw(canvas)

    # --- tiny four-pointed star on the background, bottom-right ---
    if include_star:
        sx, sy = polar(cx, cy, R * 1.18, 58)
        r_s = R * 0.04
        star = [polar(sx, sy, r_s, a) if a % 90 == 0 else polar(sx, sy, r_s * 0.34, a)
                for a in range(0, 360, 45)]
        d.polygon(star, fill=GOLD_LIGHT)

    return canvas


def master(include_bg=True, include_star=True):
    S = 2048  # supersampled canvas
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if include_bg:
        img = Image.alpha_composite(img, vgrad(S, BG_TOP, BG_BOTTOM).convert("RGBA"))
    cx = cy = S // 2
    R = S * 0.365
    return draw_emblem(img, cx, cy, R, include_star=include_star)


def save(img, name, size):
    out = img.resize((size, size), Image.LANCZOS)
    out.save(OUT / name, optimize=True)
    print(f"  {name}  {out.size[0]}x{out.size[1]}")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    print("Generating icons into", OUT)
    save(master(include_bg=True), "icon-512.png", 512)
    save(master(include_bg=True), "icon-192.png", 192)
    save(master(include_bg=True), "apple-touch-icon.png", 180)
    save(master(include_bg=True), "favicon.png", 64)
    save(master(include_bg=False), "emblem.png", 512)
    print("Done.")
