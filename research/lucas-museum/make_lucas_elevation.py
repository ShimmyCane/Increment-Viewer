"""Schematic street elevation of the Lucas Museum, traced by eye from
images/plans/Lucas-rendering-1.jpg (rendering pixel coordinates).

Scale: the 185 ft arch span is matched to the canopy opening in the rendering,
and the 115 ft roof height is checked against the lobe top. The two anchors
give about 0.48 ft per rendering px. Perspective is not corrected. Estimate, +/-10%.

Output: renders/lucas_elevation/elev01.svg (feet, ground at 0, up is positive).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "renders", "lucas_elevation", "elev01.svg")

K = 0.48          # feet per rendering px
GROUND_Y = 430    # plaza level in rendering px
X0 = 440          # left nose of the form in rendering px


def T(x, y):
    """rendering px -> (feet east, feet up)."""
    return ((x - X0) * K, (GROUND_Y - y) * K)


def pts(seq):
    out = []
    for x, y in seq:
        fx, fy = T(x, y)
        out.append(f"{fx:.1f},{-fy:.1f}")
    return " ".join(out)


# Upper silhouette, left to right (rendering px), traced by eye.
# The right end rises in the rendering only because it is nearer the camera.
# It is clamped at the 115 ft roof (plus a little for the parapet): y >= 178.
ROOF_Y = 178
TOP = [(450, 330), (480, 305), (520, 290), (600, 268), (700, 255), (800, 245),
       (900, 235), (1000, 218), (1060, 200), (1110, 182), (1200, ROOF_Y),
       (1300, ROOF_Y), (1400, ROOF_Y), (1500, ROOF_Y), (1580, ROOF_Y)]
# Underside, right to left.
UNDER = [(1580, 300), (1450, 330), (1330, 345), (1250, 388), (1180, 362),
         (1100, 338), (1020, 350), (950, 372), (880, 395), (800, 385),
         (700, 380), (600, 386), (530, 370), (470, 352)]

# Canopy opening (the lifted plaza, 185 ft span): crown at (1065, 338).
ARCH = [(880, 430), (900, 395), (960, 360), (1065, 338), (1170, 360),
        (1230, 395), (1250, 430)]

# Trees along the roof edge (rendering px centre, radius px).
ROOF_TREES = [(1010, 185, 14), (1050, 175, 16), (1095, 178, 13),
              (1290, 172, 10), (1350, 168, 9)]

# Palms in front (rendering px: base x, top y).
PALMS = [(500, 300), (552, 230), (575, 250), (1440, 300), (1500, 280)]


def svg():
    lines = []
    w = 1200  # viewBox width in feet-ish units
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-120 -190 1140 250" '
                 'width="1140" height="250" font-family="Helvetica, Arial, sans-serif">')
    lines.append('<rect x="-120" y="-190" width="1140" height="250" fill="#f7f7f5"/>')
    lines.append('<text x="-100" y="-170" font-size="16" font-weight="bold" fill="#222">'
                 'Lucas Museum: street elevation (schematic, from rendering 1)</text>')
    lines.append('<text x="-100" y="-150" font-size="11" fill="#555">'
                 'Traced by eye. Scale from 185 ft arch span and 115 ft roof height. '
                 'Perspective not corrected. About +/-10%.</text>')
    # ground
    lines.append('<line x1="-120" y1="0" x2="1020" y2="0" stroke="#333" stroke-width="2"/>')
    lines.append('<text x="1010" y="-6" font-size="10" text-anchor="end" fill="#333">plaza / grade</text>')
    # palms (drawn behind the form)
    for bx, ty in PALMS:
        fx, fy = T(bx, GROUND_Y)
        tx, ty_f = T(bx, ty)
        lines.append(f'<line x1="{fx:.1f}" y1="0" x2="{tx:.1f}" y2="{-ty_f:.1f}" '
                     f'stroke="#8a8a80" stroke-width="3"/>')
        lines.append(f'<ellipse cx="{tx:.1f}" cy="{-ty_f:.1f}" rx="14" ry="6" fill="#9aa08f"/>')
    # building body: upper silhouette + underside as one polygon
    body = TOP + UNDER
    lines.append(f'<polygon points="{pts(body)}" fill="#e6e8ea" stroke="#333" '
                 f'stroke-width="2"/>')
    # canopy opening
    lines.append(f'<polygon points="{pts(ARCH)}" fill="#8e969e" stroke="#333" stroke-width="1.5"/>')
    # roof trees
    for cx, cy, r in ROOF_TREES:
        fx, fy = T(cx, cy)
        lines.append(f'<circle cx="{fx:.1f}" cy="{-fy:.1f}" r="{r * K:.1f}" fill="#7fa36b" '
                     f'stroke="#4d6b41" stroke-width="1"/>')
    # height reference (115 ft roof, 5 storeys at 23 ft assumed)
    for h, label in [(0, "0"), (23, "L1"), (46, "L2"), (69, "L3"), (92, "L4"), (115, "L5 roof 115 ft")]:
        lines.append(f'<line x1="-45" y1="{-h}" x2="-35" y2="{-h}" stroke="#333" stroke-width="1"/>')
        lines.append(f'<text x="-50" y="{-h + 4}" font-size="10" text-anchor="end" fill="#333">{label}</text>')
    lines.append('<line x1="-40" y1="0" x2="-40" y2="-115" stroke="#333" stroke-width="1"/>')
    # span dimension for the arch
    ax1, _ = T(880, 430)
    ax2, _ = T(1250, 430)
    lines.append(f'<line x1="{ax1:.1f}" y1="14" x2="{ax2:.1f}" y2="14" stroke="#b5452b" stroke-width="1.2"/>')
    lines.append(f'<text x="{(ax1 + ax2) / 2:.1f}" y="28" font-size="11" text-anchor="middle" '
                 f'fill="#b5452b">arch span about 185 ft (item 3)</text>')
    lines.append(f'<text x="{(ax1 + ax2) / 2:.1f}" y="-12" font-size="11" text-anchor="middle" '
                 f'fill="#fff">canopy opening</text>')
    lines.append('<text x="-100" y="42" font-size="10" fill="#555">'
                 'Dimensions are not on the rendering. Storey heights (23 ft) are assumed.</text>')
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(svg())
    print("wrote", os.path.normpath(OUT))
