"""V3 traces on the 2017 LA Planning Commission site plan (481 x 1200 px).

Every overlay is in plan pixels. Coordinates were read from gridded 2x crops
(grid lines every 20 px). Working scale A: 185 ft per 40 px (about 4.6 ft/px),
an estimate from the 185 ft arch; the plan has no scale bar.
"""
import base64
import io
import os
import random

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/home/user/Increment-Viewer/renders/lucas_v3"
os.makedirs(OUT, exist_ok=True)

PLAN_PATH = "/home/user/Increment-Viewer/research/lucas-museum/images/plans/Lucas-siteplan-2017.jpg"
buf = io.BytesIO()
Image.open(PLAN_PATH).convert("RGB").save(buf, "JPEG", quality=82)
PLAN_B64 = base64.b64encode(buf.getvalue()).decode()

SCALE_A = 185 / 40.0  # ft per px (working estimate)

INK = "#1b1b1b"
ROAD = "#8d8d8d"
ROAD_EDGE = "#4d4d4d"
BLUE = "#1d4f91"
RED = "#b3261e"
GREEN = "#2d6a3e"
WALK = "#ffffff"
WALK_EDGE = "#6b6b6b"
WATER = "#8cc4d8"
PARK_LINE = "#2d6a3e"


def ft(px):
    return f"{px * SCALE_A:,.0f}"


def plan_img():
    return f'<image href="data:image/jpeg;base64,{PLAN_B64}" x="0" y="0" width="481" height="1200" preserveAspectRatio="none"/>'


def label(x, y, s, size=9, color=INK, anchor="middle", weight="bold", bg=True):
    box = ""
    if bg:
        w = len(s) * size * 0.62 + 6
        x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
        box = f'<rect x="{x0:.1f}" y="{y - size:.1f}" width="{w:.1f}" height="{size*1.35:.1f}" fill="#ffffff" fill-opacity="0.85" rx="2"/>'
    return box + (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" '
                  f'font-weight="{weight}">{s}</text>')


def road(x0, y0, x1, y1):
    return f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{ROAD}" fill-opacity="0.55" stroke="{ROAD_EDGE}" stroke-width="1"/>'


def poly(pts, fill="none", stroke=INK, sw=1.6, dash=None, op=None):
    p = " ".join(f"{x},{y}" for x, y in pts)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<polygon points="{p}" fill="{fill}"{o} stroke="{stroke}" stroke-width="{sw}"{d}/>'


def ell(cx, cy, rx, ry, fill="none", stroke=INK, sw=1.6, dash=None, op=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{o} stroke="{stroke}" stroke-width="{sw}"{d}/>'


def rect(x0, y0, x1, y1, fill="none", stroke=INK, sw=1.6, dash=None, op=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{fill}"{o} stroke="{stroke}" stroke-width="{sw}"{d}/>'


def path(d, stroke=INK, sw=2, fill="none", linecap="round"):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{linecap}"/>'


def dim_h(x1, x2, y, text_):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#111" stroke-width="1.2"/>'
            f'<line x1="{x1}" y1="{y-4}" x2="{x1}" y2="{y+4}" stroke="#111" stroke-width="1.2"/>'
            f'<line x1="{x2}" y1="{y-4}" x2="{x2}" y2="{y+4}" stroke="#111" stroke-width="1.2"/>'
            + label((x1 + x2) / 2, y - 4, text_, 9, "#111", "middle", "bold"))


def dim_v(x, y1, y2, text_):
    return (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#111" stroke-width="1.2"/>'
            f'<line x1="{x-4}" y1="{y1}" x2="{x+4}" y2="{y1}" stroke="#111" stroke-width="1.2"/>'
            f'<line x1="{x-4}" y1="{y2}" x2="{x+4}" y2="{y2}" stroke="#111" stroke-width="1.2"/>'
            + f'<g transform="rotate(-90 {x+4} {(y1+y2)/2})">' + label(x + 4, (y1 + y2) / 2, text_, 9, "#111", "middle", "bold") + '</g>')


# ---------------------------------------------------------------- geometry
PARK = (162, 62, 320, 1140)
SITE = (165, 285, 305, 685)          # dashed site block (27 ac at scale A; conflict logged)
MASS = [(225, 285), (245, 283), (262, 292), (280, 312), (292, 340), (299, 380), (299, 420),
        (293, 450), (290, 470), (298, 500), (305, 530), (300, 560), (285, 582), (262, 590),
        (238, 588), (212, 575), (202, 552), (210, 520), (204, 492), (196, 462), (198, 425),
        (197, 385), (203, 350), (213, 320)]  # landscape mound + building mass, traced
UPPER_LOBE = (251, 407, 38, 53)      # cx, cy, rx, ry (black outline in plan)
LOWER_LOBE = (252, 532, 37, 30)      # black outline, lower lobe with round lobby
NECK = (232, 455, 272, 505)          # neck between lobes (traced)
OCULUS = (248, 479, 9)
UPPER_PLANTER = (243, 328, 14, 12)   # small oval near north edge of upper lobe
POND = (220, 262, 30, 21)
PLAZA = (232, 458, 268, 500)         # plaza in the neck, 40 px wide = 185 ft anchor
FIELD = (170, 960, 300, 1135)
AMPHI = (200, 580, 300, 680)
GARAGE = (200, 510, 292, 690)
ROADS = {
    "Exposition Blvd": (40, 22, 440, 60),
    "Vermont Ave": (137, 60, 162, 1150),
    "Bill Robertson Ln": (320, 60, 340, 1150),
    "38th St": (40, 245, 162, 260),
    "39th St": (40, 448, 162, 462),
    "Exposition Park Dr": (340, 452, 440, 470),
    "39th Pl": (40, 650, 162, 668),
    "Leighton Ave": (40, 790, 162, 808),
    "Browning Blvd": (40, 955, 162, 975),
    "MLK Jr Blvd": (162, 1140, 340, 1165),
}
WALKS = [
    "M 208 832 Q 236 816 258 836 T 302 798",
    "M 266 800 L 292 884",
    "M 180 300 Q 190 420 182 560 T 186 1100",
    "M 206 600 Q 250 580 296 600",
    "M 222 632 Q 256 656 286 628",
    "M 214 652 Q 252 684 290 652",
]
NORTH_HILL = (183, 62, 312, 232)


def building_fill():
    return (ell(UPPER_LOBE[0], UPPER_LOBE[1], UPPER_LOBE[2], UPPER_LOBE[3], "rgba(228,87,46,0.28)", RED, 1.8)
            + ell(LOWER_LOBE[0], LOWER_LOBE[1], LOWER_LOBE[2], LOWER_LOBE[3], "rgba(228,87,46,0.28)", RED, 1.8)
            + rect(NECK[0], NECK[1], NECK[2], NECK[3], "rgba(228,87,46,0.28)", RED, 1.8))


def roads_layer():
    return "".join(road(*r) for r in ROADS.values())


def road_labels(names):
    out = ""
    pos = {
        "Exposition Blvd": (240, 46, 12, "middle"),
        "Vermont Ave": (150, 720, 10, "middle"),
        "Bill Robertson Ln": (330, 620, 10, "middle"),
        "38th St": (100, 240, 10, "middle"),
        "39th St": (100, 442, 10, "middle"),
        "Exposition Park Dr": (390, 490, 9, "middle"),
        "39th Pl": (100, 662, 10, "middle"),
        "Leighton Ave": (100, 802, 10, "middle"),
        "Browning Blvd": (100, 969, 10, "middle"),
        "MLK Jr Blvd": (250, 1158, 11, "middle"),
    }
    for n in names:
        x, y, s, a = pos[n]
        out += label(x, y, n, s, INK, a)
    return out


def park_outline():
    return rect(*PARK, fill="none", stroke=PARK_LINE, sw=2, dash="8 5")


def trees(seed, zones, spacing=15, exclude=()):
    rnd = random.Random(seed)
    pts = []
    for (x0, y0, x1, y1) in zones:
        yy = y0
        row = 0
        while yy <= y1:
            xx = x0 + (9 if row % 2 else 0)
            while xx <= x1:
                jx, jy = rnd.uniform(-3, 3), rnd.uniform(-3, 3)
                px, py = xx + jx, yy + jy
                if not any(a <= px <= c and b <= py <= d for a, b, c, d in exclude):
                    pts.append((px, py))
                xx += spacing
            yy += spacing * 0.9
            row += 1
    return "".join(
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6.5" fill="#5f8f52" fill-opacity="0.45" stroke="#2d6a3e" stroke-width="0.8"/>'
        for px, py in pts)


def legend_box(x0, y0, items, w=170):
    s = f'<rect x="{x0}" y="{y0}" width="{w}" height="{18 + 16*len(items)}" fill="#ffffff" stroke="{INK}" stroke-width="1"/>'
    for i, (fill, edge, text_, dash) in enumerate(items):
        yy = y0 + 16 + 16 * i
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s += f'<rect x="{x0+6}" y="{yy-8}" width="16" height="10" fill="{fill}" fill-opacity="0.6" stroke="{edge}"{d}/>'
        s += f'<text x="{x0+28}" y="{yy}" font-size="9" fill="{INK}">{text_}</text>'
    return s


def svg(vb, body, title):
    x, y, w, h = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}" '
            f'font-family="Helvetica, Arial, sans-serif"><title>{title}</title>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff"/>' + plan_img() + body + '</svg>\n')


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


TREE_EXCLUDE = [(UPPER_LOBE[0]-UPPER_LOBE[2], UPPER_LOBE[1]-UPPER_LOBE[3], UPPER_LOBE[0]+UPPER_LOBE[2], UPPER_LOBE[1]+UPPER_LOBE[3]),
                (LOWER_LOBE[0]-LOWER_LOBE[2], LOWER_LOBE[1]-LOWER_LOBE[3], LOWER_LOBE[0]+LOWER_LOBE[2], LOWER_LOBE[1]+LOWER_LOBE[3]),
                POND, FIELD, PLAZA]
TREE_ZONES = [
    (166, 70, 186, 1130),        # west edge row of trees (plan shows a double row)
    (186, 70, 312, 225),         # north hill
    (290, 300, 318, 470),        # east edge by the lobes
    (262, 690, 318, 930),        # south-east groves
    (182, 690, 232, 940),        # south-west groves
    (300, 1000, 318, 1135),      # east of field
]

# ---------------------------------------------------------------- views
v01 = (plan_img() + roads_layer() + park_outline()
       + f'<rect x="{PARK[0]}" y="{PARK[1]}" width="{PARK[2]-PARK[0]}" height="{PARK[3]-PARK[1]}" fill="none"/>'
       + road_labels(ROADS.keys())
       + label(240, 1190, "Streets traced from the plan's road bands. Overlay only, not scaled.", 9, INK, "middle", "normal"))
write("v01.svg", svg((0, 0, 481, 1200), v01, "V3 01 streets and context"))

v02 = (plan_img() + roads_layer() + park_outline()
       + rect(*SITE, fill="none", stroke=BLUE, sw=2, dash="6 4")
       + dim_h(SITE[0], SITE[2], SITE[3] + 12, f"site block {ft(SITE[2]-SITE[0])} ft")
       + dim_v(SITE[2] + 12, SITE[1], SITE[3], f"{ft(SITE[3]-SITE[1])} ft")
       + label(240, 282, "site block (dashed). 27 ac at scale A vs 11 ac published", 9, BLUE)
       + label(240, 1180, f"park strip {ft(PARK[2]-PARK[0])} x {ft(PARK[3]-PARK[1])} ft (scale A)", 9, GREEN))
write("v02.svg", svg((0, 0, 481, 1200), v02, "V3 02 site and park boundary"))

v03 = (plan_img() + roads_layer()
       + rect(*FIELD, fill="#8bc34a", stroke=GREEN, sw=2, op=0.35)
       + rect(*FIELD, fill="none", stroke=GREEN, sw=1, dash="3 2")
       + f'<line x1="170" y1="1047" x2="300" y2="1047" stroke="#ffffff" stroke-width="1.2"/>'
       + f'<circle cx="235" cy="1047" r="16" fill="none" stroke="#ffffff" stroke-width="1.2"/>'
       + label(235, 948, "soccer field, south end (about 130 x 175 px, scale A: about 600 x 800 ft)", 9, GREEN)
       + label(250, 1172, "MLK Jr Blvd (S)", 10))
write("v03.svg", svg((140, 930, 200, 250), v03, "V3 03 south field and MLK"))

v04 = (plan_img() + roads_layer() + park_outline()
       + poly(MASS, "rgba(160,160,160,0.25)", "#666", 1.2, "4 3")
       + building_fill()
       + ell(UPPER_PLANTER[0], UPPER_PLANTER[1], UPPER_PLANTER[2], UPPER_PLANTER[3], "none", "#333", 1.2)
       + label(251, 352, "upper lobe", 9, RED)
       + label(252, 596, "lower lobe", 9, RED)
       + dim_h(UPPER_LOBE[0]-UPPER_LOBE[2], UPPER_LOBE[0]+UPPER_LOBE[2], 300, f"upper lobe {ft(2*UPPER_LOBE[2])} ft")
       + dim_h(MASS[0][0], MASS[10][0], 272, f"mass {ft(MASS[10][0]-MASS[0][0])} ft")
       + label(250, 616, "grey = mound + mass", 8, "#555", "middle", "normal"))
write("v04.svg", svg((150, 236, 200, 396), v04, "V3 04 building lobes and mass"))

v05 = (plan_img() + building_fill() + rect(*PLAZA, fill="rgba(31,79,145,0.15)", stroke=BLUE, sw=1.6, dash="4 3")
       + ell(OCULUS[0], OCULUS[1], OCULUS[2], OCULUS[2], "#ffffff", INK, 1.6)
       + label(248, 448, "central plaza", 8, BLUE)
       + label(206, 480, "oculus", 8, INK, "end")
       + dim_h(PLAZA[0], PLAZA[2], 512, "plaza about 185 ft (anchor)")
       + label(252, 522, "lower lobby", 8, RED))
write("v05.svg", svg((195, 420, 110, 130), v05, "V3 05 plaza and oculus"))

v06 = (plan_img() + roads_layer()
       + rect(*GARAGE, fill="none", stroke=GREEN, sw=2, dash="8 5")
       + f'<line x1="314" y1="650" x2="300" y2="650" stroke="{GREEN}" stroke-width="2.5" marker-end="url(#ga)"/>'
       + '<defs><marker id="ga" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#2d6a3e"/></marker></defs>'
       + label(246, 700, "garage zone, under south garden (dashed)", 9, GREEN)
       + label(322, 630, "entrance", 8, GREEN, "start"))
write("v06.svg", svg((140, 480, 200, 240), v06, "V3 06 garage and entrance"))

v07 = (plan_img() + roads_layer()
       + ell(POND[0], POND[1], POND[2], POND[3], WATER, "#4d8aa3", 1.4)
       + label(220, 302, "pond (water)", 8, BLUE)
       + rect(NORTH_HILL[0], NORTH_HILL[1], NORTH_HILL[2], NORTH_HILL[3], fill="rgba(124,179,66,0.18)", stroke="#5f7d4a", sw=1, dash="4 3")
       + label(250, 218, "north hill (landform, paths)", 8, "#3d5a2a")
       + poly(MASS, "none", "#666", 1, "4 3")
       + rect(AMPHI[0], AMPHI[1], AMPHI[2], AMPHI[3], fill="rgba(124,179,66,0.22)", stroke="#5f7d4a", sw=1.2, dash="5 4")
       + label(250, 692, "amphitheatre seating (curved)", 8, "#3d5a2a")
       + rect(252, 240, 318, 300, fill="rgba(124,179,66,0.18)", stroke="#5f7d4a", sw=1, dash="4 3")
       + label(285, 312, "meadow (east)", 8, "#3d5a2a")
       + rect(FIELD[0], FIELD[1], FIELD[2], FIELD[3], fill="rgba(124,179,66,0.25)", stroke=GREEN, sw=1)
       + label(235, 948, "field", 8, GREEN))
write("v07.svg", svg((140, 200, 200, 500), v07, "V3 07 landscape"))

walks = "".join(path(d, WALK, 6) + path(d, WALK_EDGE, 1.2) for d in WALKS)
v08 = (plan_img() + roads_layer() + park_outline() + walks
       + label(240, 790, "walks (white)", 8, INK)
       + label(194, 380, "west walk", 8, INK, "start"))
write("v08.svg", svg((140, 260, 200, 800), v08, "V3 08 walks"))

v09 = (plan_img() + roads_layer() + park_outline()
       + trees(7, TREE_ZONES, 15, TREE_EXCLUDE)
       + label(240, 150, "tree canopy (indicative circles)", 9, GREEN)
       + label(236, 1100, "edge trees (indicative)", 8, GREEN))
write("v09.svg", svg((140, 40, 210, 1130), v09, "V3 09 trees"))

key = legend_box(10, 1000, [
    ("#d9d4c7", RED, "building (traced lobes)", None),
    ("#8cc4d8", "#4d8aa3", "pond (water)", None),
    ("#7cb342", GREEN, "field, meadow, amphitheatre", None),
    ("#ffffff", "#6b6b6b", "walks (white)", None),
    ("none", BLUE, "site block (dashed)", "6 4"),
    ("#8d8d8d", ROAD_EDGE, "streets (traced bands)", None),
])
v10 = (plan_img() + roads_layer() + park_outline()
       + poly(MASS, "rgba(160,160,160,0.25)", "#666", 1, "4 3")
       + building_fill() + ell(OCULUS[0], OCULUS[1], OCULUS[2], OCULUS[2], "#ffffff", INK, 1.2)
       + rect(*SITE, fill="none", stroke=BLUE, sw=1.6, dash="6 4")
       + rect(*FIELD, fill="rgba(124,179,66,0.25)", stroke=GREEN, sw=1)
       + ell(POND[0], POND[1], POND[2], POND[3], WATER, "#4d8aa3", 1.2)
       + walks + trees(7, TREE_ZONES, 15, TREE_EXCLUDE)
       + road_labels(ROADS.keys())
       + key)
write("v10.svg", svg((0, 0, 481, 1200), v10, "V3 10 combined key"))

print("ok", sorted(os.listdir(OUT)))
